"""
transient.py
Laço no tempo. Em cada passo:
  1. check_events: chaves, disjuntores e faltas com comando pendente (fecham
     no comando, abrem no zero de corrente). Se algum polo mudou, G é
     remontada e refatorada.
  2. Resolve a rede com o trecho atual de cada para-raios.
  3. Se algum para-raios mudou de trecho (ou de sinal), atualiza g e i_h,
     remonta G e resolve o mesmo instante de novo (até 20 vezes).
  4. Atualiza correntes e históricos (calc_values) e grava os resultados.
As injeções e as atualizações são vetorizadas por classe (vector_net.py).
"""
import math
import time

import numpy as np
import pandas as pd
from scipy.linalg import lu_solve

from model_emt import CircuitBreaker, Fault, Switch, SurgeArrester
from mount_G import mount_G, partition, factor
from vector_net import VectorNet

EVENT_NAMES = {
    (Fault, "FECHA"): "FALTA_ENTRA", (Fault, "ABRE_ZERO"): "FALTA_SAI",
    (CircuitBreaker, "FECHA"): "DJ_FECHA", (CircuitBreaker, "ABRE_ZERO"): "DJ_ABRE_ZERO",
    (Switch, "FECHA"): "CHAVE_FECHA", (Switch, "ABRE_ZERO"): "CHAVE_ABRE",
}


def _event_type(sw, ev):
    for cls in (Fault, CircuitBreaker, Switch):
        if isinstance(sw, cls):
            return EVENT_NAMES[(cls, ev)]
    return ev


def pr_label(circuit, pr):
    """Rótulo do para-raios nas saídas: nome + nó, sem repetir o nó."""
    node = circuit.nodes[pr.k[0]]
    return pr.name if node in pr.name.replace("_", "") or node in pr.name else f"{pr.name}_{node}"


def check_events(circuit, t, switches=None):
    """Executa os comandos de chaves que vencem em t. Devolve a lista de
    eventos (elemento, tipo, descrição). switches: só as chaves a testar
    (por padrão, todas)."""
    events = []
    for sw in (circuit.of_kind(Switch) if switches is None else switches):
        if sw.check(t):
            for a, ev, desc in sw.events:
                events.append((sw, _event_type(sw, ev), f"{sw.name} {desc}"))
    return events


class _System:
    def __init__(self, circuit):
        self.c = circuit
        self.U = circuit.unknown_nodes()
        self.K = circuit.known_nodes()
        self.G = None

    def remount(self):
        G = mount_G(self.c)
        G_old, self.G = self.G, G
        self.G_UU, self.G_UK, _, _ = partition(G, self.c)
        self.lu = factor(self.G_UU)
        return G_old, G


def snap_switch_times(circuit, dt, t_max=None):
    """Ajusta os tempos de comando de chaves, disjuntores e faltas ao
    múltiplo de dt mais próximo. Devolve [(elemento, fase, comando, t, t_dt)]."""
    adj = []
    for sw in circuit.of_kind(Switch):
        for ph, cmd, t0, t1 in sw.snap_commands(dt, t_max):
            adj.append((sw.name, ph, cmd, t0, t1))
    return adj


def format_snap_report(adj, dt):
    if not adj:
        return f"Tempos de manobra: todos já são múltiplos de Δt = {dt:g} s"
    lines = [f"Tempos de manobra ajustados ao múltiplo de Δt = {dt:g} s mais próximo:"]
    for nm, ph, cmd, t0, t1 in adj:
        acao = "fecha" if cmd == "close" else "abre"
        lines.append(f"  {nm} polo {ph} ({acao}): {t0:.9g} s -> {t1:.9g} s (diferença {(t1 - t0) * 1e6:+.3f} µs)")
    return "\n".join(lines)


def g_report(circuit, sysm):
    """Dimensões das matrizes e vetores do sistema nodal."""
    n = circuit.n
    nU, nK = len(sysm.U), len(sysm.K)
    return {
        "nos": n,
        "nos_internos": sum(1 for x in circuit.nodes if x.startswith("_")),
        "nos_fonte_K": nK,
        "nos_incognitos_U": nU,
        "G": f"{n + 1} x {n + 1} (inclui a linha/coluna da terra)",
        "G_UU": f"{nU} x {nU}",
        "G_UK": f"{nU} x {nK}",
        "I": n + 1,
        "V": f"{n + 1} (V_U = {nU}, V_K = {nK})",
        "nao_nulos_G_UU": int(np.count_nonzero(sysm.G_UU)),
        "densidade_G_UU": float(np.count_nonzero(sysm.G_UU)) / max(nU * nU, 1),
        "elementos": len(circuit.elements),
        "fontes": len(circuit.sources),
    }


def format_g_report(r):
    return (f"Matriz G montada: {r['nos']} nós ({r['nos_internos']} internos), "
            f"{r['nos_fonte_K']} de fonte (K) e {r['nos_incognitos_U']} incógnitos (U)\n"
            f"  G {r['G']}   G_UU {r['G_UU']}   G_UK {r['G_UK']}\n"
            f"  I {r['I']}   V {r['V']}\n"
            f"  termos não nulos em G_UU: {r['nao_nulos_G_UU']} ({100 * r['densidade_G_UU']:.1f}%)   "
            f"elementos: {r['elementos']}   fontes: {r['fontes']}")


def run_transient(circuit, start_mode, V0=None, logger=None, progress=None, save_every=1, report=None):
    """report: função chamada com o texto das dimensões de G, I e V na
    primeira montagem (por exemplo, print)."""
    """start_mode: 'steady' (Alt. 1, precisa de V0) ou 'cold' (Alt. 2)."""
    from debbug import NullLogger
    logger = logger or NullLogger()
    dt, t_max = circuit.dt, circuit.t_max
    N = int(round(t_max / dt))
    w = 2 * math.pi * circuit.f0
    n_nodes = circuit.n

    for s in circuit.sources:
        s.cold = start_mode == "cold"
    adj = snap_switch_times(circuit, dt, t_max)
    txt = format_snap_report(adj, dt)
    logger.log(txt.replace("\n", " |"))
    if report:
        report(txt)
    for sw in circuit.of_kind(Switch):
        sw.reset()
    for e in circuit.elements:
        e.calc_companion(dt)
    for e in circuit.elements:
        if start_mode == "steady":
            e.init_history(V0, w, dt)
        else:
            e.init_zero(dt)
    for e in circuit.elements:
        if isinstance(e, SurgeArrester):
            e.calc_companion(dt)

    sysm = _System(circuit)
    sysm.remount()
    rep = g_report(circuit, sysm)
    txt = format_g_report(rep)
    logger.log(txt.replace("\n", " |"))
    if report:
        report(txt)
    logger.dump_G_initial(sysm.G, circuit)

    net = VectorNet(circuit, dt)
    vsrc = [s for s in circuit.sources if s.kind == "V"]
    isrc = [s for s in circuit.sources if s.kind == "I"]
    K = sysm.K
    src_of = {s.node: s for s in vsrc}
    arresters = circuit.of_kind(SurgeArrester)
    switches = circuit.of_kind(Switch)

    # ---- colunas de saída ----------------------------------------------
    vis = [i for i, nm in enumerate(circuit.nodes) if not nm.startswith("_")]
    cols = ["t"] + [f"v:{circuit.nodes[i]}" for i in vis]
    for sw in switches:
        cols += [f"i:{sw.name}:{ph}" for ph in sw.phases]
    prl = [pr_label(circuit, pr) for pr in arresters]
    cols += [f"i:{lb}" for lb in prl] + [f"E:{lb}" for lb in prl]
    if arresters:
        cols.append("E:TOTAL")
    cols.append("s:flag_G")
    actuated = [sw for sw in switches if not sw.measuring]
    for sw in actuated:
        if isinstance(sw, Fault):
            cols.append(f"s:ativa:{sw.name}")
        else:
            cols += [f"s:fechado:{sw.name}:{ph}" for ph in sw.phases]
    cols += [f"s:trecho:{lb}" for lb in prl]
    nrec = N // save_every + 1
    out = np.zeros((nrec, len(cols)))
    flag = {"G": 0.0}

    def record(row, t, v):
        vals = [t] + list(v[vis])
        for sw in switches:
            vals += list(sw.i)
        vals += [pr.i[0] for pr in arresters] + [pr.energy[0] for pr in arresters]
        if arresters:
            vals.append(sum(pr.energy[0] for pr in arresters))
        vals.append(flag["G"])
        for sw in actuated:
            if isinstance(sw, Fault):
                vals.append(float(sw.state.any()))
            else:
                vals += [float(x) for x in sw.state]
        vals += [float(pr.segment[0]) for pr in arresters]
        out[row] = vals

    v = np.zeros(n_nodes + 1)
    if start_mode == "steady":
        v[:] = V0.real
    else:
        for nd, s in src_of.items():
            v[nd] = s.value(0.0)
    record(0, 0.0, v)

    stats = {"refatoracoes": 1, "eventos": 0, "pr_sem_convergencia": 0, "pr_iter_max": 0}
    active = [sw for sw in switches if any(sw.pending)]     # só chaves com comando pendente
    t0 = time.time()
    for n in range(1, N + 1):
        t = n * dt
        flag["G"] = 0.0
        events = check_events(circuit, t, active) if active else []
        if events:
            for sw in {id(e[0]): e[0] for e in events}.values():
                sw.calc_companion(dt)
            net.refresh_switches()
            active = [sw for sw in active if any(sw.pending)]
            G_old, G_new = sysm.remount()
            flag["G"] = 1.0
            stats["refatoracoes"] += 1
            stats["eventos"] += len(events)
            logger.log_G_change(n, t, events, G_old, G_new, circuit)

        net.line_history(n)
        vK = np.array([src_of[nd].value(t) for nd in K])
        rhsK = sysm.G_UK @ vK if K else 0.0
        it = 0
        while True:
            I = net.injections(t, n)
            for s in isrc:
                I[s.node] += s.value(t)
            rhs = I[sysm.U] - rhsK
            v = np.zeros(n_nodes + 1)
            v[sysm.U] = lu_solve(sysm.lu, rhs, check_finite=False)
            if K:
                v[K] = vK
            chg = net.pr_check(v)
            if chg is None:
                break
            if it >= circuit.maxit_pr:
                stats["pr_sem_convergencia"] += 1
                names = sorted({net.pr_rows[j][0].name for j in chg[0]})
                logger.log(f"t={t:.6e} s: para-raios sem convergência após {it} iterações "
                           f"({', '.join(names)})", "WARN")
                break
            it += 1
            evs = net.pr_update(*chg, v, it)
            G_old, G_new = sysm.remount()
            rhsK = sysm.G_UK @ vK if K else 0.0
            flag["G"] = 1.0
            stats["refatoracoes"] += 1
            logger.log_G_change(n, t, evs, G_old, G_new, circuit)
        stats["pr_iter_max"] = max(stats["pr_iter_max"], it)
        for pr in arresters:
            pr.iter_max = max(pr.iter_max, it)
            pr.iter_sum += it
            pr.iter_steps += 1

        net.calc_values(v, t, n)
        logger.log_history(n, t, circuit)
        if n % save_every == 0:
            record(n // save_every, t, v)
        if progress and (n % max(1, N // 200) == 0 or n == N):
            progress(n, N)

    net.finish()
    pend = []
    for sw in switches:
        for a in range(sw.p):
            for cmd, tc in sw.pending[a]:
                if tc <= t_max:
                    if cmd == "open":
                        pend.append(f"{sw.name} polo {sw.phases[a]}: abertura com T-op = {tc:.6g} s não "
                                    f"executada (a corrente não trocou de sinal nem ficou abaixo de "
                                    f"Imar = {sw.I_margin:g} A até t_max)")
    for msg in pend:
        logger.log(msg, "WARN")
        if report:
            report("AVISO: " + msg)
    stats["comandos_nao_executados"] = len(pend)
    stats["tempo_execucao_s"] = time.time() - t0
    stats["dimensoes"] = rep
    stats["passos"] = N
    df = pd.DataFrame(out, columns=cols)
    return df, stats


def summarize(circuit, df):
    """Maiores tensões por nó e solicitação dos para-raios."""
    base = circuit.V_base
    vcols = [c for c in df.columns if c.startswith("v:")]
    vmax = df[vcols].abs().max()
    tab = pd.DataFrame({"no": [c[2:] for c in vcols], "V_max_V": vmax.values})
    if base:
        tab["V_max_pu"] = vmax.values / (base * 1e3)
    tab = tab.sort_values("V_max_V", ascending=False).reset_index(drop=True)
    prs = []
    for pr in circuit.of_kind(SurgeArrester):
        prs.append({"para_raios": pr.name, "I_max_A": float(pr.i_max[0]),
                    "energia_J": float(pr.energy[0]),
                    "iteracoes_max": pr.iter_max,
                    "iteracoes_media": pr.iter_sum / max(pr.iter_steps, 1)})
    return tab, pd.DataFrame(prs)
