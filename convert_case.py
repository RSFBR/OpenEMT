"""
convert_case.py
Converte casos no formato "simulacao / curvas / disjuntores / para_raios /
faltas / saidas" para o formato de caso do OpenEMT. load_case faz a
conversão sozinho quando encontra esse formato; este módulo também pode
gravar a versão convertida:

    python convert_case.py entrada.json saida.json

Unidades do formato de origem: curvas em V e A, energias em kJ, tensões de
saída em kV, correntes em A (ou kA, quando o gráfico pede).

Regras da conversão (nada é específico de um caso):
- uma linha [a, b] com disjuntores nas extremidades é religada aos
  terminais L<a><b> (lado a) e L<b><a> (lado b), em que <a> e <b> são os
  dígitos finais dos nomes das barras (V06, V07 -> L0607 e L0706); sem
  dígitos, usa-se L_<a>_<b>
- o disjuntor da extremidade e vai da barra e ao terminal do seu lado e se
  chama DJ_<e>-<outra>
- para-raios e faltas com "terminal_linha" ficam no terminal do lado da
  "barra"; sem "terminal_linha", na própria barra
- falta sem "fim" é permanente
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FAULT_TYPES = {
    "fase-terra": lambda f: (f.get("fases") or "A") + "G",
    "fase_terra": lambda f: (f.get("fases") or "A") + "G",
    "bifasico": lambda f: f.get("fases") or "BC",
    "fase-fase": lambda f: f.get("fases") or "BC",
    "bifasico_terra": lambda f: (f.get("fases") or "BC") + "G",
    "fase-fase-terra": lambda f: (f.get("fases") or "BC") + "G",
    "trifasico": lambda f: "ABCG",
    "trifasico_terra": lambda f: "ABCG",
    "trifasico_puro": lambda f: "ABC",
}


def is_legacy(data):
    return isinstance(data, dict) and "simulacao" in data


def _digits(bus):
    m = re.search(r"(\d+)$", bus)
    return m.group(1) if m else None


def terminal_node(line, end):
    """Nome do terminal da linha [a, b] do lado da barra end."""
    a, b = line
    other = b if end == a else a
    da, db = _digits(end), _digits(other)
    return f"L{da}{db}" if da and db else f"L_{end}_{other}"


def _where(item):
    """Barra (prefixo dos nós) de um para-raios, falta ou ponto de medição."""
    if item.get("terminal_linha"):
        return terminal_node(item["terminal_linha"], item["barra"])
    return item["barra"]


def _phases(item, default="ABC"):
    return list(item.get("fases") or default)


def convert_case(src):
    sim = src.get("simulacao", {})
    out = {"descricao": ""}
    if sim.get("arquivo_atp"):
        out["atp"] = sim["arquivo_atp"]
    if sim.get("dt"):
        out["dt"] = sim["dt"]
    if sim.get("tmax"):
        out["t_max"] = sim["tmax"]
    if sim.get("maxit_pr"):
        out["maxit_pr"] = sim["maxit_pr"]
    for k_src, k_dst in (("V_base_kV", "V_base_kV"), ("v_base_kV", "V_base_kV"),
                         ("v_base_fase_fase_kV", "V_nom_ff_kV"), ("v_base_fase_terra_kV", "V_nom_ft_kV")):
        if sim.get(k_src):
            out[k_dst] = sim[k_src]
    if src.get("saidas", {}).get("decimar"):
        out["save_every"] = int(src["saidas"]["decimar"])
    if "plt" in src.get("saidas", {}):
        out["saidas_plt"] = bool(src["saidas"]["plt"])

    # ---- disjuntores nas extremidades das linhas ----------------------
    dj = src.get("disjuntores", {})
    reconnect, breakers = [], []
    for ln in dj.get("linhas", []):
        a, b = ln["linha"]
        repl = {}
        for end, spec in ln.get("extremidades", {}).items():
            other = b if end == a else a
            term = terminal_node([a, b], end)
            repl[end] = term
            phs = list(spec.get("fases", {}).keys()) or list("ABC")
            fases = spec.get("fases", {})
            cmds = []
            for key, cmd in (("abre", "open"), ("fecha", "close")):
                times = [fases[p].get(key) for p in phs]
                if any(t is not None for t in times):
                    times = [t if t is not None else 1e9 for t in times]
                    cmds.append([cmd, times[0] if len(set(times)) == 1 else times])
            cmds.sort(key=lambda c: min(c[1]) if isinstance(c[1], list) else c[1])
            bk = {"name": f"DJ_{end}-{other}", "bus_from": end, "bus_to": term, "phases": "".join(phs),
                  "closed0": spec.get("fechado_inicial", True), "commands": cmds}
            if dj.get("Ron") is not None:
                bk["R_on"] = dj["Ron"]
            if dj.get("Roff") is not None:
                bk["R_off"] = dj["Roff"]
            if dj.get("Imar") is not None:
                bk["I_margin"] = dj["Imar"]
            breakers.append(bk)
        reconnect.append({"buses": [a, b], "replace": repl})
    if reconnect:
        out["reconnect"] = reconnect
    if breakers:
        out["breakers"] = breakers

    # ---- para-raios ----------------------------------------------------
    curves = src.get("curvas", {})
    prs = []
    for pr in src.get("para_raios", []):
        cv = curves[pr["curva"]]
        bus = _where(pr)
        prs.append({"name": pr["nome"], "nodes": [bus + p for p in _phases(pr)],
                    "V_unit": "V", "V": cv["V"], "I_A": cv["I"]})
    if prs:
        out["arresters"] = prs

    # ---- faltas --------------------------------------------------------
    faults = []
    for f in src.get("faltas", []):
        tipo = f.get("tipo", "fase-terra")
        if tipo not in FAULT_TYPES:
            raise ValueError(f"falta {f.get('nome')}: tipo '{tipo}' desconhecido ({sorted(FAULT_TYPES)})")
        ff = {"name": f["nome"], "bus": _where(f), "type": FAULT_TYPES[tipo](f),
              "R_f": f.get("Rfault", 0.01), "t_fault": f["inicio"]}
        if f.get("fim") is not None:
            ff["t_clear"] = f["fim"]
        if f.get("Rterra") is not None:
            ff["R_g"] = f["Rterra"]
        faults.append(ff)
    if faults:
        out["faults"] = faults

    # ---- saídas: grupos -> padrões de nomes do .plt ----------------------
    groups, plt_vars, rms_vars = {}, [], []
    for arq in src.get("saidas", {}).get("arquivos", []):
        pats = _group_patterns(arq, out)
        groups[arq["nome"]] = {"patterns": pats, "grandeza": arq.get("grandeza"), "modo": arq.get("modo")}
        plt_vars += [p for p in pats if p not in plt_vars]
        if arq.get("modo") == "rms":
            rms_vars += [_rms_base(p) for p in pats if _rms_base(p) not in rms_vars]
    if plt_vars:
        out["plt_vars"] = plt_vars
    if rms_vars:
        out["rms_vars"] = rms_vars

    # ---- gráficos com canais --------------------------------------------
    plots = []
    for g in src.get("saidas", {}).get("graficos", []):
        chans = []
        for ch in g.get("canais", []):
            series = []
            for sr in ch.get("series", []):
                series += _series_patterns(sr, groups)
            chans.append({"title": ch.get("titulo", ""), "ylabel": ch.get("ylabel", ""), "vars": series})
        p = {"name": g.get("nome"), "title": g.get("titulo", g.get("nome", "")), "channels": chans}
        if g.get("t_ini") is not None:
            p["t_ini"] = g["t_ini"]
        if g.get("t_fim") is not None:
            p["t_fim"] = g["t_fim"]
        plots.append(p)
    if plots:
        out["plots"] = plots
    out["descricao"] = describe(out)
    return out


def describe(case):
    """Resumo legível do caso convertido."""
    parts = []
    for f in case.get("faults", []):
        fim = f"{f['t_clear'] * 1e3:g} ms" if f.get("t_clear") is not None else "permanente"
        parts.append(f"falta {f['type']} {f['name']} em {f['bus']}, R_f = {f['R_f']:g} ohm, "
                     f"de {f['t_fault'] * 1e3:g} ms a {fim}")
    for bk in case.get("breakers", []):
        ops = []
        for cmd, tt in bk["commands"]:
            tt = tt if isinstance(tt, list) else [tt]
            txt = "/".join(f"{x * 1e3:g}" for x in tt) if len(set(tt)) > 1 else f"{tt[0] * 1e3:g}"
            ops.append(f"{'abre' if cmd == 'open' else 'fecha'} {txt} ms")
        parts.append(f"{bk['name']} ({bk['bus_from']} -> {bk['bus_to']}): " + ", ".join(ops))
    for pr in case.get("arresters", []):
        parts.append(f"para-raios {pr['name']} em {pr['nodes'][0][:-1]}")
    return "; ".join(parts)


def _rms_base(pattern):
    """'v_V06A_rms' -> 'v_V06A' (base para o cálculo do rms)."""
    return pattern[:-4] if pattern.endswith("_rms") else pattern


def _group_patterns(arq, case):
    """Padrões (nomes do .plt, com * e ?) de um grupo de saída."""
    g, modo = arq.get("grandeza"), arq.get("modo", "instantaneo")
    suf = "_rms" if modo == "rms" else ""
    pats = []
    if g == "tensao":
        for pt in arq.get("pontos", []):
            bus = _where(pt)
            pats += [f"v_{bus}{p}{suf}" for p in _phases(pt)]
        return pats
    for el in arq.get("elementos", []):
        tipo = el.get("tipo")
        if g == "corrente" and tipo == "disjuntor":
            names = _breaker_names(el, case)
            pats += [f"i_{nm}_Fase_{p}{suf}" for nm in names for p in _phases(el)]
        elif g == "corrente" and tipo == "para_raios":
            pats += [f"i_{_pr_names(el, case)}*{suf}"]
        elif g == "corrente" and tipo == "falta":
            fl = [f["name"] for f in case.get("faults", [])] if not el.get("nome") else [el["nome"]]
            pats += [f"i_{nm}_Fase_*{suf}" for nm in fl]
        elif g == "energia" and tipo == "para_raios":
            pats += [f"E_{_pr_names(el, case)}*"]
        elif g == "estado":
            if tipo == "disjuntor":
                pats += ["fechado_*"]
            elif tipo == "falta":
                pats += ["ativa_*"]
            elif tipo == "para_raios":
                pats += ["trecho_*"]
    if g == "energia" and arq.get("total"):
        pats.append("TOTAL_energia")
    if g == "estado" and arq.get("flag_G"):
        pats.insert(0, "flag_G")
    return pats


def _breaker_names(el, case):
    if el.get("extremidade") and el.get("linha"):
        a, b = el["linha"]
        e = el["extremidade"]
        return [f"DJ_{e}-{b if e == a else a}"]
    return [bk["name"] for bk in case.get("breakers", [])]


def _pr_names(el, case):
    return el.get("nome") or ""


def _series_patterns(sr, groups):
    """Uma série de gráfico -> padrões de nomes do .plt."""
    if isinstance(sr, dict):
        return list(sr.get("colunas", []))
    if ":" not in sr:
        return list(groups.get(sr, {}).get("patterns", [sr]))
    grp, pat = sr.split(":", 1)
    info = groups.get(grp, {})
    return [{"within": list(info.get("patterns", [])), "glob": pat}]


def dumps(case):
    """JSON indentado, com listas de números numa linha só."""
    txt = json.dumps(case, indent=2, ensure_ascii=False)
    return re.sub(r"\[\s*([-0-9.eE+,\s\"A-Za-z_]*?)\s*\]",
                  lambda m: "[" + ", ".join(x.strip() for x in m.group(1).split(",")) + "]"
                  if "\n" in m.group(0) and "{" not in m.group(0) else m.group(0), txt)


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 1
    src = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    out = convert_case(src) if is_legacy(src) else src
    Path(argv[1]).write_text(dumps(out), encoding="utf-8")
    print(f"gravado {argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
