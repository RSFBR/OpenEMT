"""
OpenEMT.py
Script principal. Cria as pastas, mostra a abertura e conduz as etapas da
simulação, cada uma com seu menu (Avançar com confirmação, Voltar ao menu
anterior, Ajuda, Sair). Pastas: ATP, case, cards, PLT (.plt único de cada
caso), CSV (.csv), PNG (.png) e debug. Voltar não apaga arquivos; quando uma etapa roda de
novo, ela reescreve os próprios resultados (cards, fluxo, resumo, debug e
gráficos daquele caso).

Uso interativo:   python OpenEMT.py
Uso em lote:      python OpenEMT.py --batch ATP/caso.atp case/caso.json --start steady --debug
"""
import argparse
import contextlib
import io
import re
import time
import shutil
import sys
from pathlib import Path


import interface as ui
from atpcard import atp2card, load_case, validate_atp
from bibliografy import print_bibliography
from debbug import DebugLogger, NullLogger
from fluxo_pot import power_flow_report, solve_steady
from help import show_help
from model_emt import BergeronLine, load_models
from plot import (REF_EXT, RMS, _group_rms, add_rms, all_vars, auto_pairs, case_plots, compare_stats, groups, match_vars, plot_channels,
                  plot_compare, plot_results, plt_name, read_reference, save_plt, select_vars, suggest_plots)
from transient import run_transient, summarize

BASE = Path(__file__).resolve().parent
FOLDERS = {"ATP": "arquivos .atp", "case": "casos .json", "PLT": "resultados .plt",
           "CSV": "relatórios e comparações .csv", "PNG": "figuras .png",
           "cards": "cards extraídos em .json", "debug": "registros do modo debug"}


def create_folders(base=BASE):
    paths = {}
    for name in FOLDERS:
        p = base / name
        p.mkdir(exist_ok=True)
        paths[name] = p
    return paths


# ---------------------------------------------------------------------------
# opção Voltar: limpa só o estado em memória; os arquivos gravados ficam
# ---------------------------------------------------------------------------
def clear_stage(i, ctx, paths):
    if i == 0:
        for k in ("atp", "case_path", "case_cfg", "case_name", "cards_dir", "validation"):
            ctx.pop(k, None)
    elif i == 1:
        ctx.pop("circuit", None)
    elif i == 2:
        for k in ("start_mode", "V0", "flow"):
            ctx.pop(k, None)
    elif i == 3:
        c = ctx.get("circuit")
        if c is not None and "params0" in ctx:
            c.dt, c.t_max = ctx.pop("params0")
    elif i == 4:
        for k in ("result", "stats", "summary"):
            ctx.pop(k, None)


def fresh_dir(path):
    """Pasta de saída de uma execução: se já existir, o conteúdo antigo é
    substituído (cada etapa reescreve os próprios resultados)."""
    path = Path(path)
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


def remove_plots(paths, stem):
    """Remove as figuras e a comparação de uma rodada anterior do caso
    (e .plt parciais <stem>_NN.plt de versões antigas)."""
    pats = [(paths["PNG"], f"{stem}_[0-9][0-9].png"), (paths["PNG"], f"{stem}_comp_[0-9][0-9].png"),
            (paths["CSV"], f"{stem}_comparacao.csv"), (paths["PLT"], f"{stem}_[0-9][0-9].plt")]
    for folder, pat in pats:
        for f in Path(folder).glob(pat):
            f.unlink()


# ---------------------------------------------------------------------------
# etapas
# ---------------------------------------------------------------------------
def stage_files(ctx, paths):
    while True:
        atps = sorted(paths["ATP"].glob("*.atp"))
        if not atps:
            print(f"\nNenhum .atp em {paths['ATP']}. Copie os arquivos para essa pasta.")
            r = ui.menu_select(["Procurar de novo"], "ETAPA 1 · ARQUIVOS", "files")
            if r == ui.BACK:
                return "back"
            continue
        r = ui.menu_select([a.name for a in atps], "ETAPA 1 · ESCOLHA O ARQUIVO .ATP", "files")
        if r == ui.BACK:
            return "back"
        atp = atps[r]
        cases = sorted(paths["case"].glob("*.json"))
        r2 = ui.menu_select([c.name for c in cases] + ["Sem caso (só o .atp)"],
                            f"ETAPA 1 · ESCOLHA O CASO PARA {atp.name}", "files")
        if r2 == ui.BACK:
            continue
        case_path = cases[r2] if r2 < len(cases) else None
        case_name = atp.stem + ("" if case_path is None else "_" + case_path.stem)
        if not ui.confirm_action(f"Extrair os cards de {atp.name} com o caso "
                                 f"{case_path.name if case_path else '(nenhum)'}?"):
            continue
        cards_dir = fresh_dir(paths["cards"] / case_name)
        cards = atp2card(atp, cards_dir)
        rep = validate_atp(atp, cards_dir)
        cfg = load_case(case_path)
        ctx.update(atp=atp, case_path=case_path, case_cfg=cfg, case_name=case_name,
                   cards_dir=cards_dir, validation=rep)
        if cfg.get("atp") and Path(cfg["atp"]).name != atp.name:
            print(f"aviso: o caso indica {cfg['atp']}, mas foi escolhido {atp.name}")
        print(f"\nCards gravados em {cards_dir}:")
        for k, v in rep["contagem"].items():
            print(f"  {k:10s} {v}")
        print("Validação (reconstrução do .atp):", "OK" if rep["ok"] else "DIVERGÊNCIAS")
        for d in rep["divergencias"]:
            print("  -", d)
        for w in cards["warnings"]:
            print("  aviso:", w)
        return "next"


def stage_models(ctx, paths):
    c = load_models(ctx["cards_dir"], ctx["case_cfg"])
    c.name = ctx["case_name"]
    ctx["circuit"] = c
    import pandas as pd
    while True:
        print(f"\n{len(c.elements)} elementos, {len(c.sources)} fontes, {c.n} nós")
        print(f"base de tensão: {c.V_base:.5f} kV de pico ({c.V_base_origem})" if c.V_base
              else f"base de tensão: não definida ({c.V_base_origem})")
        ui.print_table(pd.DataFrame(c.summary_rows()))
        for w in c.warnings:
            print("  aviso:", w)
        r = ui.menu_select(["Confirmar os modelos e avançar", "Ver parâmetros das linhas"],
                           "ETAPA 2 · REVISAR MODELOS", "models")
        if r == ui.BACK:
            return "back"
        if r == 1:
            for ln in c.of_kind(BergeronLine):
                print(f"\n{ln.name}: {ln.length:g} (unid. de comprimento)")
                for j in range(ln.p):
                    print(f"  modo {j}: Zc = {ln.Zc[j]:.2f} ohm, τ = {ln.tau[j] * 1e3:.4f} ms, "
                          f"R = {ln.R[j]:.3f} ohm")
            continue
        if ui.confirm_action("Confirmar os modelos?"):
            return "next"


def stage_start(ctx, paths):
    c = ctx["circuit"]
    while True:
        r = ui.menu_select(["Alt. 1: regime permanente (fluxo de potência trifásico)",
                            "Alt. 2: regime transitorio (históricos em zero)"],
                           "ETAPA 3 · TIPO DE INÍCIO", "start")
        if r == ui.BACK:
            return "back"
        if r == 1:
            if ui.confirm_action("Iniciar a frio?"):
                ctx.update(start_mode="transient", V0=None)
                return "next"
            continue
        if not ui.confirm_action("Calcular o fluxo de potência?"):
            continue
        V, Y = solve_steady(c)
        rep = power_flow_report(c, V, Y)
        ctx.update(start_mode="steady", V0=V, flow=rep)
        for k, df in rep.items():
            print(f"\n{k.upper()}")
            ui.print_table(df)
            df.to_csv(paths["CSV"] / f"{ctx['case_name']}_fluxo_{k}.csv", index=False)
        return "next"


def stage_params(ctx, paths):
    c = ctx["circuit"]
    ctx.setdefault("params0", (c.dt, c.t_max))
    taus = [float(ln.tau.min()) for ln in c.of_kind(BergeronLine)]
    while True:
        print(f"\nΔt = {c.dt:g} s   t_max = {c.t_max:g} s   passos = {int(round(c.t_max / c.dt))}")
        if taus:
            print(f"menor tempo de trânsito das linhas: {min(taus) * 1e3:.4f} ms")
        r = ui.menu_select(["Manter e avançar", "Editar Δt", "Editar t_max"], "ETAPA 4 · PARÂMETROS", "params")
        if r == ui.BACK:
            return "back"
        if r == 1:
            c.dt = ui.ask_float("Δt (s)", c.dt)
        elif r == 2:
            c.t_max = ui.ask_float("t_max (s)", c.t_max)
        elif taus and c.dt > min(taus):
            print("Δt maior que o tempo de trânsito de uma linha; reduza Δt.")
        elif ui.confirm_action("Manter estes parâmetros?"):
            return "next"


def stage_run(ctx, paths):
    c = ctx["circuit"]
    cfg = ctx["case_cfg"]
    while True:
        r = ui.menu_select(["Normal", "Debug (grava G, log de estados da G, eventos e históricos)"],
                           "ETAPA 5 · MODO DE EXECUÇÃO", "run")
        if r == ui.BACK:
            return "back"
        if not ui.confirm_action(f"Simular {ctx['case_name']} até {c.t_max:g} s?"):
            continue
        dbg_dir = paths["debug"] / ctx["case_name"]
        logger = DebugLogger(fresh_dir(dbg_dir), every=cfg.get("debug_every", 10)) if r == 1 else NullLogger()
        df, stats = run_transient(c, ctx["start_mode"], ctx.get("V0"), logger,
                                  progress=ui.print_process_bar, save_every=cfg.get("save_every", 1),
                                  report=print)
        tab, prs = summarize(c, df)
        logger.write_summary({"estatisticas": stats, "tensoes_maximas": tab, "para_raios": prs})
        logger.close()
        ctx.update(result=df, stats=stats, summary=(tab, prs))
        print(f"\n{stats['passos']} passos em {stats['tempo_execucao_s']:.1f} s; "
              f"{stats['eventos']} eventos; G refatorada {stats['refatoracoes']} vezes")
        print("\nMaiores tensões")
        ui.print_table(tab.head(12))
        if len(prs):
            print("\nPara-raios")
            ui.print_table(prs)
        tab.to_csv(paths["CSV"] / f"{ctx['case_name']}_resumo_tensoes.csv", index=False)
        if len(prs):
            prs.to_csv(paths["CSV"] / f"{ctx['case_name']}_resumo_para_raios.csv", index=False)
        save_full_plt(df, c, cfg, paths, ctx["case_name"])
        if r == 1:
            print(f"Debug gravado em {dbg_dir}")
        return "next"


def compute_case_rms(df, circuit, cfg):
    """Calcula as colunas rms pedidas em 'rms_vars' (janela de um ciclo)."""
    base, _ = match_vars(df, cfg.get("rms_vars", []))
    base = [c for c in base if c.split(":")[0] in ("v", "i")]
    if base:
        add_rms(df, base, circuit.f0)
    return base


def save_full_plt(df, circuit, cfg, paths, name, quiet=False):
    """Grava o .plt único do caso, PLT/<caso>.plt, com todas as grandezas
    calculadas e todos os rms já calculados (os de 'rms_vars' e os pedidos
    nos gráficos). 'plt_vars' no caso só define a ordem: essas grandezas
    vêm primeiro, na ordem dada; as demais seguem a ordem padrão."""
    compute_case_rms(df, circuit, cfg)
    rms = [c for c in df.columns if c.endswith(RMS)]
    order = _group_rms(all_vars(df) + rms, list(df.columns))
    if cfg.get("plt_vars"):
        first, miss = match_vars(df, cfg["plt_vars"], include_rms=True)
        if not quiet:
            for m in miss:
                print("aviso: plt_vars sem coluna:", m)
        order = list(dict.fromkeys(first + order))
    path = save_plt(df, order, paths["PLT"] / f"{name}.plt", circuit.f0, keep_order=True)
    if not quiet:
        print(f".plt do caso ({len(order)} variáveis, {len(rms)} delas rms) gravado em {path}")
    return path


def make_plot(df, circuit, spec, n, paths, name, show=False):
    """Gera PNG/<caso>_NN.png de um gráfico. Com 'channels', um subgráfico
    por canal; senão, um por tipo de grandeza. Os rms pedidos entram no
    DataFrame e, portanto, no .plt único do caso."""
    png = paths["PNG"] / f"{name}_{n:02d}.png"
    if spec.get("channels"):
        plot_channels(df, spec, png, f"{name}: {spec['title']}", circuit.V_base, show=show)
    else:
        rms = spec.get("rms", [])
        if rms:
            add_rms(df, rms, circuit.f0)
        shown = list(spec["vars"]) + [c + RMS for c in rms if c + RMS in df.columns]
        plot_results(df, shown, png, f"{name}: {spec['title']}", circuit.V_base, show=show)
    print(f"  {png.name}: {spec['title']}")
    return png


def n_rms(df):
    return sum(1 for c in df.columns if c.endswith(RMS))


COMPARE_MODES = {0: ("sobrepor", "diferenca"), 1: ("sobrepor",), 2: ("diferenca",)}


def run_compare(df, circuit, ref, pairs, paths, name, modes, t_ini=None, t_fim=None, first=1,
                show=False, per_fig=4):
    """Gera PNG/<caso>_comp_NN.png (até per_fig pares por figura) e
    CSV/<caso>_comparacao.csv com máximos e diferenças."""
    n = first
    for j in range(0, len(pairs), per_fig):
        png = paths["PNG"] / f"{name}_comp_{n:02d}.png"
        plot_compare(df, ref, pairs[j:j + per_fig], png, modes, t_ini, t_fim,
                     f"{name}: OpenEMT × {ref.path.name}", show=show)
        print(f"  {png.name}: " + ", ".join(plt_name(c) for c, _ in pairs[j:j + per_fig]))
        n += 1
    st = compare_stats(df, ref, pairs, t_ini, t_fim)
    st.to_csv(paths["CSV"] / f"{name}_comparacao.csv", index=False)
    ui.print_table(st)
    print(f"Estatísticas em {paths['CSV'] / (name + '_comparacao.csv')}")
    return n


def reference_files(paths):
    """Referências aceitas: .plt na pasta PLT e .csv na pasta CSV (sem os
    .csv que o próprio OpenEMT grava)."""
    skip = ("_comparacao.csv", "_fluxo_", "_resumo_")
    files = sorted(paths["PLT"].glob("*.plt")) + sorted(paths["CSV"].glob("*.csv"))
    return [f for f in files if f.suffix.lower() in REF_EXT and not any(x in f.name for x in skip)]


def resolve_reference(arquivo, paths):
    """Caminho da referência do modo em lote: o .plt tem de estar em PLT/ e
    o .csv em CSV/ (só o nome do arquivo é usado)."""
    p = Path(arquivo)
    ext = p.suffix.lower()
    if ext not in REF_EXT:
        raise SystemExit(f"comparacao: {p.name} deve ser {' ou '.join(REF_EXT)}")
    folder = paths["PLT"] if ext == ".plt" else paths["CSV"]
    q = folder / p.name
    if not q.exists():
        raise SystemExit(f"comparacao: {p.name} não está em {folder}")
    return q


def _pick_reference(paths):
    files = reference_files(paths)
    if not files:
        print(f"Nenhum arquivo de referência: coloque o .plt em {paths['PLT']} ou o .csv em {paths['CSV']}.")
        return None
    r = ui.menu_select([f"{f.parent.name}/{f.name}" for f in files], "ARQUIVO DE REFERÊNCIA (ATP)", "plot")
    if r == ui.BACK:
        return None
    path = files[r]
    r2 = ui.menu_select(["V (e energia em J): .plt do OpenEMT e saída do ATP",
                         "kV (e energia em kJ): .plt de versões antigas do OpenEMT"],
                        f"UNIDADE DAS TENSÕES EM {path.name}", "plot", allow_back=False)
    v_unit = "V" if r2 == 0 else "kV"
    try:
        ref = read_reference(path, v_unit=v_unit, e_unit="kJ" if v_unit == "kV" else "J")
    except Exception as exc:
        print(f"Não foi possível ler {path.name}: {exc}")
        return None
    print(f"{path.name}: {len(ref.names)} séries, de {ref.t[0]:g} a {ref.t[-1]:g} s")
    return ref


def stage_compare(df, circuit, paths, name, state):
    """Menu da comparação: arquivo, pares de variáveis, tipo de gráfico e janela."""
    ref = _pick_reference(paths)
    if ref is None:
        return
    auto = auto_pairs(df, ref)
    chosen = []
    while True:
        opts = [f"{plt_name(c)}  <->  {r}" for c, r in auto]
        opts += ["Todos os pares automáticos", "Escolher um par manualmente", "Concluir a seleção"]
        r = ui.menu_select(opts, f"PARES OpenEMT <-> REFERÊNCIA ({len(chosen)} escolhidos)", "plot")
        if r == ui.BACK:
            return
        if r < len(auto):
            if auto[r] not in chosen:
                chosen.append(auto[r])
        elif r == len(auto):
            chosen += [p for p in auto if p not in chosen]
        elif r == len(auto) + 1:
            g = groups(df)
            names_g = list(g)
            r1 = ui.menu_select(names_g, "GRUPO DA VARIÁVEL DO OpenEMT", "plot")
            if r1 == ui.BACK:
                continue
            cols = g[names_g[r1]]
            r2 = ui.menu_select([plt_name(x) for x in cols], "VARIÁVEL DO OpenEMT", "plot")
            if r2 == ui.BACK:
                continue
            r3 = ui.menu_select(ref.names, "SÉRIE DA REFERÊNCIA", "plot")
            if r3 == ui.BACK:
                continue
            pair = (cols[r2], ref.names[r3])
            if pair not in chosen:
                chosen.append(pair)
        else:
            break
    if not chosen:
        print("Nenhum par escolhido.")
        return
    rm = ui.menu_select(["Sobrepor e diferença", "Só sobrepor", "Só diferença"], "TIPO DE GRÁFICO", "plot",
                        allow_back=False)
    rw = ui.menu_select(["Simulação inteira", "Escolher t_ini e t_fim"], "JANELA DE TEMPO", "plot",
                        allow_back=False)
    t_ini = t_fim = None
    if rw == 1:
        t_ini = ui.ask_float("t_ini (s)", float(df["t"].iloc[0]), allow_zero=True)
        t_fim = ui.ask_float("t_fim (s)", float(df["t"].iloc[-1]))
    if not ui.confirm_action(f"Comparar {len(chosen)} par(es) com {ref.path.name}?"):
        return
    if not state.get("cleaned"):
        remove_plots(paths, name)
        state["cleaned"] = True
    state["comp"] = run_compare(df, circuit, ref, chosen, paths, name, COMPARE_MODES[rm], t_ini, t_fim,
                                first=state.get("comp", 1), show=matplotlib_interactive())


def stage_plot(ctx, paths):
    df = ctx["result"]
    c = ctx["circuit"]
    name = ctx["case_name"]
    cfg = ctx["case_cfg"]
    state = {"n": 0}

    def emit(specs):
        if not state.get("cleaned"):   # primeira figura desta rodada: substitui as da rodada anterior
            remove_plots(paths, name)
            state["cleaned"] = True
        n0 = n_rms(df)
        for sp in specs:
            state["n"] += 1
            make_plot(df, c, sp, state["n"], paths, name, show=matplotlib_interactive())
        print(f"Gráficos gravados em {paths['PNG']}")
        if n_rms(df) > n0:             # rms novos: o .plt único do caso é regravado com eles
            path = save_full_plt(df, c, cfg, paths, name, quiet=True)
            print(f"{path.name} regravado com {n_rms(df) - n0} rms novos")

    while True:
        from_case, warns = case_plots(df, cfg)
        opts, keys = [], []
        if from_case:
            opts.append(f"Gráficos do caso .json ({len(from_case)})")
            keys.append("case")
        opts += ["Gráficos sugeridos", "Escolher as grandezas", "Comparar com resultado do ATP (.plt, .csv)",
                 "Concluir e voltar ao menu principal"]
        keys += ["suggest", "manual", "compare", "done"]
        r = ui.menu_select(opts, "ETAPA 6 · GRÁFICOS", "plot")
        if r == ui.BACK:
            return "back"
        key = keys[r]
        if key == "done":
            return "done"
        if key == "compare":
            stage_compare(df, c, paths, name, state)
            continue
        if key == "case":
            for w in warns:
                print("  aviso:", w)
            for j, sp in enumerate(from_case, 1):
                print(f"  {j}) {sp['title']} ({len(sp['vars'])} grandezas"
                      + (f", {len(sp['rms'])} rms)" if sp["rms"] else ")"))
            if ui.confirm_action(f"Gerar os {len(from_case)} gráficos do caso?"):
                emit(from_case)
            continue
        if key == "suggest":
            sug = suggest_plots(df, c)
            while True:
                r2 = ui.menu_select([sp["title"] for sp in sug] + ["Todos os sugeridos"],
                                    "GRÁFICOS SUGERIDOS", "plot")
                if r2 == ui.BACK:
                    break
                chosen = sug if r2 == len(sug) else [sug[r2]]
                if ui.confirm_action(f"Gerar {len(chosen)} gráfico(s)?"):
                    emit(chosen)
                    break
            continue
        vars_ = select_vars(df)
        if vars_ == ui.BACK or not vars_:
            if not vars_:
                print("Nenhuma grandeza escolhida.")
            continue
        r3 = ui.menu_select(["Não", "Das tensões escolhidas", "Das correntes escolhidas", "Das tensões e correntes"],
                            "ACRESCENTAR VALORES RMS (janela de um ciclo)?", "plot", allow_back=False)
        kinds = {0: (), 1: ("v:",), 2: ("i:",), 3: ("v:", "i:")}[r3]
        rms = [x for x in vars_ if x.startswith(kinds)] if kinds else []
        if ui.confirm_action(f"Gerar o gráfico de {len(vars_)} grandezas"
                             + (f" (+{len(rms)} rms)?" if rms else "?")):
            emit([{"title": "grandezas escolhidas", "vars": vars_, "rms": rms}])


def matplotlib_interactive():
    from plot import can_show
    return can_show()


STAGES = [stage_files, stage_models, stage_start, stage_params, stage_run, stage_plot]


def run_pipeline(paths):
    ctx = {}
    i = 0
    while 0 <= i < len(STAGES):
        r = STAGES[i](ctx, paths)
        if r == "next":
            i += 1
        elif r == "done":
            return
        elif r == "back":
            i -= 1
            if i >= 0:
                clear_stage(i, ctx, paths)
                print("Voltando à etapa anterior (os arquivos gravados continuam lá até a etapa rodar de novo).")


# ---------------------------------------------------------------------------
# lote no menu: um .atp, vários casos em sequência, só o .plt de cada caso
# ---------------------------------------------------------------------------
def cases_for_atp(atp, paths):
    """Casos .json da pasta case/ que indicam este .atp ou não indicam nenhum."""
    out = []
    for f in sorted(paths["case"].glob("*.json")):
        try:
            cfg = load_case(f)
        except Exception as exc:
            print(f"aviso: {f.name} não pôde ser lido ({exc})")
            continue
        if not cfg.get("atp") or Path(cfg["atp"]).name.lower() == atp.name.lower():
            out.append(f)
    return out


def run_case_plt(atp, case_path, start, paths):
    """Simula um caso e grava só PLT/<atp>_<caso>.plt (sem gráficos, sem debug)."""
    cfg = load_case(case_path)
    name = atp.stem + "_" + case_path.stem
    cards_dir = fresh_dir(paths["cards"] / name)
    with contextlib.redirect_stdout(io.StringIO()):
        atp2card(atp, cards_dir)
        c = load_models(cards_dir, cfg)
    c.name = name
    V0 = solve_steady(c)[0] if start == "steady" else None
    df, stats = run_transient(c, start, V0, NullLogger(), progress=ui.print_process_bar,
                              save_every=cfg.get("save_every", 1))
    path = save_full_plt(df, c, cfg, paths, name, quiet=True)
    return path, stats, len(df.columns) - 1


def stage_multi(paths):
    """Menu do lote: escolhe o .atp, os casos e o tipo de início; roda tudo em
    sequência e volta direto ao menu principal."""
    while True:
        atps = sorted(paths["ATP"].glob("*.atp"))
        if not atps:
            print(f"\nNenhum .atp em {paths['ATP']}.")
            return
        r = ui.menu_select([a.name for a in atps], "LOTE · ESCOLHA O ARQUIVO .ATP", "batch")
        if r == ui.BACK:
            return
        atp = atps[r]
        cases = cases_for_atp(atp, paths)
        if not cases:
            print(f"Nenhum caso em {paths['case']} para {atp.name}.")
            continue
        chosen = [True] * len(cases)
        while True:
            opts = [f"[{'x' if ok else ' '}] {f.name}" for f, ok in zip(cases, chosen)]
            opts += ["Marcar todos", "Desmarcar todos", f"Rodar os {sum(chosen)} caso(s) marcados"]
            r2 = ui.menu_select(opts, f"LOTE · CASOS PARA {atp.name} (número marca/desmarca)", "batch")
            if r2 == ui.BACK:
                break
            if r2 < len(cases):
                chosen[r2] = not chosen[r2]
            elif r2 == len(cases):
                chosen = [True] * len(cases)
            elif r2 == len(cases) + 1:
                chosen = [False] * len(cases)
            elif not any(chosen):
                print("Nenhum caso marcado.")
            else:
                break
        if r2 == ui.BACK:
            continue
        sel = [f for f, ok in zip(cases, chosen) if ok]
        r3 = ui.menu_select(["Alt. 1: regime permanente (fluxo de potência)", "Alt. 2: regime transitorio (históricos em zero)"],
                            "LOTE · TIPO DE INÍCIO", "batch")
        if r3 == ui.BACK:
            continue
        start = "steady" if r3 == 0 else "transient"
        if not ui.confirm_action(f"Rodar {len(sel)} caso(s) de {atp.name} e gravar os .plt em {paths['PLT']}?"):
            continue
        rows = []
        t_all = time.time()
        for j, f in enumerate(sel, 1):
            print(f"\n[{j}/{len(sel)}] {f.name}")
            t0 = time.time()
            try:
                path, stats, nvar = run_case_plt(atp, f, start, paths)
                rows.append({"caso": f.stem, "plt": path.name, "variaveis": nvar, "passos": stats["passos"],
                             "eventos": stats["eventos"], "tempo_s": round(time.time() - t0, 1)})
            except KeyboardInterrupt:
                print("\nLote interrompido.")
                break
            except Exception as exc:
                print(f"\nERRO em {f.name}: {exc}")
                rows.append({"caso": f.stem, "plt": "ERRO", "variaveis": 0, "passos": 0, "eventos": 0,
                             "tempo_s": round(time.time() - t0, 1)})
        import pandas as pd
        print(f"\nLote concluído em {time.time() - t_all:.1f} s. Arquivos em {paths['PLT']}:")
        ui.print_table(pd.DataFrame(rows))
        return


# ---------------------------------------------------------------------------
# modo em lote (sem menus)
# ---------------------------------------------------------------------------
def run_batch(atp, case, start, debug, paths, plot_vars=None, show=False):
    if str(atp).lower().endswith(".json") and case is None:      # só o caso: o .atp vem dele
        case = atp
        cfg0 = load_case(Path(case))
        if not cfg0.get("atp"):
            raise SystemExit(f"{case} não informa o arquivo .atp ('atp' ou simulacao/arquivo_atp)")
        atp = Path(cfg0["atp"]) if Path(cfg0["atp"]).exists() else paths["ATP"] / cfg0["atp"]
    atp = Path(atp)
    case_path = Path(case) if case else None
    cfg = load_case(case_path)
    if cfg.get("atp") and Path(cfg["atp"]).name != atp.name:
        print(f"aviso: o caso indica {cfg['atp']}, mas a simulação usa {atp.name}")
    name = atp.stem + ("" if case_path is None else "_" + case_path.stem)
    cards_dir = fresh_dir(paths["cards"] / name)
    cards = atp2card(atp, cards_dir)
    rep = validate_atp(atp, cards_dir)
    print("validação:", "OK" if rep["ok"] else rep["divergencias"])
    for w in cards["warnings"]:
        print("aviso:", w)
    c = load_models(cards_dir, cfg)
    c.name = name
    print(f"base de tensão: {c.V_base:.5f} kV de pico ({c.V_base_origem})" if c.V_base
          else f"base de tensão: não definida ({c.V_base_origem})")
    for w in c.warnings:
        if "linha" not in w:
            print("aviso:", w)
    V0 = None
    if start == "steady":
        V0, Y = solve_steady(c)
        for k, df in power_flow_report(c, V0, Y).items():
            df.to_csv(paths["CSV"] / f"{name}_fluxo_{k}.csv", index=False)
    logger = DebugLogger(fresh_dir(paths["debug"] / name), every=cfg.get("debug_every", 10)) if debug else NullLogger()
    df, stats = run_transient(c, start, V0, logger, progress=ui.print_process_bar,
                              save_every=cfg.get("save_every", 1), report=print)
    tab, prs = summarize(c, df)
    logger.write_summary({"estatisticas": stats, "tensoes_maximas": tab, "para_raios": prs})
    logger.close()
    print({k: v for k, v in stats.items() if k != "dimensoes"})
    ui.print_table(tab.head(10))
    ui.print_table(prs)
    tab.to_csv(paths["CSV"] / f"{name}_resumo_tensoes.csv", index=False)
    if len(prs):
        prs.to_csv(paths["CSV"] / f"{name}_resumo_para_raios.csv", index=False)
    remove_plots(paths, name)
    compute_case_rms(df, c, cfg)
    if plot_vars:                          # --plot na linha de comando
        specs = [{"title": "grandezas de --plot", "vars": select_vars(df, preset=plot_vars), "rms": []}]
    else:
        specs, warns = case_plots(df, cfg)
        for w in warns:
            print("aviso:", w)
        if not specs and cfg.get("plot_vars"):
            rms = [x for x in select_vars(df, preset=cfg["plot_vars"])
                   if any(x.startswith(p) for p in cfg.get("rms_vars", []))]
            specs = [{"title": "plot_vars do caso", "vars": select_vars(df, preset=cfg["plot_vars"]), "rms": rms}]
        if not specs:
            specs = suggest_plots(df, c)
    for n, sp in enumerate(specs, 1):
        make_plot(df, c, sp, n, paths, name, show=show)
    if cfg.get("saidas_plt", True):        # depois dos gráficos: inclui os rms que eles pediram
        save_full_plt(df, c, cfg, paths, name)
    comp = cfg.get("comparacao")
    if comp:
        p = resolve_reference(comp["arquivo"], paths)
        ref = read_reference(p, v_unit=comp.get("v_unit", "V"), e_unit=comp.get("e_unit", "J"))
        if comp.get("pares"):
            pairs = []
            for ours, theirs in comp["pares"]:
                cols, _ = match_vars(df, [ours], include_rms=True)
                if cols and theirs in ref.series:
                    pairs.append((cols[0], theirs))
                else:
                    print(f"aviso: par sem correspondência: {ours} <-> {theirs}")
        else:
            pairs = auto_pairs(df, ref)
            if comp.get("variaveis"):
                keep, _ = match_vars(df, comp["variaveis"], include_rms=True)
                pairs = [pr for pr in pairs if pr[0] in keep]
        modes = tuple(comp.get("graficos", ["sobrepor", "diferenca"]))
        if pairs:
            run_compare(df, c, ref, pairs, paths, name, modes, comp.get("t_ini"), comp.get("t_fim"), show=show)
        else:
            print("aviso: comparação sem pares; confira 'pares' ou 'variaveis'")
    if show and matplotlib_interactive():
        import matplotlib.pyplot as plt
        print("Feche as janelas dos gráficos para terminar.")
        plt.show(block=True)
    return df, stats, tab, prs


def main(argv=None):
    ap = argparse.ArgumentParser(description="OpenEMT: transitórios eletromagnéticos de manobra")
    ap.add_argument("--batch", nargs="+", metavar=("ATP", "CASO"),
                    help="roda sem menus: ATP CASO, ou só CASO.json quando o caso indica o .atp")
    ap.add_argument("--start", choices=["steady", "transient"], default="steady")
    ap.add_argument("--debug", action="store_true")
    ap.add_argument("--plot", nargs="*", help="prefixos das colunas a plotar, ex.: v:L6 i:PR6")
    ap.add_argument("--show", action="store_true", help="abre os gráficos na tela também no modo em lote")
    args = ap.parse_args(argv)
    paths = create_folders()
    if args.batch:
        run_batch(args.batch[0], args.batch[1] if len(args.batch) > 1 else None,
                  args.start, args.debug, paths, args.plot, show=args.show)
        return
    ui.print_logo()
    ui.print_greeting()
    try:
        main_menu(paths)
    except ui.ExitProgram:
        pass
    print("Até logo!")


def main_menu(paths):
    while True:
        r = ui.menu_select(["Simular", "Lote: vários casos de um .atp (só os .plt)", "Ajuda", "Sobre",
                            "Bibliografia", "Sair"],
                           "MENU PRINCIPAL", "main", allow_back=False, allow_help=False,
                           allow_exit=False)
        if r == 5:
            return
        if r == 0:
            try:
                run_pipeline(paths)
            except KeyboardInterrupt:
                print("\nSimulação interrompida. Voltando ao menu principal.")
        elif r == 1:
            stage_multi(paths)
        elif r == 2:
            show_help("main")
        elif r == 3:
            ui.print_info()
        elif r == 4:
            print_bibliography()


if __name__ == "__main__":
    main(sys.argv[1:])
