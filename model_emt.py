"""
model_emt.py
Modelos de acompanhamento (regra trapezoidal, Dommel) para cada elemento do
circuito trifásico, e a função load_models, que lê os cards em json e cria um
objeto por elemento.

Convenções usadas em todo o programa
- Os nós são índices 0..n-1. A terra é o índice -1.
- Vetores de tensão e corrente nodais têm tamanho n+1 e a última posição
  (índice -1) é a terra, sempre com valor 0. Assim um ramo ligado à terra
  pode ser tratado como qualquer outro.
- Um ramo vai do conjunto de nós k para o conjunto de nós m (um par por fase).
  A corrente do ramo i_km sai de k e entra em m:
        i_km(t) = G_eq · (v_k - v_m) + I_hist
- O vetor de injeções nodais I recebe -I_hist em k e +I_hist em m.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

TWO_PI = 2.0 * math.pi
R_ON_DEFAULT = 1.0e-4      # ohm, chave fechada
R_OFF_DEFAULT = 1.0e10     # ohm, chave aberta


# ---------------------------------------------------------------------------
# utilidades de montagem
# ---------------------------------------------------------------------------
def add_branch(M, k, m, Gb):
    """Soma a matriz de ramo Gb (p×p) na matriz nodal M (n+1 × n+1)."""
    k = np.asarray(k)
    m = np.asarray(m)
    np.add.at(M, (k[:, None], k[None, :]), Gb)
    np.add.at(M, (m[:, None], m[None, :]), Gb)
    np.add.at(M, (k[:, None], m[None, :]), -Gb)
    np.add.at(M, (m[:, None], k[None, :]), -Gb)


def add_shunt(M, k, Gb):
    """Soma Gb (p×p) entre os nós k e a terra."""
    k = np.asarray(k)
    np.add.at(M, (k[:, None], k[None, :]), Gb)


def inject(I, k, m, Ih):
    """Fonte de corrente histórica do ramo: sai de k, entra em m."""
    np.add.at(I, np.asarray(k), -Ih)
    np.add.at(I, np.asarray(m), Ih)


def vdiff(v, k, m):
    return v[np.asarray(k)] - v[np.asarray(m)]


def seq_to_phase(x0, x1, p=3):
    """Matriz de fase simétrica a partir das grandezas de sequência.
    x_s = (x0 + 2·x1)/3   x_m = (x0 - x1)/3"""
    xs = (x0 + 2.0 * x1) / 3.0
    xm = (x0 - x1) / 3.0
    return np.full((p, p), xm) + np.eye(p) * (xs - xm)


def modal_matrix(p):
    """Transformação modal real e ortogonal para linha transposta.
    Coluna 0 = modo terra (sequência zero), demais = modos aéreos.
    v_fase = T · v_modo e v_modo = T.T · v_fase (Ti = Tv = T)."""
    if p == 1:
        return np.ones((1, 1))
    if p == 3:
        s3, s2, s6 = math.sqrt(3), math.sqrt(2), math.sqrt(6)
        return np.array([[1 / s3, 2 / s6, 0.0],
                         [1 / s3, -1 / s6, 1 / s2],
                         [1 / s3, -1 / s6, -1 / s2]])
    a = np.eye(p)
    a[:, 0] = 1.0
    q, _ = np.linalg.qr(a)
    if q[0, 0] < 0:
        q[:, 0] *= -1
    return q


def snap_time(t, dt):
    """Múltiplo inteiro de dt mais próximo de t (empate arredonda para cima)."""
    return math.floor(t / dt + 0.5) * dt


def is_multiple(t, dt, tol=1e-9):
    x = t / dt
    return abs(x - math.floor(x + 0.5)) <= tol


# ---------------------------------------------------------------------------
# classe base
# ---------------------------------------------------------------------------
class Element:
    """Classe base de todos os modelos de acompanhamento."""
    kind = "element"

    def __init__(self, name, k, m, phases=None):
        self.name = name
        self.k = np.asarray(k, dtype=int)
        self.m = np.asarray(m, dtype=int)
        self.p = len(self.k)
        self.phases = phases or [chr(ord("A") + i) for i in range(self.p)]
        self.G_eq = np.zeros((self.p, self.p))
        self.I_hist = np.zeros(self.p)
        self.i = np.zeros(self.p)
        self.v = np.zeros(self.p)
        self._remount = False

    # --- interface obrigatória ------------------------------------------
    def calc_companion(self, dt):            # monta G_eq
        raise NotImplementedError

    def calc_values(self, v, t, n):          # corrente em t e histórico de t+dt
        raise NotImplementedError

    def admittance(self, Y, w):              # regime permanente (fasores)
        raise NotImplementedError

    # --- interface com padrão -------------------------------------------
    def stamp(self, G):
        add_branch(G, self.k, self.m, self.G_eq)

    def stamp_I(self, I, t, n):
        inject(I, self.k, self.m, self.I_hist)

    def init_zero(self, dt):
        self.I_hist[:] = 0.0
        self.i[:] = 0.0
        self.v[:] = 0.0

    def init_history(self, V, w, dt):
        """Alt. 1: inicializa a partir dos fasores nodais V (n+1)."""
        self.init_zero(dt)

    def needs_remount(self):
        flag, self._remount = self._remount, False
        return flag

    def node_set(self):
        return set(int(x) for x in np.concatenate([self.k, self.m]) if x >= 0)

    def state_rows(self):
        """Linhas para o debug: uma por fase."""
        return [{"fase": self.phases[a], "v_km": float(self.v[a]), "i": float(self.i[a]),
                 "G_eq": float(self.G_eq[a, a]), "I_hist": float(self.I_hist[a]), "estado": ""}
                for a in range(self.p)]


# ---------------------------------------------------------------------------
# R, RL acoplado, C
# ---------------------------------------------------------------------------
class Resistor(Element):
    kind = "Resistor"

    def __init__(self, name, k, m, R, phases=None):
        super().__init__(name, k, m, phases)
        self.R = np.atleast_2d(np.asarray(R, dtype=float))

    def calc_companion(self, dt):
        self.G_eq = np.linalg.inv(self.R)
        self.I_hist = np.zeros(self.p)

    def calc_values(self, v, t, n):
        self.v = vdiff(v, self.k, self.m)
        self.i = self.G_eq @ self.v

    def admittance(self, Y, w):
        add_branch(Y, self.k, self.m, np.linalg.inv(self.R).astype(complex))

    def init_history(self, V, w, dt):
        vb = vdiff(V, self.k, self.m)
        self.v = vb.real
        self.i = (np.linalg.inv(self.R) @ vb).real


class Inductor(Element):
    """Ramo RL série, acoplado (p×p). Com R = 0:
        i(t) = (Δt/2)·L⁻¹·v(t) + I_h(t)
        I_h(t+Δt) = (Δt/2)·L⁻¹·v(t) + i(t)
    Com R ≠ 0:  G = (R + 2L/Δt)⁻¹,  I_h(t+Δt) = G·[v(t) + (2L/Δt − R)·i(t)]"""
    kind = "Inductor"

    def __init__(self, name, k, m, L, R=None, phases=None):
        super().__init__(name, k, m, phases)
        self.L = np.atleast_2d(np.asarray(L, dtype=float))
        self.R = np.zeros_like(self.L) if R is None else np.atleast_2d(np.asarray(R, dtype=float))
        self.B = None

    @classmethod
    def from_sequence(cls, name, k, m, L1, L0, R1=0.0, R0=0.0, phases=None):
        p = len(k)
        return cls(name, k, m, seq_to_phase(L0, L1, p), seq_to_phase(R0, R1, p), phases)

    def calc_companion(self, dt):
        A = 2.0 * self.L / dt
        self.G_eq = np.linalg.inv(self.R + A)
        self.B = A - self.R

    def calc_values(self, v, t, n):
        self.v = vdiff(v, self.k, self.m)
        self.i = self.G_eq @ self.v + self.I_hist
        self.I_hist = self.G_eq @ (self.v + self.B @ self.i)

    def admittance(self, Y, w):
        add_branch(Y, self.k, self.m, np.linalg.inv(self.R + 1j * w * self.L))

    def init_history(self, V, w, dt):
        vb = vdiff(V, self.k, self.m)
        ib = np.linalg.solve(self.R + 1j * w * self.L, vb)
        self.v, self.i = vb.real, ib.real
        self.I_hist = self.G_eq @ (self.v + self.B @ self.i)


class Capacitor(Element):
    """i(t) = (2C/Δt)·v(t) + I_h(t);  I_h(t+Δt) = −(2C/Δt)·v(t) − i(t)"""
    kind = "Capacitor"

    def __init__(self, name, k, m, C, phases=None):
        super().__init__(name, k, m, phases)
        self.C = np.atleast_2d(np.asarray(C, dtype=float))

    def calc_companion(self, dt):
        self.G_eq = 2.0 * self.C / dt

    def calc_values(self, v, t, n):
        self.v = vdiff(v, self.k, self.m)
        self.i = self.G_eq @ self.v + self.I_hist
        self.I_hist = -self.G_eq @ self.v - self.i

    def admittance(self, Y, w):
        add_branch(Y, self.k, self.m, 1j * w * self.C)

    def init_history(self, V, w, dt):
        vb = vdiff(V, self.k, self.m)
        ib = 1j * w * self.C @ vb
        self.v, self.i = vb.real, ib.real
        self.I_hist = -self.G_eq @ self.v - self.i


class Transformer(Inductor):
    """Transformador trifásico linear de dois enrolamentos, montado como
    RL acoplado 6×6 (três unidades monofásicas). Sem saturação."""
    kind = "Transformer"

    def __init__(self, name, node_index, cfg, f0):
        self.cfg = cfg
        k, m, L, R, ph = self.build_matrices(node_index, cfg, f0)
        super().__init__(name, k, m, L, R, ph)

    @staticmethod
    def _windings(nodes, conn, clock, node_index, hv):
        idx = [node_index[x] for x in nodes]
        if conn.startswith("D"):
            nxt = (clock == 1) != hv   # BT: d1 -> (x, x+1); AT: D1 -> (x, x-1)
            if clock not in (1, 11):
                nxt = True
            pairs = [(idx[x], idx[(x + 1) % 3]) if nxt else (idx[x], idx[(x - 1) % 3]) for x in range(3)]
        else:
            pairs = [(idx[x], -1) for x in range(3)]
        return pairs

    def build_matrices(self, node_index, cfg, f0):
        conn = cfg.get("connection", "YNyn0")
        up = conn.upper()
        hv_conn = "D" if up.startswith("D") else "Y"
        rest = up[2:] if up.startswith("YN") else up[1:]
        lv_conn = "D" if rest.startswith("D") else "Y"
        digits = "".join(ch for ch in conn if ch.isdigit())
        clock = int(digits) if digits else 0
        w = TWO_PI * f0
        S_ph = cfg["S_MVA"] * 1e6 / 3.0
        V1 = cfg["V1_kV"] * 1e3 / (1.0 if hv_conn == "D" else math.sqrt(3))
        V2 = cfg["V2_kV"] * 1e3 / (1.0 if lv_conn == "D" else math.sqrt(3))
        im = cfg.get("Im_pct", 1.0) / 100.0
        L1 = V1 ** 2 / (w * S_ph * im)
        L2 = L1 * (V2 / V1) ** 2
        Lcc = cfg.get("X_pu", 0.12) * (V1 ** 2 / S_ph) / w
        kc = math.sqrt(max(1.0 - Lcc / L1, 0.0))
        M = kc * math.sqrt(L1 * L2)
        R1 = cfg.get("R_pu", 0.002) / 2 * V1 ** 2 / S_ph
        R2 = cfg.get("R_pu", 0.002) / 2 * V2 ** 2 / S_ph
        L = np.zeros((6, 6))
        R = np.zeros((6, 6))
        for x in range(3):
            L[x, x], L[x + 3, x + 3], L[x, x + 3], L[x + 3, x] = L1, L2, M, M
            R[x, x], R[x + 3, x + 3] = R1, R2
        hv = self._windings(cfg["hv"], hv_conn, clock, node_index, True)
        lv = self._windings(cfg["lv"], lv_conn, clock, node_index, False)
        k = [a for a, _ in hv] + [a for a, _ in lv]
        m = [b for _, b in hv] + [b for _, b in lv]
        ph = ["AT-A", "AT-B", "AT-C", "BT-a", "BT-b", "BT-c"]
        return k, m, L, R, ph


class SatTransformer(Element):
    """Transformador monofásico de dois enrolamentos do card TRANSFORMER
    (circuito estrela). Desprezando a corrente de magnetização, o ramo série
    referido ao enrolamento 1 é
        u = v1 - (N1/N2)·v2 = R_eq·i1 + L_eq·di1/dt
        R_eq = R1 + R2·(N1/N2)²     L_eq = L1 + L2·(N1/N2)²
    e as correntes dos enrolamentos são [i1, i2] = a·i1, com a = [1, -N1/N2].
    Tensão de enrolamento = v(n1) - v(n2), como no ATP. O ramo magnetizante
    (RMAG e, se houver, a inclinação do 1º trecho da curva) entra como
    elementos separados sobre o enrolamento 1."""
    kind = "SatTransformer"

    def __init__(self, name, k, m, N1, N2, R1, L1, R2, L2):
        super().__init__(name, k, m, ["enr1", "enr2"])
        self.ratio = N1 / N2
        self.a = np.array([1.0, -self.ratio])
        self.Req = R1 + R2 * self.ratio ** 2
        self.Leq = L1 + L2 * self.ratio ** 2
        if self.Leq <= 0 and self.Req <= 0:
            raise ValueError(f"{name}: impedância série nula")
        self.i1 = 0.0
        self.Ih1 = 0.0

    def calc_companion(self, dt):
        self.g = 1.0 / (self.Req + 2.0 * self.Leq / dt)
        self.B = 2.0 * self.Leq / dt - self.Req
        self.G_eq = self.g * np.outer(self.a, self.a)

    def stamp_I(self, I, t, n):
        inject(I, self.k, self.m, self.a * self.Ih1)

    def calc_values(self, v, t, n):
        self.v = vdiff(v, self.k, self.m)
        u = self.a @ self.v
        self.i1 = self.g * u + self.Ih1
        self.i = self.a * self.i1
        self.Ih1 = self.g * (u + self.B * self.i1)
        self.I_hist = self.a * self.Ih1

    def admittance(self, Y, w):
        y = 1.0 / (self.Req + 1j * w * self.Leq)
        add_branch(Y, self.k, self.m, y * np.outer(self.a, self.a))

    def init_zero(self, dt):
        super().init_zero(dt)
        self.i1 = self.Ih1 = 0.0

    def init_history(self, V, w, dt):
        vb = vdiff(V, self.k, self.m)
        U = self.a @ vb
        I1 = U / (self.Req + 1j * w * self.Leq)
        self.v, self.i1 = vb.real, I1.real
        self.i = self.a * self.i1
        self.Ih1 = self.g * (U.real + self.B * self.i1)
        self.I_hist = self.a * self.Ih1


# ---------------------------------------------------------------------------
# chaves: chave comum, disjuntor e falta
# ---------------------------------------------------------------------------
class Switch(Element):
    """Chave temporizada por polo, como no ATP. Comandos ('close', T-cl)
    fecham em t >= T-cl; comandos ('open', T-op) abrem no primeiro passo com
    t > T-op em que a corrente troca de sinal ou |i| < Imar (I_margin)."""
    kind = "Switch"
    measuring = False

    def __init__(self, name, k, m, commands, closed0, I_margin=0.0,
                 R_on=R_ON_DEFAULT, R_off=R_OFF_DEFAULT, phases=None):
        super().__init__(name, k, m, phases)
        self.commands0 = [sorted(c, key=lambda x: x[1]) for c in commands]
        self.commands_dt = None          # comandos ajustados ao passo (snap_commands)
        self.closed0 = np.asarray(closed0, dtype=bool)
        self.I_margin = I_margin
        self.R_on = R_on
        self.R_off = R_off
        self.reset()

    def reset(self):
        self.state = self.closed0.copy()
        self.pending = [list(c) for c in (self.commands_dt or self.commands0)]
        self.i_prev = np.zeros(self.p)
        self.events = []

    def crossed_zero(self):
        """Troca de sinal da corrente entre os dois últimos passos (ou
        corrente nula) ou |i| < Imar."""
        return (self.i * self.i_prev <= 0.0) | (np.abs(self.i) < self.I_margin)

    def snap_commands(self, dt, t_max=None):
        """Leva cada tempo de comando ao múltiplo de dt mais próximo.
        Tempos negativos (estado inicial) e depois de t_max ficam como estão.
        Devolve a lista de ajustes (fase, comando, t pedido, t usado)."""
        changes = []
        out = []
        for a, cmds in enumerate(self.commands0):
            new = []
            for cmd, tc in cmds:
                beyond = t_max is not None and tc > t_max + dt
                if tc < 0 or beyond or is_multiple(tc, dt):
                    new.append((cmd, tc))
                    continue
                ts = snap_time(tc, dt)
                new.append((cmd, ts))
                if abs(ts - tc) > 1e-6 * dt:
                    changes.append((self.phases[a], cmd, tc, ts))
            out.append(sorted(new, key=lambda x: x[1]))
        self.commands_dt = out
        return changes

    def check(self, t):
        """Chave temporizada do ATP:
          fecha por tempo:  t >= T-cl
          abre por:         t > T-op e (troca de sinal da corrente ou |i| < Imar)
        Devolve True se algum polo mudou."""
        changed = False
        self.events = []
        zero = self.crossed_zero()
        for a in range(self.p):
            while self.pending[a]:
                cmd, tc = self.pending[a][0]
                if cmd == "close":
                    if t < tc - 1e-9:
                        break
                    self.pending[a].pop(0)
                    if not self.state[a]:
                        self.state[a] = True
                        changed = True
                        self.events.append((a, "FECHA", f"polo {self.phases[a]} fechou por tempo "
                                            f"(t >= T-cl = {tc:.6g} s)"))
                    continue
                if t <= tc + 1e-9:                    # abertura só depois de T-op
                    break
                if not self.state[a]:
                    self.pending[a].pop(0)
                    continue
                if not zero[a]:
                    break
                self.pending[a].pop(0)
                self.state[a] = False
                changed = True
                why = ("troca de sinal" if self.i[a] * self.i_prev[a] <= 0 else
                       f"|i| < Imar = {self.I_margin:g} A")
                self.events.append((a, "ABRE_ZERO", f"polo {self.phases[a]} abriu ({why}; i = {self.i[a]:.4g} A, "
                                    f"T-op = {tc:.6g} s, espera de {(t - tc) * 1e3:.3f} ms)"))
                break
        self._remount = self._remount or changed
        return changed

    def r_now(self):
        return np.where(self.state, self.R_on, self.R_off)

    def calc_companion(self, dt):
        self.G_eq = np.diag(1.0 / self.r_now())

    def calc_values(self, v, t, n):
        self.v = vdiff(v, self.k, self.m)
        self.i_prev = self.i.copy()
        self.i = self.G_eq @ self.v

    def admittance(self, Y, w):
        add_branch(Y, self.k, self.m, np.diag(1.0 / self.r_now()).astype(complex))

    def init_history(self, V, w, dt):
        vb = vdiff(V, self.k, self.m)
        ib = vb / self.r_now()
        self.v = vb.real
        self.i = ib.real
        # corrente meio passo antes, para detectar o primeiro zero corretamente
        self.i_prev = (ib * np.exp(-1j * w * dt)).real

    def init_zero(self, dt):
        super().init_zero(dt)
        self.i_prev = np.zeros(self.p)

    def state_rows(self):
        rows = super().state_rows()
        for a, r in enumerate(rows):
            r["estado"] = "fechada" if self.state[a] else "aberta"
        return rows


class CircuitBreaker(Switch):
    kind = "CircuitBreaker"

    def __init__(self, name, k, m, commands, closed0, **kw):
        """commands: uma lista de comandos por polo, cada um com o próprio tempo."""
        super().__init__(name, k, m, commands, closed0, **kw)


class Fault(Switch):
    """Falta: polos que fecham em t_fault e abrem no zero de corrente após
    t_clear (t_clear = None: falta permanente). R_on de cada polo é a
    resistência de falta R_f."""
    kind = "Fault"

    def __init__(self, name, k, m, t_fault, t_clear, R_f, fault_type, I_margin=0.0, phases=None):
        cmds = [[("close", t_fault)] + ([("open", t_clear)] if t_clear is not None else []) for _ in k]
        self.fault_type = fault_type
        self.t_fault, self.t_clear = t_fault, t_clear
        super().__init__(name, k, m, cmds, [False] * len(k), I_margin=I_margin,
                         R_on=R_f if R_f > 0 else R_ON_DEFAULT, phases=phases)


# ---------------------------------------------------------------------------
# para-raios ZnO linear por trechos
# ---------------------------------------------------------------------------
class SurgeArrester(Element):
    """Resistência não linear sem centelhador, por fase, entre k e m (terra).
    Em cada trecho:  i = g·v + sinal(v)·i_h  (curva simétrica; acima do
    último ponto o último trecho é prolongado)."""
    kind = "SurgeArrester"
    max_iter = 20

    def __init__(self, name, k, m, V_pts, I_pts, phases=None):
        super().__init__(name, k, m, phases)
        V = np.concatenate([[0.0], np.asarray(V_pts, float)])
        I = np.concatenate([[0.0], np.asarray(I_pts, float)])
        self.V_pts, self.I_pts = V, I
        self.build_segments()
        self.reset()

    def build_segments(self):
        V, I = self.V_pts, self.I_pts
        self.g_seg = np.diff(I) / np.diff(V)
        self.ih_seg = I[1:] - self.g_seg * V[1:]
        self.V_edges = V[1:]

    def reset(self):
        self.segment = np.zeros(self.p, dtype=int)
        self.sign = np.ones(self.p)
        self.energy = np.zeros(self.p)
        self.i_max = np.zeros(self.p)
        self.p_prev = np.zeros(self.p)
        self.iter_max = 0
        self.iter_sum = 0
        self.iter_steps = 0

    def find_segment(self, vb):
        seg = np.searchsorted(self.V_edges, np.abs(vb), side="left")
        seg = np.minimum(seg, len(self.g_seg) - 1)
        sgn = np.where(vb >= 0, 1.0, -1.0)
        return seg, sgn

    def region_changed(self, v):
        vb = vdiff(v, self.k, self.m)
        seg, sgn = self.find_segment(vb)
        diff = (seg != self.segment) | ((sgn != self.sign) & (seg > 0))
        return diff, seg, sgn

    def update_segment(self, seg, sgn):
        self.segment, self.sign = seg, sgn
        self._remount = True

    def calc_companion(self, dt):
        self.G_eq = np.diag(self.g_seg[self.segment])
        self.I_hist = self.sign * self.ih_seg[self.segment]

    def stamp_I(self, I, t, n):
        inject(I, self.k, self.m, self.sign * self.ih_seg[self.segment])

    def calc_values(self, v, t, n):
        self.v = vdiff(v, self.k, self.m)
        self.i = self.g_seg[self.segment] * self.v + self.sign * self.ih_seg[self.segment]
        pw = self.v * self.i
        self.energy += 0.5 * self.dt * (pw + self.p_prev)
        self.p_prev = pw
        self.i_max = np.maximum(self.i_max, np.abs(self.i))

    def admittance(self, Y, w):
        add_branch(Y, self.k, self.m, np.diag(self.g_seg[0] * np.ones(self.p)).astype(complex))

    def init_zero(self, dt):
        super().init_zero(dt)
        self.dt = dt
        self.reset()

    def init_history(self, V, w, dt):
        self.init_zero(dt)
        vb = vdiff(V, self.k, self.m)
        self.v = vb.real
        self.i = self.g_seg[0] * self.v
        self.p_prev = self.v * self.i

    def state_rows(self):
        rows = super().state_rows()
        for a, r in enumerate(rows):
            r["estado"] = f"trecho {self.segment[a] + 1}"
            r["energia_J"] = float(self.energy[a])
        return rows


# ---------------------------------------------------------------------------
# linha Bergeron (parâmetros distribuídos, R concentrada R/4-R/2-R/4)
# ---------------------------------------------------------------------------
class BergeronLine(Element):
    kind = "BergeronLine"

    def __init__(self, name, k, m, Rl, Ll, Cl, length, phases=None):
        """Rl, Ll, Cl: por modo, por unidade de comprimento (ohm, H, F)."""
        super().__init__(name, k, m, phases)
        self.Rl, self.Ll, self.Cl = (np.asarray(x, float) for x in (Rl, Ll, Cl))
        self.length = float(length)
        self.T = modal_matrix(self.p)
        self.Zc = np.sqrt(self.Ll / self.Cl)
        self.tau = self.length * np.sqrt(self.Ll * self.Cl)
        self.R = self.Rl * self.length
        self.Z = self.Zc + self.R / 4.0
        self.h = (self.Zc - self.R / 4.0) / (self.Zc + self.R / 4.0)

    # ---- regime permanente: π com correção hiperbólica -----------------
    def pi_hyperbolic(self, w):
        z = self.Rl + 1j * w * self.Ll
        y = 1j * w * self.Cl
        gam = np.sqrt(z * y)
        zc = np.sqrt(z / y)
        gl = gam * self.length
        Zpi = zc * np.sinh(gl)
        Y2 = np.tanh(gl / 2.0) / zc
        return Zpi, Y2

    def admittance(self, Y, w):
        Zpi, Y2 = self.pi_hyperbolic(w)
        T = self.T
        Yself = T @ np.diag(Y2 + 1.0 / Zpi) @ T.T
        Ymut = -T @ np.diag(1.0 / Zpi) @ T.T
        k, m = self.k, self.m
        np.add.at(Y, (k[:, None], k[None, :]), Yself)
        np.add.at(Y, (m[:, None], m[None, :]), Yself)
        np.add.at(Y, (k[:, None], m[None, :]), Ymut)
        np.add.at(Y, (m[:, None], k[None, :]), Ymut)

    # ---- transitório ----------------------------------------------------
    def calc_companion(self, dt):
        self.G_eq = self.T @ np.diag(1.0 / self.Z) @ self.T.T

    def stamp(self, G):
        add_shunt(G, self.k, self.G_eq)
        add_shunt(G, self.m, self.G_eq)

    def _alloc(self, dt):
        self.dt = dt
        if np.any(self.tau < dt):
            raise ValueError(f"{self.name}: tempo de trânsito {self.tau.min():.3e} s menor que Δt")
        self.nbuf = int(math.ceil(self.tau.max() / dt)) + 4
        self.buf = np.zeros((self.nbuf, 4, self.p))   # vk, vm, ikm, imk (modais)
        self._cache_n = None

    def _past(self, n):
        s = n - self.tau / self.dt
        n0 = np.floor(s).astype(int)
        fr = s - n0
        cols = np.arange(self.p)
        a = self.buf[n0 % self.nbuf, :, cols]          # (p, 4)
        b = self.buf[(n0 + 1) % self.nbuf, :, cols]
        val = (1 - fr)[:, None] * a + fr[:, None] * b
        return val.T                                   # (4, p)

    def hist_currents(self, n):
        if self._cache_n == n:
            return self._cache
        vk, vm, ikm, imk = self._past(n)
        Z, h = self.Z, self.h
        Ik = -(1 + h) / 2 * (vm / Z + h * imk) - (1 - h) / 2 * (vk / Z + h * ikm)
        Im = -(1 + h) / 2 * (vk / Z + h * ikm) - (1 - h) / 2 * (vm / Z + h * imk)
        self._cache_n, self._cache = n, (Ik, Im)
        return Ik, Im

    def stamp_I(self, I, t, n):
        Ik, Im = self.hist_currents(n)
        np.add.at(I, self.k, -(self.T @ Ik))
        np.add.at(I, self.m, -(self.T @ Im))
        self.I_hist = self.T @ Ik

    def calc_values(self, v, t, n):
        Ik, Im = self.hist_currents(n)
        vk = self.T.T @ v[self.k]
        vm = self.T.T @ v[self.m]
        ikm = vk / self.Z + Ik
        imk = vm / self.Z + Im
        self.buf[n % self.nbuf] = np.array([vk, vm, ikm, imk])
        self.v = v[self.k]
        self.i = self.T @ ikm

    def init_zero(self, dt):
        super().init_zero(dt)
        self._alloc(dt)

    def fill_buffer(self, V, w, dt):
        """Preenche o histórico em [-τ, 0] com o regime permanente (fasores)."""
        Zpi, Y2 = self.pi_hyperbolic(w)
        Vk = self.T.T @ V[self.k]
        Vm = self.T.T @ V[self.m]
        Ikm = Y2 * Vk + (Vk - Vm) / Zpi
        Imk = Y2 * Vm + (Vm - Vk) / Zpi
        for j in range(self.nbuf):
            n = -j
            ph = np.exp(1j * w * n * dt)
            self.buf[n % self.nbuf] = np.array([(Vk * ph).real, (Vm * ph).real,
                                                (Ikm * ph).real, (Imk * ph).real])
        self.v = V[self.k].real
        self.i = (self.T @ Ikm).real

    def init_history(self, V, w, dt):
        self.init_zero(dt)
        self.fill_buffer(V, w, dt)


# ---------------------------------------------------------------------------
# fontes
# ---------------------------------------------------------------------------
class VoltageSource:
    """Fonte ATP tipo 14 (cossenoidal) em um nó. kind 'V' = tensão
    (nó de tensão conhecida), 'I' = corrente injetada no nó."""

    def __init__(self, name, node, Vm, f, phase_deg, tstart, tstop, kind="V"):
        self.name, self.node = name, node
        self.Vm, self.f, self.phase = Vm, f, math.radians(phase_deg)
        self.tstart, self.tstop, self.kind = tstart, tstop, kind
        self.cold = False

    def value(self, t):
        t0 = 0.0 if (self.cold and self.tstart < 0) else self.tstart
        if t < t0 - 1e-15 or t >= self.tstop:
            return 0.0
        return self.Vm * math.cos(TWO_PI * self.f * t + self.phase)

    def phasor(self):
        return self.Vm * np.exp(1j * self.phase) if self.tstart < 0 else 0.0


class VoltageSource3ph:
    """Agrupa três fontes tipo 14 (A, B, C). Usado em relatórios."""

    def __init__(self, name, sources):
        self.name, self.sources = name, sources

    def value(self, t):
        return np.array([s.value(t) for s in self.sources])


# ---------------------------------------------------------------------------
# circuito
# ---------------------------------------------------------------------------
class Circuit:
    def __init__(self):
        self.nodes = []
        self.index = {}
        self.elements = []
        self.sources = []
        self.f0 = 60.0
        self.dt = 1e-6
        self.t_max = 0.1
        self.V_base = None
        self.V_base_origem = ""
        self.maxit_pr = 20
        self.warnings = []
        self.name = "caso"

    def unique(self, name):
        """Nome único de elemento (acrescenta _2, _3... se repetir)."""
        used = getattr(self, "_names", None)
        if used is None:
            used = self._names = {}
        if name not in used:
            used[name] = 1
            return name
        used[name] += 1
        return f"{name}_{used[name]}"

    def check_floating(self):
        """Avisa nós sem caminho para a terra ou para uma fonte (G singular)."""
        import collections
        adj = collections.defaultdict(set)
        for e in self.elements:
            for a, b in zip(e.k, e.m):
                adj[int(a)].add(int(b))
                adj[int(b)].add(int(a))
            if isinstance(e, BergeronLine):
                for a in list(e.k) + list(e.m):
                    adj[int(a)].add(-1)
                    adj[-1].add(int(a))
        seen, stack = {-1}, [-1]
        for s in self.sources:
            if s.kind == "V":
                seen.add(s.node)
                stack.append(s.node)
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        loose = [self.nodes[i] for i in range(self.n) if i not in seen]
        if loose:
            self.warnings.append(f"nós sem referência de terra (G pode ficar singular): {loose[:10]}")
        return loose

    def node(self, name):
        name = (name or "").strip()
        if name == "":
            return -1
        if name not in self.index:
            self.index[name] = len(self.nodes)
            self.nodes.append(name)
        return self.index[name]

    @property
    def n(self):
        return len(self.nodes)

    def known_nodes(self):
        return sorted({s.node for s in self.sources if s.kind == "V" and s.node >= 0})

    def unknown_nodes(self):
        kn = set(self.known_nodes())
        return [i for i in range(self.n) if i not in kn]

    def of_kind(self, cls):
        return [e for e in self.elements if isinstance(e, cls)]

    def summary_rows(self):
        rows = []
        for e in self.elements:
            kn = [self.nodes[i] if i >= 0 else "TERRA" for i in e.k]
            mn = [self.nodes[i] if i >= 0 else "TERRA" for i in e.m]
            rows.append({"nome": e.name, "classe": e.kind, "fases": e.p,
                         "de": ",".join(kn), "para": ",".join(mn)})
        for s in self.sources:
            rows.append({"nome": s.name, "classe": "VoltageSource" if s.kind == "V" else "CurrentSource",
                         "fases": 1, "de": self.nodes[s.node], "para": "TERRA"})
        return rows


# ---------------------------------------------------------------------------
# leitura dos cards: registro de construtores
# ---------------------------------------------------------------------------
def _L_from(val, xopt, unit_scale=1e-3):
    """Indutância em H: mH se XOPT = 0, senão reatância em ohm a XOPT Hz."""
    if val is None:
        return 0.0
    return val * unit_scale if not xopt else val / (TWO_PI * xopt)


def _C_from(val, copt):
    """Capacitância em F: µF se COPT = 0, senão susceptância em µS a COPT Hz."""
    if val is None:
        return 0.0
    return val * 1e-6 if not copt else val * 1e-6 / (TWO_PI * copt)


def _load(cards_dir, name, default):
    p = Path(cards_dir) / f"{name}.json"
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


CARD_BUILDERS = {}     # tipo de card (nome do json) -> função(ckt, cards, ctx)
CASE_BUILDERS = {}     # chave do caso .json -> função(ckt, itens, ctx)


def card_builder(name):
    """Registra o construtor das classes de um tipo de card. Para um card
    novo: registre o tipo em atpcard.register_card e o construtor aqui."""
    def deco(fn):
        CARD_BUILDERS[name] = fn
        return fn
    return deco


def case_builder(name):
    def deco(fn):
        CASE_BUILDERS[name] = fn
        return fn
    return deco


@card_builder("rlc")
def _build_rlc(ckt, cards, ctx):
    xopt, copt = ctx["xopt"], ctx["copt"]
    for c in cards:
        a, b = ckt.node(c["n1"]), ckt.node(c["n2"])
        R, L, C = c.get("R") or 0.0, _L_from(c.get("L"), xopt), _C_from(c.get("C"), copt)
        nm = ckt.unique(f"RLC_{c['n1'].strip() or 'T'}_{c['n2'].strip() or 'T'}")
        if L == 0.0 and C == 0.0:
            if R == 0.0:
                ckt.warnings.append(f"{nm}: R, L e C nulos; tratado como chave fechada")
                R = R_ON_DEFAULT
            ckt.elements.append(Resistor(nm, [a], [b], [[R]]))
            continue
        mid = b
        if C > 0.0 and (L > 0.0 or R > 0.0):
            mid = ckt.node(f"_{nm}_x")
        if L > 0.0:
            ckt.elements.append(Inductor(nm, [a], [mid], [[L]], [[R]]))
        elif R > 0.0:
            ckt.elements.append(Resistor(nm, [a], [mid], [[R]]))
        if C > 0.0:
            ckt.elements.append(Capacitor(nm + "_C", [mid if (L > 0 or R > 0) else a], [b], [[C]]))


@card_builder("coupled")
def _build_coupled(ckt, cards, ctx):
    for g in cards:
        k = [ckt.node(r["n1"]) for r in g["rows"]]
        m = [ckt.node(r["n2"]) for r in g["rows"]]
        nm = ckt.unique(f"RL_{g['rows'][0]['n1'].strip()}")
        Rm = np.asarray(g["R"], float)
        Lm = np.asarray([[_L_from(x, ctx["xopt"]) for x in row] for row in g["L"]])
        if not np.any(Lm):
            ckt.elements.append(Resistor(nm, k, m, Rm))
        else:
            ckt.elements.append(Inductor(nm, k, m, Lm, Rm))


@card_builder("bergeron")
def _build_bergeron(ckt, cards, ctx):
    xopt, copt = ctx["xopt"], ctx["copt"]
    for g in cards:
        rows = g["rows"]
        k = [ckt.node(r["n1"]) for r in rows]
        m = [ckt.node(r["n2"]) for r in rows]
        nm = ckt.unique(f"LT_{rows[0]['n1'].strip()}_{rows[0]['n2'].strip()}")
        Rl, Ll, Cl = [], [], []
        length = rows[0].get("length") or 1.0
        for j in range(len(rows)):
            if j == 0 or rows[j].get("A") is not None:
                src = rows[j]
            else:   # -3 em branco: copia o modo aéreo do -2
                src = rows[1] if rows[1].get("A") is not None else rows[0]
            iline = int(src.get("iline") or 0)
            ln = src.get("length") or length
            if iline == 0:
                L_ = _L_from(src["A"], xopt)
                C_ = _C_from(src["B"], copt)
            elif iline == 1:     # A = Zc, B = velocidade
                L_ = src["A"] / src["B"]
                C_ = 1.0 / (src["A"] * src["B"])
            else:                # A = Zc, B = tempo de trânsito
                L_ = src["A"] * src["B"] / ln
                C_ = src["B"] / (src["A"] * ln)
            Rl.append(src.get("R") or 0.0)
            Ll.append(L_)
            Cl.append(C_)
        ckt.elements.append(BergeronLine(nm, k, m, Rl, Ll, Cl, length))


@card_builder("transformer")
def _build_sat_transformer(ckt, cards, ctx):
    xopt = ctx["xopt"]
    for c in cards:
        w = c["windings"]
        if len(w) < 2:
            continue
        if len(w) > 2:
            ckt.warnings.append(f"{c['name']}: {len(w)} enrolamentos; só os dois primeiros são modelados")
        w1, w2 = w[0], w[1]
        k = [ckt.node(w1["n1"]), ckt.node(w2["n1"])]
        m = [ckt.node(w1["n2"]), ckt.node(w2["n2"])]
        nm = ckt.unique(f"TR_{c['name']}")
        ckt.elements.append(SatTransformer(nm, k, m, w1["turns"], w2["turns"],
                                           w1.get("R") or 0.0, _L_from(w1.get("L"), xopt),
                                           w2.get("R") or 0.0, _L_from(w2.get("L"), xopt)))
        if c.get("rmag"):
            ckt.elements.append(Resistor(nm + "_Rm", [k[0]], [m[0]], [[c["rmag"]]]))
        pairs = [p for p in c.get("pairs") or [] if p[0] > 0]
        i0, f0 = c.get("I0"), c.get("flux0")
        Lm = None
        if pairs:
            Lm = pairs[0][1] / pairs[0][0]
            ckt.warnings.append(f"{nm}: saturação não modelada; magnetização linear com o 1º trecho da curva")
        elif i0 and f0:
            Lm = f0 / i0
        if Lm:
            ckt.elements.append(Inductor(nm + "_Lm", [k[0]], [m[0]], [[Lm]]))


def _pole_commands(bk, j, ckt=None):
    """Comandos do polo j, cada polo com o próprio tempo:
      "commands": [["open", 0.12], ["close", [tA, tB, tC]]]   (número = todos
                   os polos; lista = um tempo por polo, na ordem das fases)
      "commands_per_pole": [[...], [...], [...]]               (uma lista por polo)"""
    if "pole_delay_ms" in bk and ckt is not None and j == 0:
        ckt.warnings.append(f"{bk.get('name', 'disjuntor')}: 'pole_delay_ms' não é mais usado; "
                            "dê o tempo de cada polo em 'commands' (lista de tempos) ou 'commands_per_pole'")
    per = bk.get("commands_per_pole")
    src = per[j] if per else bk.get("commands", [])
    out = []
    for cmd, tt in src:
        if isinstance(tt, (list, tuple)):
            if j >= len(tt):
                raise ValueError(f"{bk.get('name')}: comando '{cmd}' tem {len(tt)} tempos, falta o do polo {j + 1}")
            tt = tt[j]
        out.append((cmd, float(tt)))
    return out


def _switch_id(c):
    return c.get("id") or f"{c['n1'].strip()}-{c['n2'].strip()}"


def _margin(*vals):
    """Primeira margem informada (> 0 ou explicitamente 0 no caso)."""
    for v in vals:
        if v is not None:
            return float(v)
    return 0.0


@card_builder("switch")
def _build_switches(ckt, cards, ctx):
    case_cfg = ctx["case"]
    gmargin = case_cfg.get("I_margin_A")
    cards_sw = {}
    for c in cards:
        tc = c.get("tclose")
        to = c.get("topen")
        if c.get("measuring"):
            tc, to = -1.0, 1e9
        tc = -1.0 if tc is None else tc
        to = 1e9 if to is None else to
        closed0 = tc < 0
        cmds = [] if closed0 else [("close", tc)]
        if to < 1e8 and to > tc:
            cmds.append(("open", to))
        cards_sw[_switch_id(c)] = (c, cmds, closed0)
    used = set()
    for bk in case_cfg.get("breakers", []):
        if "bus_from" in bk:          # disjuntor novo entre barras: _build_case_breakers
            continue
        ids = bk.get("switches") or [bk["switch"]]
        missing = [x for x in ids if x not in cards_sw]
        if missing:
            ckt.warnings.append(f"disjuntor {bk.get('name')}: chaves não encontradas no .atp: {missing}")
            continue
        k, m, cmds, closed0 = [], [], [], []
        for j, sid in enumerate(ids):
            c, cm, c0 = cards_sw[sid]
            used.add(sid)
            k.append(ckt.node(c["n1"]))
            m.append(ckt.node(c["n2"]))
            extra = _pole_commands(bk, j, ckt)
            cmds.append(extra if bk.get("replace_commands") else cm + extra)
            closed0.append(c0)
        if "closed0" in bk:
            c0 = bk["closed0"]
            closed0 = c0 if isinstance(c0, list) else [bool(c0)] * len(ids)
        ie = _margin(bk.get("I_margin"), cards_sw[ids[0]][0].get("ie") or None, gmargin)
        phs = [chr(65 + j) for j in range(len(ids))]
        ckt.elements.append(CircuitBreaker(ckt.unique(bk.get("name", "DJ_" + ids[0])), k, m, cmds, closed0,
                                           I_margin=ie, phases=phs, R_on=bk.get("R_on", R_ON_DEFAULT),
                                           R_off=bk.get("R_off", R_OFF_DEFAULT)))
    for sid, (c, cmds, closed0) in cards_sw.items():
        if sid in used:
            continue
        last = c["n1"].strip()[-1:].upper()
        sw = Switch(ckt.unique("SW_" + sid), [ckt.node(c["n1"])], [ckt.node(c["n2"])], [cmds],
                    [closed0], I_margin=_margin(c.get("ie") or None, gmargin),
                    phases=[last if last in "ABC" else "1"])
        sw.measuring = bool(c.get("measuring"))
        ckt.elements.append(sw)


@card_builder("source")
def _build_sources(ckt, cards, ctx):
    for c in cards:
        node = ckt.node(c["node"])
        a1 = c.get("A1") or 0.0
        ph = c.get("phase") or 0.0
        if a1:      # fase dada em segundos
            ph = -math.degrees(TWO_PI * c["freq"] * ph)
        tstart = c.get("tstart")
        tstart = -1.0 if tstart is None else tstart
        tstop = c.get("tstop")
        tstop = 1e9 if (tstop is None or tstop == 0) else tstop
        ckt.sources.append(VoltageSource(f"SRC_{c['node'].strip()}", node, c["amp"], c["freq"] or ckt.f0,
                                         ph, tstart, tstop, "I" if c.get("current") else "V"))


@card_builder("arrester")
def _build_arresters(ckt, cards, ctx):
    case_cfg = ctx["case"]
    if not case_cfg.get("arresters_enabled", True):
        return
    override = {}
    for a in case_cfg.get("arresters", []):
        for j, nd in enumerate(a["nodes"]):
            override[nd] = (f"{a['name']}_{chr(65 + j)}", a)
    for c in cards:
        n1 = c["n1"].strip()
        if n1 in override:
            continue
        if not c.get("V_pts"):
            ckt.warnings.append(f"para-raios em {n1}: sem curva V×I; use 'arresters' no caso.json")
            continue
        ckt.elements.append(SurgeArrester(ckt.unique(f"PR_{n1}"), [ckt.node(n1)], [ckt.node(c["n2"])],
                                          c["V_pts"], c["I_pts"]))
    for nd, (nm, a) in override.items():
        scale = 1e3 if a.get("V_unit", "kV") == "kV" else 1.0
        ckt.elements.append(SurgeArrester(ckt.unique(nm), [ckt.node(nd)], [-1],
                                          np.asarray(a["V"], float) * scale, a["I_A"]))


@case_builder("faults")
def _build_faults(ckt, items, ctx):
    for f in items:
        bus = f["bus"]
        ftype = f.get("type", "AG").upper()
        phs = [ch for ch in ftype if ch in "ABC"]
        nodes = [ckt.node(f"{bus}{ph}") for ph in phs]
        R_f, R_g = f.get("R_f", 0.01), f.get("R_g", 0.0)
        name = ckt.unique(f.get("name", f"F_{bus}_{ftype}"))
        if "G" in ftype and R_g > 0:
            fp = ckt.node(f"_{name}_F")
            ckt.elements.append(Resistor(name + "_Rg", [fp], [-1], [[R_g]]))
            m = [fp] * len(nodes)
        elif "G" in ftype:
            m = [-1] * len(nodes)
        elif len(nodes) == 2:
            nodes, m = [nodes[0]], [nodes[1]]
            phs = [phs[0] + phs[1]]
        else:
            fp = ckt.node(f"_{name}_F")
            ckt.elements.append(Resistor(name + "_Rn", [fp], [-1], [[1e6]]))
            m = [fp] * len(nodes)
        ckt.elements.append(Fault(name, nodes, m, f["t_fault"], f.get("t_clear"), R_f, ftype,
                                  I_margin=_margin(f.get("I_margin"), ctx["case"].get("I_margin_A")),
                                  phases=phs))


@case_builder("transformers")
def _build_case_transformers(ckt, items, ctx):
    for tcfg in items:
        for nd in tcfg["hv"] + tcfg["lv"]:
            ckt.node(nd)
        tr = Transformer(ckt.unique(tcfg.get("name", "TR")), ckt.index, tcfg, ckt.f0)
        ckt.elements.append(tr)
        conn = tcfg.get("connection", "YNyn0").upper()
        rest = conn[2:] if conn.startswith("YN") else conn[1:]
        for side, isd in ((tcfg["hv"], conn.startswith("D")), (tcfg["lv"], rest.startswith("D"))):
            if isd:   # delta sem referência de terra: resistência alta para não deixar G singular
                ckt.elements.append(Resistor(f"{tr.name}_ref_{side[0]}", [ckt.index[x] for x in side],
                                             [-1] * 3, np.eye(3) * 1e7))


def _bus_of(ckt, i):
    nm = ckt.nodes[i]
    return nm[:-1] if nm[-1:].upper() in "ABC" else nm


@case_builder("reconnect")
def _build_reconnect(ckt, items, ctx):
    """Troca barras de elementos já criados. Cada item:
    {"buses": ["V06", "V07"], "replace": {"V06": "PR6", "V07": "PR7"}, "index": 0}
    acha os elementos ligados exatamente a essas barras (todas as fases) e
    passa os nós de cada barra para a barra nova, fase a fase."""
    for r in items:
        buses = set(r["buses"])
        hits = [e for e in ckt.elements
                if {_bus_of(ckt, i) for i in list(e.k) + list(e.m) if i >= 0} == buses]
        if r.get("index") is not None and hits:
            hits = [hits[r["index"]]]
        if not hits:
            ckt.warnings.append(f"reconnect: nenhum elemento entre as barras {sorted(buses)}")
            continue
        if len(hits) > 1 and r.get("index") is None:
            ckt.warnings.append(f"reconnect: {len(hits)} elementos entre {sorted(buses)}; todos foram religados "
                                "(use 'index' para escolher um)")
        for e in hits:
            for arr in (e.k, e.m):
                for j, i in enumerate(arr):
                    if i < 0:
                        continue
                    b = _bus_of(ckt, i)
                    if b in r["replace"]:
                        arr[j] = ckt.node(r["replace"][b] + ckt.nodes[i][len(b):])


@case_builder("breakers")
def _build_case_breakers(ckt, items, ctx):
    """Disjuntores novos entre duas barras (os definidos por chaves do .atp
    são tratados em _build_switches). Cada item:
    {"name": "DJ6", "bus_from": "V06", "bus_to": "PR6", "phases": "ABC",
     "closed0": true, "commands": [["open", 0.12], ["close", 0.62]],
     "commands": [["open", 0.12], ["close", [0.6195, 0.6200, 0.6183]]]}
    ou "commands_per_pole": [[...], [...], [...]]."""
    for bk in items:
        if "bus_from" not in bk:
            continue
        phs = list(bk.get("phases", "ABC"))
        k = [ckt.node(bk["bus_from"] + ph) for ph in phs]
        m = [ckt.node(bk["bus_to"] + ph) for ph in phs]
        cmds = [_pole_commands(bk, j, ckt) for j in range(len(phs))]
        c0 = bk.get("closed0", True)
        closed0 = c0 if isinstance(c0, list) else [bool(c0)] * len(phs)
        ckt.elements.append(CircuitBreaker(ckt.unique(bk.get("name", f"DJ_{bk['bus_from']}_{bk['bus_to']}")),
                                           k, m, cmds, closed0,
                                           I_margin=_margin(bk.get("I_margin"), ctx["case"].get("I_margin_A")),
                                           phases=phs, R_on=bk.get("R_on", R_ON_DEFAULT),
                                           R_off=bk.get("R_off", R_OFF_DEFAULT)))


# ordem de aplicação do caso: primeiro a topologia, depois o que se pendura nela
CASE_ORDER = ["reconnect", "breakers", "faults", "transformers"]


STANDARD_KV = [13.8, 34.5, 69.0, 88.0, 115.0, 138.0, 230.0, 345.0, 440.0, 500.0, 525.0, 765.0, 800.0]


def v_base_from_nominal(v_ff_rms_kV=None, v_ft_rms_kV=None):
    """Base de tensão (kV de pico, fase-terra) a partir da tensão nominal:
    V_base = V_ff·√2/√3 = V_ft·√2."""
    if v_ff_rms_kV:
        return v_ff_rms_kV * math.sqrt(2.0 / 3.0)
    if v_ft_rms_kV:
        return v_ft_rms_kV * math.sqrt(2.0)
    return None


def infer_v_base_from_atp(cards_dir):
    """Deduz a tensão nominal do .atp quando o caso não a informa. O cartão
    MISC (dt, tmax, XOPT, COPT, EPSILN) não tem tensão; usa-se o maior
    enrolamento dos cards TRANSFORMER (TURNS em kV eficaz: fase-terra se um
    dos nós do enrolamento é a terra, fase-fase se ligado entre fases),
    aproximado à tensão padronizada mais próxima quando a diferença é
    menor que 1%. Devolve (V_base_kV, descrição) ou (None, motivo)."""
    best = None
    for c in _load(cards_dir, "transformer", []):
        for w in c.get("windings", []):
            if not w.get("turns"):
                continue
            to_ground = not (w["n1"] or "").strip() or not (w["n2"] or "").strip()
            vff = w["turns"] * math.sqrt(3.0) if to_ground else w["turns"]
            if best is None or vff > best[0]:
                best = (vff, c.get("name"), w["turns"], to_ground)
    if best is None:
        return None, "o .atp não tem enrolamentos de transformador para deduzir a tensão nominal"
    vff, name, turns, tg = best
    std = min(STANDARD_KV, key=lambda x: abs(x - vff))
    used = std if abs(std - vff) / vff < 0.01 else vff
    how = (f"deduzida do transformador {name}: TURNS = {turns:g} kV "
           f"({'fase-terra' if tg else 'fase-fase'}) -> {vff:.3f} kV fase-fase"
           + (f", aproximada para a tensão padronizada de {std:g} kV" if used == std else ""))
    return v_base_from_nominal(v_ff_rms_kV=used), how


def v_base_kV(case_cfg, cards_dir):
    """Base de tensão (kV de pico fase-terra), na ordem: V_base_kV do caso;
    V_nom_ff_kV (eficaz fase-fase); V_nom_ft_kV (eficaz fase-terra);
    dedução pelo .atp. Devolve (valor, origem)."""
    if case_cfg.get("V_base_kV"):
        return float(case_cfg["V_base_kV"]), "V_base_kV do caso"
    if case_cfg.get("V_nom_ff_kV"):
        return v_base_from_nominal(v_ff_rms_kV=case_cfg["V_nom_ff_kV"]), \
            f"V_nom_ff_kV = {case_cfg['V_nom_ff_kV']:g} kV do caso (x √2/√3)"
    if case_cfg.get("V_nom_ft_kV"):
        return v_base_from_nominal(v_ft_rms_kV=case_cfg["V_nom_ft_kV"]), \
            f"V_nom_ft_kV = {case_cfg['V_nom_ft_kV']:g} kV do caso (x √2)"
    return infer_v_base_from_atp(cards_dir)


def load_models(cards_dir, case_cfg):
    """Lê todos os cards em json e inicializa as classes correspondentes,
    na ordem do registro CARD_BUILDERS; depois aplica o caso .json."""
    ckt = Circuit()
    misc = _load(cards_dir, "misc", {})
    ckt.name = misc.get("case_name", "caso")
    xopt, copt = misc.get("xopt", 0.0) or 0.0, misc.get("copt", 0.0) or 0.0
    ckt.dt = case_cfg.get("dt") or misc.get("dt") or 1e-6
    ckt.t_max = case_cfg.get("t_max") or misc.get("tmax") or 0.1
    ckt.f0 = case_cfg.get("f0") or misc.get("power_frequency") or (xopt if xopt else 60.0)
    ckt.V_base, ckt.V_base_origem = v_base_kV(case_cfg, cards_dir)
    ckt.maxit_pr = int(case_cfg.get("maxit_pr") or SurgeArrester.max_iter)
    ctx = {"xopt": xopt, "copt": copt, "case": case_cfg}
    for name, fn in CARD_BUILDERS.items():
        fn(ckt, _load(cards_dir, name, []), ctx)
    for key in CASE_ORDER + [k for k in CASE_BUILDERS if k not in CASE_ORDER]:
        CASE_BUILDERS[key](ckt, case_cfg.get(key, []), ctx)
    known = set(CARD_BUILDERS) | {"misc", "output", "unsupported", "warnings"}
    for p in sorted(Path(cards_dir).glob("*.json")):
        if p.stem not in known:
            ckt.warnings.append(f"cards/{p.name}: tipo de card sem construtor em model_emt (CARD_BUILDERS)")
    for u in _load(cards_dir, "unsupported", []):
        ckt.warnings.append(f"linha {u['line_no']}: card não lido ({u['kind']}) ficou fora do modelo")
    for w in _load(cards_dir, "warnings", []):
        ckt.warnings.append(w)
    ckt.check_floating()
    return ckt


CARD_TO_CLASS = {
    "rlc": "Resistor / Inductor / Capacitor",
    "coupled": "Inductor (RL acoplado) ou Resistor",
    "bergeron": "BergeronLine",
    "transformer": "SatTransformer (+ Resistor/Inductor de magnetização)",
    "switch": "Switch, ou CircuitBreaker pelo caso.json",
    "source": "VoltageSource",
    "arrester": "SurgeArrester",
    "caso.json faults": "Fault",
    "caso.json transformers": "Transformer",
}
