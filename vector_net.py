"""
vector_net.py
Passo no tempo vetorizado. Em vez de chamar stamp_I e calc_values de cada
elemento (milhares de chamadas pequenas por passo), os elementos de mesma
classe são reunidos em vetores globais e atualizados de uma vez:

  vb = D · v                    tensões de todos os ramos (D: incidência)
  I  = M · H                    injeções de todos os termos históricos H
  R, L acoplado, C, chaves,     fórmulas de Dommel com matrizes em blocos
  transformador saturável,      (G_eq e B de cada elemento na diagonal)
  para-raios por trechos
  linhas Bergeron               buffer circular único (passo, 4, modos) e
                                interpolação do atraso de todos os modos

As fórmulas são as mesmas de model_emt.py; só a organização muda. Os
atributos v, i, I_hist (e energia, i_max dos para-raios) de cada elemento
passam a ser vistas dos vetores globais, para que gravação, debug e
resumos continuem lendo os elementos normalmente.

Um elemento de classe não reconhecida (ou que redefina stamp_I ou
calc_values) continua sendo tratado pelos próprios métodos.
"""
import numpy as np
import scipy.sparse as sp

from model_emt import (BergeronLine, Capacitor, Element, Inductor, Resistor, SatTransformer,
                       SurgeArrester, Switch)


def _uses(e, cls):
    """e usa as fórmulas padrão de cls (não redefine stamp_I/calc_values)."""
    t = type(e)
    return (isinstance(e, cls) and t.calc_values is cls.calc_values
            and t.stamp_I is cls.stamp_I)


class VectorNet:
    def __init__(self, circuit, dt):
        self.c = circuit
        self.dt = dt
        self.n1 = circuit.n + 1
        els = circuit.elements
        self.L = [e for e in els if _uses(e, Inductor)]
        self.C = [e for e in els if _uses(e, Capacitor)]
        self.R = [e for e in els if _uses(e, Resistor)]
        self.SW = [e for e in els if _uses(e, Switch)]
        self.SAT = [e for e in els if _uses(e, SatTransformer)]
        self.PR = [e for e in els if _uses(e, SurgeArrester)]
        self.BL = [e for e in els if _uses(e, BergeronLine)]
        done = {id(e) for g in (self.L, self.C, self.R, self.SW, self.SAT, self.PR, self.BL) for e in g}
        self.other = [e for e in els if id(e) not in done]
        self._build()

    # ------------------------------------------------------------------
    # montagem dos vetores e matrizes (uma vez, depois da inicialização)
    # ------------------------------------------------------------------
    def _col(self, x):
        return int(x) if x >= 0 else self.n1 - 1

    def _build(self):
        n1 = self.n1
        # ramos: tensões vb = D·v (ordem: L, C, R, SW, SAT, PR)
        self.br = {}
        rows, cols, vals = [], [], []
        nb = 0
        for key, grp in (("L", self.L), ("C", self.C), ("R", self.R), ("SW", self.SW),
                         ("SAT", self.SAT), ("PR", self.PR)):
            start = nb
            for e in grp:
                for a in range(e.p):
                    rows += [nb, nb]
                    cols += [self._col(e.k[a]), self._col(e.m[a])]
                    vals += [1.0, -1.0]
                    nb += 1
            self.br[key] = slice(start, nb)
        self.nb = nb
        self.D = sp.csr_matrix((vals, (rows, cols)), shape=(nb, n1))
        self.D_pr = self.D[self.br["PR"]]
        self.vb = np.zeros(nb)
        self.ib = np.zeros(nb)

        # históricos: H (ordem: L, C, SAT, PR, linhas lado k, linhas lado m)
        self.hs = {}
        hr, hc, hv = [], [], []
        nh = 0
        for key, grp in (("L", self.L), ("C", self.C), ("SAT", self.SAT), ("PR", self.PR)):
            start = nh
            for e in grp:
                for a in range(e.p):        # sai de k, entra em m
                    hr += [self._col(e.k[a]), self._col(e.m[a])]
                    hc += [nh, nh]
                    hv += [-1.0, 1.0]
                    nh += 1
            self.hs[key] = slice(start, nh)
        self.nm = sum(e.p for e in self.BL)
        for side in ("Bk", "Bm"):
            start = nh
            for e in self.BL:
                nodes = e.k if side == "Bk" else e.m
                for a in range(e.p):        # injeção −T·I nos nós do lado
                    hr.append(self._col(nodes[a]))
                    hc.append(nh)
                    hv.append(-1.0)
                    nh += 1
            self.hs[side] = slice(start, nh)
        self.nh = nh
        self.M = sp.csr_matrix((hv, (hr, hc)), shape=(n1, nh))
        self.H = np.zeros(nh)

        self._build_linear()
        self._build_switches()
        self._build_sat()
        self._build_pr()
        self._build_lines()

    def _bind(self, grp, key, hist=True):
        """Copia v, i e I_hist dos elementos para os vetores globais e troca
        os atributos por vistas desses vetores."""
        b = self.br[key].start
        h = self.hs[key].start if hist else None
        for e in grp:
            s = slice(b, b + e.p)
            self.vb[s] = e.v
            self.ib[s] = e.i
            e.v, e.i = self.vb[s], self.ib[s]
            if hist:
                hs = slice(h, h + e.p)
                self.H[hs] = e.I_hist
                e.I_hist = self.H[hs]
                h += e.p
            b += e.p

    def _build_linear(self):
        bd = lambda mats: sp.block_diag(mats, format="csr") if mats else None
        self.G_L = bd([e.G_eq for e in self.L])
        self.B_L = bd([e.B for e in self.L])
        self.G_C = bd([e.G_eq for e in self.C])
        self.G_R = bd([e.G_eq for e in self.R])
        self._bind(self.L, "L")
        self._bind(self.C, "C")
        self._bind(self.R, "R", hist=False)

    def _build_switches(self):
        self.i_prev = np.zeros(self.br["SW"].stop - self.br["SW"].start)
        b = 0
        for e in self.SW:
            s = slice(b, b + e.p)
            self.i_prev[s] = e.i_prev
            e.i_prev = self.i_prev[s]
            b += e.p
        self._bind(self.SW, "SW", hist=False)
        self.g_sw = np.zeros(len(self.i_prev))
        self.refresh_switches()

    def refresh_switches(self):
        """Condutância de cada polo (depois de um evento de chave)."""
        b = 0
        for e in self.SW:
            self.g_sw[b:b + e.p] = np.diag(e.G_eq)
            b += e.p

    def _build_sat(self):
        ns = len(self.SAT)
        self.sat_a = np.array([e.a for e in self.SAT]).reshape(ns, 2) if ns else np.zeros((0, 2))
        self.sat_g = np.array([e.g for e in self.SAT])
        self.sat_B = np.array([e.B for e in self.SAT])
        self.sat_Ih1 = np.array([e.Ih1 for e in self.SAT], dtype=float)
        self._bind(self.SAT, "SAT")

    def _build_pr(self):
        rows = [(e, a) for e in self.PR for a in range(e.p)]
        self.pr_rows = rows
        nr = len(rows)
        nseg = max((len(e.g_seg) for e in self.PR), default=1)
        self.pr_g = np.zeros((nr, nseg))
        self.pr_ih = np.zeros((nr, nseg))
        self.pr_edges = np.full((nr, nseg), np.inf)
        self.pr_last = np.zeros(nr, dtype=int)
        for r, (e, a) in enumerate(rows):
            ns = len(e.g_seg)
            self.pr_g[r, :ns], self.pr_g[r, ns:] = e.g_seg, e.g_seg[-1]
            self.pr_ih[r, :ns], self.pr_ih[r, ns:] = e.ih_seg, e.ih_seg[-1]
            self.pr_edges[r, :ns] = e.V_edges
            self.pr_last[r] = ns - 1
        self.pr_r = np.arange(nr)
        self.pr_seg = np.array([e.segment[a] for e, a in rows], dtype=int)
        self.pr_sgn = np.array([e.sign[a] for e, a in rows], dtype=float)
        self.pr_energy = np.zeros(nr)
        self.pr_imax = np.zeros(nr)
        self.pr_pprev = np.zeros(nr)
        r = 0
        for e in self.PR:
            s = slice(r, r + e.p)
            for name, arr in (("energy", self.pr_energy), ("i_max", self.pr_imax), ("p_prev", self.pr_pprev)):
                arr[s] = getattr(e, name)
                setattr(e, name, arr[s])
            r += e.p
        self._bind(self.PR, "PR")
        self.pr_dt = self.PR[0].dt if self.PR else self.dt
        self.pr_hist()

    def pr_hist(self):
        if len(self.pr_rows):
            self.H[self.hs["PR"]] = self.pr_sgn * self.pr_ih[self.pr_r, self.pr_seg]

    def _build_lines(self):
        nm = self.nm
        if not nm:
            return
        self.tau = np.concatenate([e.tau for e in self.BL])
        self.Z = np.concatenate([e.Z for e in self.BL])
        self.h = np.concatenate([e.h for e in self.BL])
        self.T = sp.block_diag([e.T for e in self.BL], format="csr")
        self.TT = self.T.T.tocsr()
        self.kidx = np.concatenate([e.k for e in self.BL])
        self.midx = np.concatenate([e.m for e in self.BL])
        self.NB = max(e.nbuf for e in self.BL)
        self.buf = np.zeros((self.NB, 4, nm))
        self.cols = np.arange(nm)
        self.delay = self.tau / self.dt
        self.v_ln = np.zeros(nm)
        self.i_ln = np.zeros(nm)
        c = 0
        hk = self.hs["Bk"].start
        for e in self.BL:
            s = slice(c, c + e.p)
            for j in range(e.nbuf):              # histórico em [-τ, 0] de cada linha
                n = -j
                self.buf[n % self.NB, :, s] = e.buf[n % e.nbuf]
            self.v_ln[s] = e.v
            self.i_ln[s] = e.i
            e.v, e.i = self.v_ln[s], self.i_ln[s]
            e.I_hist = self.H[hk + c:hk + c + e.p]
            c += e.p
        self.Ik = np.zeros(nm)
        self.Im = np.zeros(nm)

    # ------------------------------------------------------------------
    # passo
    # ------------------------------------------------------------------
    def line_history(self, n):
        """Correntes históricas das linhas para o passo n (uma vez por passo)."""
        if not self.nm:
            return
        s = n - self.delay
        n0 = np.floor(s).astype(int)
        fr = s - n0
        a = self.buf[n0 % self.NB, :, self.cols]          # (nm, 4)
        b = self.buf[(n0 + 1) % self.NB, :, self.cols]
        vk, vm, ikm, imk = ((1 - fr)[:, None] * a + fr[:, None] * b).T
        Z, h = self.Z, self.h
        self.Ik = -(1 + h) / 2 * (vm / Z + h * imk) - (1 - h) / 2 * (vk / Z + h * ikm)
        self.Im = -(1 + h) / 2 * (vk / Z + h * ikm) - (1 - h) / 2 * (vm / Z + h * imk)
        self.H[self.hs["Bk"]] = self.T @ self.Ik
        self.H[self.hs["Bm"]] = self.T @ self.Im

    def injections(self, t, n):
        I = self.M @ self.H
        for e in self.other:
            e.stamp_I(I, t, n)
        return I

    def pr_check(self, v):
        """Trecho e sinal de cada fase de para-raios para a solução v.
        Devolve (linhas que mudaram, trecho novo, sinal novo)."""
        if not len(self.pr_rows):
            return None
        vb = self.D_pr @ v
        seg = (self.pr_edges < np.abs(vb)[:, None]).sum(axis=1)
        seg = np.minimum(seg, self.pr_last)
        sgn = np.where(vb >= 0, 1.0, -1.0)
        diff = (seg != self.pr_seg) | ((sgn != self.pr_sgn) & (seg > 0))
        if not diff.any():
            return None
        return np.where(diff)[0], seg, sgn

    def pr_update(self, changed, seg, sgn, v, it):
        """Aplica os trechos novos; devolve os eventos para o log da G."""
        old = self.pr_seg.copy()
        self.pr_seg[changed] = seg[changed]
        self.pr_sgn[changed] = sgn[changed]
        self.pr_hist()
        evs, touched = [], {}
        r = 0
        for e in self.PR:
            s = slice(r, r + e.p)
            touched[id(e)] = (e, s)
            r += e.p
        done = set()
        for j in changed:
            e, a = self.pr_rows[j]
            _, s = touched[id(e)]
            if id(e) not in done:
                e.segment = self.pr_seg[s].copy()
                e.sign = self.pr_sgn[s].copy()
                e._remount = True
                e.calc_companion(self.dt)
                e.I_hist = self.H[self.hs["PR"]][s]
                done.add(id(e))
            evs.append((e, "PR_SEGMENTO", f"{e.name}: trecho {old[j] + 1} -> {seg[j] + 1}, "
                        f"v = {v[e.k[a]]:.1f} V (iteração {it})"))
        return evs

    def calc_values(self, v, t, n):
        vb = self.D @ v
        self.vb[:] = vb
        if self.L:
            s, hs = self.br["L"], self.hs["L"]
            i = self.G_L @ vb[s] + self.H[hs]
            self.ib[s] = i
            self.H[hs] = self.G_L @ (vb[s] + self.B_L @ i)
        if self.C:
            s, hs = self.br["C"], self.hs["C"]
            i = self.G_C @ vb[s] + self.H[hs]
            self.ib[s] = i
            self.H[hs] = -(self.G_C @ vb[s]) - i
        if self.R:
            s = self.br["R"]
            self.ib[s] = self.G_R @ vb[s]
        if self.SW:
            s = self.br["SW"]
            self.i_prev[:] = self.ib[s]
            self.ib[s] = self.g_sw * vb[s]
        if self.SAT:
            s, hs = self.br["SAT"], self.hs["SAT"]
            v2 = vb[s].reshape(-1, 2)
            u = (self.sat_a * v2).sum(axis=1)
            i1 = self.sat_g * u + self.sat_Ih1
            self.sat_Ih1 = self.sat_g * (u + self.sat_B * i1)
            self.ib[s] = (self.sat_a * i1[:, None]).ravel()
            self.H[hs] = (self.sat_a * self.sat_Ih1[:, None]).ravel()
        if len(self.pr_rows):
            s = self.br["PR"]
            x = vb[s]
            i = self.pr_g[self.pr_r, self.pr_seg] * x + self.pr_sgn * self.pr_ih[self.pr_r, self.pr_seg]
            self.ib[s] = i
            pw = x * i
            self.pr_energy += 0.5 * self.pr_dt * (pw + self.pr_pprev)
            self.pr_pprev[:] = pw
            np.maximum(self.pr_imax, np.abs(i), out=self.pr_imax)
        if self.nm:
            vk = self.TT @ v[self.kidx]
            vm = self.TT @ v[self.midx]
            ikm = vk / self.Z + self.Ik
            imk = vm / self.Z + self.Im
            slot = self.buf[n % self.NB]
            slot[0], slot[1], slot[2], slot[3] = vk, vm, ikm, imk
            self.v_ln[:] = v[self.kidx]
            self.i_ln[:] = self.T @ ikm
        for e in self.other:
            e.calc_values(v, t, n)

    def finish(self):
        """Devolve aos transformadores saturáveis os escalares i1 e Ih1."""
        for j, e in enumerate(self.SAT):
            e.Ih1 = float(self.sat_Ih1[j])
            e.i1 = float(e.i[0] / e.a[0]) if e.a[0] else 0.0
