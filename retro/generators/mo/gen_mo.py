#!/usr/bin/env python3
"""
Generate retro/facts/MO.json (Altria Group, Inc., NYSE: MO, CIK 764180) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/mo/gen_mo.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 764180 DIR
    python3 retro/tools/edgar.py fetch 764180 DIR --from 2006-10-01 --to 2010-03-10 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 764180 DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
Every figure is read from its own labelled row (a release's Schedules 1-5, a filing's five-year review), every rate is computed,
every quoted sentence is asserted in its own filing, and DIR/checklist_mo.json is written for retro/tools/verbatim.py. Each source's
date is EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day; before 2003 EDGAR
gives the filing date only. --check compares the output with the committed sheet. Later ranges append to it: keep it byte-stable.

Two distributions change what one Altria share holds, so each annual record names its basis (retro/README.md, "MO"):
  with_kraft   Altria with Kraft Foods and Philip Morris International in continuing operations (the 10-Ks to FY2006)
  with_pmi     without Kraft (discontinued), with PMI (the 8-K of 2007-10-03, the Q4 2007 release, the FY2007 10-K)
  altria       without both (the 8-K of 2008-06-05, the Q4 2008 release, the FY2008 10-K)
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "MO.json")
ET = ZoneInfo("America/New_York")
CIK = "764180"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MO")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):          # EDGAR gives the date only (filings before 2003)
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next(d for d in DAYS if d > day), f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, " + ("before the open" if hm < "09:30" else "during the session")


def path(rel):
    ps = sorted(glob.glob(os.path.join(D, rel)))
    assert len(ps) == 1, (rel, ps)
    return ps[0]


_TXT = {}
norm = lambda s: re.sub(r"\s+", " ", s)


def text(rel):
    if rel not in _TXT:
        with open(path(rel), encoding="utf-8", errors="replace") as fh:
            _TXT[rel] = fh.read()
    return _TXT[rel]


def quote(rel, s):
    """s, asserted word for word in the filing and put on the checklist."""
    assert norm(s) in norm(text(rel)), ("not in the filing", rel, s)
    CHECKLIST.setdefault(path(rel), []).append(s)
    return s


def nums(s):
    """The numbers of a row's cells; parentheses are negative, a dash is 0."""
    out = []
    s = re.sub(r"\| - (?=\d)", "| (", s)          # "| - 3.3%": a decline the Q2 2007 release prints with a minus sign
    for m in re.finditer(r"\(\s*\$?\s*([\d,]*\.?\d+)|\$?\s*([\d,]*\.?\d+)|(?<=\| )(—|-)(?= \||$)", s):
        if m.group(3):
            out.append(0.0)
        else:
            v = float((m.group(1) or m.group(2)).replace(",", ""))
            out.append(-v if m.group(1) else v)
    return out


def row(rel, label, after=None, nth=0):
    """The numbers of the nth row starting with label, after the line that contains `after`."""
    lines = text(rel).split("\n")
    i0 = 0 if not after else next((i for i, x in enumerate(lines) if x.strip() == after), None)    # a heading line, else the
    i0 = i0 if i0 is not None else next(i for i, x in enumerate(lines) if after in x)               # first line that contains it
    hits = [x for x in lines[i0:] if x.startswith(label + " |")]      # the whole label cell, never a longer one
    assert len(hits) > nth, (rel, label, after)
    x = hits[nth]
    CHECKLIST.setdefault(path(rel), []).append(x.strip())
    return nums(x[len(label):])


ACC = {   # id: (accession, form folder, document, title, supports)
    "MO1": ("0000950123-02-002676", "tenk", "EX-13__y58476ex13.txt", "Philip Morris Companies Inc. Form 10-K405 for fiscal 2001, exhibit 13", "five-year review 1997-2001, domestic tobacco results 1999-2001"),
    "MO2": ("0000950117-03-001167", "tenk", "EX-13__ex13.rows.txt", "Altria Group, Inc. Form 10-K for fiscal 2002, exhibit 13", "five-year review 1998-2002, domestic tobacco results 2000-2002"),
    "MO3": ("0001193125-04-040664", "tenk", "EX-13__dex13.rows.txt", "Altria Group, Inc. Form 10-K for fiscal 2003, exhibit 13", "five-year review 1999-2003, domestic tobacco results 2001-2003"),
    "MO4": ("0000950123-05-003146", "tenk", "EX-13__y06457exv13.rows.txt", "Altria Group, Inc. Form 10-K for fiscal 2004, exhibit 13", "five-year review 2000-2004, domestic tobacco results 2002-2004"),
    "MO5": ("0001193125-06-051165", "tenk", "EX-13__dex13.rows.txt", "Altria Group, Inc. Form 10-K for fiscal 2005, exhibit 13", "five-year review 2001-2005, domestic tobacco results 2003-2005"),
    "MO6": ("0001193125-07-044345", "tenk", "EX-13__dex13.rows.txt", "Altria Group, Inc. Form 10-K for fiscal 2006 and exhibit 13", "five-year review 2002-2006 with Kraft Foods, business and risk factors"),
    "MO7": ("0001193125-07-075015", "eightk", "8-K__d8k.rows.txt", "Altria Group, Inc. Form 8-K, completion of the Kraft Foods distribution", "0.692024 of a Kraft share for each Altria share, distributed 2007-03-30"),
    "MO8": ("0000950123-07-009985", "eightk", "EX-99.2__y37224exv99w2.rows.txt", "Altria Group, Inc. Q2 2007 results, Form 8-K exhibit 99.2", "quarter to 2007-06-30, FY2007 EPS guidance"),
    "MO9": ("0000950123-07-012096", "eightk", "EX-99*.rows.txt", "Altria Group, Inc. Form 8-K, dividend increase and intention to spin off Philip Morris International", "$0.75 quarterly dividend"),
    "MO10": ("0000950123-07-013401", "eightk", "EX-99.1__y39692exv99w1.rows.txt", "Altria Group, Inc. Form 8-K revising the fiscal 2006 Form 10-K for the Kraft Foods distribution", "five-year review 2002-2006 without Kraft Foods, segments"),
    "MO11": ("0001193125-07-219742", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q3 2007 results, Form 8-K exhibit 99.1", "quarter to 2007-09-30, FY2007 EPS guidance"),
    "MO12": ("0001193125-08-015121", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q4 2007 results and Philip Morris International spin-off, Form 8-K exhibit 99.1", "quarter and year to 2007-12-31, 2008 forecasts of Altria and of PMI, spin-off terms, initial dividend rates"),
    "MO13": ("0001193125-08-041586", "tenk", "EX-13__dex13.rows.txt", "Altria Group, Inc. Form 10-K for fiscal 2007 and exhibit 13", "five-year review 2003-2007 with Philip Morris International, business and risk factors"),
    "MO14": ("0001193125-08-069389", "eightk", "8-K__d8k.rows.txt", "Altria Group, Inc. Form 8-K, completion of the Philip Morris International distribution", "one PMI share for each Altria share, distributed 2008-03-28"),
    "MO15": ("0001193125-08-089361", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q1 2008 results, Form 8-K exhibit 99.1", "quarter to 2008-03-31, FY2008 EPS guidance"),
    "MO16": ("0001193125-08-123359", "eightk", "EX-99*.rows.txt", "Altria Group, Inc. Form 8-K, annual meeting and dividend declaration", "$0.29 quarterly dividend, FY2008 guidance reaffirmed"),
    "MO17": ("0001193125-08-128830", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Form 8-K revising the fiscal 2007 Form 10-K for the Philip Morris International distribution", "five-year review 2003-2007 without PMI, segments"),
    "MO18": ("0001193125-08-162101", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q2 2008 results, Form 8-K exhibit 99.1", "quarter to 2008-06-30, FY2008 EPS guidance"),
    "MO19": ("0001193125-08-191669", "eightk", "EX-99.2__dex992.rows.txt", "Altria Group, Inc. Form 8-K, UST Inc. acquisition call and presentation", "agreement to buy UST Inc., current annualized dividend rate $1.28"),
    "MO20": ("0001193125-08-214783", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q3 2008 results, Form 8-K exhibit 99.1", "quarter to 2008-09-30, FY2008 EPS guidance, $0.32 quarterly dividend"),
    "MO21": ("0001193125-09-001739", "eightk", "8-K__d8k.rows.txt", "Altria Group, Inc. Form 8-K, completion of the UST Inc. acquisition", "UST Inc. acquired 2009-01-06"),
    "MO22": ("0001193125-09-013583", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q4 2008 results, Form 8-K exhibit 99.1", "quarter and year to 2008-12-31, FY2009 EPS guidance"),
    "MO23": ("0001193125-09-041005", "tenk", "EX-13__dex13.rows.txt", "Altria Group, Inc. Form 10-K for fiscal 2008 and exhibit 13", "five-year review 2004-2008, business and risk factors"),
    "MO24": ("0001193125-09-084077", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q1 2009 results, Form 8-K exhibit 99.1", "quarter to 2009-03-31, FY2009 reported EPS guidance"),
    "MO25": ("0001193125-09-152690", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q2 2009 results, Form 8-K exhibit 99.1", "quarter to 2009-06-30, FY2009 reported EPS guidance raised"),
    "MO26": ("0001193125-09-189113", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Form 8-K, investor conference remarks of 2009-09-09", "$1.36 annual dividend, FY2009 guidance reaffirmed"),
    "MO27": ("0001193125-09-210725", "eightk", "EX-99.1__dex991.rows.txt", "Altria Group, Inc. Q3 2009 results, Form 8-K exhibit 99.1", "quarter to 2009-09-30, FY2009 reported EPS guidance narrowed"),
}
REL = {k: f"{v[1]}/{v[0]}/{v[2]}" for k, v in ACC.items()}
PUB = {k: dated(v[0])[0] for k, v in ACC.items()}
SOURCES = {k: {"published": PUB[k], "filed": dated(v[0])[1], "title": v[3],
               "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{v[0].replace('-', '')}/{v[0]}-index.htm", "supports": v[4]}
           for k, v in ACC.items()}
TENK = {k: f"tenk/{ACC[k][0]}/10-K__d10k.rows.txt" for k in ("MO6", "MO13", "MO23")}
b = lambda x: round(x / 1000, 4)

# ── annual records: each filing's five-year review, on the basis it reports ──
FIVE = "Summary of Operations"


def five(sid, years, basis, eps_label, domestic_only=False, op="Operating income"):
    """{year: figures} from a filing's five-year review (net revenues less every excise tax row)."""
    rel = REL[sid]
    nr = row(rel, "Net revenues*" if sid == "MO2" else "Net revenues", FIVE)
    star = "*" if sid == "MO2" else ""
    if domestic_only:
        lab = "Excise taxes on products"
        ex = row(rel, lab, FIVE)
    else:
        a, c = row(rel, f"Federal excise taxes on products{star}", FIVE), row(rel, f"Foreign excise taxes on products{star}", FIVE)
        ex = [x + y for x, y in zip(a, c)]
    oi, eps = row(rel, op, FIVE), row(rel, eps_label[0], eps_label[1])
    sh = row(rel, next(x for x in ("Weighted average shares (millions) — Diluted", "Weighted average shares (millions)— Diluted",
                                   "Weighted average shares (millions) – Diluted", "Weighted average shares (millions) - Diluted")
                       if x in text(rel)))
    for v in (nr, ex, oi, eps, sh):
        assert len(v) == len(years), (sid, v)
    return {str(y): {"nr_m": n, "ex_m": e, "oi_m": o, "eps": p, "sh_m": s} for y, n, e, o, p, s in zip(years, nr, ex, oi, eps, sh)}


def five_txt(sid, years):
    """The FY2001 exhibit 13 is plain text: the same rows by label (operating revenues, as it names net revenues)."""
    lines = text(REL[sid]).split("\n")
    i0 = max(i for i, x in enumerate(lines) if "Selected Financial Data" in x)
    out = {}
    for key, lab in (("nr", "Operating revenues"), ("fe", "Federal excise taxes on products"), ("fo", "Foreign excise taxes on products"),
                     ("oi", "Operating income"), ("eps", "Diluted EPS before cumulative effect of accounting change"),
                     ("sh", "Weighted average shares (millions)--Diluted")):
        x = next(x for x in lines[i0:] if x.startswith(lab))
        CHECKLIST.setdefault(path(REL[sid]), []).append(x.strip())
        out[key] = nums(x[len(lab):])
        assert len(out[key]) == len(years), (lab, x)
    return {str(y): {"nr_m": out["nr"][i], "ex_m": out["fe"][i] + out["fo"][i], "oi_m": out["oi"][i], "eps": out["eps"][i],
                     "sh_m": out["sh"][i]} for i, y in enumerate(years)}


CONT = "Diluted earnings per share"
ANN = {
    "MO1": five_txt("MO1", range(2001, 1996, -1)),
    "MO2": five("MO2", range(2002, 1997, -1), "with_kraft", ("Diluted EPS before cumulative effect of accounting change", FIVE)),
    "MO3": five("MO3", range(2003, 1998, -1), "with_kraft", ("Diluted EPS before cumulative effect of accounting change", FIVE)),
    "MO4": five("MO4", range(2004, 1999, -1), "with_kraft", ("Diluted EPS — continuing operations", FIVE)),
    "MO5": five("MO5", range(2005, 2000, -1), "with_kraft", ("Diluted earnings per share | – continuing operations", FIVE)),
    "MO6": five("MO6", range(2006, 2001, -1), "with_kraft", ("Diluted earnings per share — continuing operations", FIVE)),
    "MO10": five("MO10", range(2006, 2001, -1), "with_pmi", ("Diluted earnings per share - continuing operations", None)),
    "MO13": five("MO13", range(2007, 2002, -1), "with_pmi", ("Diluted earnings per share | – continuing operations", FIVE)),
    "MO17": five("MO17", range(2007, 2002, -1), "altria", ("Diluted earnings per share - continuing operations", None), True),
    "MO23": five("MO23", range(2008, 2003, -1), "altria", ("Diluted earnings per share | — continuing operations", FIVE), True),
}
BASIS = {k: "with_kraft" if k in ("MO1", "MO2", "MO3", "MO4", "MO5", "MO6") else "with_pmi" if k in ("MO10", "MO13") else "altria" for k in ANN}
assert ANN["MO6"]["2006"]["eps"] == 5.71 and ANN["MO10"]["2002"]["eps"] == 3.88 and ANN["MO17"]["2003"]["eps"] == 1.12

# the one-off tests (the AAPL FY2002 test and its mirror) on the largest items the filings list
T = []


def one_off(fy, basis, sid, items_m, income_m, words, benefit=False):
    distorted = (items_m > income_m) if not benefit else (items_m > income_m - items_m)
    assert not distorted, (fy, basis)
    T.append({"fy": fy, "basis": basis, "published": PUB[sid], "source": sid, "listed_items_m": items_m, "earnings_m": income_m,
              "benefit": benefit, "distorted": distorted, "words": words})


E = lambda sid, lab, nth=0: row(REL[sid], lab, FIVE, nth)
one_off(2002, "with_kraft", "MO6", 2631.0, 11021.0,
        "the gain on the Miller Brewing transaction, before tax, against earnings from continuing operations", True)
assert "2,631" in text(REL["MO4"]) and E("MO6", "Earnings from continuing operations")[4] == 11021
assert "3,381" in text("tenk/0001047469-99-010218/EX-13__4") and "5,372" in text(REL["MO1"])
one_off(1998, "with_kraft", "MO1", 3381.0, 5372.0, "the tobacco litigation settlement charges, before tax, against net earnings")
one_off(2006, "with_pmi", "MO12", round((4.43 - 4.05) * 100, 1), round(4.43 * 100, 1),
        "the net benefits the Q4 2007 release's Table 2 removes, in cents per share (reported less adjusted diluted EPS)", True)
one_off(2007, "with_pmi", "MO12", round((4.38 - 4.33) * 100, 1), round(4.33 * 100, 1),
        "the net charges the release's Table 1 removes, in cents per share")
one_off(2007, "altria", "MO12", round((1.50 - 1.48) * 100, 1), 148.0, "the net charges the release's Table 1 removes, in cents per share")
one_off(2008, "altria", "MO22", round((1.65 - 1.48) * 100, 1), 148.0, "the net charges the release removes, in cents per share")
quote(REL["MO12"], "Reported Diluted EPS | 4.33 | 1.48 | 2.85")
quote(REL["MO12"], "Adjusted Diluted EPS | 4.38 | 1.50 | 2.88")
quote(REL["MO22"], "Adjusted diluted EPS from continuing operations increased 10.0% to $1.65 versus $1.50 in 2007")

# ── vintages ──
EPS_NOTE = {"with_kraft": "GAAP diluted EPS from continuing operations, Kraft Foods and Philip Morris International in",
            "with_pmi": "GAAP diluted EPS from continuing operations, Kraft Foods discontinued, Philip Morris International in",
            "altria": "GAAP diluted EPS from continuing operations, Kraft Foods and Philip Morris International discontinued"}


def record(sid, fy_label, kind):
    a = ANN[sid]
    return {"published": PUB[sid], "source": sid, "fy_label": fy_label, "kind": kind, "basis": BASIS[sid],
            "eps_normalized": {y: a[y]["eps"] for y in sorted(a)}, "revenue_usd_b": {y: b(a[y]["nr_m"] - a[y]["ex_m"]) for y in sorted(a)},
            "op_margin": {y: round(a[y]["oi_m"] / (a[y]["nr_m"] - a[y]["ex_m"]) * 100, 2) for y in sorted(a)},
            "diluted_shares_m": {y: a[y]["sh_m"] for y in sorted(a)}}


Q_BUS = {"MO6": "PM USA is the largest cigarette company in the United States.", "MO13": "PM USA is the largest cigarette company in the United States.",
         "MO23": "PM USA is the largest cigarette company in the United States."}
Q_LIT = {"MO6": "There is substantial litigation related to tobacco products in the United States and certain foreign jurisdictions.",
         "MO13": "There is substantial litigation related to tobacco products in the United States and certain foreign jurisdictions.",
         "MO23": "Various types of claims are raised in these proceedings, including product liability, consumer protection, antitrust, tax, contraband shipments,"}
Q_COMP = "The market for tobacco products is highly competitive, characterized by brand recognition and loyalty"
Q_REG = {"MO6": "Our tobacco subsidiaries face significant governmental action aimed at reducing the incidence of smoking",
         "MO13": "Our tobacco subsidiaries face significant governmental action, including efforts aimed at reducing the incidence of smoking",
         "MO23": "Our tobacco subsidiaries face significant governmental action, including efforts aimed at reducing the incidence of smoking"}
for k in TENK:
    for s in (Q_BUS[k], Q_LIT[k], Q_COMP, Q_REG[k]):
        quote(TENK[k], s)
    for rel in (TENK[k], REL[k]):
        assert "cyclical" not in text(rel).lower(), (k, "a 10-K that calls the business cyclical needs another kind")


def full(sid, words_from, fy_label, doc, groups_rel, groups, groups_basis, cash_rel, pretax_label, groups_after, fcf_label):
    """A vintage the models quote: the annual record plus the texts and display figures."""
    r = record(sid, fy_label, "vintage")
    a, y = ANN[sid], max(ANN[sid])
    pt = row(cash_rel["pretax"], pretax_label)[0]
    tax = row(cash_rel["pretax"], "Provision for income taxes")[0]
    cfo = row(cash_rel["cf"], "Net cash provided by operating activities, continuing operations")[0]
    capex = abs(row(cash_rel["cf"], "Capital expenditures", "CASH PROVIDED BY" if "CASH PROVIDED BY" in text(cash_rel["cf"]) else None)[0])
    nx = a[y]["nr_m"] - a[y]["ex_m"]
    g = []
    for name, lab in groups:
        v = row(groups_rel, lab, groups_after)
        g.append([name, b(v[0]), round((v[0] / v[1] - 1) * 100, 1) + 0.0 if len(v) > 1 and v[1] > v[0] / 5 else None])   # (Middleton: 20 days of 2007, no growth rate)
    assert abs(sum(x[1] for x in g) - a[y]["nr_m"] / 1000) < 0.002, (sid, g)
    r.update({"doc": doc, "words_source": words_from, "business_quote": Q_BUS[words_from], "litigation_quote": Q_LIT[words_from],
              "competition_quote": Q_COMP, "regulation_quote": Q_REG[words_from], "groups": g, "groups_basis": groups_basis,
              "check_year": int(y), "check_pretax_margin": round(pt / nx * 100, 2), "tax_rate": round(tax / pt, 4),
              "prev_fy_op_margin": r["op_margin"][y], "prev_fy_sales_growth": round((r["revenue_usd_b"][y] / r["revenue_usd_b"][str(int(y) - 1)] - 1) * 100, 1),
              "fcf_label": fcf_label, "fcf_b": b(cfo - capex), "raw": {"pretax_m": pt, "tax_m": tax, "cfo_m": cfo, "capex_m": capex}})
    return r


G6 = [("U.S. tobacco", "U.S. tobacco"), ("European Union", "European Union"),
      ("Eastern Europe, Middle East and Africa", "Eastern Europe, Middle East and Africa"), ("Asia", "Asia"), ("Latin America", "Latin America"),
      ("Financial services", "Financial services")]
G3 = [("Cigarettes and other tobacco", "Cigarettes and other tobacco products"), ("Cigars", "Cigars"), ("Financial services", "Financial services")]
e10 = f"eightk/{ACC['MO10'][0]}/"
e17 = f"eightk/{ACC['MO17'][0]}/"
PT_B = "Earnings from continuing operations before income taxes, and equity earnings and minority interest, net"
PT_C = "Earnings from continuing operations before income taxes"
VINT = [
    record("MO1", "FY01", "history"), record("MO2", "FY02", "history"), record("MO3", "FY03", "history"),
    record("MO4", "FY04", "history"), record("MO5", "FY05", "history"), record("MO6", "FY06", "history"),
    full("MO10", "MO6", "FY06", "the 8-K of 2007-10-03 revising the FY2006 10-K", e10 + "EX-99.2__y39692exv99w2.rows.txt", G6,
         "FY06 net revenues including excise taxes, by segment (8-K of 2007-10-03)",
         {"pretax": e10 + "EX-99.3__y39692exv99w3.rows.txt", "cf": e10 + "EX-99.3__y39692exv99w3.rows.txt"}, PT_B, None, "FY06"),
    full("MO13", "MO13", "FY07", "the FY2007 10-K", REL["MO13"], G6, "FY07 net revenues including excise taxes, by segment (FY2007 10-K)",
         {"pretax": REL["MO13"], "cf": REL["MO13"]}, PT_B, None, "FY07"),
    full("MO17", "MO13", "FY07", "the 8-K of 2008-06-05 revising the FY2007 10-K", e17 + "EX-99.2__dex992.rows.txt", G3,
         "FY07 net revenues including excise taxes, by segment (8-K of 2008-06-05)",
         {"pretax": e17 + "EX-99.3__dex993.rows.txt", "cf": e17 + "EX-99.3__dex993.rows.txt"}, PT_C, None, "FY07"),
    full("MO23", "MO23", "FY08", "the FY2008 10-K", REL["MO23"], G3, "FY08 net revenues including excise taxes, by segment (FY2008 10-K)",
         {"pretax": REL["MO23"], "cf": REL["MO23"]}, PT_C, "Segment data were as follows", "FY08"),
]
VINT.sort(key=lambda v: v["published"])

# ── prints ──
pct = lambda a, c: round((c / a - 1) * 100, 1)


def derived(r):
    nx, n0 = r["nr_m"] - r["ex_m"], r["nr_prior_m"] - r["ex_prior_m"]
    cx, c0 = r["cig_nr_m"] - r["cig_ex_m"], r["cig_nr_prior_m"] - r["cig_ex_prior_m"]
    return {"sales_b": b(nx), "sales_pct": pct(n0, nx), "sales_xc_pct": pct(n0, nx - r["fx_m"]), "vol_pct": r["vol_stated_pct"],
            "cig_pct": pct(c0, cx), "oci_pct": pct(r["cig_oci_prior_m"], r["cig_oci_m"]),
            "op_margin": round(r["oi_m"] / nx * 100, 2), "op_margin_bp": round((r["oi_m"] / nx - r["oi_prior_m"] / n0) * 10000, 1)}


def diluted(rel, sch):
    """Weighted average diluted shares, both years, from the statement that follows `sch` (its label differs by release)."""
    t = text(rel)
    for z in t[t.index("\n" + sch + "\n"):].split("\n"):
        if "iluted" in z:
            v = nums(z.split("|", 1)[1]) if "|" in z else []
            v = [x for x in v if 1500 < x < 3000]
            if len(v) == 2:
                CHECKLIST.setdefault(path(rel), []).append(z.strip())
                return v
    raise AssertionError((rel, sch, "no diluted share row"))


def prnt(sid, quarter, q, vol_label, layout, next_print, vol_ix=0, vol_nth=0, sch="Schedule 1"):
    """A quarter from the release's Schedule 1 (statement), Schedule 2 (segments) and Schedule 3 (operating companies income)."""
    rel, y = REL[sid], int(quarter[-4:])
    s2, s3 = "Schedule 2", "Schedule 3"
    pre = text(rel)
    nr, ex, oi = (row(rel, lab, sch) for lab in ("Net revenues",
                  "Excise taxes on products(*)" if "Excise taxes on products(*)" in pre else "Excise taxes on products (*)", "Operating income"))
    if layout == "old":
        eps = row(rel, "Diluted earnings per share from continuing operations", sch)
    else:
        eps = (row(rel, "Diluted earnings per share attributable to Altria Group, Inc.", sch) if quarter in ("Q2 2009", "Q3 2009")
               else row(rel, "Continuing operations", sch, 1))
    dil = diluted(rel, sch)
    now, pri = row(rel, str(y), s2), row(rel, str(y - 1), s2)
    ex1, ex0 = row(rel, str(y), "etail of excise taxes on products sold is as follows"), row(rel, str(y - 1), "etail of excise taxes on products sold is as follows")
    if layout == "2008":     # net revenues and operating companies income side by side in Schedule 2
        oci1, oci0 = now[4], pri[4]
    else:
        oci1, oci0 = row(rel, str(y), s3)[0], row(rel, str(y - 1), s3)[0]
    fx = 0.0
    if layout == "old":
        fx = row(rel, "Currency", s2)[-1] - row(rel, f"{y} Currency increased international tobacco excise taxes", s2)[-1]
    v = row(rel, vol_label, None, vol_nth)[vol_ix:vol_ix + 3]
    r = {"nr_m": nr[0], "nr_prior_m": nr[1], "ex_m": ex[0], "ex_prior_m": ex[1], "oi_m": oi[0], "oi_prior_m": oi[1], "fx_m": fx,
         "cig_nr_m": now[0], "cig_nr_prior_m": pri[0], "cig_ex_m": ex1[0], "cig_ex_prior_m": ex0[0], "cig_oci_m": oci1, "cig_oci_prior_m": oci0,
         "vol_b": v[0], "vol_prior_b": v[1], "vol_stated_pct": v[2], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": dil[0]}
    assert abs(now[-1 if layout != "2008" else 3] - nr[0]) < 0.5 and abs((v[0] / v[1] - 1) * 100 - v[2]) < 0.35, (quarter, now, v)
    p = {"quarter": quarter, "fy": y, "q": q, "published": PUB[sid], "source": sid, "release": dt.date.fromisoformat(
         dt.datetime.fromisoformat(ALLROWS[ACC[sid][0]][1].replace("Z", "+00:00")).astimezone(ET).date().isoformat()).isoformat(),
         "release_time": SOURCES[sid]["filed"], "basis": "with_pmi" if y == 2007 else "altria", "raw": r, **derived(r),
         "next_print": next_print}
    return p


P = [
    prnt("MO8", "Q2 2007", 2, "Total PM USA", "old", "Q3 2007 results (mid-October 2007)"),
    prnt("MO11", "Q3 2007", 3, "Total PM USA", "old", "Q4 2007 results (late January 2008)"),
    prnt("MO12", "Q4 2007", 4, "Total PM USA", "old", "Q1 2008 results (late April 2008)", vol_ix=3),
    prnt("MO15", "Q1 2008", 1, "Total PM USA", "2008", "Q2 2008 results (late July 2008)"),
    prnt("MO18", "Q2 2008", 2, "Total PM USA", "2008", "Q3 2008 results (late October 2008)"),
    prnt("MO20", "Q3 2008", 3, "Total PM USA", "2008", "Q4 2008 results (late January 2009)"),
    prnt("MO22", "Q4 2008", 4, "Total PM USA", "2008", "Q1 2009 results (late April 2009)", vol_ix=3),
    prnt("MO24", "Q1 2009", 1, "Total Cigarettes", "2009", "Q2 2009 results (late July 2009)"),
    prnt("MO25", "Q2 2009", 2, "Total Cigarettes", "2009", "Q3 2009 results (late October 2009)"),
    prnt("MO27", "Q3 2009", 3, "Total Cigarettes", "2009", "Q4 2009 results (late January 2010)"),
]
by_q = {p["quarter"]: p for p in P}
ACQ = {"Q1 2008": "John Middleton (cigars, acquired 2007-12-11) in this year's figures only", "Q2 2008": "John Middleton (cigars, acquired 2007-12-11) in this year's figures only",
       "Q3 2008": "John Middleton (cigars, acquired 2007-12-11) in this year's figures only", "Q4 2008": "John Middleton (cigars, acquired 2007-12-11) in the full quarter, 20 days of the year-ago one",
       "Q1 2009": "UST Inc. (acquired 2009-01-06) in this year's figures only", "Q2 2009": "UST Inc. (acquired 2009-01-06) in this year's figures only",
       "Q3 2009": "UST Inc. (acquired 2009-01-06) in this year's figures only"}
for q, p in by_q.items():
    p["scope_note"] = ACQ.get(q, "Philip Morris International in, Kraft Foods discontinued")
    p["xc_note"] = ("net revenues' currency effect less its effect on excise taxes, as Schedule 2 states them" if p["fy"] == 2007 else
                    "the release states no currency effect: the business sells in the United States")
    if p["fy"] == 2009:   # the year-ago column is the year-ago release's own
        o = by_q[q.replace("2009", "2008")]["raw"]
        for k in ("nr_m", "ex_m", "oi_m", "cig_nr_m", "cig_ex_m", "cig_oci_m", "vol_b"):
            assert p["raw"][k.replace("_m", "_prior_m").replace("vol_b", "vol_prior_b")] == o[k], (q, k)


def actual(sid, sch, fy, basis):
    """A Q4 release's full-year statement, both years."""
    rel = REL[sid]
    nr, ex, oi = (row(rel, lab, sch) for lab in ("Net revenues", "Excise taxes on products (*)", "Operating income"))
    if basis == "with_pmi":
        eps = row(rel, "Diluted earnings per share from continuing operations", sch)
        pt = row(rel, "Earnings from continuing operations before income taxes, equity earnings and minority interest, net", sch)
    else:
        eps = row(rel, "Continuing operations", sch, 1)
        pt = row(rel, "Earnings from continuing operations before income taxes", sch)
    tax, sh = row(rel, "Provision for income taxes", sch), diluted(rel, sch)
    f = lambda i: {"eps_normalized": eps[i], "revenue_usd_b": b(nr[i] - ex[i]), "diluted_shares_m": sh[i]}
    nx = [nr[i] - ex[i] for i in (0, 1)]
    return {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "basis": basis, **f(0), "restates": {str(fy - 1): f(1)},
            "op_margin": round(oi[0] / nx[0] * 100, 2), "sales_growth": pct(nx[1], nx[0]), "pretax_margin": round(pt[0] / nx[0] * 100, 2),
            "tax_rate": round(tax[0] / pt[0], 4)}


by_q["Q4 2007"]["fy_actual"] = actual("MO12", "Schedule 4", 2007, "with_pmi")
# Table 1 of the same release states 2007's reported diluted EPS of 'Altria Ex PMI', the basis of the shares from 2008-03-31
s5 = "Schedule 5"
_n, _x = row(REL["MO12"], "2007", s5), row(REL["MO12"], "2007", s5, 1)       # net revenues, then excise taxes, by segment
assert _n[-1] == 73801 and _x[-1] == 35750
by_q["Q4 2007"]["fy_actual"]["other_basis"] = {
    "basis": "altria", "eps_normalized": {"2007": 1.48}, "row": "Reported Diluted EPS | 4.33 | 1.48 | 2.85",
    "revenue_usd_b": {"2007": b(_n[0] - _x[0] + _n[-2])}, "revenue_note": "U.S. tobacco less its excise taxes plus financial services (Schedule 5)"}
by_q["Q4 2008"]["fy_actual"] = actual("MO22", "Schedule 3", 2008, "altria")
for q, sid in (("Q4 2007", "MO13"), ("Q4 2008", "MO23")):    # the 10-K repeats the release's year
    a = by_q[q]["fy_actual"]
    v = next(x for x in VINT if x["source"] == sid)
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        assert v[k][str(a["fy"])] == a[k] and v[k][str(a["fy"] - 1)] == a["restates"][str(a["fy"] - 1)][k], (q, k)
assert ANN["MO17"]["2007"]["eps"] == 1.48

# ── guides: each filing's fiscal-year EPS range, its basis of the business and of the EPS ──
G = lambda sid, fy, basis, measure, rng, q, doc, note=None, rel=None: {
    "published": PUB[sid], "source": sid, "doc": doc, "fy": fy, "basis": basis, "measure": measure, "eps_guide": rng,
    "eps_quote": quote(rel or REL[sid], q), **({"note": note} if note else {})}
ADJ_W = "adjusted: it leaves out the special items the release lists"
GUIDES = [
    G("MO8", 2007, "with_pmi", "reported", [4.05, 4.10], "Altria revised its forecast to a range of $4.05 to $4.10 for reported 2007 full-year diluted earnings per share from continuing operations", "Q2 2007 release",
      rel=f"eightk/{ACC['MO8'][0]}/EX-99.2__y37224exv99w2.rows.txt" if "Altria revised its forecast" in text(REL["MO8"]) else f"eightk/{ACC['MO8'][0]}/EX-99.1__y37224exv99w1.rows.txt"),
    G("MO11", 2007, "with_pmi", "reported", [4.20, 4.25], "Altria raised its forecast to a range of $4.20 to $4.25 for 2007 full-year diluted earnings per share from continuing operations", "Q3 2007 release",
      "it includes charges of $0.17 per share"),
    G("MO12", 2008, "altria", "adjusted", [1.63, 1.67], "Altria (excluding PMI) forecasts that 2008 adjusted full-year diluted earnings per share from continuing operations will grow to a range of $1.63 to $1.67", "Q4 2007 release",
      "adjusted: it leaves out the items of the release's Table 1, the gain on the headquarters sale and the charges of the tender offer for the notes"),
    G("MO15", 2008, "altria", "adjusted", [1.63, 1.67], "Altria forecasts that 2008 adjusted full-year diluted earnings per share from continuing operations will grow in the range of $1.63 to $1.67.", "Q1 2008 release", ADJ_W),
    G("MO18", 2008, "altria", "adjusted", [1.63, 1.67], "Altria forecasts that 2008 adjusted full-year diluted EPS from continuing operations will be in the range of $1.63 to $1.67.", "Q2 2008 release", ADJ_W),
    G("MO20", 2008, "altria", "adjusted", [1.63, 1.67], "Altria forecasts that 2008 adjusted full-year diluted EPS from continuing operations is expected to be in the range of $1.63 to $1.67.", "Q3 2008 release", ADJ_W),
    G("MO22", 2009, "altria", "adjusted", [1.70, 1.75], "Altria forecasts that 2009 adjusted full year diluted earnings per share from continuing operations will grow to a range of $1.70 to $1.75.", "Q4 2008 release", ADJ_W),
    G("MO24", 2009, "altria", "reported", [1.47, 1.52], "On a reported basis, Altria forecasts 2009 full year reported diluted earnings per share from continuing operations in the range of $1.47 to $1.52.", "Q1 2009 release",
      "adjusted $1.70 to $1.75 beside it, shown only; the reported range includes estimated charges of approximately $0.23 per share"),
    G("MO25", 2009, "altria", "reported", [1.51, 1.56], "to a range of $1.51 to $1.56, reflecting higher projected earnings from continuing operations", "Q2 2009 release",
      "adjusted $1.72 to $1.77 beside it, shown only; the reported range includes estimated net charges of $0.21 per share"),
    G("MO27", 2009, "altria", "reported", [1.53, 1.56], "Altria narrows its 2009 full-year guidance for reported diluted earnings per share from continuing operations to a range of $1.53 to $1.56.", "Q3 2009 release",
      "adjusted $1.74 to $1.77 beside it, shown only; the reported range includes estimated net charges of $0.21 per share"),
]
for g, a in ((GUIDES[7], "in the range of $1.70 to $1.75"), (GUIDES[8], "to a range of $1.72 to $1.77"), (GUIDES[9], "to a range of $1.74 to $1.77")):
    quote(REL[g["source"]], a)

# ── Yahoo's closes against the 10-Ks' own price rows: every year-end close and each year's high and low lie on the price as traded ──
_px = {}
for t_, h_, l_, c_ in zip(_c["timestamp"], *(_c["indicators"]["quote"][0][k] for k in ("high", "low", "close"))):
    if c_ is not None:
        _px[dt.datetime.fromtimestamp(t_ + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()] = (h_, l_, c_)
PX = []
for sid, ys in (("MO3", range(2003, 1998, -1)), ("MO23", range(2008, 2003, -1))):
    cl = row(REL[sid], "Closing price of common share at year end", FIVE)
    hl = next(x for x in text(REL[sid]).split("\n") if x.startswith("Market price per common share"))
    CHECKLIST.setdefault(path(REL[sid]), []).append(hl.strip())
    hl = [tuple(map(float, re.sub(r"[^\d.–-]", "", z).replace("–", "-").split("-"))) for z in hl.split("|")[1:]]
    for y, c, (hi, lo) in zip(ys, cl, hl):
        d = [x for x in sorted(_px) if x.startswith(str(y))]
        assert abs(_px[d[-1]][2] - c) < 0.011, (y, c, _px[d[-1]])
        PX.append((y, c, hi, lo, round(max(_px[x][0] for x in d), 2), round(min(_px[x][1] for x in d), 2)))
print("year-end closes equal the 10-Ks':", len(PX), "years; highs and lows (filed / Yahoo):", [x for x in PX if abs(x[2] - x[4]) > 0.011 or abs(x[3] - x[5]) > 0.011])

# ── distributions, dividends ──
YD = {dt.datetime.fromtimestamp(v["date"] + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["amount"] for v in _c["events"]["dividends"].values()}
DIST = [
    {"published": PUB["MO7"], "effective": "2007-04-02", "source": "MO7", "name": "Kraft Foods", "basis_before": "with_kraft", "basis_after": "with_pmi",
     "quote": quote(REL["MO7"], "Each Altria stockholder received 0.692024 of a share of Kraft for each share of Altria common stock held as of the record date."),
     "yahoo_cash": round(YD["2007-04-02"], 3), "last_day_with": "2007-03-30"},
    {"published": PUB["MO14"], "effective": "2008-03-31", "source": "MO14", "name": "Philip Morris International", "basis_before": "with_pmi", "basis_after": "altria",
     "quote": quote(REL["MO14"], "Altria shareholders received one share of PMI common stock for every share of Altria common stock outstanding as of the record date."),
     "yahoo_cash": round(YD["2008-03-31"], 3), "last_day_with": "2008-03-28"},
]
for x in DIST:
    assert x["last_day_with"] in DAYS and next(d for d in DAYS if d > x["last_day_with"]) == x["effective"]
DIV = [
    {"published": PUB["MO9"], "source": "MO9", "quarterly": 0.75, "basis": "with_pmi", "kind": "declared", "quote": quote(REL["MO9"], "The new quarterly dividend of $0.75 per common share is up 8.7% from the previous rate of $0.69 per common share")},
    {"published": PUB["MO12"], "source": "MO12", "quarterly": 0.29, "basis": "altria", "kind": "announced initial rate",
     "quote": quote(REL["MO12"], "Altria is expected to pay a dividend at the initial rate of $0.29 per share per quarter, or $1.16 per common share on an annualized basis.")},
    {"published": PUB["MO16"], "source": "MO16", "quarterly": 0.29, "basis": "altria", "kind": "declared", "quote": quote(REL["MO16"], "Board of Directors declared a quarterly dividend of $0.29 per common share")},
    {"published": PUB["MO19"], "source": "MO19", "quarterly": 0.32, "basis": "altria", "kind": "declared", "quote": quote(REL["MO19"], "Current annualized dividend rate of $1.28 per common share")},
    {"published": PUB["MO26"], "source": "MO26", "quarterly": 0.34, "basis": "altria", "kind": "declared", "quote": quote(REL["MO26"], "On August 27, Altria’s Board of Directors authorized a 6.3% increase in the annual dividend to $1.36 per common share")},
]
DEALS = [
    {"published": PUB["MO19"], "source": "MO19", "deal": "UST Inc.", "kind": "agreed", "quote": quote(REL["MO19"], "Altria agrees to acquire UST for $69.50 per share in cash")},
    {"published": PUB["MO21"], "source": "MO21", "deal": "UST Inc.", "kind": "completed", "quote": quote(REL["MO21"], "was merged with and into UST Inc., a Delaware corporation (“UST”), with UST continuing as the surviving")},
]

# ── rule T: annual changes 1997-2006, each from the latest filing public on 2008-01-04 that reports both years ──
def ann_change(f):
    out = {}
    for y in range(1997, 2007):
        s = next((s for s in ("MO10", "MO6", "MO5", "MO4", "MO3", "MO2", "MO1") if str(y) in ANN[s] and str(y - 1) in ANN[s]), None)
        if s:
            out[str(y)] = f(ANN[s][str(y - 1)], ANN[s][str(y)])
    return out


nx_ = lambda a: a["nr_m"] - a["ex_m"]
rt_rev = ann_change(lambda a, c: round((nx_(c) / nx_(a) - 1) * 100, 2))
rt_om = ann_change(lambda a, c: round((c["oi_m"] / nx_(c) - a["oi_m"] / nx_(a)) * 10000, 1))
F98, F00 = "tenk/0001047469-99-010218/EX-13__4", "tenk/0000950117-01-000619/EX-13__0003.txt"
SOURCES["MO28"] = {"published": dated("0001047469-99-010218")[0], "filed": dated("0001047469-99-010218")[1], "title": "Philip Morris Companies Inc. Form 10-K for fiscal 1998, exhibit 13",
                   "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/000104746999010218/0001047469-99-010218-index.htm", "supports": "domestic tobacco results 1996-1998"}
SOURCES["MO29"] = {"published": dated("0000950117-01-000619")[0], "filed": dated("0000950117-01-000619")[1], "title": "Philip Morris Companies Inc. Form 10-K405 for fiscal 2000, exhibit 13",
                   "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/000095011701000619/0000950117-01-000619-index.htm", "supports": "domestic tobacco results 1998-2000"}
F97 = "tenk/0001047469-98-008784/EX-13__11"


def oci_txt(rel, k):
    """Domestic tobacco's operating companies income, three years, from a plain-text report."""
    hits = [nums(x[len("Domestic tobacco"):]) for x in text(rel).split("\n") if x.startswith("Domestic tobacco ")]
    v = [h for h in hits if len(h) == 6][0][3:] if any(len(h) == 6 for h in hits) else hits[1]
    CHECKLIST.setdefault(path(rel), []).append(next(x.strip() for x in text(rel).split("\n") if x.startswith("Domestic tobacco ") and nums(x[16:])[-3:] == v))
    return v


o98, o00, o01 = oci_txt(F98, 0), oci_txt(F00, 0), oci_txt(REL["MO1"], 0)
o02, o03, o05 = (row(REL[s], "Domestic tobacco", None, 1)[:3] for s in ("MO2", "MO3", "MO5"))
o06 = row(e10 + "EX-99.2__y39692exv99w2.rows.txt", "U.S. tobacco", None, 1)[:3]
oci = {}
for y, v in ((1998, o98), (2000, o00), (2001, o01), (2002, o02), (2003, o03), (2005, o05), (2006, o06)):
    for k in range(2):          # the change to y, then to y - 1: a later filing overwrites
        oci[str(y - k)] = round((v[k] / v[k + 1] - 1) * 100, 2)
oci = dict(sorted(oci.items()))
vol_b = {}
flat = lambda rel: norm(text(rel))
for rel, pat in ((F98, r"PM Inc\.'s 1997 shipment volume was (235\.2) billion"), (F98, r"PM Inc\.'s shipment volume for 1998 was (227\.6) billion"),
                 (F00, r"volume for 1999 was (208\.2) billion"), (F00, r"shipment volume for 2000 was (211\.9) billion"),
                 (REL["MO1"], r"shipment volume for 2001 was (207\.1) billion"), (REL["MO3"], r"PM USA’s shipment volume was (191\.6) billion"),
                 (REL["MO4"], r"PM USA’s shipment volume was (187\.2) billion"), (REL["MO5"], r"PM USA’s shipment volume was (187\.1) billion"),
                 (REL["MO6"], r"PM USA’s shipment volume was (185\.5) billion"), (REL["MO6"], r"PM USA’s shipment volume was (183\.4) billion"),
                 (F97, r"PM Inc\.'s 1996 shipment volume was (230\.8) billion")):
    m = re.search(pat, flat(rel))
    assert m, (rel, pat)
    CHECKLIST.setdefault(path(rel), []).append(m.group(0))
    y = {"235.2": 1997, "227.6": 1998, "208.2": 1999, "211.9": 2000, "207.1": 2001, "191.6": 2002, "187.2": 2003, "187.1": 2004,
         "185.5": 2005, "183.4": 2006, "230.8": 1996}[m.group(1)]
    vol_b[y] = float(m.group(1))
rt_vol = {str(y): round((vol_b[y] / vol_b[y - 1] - 1) * 100, 2) for y in range(1997, 2007)}
CIGQ = {"2001": ("MO2", "Excluding excise taxes, net revenues increased $1.0 billion (6.6%)", 6.6), "2002": ("MO3", "Excluding excise taxes, net revenues decreased $1.2 billion (7.6%)", -7.6),
        "2003": ("MO4", "Excluding excise taxes, net revenues decreased $1.8 billion (11.9%)", -11.9), "2004": ("MO5", "Excluding excise taxes, net revenues increased $514 million (3.9%)", 3.9),
        "2005": ("MO6", "Excluding excise taxes, net revenues increased $658 million (4.8%)", 4.8), "2006": ("MO6", "Excluding excise taxes, net revenues increased $382 million (2.6%)", 2.6)}
for y, (s, q, v) in CIGQ.items():
    quote(REL[s], q)


def thr(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(v[0] + (v[0] - med)), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


RT = {k: {"unit": u, "lower_is_better": False, "values": v, "thresholds": thr(v, u), "basis": w} for k, u, v, w in (
    ("volume", 1, rt_vol, "PM USA's domestic cigarette shipment volume, change from the billions of units each annual report states"),
    ("cig_revenue", 1, {y: v for y, (_, _, v) in CIGQ.items()}, "PM USA's net revenues excluding excise taxes, the growth each annual report states (first stated for 2001)"),
    ("oci", 1, oci, "domestic tobacco operating companies income, from each report's segment table"),
    ("revenue", 1, rt_rev, "consolidated net revenues less excise taxes, from the five-year reviews"),
    ("op_margin", 10, rt_om, "operating income on net revenues less excise taxes, from the five-year reviews"))}
for r in RT.values():
    assert max(int(y) for y in r["values"]) == 2006

FACTS = {
    "_doc": ("Dated facts for the MO (Altria Group, Inc.) retrospectives, generated by retro/generators/mo/gen_mo.py from the filings; "
             "do not edit by hand. Every value carries its source and publication date (retro/README.md, \"MO\")."),
    "ticker": "MO", "company": "Altria Group, Inc.", "exchange": "NYSE", "cik": 764180,
    "eps_basis_notes": EPS_NOTE,
    "sources": SOURCES, "distributions": DIST, "history_vintages": VINT, "one_off_tests": sorted(T, key=lambda t: (t["published"], t["fy"])),
    "prints": P, "guides": GUIDES, "dividends": DIV, "deals": DEALS, "rule_t": RT,
    "events": [], "splits": [], "company_names": [],
}
for lst in ("prints", "guides", "dividends", "history_vintages", "distributions"):
    assert [x["published"] for x in FACTS[lst]] == sorted(x["published"] for x in FACTS[lst]), lst
new = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_mo.json"), "w", encoding="utf-8") as fh:
    json.dump({k: list(dict.fromkeys(v)) for k, v in CHECKLIST.items()}, fh, ensure_ascii=False, indent=1)
if CHECK:
    same = open(OUT, encoding="utf-8").read() == new
    print("identical to the committed sheet" if same else "DIFFERS from the committed sheet")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: {len(SOURCES)} sources, {len(VINT)} annual records, {len(P)} prints, {len(GUIDES)} guides")
