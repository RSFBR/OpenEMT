"""
mount_G.py
Monta a matriz nodal do circuito trifásico.
- freq = None: matriz G real do transitório (modelos de acompanhamento).
- freq = f0:   matriz Ybus complexa do regime permanente (fluxo de potência).
As matrizes têm tamanho (n+1)×(n+1); a última linha/coluna é a terra e é
descartada na solução.
"""
import math

import numpy as np
from scipy.linalg import lu_factor

from model_emt import Switch, SurgeArrester


def mount_G(circuit, freq=None):
    n = circuit.n
    if freq is None:
        G = np.zeros((n + 1, n + 1))
        for e in circuit.elements:
            e.stamp(G)
        return G
    w = 2.0 * math.pi * freq
    Y = np.zeros((n + 1, n + 1), dtype=complex)
    for e in circuit.elements:
        e.admittance(Y, w)
    return Y


def apply_switch_states(circuit, dt):
    """Recalcula G_eq das chaves (estado aberto/fechado) e dos para-raios
    (trecho atual da curva)."""
    for e in circuit.elements:
        if isinstance(e, (Switch, SurgeArrester)):
            e.calc_companion(dt)


def partition(M, circuit):
    """Separa nós de tensão desconhecida (U) e conhecida (K, fontes)."""
    U = circuit.unknown_nodes()
    K = circuit.known_nodes()
    return M[np.ix_(U, U)], M[np.ix_(U, K)], U, K


def factor(G_UU):
    return lu_factor(G_UU, check_finite=False)
