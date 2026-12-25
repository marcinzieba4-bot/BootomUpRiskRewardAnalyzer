#!/usr/bin/env python3
"""Extend retro/facts/MDT.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is unchanged.

Same discipline as gen_mdt_2018.py: each raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own
filing; the row or sentence goes to the verbatim checklist; every rate, margin and change is computed.

    python3 retro/tools/edgar.py index 1613103 <dir>/plc
    python3 retro/tools/edgar.py fetch 1613103 <dir>/plc --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 -I retro/generators/mdt/gen_mdt_2022.py <dir> [--check]    # -> retro/facts/MDT.json, <dir>/checklist_mdt_2022.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_mdt_2022.json

The script loads the sheet on disk, drops everything published after 2021-12-31 and requires the rest to be the sheet of gen_mdt_2018.py, by
its digest. --check compares instead of writing. What the range reads and decides is in retro/README.md, "MDT 2022-2026".
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("filings")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2021-12-31", "2026-12-18"
CIK = 1613103
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "plc", "allrows.json")))}
chart = retro_tool.chart("MDT")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
OUT = os.path.join(REPO, "retro", "facts", "MDT.json")
BASE_SHA = "1d360061c379dd9a41600a333cbebf92f87d3c70f04b451d60488fbf91a3c773"      # the 2008-2021 sheet of gen_mdt_2018.py, without its _doc


# ── the 2008-2021 sheet, every fact unchanged ────────────────────────────────────────────────────────────────────────────────
def base_of(sheet):
    b = copy.deepcopy(sheet)
    b.pop("_doc")
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= START}
    for k in ("splits", "listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events", "deals"):
        if k in b:
            b[k] = [x for x in b[k] if x.get("published", "") <= START]
            if k == "deals" and not b[k]:                                    # a key of this range
                del b[k]
    return b


digest = lambda b: hashlib.sha256(json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
with open(OUT, encoding="utf-8") as fh:
    BASE = base_of(json.load(fh))
assert digest(BASE) == BASE_SHA, "the 2008-2021 facts differ from gen_mdt_2018.py's sheet"
SOURCES = {}


def path(acc, pat):
    """The converted rows of an HTML exhibit, or the plain text of an exhibit filed as text."""
    hits = glob.glob(os.path.join(SP, "plc", "*", acc, pat + "*.rows.txt")) or glob.glob(os.path.join(SP, "plc", "*", acc, pat + "*"))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:160])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[,$%\s)]", "", t)
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    return -float(t[1:]) if t.startswith("(") else float(t)


NUM = re.compile(r"\(?\$?\s*\(?-?\d[\d,]*\.?\d*\s*\)?%?|\(?\$?\s*\(?\.\d+\)?%?|—|–|--")


def cells(line, plain):
    """[label, number text, ...] of a table row: '|' cells of a converted row (footnote marks dropped), or the columns of a text table."""
    if plain:
        m = re.match(r"^\s*(.*?)(?:\.{2,}|\s{2,}|\s(?=\$))\s*(.*)$", line)
        if not m:
            return [line.strip()]
        return [m.group(1).strip()] + [x.group(0) for x in NUM.finditer(m.group(2).replace("*", ""))]
    out = [c.strip() for c in line.split("|")]
    out = [out[0]] + [c for c in out[1:] if c and not re.fullmatch(r"\)?%?\s*(\([a-z0-9]\))?\s*", c)]
    return out


def row(p, label, anchor=None, after=None, n=None, pct=True):
    """The first row at or after the line matching `anchor` (then `after`) whose label matches and whose other cells are numbers."""
    plain = not p.endswith(".rows.txt")
    lines, i = text(p)[1], 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cs = cells(lines[k], plain)
        if len(cs) > 1 and re.fullmatch(label, cs[0]) and all(re.fullmatch(r"[\s$(),.\d%—–-]+", c) for c in cs[1:]) and (not n or len(cs) - 1 >= n) and \
                (pct or "%" not in lines[k]):
            CHECK.setdefault(p, []).append(lines[k].strip())
            return [num(c) for c in cs[1:]], re.sub(r"\s+", " ", lines[k].strip())
    raise AssertionError((p, label, anchor, after))


def pub(acc):
    """The date a filing counts from: EDGAR's acceptance time in ET; at or after 16:00, the next trading day; a filing for which EDGAR
    gives a date only counts from that day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) == (0, 0):
        return r[0], f"filed {r[0]} (EDGAR gives the filing date only)"
    if t.hour >= 16:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert day <= CUT
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert day > START
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Medtronic plc {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
growth = lambda a, b: pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)        # over a year-ago loss's absolute value (the CAT rule)
margin = lambda cost, s: round((s - cost) / s * 100, 2)
F = lambda y: f"FY{y % 100:02d}"

# ── the filings, numbered by date ────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q3 FY22": "0001613103-22-000006", "Q4 FY22": "0001613103-22-000016", "Q1 FY23": "0001613103-22-000034", "Q2 FY23": "0001613103-22-000058",
       "Q3 FY23": "0001613103-23-000003", "Q4 FY23": "0001613103-23-000032", "Q1 FY24": "0001613103-23-000117", "Q2 FY24": "0001613103-23-000144",
       "Q3 FY24": "0001613103-24-000006", "Q4 FY24": "0001613103-24-000058", "Q1 FY25": "0001613103-24-000140", "Q2 FY25": "0001613103-24-000162",
       "Q3 FY25": "0001613103-25-000019", "Q4 FY25": "0001613103-25-000078", "Q1 FY26": "0001613103-25-000141", "Q2 FY26": "0001628280-25-052771",
       "Q3 FY26": "0001628280-26-008300", "Q4 FY26": "0001628280-26-040034", "Q1 FY27": "0001628280-26-059697", "Q2 FY27": "0001628280-26-075604"}
TK = {2022: "0001613103-22-000023", 2023: "0001613103-23-000040", 2024: "0001613103-24-000072", 2025: "0001613103-25-000091", 2026: "0001628280-26-044354"}
# the other filings with a fact: a 10-Q's pending separation, a purchase ended, a cut EPS outlook, the exchange offer and its completion
OTHER = {"PMRI": ("0001613103-22-000063", "10-Q__", "10-Q for Q2 FY23", "the planned separation of patient monitoring and respiratory interventions, in words (display only)"),
         "EOF": ("0001613103-23-000152", "8-K__", "8-K (Item 8.01) of December 6, 2023", "the purchase of EOFlow ended, in words (display only)"),
         "MAR": ("0001613103-26-000005", "8-K__", "8-K (Item 7.01) of March 24, 2026", "the fiscal 2026 EPS outlook cut, amortization out (display only); the MiniMed offering closed"),
         "OFFER": ("0001628280-26-062505", "8-K__", "8-K (Item 8.01) of September 17, 2026", "the exchange offer for MiniMed shares, in words (display only)"),
         "SPLIT": ("0001628280-26-066291", "EX-99.1", "8-K (Item 7.01): release of October 15, 2026, exhibit 99.1", "the separation of MiniMed completed, in words (display only)")}
QS = list(REL)
SIX = QS[:5]                                                     # releases with six columns a half: constant currency on the year-ago figure as reported
SPLIT_LINE = ("Q1 FY27", "Q2 FY27")                              # the cardiac rhythm line under its new name
IDS = {acc: f"MD{94 + i}" for i, acc in enumerate(sorted([*REL.values(), *TK.values(), *(v[0] for v in OTHER.values())], key=lambda a: ROWS[a][1]))}
RP, SID = {}, {}
for q, acc in REL.items():
    RP[q] = path(acc, "EX-99__" if q in ("Q3 FY24", "Q4 FY24") else "EX-99.1")
    SID[q] = src(IDS[acc], acc, f"8-K (Item 2.02): {q} earnings release, exhibit 99" + ("" if q in ("Q3 FY24", "Q4 FY24") else ".1"),
                 f"{q} print: net sales, cost, currency effect, {'electrophysiology' if q in SPLIT_LINE else 'cardiac rhythm'} revenue, diluted EPS as reported only (the company's own "
                 "figure also leaves out amortization); the outlook" + ("; the dividend" if q[1] == "4" else ""))
K10 = {}
for y, acc in TK.items():
    K10[y] = path(acc, "10-K__")
    SID[y] = src(IDS[acc], acc, f"FY{y} 10-K", f"history vintage fiscal {y}")
for k, (acc, pat, title, sup) in OTHER.items():
    RP[k], SID[k] = path(acc, pat), src(IDS[acc], acc, title, sup)
SOURCES = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
pub_of = lambda sid: SOURCES[sid]["published"]

# the company's figure leaves out amortization in every release, as since the Q4 FY15 release
for q in QS:
    am = [l for l in text(RP[q])[1] if re.match(r"Amortization of intangible assets", l) and len(cells(l, False)) >= 4 and re.search(r"\| \(?\d\.\d\d( \||$)", l)]
    assert am, q
    CHECK.setdefault(RP[q], []).append(am[0])


def company_figure(q):
    """The company's figure for the quarter, amortization out: display only."""
    x = [l for l in text(RP[q])[1] if re.match(r"Non-GAAP (\(\d\) )?\| \d", l)][0]
    CHECK.setdefault(RP[q], []).append(x)
    v = [float(t) for t in re.findall(r"(?<![\d.,])\d\.\d\d(?!\d)", x)]
    assert v, (q, x)
    return v[0]


# the one-off test (method r2) on each year at reported EPS: the listed items but amortization, after tax, against net income
ENDS = {2022: "2022-04-29", 2023: "2023-04-28", 2024: "2024-04-26", 2025: "2025-04-25", 2026: "2026-04-24"}
WRIT = {y: dt.date.fromisoformat(d).strftime("%B %d, %Y") for y, d in ENDS.items()}
ONEOFF = {}
for y in TK:
    q = f"Q4 FY{y - 2000}"
    L = text(RP[q])[1]
    i = next(k for k, l in enumerate(L) if l.strip() == f"Fiscal year ended {WRIT[y]}")
    j = next(k for k in range(i, len(L)) if re.match(r"(Non-GAAP|Prior to recasting IPR&D charges) \|", L[k]))
    ni = {}
    for l in L[i + 2:j + 1]:
        c = [x.strip() for x in l.split(" | ")]
        if len(c) > 6:
            ni[re.sub(r"\s*(\(\d+\)\s*)+$", "", c[0])] = num(c[7])            # net income attributable to Medtronic, the seventh column
            CHECK.setdefault(RP[q], []).append(l.strip())
    assert L[i + 1].split(" | ")[7].lower() == "net income attributable to medtronic", L[i + 1]
    am = ni.pop("Amortization of intangible assets")
    g, a = ni.pop("GAAP"), ni.popitem()[1]
    assert abs(g + am + sum(ni.values()) - a) <= 3, (y, g, am, ni, a)
    up, down = sum(x for x in ni.values() if x > 0), -sum(x for x in ni.values() if x < 0)
    assert up < g and down < g / 2, (y, up, down, g)                          # charges under the year's net income, gains under half of it
    ONEOFF[y] = (g, up, down, am)

# ── statements, share counts, cash flows, business lines ─────────────────────────────────────────────────────────────────────
COST = r"Cost of products sold(, excluding amortization of intangible assets)?"
TAX = r"Income tax provision( \(benefit\))?"


def years_of(y):
    """The three-year statement of income (no 10-K of the range has a five-year table)."""
    out = {y - k: {} for k in range(3)}
    for key, lab in (("sales", r"Net sales"), ("cost", COST), ("pretax", r"Income before income taxes"), ("tax", TAX), ("eps", r"Diluted earnings per share")):
        v, _ = row(K10[y], lab, r"^Consolidated Statements of Income$", n=3)
        assert len(v) == 3, (y, key, v)
        for k, x in enumerate(v):
            out[y - k][key] = x
    return out


I6 = {y: years_of(y) for y in TK}
SH = {}
for y in TK:
    v, _ = row(K10[y], r"Diluted weighted average shares outstanding", r"^Consolidated Statements of Income$", n=3)
    assert len(v) == 3 and all(1250 < x < 1400 for x in v), (y, v)
    SH[y] = {y - k: x for k, x in enumerate(v)}
CV = ["Cardiac Rhythm & Heart Failure", "Structural Heart & Aortic", "Coronary & Peripheral Vascular"]
NS = ["Cranial & Spinal Technologies", "Specialty Therapies", "Neuromodulation"]
OLDMS, NEWMS = ["Surgical Innovations", "Respiratory, Gastrointestinal, & Renal"], ["Surgical & Endoscopy", "Acute Care & Monitoring"]
LINES = {2022: CV + OLDMS + NS + ["Diabetes"], 2024: CV + NS + NEWMS + ["Diabetes", "Other operating segment"]}
LINES[2023] = LINES[2022]
LINES[2025] = LINES[2026] = LINES[2024] + ["Other adjustments"]
NAMES = {"Cardiac Rhythm & Heart Failure": "Cardiac Rhythm"}


def lines(y):
    raw = {}
    for s in LINES[y]:
        l = next(l for l in text(K10[y])[1] if re.match(re.escape(s) + r"(\(\d\))? \| \(?\d", l))
        CHECK.setdefault(K10[y], []).append(l.strip())
        raw[s] = [num(c) for c in l.split(" | ")[1:3]]
    if y >= 2024:                                                             # exited businesses and payback adjustments: one line, as in the releases
        raw["Other"] = [sum(x) for x in zip(raw.pop("Other operating segment"), raw.pop("Other adjustments", [0, 0]))]
    out = [[NAMES.get(s, s), round(v[0] / 1000, 4), pct1(v[1], v[0])] for s, v in raw.items()]
    assert abs(sum(g[1] for g in out) - I6[y][y]["sales"] / 1000) < 0.0025, (y, out)
    return out


# ── the history vintages: five 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────
WHY = {y: f"Medtronic plc, headquartered in {'Dublin' if y < 2025 else 'Galway'}, Ireland, is the leading global healthcare technology company." for y in TK}
RISK = {y: "We have experienced, and may continue to experience, decreasing prices for certain of our goods and services due to pricing pressure from managed care organizations "
           "and other third-party payers" for y in (2022, 2023)}
RISK.update({y: "We have had, and may continue to have, periods when prices for certain of our goods and services decrease due to pricing pressure from managed care organizations "
                "and other third-party payors on our customers" for y in (2024, 2025, 2026)})
RCSQ = ("On May 25, 2022, the Company and DaVita Inc. (“DaVita”) entered into a definitive agreement with the intent to form a new, independent kidney care-focused medical "
        "device company (“NewCo”) with equal equity ownership.")
DEAL = {2022: ("the 10-K names a pending sale", RCSQ),
        2023: ("the 10-K names a planned separation", "The pending separation of the combined Patient Monitoring and Respiratory Interventions businesses from the Medical Surgical "
               "Portfolio."),
        2024: ("the 10-K names a product line given up", "On February 20, 2024, the Company announced the decision to exit its ventilator product line and retain and combine the "
               "remaining Patient Monitoring and Respiratory Interventions (PMRI) businesses into one business unit called Acute Care and Monitoring (ACM)."),
        2025: ("the 10-K names a planned separation", "In May 2025, we announced our intention to separate the Diabetes business, with the intention to create a new independent, "
               "publicly traded company."),
        2026: ("the 10-K names the listing of the diabetes business, whose separation is under way", "On March 9, 2026, MiniMed completed an initial public offering (the IPO).")}
CENTS = {2022: ("0.63", "0.58"), 2023: ("0.68", "0.63"), 2024: ("0.69", "0.68"), 2025: ("0.70", "0.69"), 2026: ("0.71", "0.70")}
BUYN = {2022: ("22", "4"), 2023: ("6", "22"), 2024: ("25", "6"), 2025: ("38", "25"), 2026: ("10", "38")}
LINE = {y: "Medical technology: cardiovascular, medical surgical, neuroscience and diabetes devices and supplies" for y in TK}
AFTER = "Medical technology: cardiovascular, medical surgical and neuroscience devices and supplies"
TAIL = "Cardiac rhythm devices are {} of the {} portfolios;\n  the bear needs them and the surgical, spinal and vascular lines to slow at once."
RANK = {2022: 1, 2023: 0, 2024: 1, 2025: 1, 2026: 0}                          # cardiac rhythm's place among the lines (asserted)
TAILS = {y: TAIL.format("the largest line" if RANK[y] == 0 else "the second-largest line", "four" if y < 2026 else "three") for y in TK}
CLIM = {y: "Concerns over climate change could have an impact on customer demand for our products and result in new legal or regulatory requirements designed to mitigate the "
           "effects of climate change on the environment" for y in (2022, 2023)}
CLIM.update({y: "concerns over climate change also could result in new laws or regulations that are more stringent than current legal or regulatory requirements"
             for y in (2024, 2025, 2026)})
AIQ = {y: "We are confident in our ability to maximize new technology, artificial intelligence (AI), and data and analytics to tailor therapies in real-time" for y in (2022, 2023, 2024)}
AIQ[2025] = AIQ[2024].replace("artificial intelligence (AI)", "AI")
AIQ[2026] = "the first artificial intelligence (AI) powered surgical videos and analytics platform"
AIW = {2022: "", 2023: " and generative platforms only among the changes that its information security must keep pace with",
       **{y: " and generative platforms only among new technologies that draw regulation" for y in (2024, 2025, 2026)}}
GLPQ = {y: ("In addition, we face" if y < 2026 else "We also face") + " competition from providers of alternative medical therapies, such as pharmaceutical companies, including those producing GLP-1s."
        for y in (2024, 2025, 2026)}
OBESE = {2023: "Medical Surgical’s products span the entire continuum of patient care from diagnosis to recovery, with a focus on diseases of the gastrointestinal tract, lungs, pelvic "
               "region, kidneys, obesity, and preventable complications."}
V21 = BASE["history_vintages"][-1]
assert V21["fy_label"] == "FY21" and V21["source"] == "MD91"
EPSV = {int(y): (v, V21["eps_sources"][y], V21["eps_published"][y]) for y, v in V21["eps_normalized"].items()}
QOF = {2013: "Q4 FY14", 2014: "Q4 FY14"}
TAX18 = V21["normalization"][V21["normalization"].index("; FY18 holds a net tax charge"):]


def normal(fy):
    """The basis note of one vintage, in words that stop at the vintage's year."""
    yrs = range(fy - 9, fy + 1)
    rep = ", ".join(f"{F(y)} ${EPSV[y][0]:.2f}" for y in yrs if y >= 2015)
    why = "from the Q4 FY15 release on the company's own figure also leaves out the amortization of intangible assets, which recurs"
    if fy - 9 >= 2015:
        return f"diluted EPS as reported, charges in, because {why}: {rep}" + TAX18
    return ("diluted EPS at the company's figure without the charges and gains each filing lists (special, restructuring, certain litigation, acquisition-related "
            "and in-process research and development items) and without the non-cash interest that the standard adopted in fiscal 2010 adds on convertible debt: "
            + "; ".join(f"{F(y)} ${EPSV[y][0]:.2f} the {QOF[y]} release" for y in yrs if y < 2015) + "; " + rep +
            f" as reported, charges in, because {why} (a seam between FY14 and FY15, as published)" + TAX18)


def raw_row(p, label, anchor):
    """Every cell of a converted row as a number. Not cells(): a value such as "(7)" is no footnote mark, and "(2 | )%" is one value."""
    lines_ = text(p)[1]
    i = next(k for k, l in enumerate(lines_) if re.search(anchor, l))
    l = next(l for l in lines_[i:] if re.match(label + r" \| [\d(—]", l))
    CHECK.setdefault(p, []).append(l.strip())
    return [num(c) for c in l.split(" | ")[1:] if not re.fullmatch(r"\s*\)?%?\s*", c)], re.sub(r"\s+", " ", l.strip())


WW = r"^WORLD ?WIDE REVENUE"


def growth_row(q, t):
    """(year-ago base, period at last year's rates) of a revenue row. To Q3 FY23: reported, prior, growth, currency, constant currency, growth. From the
    Q4 FY23 release: reported, prior, growth, currency, then both periods without exited, sold and newly bought businesses, and their growth."""
    if q in SIX:
        cb, cc, g = t[1], t[4], t[5]
        assert abs(cc - (t[0] - t[3])) <= 1, (q, t)
    else:
        cc, cb, g = t[4], t[5], t[6]
    assert abs((cc / cb - 1) * 100 - g) < 0.07, (q, t)
    return cb, cc


CCY = {}
for y in TK:
    q = f"Q4 {F(y)}"
    v, _ = raw_row(RP[q], r"TOTAL", WW)
    n = len(v) // 2
    assert n == (6 if q in SIX else 7) and len(v) == 2 * n, (q, v)
    t = v[n:]
    assert t[0] == I6[y][y]["sales"] and t[1] == I6[y][y - 1]["sales"], (y, v)
    CCY[y] = growth_row(q, t)

VINT = []
REV = {int(y): (x, {2012: "MD64", 2013: "MD69", 2014: "MD74"}.get(int(y), V21["eps_sources"][y])) for y, x in V21["revenue_usd_b"].items()}   # the last 10-K to print the year
SRC_OF = {v["published"]: k for k, v in BASE["sources"].items() if "10-K" in v["title"]}
SHARES = {int(y): (v, V21["shares_published"][y], SRC_OF[V21["shares_published"][y]]) for y, v in V21["diluted_shares_m"].items()}
OLDREP = {int(y): v for y, v in V21["eps_reported"].items()}
OLDEND = {**{int(y): v for y, v in V21["fiscal_year_ends"].items()}, **ENDS}
THEME = (r"\bcloud|e-commerce|ecommerce|electronic commerce|online retail|streaming|cable television|fossil|electric vehicle|electric car|crypto(?!genic)|bitcoin|blockchain|"
         r"digital currenc")
DRUG = r"glp-?1|glucagon-like|semaglutide|tirzepatide|weight[- ]loss|anti-obesity"
for fy in TK:
    s, yrs, p = SID[fy], range(fy - 9, fy + 1), K10[fy]
    for y in I6[fy]:                                                         # as reported, from the latest 10-K that prints the year
        EPSV[y] = (I6[fy][y]["eps"], s, pub_of(s))
        assert abs(OLDREP.get(y, I6[fy][y]["eps"]) - I6[fy][y]["eps"]) < 1e-9, (fy, y, "a year's reported EPS is restated")
        assert y not in REV or REV[y][0] == round(I6[fy][y]["sales"] / 1000, 4), (fy, y, "a year's net sales are restated")
        REV[y], OLDREP[y] = (round(I6[fy][y]["sales"] / 1000, 4), s), I6[fy][y]["eps"]
    for y, x in SH[fy].items():
        SHARES[y] = (x, pub_of(s), s)
    cur, prev = I6[fy][fy], I6[fy][fy - 1]
    for k in (WHY[fy], RISK[fy], CLIM[fy], AIQ[fy]):
        quote(p, k)
    quote(p, f"{WRIT[fy]} (fiscal year {fy})")
    dq = quote(p, f"Ordinary cash dividends declared and paid totaled ${CENTS[fy][0]} per share for each quarter of fiscal year {fy}")
    quote(p, f"During fiscal years {fy} and {fy - 1}, {'we' if fy < 2025 else 'the Company'} repurchased a total of {BUYN[fy][0]} million and {BUYN[fy][1]} million shares")
    t = text(p)[0].lower()
    assert "cyclical" not in t and not re.search(THEME, t), (fy, re.findall(THEME, t))
    assert "climate change" in t and "greenhouse" in t, fy
    assert bool(re.search(DRUG, t)) == (fy >= 2024) and bool(re.search(r"\bgenerative", t)) == (fy >= 2023), (fy, re.findall(DRUG, t))
    quote(p, "Ordinary shares, par value $0.0001 per share | MDT | New York Stock Exchange")
    ocf, _ = row(p, r"Net cash provided by operating activities")
    cap, _ = row(p, r"Additions to property, plant, and equipment", r"^Net cash provided by operating activities")
    ocf, cap = ocf[0], -cap[0]
    assert ocf > 5000 and 1000 < cap < 2500, (fy, ocf, cap)
    ids = {EPSV[y][1] for y in yrs} | {REV[y][1] for y in yrs} | {SHARES[y][2] for y in yrs} | {s, SID[f"Q4 {F(fy)}"]}
    notes = {"ECOMMERCE": "nor electronic commerce", "STREAMING": "nor streaming",
             "ENERGY_TRANSITION": "and has climate change only in risk factors on natural disasters, water, rules and costs: '" + CLIM[fy] + "'",
             "EV": "nor does it name electric vehicles", "CRYPTO": "nor cryptocurrency",
             "GENAI": f"and has artificial intelligence in its own products and work ('{AIQ[fy]}'){AIW[fy]}"}
    glp = {}
    if fy >= 2024:
        glp["glp1_acknowledged"] = {"doc": f"FY{fy} 10-K", "quote": quote(p, GLPQ[fy])}
    elif fy == 2023:
        glp["glp1_note"] = f"the FY{fy} 10-K names obesity only as a condition its surgical products treat ('{quote(p, OBESE[fy])}') and no drug for it"
    g = lines(fy)
    top = [x[0] for x in sorted(g, key=lambda x: -x[1])]
    assert top.index("Cardiac Rhythm") == RANK[fy], (fy, top)
    VINT.append({
        "fy_label": F(fy), "published": pub_of(s), "source": s, "sources": sorted(ids, key=lambda x: int(x[2:])),
        "company": "Medtronic plc", "exchange": "NYSE", "business_line": LINE[fy],
        "eps_normalized": {str(y): EPSV[y][0] for y in yrs}, "eps_reported": {str(y): OLDREP[y] for y in yrs},
        "eps_published": {str(y): EPSV[y][2] for y in yrs}, "eps_sources": {str(y): EPSV[y][1] for y in yrs},
        "revenue_usd_b": {str(y): REV[y][0] for y in yrs},
        "diluted_shares_m": {str(y): SHARES[y][0] for y in yrs}, "shares_published": {str(y): SHARES[y][1] for y in yrs},
        "fiscal_year_ends": {str(y): OLDEND[y] for y in yrs}, "normalization": normal(fy),
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of products sold, on net sales, as reported ({s})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4),
        "tax_note": f"{F(fy)} provision on income before income taxes ({s})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]), "prev_fy_cc_growth": pct1(*CCY[fy]),
        "prev_fy_cc_note": f"{F(fy)} {'constant-currency' if fy == 2022 else 'organic'} growth of the total revenue line of the Q4 {F(fy)} release",
        "dividend_annual": round(float(CENTS[fy][0]) * 4, 4), "dividend_note": f"four times the quarterly rate of fiscal {fy}: '{dq}' ({s})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": f"{BUYN[fy][0]} million shares repurchased in fiscal {fy}", "groups": g, "groups_basis": f"FY{fy} net sales by division",
        "why": f"'{WHY[fy]}' ({s}); {DEAL[fy][0]}: '{quote(p, DEAL[fy][1]).rstrip('.')}'; the risk factors name pricing: '{RISK[fy]}'; the word cyclical does not occur "
               f"in the FY{fy} 10-K.",
        "cloud_note": f"the FY{fy} 10-K does not name cloud computing", "theme_notes": notes, **glp, "pe_window_start": None, "key_tail": TAILS[fy],
        "one_off_test": dict(zip(("net_income_m", "listed_charges_m", "listed_gains_m", "amortization_m"), ONEOFF[fy]))})

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
TAXQ = quote(RP["Q2 FY23"], "Included in the company’s GAAP earnings is a $764 million income tax reserve adjustment")
WEEK27 = quote(RP["Q1 FY27"], "The company estimates the impact of the extra week benefited Q1 organic growth by approximately $570 million.").rstrip(".")
GAINQ = quote(RP["Q2 FY27"], "The Q2 GAAP numbers were impacted by the $2.0 billion gain recognized on the MiniMed separation.").rstrip(".")
LINEQ = quote(RP["Q1 FY27"], "In fiscal year 2027, the Cardiovascular Portfolio divisions transitioned from Cardiac Rhythm & Heart Failure, Structural Heart & Aortic, and Coronary & "
                             "Peripheral Vascular to Electrophysiology Therapies")
VENT = quote(RP["Q4 FY24"], "$439 million of charges related to the February 20, 2024 decision to exit the Company's ventilator product line")
IPQ = quote(RP["Q4 FY23"], "$265 million of revenue from a one-time intellectual property (IP) agreement")
ORGANIC = "; the constant-currency growth is the release's organic growth, which also leaves out exited, sold and newly bought businesses"
EXTRA = {"Q2 FY23": f"; '{TAXQ}'", "Q4 FY23": "; from this release on the revenue table gives organic growth only, without exited, sold and newly bought businesses, used here as the "
                                              f"constant-currency growth; reported sales hold '{IPQ}'",
         "Q4 FY24": ORGANIC + f"; '{VENT}'",
         "Q1 FY27": ORGANIC + f"; a quarter of 14 weeks against 13: '{WEEK27}'; the cardiac rhythm line takes a new name with the same year-ago figure: '{LINEQ}'",
         "Q2 FY27": ORGANIC + f"; '{GAINQ}'"}
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
ST = r"CONSOLIDATED STATEMENTS? OF INCOME"
PRINTS = []
for q in REL:
    sid, acc, p = SID[q], REL[q], RP[q]
    qn, fy = int(q[1]), 2000 + int(q[5:])
    s, rs = row(p, r"Net sales", ST)
    c, rc = row(p, COST, ST)
    e, re_ = row(p, r"Diluted earnings per share", ST)
    sh, rsh = row(p, r"Diluted weighted average shares outstanding", ST)
    tot, rcomp = raw_row(p, r"TOTAL", WW)
    crdm, rcrdm = raw_row(p, r"Electrophysiology Therapies" if q in SPLIT_LINE else r"Cardiac Rhythm & Heart Failure", WW)
    assert (tot[0], tot[1]) == (s[0], s[1]), (q, tot, s)
    cb, cc = growth_row(q, tot)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid}
    day, when = pub(acc)
    released = re.search(r"(?:DUBLIN|GALWAY, Ireland)\s*[—–-]+\s*([A-Z][a-z]+\.? \d{1,2}, \d{4})", text(p)[0]).group(1)
    call = re.search(r"webcast today, [A-Z][a-z]+\.? \d+(?:th)?, at (\d(?::\d\d)? a\.m\.) E[SD]T", text(p)[0]).group(1)
    assert "before the open" in when, (q, when)
    n = f"diluted EPS as reported, charges in (the company's ${company_figure(q):.2f} also leaves out the amortization of intangible assets, which recurs)"
    r = {"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "comparable_m": cc, "crdm_m": crdm[0], "crdm_prior_m": crdm[1],
         "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": e[0], "eps_reported_prior": e[1], "dil_sh_m": sh[0]}
    if cb != s[1]:
        r["comparable_prior_m"] = cb                                         # the year-ago base of the company's growth rate
    if q in SPLIT_LINE:
        pr["line"] = "electrophysiology"                                     # the same line renamed (the ACN rule: from the first print that uses the name)
    pr.update(published=day, release_time=when, release=f"released {released} before the open (webcast {call} ET)", raw=r,
              rows=[rs, rc, rcomp, rcrdm, re_, rsh], next_print=f"{nxt(q)} print", note=n + EXTRA.get(q, "" if q in SIX else ORGANIC))
    if qn == 4:
        pt, rpt = row(p, r"Income before income taxes", ST)
        tx, rtx = row(p, TAX, ST)
        x = I6[fy][fy]                                                       # the 10-K that follows agrees with the release
        assert (s[2], c[2], pt[2], tx[2], e[2], sh[2]) == (x["sales"], x["cost"], x["pretax"], x["tax"], x["eps"], SH[fy][fy]), (q, s, x)
        pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": e[2], "revenue_usd_b": round(s[2] / 1000, 4), "diluted_shares_m": sh[2],
            "gross_margin": margin(c[2], s[2]), "pretax_margin": round(pt[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported (charges in)",
            "tax_rate": round(tx[2] / pt[2], 4), "tax_note": f"{F(fy)} provision on income before income taxes",
            "sales_growth": pct1(s[3], s[2]), "cc_growth": pct1(*CCY[fy]),
            "normalization_note": f"{F(fy)} ${e[2]:.2f} as reported in the {q} release, charges in, because the company's own figure also leaves out the amortization of "
                                  "intangible assets, which recurs", "rows": [rpt, rtx, re_]}
    PRINTS.append(pr)
ALL = BASE["prints"] + PRINTS
RECAST = {}
for i, p in enumerate(PRINTS):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=pct1(r.get("comparable_prior_m", r["rev_prior_m"]), r["comparable_m"]),
             crdm_pct=pct1(r["crdm_prior_m"], r["crdm_m"]), gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=growth(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
    o = ALL[len(BASE["prints"]) + i - 4]                         # each year-ago column is that quarter's own release
    assert o["quarter"][:2] == p["quarter"][:2] and o["fy"] == p["fy"] - 1
    for a, b in (("rev_prior_m", "rev_m"), ("cost_prior_m", "cost_m"), ("crdm_prior_m", "crdm_m"), ("eps_reported_prior", "eps_reported")):
        if r[a] != o["raw"][b]:
            RECAST[p["quarter"], a] = (o["raw"][b], r[a])
# fiscal 2024's releases move a small business out of the year-ago cardiac rhythm line; the release's own column is used. Nothing else is recast, and the
# electrophysiology line of fiscal 2027 has the cardiac rhythm line's own year-ago figures: a new name only
assert RECAST == {("Q1 FY24", "crdm_prior_m"): (1393, 1381), ("Q2 FY24", "crdm_prior_m"): (1431, 1417), ("Q3 FY24", "crdm_prior_m"): (1431, 1419),
                  ("Q4 FY24", "crdm_prior_m"): (1580, 1567)}, RECAST

# ── guides in numbers ────────────────────────────────────────────────────────────────────────────────────────────────────────
FY = lambda y: f"full year {F(y)}"
RAISE = "The company raised its {} organic revenue growth guidance to {} versus the prior range of {}."
GD = [("Q3 FY22", 2022, "$1.56 to $1.58 for Q4 FY22", "The company expects fourth quarter non-GAAP EPS in the range of $1.56 to $1.58",
       [5.5, 5.5], "The company expects fourth quarter organic revenue growth of approximately 5.5%, in line with current fourth quarter organic revenue growth Street consensus.",
       "fourth quarter of FY22"),
      ("Q4 FY22", 2023, "$5.53 to $5.65", "The company expects fiscal year 2023 non-GAAP EPS in the range of $5.53 to $5.65",
       [4, 5], "The company expects organic revenue growth in its fiscal year 2023 in the range of 4% to 5%.", FY(2023)),
      ("Q1 FY23", 2023, "$5.53 to $5.65", "The company continues to expect fiscal year 2023 diluted non-GAAP EPS in the range of $5.53 to $5.65",
       [4, 5], "The company continues to expect organic revenue growth in its fiscal year 2023 in the range of 4% to 5%.", FY(2023)),
      ("Q2 FY23", 2023, "$5.25 to $5.30", "The company now expects fiscal year 2023 diluted non-GAAP EPS in the range of $5.25 to $5.30.",
       [3.5, 4], "The company expects fiscal year 2023 second half revenue growth of 3.5% to 4.0% on an organic basis, an acceleration over the first half.", "second half of FY23"),
      ("Q3 FY23", 2023, "$5.28 to $5.30", "from the prior range of $5.25 to $5.30 to the new range of $5.28 to $5.30",
       [4.5, 5], "The company expects fourth quarter organic revenue growth of 4.5% to 5.0%, which brackets current Street consensus", "fourth quarter of FY23"),
      ("Q4 FY23", 2024, "$5.00 to $5.10", "The company is guiding to fiscal year 2024 non-GAAP EPS in the range of $5.00 to $5.10",
       [4, 4.5], "The company is guiding to fiscal year 2024 organic revenue growth in the range of 4.0% to 4.5%", FY(2024)),
      ("Q1 FY24", 2024, "$5.08 to $5.16", "from the prior range of $5.00 to $5.10 to the new range of $5.08 to $5.16",
       [4.5, 4.5], "The company increased its FY24 organic revenue growth guidance to 4.5% versus the prior range of 4.0% to 4.5%.", FY(2024)),
      ("Q2 FY24", 2024, "$5.13 to $5.19", "from the prior range of $5.08 to $5.16 to the new range of $5.13 to $5.19",
       [4.75, 4.75], "The company increased its FY24 organic revenue growth guidance to 4.75% versus the prior 4.5%.", FY(2024)),
      ("Q3 FY24", 2024, "$5.19 to $5.21", "from the prior range of $5.13 to $5.19 to the new range of $5.19 to $5.21",
       [4.75, 5], "The company increased its FY24 organic revenue growth guidance from the prior 4.75% to the new range of 4.75% to 5%.", FY(2024)),
      ("Q4 FY24", 2025, "$5.40 to $5.50", "The company is guiding to FY25 diluted non-GAAP EPS in the range of $5.40 to $5.50",
       [4, 5], "The company is guiding to FY25 organic revenue growth in the range of 4% to 5%.", FY(2025)),
      ("Q1 FY25", 2025, "$5.42 to $5.50", "The company raised its FY25 diluted non-GAAP EPS guidance to the new range of $5.42 to $5.50",
       [4.5, 5], RAISE.format("FY25", "4.5% to 5%", "4% to 5%"), FY(2025)),
      ("Q2 FY25", 2025, "$5.44 to $5.50", "The company raised its FY25 diluted non-GAAP EPS guidance to the new range of $5.44 to $5.50",
       [4.75, 5], RAISE.format("FY25", "4.75% to 5%", "4.5% to 5%"), FY(2025)),
      ("Q3 FY25", 2025, "$5.44 to $5.50", "The company continues to expect FY25 diluted non-GAAP EPS in the range of $5.44 to $5.50.",
       [4.75, 5], "The company continues to expect FY25 organic revenue growth in the range of 4.75% to 5%.", FY(2025)),
      ("Q4 FY25", 2026, "$5.50 to $5.60", "Medtronic is guiding FY26 diluted non-GAAP EPS in the range of $5.50 to $5.60.",
       [5, 5], "The company is guiding to FY26 organic revenue growth of approximately 5%.", FY(2026)),
      ("Q1 FY26", 2026, "$5.60 to $5.66", "Medtronic is raising its FY26 diluted non-GAAP EPS guidance to the new range of $5.60 to $5.66",
       [5, 5], "The company continues to expect FY26 organic revenue growth of approximately 5%.", FY(2026)),
      ("Q2 FY26", 2026, "$5.62 to $5.66", "The company raised its FY26 diluted non-GAAP EPS guidance to the new range of $5.62 to $5.66",
       [5.5, 5.5], "The company raised its FY26 organic revenue growth guidance to approximately 5.5%, an increase from the prior guidance of approximately 5.0%.", FY(2026)),
      ("Q3 FY26", 2026, "$5.62 to $5.66", "diluted non-GAAP EPS guidance of $5.62 to $5.66.",
       [5.5, 5.5], "The company reiterates its FY26 organic revenue growth of approximately 5.5%", FY(2026)),
      ("MAR", 2026, "$5.50 to $5.54", "Medtronic announced that it now expects non-GAAP earnings per share (EPS) for fiscal year 2026 to be in the range of $5.50 to $5.54, a revision from "
                                      "the Q3 earnings call EPS guidance of $5.62 to $5.66.", None, None, None),
      ("Q4 FY26", 2027, "$5.90 to $6.00", "The company is guiding to FY27 diluted non-GAAP EPS in the range of $5.90 to $6.00",
       [6.75, 7.25], "The company is guiding to FY27 organic revenue growth of 6.75% to 7.25%.", FY(2027)),
      ("Q1 FY27", 2027, "$5.94 to $6.00", "The company also raised its FY27 diluted non-GAAP EPS guidance to the new range of $5.94 to $6.00",
       [7.25, 7.75], "The company raised its FY27 organic revenue growth guidance to 7.25% to 7.75%, an increase from the prior guidance of 6.75% to 7.25%.", FY(2027)),
      ("Q2 FY27", 2027, "$5.94 to $6.00", "diluted non-GAAP EPS guidance of $5.94 to $6.00.",
       [7.25, 7.75], "The company continues to expect FY27 organic revenue growth guidance of 7.25% to 7.75%", FY(2027))]
quote(RP["Q4 FY26"], "FY27 organic revenue growth guidance includes the impact of the 53rd week as well as revenue from the Diabetes business for the full fiscal year.")
quote(RP["Q2 FY27"], "The company is maintaining these ranges while absorbing the impact of the Diabetes business separation.")
for p in RP.values():                                            # no filing gives an EPS range on the basis of the history
    assert not re.search(r"(?<!non-)(?<!non )GAAP (diluted )?(EPS|earnings per share)[^.]{0,40}(in the range of|guidance of|to be approximately)", text(p)[0]), p
guides = []
for q, fy, e, eq, r, rq, per in GD:
    p = RP[q]
    g = {"fy": fy, "published": pub_of(SID[q]), "source": SID[q], "doc": "8-K of March 24, 2026" if q == "MAR" else f"{q} release",
         "eps_guide_amort": e, "eps_quote": quote(p, eq)}                    # on a basis that also leaves out amortization: display only (the SYK 2014 rule)
    if r:
        g.update(rev_guide_cc=r, rev_quote=quote(p, rq), rev_period=per)
    guides.append(g)
assert len(guides) == len(REL) + 1

# ── dividends: the quarter's rate as declared, from the first filing read that states it ─────────────────────────────────────
dividends = []
for q, d, x, y in (("Q4 FY22", "May 25, 2022", 0.68, 2023), ("Q4 FY23", "May 24, 2023", 0.69, 2024), ("Q4 FY24", "May 22, 2024", 0.70, 2025), ("Q4 FY25", "May 20, 2025", 0.71, 2026),
                   ("Q4 FY26", "June 3, 2026", 0.72, 2027)):
    k = (f"effective {d}, the Medtronic board of directors approved an increase in Medtronic’s cash dividend for the first quarter of fiscal year {y}, raising the quarterly amount to "
         f"${x:.2f} per ordinary share")
    dividends.append({"published": pub_of(SID[q]), "source": SID[q], "quarterly": x, "quote": quote(RP[q], k), "note": f"declared for the first quarter of fiscal {y}", "fy": y})

# ── businesses sold, bought or separated: words only, each state from the first filing read that makes it public ──────────────
KC, PM, EO, DB = "kidney care business", "patient monitoring and respiratory business", "purchase of EOFlow", "diabetes business"
DV = path(REL["Q4 FY22"], "EX-99.2")
DEALS = [(KC, "Q4 FY22", "agreed", DV, "Medtronic plc (NYSE: MDT) and DaVita Inc. (NYSE: DVA) today announced the intent to form a new, independent kidney care-focused medical device "
                                       "company"),
         (PM, "PMRI", "planned", RP["PMRI"], "The Company announced its intention to pursue a separation in October 2022 and expects to complete the separation 12 to 18 months from the "
                                             "announcement date."),
         (KC, "Q4 FY23", "completed", RP["Q4 FY23"], "Completed divestiture of Renal Care Solutions business to Mozarc Medical, a joint venture with DaVita"),
         (EO, "Q4 FY23", "agreed", RP["Q4 FY23"], "Announced today definitive agreement to acquire EOFlow Co. Ltd., manufacturer of the EOPatch® device, a tubeless, wearable and fully "
                                                  "disposable insulin delivery device"),
         (EO, "EOF", "ended", RP["EOF"], "Medtronic delivered notice to EOFlow that it had exercised its right to terminate the Agreements."),
         (PM, "Q3 FY24", "ended", RP["Q3 FY24"], "Medtronic has decided to exit its ventilator product line and retain and combine the remaining PMRI businesses into one business unit called "
                                                 "Acute Care and Monitoring (ACM)."),
         (DB, "Q4 FY25", "planned", RP["Q4 FY25"], "Medtronic today announced its intent to separate its Diabetes business into a new standalone public company."),
         (DB, "MAR", "listed", RP["MAR"], "the March 9, 2026 closing of the initial public offering (IPO) of 10% of MiniMed"),
         (DB, "OFFER", "offered", RP["OFFER"], "On September 14, 2026, Medtronic plc, a public limited company organized under the laws of Ireland (“Medtronic”), commenced an offer to exchange "
                                              "(the “Exchange Offer”) up to 225,361,295 newly issued shares of common stock, par value $0.01 per share (“MiniMed Common Stock”), of MiniMed "
                                              "Group, Inc."),
         (DB, "SPLIT", "completed", RP["SPLIT"], "Medtronic has elected to exchange all of its remaining interest in MiniMed (totaling 252,813,348 shares of MiniMed common stock) in its "
                                                 "previously announced offer to exchange shares of MiniMed common stock for outstanding Medtronic ordinary shares")]
deals = []
for name, k, kind, p, qt in DEALS:
    d = {"published": pub_of(SID[k]), "source": SID[k], "deal": name, "kind": kind, "quote": quote(p, qt).rstrip(".")}
    if k == "SPLIT":
        d["business_line_after"] = AFTER
        d["groups_note"] = "with the diabetes business, separated on October 15, 2026"
    deals.append(d)
# the separation was an exchange of shares, no distribution: holders who did not tender received nothing, so the price needs no factor (no 'distributions' record)
assert "2026-10-15" not in {dt.datetime.fromtimestamp(v["date"], dt.timezone.utc).date().isoformat() for v in chart["events"]["splits"].values()}

facts = {"_doc": "Medtronic plc (NYSE: MDT, CIK 1613103), before 2015-01-27 Medtronic, Inc. (CIK 64670): dated facts for the 2008-2026 retrospective, generated by "
                 "retro/generators/mdt/gen_mdt.py, gen_mdt_2010.py, gen_mdt_2014.py, gen_mdt_2018.py and gen_mdt_2022.py from the company's own filings; every value carries its source "
                 "and the source's publication date (EDGAR acceptance time). Read by retro/build_mdt.py."}
for k, v in BASE.items():
    facts[k] = v
facts["sources"] = {**BASE["sources"], **SOURCES}
for k, v in (("history_vintages", VINT), ("prints", PRINTS), ("guides", guides), ("dividends", dividends), ("deals", deals)):
    facts[k] = BASE.get(k, []) + v
    assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
assert digest(base_of(facts)) == BASE_SHA
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
if A.check:
    same = open(OUT, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
with open(os.path.join(SP, "checklist_mdt_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{OUT}: {len(SOURCES)} new sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(guides)} guides, {len(deals)} deal states; checklist {sum(map(len, CHECK.values()))} strings")
print("one-off tests (net income, listed charges, listed gains, amortization; $M after tax):", ONEOFF)
for v in VINT:
    print(v["published"], v["fy_label"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_gross_margin"],
          v["prev_fy_pretax_margin"], v["tax_rate"], v["prev_fy_cc_growth"], sep="\n   ")
for p in PRINTS:
    print({k: p[k] for k in ("quarter", "published", "sales_pct", "cc_pct", "crdm_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "release", "note")})
