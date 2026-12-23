#!/usr/bin/env python3
"""
Generate retro/facts/SGO.json (Compagnie de Saint-Gobain, Euronext Paris: SGO) for 2008-2009 from the documents' converted text.

    python3 retro/generators/sgo/fetch_sgo.py DIR
    python3 -I retro/generators/sgo/gen_sgo.py DIR [--check]

Saint-Gobain files nothing with the SEC: the documents come from three official French registers (fetch_sgo.py lists the exact URLs).
Every figure is read from its own labelled row, every rate is computed, every quoted French sentence is asserted present in its own
document with an English rendering beside it (marked as a translation), and DIR/checklist_sgo.json is written for verbatim.py.
A results or sales document keeps its release day, and a model never meets it before the next Paris trading day unless it came before the
close (the builder refuses that day); a document de référence dated by a register without an hour is dated the next trading day.
--check compares the output with the committed fact sheet. Later ranges append to this sheet, so keep it byte-stable.
"""
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SGO.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_sgo import URLS, balo_url  # noqa: E402

D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, SOURCES = {}, {}
_c = retro_tool.chart("SGO.PA")
_off = _c["meta"]["gmtoffset"]
_day = lambda t: dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

norm = lambda s: re.sub(r"\s+", " ", s)
_TXT = {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = fh.read()
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    assert norm(s) in norm(text(f)), (f, s[:160])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


NUM = re.compile(r"[(+\-–]?\s?\d{1,3}(?: \d{3})+(?:,\d+)?\)?|[(+\-–]?\s?\d+(?:,\d+)?\)?")


def num(t):
    t = t.strip().replace(" ", "").replace("–", "-").replace(",", ".")
    neg = t.startswith(("(", "-"))
    v = float(t.strip("()-+"))
    return -v if neg else v


def row(f, label, nth=0, after=None, n=None):
    """The numbers (percentages left out) of the nth line whose label matches, after an anchor; columns are two or more blanks apart."""
    ls = text(f).split("\n")
    lo = 0 if after is None else next(i for i, l in enumerate(ls) if re.search(after, l))
    hits = [l for l in ls[lo:] if re.match(r"\s*" + label + r"\s{2,}", l)]
    assert len(hits) > nth, (f, label, nth, len(hits))
    l = hits[nth]
    quote(f, l.strip())
    rest = re.sub(r"^\s*" + label, "", l)
    cells = [c.strip() for c in re.split(r"\s{2,}", rest.strip())]
    out = [num(c.rstrip("*")) for c in cells if NUM.fullmatch(c.rstrip("*"))]
    assert n is None or len(out) >= n, (f, label, out)
    return out


def pct_row(f, label, nth=0, after=None):
    """the row's last percentage: the change at comparable structure and exchange rates"""
    ls = text(f).split("\n")
    lo = 0 if after is None else next(i for i, l in enumerate(ls) if re.search(after, l))
    l = [l for l in ls[lo:] if re.match(r"\s*" + label + r"\s{2,}", l)][nth]
    quote(f, l.strip())
    return num(re.findall(r"[+\-]\s?\d+,\d+(?=\s?%)", l)[-1])


def source(sid, f, title, supports, published, filed, register):
    SOURCES[sid] = {"published": published, "filed": filed, "title": title, "url": REGISTER[register], "supports": supports,
                    "file": f + ".txt", "document_url": URLS.get(f) or balo_url(f)}
    return f


REGISTER = {"info": "https://www.info-financiere.gouv.fr/", "amf": "https://bdif.amf-france.org/",
            "balo": "https://www.journal-officiel.gouv.fr/pages/balo/"}
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ══════════════════════════════════════════════════════════════════
# 1. Sources. 'file' and 'document_url' stay in the sheet: some registers' names carry a later deposit date, so no model prints them
# ══════════════════════════════════════════════════════════════════
R06 = source("SG1", "2007-024700", "Saint-Gobain document de référence 2006 (AMF D.07-0247)",
             "ten-year table of consolidated data, dividends", nxt("2007-03-29"),
             "filed with the AMF 2007-03-29, no hour given, so used from the next trading day", "amf")
E06 = source("SG2", "2007-04135501", "Saint-Gobain 2006 results release (AMF CP.07.041355)", "2006 figures and sales by division",
             nxt("2007-01-25"), "release of 2007-01-25, no hour given, so used from the next trading day", "amf")
H107 = source("SG3", "200709050713986", "Saint-Gobain half-year accounts and report to 30 June 2007 (BALO of 2007-09-05)",
              "H1 2007 and H1 2006 figures, 2007 objectives, glass proceedings", "2007-09-05",
              "official gazette of 2007-09-05, no hour given, so used from the next trading day", "balo")
S307 = source("SG4", "200710310716207", "Saint-Gobain quarterly sales (BALO of 2007-10-31)", "sales by quarter, 2007 and 2006",
              "2007-10-31", "official gazette of 2007-10-31, no hour given, so used from the next trading day", "balo")
E07 = source("SG5", "FCMAN093232_20090731", "Saint-Gobain estimated 2007 results release", "2007 figures, sales by division, 2008 objectives",
             "2008-01-24", "released 2008-01-24 17:59, after the close, so used from the next trading day", "info")
R07 = source("SG6", "2008-021400", "Saint-Gobain document de référence 2007 (AMF D.08-0214)",
             "ten-year table of consolidated data, dividend, share prices", nxt("2008-04-08"),
             "filed with the AMF 2008-04-08, no reliable hour, so used from the next trading day", "amf")
S108 = source("SG7", "200804300804782", "Saint-Gobain quarterly sales (BALO of 2008-04-30)", "Q1 2008 and Q1 2007 sales",
              "2008-04-30", "official gazette of 2008-04-30, no hour given, so used from the next trading day", "balo")
H108 = source("SG8", "2008-0214-A01-00", "Saint-Gobain first-half 2008 results release", "H1 2008 figures, like-for-like sales by quarter, 2008 objectives",
              "2008-07-24", "release dated 2008-07-24, after the close, so used from the next trading day", "amf")
S908 = source("SG9", "FCECO009038_20081022", "Saint-Gobain nine-month 2008 sales release", "nine-month sales, like-for-like sales, 2008 objectives",
              "2008-10-22", "released 2008-10-22 17:48 Paris time, after the close, so used from the next trading day", "info")
EC08 = source("SG10", "FCECO009340_20081112", "Saint-Gobain statement on the European Commission's car-glass decision", "the fine of €896 million",
              "2008-11-12", "released 2008-11-12 12:20 Paris time, during the session", "info")
E08 = source("SG11", "FCECO010536_20090220", "Saint-Gobain 2008 results and capital increase release",
             "2008 figures, sales by division, dividend, rights issue terms, outlook", "2009-02-20",
             "released 2009-02-20 02:40 Paris time, before the open, public by that day's Paris close", "info")
CAP = source("SG12", "FCECO010805_20090318", "Saint-Gobain release on the close of the capital increase", "108,017,212 new shares",
             "2009-03-18", "released 2009-03-18 09:45 Paris time, during the session", "info")
R08 = source("SG13", "2009-014900", "Saint-Gobain document de référence 2008 (AMF D.09-0149)",
             "ten-year table of consolidated data, dividend, share prices", "2009-03-26",
             "made available 2009-03-26 15:00 Paris time, during the session", "amf")
S109 = source("SG14", "FCECO011387_20090429", "Saint-Gobain first-quarter 2009 sales release", "Q1 2009 sales, outlook", "2009-04-29",
              "released 2009-04-29 17:49 Paris time, after the close, so used from the next trading day", "info")
H109 = source("SG15", "FCECO012562_20090723", "Saint-Gobain first-half 2009 results release", "H1 2009 figures, like-for-like sales by quarter, outlook",
              "2009-07-23", "released 2009-07-23 18:02 Paris time, after the close, so used from the next trading day", "info")
S909 = source("SG16", "FCECO013545_20091022", "Saint-Gobain nine-month 2009 sales release", "nine-month and Q3 2009 sales, outlook",
              "2009-10-22", "released 2009-10-22 17:42 Paris time, after the close, so used from the next trading day", "info")
SID = {s["file"][:-4]: k for k, s in SOURCES.items()}
PUB = lambda f: SOURCES[SID[f]]["published"]
quote(H108, "24 juillet 2008")
quote(H108, "BONNE RESISTANCE DU GROUPE AU 1ER SEMESTRE 2008")
quote(R07, "Résultats définitifs du 1er semestre 2008 : 24 juillet 2008 après bourse")
quote(R08, "La plupart des marchés sur lesquels le Groupe est présent sont")

# two files read only for checks: the gazette of 30 July 2008 prints the half's sales, the notice of 2009-03-26 the document's availability
quote("200807300810882", "Premier trimestre 10 301 379 10 447 239 Deuxième trimestre 11 839 559 11 331 873")
quote("FCECO010903_20090326", "le 24 mars 2009 (n° de dépôt D.09.0149)")
# the first-half 2008 release is read from the copy the company filed with the AMF in the update of its document de référence. Its
# fidelity: the same update also copies the nine-month release, whose original the register holds; sentence by sentence they agree
flat = lambda s: re.sub(r"[^\w,%+\-]", "", s.replace("ô", "o")).replace("ê", "e")
orig = [flat(s) for s in re.split(r"(?<=[.;])\s", norm(text(S908))) if len(s) > 60]
copy_ = flat(norm(text(H108)))
COPY = [sum(s in copy_ for s in orig), len(orig)]
assert COPY[0] >= 0.75 * COPY[1], COPY           # the rest are tables, page numbers and headings laid out differently

# ══════════════════════════════════════════════════════════════════
# 2. The ten-year table of each document de référence
# ══════════════════════════════════════════════════════════════════
ANCHOR = r"(?i)principales données consolidées sur dix ans"


def table(f, last):
    """{year: {sales, op, ni, rec, eps, eps_rep, net_debt}}, 2004 twice ('2004F' French GAAP); shares before the 2002 split / 4"""
    ls = text(f).split("\n")
    lo = max(i for i, l in enumerate(ls) if re.search(ANCHOR, l) and "2004" in " ".join(ls[i:i + 4]))
    after = re.escape(ls[lo].strip())
    keys = [str(y) for y in range(last, 2004, -1)] + ["2004", "2004F"] + [str(y) for y in range(2003, last - 10, -1)]
    g = lambda rx: row(f, rx, 0, after)
    r = {"sales": g(r"Chiffre d['’]affaires ?\(2\)"), "op": g(r"Résultat d['’]exploitation"), "ni": g(r"Résultat net \(?part du Groupe\)?"),
         "net_debt": g(r"Endettement net")}
    if last == 2006:
        r["rec"], r["eps"] = g(r"Résultat net hors plus-values"), g(r"Béné.?.?ce net par action,")
        r["eps_rep"] = g(r"Béné.?.?ce net par action \(en `\)")
    elif last == 2007:
        r["rec"], r["eps"], r["eps_rep"] = g(r"Résultat net courant"), g(r"Bénéfice net courant par action"), g(r"Bénéfice net par action")
    else:                                          # 2002's 12,32 and 12,20 are printed one line above the row, with the split figure below
        i = next(k for k in range(lo, len(ls)) if re.match(r"\s*Bénéfice net courant\s", ls[k]))
        r["rec"] = g(r"Résultat net courant")
        e = [num(x) for x in re.findall(r"\d+,\d\d", quote(f, ls[i + 1].strip()))]
        assert num(quote(f, ls[i].split()[-1])) == 12.32 and "3,08(*)" in ls[i + 2]
        r["eps"] = e[:7] + [12.32] + e[7:]
        er = g(r"Bénéfice net par action \(en €\)\(4\)")
        r["eps_rep"] = er[:7] + [12.20] + er[7:]
        quote(f, "12,20")
    for k, v in r.items():
        assert len(v) == len(keys), (f, k, v)
    out = {y: {k: v[i] for k, v in r.items()} for i, y in enumerate(keys)}
    quote(f, "Après division par quatre du nominal de l’action le 27 juin 2002")
    for y, x in out.items():
        x["split"] = 4 if int(y[:4]) <= 2002 else 1   # printed on the shares of the time: the table's own (*) note
        x["eps_adj"], x["eps_rep_adj"] = round(x["eps"] / x["split"], 4), round(x["eps_rep"] / x["split"], 4)
        x["shares"] = x["rec"] / x["eps"] * x["split"]   # the shares in issue at year-end the company's own division implies
        assert abs(x["ni"] / x["eps_rep"] * x["split"] / x["shares"] - 1) < 0.006, (f, y, "the two per-share rows imply other share counts")
        assert x["eps_rep"] < 2 * x["eps"] and x["eps_rep"] > x["eps"] / 2, (f, y, "one-off test")
    return out


T = {2006: table(R06, 2006), 2007: table(R07, 2007), 2008: table(R08, 2008)}
for a, b in ((2006, 2007), (2007, 2008)):
    for y in set(T[a]) & set(T[b]):
        assert all(T[a][y][k] == T[b][y][k] for k in ("sales", "op", "ni", "rec", "eps", "eps_rep", "net_debt")), (a, b, y, "restated")
quote(R08, "Le bénéfice net par action est calculé sur la base des actions composant le capital au 31 décembre.")
CF_T = row(R06, r"Auto.?.?nancement", 0, r"PRINCIPALES DONNÉES CONSOLIDÉES SUR DIX ANS", 11)       # cash flow, 2006 .. 1997
CF = dict(zip(["2006", "2005", "2004", "2004F"] + [str(y) for y in range(2003, 1996, -1)], CF_T))


# ── rule T: the nine annual changes 1998-2006 of the FY2006 table (public on 2008-01-04), each on one accounting basis ──
def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


pair = lambda y: ("2004F", "2003") if y == 2004 else (str(y), str(y - 1))      # 2004 against 2003 in French GAAP, 2005 against 2004 in IFRS
get = lambda k, y: CF[y] if k == "cf" else T[2006][y][k]
RULE_T = {}
for k, unit in (("sales", 1), ("op_margin", 10), ("op", 1), ("rec", 1), ("cf", 1)):
    raw, vals = {}, {}
    for y in range(1998, 2007):
        a, b = pair(y)
        if k == "op_margin":
            raw[str(y)] = {"sales_m": [get("sales", b), get("sales", a)], "op_m": [get("op", b), get("op", a)]}
            vals[str(y)] = round((get("op", a) / get("sales", a) - get("op", b) / get("sales", b)) * 10000, 1)
        else:
            raw[str(y)] = {"m": [get(k, b), get(k, a)]}
            vals[str(y)] = round((get(k, a) / get(k, b) - 1) * 100, 2)
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": raw, "source": "SG1", "thresholds": thresholds(vals, unit)}

# ══════════════════════════════════════════════════════════════════
# 3. Annual figures of the results releases, then the history vintages
# ══════════════════════════════════════════════════════════════════


def year(f, fy, cur):
    """The release's income statement and cash flow lines: {year: {...}} (cur: the column of the year itself)"""
    a = r"Chiffre d’affaires et produits accessoires"
    g = lambda rx, nth=0: row(f, rx, nth, a, 2)[:2]
    o = {"sales": g(a), "op": g(r"Résultat d’exploitation"), "operating": g(r"Résultat opérationnel"), "fin": g(r"Résultat financier"),
         "tax": g(r"Impôts sur les résultats"), "cf": g(r"Autofinancement\*?4?"), "capex": g(r"Investissements industriels"),
         "net_debt": g(r"Endettement net"), "ni": g(r"Résultat net \(part du Groupe\)"),
         "rec": g(r"Résultat net courant ?(?:\*\*|2)" if fy != 2006 else r"Résultat net hors plus-values\*?")}
    y = {fy - 1: 0, fy: 1}
    return {yy: {k: v[i] for k, v in o.items()} for yy, i in y.items()}


Y = {2007: year(E07, 2007, 1), 2008: year(E08, 2008, 1)}
g6 = lambda rx: row(E06, rx, 0, None, 2)[1]
Y[2006] = {2006: {**Y[2007][2006]}}
assert g6("Autofinancement") == Y[2007][2006]["cf"] and g6("Investissements industriels") == Y[2007][2006]["capex"]
for fy in (2006, 2007, 2008):
    r, t = Y[fy][fy], T[fy][str(fy)]
    assert all(r[k] == t[k] for k in ("sales", "op", "ni", "rec", "net_debt")), (fy, r, t)
assert Y[2008][2007]["cf"] == Y[2007][2007]["cf"]

POLES = {2006: (E06, [("Glass", "Vitrage"), ("High-Performance Materials", r"Matériaux Haute Performance \(1\)"),
                      ("Construction Products", r"Produits Pour la Construction \(1\)"), ("Building Distribution", "Distribution Bâtiment"),
                      ("Packaging", r"Conditionnement \(2\)")]),
         2007: (E07, [("Glass", "Pôle Vitrage"), ("High-Performance Materials", r"Pôle Matériaux Haute Performance \(1\)"),
                      ("Construction Products", r"Pôle Produits Pour la Construction \(1\)"), ("Building Distribution", "Pôle Distribution Bâtiment"),
                      ("Packaging", r"Pôle Conditionnement \(3\)")]),
         2008: (E08, [("Innovative Materials", r"Pôle Matériaux Innovants \(1\)"), ("Construction Products", r"Pôle Produits pour la Construction \(1\)"),
                      ("Building Distribution", "Pôle Distribution Bâtiment"), ("Packaging", r"Pôle Conditionnement \(3\)")])}
GROUPS = {}
for fy, (f, ps) in POLES.items():
    a = r"^I\. CHIFFRE D'AFFAIRES"
    v = [[en, row(f, rx, 0, a, 2)[1] / 1000, pct_row(f, rx, 0, a)] for en, rx in ps]
    elim = row(f, "Ventes internes et divers", 0, a, 2)[1]
    gap = T[fy][str(fy)]["sales"] - sum(x[1] for x in v) * 1000 - elim     # the 2008 table's own rows add to €37M less than its total
    assert abs(gap - (37 if fy == 2008 else 0)) <= 1.5, (fy, "divisions", v, elim)
    GROUPS[fy] = v

WHY = {
    2006: ("one of its own aims in rebuilding the group was a 'réduction des risques tant au plan de la cyclicité de ces mêmes métiers' "
           "(translation: a reduction of risks as to the cyclicality of these same businesses; document de référence 2006); it does not call "
           "its business cyclical", "DURABLE"),
    2007: ("the document de référence 2007 nowhere calls the business cyclical", "DURABLE"),
    2008: ("'La plupart des marchés sur lesquels le Groupe est présent sont cycliques' (translation: most of the markets in which the Group "
           "is present are cyclical; document de référence 2008, risk factors)", "CYCLICAL")}
for s in ("réduction", "des risques tant au plan de la cyclicité de ces", "mêmes métiers"):
    quote(R06, s)
assert not re.search(r"\bcycli(que|ques|cité)\b", text(R07)), "read the wording first"
DIVS_V = {2006: 1.70, 2007: 2.05, 2008: 1.00}
quote(R07, "368 419 723 actions            1,70")
quote(R07, "374 216 152 actions            2,05")
quote(H107, "Dividendes distribués (par action : 1,7 €)")
quote(R08, "actions composant le capital au 31 décembre")

VINTAGES = []
for fy, f, rel in ((2006, R06, E06), (2007, R07, E07), (2008, R08, E08)):
    t, r, b = T[fy], Y[fy][fy], T[fy][str(fy - 1)]
    ys = [str(y) for y in range(fy - 9, fy + 1)]
    c, l = t[str(fy)], f"FY{fy % 100:02d}"
    VINTAGES.append({
        "published": PUB(f), "sources": [SID[f], SID[rel]], "company": "Compagnie de Saint-Gobain", "exchange": "Euronext Paris",
        "listed_symbol": "SGO", "fy_label": l, "business_line": "glass, high-performance materials, construction products, building distribution and packaging",
        "eps_normalized": {y: t[y]["eps_adj"] for y in ys}, "eps_reported": {y: t[y]["eps_rep_adj"] for y in ys},
        "eps_printed": {y: [t[y]["eps"], t[y]["split"]] for y in ys},
        "revenue_eur_b": {y: t[y]["sales"] / 1000 for y in ys}, "revenue_label": "sales (chiffre d'affaires et produits accessoires)",
        "shares_m": {y: round(t[y]["shares"], 1) for y in ys}, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(c["op"] / c["sales"] * 100, 2),
        "prev_fy_op_margin_note": f"{l} operating result €{c['op']:,.0f}M / sales €{c['sales']:,.0f}M",
        "prev_fy_rec_margin": round(c["rec"] / c["sales"] * 100, 2), "prev_fy_sales_growth": pct(c["sales"], b["sales"]),
        "prev_fy_op_growth": pct(c["op"], b["op"]), "prev_fy_rec_growth": pct(c["rec"], b["rec"]),
        "tax_rate": round(-r["tax"] / (r["operating"] + r["fin"]), 4),
        "tax_note": f"{l} income tax €{-r['tax']:,.0f}M / (operating income €{r['operating']:,.0f}M less net financial expense €{-r['fin']:,.0f}M)",
        "fcf_label": l, "cf_b": r["cf"] / 1000, "fcf_b": round((r["cf"] - r["capex"]) / 1000, 3), "net_debt_b": c["net_debt"] / 1000,
        "dividend_annual": DIVS_V[fy], "dividend_note": f"the dividend for {fy} (document de référence {fy})",
        "groups": GROUPS[fy], "groups_basis": f"{l} sales by division before internal sales, growth at comparable structure and exchange rates",
        "kind": WHY[fy][1], "why": WHY[fy][0], "pe_window_start": f"{fy - 9}-01-01",
        "normalization": ("the company's recurring EPS ("
                          + ("bénéfice net par action, hors plus-values" if fy == 2006 else "bénéfice net courant par action, to 2006 'hors plus-values'") + "): recurring net income over the "
                          "shares in issue at year-end, excluding only results on disposals, exceptional asset write-downs"
                          + (" and the glass-cartel fines" if fy >= 2007 else "") + (" and other significant non-recurring provisions" if fy == 2008 else "")
                          + "; restructuring and asbestos costs stay in; French GAAP to 2003, IFRS from 2004; years to 2002 divided by 4 for the split of June 2002")})

# ══════════════════════════════════════════════════════════════════
# 4. The prints: sales every quarter, results every half
# ══════════════════════════════════════════════════════════════════


def balo(f, nth, n=2):
    """the group table's nth figure pair, EUR thousands (current year, year before)"""
    t = norm(text(f))
    g = t[t.index("Groupe"):]
    m = re.findall(r"(\d{1,2} \d{3} \d{3}) (\d{1,2} \d{3} \d{3})", g)[nth]
    quote(f, " ".join(m))
    return [num(x) / 1000 for x in m]


h7 = norm(text(H107))
hq = lambda s: quote(H107, s)
hq("Chiffre d'affaires et produits accessoires 22 21 779 20 551")
hq("Résultat d'exploitation 2 093 1 815")
hq("Résultat net courant 1 067 813")
hq("Marge brute d'autofinancement 1 932 1 643")
HALF = {"H1 2007": {"sales": [21779, 20551], "op": [2093, 1815], "rec": [1067, 813], "cf": [1932, 1643]}}
a08 = r"Les comptes consolidés du semestre, arrêtés par le Conseil d’administration réuni le 24 juillet 2008"
g8 = lambda rx: row(H108, rx, 0, a08, 2)[1::-1]
HALF["H1 2008"] = {"sales": g8(r"Chiffre d’affaires et produits accessoires"), "op": g8(r"Résultat d’exploitation"),
                   "rec": g8(r"Résultat net courant \*\*"), "cf": g8("Autofinancement")}
g9 = lambda rx: row(H109, rx, 0, r"Les comptes consolidés du semestre, arrêtés", 2)[1::-1]
HALF["H1 2009"] = {"sales": g9(r"Chiffre d’affaires et produits accessoires"), "op": g9(r"Résultat d’exploitation"),
                   "rec": g9(r"Résultat net courant 1"), "cf": g9("Autofinancement3")}
for a, b in (("H1 2008", "H1 2007"), ("H1 2009", "H1 2008")):       # no half is restated a year later
    assert all(HALF[a][k][1] == HALF[b][k][0] for k in ("sales", "op", "rec", "cf")), (a, HALF[a], HALF[b])
for y in (2007, 2008):                             # the second half is the year less its first half
    h = HALF[f"H1 {y}"]
    HALF[f"H2 {y}"] = {k: [Y[y][y][k] - h[k][0], Y[y][y - 1][k] - h[k][1]] for k in h}

Q = {}
Q["Q2 2007"] = [11331.873, 10806.036]
quote(S307, "Deuxième trimestre 11 331 873 10 806 036")
quote(S307, "Troisième trimestre 10 850 376 10 373 770")
Q["Q3 2007"] = [10850.376, 10373.770]
quote(S307, "32 629 488 30 924 845")
Q["Q4 2007"] = [Y[2007][2007]["sales"] - 32630, Y[2007][2006]["sales"] - 30925]
quote(S108, "Premier trimestre 10 301 379 10 447 239")
Q["Q1 2008"] = [10301.379, 10447.239]
Q["Q2 2008"] = [HALF["H1 2008"]["sales"][0] - 10301, HALF["H1 2008"]["sales"][1] - 10447]
nine = row(S908, "GROUPE", 0, None, 2)[:2]
assert nine == [33435, 32630]
Q["Q3 2008"] = [nine[0] - HALF["H1 2008"]["sales"][0], nine[1] - HALF["H1 2008"]["sales"][1]]
Q["Q4 2008"] = [Y[2008][2008]["sales"] - nine[0], Y[2008][2007]["sales"] - nine[1]]
q1 = row(S109, "GROUPE", 0, None, 2)[:2]
Q["Q1 2009"] = [q1[1], q1[0]]
Q["Q2 2009"] = [HALF["H1 2009"]["sales"][0] - q1[1], HALF["H1 2009"]["sales"][1] - q1[0]]
n9 = row(S909, "GROUPE", 0, None, 2)[:2]
Q["Q3 2009"] = [n9[1] - HALF["H1 2009"]["sales"][0], n9[0] - HALF["H1 2009"]["sales"][1]]
quote(S909, "s’élève à 9 720 millions d’euros,")
assert Q["Q3 2009"] == [9720, 11294] and Q["Q1 2009"] == [8782, 10301] and Q["Q3 2008"][0] == 11294
NEXT = {1: "Q2 {y} print (half-year results, late July)", 2: "Q3 {y} print (nine-month sales, late October)",
        3: "Q4 {y} print (full-year results, {w})", 4: "Q1 {n} print (first-quarter sales, late April)"}
# like-for-like growth of the quarter alone ('croissance interne': comparable structure and exchange rates), where the document states it
LFL = {"Q2 2008": (3.4, "Sur le seul deuxième trimestre, elle ressort à +3,4 %", "for the second quarter alone it comes to +3.4%", "selling prices +3.5%"),
       "Q3 2008": (2.8, "croissance interne du Groupe ressort à +2,8% (dont +3,8% en prix et -1,0% en volumes)", "the Group's like-for-like growth comes to +2.8% (+3.8% prices, -1.0% volumes)", "prices +3.8%, volumes -1.0%"),
       "Q4 2008": (-5.5, "décrochage du 4ème trimestre (croissance interne de -5,5%, dont +3,8% en prix et -9,3% en volumes)", "the fourth quarter's slump (like-for-like growth of -5.5%: +3.8% prices, -9.3% volumes)", "prices +3.8%, volumes -9.3%"),
       "Q1 2009": (-14.9, "Les prix de vente restent bien orientés (+2,3%), tandis que les volumes sont en forte baisse (-17,2%)", "selling prices hold up well (+2.3%), while volumes fall sharply (-17.2%)", "prices +2.3%, volumes -17.2%"),
       "Q2 2009": (-15.9, "(dont –15,9% au second trimestre et -14,9% au premier trimestre)", "(-15.9% in the second quarter and -14.9% in the first)", "prices +1.2%, volumes -17.1%"),
       "Q3 2009": (-12.7, "ressort à -12,7% (dont +0,2% en prix et -12,9% en volumes)", "comes to -12.7% (+0.2% prices, -12.9% volumes)", "prices +0.2%, volumes -12.9%")}
quote(H108, "la hausse des prix passant de +2,6 % à +3,5 %")
quote(H109, "dont -17,2% au 1er trimestre et -17,1% au 2ème trimestre")
quote(H109, "dont +2,3% au 1er trimestre et +1,2% au 2nd trimestre")
assert pct_row(S109, "GROUPE") == -14.9
DOC = {"Q2 2007": H107, "Q3 2007": S307, "Q4 2007": E07, "Q1 2008": S108, "Q2 2008": H108, "Q3 2008": S908, "Q4 2008": E08, "Q1 2009": S109,
       "Q2 2009": H109, "Q3 2009": S909}
WHAT = {"Q2 2007": "half-year accounts in the official gazette", "Q3 2007": "quarterly sales in the official gazette", "Q4 2007": "estimated annual results",
        "Q1 2008": "quarterly sales in the official gazette", "Q2 2008": "half-year results", "Q3 2008": "nine-month sales", "Q4 2008": "annual results",
        "Q1 2009": "first-quarter sales", "Q2 2009": "half-year results", "Q3 2009": "nine-month sales"}
RELEASED = {"Q2 2007": "2007-09-05", "Q3 2007": "2007-10-31", "Q4 2007": "2008-01-24", "Q1 2008": "2008-04-30", "Q2 2008": "2008-07-24",
            "Q3 2008": "2008-10-22", "Q4 2008": "2009-02-20", "Q1 2009": "2009-04-29", "Q2 2009": "2009-07-23", "Q3 2009": "2009-10-22"}
quote(H107, "Société anonyme au capital de 1 495 296 928 €")
quote(S307, "Société anonyme au capital de 1 495 296 928 €")
quote(S108, "Société Anonyme au capital de 1 496 864 608 €")
quote(E07, "374 216 152 actions en 2007")
quote(H108, "382 489 099 actions")
quote(E08, "382 571 985 actions en 2008")
quote(H109, "512 893 494 actions en 2009")
quote(CAP, "108 017 212 actions nouvelles")
SHARES = {"Q2 2007": 373.8, "Q3 2007": 373.8, "Q4 2007": 374.2, "Q1 2008": 374.2, "Q2 2008": 382.5, "Q3 2008": 382.5, "Q4 2008": 382.6,
          "Q1 2009": 490.6, "Q2 2009": 512.9, "Q3 2009": 512.9}      # in issue: share capital / €4 nominal, or as stated; Q1 2009 382.6 + 108.0
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
STATED = {"Q1 2009": -14.8}      # the release's own rounding of -14.75%
quote(S109, "soit un recul de -14,8% à structure réelle")
PRINTS = []
for q, f in DOC.items():
    qn, y = int(q[1]), int(q[3:])
    half = f"H1 {y}" if qn in (2, 3) else f"H2 {y}" if qn == 4 else f"H2 {y - 1}"      # the latest half whose results are out
    h, (s, s0) = HALF[half], Q[q]
    rep, m, m0 = STATED.get(q, pct(s, s0)), h["op"][0] / h["sales"][0] * 100, h["op"][1] / h["sales"][1] * 100
    lf = LFL.get(q)
    if lf:
        quote(f, lf[1])
        note = (f"like-for-like sales {lf[0]:+.1f}% as stated (comparable structure and exchange rates; {lf[3]}); {rep:+.1f}% as reported")
    else:
        note = (f"sales {rep:+.1f}% as reported; the document gives no like-for-like figure for the quarter alone")
    day = RELEASED[q]
    PRINTS.append({
        "quarter": q, "fy": y, "q": qn, "published": PUB(f), "source": SID[f], "released": day, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {WHAT[q]}",
        "release_time": SOURCES[SID[f]]["filed"], "raw": {"rev_m": round(s, 3), "rev_prior_m": round(s0, 3), "half": h},
        "sales_b": round(s / 1000, 3), "sales_pct": rep, "lfl_pct": lf[0] if lf else None,
        "lfl_quote": lf[1] if lf else None, "lfl_translation": lf[2] if lf else None,
        "fwd_pct": lf[0] if lf else rep, "fwd_note": note, "half": half, "results_new": qn in (2, 4),
        "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100, 1), "op_pct": pct(*h["op"]), "rec_pct": pct(*h["rec"]),
        "rec_m": h["rec"][0], "rec_prior_m": h["rec"][1], "cf_pct": pct(*h["cf"]), "shares_m": SHARES[q],
        "next_print": NEXT[qn].format(y=y, n=y + 1, w="late January" if y == 2007 else "19 February" if y == 2008 else "25 February")})
quote(S908, "Résultats définitifs de l’année 2008 : 19 février 2009 après bourse")
quote(S909, "Résultats de l’année 2009 : 25 février 2010 après bourse")
for q, f, fy, eps in (("Q4 2007", E07, 2007, r"BNPA \(Bénéfice Net Par Action\) \(1\) courant \(en €\) \*\*"), ("Q4 2008", E08, 2008, r"BNPA \(Bénéfice Net Par Action\)3 courant2 \(en €\)")):
    v, r, b = next(x for x in VINTAGES if x["fy_label"] == f"FY{fy % 100:02d}"), Y[fy][fy], Y[fy][fy - 1]
    e = row(f, eps, 0, None, 2)[1]
    assert e == v["eps_normalized"][str(fy)], (q, e)
    next(x for x in PRINTS if x["quarter"] == q)["fy_actual"] = {
        "fy": fy, "fy_label": v["fy_label"], "eps_normalized": e, "revenue_eur_b": r["sales"] / 1000, "shares_m": v["shares_m"][str(fy)],
        **{k: v[k] for k in ("prev_fy_op_margin", "prev_fy_rec_margin", "prev_fy_sales_growth", "prev_fy_op_growth", "prev_fy_rec_growth",
                             "tax_rate", "tax_note", "fcf_label", "cf_b", "fcf_b", "net_debt_b", "groups", "groups_basis", "prev_fy_op_margin_note")},
        "normalization_note": f"{v['fy_label']} from the {q} release ({'estimated and unaudited, ' if fy == 2007 else ''}recurring EPS €{e:.2f}, glass fines excluded)"}

# ══════════════════════════════════════════════════════════════════
# 5. Outlooks (all in words or one-sided: no field), dividends, dated notes
# ══════════════════════════════════════════════════════════════════
GUIDES = []
for q, fy, fr, en in (
        ("Q2 2007", 2007, "Croissance du résultat net courant d’au moins +20%", "growth in recurring net income of at least 20%"),
        ("Q4 2007", 2008, "une croissance modérée de son résultat d’exploitation, à taux de change constants (taux moyens de l’année 2007) et de son résultat net courant",
         "moderate growth in its operating result, at constant exchange rates, and in its recurring net income"),
        ("Q2 2008", 2008, "vise désormais le maintien à un haut niveau, proche de celui de 2007, du résultat d’exploitation (à taux de change constants*) et du résultat net courant",
         "now aims to keep the operating result (at constant exchange rates) and recurring net income at a high level, close to 2007's"),
        ("Q3 2008", 2008, "s’attend à être légèrement en-dessous des objectifs 2008 annoncés fin juillet", "expects to be slightly below the 2008 objectives announced at the end of July"),
        ("Q4 2008", 2009, "le Groupe s’attend à une année 2009 particulièrement difficile, notamment au 1er semestre", "the Group expects a particularly difficult 2009, notably in the first half"),
        ("Q1 2009", 2009, "l’ensemble du premier semestre 2009 sera particulièrement difficile", "the whole first half of 2009 will be particularly difficult"),
        ("Q2 2009", 2009, "hors dégradation supplémentaire de la conjoncture, hausse du résultat d’exploitation et du résultat net courant par rapport au 1er semestre",
         "barring a further downturn, a rise in the operating result and recurring net income [in the second half] against the first half"),
        ("Q3 2009", 2009, "le résultat d’exploitation et le résultat net courant du 2nd semestre seront supérieurs à ceux du 1er semestre",
         "the operating result and recurring net income of the second half will be above those of the first half")):
    f = DOC[q]
    if f == H107:
        fr = fr.replace("’", "'") if norm(fr.replace("’", "'")) in h7 else fr
    quote(f, fr)
    GUIDES.append({"fy": fy, "published": PUB(f), "source": SID[f], "doc": f"{q} document", "words": fr, "translation": en})
quote(E08, "un dividende par action de 1,00 €")
DIVS = [{"published": PUB(E08), "source": SID[E08], "annual": 1.00, "note": "the dividend for 2008 management recommends ('un dividende par action de 1,00 €')"}]

NOTES = []


def note(kind, f, en, *fr):
    for s in fr:
        quote(f, s)
    NOTES.append({"kind": kind, "published": PUB(f), "source": SID[f], "text": en})


note("fine", H107, "European Commission glass proceedings: a €650M provision in H1 2007, outside recurring net income", "Provision pour litige concurrentiel 650")
note("fine", E07, "European Commission glass proceedings: €694M provided at the end of 2007 for the building-glass fine (€133.9M, decided 28 November 2007) "
     "and the car-glass case, outside recurring net income", "a infligé à cette société, conjointement et solidairement avec", "une amende de 133,9 millions d’euros",
     "de 650 millions d’euros constituée au premier semestre 2007 a été ajustée à 694 millions d’euros au 31")
note("fine", EC08, "European Commission car-glass decision: a fine of €896M against €560M provided at the end of 2007; the Group will appeal, which "
     "suspends payment against a bank guarantee", "provisionné un montant de 560", "fixer à 896 millions d’euros le montant de l’amende infligée", "suspensive du paiement de l’amende")
note("fine", E08, "European Commission car-glass fine (€896M, under appeal): a further €400M provided in 2008, outside recurring net income",
     "Provision pour amendes Vitrage                                                -694           -400")
note("rights", E08, "Capital increase of about €1.5B: one warrant per share held after the close of 20 February 2009, 7 warrants for 2 new shares at €14; "
     "prices are as traded and per-share figures as published, on the shares before the issue", "7 BSA permettront de souscrire à titre irréductible 2 actions nouvelles au prix de 14 euros par action")
note("rights", CAP, "Capital increase closed: 108.0M new shares at €14 (2 for 7); prices are as traded and per-share figures as published, "
     "on the shares before the issue", "par la création de 108 017 212 actions nouvelles")

# ══════════════════════════════════════════════════════════════════
# 6. The closes as traded against the prices the company prints (Euronext Paris)
# ══════════════════════════════════════════════════════════════════
hl = lambda y: [max(v[0] for d, v in PX.items() if d[:4] == str(y)), min(v[1] for d, v in PX.items() if d[:4] == str(y)), PX[max(d for d in DAYS if d[:4] == str(y))][2]]
PB = {}
for y in (2005, 2006, 2007):
    v = row(R07, str(y), 0, r"^COURS EXTRÊMES")[:3]
    assert all(abs(a - b) < 0.011 for a, b in zip(v, hl(y))), (y, v, hl(y), "the prices are not as traded")
    PB[str(y)] = v
adj = {y: row(R08, r"[^\n]{0,20}" + str(y), 0, r"Cours extrêmes")[:3] for y in (2007, 2008)}
coef = adj[2007][2] / PB["2007"][2]                # Euronext's coefficient for the 2009 issue, as that later table implies it
assert all(abs(a / coef - b) < 0.02 for a, b in zip(adj[2008], hl(2008))), (adj, coef, hl(2008))
assert not [v for v in _c["events"]["splits"].values() if _day(v["date"]) > "2003-01-01"], "a factor with no encoding yet"
PRICE = {"yahoo_symbol": "SGO.PA", "source": "SG6", "yearly_high_low_close": PB,
         "note": "each year's high, low and last price on Euronext Paris as the document de référence 2007 prints them; Yahoo's closes match to the cent, so "
                 "they are as traded and carry no factor for the 2009 rights issue"}

# what the registers showed that a model must not print: kept apart, as a record
RECORD = {"copy_check": {"published": "2009-02-24", "sentences_found": COPY[0], "sentences": COPY[1]},
          "rights_coefficient_2009": {"published": PUB(R08), "source": "SG13", "value": round(coef, 5)}}
FACTS = {"_doc": ("Compagnie de Saint-Gobain (Euronext Paris: SGO) 2008-2009, generated by retro/generators/sgo/gen_sgo.py from the French registers of "
                  "regulated information (retro/README.md, 'SGO'). Method r2. Do not edit by hand."),
         "ticker": "SGO", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVS, "notes": NOTES,
         "events": [], "company_names": [], "splits": [], "distributions": [], "rule_t": RULE_T, "price_basis": PRICE, "record": RECORD}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_sgo.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings; copy check", COPY)
