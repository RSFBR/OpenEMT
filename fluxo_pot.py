"""
fluxo_pot.py
Regime permanente trifásico (Alt. 1, partida em regime permanente).
As linhas entram na Ybus com o π de correção hiperbólica, exato em f0 para a
linha de parâmetros distribuídos; os demais elementos entram com suas
admitâncias em f0. Fontes e cargas vêm do .atp: fontes tipo 14 com
TSTART < 0 são as tensões conhecidas, cargas são ramos RLC. O resultado é
a tensão fasorial de todos os nós, usada para inicializar os históricos.
"""
import math

import numpy as np
import pandas as pd

from model_emt import BergeronLine, Switch
from mount_G import mount_G, partition


def solve_steady(circuit):
    """Resolve Ybus·V = I em f0. Devolve V (n+1, complexo, terra = 0)."""
    for sw in circuit.of_kind(Switch):      # estado inicial das chaves (t = 0)
        sw.reset()
    Y = mount_G(circuit, freq=circuit.f0)
    Y_UU, Y_UK, U, K = partition(Y, circuit)
    n = circuit.n
    E = np.zeros(n + 1, dtype=complex)
    I = np.zeros(n + 1, dtype=complex)
    for s in circuit.sources:
        if s.kind == "V":
            E[s.node] = s.phasor()
        else:
            I[s.node] += s.phasor()
    V = np.zeros(n + 1, dtype=complex)
    V[K] = E[K]
    if U:
        V[U] = np.linalg.solve(Y_UU, I[U] - Y_UK @ E[K])
    return V, Y


def power_flow_report(circuit, V, Y):
    """Tabelas de barras, fontes e linhas (potências com fasores de pico)."""
    w = 2 * math.pi * circuit.f0
    base = circuit.V_base
    rows = []
    for i, nm in enumerate(circuit.nodes):
        if nm.startswith("_"):
            continue
        mag = abs(V[i])
        r = {"no": nm, "V_pico_V": mag, "angulo_graus": math.degrees(np.angle(V[i]))}
        if base:
            r["V_pu"] = mag / (base * 1e3)
        rows.append(r)
    nodes = pd.DataFrame(rows)

    Inet = Y @ V
    srows = []
    for s in circuit.sources:
        if s.kind != "V":
            continue
        S = V[s.node] * np.conj(Inet[s.node]) / 2.0
        srows.append({"fonte": s.name, "P_W": S.real, "Q_var": S.imag,
                      "I_A_pico": abs(Inet[s.node])})
    sources = pd.DataFrame(srows)

    lrows = []
    for ln in circuit.of_kind(BergeronLine):
        Zpi, Y2 = ln.pi_hyperbolic(w)
        T = ln.T
        Vk, Vm = T.T @ V[ln.k], T.T @ V[ln.m]
        Ik = T @ (Y2 * Vk + (Vk - Vm) / Zpi)
        Im = T @ (Y2 * Vm + (Vm - Vk) / Zpi)
        Sk = np.sum(V[ln.k] * np.conj(Ik)) / 2.0
        Sm = np.sum(V[ln.m] * np.conj(Im)) / 2.0
        lrows.append({"linha": ln.name, "P_de_W": Sk.real, "Q_de_var": Sk.imag,
                      "P_para_W": Sm.real, "Q_para_var": Sm.imag,
                      "perdas_W": (Sk + Sm).real})
    lines = pd.DataFrame(lrows)

    swrows = []
    for sw in circuit.of_kind(Switch):
        vb = V[sw.k] - V[sw.m]
        ib = vb / sw.r_now()
        for a in range(sw.p):
            swrows.append({"chave": sw.name, "fase": sw.phases[a],
                           "estado": "fechada" if sw.state[a] else "aberta", "I_A_pico": abs(ib[a])})
    switches = pd.DataFrame(swrows)
    return {"barras": nodes, "fontes": sources, "linhas": lines, "chaves": switches}
