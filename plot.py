"""
plot.py
Seleção de grandezas, gráficos (seaborn/matplotlib) e gravação em PLT/.

Formato do .plt (texto, fim de linha CRLF):
  linha 1          número de colunas, contando o tempo ('%5d')
  linha 2          'Tempo - segundos'
  uma linha por variável, sempre com o prefixo 'OpenEMT:'
  para cada instante: tempo e valores em campos de 13 caracteres, seis
  por linha; cada instante começa numa linha nova. Cada coluna usa '%13.6f'
  ou, se os valores não couberem com um espaço separador, menos casas
  decimais ('%13.4f' para centenas de kV em V, por exemplo); acima de
  10^10 usa '%13.5E'
Nomes e unidades (SI, como no ATP):
  v_<nó>                       tensão, V
  i_<chave>_Fase_<f>           corrente de chave, disjuntor ou falta, A
  i_<para-raios>, E_<para-raios>   corrente (A) e energia (J)
  TOTAL_energia                soma das energias dos para-raios, J
  <variável>_rms               valor eficaz em janela de um ciclo
  flag_G                       1 no passo em que G foi remontada
  fechado_<chave>_Fase_<f>     1 fechado, 0 aberto
  ativa_<falta>                1 com a falta aplicada
  trecho_<para-raios>          trecho da curva V×I (0 = primeiro)
"""
import fnmatch
import os
import sys
from pathlib import Path

import matplotlib
import numpy as np

# Sem tela só no Linux sem servidor gráfico; Windows e macOS sempre abrem janela.
if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

PREFIX = "OpenEMT:"
RMS = "_rms"


# ---------------------------------------------------------------------------
# nomes e unidades
# ---------------------------------------------------------------------------
def plt_name(col):
    """Nome da coluna interna no formato do .plt (sem o prefixo)."""
    rms = col.endswith(RMS)
    base = col[:-len(RMS)] if rms else col
    kind, rest = base.split(":", 1)
    if kind == "v":
        nm = f"v_{rest}"
    elif kind == "i":
        nm = "i_" + (rest.replace(":", "_Fase_") if ":" in rest else rest)
    elif kind == "E":
        nm = "TOTAL_energia" if rest == "TOTAL" else f"E_{rest}"
    else:                                     # s: estados
        parts = rest.split(":")
        nm = parts[0] if len(parts) == 1 else f"{parts[0]}_{parts[1]}"
        if len(parts) == 3:
            nm += f"_Fase_{parts[2]}"
    return nm + (RMS if rms else "")


def plt_scale(col):
    """Fator das colunas no .plt: 1 (tudo em V, A e J)."""
    return 1.0


def add_rms(df, cols, f0):
    """Acrescenta <col>_rms: valor eficaz em janela móvel de um ciclo
    (no início, com as amostras disponíveis)."""
    dt = float(df["t"].iloc[1] - df["t"].iloc[0])
    n = max(1, int(round(1.0 / (f0 * dt))))
    for c in cols:
        if c.split(":", 1)[0] in ("v", "i") and c + RMS not in df.columns:
            df[c + RMS] = np.sqrt((df[c] ** 2).rolling(n, min_periods=1).mean())
    return df


# ---------------------------------------------------------------------------
# seleção
# ---------------------------------------------------------------------------
def groups(df):
    """Grupos de colunas oferecidos no menu."""
    out = {}
    for c in df.columns:
        if c == "t" or c.endswith(RMS):
            continue
        kind, name = c.split(":", 1)
        if kind == "v":
            bus = name[:-1] if name[-1:] in "ABCabc" else name
            out.setdefault(f"Tensões da barra {bus}", []).append(c)
        elif kind == "i" and ":" in name:
            out.setdefault(f"Correntes de {name.split(':')[0]}", []).append(c)
        elif kind == "i":
            out.setdefault("Correntes dos para-raios", []).append(c)
        elif kind == "E":
            out.setdefault("Energia dos para-raios (e total)", []).append(c)
        elif name.startswith("flag_G"):
            out.setdefault("flag_G (remontagem de G)", []).append(c)
        elif name.startswith("fechado"):
            out.setdefault("Estados das chaves e disjuntores", []).append(c)
        elif name.startswith("ativa"):
            out.setdefault("Estado das faltas", []).append(c)
        elif name.startswith("trecho"):
            out.setdefault("Trechos dos para-raios", []).append(c)
    return out


def _is_glob(p):
    return any(ch in p for ch in "*?[")


def _match_one(cols, p):
    """Colunas que casam com um padrão (str) ou com {'within': [...], 'glob': ...}."""
    if isinstance(p, dict):
        inside = []
        for w in p.get("within", []):
            inside += [c for c in _match_one(cols, w) if c not in inside]
        g = p.get("glob", "*")
        return [c for c in inside if fnmatch.fnmatchcase(plt_name(c), g) or fnmatch.fnmatchcase(c, g)]
    q = p[len(PREFIX):] if p.startswith(PREFIX) else p
    if _is_glob(q):
        return [c for c in cols if fnmatch.fnmatchcase(plt_name(c), q) or fnmatch.fnmatchcase(c, q)]
    rms_ok = q.endswith(RMS)
    pool = [c for c in cols if rms_ok or not c.endswith(RMS)]
    exact = [c for c in pool if c == p or plt_name(c) == q]
    if exact:
        return exact
    return [c for c in pool if c.startswith(p) or plt_name(c).startswith(q)]


def match_vars(df, patterns, include_rms=False):
    """Colunas que casam com os padrões, na ordem dos padrões. Um padrão pode
    ser o prefixo da coluna interna ('v:PR6', 'i:DJ6', 's:fechado'), o nome
    no .plt ('v_PR6', 'OpenEMT:i_DJ6_Fase_A'), um padrão com curingas
    ('v_V06A*', 'i_*DJ_V06-V07*') ou {'within': [padrões], 'glob': padrão},
    que aplica o glob só dentro de um grupo. Nome sem curinga e sem '_rms'
    não pega colunas rms. Devolve (colunas, padrões sem par)."""
    cols = [c for c in df.columns if c != "t" and (include_rms or not c.endswith(RMS))]
    found, missing = [], []
    for p in patterns:
        hit = _match_one(cols, p)
        if not hit:
            missing.append(p if isinstance(p, str) else f"{p.get('glob')} em {p.get('within')}")
        found += [c for c in hit if c not in found]
    return found, missing


def select_vars(df, interactive=True, preset=None):
    if preset:
        return match_vars(df, preset)[0]
    from interface import BACK, menu_select
    g = groups(df)
    names = list(g)
    chosen = []
    while True:
        opts = names + ["Concluir a seleção"]
        r = menu_select(opts, f"O QUE PLOTAR ({len(chosen)} grandezas escolhidas)", "plot")
        if r == BACK:
            return BACK
        if r == len(names):
            return chosen
        for c in g[names[r]]:
            if c not in chosen:
                chosen.append(c)


# ---------------------------------------------------------------------------
# gráficos sugeridos e gráficos do caso
# ---------------------------------------------------------------------------
def _bus(node):
    return node[:-1] if node[-1:].upper() in "ABC" else node


def suggest_plots(df, circuit=None, top=3):
    """Lista de gráficos sugeridos a partir do resultado (e do circuito,
    quando disponível). Cada item: {'title', 'vars', 'rms'}."""
    out = []
    vcols = [c for c in df.columns if c.startswith("v:") and not c.endswith(RMS)]
    if vcols:
        vmax = df[vcols].abs().max()
        by_bus = {}
        for c, x in vmax.items():
            b = _bus(c[2:])
            by_bus[b] = max(by_bus.get(b, 0.0), x)
        worst = sorted(by_bus, key=by_bus.get, reverse=True)[:top]
        out.append({"title": f"Sobretensões: as {len(worst)} barras com maior tensão ({', '.join(worst)})",
                    "vars": [c for c in vcols if _bus(c[2:]) in worst], "rms": []})
    if circuit is not None:
        from model_emt import Fault, SurgeArrester, Switch
        from transient import pr_label
        prs = circuit.of_kind(SurgeArrester)
        buses = {}
        for pr in prs:
            buses.setdefault(_bus(circuit.nodes[pr.k[0]]), []).append(pr)
        for b, lst in buses.items():
            vs = [f"v:{circuit.nodes[pr.k[0]]}" for pr in lst]
            lb = [pr_label(circuit, pr) for pr in lst]
            out.append({"title": f"Para-raios em {b}: tensão, corrente e energia",
                        "vars": vs + [f"i:{x}" for x in lb] + [f"E:{x}" for x in lb], "rms": []})
        if len(prs) > 1:
            out.append({"title": "Energia dos para-raios e energia total",
                        "vars": [c for c in df.columns if c.startswith("E:")], "rms": []})
        for sw in circuit.of_kind(Switch):
            if sw.measuring:
                continue
            nodes = [circuit.nodes[i] for i in list(sw.k) + list(sw.m) if i >= 0]
            vs = [f"v:{x}" for x in dict.fromkeys(nodes) if not x.startswith("_")]
            if isinstance(sw, Fault):
                out.append({"title": f"Falta {sw.name}: tensão, corrente e estado",
                            "vars": vs + [f"i:{sw.name}:", f"s:ativa:{sw.name}"], "rms": [f"i:{sw.name}:"]})
            else:
                out.append({"title": f"{sw.name}: tensões dos dois lados, corrente e estado dos polos",
                            "vars": vs + [f"i:{sw.name}:", f"s:fechado:{sw.name}:"], "rms": []})
        if prs:
            out.append({"title": "Diagnóstico: remontagens de G e trechos dos para-raios",
                        "vars": ["s:flag_G", "s:trecho:"], "rms": []})
    else:
        out.append({"title": "Diagnóstico: remontagens de G", "vars": ["s:flag_G"], "rms": []})
    # só ficam as sugestões com alguma coluna existente
    good = []
    for sp in out:
        cols, _ = match_vars(df, sp["vars"])
        if cols:
            good.append({**sp, "vars": cols, "rms": match_vars(df, sp["rms"])[0] if sp["rms"] else []})
    return good


def case_plots(df, cfg):
    """Gráficos definidos no caso .json. Cada item pode ser simples
      {"title": "...", "vars": ["v:PR6", "i_DJ6"], "rms": ["v:V06"]}
    ou com canais (um subgráfico por canal):
      {"title": "...", "t_ini": 0, "t_fim": 0.8,
       "channels": [{"title": "Barra V06", "ylabel": "V", "vars": ["v_V06A*"]}, ...]}
    Nos canais, colunas rms precisam ter sido calculadas antes ("rms_vars").
    Devolve (lista de gráficos, avisos de padrões sem coluna)."""
    out, warns = [], []
    for j, sp in enumerate(cfg.get("plots", []) or [], 1):
        title = sp.get("title", f"Gráfico {j} do caso")
        if sp.get("channels"):
            chans, allv = [], []
            for ch in sp["channels"]:
                cols, miss = match_vars(df, ch.get("vars", []), include_rms=True)
                if miss:
                    warns.append(f"'{title}' / '{ch.get('title', '')}': sem coluna para {miss}")
                chans.append({**ch, "vars": cols})
                allv += [c for c in cols if c not in allv]
            if allv:
                out.append({"title": title, "name": sp.get("name"), "channels": chans, "vars": allv,
                            "rms": [], "t_ini": sp.get("t_ini"), "t_fim": sp.get("t_fim")})
            continue
        cols, miss = match_vars(df, sp.get("vars", []))
        rms, miss_r = match_vars(df, sp.get("rms", []))
        if miss or miss_r:
            warns.append(f"'{title}': sem coluna para {miss + miss_r}")
        if cols or rms:
            out.append({"title": title, "vars": cols, "rms": [c for c in rms if c.split(':')[0] in ('v', 'i')]})
    return out, warns


# ---------------------------------------------------------------------------
# gráfico
# ---------------------------------------------------------------------------
def _label(c):
    return plt_name(c)


def plot_results(df, vars_, out_png, title="", V_base_kV=None, show=False):
    sns.set_theme(style="whitegrid", context="notebook")
    kinds = []
    for c in vars_:
        k = c.split(":")[0]
        if k not in kinds:
            kinds.append(k)
    fig, axes = plt.subplots(len(kinds), 1, figsize=(10, 3.2 * len(kinds)), sharex=True, squeeze=False)
    t_ms = df["t"].values * 1e3
    for ax, k in zip(axes[:, 0], kinds):
        for c in [x for x in vars_ if x.startswith(k + ":")]:
            y = df[c].values                       # V, A e J, como no .plt
            ax.plot(t_ms, y, lw=1.1, label=_label(c), drawstyle="steps-post" if k == "s" else "default")
        ax.set_ylabel({"v": "tensão (V)", "i": "corrente (A)", "E": "energia (J)", "s": "estado"}[k])
        ax.legend(loc="upper right", fontsize=8, ncol=3)
    axes[-1, 0].set_xlabel("tempo (ms)")
    if title:
        axes[0, 0].set_title(title)
    fig.tight_layout()
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=150)
    _finish(fig, show)
    return out_png


def can_show():
    """True se o matplotlib tem janela para mostrar figuras."""
    return matplotlib.get_backend().lower() not in ("agg", "pdf", "svg", "ps", "cairo", "template")


def _finish(fig, show):
    """Mostra a figura numa janela sem travar o menu (ou fecha, se não há tela)."""
    if show and can_show():
        plt.ion()                 # a janela continua respondendo enquanto o menu espera
        fig.show()
        plt.pause(0.05)
    else:
        plt.close(fig)


# ---------------------------------------------------------------------------
# gráfico por canais
# ---------------------------------------------------------------------------
UNIT_SCALE = {
    "v": {"kv": 1e-3, "v": 1.0, "mv": 1e-6},
    "i": {"a": 1.0, "ka": 1e-3},
    "E": {"kj": 1e-3, "j": 1.0, "mj": 1e-6},
}
DEFAULT_UNIT = {"v": "V", "i": "A", "E": "J", "s": ""}


def _scale(col, unit, V_base_kV=None):
    kind = col.split(":", 1)[0]
    u = (unit or DEFAULT_UNIT.get(kind, "")).strip().lower()
    if kind == "v" and u == "pu" and V_base_kV:
        return 1.0 / (V_base_kV * 1e3)
    return UNIT_SCALE.get(kind, {}).get(u, 1.0)


def plot_channels(df, spec, out_png, title="", V_base_kV=None, show=False):
    """Um subgráfico por canal, cada um com título, unidade (ylabel: kV, V,
    pu, A, kA, kJ, J) e as séries do canal; janela t_ini..t_fim."""
    sns.set_theme(style="whitegrid", context="notebook")
    chans = [c for c in spec["channels"] if c["vars"]]
    fig, axes = plt.subplots(len(chans), 1, figsize=(10, 2.9 * len(chans)), sharex=True, squeeze=False)
    t = df["t"].values
    sel = np.ones(len(t), bool)
    if spec.get("t_ini") is not None:
        sel &= t >= spec["t_ini"]
    if spec.get("t_fim") is not None:
        sel &= t <= spec["t_fim"]
    for ax, ch in zip(axes[:, 0], chans):
        unit = ch.get("ylabel", "")
        for c in ch["vars"]:
            kind = c.split(":", 1)[0]
            ax.plot(t[sel] * 1e3, df[c].values[sel] * _scale(c, unit, V_base_kV), lw=1.0,
                    label=plt_name(c), drawstyle="steps-post" if kind == "s" else "default")
        ax.set_title(ch.get("title", ""), fontsize=10, loc="left")
        ax.set_ylabel(unit)
        ax.legend(loc="upper right", fontsize=7, ncol=3)
    axes[-1, 0].set_xlabel("tempo (ms)")
    fig.suptitle(title or spec.get("title", ""), fontsize=11)
    fig.tight_layout()
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=150)
    _finish(fig, show)
    return out_png


# ---------------------------------------------------------------------------
# .plt
# ---------------------------------------------------------------------------
def _col_format(x):
    """Formato de uma coluna em campo de 13 caracteres com espaço separador:
    '%13.6f' quando cabe; senão menos decimais; acima de 10^10, '%13.5E'."""
    x = x[np.isfinite(x)]
    m = float(np.abs(x).max()) if x.size else 0.0
    digits = len(str(int(m))) if m >= 1.0 else 1
    dec = min(6, 10 - digits)
    if dec >= 0 and round(m, dec) < 10 ** digits:
        return f"%13.{dec}f"
    if dec - 1 >= 0:
        return f"%13.{dec - 1}f"
    return "%13.5E"


def all_vars(df):
    """Todas as grandezas calculadas pela simulação (sem o tempo e sem rms)."""
    return [c for c in df.columns if c != "t" and not c.endswith(RMS)]


def save_plt(df, vars_, path, f0=60.0, rms=None, keep_order=False):
    """Grava o tempo e as grandezas escolhidas no formato .plt do OpenEMT.
    rms: lista de colunas (v: ou i:) que também ganham <nome>_rms."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    vars_ = list(vars_)
    if rms:
        add_rms(df, rms, f0)
        vars_ += [c + RMS for c in rms if c + RMS in df.columns and c + RMS not in vars_]
    if not keep_order:
        vars_ = _group_rms(vars_, list(df.columns))
    names = [PREFIX + plt_name(c) for c in vars_]
    data = np.column_stack([df["t"].values] + [df[c].values * plt_scale(c) for c in vars_])
    ncol = data.shape[1]
    chunks = [(j, min(j + 6, ncol)) for j in range(0, ncol, 6)]
    colf = [_col_format(data[:, j]) for j in range(ncol)]
    fmts = ["".join(colf[a:b]) + "\n" for a, b in chunks]
    with open(path, "w", encoding="latin-1", newline="\r\n") as f:
        f.write(f"{ncol:5d}\n")
        f.write("Tempo - segundos\n")
        for nm in names:
            f.write(nm + "\n")
        buf = []
        for row in data.tolist():
            buf += [fm % tuple(row[a:b]) for fm, (a, b) in zip(fmts, chunks)]
            if len(buf) > 20000:
                f.write("".join(buf))
                buf = []
        f.write("".join(buf))
    return path


def _group_rms(vars_, columns):
    """Ordem do padrão: tensões, rms das tensões, correntes, rms das
    correntes, energias (total por último), flag_G, estados das chaves,
    faltas e trechos dos para-raios. Dentro de cada grupo, a ordem do
    resultado da simulação."""
    pos = {c: j for j, c in enumerate(columns)}

    def rank(c):
        kind = c.split(":", 1)[0]
        rms = c.endswith(RMS)
        if kind == "s":
            sub = c.split(":")[1]
            kinds = ["flag_G", "fechado", "ativa", "trecho"]
            g = 10 + kinds.index(sub) if sub in kinds else 15
        else:
            g = {"v": 0, "i": 2, "E": 4}[kind] + (1 if rms else 0)
        return g, pos.get(c[:-len(RMS)] if rms else c, 0)
    return sorted(dict.fromkeys(vars_), key=rank)


def read_plt(path):
    """Lê um .plt neste formato. Devolve (nomes, matriz com o tempo na
    coluna 0)."""
    with open(path, "r", encoding="latin-1") as f:
        ncol = int(f.readline())
        f.readline()
        names = [f.readline().strip() for _ in range(ncol - 1)]
        vals = np.array(f.read().split(), float).reshape(-1, ncol)
    return names, vals


# ---------------------------------------------------------------------------
# comparação com um resultado de referência (ATP)
# ---------------------------------------------------------------------------


REF_EXT = (".plt", ".csv")   # formatos aceitos como referência


class Reference:
    """Resultado de referência: t (s) e séries em unidades SI (V, A, J),
    com nome original e chave normalizada (tipo, nome) para o pareamento."""

    def __init__(self, path, t, series, kind):
        self.path, self.t, self.series, self.kind = Path(path), t, series, kind

    @property
    def names(self):
        return list(self.series)


def _read_text(path, v_unit="V", e_unit="J"):
    """.plt no formato do OpenEMT (qualquer prefixo) ou texto com cabeçalho
    (csv com cabeçalho: 1ª coluna = tempo)."""
    path = Path(path)
    with open(path, "r", encoding="latin-1") as f:
        first = f.readline().strip()
    if first.isdigit():                                     # formato .plt
        names, vals = read_plt(path)
        t = vals[:, 0]
        series = {}
        for j, nm in enumerate(names, 1):
            base = nm.split(":", 1)[1] if ":" in nm else nm
            scale = 1.0
            if base.startswith("v_"):
                scale = {"kv": 1e3, "v": 1.0}[v_unit.lower()]
            elif base.startswith("E_") or base.startswith("TOTAL_energia"):
                scale = {"kj": 1e3, "j": 1.0}[e_unit.lower()]
            series[nm] = vals[:, j] * scale
        return t, series
    import pandas as pd
    df = pd.read_csv(path, sep=None, engine="python", comment="#")
    t = df.iloc[:, 0].to_numpy(float)
    series = {}
    for c in df.columns[1:]:
        scale = {"kv": 1e3, "v": 1.0}[v_unit.lower()] if str(c).lower().startswith("v") else 1.0
        series[str(c)] = df[c].to_numpy(float) * scale
    return t, series


def read_reference(path, v_unit="V", e_unit="J"):
    """Lê .plt (formato OpenEMT, qualquer prefixo) ou .csv. Devolve Reference.
    v_unit/e_unit: unidade das tensões/energias no arquivo."""
    path = Path(path)
    if path.suffix.lower() not in REF_EXT:
        raise ValueError(f"{path.name}: use um arquivo {' ou '.join(REF_EXT)}")
    t, series = _read_text(path, v_unit, e_unit)
    return Reference(path, t, series, path.suffix.lower()[1:])


def _norm(name):
    """Chave comparável: ('v', 'V06A'), ('i', 'DJ_V06-V07_Fase_A'), ..."""
    nm = name.split("#")[0]
    if nm.startswith(PREFIX):
        nm = nm[len(PREFIX):]
    elif ":" in nm and nm.split(":", 1)[0] not in ("v", "i", "E", "s", "vb", "x"):
        nm = nm.split(":", 1)[1]                            # outro prefixo, ex. 'ATP:'
    if ":" in nm:                                           # coluna interna
        kind, rest = nm.split(":", 1)
        return kind, rest.replace(":", "_Fase_").upper()
    for k in ("v_", "i_", "E_"):
        if nm.startswith(k):
            return k[0], nm[2:].upper()
    return "x", nm.upper()


def _keys(col):
    """Chaves de uma coluna do OpenEMT para achar o par na referência."""
    return [_norm(plt_name(col))]


def auto_pairs(df, ref):
    """Pares (coluna do OpenEMT, série da referência) pelo nome: v_<nó> com
    a tensão do nó, i_<chave>... com a corrente da chave, E_, flag_G etc."""
    idx = {}
    for nm in ref.names:
        idx.setdefault(_norm(nm), nm)
    pairs = []
    for c in df.columns:
        if c == "t":
            continue
        for key in _keys(c):
            if key in idx:
                pairs.append((c, idx[key]))
                break
    return pairs


def compare_stats(df, ref, pairs, t_ini=None, t_fim=None):
    """Máximos, maior diferença e diferença rms de cada par, na grade do
    OpenEMT (a referência é interpolada)."""
    import pandas as pd
    t = df["t"].values
    sel = np.ones(len(t), bool)
    if t_ini is not None:
        sel &= t >= t_ini
    if t_fim is not None:
        sel &= t <= t_fim
    sel &= (t >= ref.t[0]) & (t <= ref.t[-1])
    rows = []
    for c, r in pairs:
        a = df[c].values[sel]
        b = np.interp(t[sel], ref.t, ref.series[r])
        d = a - b
        peak = max(np.abs(b).max(), 1e-30)
        rows.append({"OpenEMT": plt_name(c), "referencia": r, "max_OpenEMT": np.abs(a).max(),
                     "max_ref": np.abs(b).max(), "dif_max": np.abs(d).max(),
                     "dif_rms": float(np.sqrt(np.mean(d ** 2))), "dif_max_pct_pico_ref": 100 * np.abs(d).max() / peak})
    return pd.DataFrame(rows)


def plot_compare(df, ref, pairs, out_png, modes=("sobrepor", "diferenca"), t_ini=None, t_fim=None,
                 title="", show=False):
    """Um bloco por par: 'sobrepor' (OpenEMT e referência juntos) e/ou
    'diferenca' (OpenEMT − referência). Unidades de exibição: V, A, J."""
    sns.set_theme(style="whitegrid", context="notebook")
    rows = len(pairs) * len(modes)
    fig, axes = plt.subplots(rows, 1, figsize=(10, 2.6 * rows), sharex=True, squeeze=False)
    t = df["t"].values
    sel = np.ones(len(t), bool)
    if t_ini is not None:
        sel &= t >= t_ini
    if t_fim is not None:
        sel &= t <= t_fim
    rsel = np.ones(len(ref.t), bool)
    if t_ini is not None:
        rsel &= ref.t >= t_ini
    if t_fim is not None:
        rsel &= ref.t <= t_fim
    k = 0
    for c, r in pairs:
        sc = _scale(c, "")
        unit = DEFAULT_UNIT.get(c.split(":")[0], "")
        for mode in modes:
            ax = axes[k, 0]
            k += 1
            if mode == "sobrepor":
                ax.plot(ref.t[rsel] * 1e3, ref.series[r][rsel] * sc, lw=1.6, color="0.65", label=f"ref: {r}")
                ax.plot(t[sel] * 1e3, df[c].values[sel] * sc, lw=0.9, label=f"OpenEMT: {plt_name(c)}")
                ax.set_title(f"{plt_name(c)}  ×  {r}", fontsize=9, loc="left")
            else:
                b = np.interp(t[sel], ref.t, ref.series[r])
                ax.plot(t[sel] * 1e3, (df[c].values[sel] - b) * sc, lw=0.9, color="C3", label="OpenEMT − ref")
                ax.set_title(f"diferença: {plt_name(c)}", fontsize=9, loc="left")
            ax.set_ylabel(unit)
            ax.legend(loc="upper right", fontsize=7)
    axes[-1, 0].set_xlabel("tempo (ms)")
    fig.suptitle(title or f"OpenEMT × {ref.path.name}", fontsize=11)
    fig.tight_layout()
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=150)
    _finish(fig, show)
    return out_png
