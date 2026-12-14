"""
atpcard.py
Leitura, conversão e reconstrução de arquivos .atp (colunas fixas do ATP
Rule Book), sem nada específico de um caso.

atp2card(atp_path, cards_dir)  percorre o .atp e grava um json por tipo de card
json2card(cards_dir)           reconstrói as linhas do .atp a partir dos json
validate_atp(atp_path, dir)    reconstrói o .atp, relê e compara card a card
load_case(case_path)           lê o caso .json (disjuntores, faltas, PR, ...)

Os tipos de card ficam num registro (CARD_TYPES). Cada tipo declara:
  - section: seção do .atp em que aparece (BRANCH, SWITCH, SOURCE)
  - match(line, code, up, parser): diz se a linha começa um card desse tipo
  - parse(parser, line, lineno): lê o card (pode consumir linhas seguintes)
  - write(card, vintage): devolve as linhas do card para a reconstrução
Para acrescentar um card novo, escreva essas funções e chame
register_card(...). Linhas que nenhum tipo reconhece vão para
unsupported.json, com aviso, e a validação aponta.

Tipos já registrados
  rlc          ramo RLC série (narrow e $VINTAGE,1), inclusive por referência
  coupled      RL acoplado 51, 52, 53... (matriz cheia ou sequência)
  bergeron     linhas Bergeron -1, -2, -3 (ILINE 0, 1, 2)
  transformer  TRANSFORMER saturável (estrela), inclusive cópias por referência
  arrester     tipo 92 (5555 exponencial, 4444 por trechos) e tipo 99 (I, V)
  switch       chaves controladas por tempo e MEASURING
  source       fontes tipo 14 (cossenoidal) e 11 (degrau)
Ignorados com aviso: TACS, MODELS, $INCLUDE, BCTRAN com USE AR.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import tempfile
from pathlib import Path

SECTIONS = ["BRANCH", "SWITCH", "SOURCE", "OUTPUT", "PLOT", "END"]


# ---------------------------------------------------------------------------
# campos de colunas fixas
# ---------------------------------------------------------------------------
def fld(line, a, b):
    """Colunas a..b (1-based, inclusivas), como no Rule Book."""
    return line[a - 1:b] if len(line) >= a else ""


def num(s):
    s = (s or "").strip()
    if not s:
        return None
    s = s.replace("D", "E").replace("d", "e")
    try:
        return float(s)
    except ValueError:
        fixed = re.sub(r"(?<=[0-9.])([+-]\d+)$", r"E\1", s)   # 1.5-3 -> 1.5E-3
        try:
            return float(fixed)
        except ValueError:
            return None


def fmt(x, w):
    """Número no estilo Fortran que cabe em w colunas."""
    if x is None:
        return " " * w
    x = float(x)
    for prec in range(min(w - 1, 15), 0, -1):
        s = f"{x:.{prec}G}"
        if "E" in s:
            m, e = s.split("E")
            if "." not in m:
                m += "."
            s = f"{m}E{int(e)}"
        elif "." not in s:
            s += "."
        if s in (".", "-."):
            s = s.replace(".", "0.")
        elif s.startswith("0.") and len(s) > 2:
            s = s[1:]
        elif s.startswith("-0."):
            s = "-" + s[2:]
        if len(s) <= w:
            return s.rjust(w)
    raise ValueError(f"{x} não cabe em {w} colunas")


def node6(s):
    return (s or "").strip()[:6].ljust(6)


def _numbers(line):
    out = []
    for tok in re.split(r"[\s,]+", line.strip()):
        v = num(tok)
        if v is not None:
            out.append(v)
    return out


def _is_comment(line):
    return len(line) > 0 and line[0] in "Cc" and (len(line) == 1 or line[1] in " \t")


def _is_blank_card(line):
    return line.strip() == "" or line.strip().upper().startswith("BLANK")


def _nodes4(line):
    return {"n1": fld(line, 3, 8), "n2": fld(line, 9, 14), "ref1": fld(line, 15, 20), "ref2": fld(line, 21, 26)}


def _key(n1, n2):
    return (n1 or "").strip(), (n2 or "").strip()


# ---------------------------------------------------------------------------
# registro de tipos de card
# ---------------------------------------------------------------------------
CARD_TYPES = {}          # nome -> dict(section, match, parse, write, order)


def register_card(name, section, match, parse, write, order=None):
    CARD_TYPES[name] = {"section": section, "match": match, "parse": parse, "write": write,
                        "order": len(CARD_TYPES) if order is None else order}


def card_names():
    return sorted(CARD_TYPES, key=lambda n: CARD_TYPES[n]["order"])


CARD_FILES = None     # definido no fim do módulo, depois dos registros


# ---------------------------------------------------------------------------
# parser
# ---------------------------------------------------------------------------
class _Parser:
    def __init__(self):
        self.cards = {k: [] for k in card_names()}
        self.cards.update(misc={}, output=[], unsupported=[], warnings=[])
        self.vintage = 0
        self.section = "HEAD"
        self.group = None           # grupo acoplado/Bergeron em montagem
        self.use_ar = False
        self.lines = []
        self.i = 0

    # ---- utilidades usadas pelos tipos de card -------------------------
    def warn(self, msg):
        self.cards["warnings"].append(msg)

    def unsupported(self, kind, raw, lineno):
        self.cards["unsupported"].append({"kind": kind, "line_no": lineno, "raw": raw})

    def peek(self):
        """Próxima linha que não é comentário (sem consumir)."""
        j = self.i
        while j < len(self.lines):
            if not _is_comment(self.lines[j]):
                return self.lines[j]
            j += 1
        return ""

    def next_line(self):
        while self.i < len(self.lines):
            ln = self.lines[self.i].rstrip("\r")
            self.i += 1
            if not _is_comment(ln):
                return ln, self.i
        return None, self.i

    def consume_until_9999(self):
        rows = []
        while self.i < len(self.lines):
            ln = self.lines[self.i]
            self.i += 1
            if _is_comment(ln):
                continue
            vals = _numbers(ln)
            if vals and abs(vals[0] - 9999.0) < 1e-9 and len(vals) == 1:
                break
            rows.append(vals)
        return rows

    def find(self, kind, ref):
        """Card já lido do tipo kind cujos nós (n1, n2) ou nome valem ref."""
        for c in self.cards[kind]:
            if c.get("name") == ref[0] or _key(c.get("n1"), c.get("n2")) == ref:
                return c
            rows = c.get("rows")
            if rows and isinstance(rows[0], dict) and _key(rows[0].get("n1"), rows[0].get("n2")) == ref:
                return c
        return None

    def flush(self):
        g, self.group = self.group, None
        if g is not None:
            CARD_TYPES[g["type"]]["finish"](self, g)

    # ---- laço principal -------------------------------------------------
    def dispatch(self, line, lineno):
        up = line.upper()
        code = fld(line, 1, 2).strip()
        if self.section == "BRANCH" and up.strip().startswith("USE "):
            self.flush()
            self.use_ar = up.strip().startswith("USE AR")
            if self.use_ar:
                self.warn(f"linha {lineno}: 'USE AR' (BCTRAN) não suportado; use 'transformers' no caso.json")
            return
        for name in card_names():
            t = CARD_TYPES[name]
            if t["section"] == self.section and t["match"](line, code, up, self):
                if not t.get("grouped"):
                    self.flush()
                t["parse"](self, line, lineno)
                return
        self.flush()
        self.unsupported(f"{self.section.lower()} '{code}'", line, lineno)
        self.warn(f"linha {lineno}: card de {self.section.lower()} não declarado: '{line.strip()[:40]}'")

    def parse(self, text):
        self.lines = text.splitlines()
        misc = self.cards["misc"]
        started = False
        while self.i < len(self.lines):
            line = self.lines[self.i].rstrip("\r")
            lineno = self.i + 1
            self.i += 1
            up = line.upper()
            if up.startswith("BEGIN NEW DATA CASE"):
                if started and self.section != "HEAD":
                    break
                started = True
                continue
            if self.section == "SKIP_MODELS":
                if up.strip().startswith("ENDMODELS"):
                    self.section = self.prev_section
                continue
            if _is_comment(line):
                continue
            if line.startswith("$"):
                m = re.match(r"\$VINTAGE\s*,\s*(\d)", up)
                if m:
                    self.flush()
                    self.vintage = int(m.group(1))
                elif up.startswith("$UNITS"):
                    vals = _numbers(up.split(",", 1)[1]) if "," in up else []
                    if len(vals) >= 2:
                        misc["xopt"], misc["copt"] = vals[0], vals[1]
                elif up.startswith("$INCLUDE"):
                    self.warn(f"linha {lineno}: $INCLUDE não é seguido; inclua o conteúdo no .atp")
                elif not up.startswith(("$DUMMY", "$PREFIX", "$SUFFIX", "$ERASE", "$PUNCH")):
                    self.warn(f"linha {lineno}: pedido '{line.strip()}' ignorado")
                continue
            if line.startswith("/"):
                self.flush()
                tag = up[1:].split()[0] if up[1:].split() else ""
                if tag in SECTIONS:
                    self.section = tag
                elif tag == "MODELS":
                    self.prev_section = self.section if self.section in SECTIONS else "BRANCH"
                    self.section = "SKIP_MODELS"
                    self.warn(f"linha {lineno}: bloco MODELS ignorado (só sondas e medições)")
                else:
                    self.section = "SKIP_" + tag
                    self.warn(f"linha {lineno}: seção /{tag} ignorada")
                continue
            if self.section == "HEAD":
                if re.match(r"^\s*[A-Za-z]", line):
                    if "POWER FREQUENCY" in up:
                        vals = _numbers(up.replace("POWER FREQUENCY", ""))
                        if vals:
                            misc["power_frequency"] = vals[0]
                    elif up.strip() == "MODELS":
                        self.prev_section, self.section = "HEAD", "SKIP_MODELS"
                    elif not up.strip().startswith("BLANK"):
                        self.warn(f"linha {lineno}: pedido '{line.strip()[:30]}' ignorado")
                    continue
                if line.strip() == "":
                    continue
                if "," in line and not re.search(r"\d\s{2,}\d", line):
                    vals = [num(x) for x in line.split(",")] + [None] * 4
                else:
                    vals = [num(fld(line, 1 + 8 * j, 8 + 8 * j)) for j in range(8)]
                misc.update(dt=vals[0], tmax=vals[1], xopt=vals[2] or 0.0, copt=vals[3] or 0.0, raw_float=line)
                self.section = "MISC_INT"
                continue
            if self.section == "MISC_INT":
                misc["raw_int"] = line
                self.section = "BRANCH"
                continue
            if self.section.startswith("SKIP_"):
                if _is_blank_card(line):
                    self.section = "BRANCH"
                continue
            if _is_blank_card(line):
                self.flush()
                label = up.replace("BLANK", "").strip().split()
                label = label[0] if label else ""
                if label and label not in SECTIONS:
                    continue                      # BLANK MODELS, BLANK TACS...
                cur = label or self.section
                if cur in SECTIONS:
                    self.section = SECTIONS[min(SECTIONS.index(cur) + 1, len(SECTIONS) - 1)]
                continue
            if self.section in ("BRANCH", "SWITCH", "SOURCE"):
                self.dispatch(line, lineno)
            elif self.section == "OUTPUT":
                for j in range(13):
                    nm = fld(line, 3 + 6 * j, 8 + 6 * j).strip()
                    if nm:
                        self.cards["output"].append(nm)
        self.flush()
        return self.cards


# ---------------------------------------------------------------------------
# tipo: ramo RLC série
# ---------------------------------------------------------------------------
def _rlc_match(line, code, up, p):
    return code in ("", "0") and not (p.group and p.group["type"] == "coupled" and p.vintage == 1
                                      and fld(line, 1, 26).strip() == "")


def _rlc_parse(p, line, lineno):
    c = {**_nodes4(line), "line_no": lineno, "iout": fld(line, 80, 80).strip()}
    if p.vintage == 1:
        c["R"], c["L"], c["C"] = num(fld(line, 27, 42)), num(fld(line, 43, 58)), num(fld(line, 59, 74))
    else:
        c["R"], c["L"], c["C"] = num(fld(line, 27, 32)), num(fld(line, 33, 38)), num(fld(line, 39, 44))
    if c["R"] is None and c["L"] is None and c["C"] is None:
        if c["ref1"].strip():
            src = p.find("rlc", _key(c["ref1"], c["ref2"]))
            if src:
                c["R"], c["L"], c["C"] = src["R"], src["L"], src["C"]
            else:
                p.warn(f"linha {lineno}: ramo referencia {_key(c['ref1'], c['ref2'])}, não encontrado")
        else:
            p.warn(f"linha {lineno}: ramo RLC sem valores")
    p.cards["rlc"].append(c)


def _rlc_write(c):
    return ["  " + node6(c["n1"]) + node6(c["n2"]) + " " * 12 + fmt(c["R"], 16) + fmt(c["L"], 16)
            + fmt(c["C"], 16) + " " * 5 + (c.get("iout") or "")]


# ---------------------------------------------------------------------------
# tipo: RL acoplado 51, 52, 53...
# ---------------------------------------------------------------------------
def _coupled_match(line, code, up, p):
    if re.fullmatch(r"5[1-9]", code):
        return True
    return bool(p.group and p.group["type"] == "coupled" and p.vintage == 1 and code == ""
                and fld(line, 1, 26).strip() == "")


def _coupled_parse(p, line, lineno):
    code = fld(line, 1, 2).strip()
    if code == "":                                    # continuação em $VINTAGE,1
        p.group["pairs"][-1].append((num(fld(line, 27, 42)), num(fld(line, 43, 58))))
        return
    r = int(code) - 50
    if r == 1:
        p.flush()
        p.group = {"type": "coupled", "rows": [], "pairs": [], "line_no": lineno, "use_ar": p.use_ar}
    if p.group is None or p.group["type"] != "coupled":
        p.warn(f"linha {lineno}: card {code} fora de sequência")
        return
    p.group["rows"].append(_nodes4(line))
    if p.vintage == 1:
        p.group["pairs"].append([(num(fld(line, 27, 42)), num(fld(line, 43, 58)))])
    else:
        prs = []
        for j in range(r):
            a = 27 + 18 * j
            prs.append((num(fld(line, a, a + 5)), num(fld(line, a + 6, a + 17))))
        p.group["pairs"].append(prs)


def _coupled_finish(p, g):
    rows, pairs = g["rows"], g["pairs"]
    n = len(rows)
    if g.get("use_ar"):
        p.unsupported("USE AR", json.dumps(g), g["line_no"])
        return
    nil = (None, None)
    allnone = all(tuple(x) == nil for row in pairs for x in row)
    if allnone and rows[0]["ref1"].strip():
        src = p.find("coupled", _key(rows[0]["ref1"], rows[0]["ref2"]))
        if src is None:
            p.warn(f"linha {g['line_no']}: RL acoplado referencia {_key(rows[0]['ref1'], rows[0]['ref2'])}, "
                   "não encontrado")
            return
        g.update(R=src["R"], L=src["L"], sequence=src["sequence"], pairs=src["pairs"])
        p.cards["coupled"].append(g)
        return
    seq = (n == 3 and tuple(pairs[1][0]) != nil and all(tuple(x) == nil for x in pairs[1][1:])
           and all(tuple(x) == nil for x in pairs[2]))
    if seq:
        R0, L0 = (v or 0.0 for v in pairs[0][0])
        R1, L1 = (v or 0.0 for v in pairs[1][0])
        xs = lambda a0, a1: [[(a0 + 2 * a1) / 3 if i == j else (a0 - a1) / 3 for j in range(3)] for i in range(3)]
        g.update(R=xs(R0, R1), L=xs(L0, L1), sequence=True)
    else:
        R = [[0.0] * n for _ in range(n)]
        L = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1):
                r, l = pairs[i][j] if j < len(pairs[i]) else nil
                R[i][j] = R[j][i] = r or 0.0
                L[i][j] = L[j][i] = l or 0.0
        g.update(R=R, L=L, sequence=False)
    p.cards["coupled"].append(g)


def _coupled_write(g):
    out = []
    for i, row in enumerate(g["rows"]):
        prs = [tuple(x) for x in (g["pairs"][i] if i < len(g["pairs"]) else [])]
        while prs and prs[-1] == (None, None) and len(prs) > 1:
            prs.pop()
        first = prs[0] if prs else (None, None)
        out.append(f"{51 + i}" + node6(row["n1"]) + node6(row["n2"]) + node6(row["ref1"]) + node6(row["ref2"])
                   + fmt(first[0], 16) + fmt(first[1], 16))
        for r_, l_ in prs[1:]:
            out.append(" " * 26 + fmt(r_ if r_ is not None else 0.0, 16) + fmt(l_ if l_ is not None else 0.0, 16))
    return out


# ---------------------------------------------------------------------------
# tipo: linha Bergeron -1, -2, -3
# ---------------------------------------------------------------------------
def _bergeron_match(line, code, up, p):
    return bool(re.fullmatch(r"-[1-9]", code))


def _bergeron_parse(p, line, lineno):
    j = -int(fld(line, 1, 2))
    if j == 1:
        p.flush()
        p.group = {"type": "bergeron", "rows": [], "line_no": lineno}
    if p.group is None or p.group["type"] != "bergeron":
        p.warn(f"linha {lineno}: card -{j} fora de sequência")
        return
    row = _nodes4(line)
    if p.vintage == 1:
        # $VINTAGE,1: R', A, B e comprimento em E12.0; ILINE, IPUNCH, IPOS em I2
        row.update(R=num(fld(line, 27, 38)), A=num(fld(line, 39, 50)), B=num(fld(line, 51, 62)),
                   length=num(fld(line, 63, 74)), iline=num(fld(line, 75, 76)))
    else:
        row.update(R=num(fld(line, 27, 32)), A=num(fld(line, 33, 38)), B=num(fld(line, 39, 44)),
                   length=num(fld(line, 45, 50)), iline=num(fld(line, 51, 52)))
    row["iout"] = fld(line, 80, 80).strip()
    p.group["rows"].append(row)


def _bergeron_finish(p, g):
    r0 = g["rows"][0]
    if r0["A"] is None and r0["ref1"].strip():
        src = p.find("bergeron", _key(r0["ref1"], r0["ref2"]))
        if src is None:
            p.warn(f"linha {g['line_no']}: linha referencia {_key(r0['ref1'], r0['ref2'])}, não encontrada")
            return
        for row, srow in zip(g["rows"], src["rows"]):
            for key in ("R", "A", "B", "length", "iline"):
                row[key] = srow[key]
    p.cards["bergeron"].append(g)


def _bergeron_write(g):
    out = []
    for j, row in enumerate(g["rows"]):
        il = row.get("iline")
        out.append(f"-{j + 1}" + node6(row["n1"]) + node6(row["n2"]) + node6(row["ref1"]) + node6(row["ref2"])
                   + fmt(row["R"], 12) + fmt(row["A"], 12) + fmt(row["B"], 12) + fmt(row["length"], 12)
                   + (f"{int(il):2d}" if il is not None else "  "))
    return out


# ---------------------------------------------------------------------------
# tipo: TRANSFORMER saturável (circuito estrela)
#   card 1: 'TRANSFORMER' em 3-13, ref (cópia) em 15-20, I0 27-32,
#           FLUX0 33-38, nome (BUSTOP) 39-44, RMAG 45-50, saída 80
#   pares (I, fluxo) da curva de magnetização, terminados por 9999
#   (as cópias por referência não têm curva nem 9999)
#   enrolamentos: número em 1-2, nós 3-8 e 9-14, R 27-32, L 33-38,
#           TURNS (tensão nominal) 39-44
# ---------------------------------------------------------------------------
def _trafo_match(line, code, up, p):
    return fld(up, 3, 13) == "TRANSFORMER" and "THREE PHASE" not in up


def _trafo_parse(p, line, lineno):
    c = {"ref": fld(line, 15, 20).strip(), "I0": num(fld(line, 27, 32)), "flux0": num(fld(line, 33, 38)),
         "name": fld(line, 39, 44).strip(), "rmag": num(fld(line, 45, 50)),
         "iout": fld(line, 80, 80).strip(), "line_no": lineno, "pairs": [], "windings": []}
    src = p.find("transformer", (c["ref"], "")) if c["ref"] else None
    if c["ref"] and src is None:
        p.warn(f"linha {lineno}: transformador referencia {c['ref']}, não encontrado")
    if not c["ref"]:
        c["pairs"] = [r[:2] for r in p.consume_until_9999() if len(r) >= 2]
    while True:
        nxt = p.peek()
        k = fld(nxt, 1, 2).strip()
        if not (k.isdigit() and fld(nxt, 3, 13).upper() != "TRANSFORMER" and int(k) <= 9 and nxt[:1] == " "):
            break
        ln, _ = p.next_line()
        w = {"num": int(k), "n1": fld(ln, 3, 8), "n2": fld(ln, 9, 14)}
        if p.vintage == 1:
            w.update(R=num(fld(ln, 27, 42)), L=num(fld(ln, 43, 58)), turns=num(fld(ln, 59, 74)))
        else:
            w.update(R=num(fld(ln, 27, 32)), L=num(fld(ln, 33, 38)), turns=num(fld(ln, 39, 44)))
        c["windings"].append(w)
    if src is not None:
        for key in ("I0", "flux0", "rmag", "pairs"):
            if c[key] in (None, []):
                c[key] = src[key]
        for w, sw in zip(c["windings"], src["windings"]):
            for key in ("R", "L", "turns"):
                if w[key] is None:
                    w[key] = sw[key]
    if len(c["windings"]) < 2:
        p.warn(f"linha {lineno}: transformador {c['name']} com menos de 2 enrolamentos")
    p.cards["transformer"].append(c)


def _trafo_write(c):
    out = ["  TRANSFORMER " + node6(c.get("ref") if c.get("ref") else "") + " " * 6
           + fmt(c["I0"], 6) + fmt(c["flux0"], 6) + node6(c["name"]) + fmt(c["rmag"], 6)
           + " " * 29 + (c.get("iout") or "")]
    if not c.get("ref"):
        for a, b in c["pairs"]:
            out.append(fmt(a, 16) + fmt(b, 16))
        out.append("            9999")
    for w in c["windings"]:
        out.append(f"{w['num']:2d}" + node6(w["n1"]) + node6(w["n2"]) + " " * 12
                   + fmt(w["R"], 6) + fmt(w["L"], 6) + fmt(w["turns"], 6))
    return out


# ---------------------------------------------------------------------------
# tipo: para-raios / resistência não linear (92 e 99)
# ---------------------------------------------------------------------------
def _arrester_match(line, code, up, p):
    return code in ("92", "99")


def _curve_from_rows(rows, exponential):
    """Pontos (V em volts, I em ampères) da curva do para-raios."""
    if exponential:
        vref = rows[0][0]
        segs = [r for r in rows[1:] if len(r) >= 3]
        V, I = [], []
        for j, (pc, q, vmin) in enumerate(segs):
            v0 = max(vmin, 1e-6) * vref
            v1 = segs[j + 1][2] * vref if j + 1 < len(segs) else max(v0 * 1.25, 1.6 * vref)
            for x in [v0 + (v1 - v0) * s / 4 for s in range(5)]:
                V.append(x)
                I.append(pc * (x / vref) ** q)
        pts = sorted({(round(v, 6), i) for v, i in zip(V, I) if v > 0 and i > 0})
    else:
        pts = sorted({(r[1], r[0]) for r in rows if len(r) == 2 and r[0] > 0 and r[1] > 0})
    keep_V, keep_I = [], []
    for v, i in pts:                     # curva monotônica
        if not keep_V or (v > keep_V[-1] and i > keep_I[-1]):
            keep_V.append(v)
            keep_I.append(i)
    if len(keep_V) < 2:
        raise ValueError("menos de 2 pontos")
    return keep_V, keep_I


def _arrester_parse(p, line, lineno):
    code = fld(line, 1, 2).strip()
    c = {"kind": code, **_nodes4(line), "line_no": lineno, "card": line.rstrip(),
         "flag": num(fld(line, 39, 44)), "iout": fld(line, 80, 80).strip()}
    if c["ref1"].strip():
        src = p.find("arrester", _key(c["ref1"], c["ref2"]))
        if src:
            for key in ("rows", "V_pts", "I_pts", "exponential"):
                c[key] = src.get(key)
        else:
            p.warn(f"linha {lineno}: para-raios referencia {_key(c['ref1'], c['ref2'])}, não encontrado")
        p.cards["arrester"].append(c)
        return
    rows = p.consume_until_9999()
    c["rows"] = rows
    c["exponential"] = code == "92" and c["flag"] == 5555.0
    try:
        c["V_pts"], c["I_pts"] = _curve_from_rows(rows, c["exponential"])
        if c["exponential"]:
            p.warn(f"linha {lineno}: curva exponencial (92/5555) convertida em {len(c['V_pts'])} pontos")
    except Exception as exc:
        c["V_pts"], c["I_pts"] = [], []
        p.warn(f"linha {lineno}: curva do para-raios não interpretada ({exc})")
    p.cards["arrester"].append(c)


def _arrester_write(a):
    if a.get("ref1", "").strip():
        return [a["kind"] + node6(a["n1"]) + node6(a["n2"]) + node6(a["ref1"]) + node6(a["ref2"])
                + fld(a["card"], 27, 80)]
    out = [a["card"]]
    for r in a.get("rows", []):
        out.append("".join(fmt(x, 25) for x in r))
    out.append("            9999")
    return out


# ---------------------------------------------------------------------------
# tipo: chave controlada por tempo
# ---------------------------------------------------------------------------
def _switch_match(line, code, up, p):
    return code in ("", "0")


def _switch_parse(p, line, lineno):
    special = fld(line, 55, 64).upper()
    c = {"n1": fld(line, 3, 8), "n2": fld(line, 9, 14), "tclose": num(fld(line, 15, 24)),
         "topen": num(fld(line, 25, 34)), "ie": num(fld(line, 35, 44)), "vf": num(fld(line, 45, 54)),
         "special": special.strip(), "measuring": "MEASURING" in special,
         "iout": fld(line, 80, 80).strip(), "line_no": lineno}
    if "STATISTICS" in special or "SYSTEMATIC" in special:
        p.warn(f"linha {lineno}: chave {special.strip()} tratada como chave de tempo fixo")
    # chaves em paralelo entre os mesmos nós recebem #2, #3...
    base = f"{c['n1'].strip()}-{c['n2'].strip()}"
    same = sum(1 for s in p.cards["switch"] if f"{s['n1'].strip()}-{s['n2'].strip()}" == base)
    c["id"] = base if same == 0 else f"{base}#{same + 1}"
    p.cards["switch"].append(c)


def _switch_write(s):
    special = "MEASURING" if s.get("measuring") else ""
    return ["  " + node6(s["n1"]) + node6(s["n2"]) + fmt(s["tclose"], 10) + fmt(s["topen"], 10)
            + fmt(s["ie"], 10) + fmt(s["vf"], 10) + special.ljust(10) + " " * 15 + (s.get("iout") or "")]


# ---------------------------------------------------------------------------
# tipo: fonte 14 e 11
# ---------------------------------------------------------------------------
def _source_match(line, code, up, p):
    return code in ("14", "11")


def _source_parse(p, line, lineno):
    code = fld(line, 1, 2).strip()
    st = num(fld(line, 9, 10))
    c = {"code": code, "node": fld(line, 3, 8), "current": (st is not None and st < 0),
         "amp": num(fld(line, 11, 20)) or 0.0, "freq": num(fld(line, 21, 30)),
         "phase": num(fld(line, 31, 40)), "A1": num(fld(line, 41, 50)), "T1": num(fld(line, 51, 60)),
         "tstart": num(fld(line, 61, 70)), "tstop": num(fld(line, 71, 80)), "line_no": lineno}
    if code == "11":
        c["freq"], c["phase"] = 0.0, 0.0
    p.cards["source"].append(c)


def _source_write(s):
    typ = "-1" if s.get("current") else " 0"
    return [s["code"] + node6(s["node"]) + typ + fmt(s["amp"], 10) + fmt(s["freq"], 10)
            + fmt(s["phase"], 10) + fmt(s["A1"], 10) + fmt(s["T1"], 10) + fmt(s["tstart"], 10)
            + fmt(s["tstop"], 10)]


# ---------------------------------------------------------------------------
# registros (a ordem importa: o primeiro que reconhece a linha fica com ela)
# ---------------------------------------------------------------------------
register_card("transformer", "BRANCH", _trafo_match, _trafo_parse, _trafo_write)
register_card("arrester", "BRANCH", _arrester_match, _arrester_parse, _arrester_write)
register_card("coupled", "BRANCH", _coupled_match, _coupled_parse, _coupled_write)
CARD_TYPES["coupled"].update(grouped=True, finish=_coupled_finish)
register_card("bergeron", "BRANCH", _bergeron_match, _bergeron_parse, _bergeron_write)
CARD_TYPES["bergeron"].update(grouped=True, finish=_bergeron_finish)
register_card("rlc", "BRANCH", _rlc_match, _rlc_parse, _rlc_write)
register_card("switch", "SWITCH", _switch_match, _switch_parse, _switch_write)
register_card("source", "SOURCE", _source_match, _source_parse, _source_write)

# ordem de escrita na reconstrução (ramos com $VINTAGE,0 primeiro)
WRITE_ORDER = [("transformer", 0), ("arrester", 0), ("rlc", 1), ("coupled", 1), ("bergeron", 1)]
CARD_FILES = card_names() + ["misc", "output", "unsupported", "warnings"]


# ---------------------------------------------------------------------------
# caso .json
# ---------------------------------------------------------------------------
CASE_DEFAULTS = {
    "f0": None, "dt": None, "t_max": None, "V_base_kV": None,
    "breakers": [], "faults": [], "arresters": [], "arresters_enabled": True,
    "transformers": [], "debug_every": 10, "save_every": 1, "plot_vars": [], "rms_vars": [], "plots": [], "I_margin_A": None, "plt_vars": [],
}


def load_case(case_path):
    cfg = dict(CASE_DEFAULTS)
    if case_path:
        data = json.loads(Path(case_path).read_text(encoding="utf-8"))
        from convert_case import convert_case, is_legacy
        if is_legacy(data):                 # formato simulacao / saidas
            data = convert_case(data)
            cfg["converted_from_legacy"] = True
        cfg.update(data)
        cfg["case_file"] = str(case_path)
    return cfg


# ---------------------------------------------------------------------------
# atp <-> json
# ---------------------------------------------------------------------------
def atp2card(atp_path, cards_dir):
    """Percorre o .atp e grava cards_dir/<tipo>.json. Devolve os cards."""
    atp_path = Path(atp_path)
    text = atp_path.read_text(encoding="latin-1")
    cards = _Parser().parse(text)
    cards["misc"]["case_name"] = atp_path.stem
    cards["misc"]["source_file"] = str(atp_path)
    out = Path(cards_dir)
    out.mkdir(parents=True, exist_ok=True)
    for k in CARD_FILES:
        (out / f"{k}.json").write_text(json.dumps(cards[k], indent=2, ensure_ascii=False), encoding="utf-8")
    return cards


def _load_all(cards_dir):
    d = Path(cards_dir)
    out = {}
    for k in CARD_FILES:
        p = d / f"{k}.json"
        out[k] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else ({} if k == "misc" else [])
    return out


def json2card(cards_dir):
    """Reconstrói as linhas de um .atp a partir dos json."""
    c = _load_all(cards_dir)
    m = c["misc"]
    L = ["BEGIN NEW DATA CASE", f"C reconstruído pelo OpenEMT a partir de {Path(cards_dir).name}"]
    if m.get("power_frequency"):
        L.append("POWER FREQUENCY" + fmt(m["power_frequency"], 17))
    L.append(fmt(m.get("dt"), 8) + fmt(m.get("tmax"), 8) + fmt(m.get("xopt"), 8) + fmt(m.get("copt"), 8))
    L.append(m.get("raw_int") or "     500       1       1       1       1       0       0       1       0")
    vint = 0
    for name, v in WRITE_ORDER + [(n, 1) for n in card_names()
                                  if CARD_TYPES[n]["section"] == "BRANCH" and n not in dict(WRITE_ORDER)]:
        if v != vint:
            L.append(f"$VINTAGE,{v}")
            vint = v
        for card in c.get(name, []):
            L += CARD_TYPES[name]["write"](card)
    if vint:
        L.append("$VINTAGE,0")
    for sec in ("SWITCH", "SOURCE"):
        L.append("BLANK " + {"SWITCH": "BRANCH", "SOURCE": "SWITCH"}[sec])
        for n in card_names():
            if CARD_TYPES[n]["section"] == sec:
                for card in c.get(n, []):
                    L += CARD_TYPES[n]["write"](card)
    L.append("BLANK SOURCE")
    outs = c["output"]
    for j in range(0, len(outs), 13):
        L.append("  " + "".join(node6(x) for x in outs[j:j + 13]))
    L += ["BLANK OUTPUT", "BLANK PLOT", "BEGIN NEW DATA CASE", "BLANK"]
    return L


# ---------------------------------------------------------------------------
# validação
# ---------------------------------------------------------------------------
_SKIP = ("line_no", "card", "raw", "ref", "ref1", "ref2", "pairs", "use_ar", "iout", "flag", "id")


def _close(a, b, rtol=1e-6):
    if a is None or b is None:
        return (a is None or a == 0) and (b is None or b == 0)
    if isinstance(a, bool) or isinstance(b, bool):
        return bool(a) == bool(b)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=rtol, abs_tol=1e-12)
    if isinstance(a, str) and isinstance(b, str):
        return a.strip() == b.strip()
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_close(x, y, rtol) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return all(_close(a.get(k), b.get(k), rtol) for k in a if k not in _SKIP)
    return a == b


def _ident(x):
    if not isinstance(x, dict):
        return str(x)
    for k in ("name", "n1", "node"):
        if x.get(k) and str(x[k]).strip():
            return str(x[k]).strip()
    rows = x.get("rows")
    if rows and isinstance(rows[0], dict):
        return rows[0].get("n1", "").strip()
    return ""


def validate_atp(atp_path, cards_dir):
    """Reconstrói o .atp a partir dos json, relê e compara card a card.
    Também aponta cards do original que não foram reconhecidos.
    Grava cards_dir/rebuilt.atp e devolve o relatório."""
    lines = json2card(cards_dir)
    rebuilt = Path(cards_dir) / "rebuilt.atp"
    rebuilt.write_text("\n".join(lines) + "\n", encoding="latin-1")
    orig = _load_all(cards_dir)
    tmp = Path(tempfile.mkdtemp())
    try:
        again = atp2card(rebuilt, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    report = {"ok": True, "contagem": {}, "divergencias": [], "nao_lidos": len(orig["unsupported"])}
    for k in card_names() + ["output"]:
        a, b = orig.get(k, []), again.get(k, [])
        report["contagem"][k] = len(a)
        if len(a) != len(b):
            report["ok"] = False
            report["divergencias"].append(f"{k}: {len(a)} cards no original, {len(b)} na reconstrução")
            continue
        for j, (x, y) in enumerate(zip(a, b)):
            if not _close(x, y):
                report["ok"] = False
                report["divergencias"].append(f"{k} #{j + 1} ({_ident(x)}): valores diferentes")
    for key in ("dt", "tmax", "xopt", "copt"):
        if not _close(orig["misc"].get(key), again["misc"].get(key)):
            report["ok"] = False
            report["divergencias"].append(f"misc: {key} diferente")
    for u in orig["unsupported"]:
        report["ok"] = False
        report["divergencias"].append(f"linha {u['line_no']}: card não lido ({u['kind']})")
    report["arquivo"] = str(rebuilt)
    return report
