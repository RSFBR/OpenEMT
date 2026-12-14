"""
debbug.py
Registro de depuração da simulação, gravado em debug/<caso>/:
  G_inicial.csv          matriz G em t = 0, rotulada pelos nós
  elementos_inicial.csv  G_eq, I_hist e estado de cada elemento e fase
  log_G.csv              log de estados da G: uma linha por posição (i, j)
                         alterada, com tempo, valor anterior, valor novo e
                         descrição dos eventos que a mudaram
  eventos_G.csv          uma linha por evento e posição de G alterada
  G_t<tempo>.csv         retrato de G depois de cada evento
  historicos.csv         v, i, I_hist e estado a cada N passos
  debug.log, resumo.txt
No modo normal usa-se o NullLogger, que não grava nada.
"""
import csv
import datetime as _dt
import json
from pathlib import Path

import numpy as np
import pandas as pd


class NullLogger:
    def dump_G_initial(self, G, circuit): pass
    def log_G_change(self, step, t, events, G_old, G_new, circuit): pass
    def _log_states(self, step, t, events, pos, G_old, G_new, lab):
        """log_G.csv: cada posição alterada (só i <= j, pois G é simétrica),
        com os elementos e eventos que tocam a linha ou a coluna."""
        for i, j in pos:
            if i > j:
                continue
            who = [(e, et, d) for e, et, d in events if i in e.node_set() or j in e.node_set()]
            self._lgw.writerow([f"{t:.9e}", step, f"({i}, {j})", i, j, lab[i], lab[j],
                                "; ".join(dict.fromkeys(e.name for e, _, _ in who)),
                                repr(float(G_old[i, j])), repr(float(G_new[i, j])),
                                repr(float(G_new[i, j] - G_old[i, j])),
                                "; ".join(f"{et}: {d}" for _, et, d in who)])
            self.n_G_changes += 1
        self._lg.flush()

    def log_history(self, step, t, circuit): pass
    def log(self, msg, level="INFO"): pass
    def write_summary(self, info): pass
    def close(self): pass


class DebugLogger(NullLogger):
    def __init__(self, out_dir, every=10, snapshots=True, max_snapshots=200):
        self.dir = Path(out_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.every = max(1, int(every))
        self.snapshots = snapshots
        self.max_snapshots = max_snapshots
        self.n_snap = 0
        self.event_id = 0
        self.counts = {}
        self.max_dG = 0.0
        self._log = open(self.dir / "debug.log", "w", encoding="utf-8")
        self._ev = open(self.dir / "eventos_G.csv", "w", newline="", encoding="utf-8")
        self._evw = csv.writer(self._ev)
        self._evw.writerow(["id_evento", "passo", "t", "elemento", "classe", "tipo_evento", "i", "j",
                            "no_i", "no_j", "G_antes", "G_depois", "delta_G",
                            "I_hist_antes", "I_hist_depois", "descricao"])
        self._lg = open(self.dir / "log_G.csv", "w", newline="", encoding="utf-8")
        self._lgw = csv.writer(self._lg)
        self._lgw.writerow(["t", "passo", "posicao", "i", "j", "no_i", "no_j", "elementos",
                            "G_anterior", "G_novo", "delta_G", "descricao"])
        self._hi = open(self.dir / "historicos.csv", "w", newline="", encoding="utf-8")
        self._hiw = csv.writer(self._hi)
        self._hiw.writerow(["passo", "t", "elemento", "classe", "fase", "v_km", "i", "G_eq", "I_hist", "estado"])
        self.log("debug iniciado")

    def _labels(self, circuit):
        return circuit.nodes + ["TERRA"]

    def log(self, msg, level="INFO"):
        stamp = _dt.datetime.now().strftime("%H:%M:%S")
        self._log.write(f"{stamp} [{level}] {msg}\n")
        self._log.flush()

    def _save_matrix(self, G, circuit, name):
        lab = circuit.nodes
        n = len(lab)
        pd.DataFrame(G[:n, :n], index=lab, columns=lab).to_csv(self.dir / name)

    def dump_G_initial(self, G, circuit):
        self._save_matrix(G, circuit, "G_inicial.csv")
        rows = []
        for e in circuit.elements:
            for a, r in enumerate(e.state_rows()):
                ki, mi = int(e.k[a]), int(e.m[a])
                rows.append({"elemento": e.name, "classe": e.kind, **r,
                             "no_k": circuit.nodes[ki] if ki >= 0 else "TERRA",
                             "no_m": circuit.nodes[mi] if mi >= 0 else "TERRA",
                             "idx_k": ki, "idx_m": mi})
        pd.DataFrame(rows).to_csv(self.dir / "elementos_inicial.csv", index=False)
        self.n_G_changes = 0
        self.log(f"G inicial gravada ({circuit.n} nós, {len(circuit.elements)} elementos)")

    def log_G_change(self, step, t, events, G_old, G_new, circuit):
        lab = self._labels(circuit)
        n = circuit.n
        diff = ~np.isclose(G_old[:n, :n], G_new[:n, :n], rtol=1e-12, atol=0.0)
        pos = np.argwhere(diff)
        for elem, etype, desc in events:
            self.event_id += 1
            self.counts[etype] = self.counts.get(etype, 0) + 1
            ns = elem.node_set()
            mine = [(i, j) for i, j in pos if i in ns or j in ns] or [(-1, -1)]
            for i, j in mine:
                if i < 0:
                    self._evw.writerow([self.event_id, step, f"{t:.9e}", elem.name, elem.kind, etype,
                                        "", "", "", "", "", "", "", "", float(np.sum(elem.I_hist)), desc])
                    continue
                d = G_new[i, j] - G_old[i, j]
                self.max_dG = max(self.max_dG, abs(d))
                self._evw.writerow([self.event_id, step, f"{t:.9e}", elem.name, elem.kind, etype, i, j,
                                    lab[i], lab[j], G_old[i, j], G_new[i, j], d, "",
                                    float(np.sum(elem.I_hist)), desc])
            self.log(f"t={t:.6e} s passo {step}: {etype} {desc}")
        self._ev.flush()
        self._log_states(step, t, events, pos, G_old, G_new, lab)
        if self.snapshots and self.n_snap < self.max_snapshots:
            self.n_snap += 1
            self._save_matrix(G_new, circuit, f"G_t{t:.6e}.csv")

    def log_history(self, step, t, circuit):
        if step % self.every:
            return
        for e in circuit.elements:
            for r in e.state_rows():
                self._hiw.writerow([step, f"{t:.9e}", e.name, e.kind, r["fase"], r["v_km"], r["i"],
                                    r["G_eq"], r["I_hist"], r["estado"]])

    def write_summary(self, info):
        lines = ["Resumo da simulação (modo debug)", "=" * 40]
        lines.append("Eventos por tipo:")
        for k, v in sorted(self.counts.items()):
            lines.append(f"  {k}: {v}")
        lines.append(f"Maior |delta_G|: {self.max_dG:.6g} S")
        lines.append(f"Posições de G alteradas (log_G.csv): {getattr(self, 'n_G_changes', 0)}")
        for k, v in info.items():
            if isinstance(v, pd.DataFrame):
                lines.append(f"\n{k}:\n{v.to_string(index=False)}")
            else:
                lines.append(f"{k}: {v}")
        (self.dir / "resumo.txt").write_text("\n".join(lines), encoding="utf-8")
        self.log("resumo gravado")

    def close(self):
        for f in (self._log, self._ev, self._lg, self._hi):
            try:
                f.close()
            except Exception:
                pass
