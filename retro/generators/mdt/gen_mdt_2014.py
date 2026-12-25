#!/usr/bin/env python3
"""Extend retro/facts/MDT.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_mdt_2010.py: each raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own
filing; the row or sentence goes to the verbatim checklist; every rate, margin and change is computed. Medtronic plc succeeds Medtronic, Inc.
on 2015-01-26 under another CIK, so there are two downloads (outside the repo), one folder each:

    F="--from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A 8-K12B"
    python3 retro/tools/edgar.py index 64670 <dir>/inc;    python3 retro/tools/edgar.py fetch 64670 <dir>/inc $F
    python3 retro/tools/edgar.py index 1613103 <dir>/plc;  python3 retro/tools/edgar.py fetch 1613103 <dir>/plc $F

    python3 -I retro/generators/mdt/gen_mdt_2014.py <dir> [--check]    # -> retro/facts/MDT.json, <dir>/checklist_mdt_2014.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_mdt_2014.json

The script loads the sheet on disk, drops everything published after 2013-12-31 and requires the rest to be the sheet of gen_mdt_2010.py, by
its digest. --check compares instead of writing. What the range reads and decides is in retro/README.md, "MDT 2014-2017".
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
START, CUT = "2013-12-31", "2017-12-31"
CIK = {"inc": 64670, "plc": 1613103}             # Medtronic, Inc. and, from January 2015, Medtronic plc
ROWS = {k: {r[3]: r for r in json.load(open(os.path.join(SP, k, "allrows.json")))} for k in CIK}
reg = lambda acc: "plc" if acc in ROWS["plc"] and acc[:10] != "0000064670" else "inc"       # the registrant a filing is read under
chart = retro_tool.chart("MDT")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
OUT = os.path.join(REPO, "retro", "facts", "MDT.json")
BASE_SHA = "52a79ccc9149c7549b7bb67ee6570f5c28ddb092c9cb3c8548beb2123df718b4"      # the 2008-2013 sheet of gen_mdt_2010.py, without its _doc


# ── the 2008-2013 sheet, every fact unchanged ────────────────────────────────────────────────────────────────────────────────
def base_of(sheet):
    b = copy.deepcopy(sheet)
    b.pop("_doc")
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= START}
    for k in ("splits", "listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events"):
        b[k] = [x for x in b[k] if x.get("published", "") <= START]
    return b


digest = lambda b: hashlib.sha256(json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
with open(OUT, encoding="utf-8") as fh:
    BASE = base_of(json.load(fh))
assert digest(BASE) == BASE_SHA, "the 2008-2013 facts differ from gen_mdt_2010.py's sheet"
SOURCES = {}


def path(acc, pat):
    """The converted rows of an HTML exhibit, or the plain text of an exhibit filed as text."""
    hits = glob.glob(os.path.join(SP, reg(acc), "*", acc, pat + "*.rows.txt")) or glob.glob(os.path.join(SP, reg(acc), "*", acc, pat + "*"))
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
    r = ROWS[reg(acc)][acc]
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
    SOURCES[sid] = {"published": day, "filed": when, "title": f"{'Medtronic plc' if reg(acc) == 'plc' else 'Medtronic, Inc.'} {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK[reg(acc)]}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
margin = lambda cost, s: round((s - cost) / s * 100, 2)
F = lambda y: f"FY{y % 100:02d}"
clean = lambda s: re.sub(r"\s+", " ", s)

# ── the filings, numbered by date ────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q3 FY14": "0000064670-14-000002", "Q4 FY14": "0000064670-14-000008", "Q1 FY15": "0000064670-14-000014", "Q2 FY15": "0000064670-14-000025",
       "Q3 FY15": "0000064670-15-000002", "Q4 FY15": "0001613103-15-000025", "Q1 FY16": "0001613103-15-000035", "Q2 FY16": "0001613103-15-000050",
       "Q3 FY16": "0001613103-16-000066", "Q4 FY16": "0001613103-16-000087", "Q1 FY17": "0001613103-16-000097", "Q2 FY17": "0001613103-16-000117",
       "Q3 FY17": "0001613103-17-000005", "Q4 FY17": "0001613103-17-000013", "Q1 FY18": "0001613103-17-000025", "Q2 FY18": "0001613103-17-000043"}
TK = {2014: "0000064670-14-000010", 2015: "0001613103-15-000028", 2016: "0001613103-16-000093", 2017: "0001613103-17-000018"}
CLOSE, JAN = "0001193125-15-020681", "0001613103-16-000059"      # the 8-K on the closing (Item 2.01) and the 8-K of 2016-01-11 (Item 7.01)
QS = list(REL)
ADJ = set(QS[:5])                                                # releases whose company figure keeps amortization in
IDS = {acc: f"MD{50 + i}" for i, acc in enumerate(sorted([*REL.values(), *TK.values(), CLOSE, JAN], key=lambda a: ROWS[reg(a)][a][1]))}
DIVNEW = {"Q1 FY15": 0.305, "Q1 FY16": 0.38, "Q1 FY17": 0.43, "Q1 FY18": 0.46}
RP, SID = {}, {}
for q, acc in REL.items():
    RP[q] = path(acc, "EX-99.1")
    basis = "without the listed charges" if q in ADJ else "only (the company's own figure also leaves out amortization)"
    SID[q] = src(IDS[acc], acc, f"8-K (Item 2.02): {q} earnings release, exhibit 99.1",
                 f"{q} print: net sales, cost, currency effect, cardiac rhythm revenue, diluted EPS as reported{' and ' if q in ADJ else ' '}{basis}" +
                 ("; the outlook" if q not in ("Q2 FY16", "Q2 FY17", "Q3 FY17") else "; the outlook, for revenue in words") +
                 ("; the dividend declared" if q in DIVNEW else ""))
K10 = {}
for y, acc in TK.items():
    K10[y] = path(acc, "10-K__")
    SID[y] = src(IDS[acc], acc, f"FY{y} 10-K", f"history vintage fiscal {y}")
SID["CLOSE"] = src(IDS[CLOSE], CLOSE, "8-K (Items 2.01, 3.01): completion of the acquisition of Covidien", "the new parent, Medtronic plc, and its listing")
SID["JAN"] = src(IDS[JAN], JAN, "8-K (Item 7.01): release of January 11, 2016, exhibit 99.1", "the FY16 EPS range, without amortization (display only)")
SOURCES = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
pub_of = lambda sid: SOURCES[sid]["published"]
assert reg(REL["Q3 FY15"]) == "inc" and reg(CLOSE) == "plc"

# ── diluted EPS without the listed charges: the reconciliations of the releases to Q3 FY15 ───────────────────────────────────
ITEM = [(r"Special (charges|gains|\(gains\))", "special charges and gains"), (r"Restructuring (charges|credits)", "restructuring charges and credits"),
        (r"Certain litigation", "certain litigation charges"), (r"Acquisition-related", "acquisition-related items"),
        (r"Certain tax", "certain tax adjustments"), (r"Impact of .*convertible debt", "the non-cash interest that the accounting rules add on convertible debt"),
        (r"Impact of acquisition on interest", "the interest on debt raised for Covidien")]


def recon(q, year=False):
    """([this, prior] as reported, [this, prior] without the charges, the items of this period, the rows)."""
    p, L = RP[q], text(RP[q])[1]
    items = []
    if q in ("Q3 FY14", "Q4 FY14"):                              # one table, both periods side by side
        i = [k for k, l in enumerate(L) if re.match(r"Diluted EPS, as reported", l)][-1 if year else 0]
        j = next(k for k in range(i, len(L)) if re.match(r"Non-GAAP diluted EPS", L[k]))
        head = " ".join(L[i - 6:i])
        assert re.search(r"Fiscal year" if year else r"Three months", head), (q, head)
        vals = lambda l: [num(x) for x in re.findall(r"(?<![\d.$])\(?\d+\.\d\d", l)[:2]]
        CHECK.setdefault(p, []).extend([L[i], L[j]])
        rows, a, b = L[i:j + 1], vals(L[i]), vals(L[j])
    else:                                                        # one table a period: pre-tax earnings, net earnings, diluted EPS
        assert not year
        i = next(k for k, l in enumerate(L) if re.match(r"GAAP \|", l))
        assert re.match(r"Three months ended", L[i - 2]), (q, L[i - 2])
        j = next(k for k in range(i, len(L)) if re.match(r"As adjusted \|", L[k]))
        i2 = next(k for k in range(j, len(L)) if re.match(r"GAAP \|", L[k]))
        j2 = next(k for k in range(i2, len(L)) if re.match(r"As adjusted \|", L[k]))
        CHECK.setdefault(p, []).extend([L[i], L[j], L[i2], L[j2]])
        rows, v = L[i:j + 1], lambda k: num(cells(L[k], False)[3])
        a, b = [v(i), v(i2)], [v(j), v(j2)]
    for l in rows[1:-1]:
        cs = cells(l, False)
        if len(cs) > 1 and num(cs[-1 if q not in ("Q3 FY14", "Q4 FY14") else 1]):
            items.append(cs[0])
    return a, b, items, [clean(x) for x in rows]


FY14R = recon("Q4 FY14", True)
assert FY14R[0] == [3.02, 3.37] and FY14R[1] == [3.82, 3.75], FY14R

# from the Q4 FY15 release the company's figure also leaves out amortization: the first release to do so, and each later one
AM = {}
for q in QS:
    L = text(RP[q])[1]
    in_recon = [l for l in L if re.match(r"Amortization of intangible assets", l) and len(cells(l, False)) >= 4 and
                re.search(r"\| \(?\d\.\d\d( \||$)", l)]
    assert bool(in_recon) == (q not in ADJ), (q, in_recon)
    if q not in ADJ:
        CHECK.setdefault(RP[q], []).append(in_recon[0])
        AM[q] = in_recon[0]
quote(RP["Q4 FY15"], "To exclude amortization of intangible assets.")


def company_figure(q):
    """The company's figure for the quarter, amortization out: display only."""
    x = [l for l in text(RP[q])[1] if re.match(r"Non-GAAP \| \d", l)][0]
    CHECK.setdefault(RP[q], []).append(x)
    v = [float(t) for t in re.findall(r"(?<![\d.,])\d\.\d\d(?!\d)", x)]
    assert v, (q, x)
    return v[0]


# the one-off test (method r2) on each year at reported EPS: the listed items but amortization, after tax, against net income
ONEOFF = {}
for y, q, hd in ((2015, "Q4 FY15", "April 24, 2015"), (2016, "Q4 FY16", "April 29, 2016"), (2017, "Q4 FY17", "April 28, 2017")):
    L = text(RP[q])[1]
    i = next(k for k, l in enumerate(L) if l.strip() == f"Fiscal year ended {hd}")
    j = next(k for k in range(i, len(L)) if re.match(r"Non-GAAP \|", L[k]))
    col = lambda l: [num(c) for c in cells(l, False)[1:] if "%" not in c]
    ni = {}
    for l in L[i + 2:j + 1]:
        v = col(l)
        if len(v) > 2:
            m = [k for k, x in enumerate(cells(l, False)[1:]) if re.fullmatch(r"\(?\d\.\d\d\)?|—", x.strip())]
            e = [k for k in m if re.search(r"\d\.\d\d", cells(l, False)[1:][k])][0]          # the EPS column; net income is the one before it
            ni[re.sub(r" \([a-z]\)$", "", cells(l, False)[0])] = num(cells(l, False)[1:][e - 1])
    am = ni.pop("Amortization of intangible assets")
    g, a = ni.pop("GAAP"), ni.pop("Non-GAAP")
    assert abs(g + am + sum(ni.values()) - a) <= 3, (y, g, am, ni, a)
    up, down = sum(x for x in ni.values() if x > 0), -sum(x for x in ni.values() if x < 0)
    assert up < g and down < g / 2, (y, up, down, g)
    ONEOFF[y] = (g, up, down, am)

# ── five-year tables, share counts, cash flows, business lines ───────────────────────────────────────────────────────────────


def five(y):
    out = {y - k: {} for k in range(5)}
    for key, lab in (("sales", r"Net sales"), ("cost", r"Cost of products sold"),
                     ("pretax", r"(Earnings|Income) (from continuing operations )?before (provision for )?income taxes"), ("tax", r"Provision for income taxes"),
                     ("eps", r"Diluted - Net (earnings|income|income attributable to Medtronic)")):
        v, _ = row(K10[y], lab, r"^Operating Results")
        assert len(v) == 5, (y, key, v)
        for k, x in enumerate(v):
            out[y - k][key] = x
    return out


I6 = {y: five(y) for y in TK}
SH = {}
for y in TK:
    v, _ = row(K10[y], r"Diluted weighted average shares outstanding", r"^Consolidated Statements of (Earnings|Income)$", n=3)
    assert len(v) == 3 and all(1000 < x < 1500 for x in v), (y, v)
    SH[y] = {y - k: x for k, x in enumerate(v)}
LINES = {2014: ["CARDIAC RHYTHM DISEASE MANAGEMENT", "CORONARY", "STRUCTURAL HEART", "ENDOVASCULAR", "SPINE", "NEUROMODULATION", "SURGICAL TECHNOLOGIES",
                "DIABETES GROUP"],
         2015: ["Cardiac Rhythm & Heart Failure", "Coronary & Structural Heart", "Aortic & Peripheral Vascular", "Surgical Solutions",
                "Patient Monitoring & Recovery", "Spine", "Neuromodulation", "Surgical Technologies", "Neurovascular", "DIABETES GROUP"]}
LINES[2016] = LINES[2015][:-1] + ["Diabetes Group"]
LINES[2017] = LINES[2015][:5] + ["Spine", "Brain Therapies", "Specialty Therapies", "Pain Therapies", "Diabetes Group"]
NAMES = {"CARDIAC RHYTHM DISEASE MANAGEMENT": "Cardiac Rhythm", "DIABETES GROUP": "Diabetes", "Diabetes Group": "Diabetes",
         "Cardiac Rhythm & Heart Failure": "Cardiac Rhythm"}
name = lambda s: NAMES.get(s, s.title() if s.isupper() else s)


def lines(y):
    out = []
    for s in LINES[y]:
        L = text(K10[y])[1]
        l = next(l for l in L[next(k for k, x in enumerate(L) if re.match(r"Net Sales \| Net Sales", x)):] if re.match(re.escape(s) + r"( \(1\))? \| \d", l))
        CHECK.setdefault(K10[y], []).append(l.strip())
        v = [num(c) for c in cells(l, False)[1:3]]
        out.append([name(s), round(v[0] / 1000, 4), pct1(v[1], v[0]) if v[1] else None])
    assert abs(sum(g[1] for g in out) - I6[y][y]["sales"] / 1000) < 0.0025, (y, out)
    return out


def lines_15():
    """Fiscal 2015 by division with Covidien in every quarter: the comparable year columns of the Q4 FY15 release."""
    out = []
    for s in LINES[2015][:-1] + ["Diabetes Group"]:
        v = [l for l in text(RP["Q4 FY15"])[1] if re.match(re.escape(s) + r" \| \d", l)][0]
        CHECK.setdefault(RP["Q4 FY15"], []).append(v)
        a, b = [num(x) for x in v.split(" | ")[-4:-2]]
        out.append([name(s), round(a / 1000, 4), pct1(b, a)])
    assert abs(sum(g[1] for g in out) - 28.242) < 0.0025, out
    return out


G15 = lines_15()
G15B = "FY2015 net sales by division, with Covidien in every quarter (Q4 FY15 release)"

# ── the history vintages: four 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────
WHY = {2014: "Medtronic is the global leader in medical technology - alleviating pain, restoring health, and extending life for millions of people around the world.",
       2015: "Medtronic plc, headquartered in Dublin, Ireland, is the global leader in medical technology - alleviating pain, restoring health, and extending "
             "life for millions of people around the world.",
       2016: "Medtronic plc, headquartered in Dublin, Ireland, is among the world's largest medical technology, services and solutions companies - "
             "alleviating pain, restoring health, and extending life for millions of people around the world."}
WHY[2017] = WHY[2016]
RISK = "We may experience decreasing prices for our goods and services due to pricing pressure experienced by our customers from managed care organizations and other third-party payers"
DEAL = {2014: ("the 10-K names a pending purchase", "On June 15, 2014, Medtronic entered into a Transaction Agreement (the Transaction Agreement) by and among "
               "Medtronic, Covidien public limited company, an Irish public limited company (Covidien)"),
        2015: ("the 10-K puts the year's growth down to a purchase", "The increase in net sales for fiscal year 2015 was primarily attributable to the Covidien acquisition."),
        2017: ("the 10-K names a pending sale", "In April 2017, we announced that we had entered into a definitive agreement to sell the Patient Care, Deep Vein "
               "Thrombosis, and Nutritional Insufficiency businesses")}
DIVK = {2014: ("Cash dividends declared and paid totaled 28 cents per share for each quarter of fiscal year 2014", 0.28),
        2015: ("Ordinary cash dividends declared and paid totaled 30.5 cents per share for each quarter of fiscal year 2015", 0.305),
        2016: ("Ordinary cash dividends declared and paid totaled 38.0 cents per share for each quarter of fiscal year 2016", 0.38),
        2017: ("Ordinary cash dividends declared and paid totaled 43.0 cents per share for each quarter of fiscal year 2017", 0.43)}
BUY = {2014: ("During fiscal years 2014 and 2013, we repurchased approximately 47.8 million and 31.2 million shares", "47.8"),
       2015: ("During fiscal years 2015 and 2014, we repurchased a total of 29.8 million and 47.8 million shares", "29.8"),
       2016: ("During fiscal years 2016 and 2015, we repurchased a total of 38 million and 30 million shares", "38"),
       2017: ("During fiscal years 2017 and 2016, the Company repurchased approximately 43 million and 38 million shares, respectively", "43")}
LINE = {2014: "Medical devices: cardiac rhythm, coronary, structural heart, endovascular, spinal, neurological, diabetes and surgical products",
        2015: "Medical technology: cardiac and vascular, minimally invasive, restorative and diabetes devices and supplies"}
LINE[2016] = LINE[2017] = LINE[2015]
TAIL = "Cardiac rhythm devices are the largest line of the four groups;\n  the bear needs them and the surgical, spinal and vascular lines to slow at once."
ENDS = {2014: "2014-04-25", 2015: "2015-04-24", 2016: "2016-04-29", 2017: "2017-04-28"}
quote(K10[2014], "The Company’s fiscal years 2014, 2013, and 2012 ended on April 25, 2014, April 26, 2013, and April 27, 2012, respectively")
quote(K10[2016], "The Company’s fiscal years 2016, 2015, and 2014 ended on April 29, 2016, April 24, 2015, and April 25, 2014, respectively. Fiscal year 2016 was a "
                 "53-week year, with the additional week occurring in the first quarter.")
quote(K10[2017], "ended April 28, 2017 (fiscal year 2017)")
CLIMATE = "New laws or regulations adopted in response to climate change could also increase energy costs and the costs of certain raw materials and components."
V13 = BASE["history_vintages"][-1]
assert V13["fy_label"] == "FY13" and V13["source"] == "MD47"
EPSV = {int(y): (v, V13["eps_sources"][y], V13["eps_published"][y]) for y, v in V13["eps_normalized"].items()}
FX14 = quote(K10[2014], "Foreign currency translation had an unfavorable impact of $175 million on net sales compared to the prior fiscal year.")
QOF = {2008: "Q4 FY09", 2009: "Q4 FY10", 2010: "Q4 FY11", 2011: "Q4 FY12", 2012: "Q4 FY13", 2013: "Q4 FY14", 2014: "Q4 FY14"}


def normal(fy):
    """The basis note of one vintage, in words that stop at the vintage's year."""
    parts = []
    for y in range(fy - 9, min(fy, 2014) + 1):
        q = {2005: "Q4 FY06", 2006: "Q4 FY06", 2007: "Q4 FY08"}.get(y) or QOF[y]
        rep = f" (${I6[fy][y]['eps']:.2f} as reported in the FY{fy} 10-K)" if y > fy - 5 else ""
        parts.append(f"{F(y)} ${EPSV[y][0]:.2f} the {q} release{rep}")
    t = ("diluted EPS at the company's figure without the charges and gains each filing lists (special, restructuring, certain litigation, acquisition-related "
         "and in-process research and development items) and without the non-cash interest that the standard adopted in fiscal 2010 adds on convertible debt: "
         + "; ".join(parts))
    if fy >= 2015:
        t += "; " + ", ".join(f"{F(y)} ${EPSV[y][0]:.2f}" for y in range(2015, fy + 1)) + " as reported, charges in, because from the Q4 FY15 release on the " \
             "company's own figure also leaves out the amortization of intangible assets, which recurs (a seam between FY14 and FY15, as published)"
    return t


# Q4 releases' comparable operations, the base of the constant-currency growth of fiscal 2015 to 2017
CCY = {}
for y, q in ((2015, "Q4 FY15"), (2016, "Q4 FY16"), (2017, "Q4 FY17")):
    v, r = row(RP[q], r"TOTAL", r"^WORLD ?WIDE REVENUE", n=9)
    if y < 2017:                                                     # year: reported, prior, growth, comparable, comparable prior, currency, growth
        cur, cb, fx, g = v[10], v[11], v[12], v[13]
        cc = cur - fx
    else:                                                            # year: reported, prior, growth, currency, adjusted, growth
        cur, cb, cc, g = v[6], v[7], v[10], v[11]
    assert abs((cc / cb - 1) * 100 - g) < 0.51, (y, v)
    CCY[y] = (cb, cc, cur)
assert CCY[2016][1] == 28833 + 1502 and CCY[2015][2] == 28242

VINT = []
REV = {int(y): (v, {2005: "MD12", 2006: "MD31", 2007: "MD36", 2008: "MD41"}.get(int(y), "MD47")) for y, v in V13["revenue_usd_b"].items()}
SHARES = {int(y): (v, V13["shares_published"][y], {2005: "MD10", 2006: "MD11", 2007: "MD12", 2008: "MD31", 2009: "MD36", 2010: "MD41"}.get(int(y), "MD47"))
          for y, v in V13["diluted_shares_m"].items()}
assert all(BASE["sources"][s]["published"] == p for y, (_, p, s) in SHARES.items() if y > 2004), SHARES
OLDREP = {int(y): v for y, v in V13["eps_reported"].items()}
OLDEND = {**{int(y): v for y, v in V13["fiscal_year_ends"].items()}, **ENDS}
for fy in TK:
    s, yrs, p = SID[fy], range(fy - 9, fy + 1), K10[fy]
    if fy == 2014:
        EPSV[2014] = (FY14R[1][0], SID["Q4 FY14"], pub_of(SID["Q4 FY14"]))
        EPSV[2013] = (FY14R[1][1], SID["Q4 FY14"], pub_of(SID["Q4 FY14"]))
    else:
        for y in range(2015, fy + 1):                               # as reported, from the latest 10-K
            EPSV[y] = (I6[fy][y]["eps"], s, pub_of(s))
    for y in I6[fy]:
        REV[y], OLDREP[y] = (round(I6[fy][y]["sales"] / 1000, 4), s), I6[fy][y]["eps"]
    for y, x in SH[fy].items():
        SHARES[y] = (x, pub_of(s), s)
    cur, prev = I6[fy][fy], I6[fy][fy - 1]
    for k in (WHY[fy], RISK):
        quote(p, k)
    dq, bq = quote(p, DIVK[fy][0]), quote(p, BUY[fy][0])
    t = text(p)[0].lower()
    assert "cyclical" not in t and not re.search(r"\bcloud|e-commerce|ecommerce|electronic commerce|online retail|streaming|cable television|fossil|greenhouse", t), fy
    assert t.count("climate change") == (fy >= 2015), fy
    quote(p, ("Common stock, par value $0.10 per share" if fy == 2014 else "Ordinary shares, par value $0.0001 per share") + " | New York Stock Exchange, Inc.")
    ocf, _ = row(p, r"Net cash provided by operating activities")
    cap, _ = row(p, r"Additions to property, plant, and equipment", r"^Net cash provided by operating activities")
    ocf, cap = ocf[0], -cap[0]
    assert ocf > 3000 and 300 < cap < 1500, (fy, ocf, cap)
    ids = {EPSV[y][1] for y in yrs} | {REV[y][1] for y in yrs} | {SHARES[y][2] for y in yrs} | {s} | ({SID[{2015: "Q4 FY15", 2016: "Q4 FY16", 2017: "Q4 FY17"}[fy]]} if fy > 2014 else set())
    reads = {"ECOMMERCE": "nor electronic commerce", "STREAMING": "nor streaming",
             "ENERGY_TRANSITION": "and has climate change only in a risk factor on costs: '" + CLIMATE.rstrip(".") + "'"}
    v = {
        "fy_label": F(fy), "published": pub_of(s), "source": s, "sources": sorted(ids, key=lambda x: int(x[2:])),
        "company": "Medtronic, Inc." if fy == 2014 else "Medtronic plc", "exchange": "NYSE", "business_line": LINE[fy],
        "eps_normalized": {str(y): EPSV[y][0] for y in yrs}, "eps_reported": {str(y): OLDREP[y] for y in yrs},
        "eps_published": {str(y): EPSV[y][2] for y in yrs}, "eps_sources": {str(y): EPSV[y][1] for y in yrs},
        "revenue_usd_b": {str(y): REV[y][0] for y in yrs},
        "diluted_shares_m": {str(y): SHARES[y][0] for y in yrs}, "shares_published": {str(y): SHARES[y][1] for y in yrs},
        "fiscal_year_ends": {str(y): OLDEND[y] for y in yrs}, "normalization": normal(fy),
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of products sold, on net sales, as reported ({s})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4), "tax_note": f"{F(fy)} provision on income before income taxes ({s})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]),
        "prev_fy_cc_growth": pct1(prev["sales"], cur["sales"] + 175) if fy == 2014 else pct1(*CCY[fy][:2]),
        "prev_fy_cc_note": f"{F(fy)} net sales less the currency effect the 10-K states: '{FX14}'" if fy == 2014 else
                           f"{F(fy)} constant-currency growth of the comparable revenue line of the Q4 {F(fy)} release" + (", Covidien in both years" if fy < 2017 else ""),
        "dividend_annual": round(DIVK[fy][1] * 4, 4), "dividend_note": f"four times the quarterly rate of fiscal {fy}: '{dq}' ({s})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": f"{BUY[fy][1]} million shares repurchased in fiscal {fy}", "groups": G15 if fy == 2015 else lines(fy),
        "groups_basis": G15B if fy == 2015 else f"FY{fy} net sales by {'business' if fy == 2014 else 'division'}",
        "why": f"'{WHY[fy]}' ({s}); " + (f"{DEAL[fy][0]}: '{quote(p, DEAL[fy][1]).rstrip('.')}'; " if fy in DEAL else "") +
               f"the risk factors name pricing: '{RISK}'; the word cyclical does not occur in the FY{fy} 10-K.",
        "cloud_note": f"the FY{fy} 10-K does not name cloud computing",
        "theme_notes": {k: x for k, x in reads.items() if k == "ECOMMERCE" or fy >= 2015},
        "pe_window_start": None}
    if fy >= 2015:
        quote(p, CLIMATE)
        v["key_tail"] = TAIL
        v["one_off_test"] = dict(zip(("net_income_m", "listed_charges_m", "listed_gains_m", "amortization_m"), ONEOFF[fy]))
    VINT.append(v)

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────


def note(items, rep):
    names = list(dict.fromkeys(next(n for pat, n in ITEM if re.match(pat, x)) for x in items))
    t = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    return f"non-GAAP diluted EPS, without {t} (${rep:.2f} as reported)"


WEEK16 = quote(RP["Q1 FY16"], "the company estimates that it benefitted first quarter comparable, constant currency revenue growth by approximately 6 percentage points")
WEEK17 = quote(RP["Q1 FY17"], "the company estimates that it resulted in an approximate $450 million benefit to revenue")
MARIA = quote(RP["Q2 FY18"], "with the decline driven by the company’s divestiture of its Patient Care, Deep Vein Thrombosis (Compression), and Nutritional Insufficiency "
                             "businesses to Cardinal Health that occurred at the beginning of the quarter")
COMP = "; constant-currency growth counts Covidien in both periods, and growth as reported does not"
EXTRA = {"Q4 FY15": "; the first quarter with Covidien, a net loss of $1 million" + COMP, "Q2 FY16": COMP, "Q3 FY16": COMP,
         "Q1 FY16": COMP + "; a quarter with an extra selling week, on which '" + WEEK16 + "'",
         "Q4 FY16": "; no growth rate against a year-ago $0.00",
         "Q1 FY17": "; against a quarter with an extra selling week, on which '" + WEEK17 + "'",
         "Q2 FY18": "; net sales fell '" + MARIA + "'; constant-currency growth leaves those businesses out of the year-ago quarter, and this EPS holds the gain on their sale"}
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
PRINTS = []
for q in REL:
    sid, acc, p = SID[q], REL[q], RP[q]
    qn, fy = int(q[1]), 2000 + int(q[5:])
    ST = r"CONSOLIDATED STATEMENTS? OF (EARNINGS|INCOME)"
    s, rs = row(p, r"Net sales", ST)
    c, rc = row(p, r"Cost of products sold", ST)
    e, re_ = row(p, r"Diluted earnings per share", ST)
    sh, rsh = row(p, r"Diluted weighted average shares outstanding", ST)
    if q in ("Q3 FY14", "Q4 FY14"):
        comp, rcomp = row(p, r"COMPARABLE OPERATIONS \(1\)", r"^REPORTED REVENUE|WORLD ?WIDE REVENUE")
        crdm, rcrdm = row(p, r"CARDIAC RHYTHM DISEASE MANAGEMENT", r"^REPORTED REVENUE|WORLD ?WIDE REVENUE")
        assert len(comp) == len(crdm) == 10 and comp[qn - 1] == s[1], (q, comp, crdm)
        cc, cb, cr = comp[4 + qn], comp[qn - 1], (crdm[4 + qn], crdm[qn - 1])
        g = [l for l in text(p)[1] if re.match(r"Total \|", l)][0]
        CHECK.setdefault(p, []).append(g)
        assert cc - s[0] == -num(re.findall(r"\(\d+\)", g)[0]), (q, g)
    elif q in ADJ:
        tot, rcomp = row(p, r"TOTAL", r"WORLD ?WIDE REVENUE", n=13)
        crdm, rcrdm = row(p, r"CARDIAC RHYTHM & HEART FAILURE", r"WORLD ?WIDE REVENUE", n=13)
        assert len(tot) == 13 and (tot[4 + qn], tot[qn - 1]) == (s[0], s[1]), (q, tot, s)
        cc, cb, cr = s[0] - tot[11], s[1], (crdm[4 + qn], crdm[qn - 1])
        assert abs((cc / cb - 1) * 100 - tot[12]) < 0.51, (q, tot)
    else:
        _, rcomp = row(p, r"TOTAL", r"WORLD ?WIDE REVENUE", n=6)
        tot = [num(x) for x in rcomp.split(" | ")[1:] if x != ")%"]     # not cells(): a currency effect of "(7)" is no footnote mark
        crdm, rcrdm = row(p, r"Cardiac Rhythm & Heart Failure", r"WORLD ?WIDE REVENUE", n=5)
        assert (tot[0], tot[1]) == (s[0], s[1]), (q, tot, s)
        cr = (crdm[0], crdm[1])
        if q in ("Q3 FY17", "Q4 FY17", "Q1 FY18"):
            cb, cc, g = tot[1], tot[4], tot[5]
            assert cc == tot[0] - tot[3], (q, tot)
        elif q == "Q2 FY18":
            cb, cc, g = tot[5], tot[4], tot[6]
            assert cc == tot[0] - tot[3] and cb == 6782, (q, tot)
        else:
            assert len(tot) >= 7, (q, tot, rcomp)
            cb, cc, g = tot[4], tot[3] - tot[5], tot[6]
            assert tot[3] == tot[0], (q, tot)
        assert abs((cc / cb - 1) * 100 - g) < 0.51, (q, tot)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid}
    day, when = pub(acc)
    released = re.search(r"(?:MINNEAPOLIS|DUBLIN)\s*[—–-]+\s*([A-Z][a-z]+\.? \d{1,2}, \d{4})", text(p)[0]).group(1)
    call = re.search(r"webcast today, [A-Z][a-z]+\.? \d+, at (\d(?::\d\d)? a\.m\.) E[SD]T", text(p)[0]).group(1)
    assert "before the open" in when, (q, when)
    if q in ADJ:
        rep, adj, items, rr = recon(q)
        assert rep == e[:2], (q, rep, e)
        n, last = note(items, rep[0]), rr[-1]
    else:
        rep, adj, last = e[:2], e[:2], re_
        n = f"diluted EPS as reported, charges in (the company's ${company_figure(q):.2f} also leaves out the amortization of intangible assets, which recurs)"
    r = {"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "comparable_m": cc, "crdm_m": cr[0], "crdm_prior_m": cr[1],
         "eps_q": adj[0], "eps_q_prior": adj[1], "eps_reported": rep[0], "eps_reported_prior": rep[1], "dil_sh_m": sh[0]}
    if cb != s[1]:
        r["comparable_prior_m"] = cb                                  # the year-ago base of the company's constant-currency growth
    pr.update(published=day, release_time=when, release=f"released {released} before the open (webcast {call} ET)", raw=r,
              rows=[rs, rc, rcomp, rcrdm, last, rsh], next_print=f"{nxt(q)} print", note=n + EXTRA.get(q, ""))
    if qn == 4:
        pt, rpt = row(p, r"(Earnings|Income) (from operations )?before (provision for )?income taxes", ST)
        tx, rtx = row(p, r"Provision for income taxes", ST)
        x = I6[fy][fy]                                                 # the 10-K that follows agrees with the release
        assert (s[2], c[2], pt[2], tx[2], e[2], sh[2]) == (x["sales"], x["cost"], x["pretax"], x["tax"], x["eps"], SH[fy][fy]), (q, s, x)
        ev = FY14R[1][0] if fy == 2014 else e[2]
        nn = (f"{F(fy)} the {q} release's non-GAAP diluted EPS ${ev:.2f}, without the charges and gains it lists (${e[2]:.2f} as reported)" if fy == 2014 else
              f"{F(fy)} ${ev:.2f} as reported in the {q} release, charges in, because the company's own figure also leaves out the amortization of intangible assets, which recurs" +
              (" (a seam between FY14 and FY15, as published)" if fy == 2015 else ""))
        pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": ev, "revenue_usd_b": round(s[2] / 1000, 4), "diluted_shares_m": sh[2],
            "gross_margin": margin(c[2], s[2]), "pretax_margin": round(pt[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported (charges in)",
            "tax_rate": round(tx[2] / pt[2], 4), "tax_note": f"{F(fy)} provision on income before income taxes",
            "sales_growth": pct1(s[3], s[2]), "cc_growth": pct1(comp[4], comp[9]) if fy == 2014 else pct1(*CCY[fy][:2]),
            "normalization_note": nn, "rows": [rpt, rtx] + (FY14R[3] if fy == 2014 else [re_])}
        if fy == 2015:                                                 # the outlook's base holds Covidien, which the last 10-K's businesses do not
            pr["fy_actual"].update(groups=G15, groups_basis=G15B)
    PRINTS.append(pr)
ALL = BASE["prints"] + PRINTS
for i, p in enumerate(PRINTS):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=pct1(r.get("comparable_prior_m", r["rev_prior_m"]), r["comparable_m"]),
             crdm_pct=pct1(r["crdm_prior_m"], r["crdm_m"]), gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=pct1(r["eps_q_prior"], r["eps_q"]) if r["eps_q_prior"] > 0 else None, diluted_shares_m=r["dil_sh_m"])
    o = ALL[len(BASE["prints"]) + i - 4]                         # each year-ago column is that quarter's own release
    assert o["quarter"][:2] == p["quarter"][:2] and o["fy"] == p["fy"] - 1
    for a, b in (("rev_prior_m", "rev_m"), ("cost_prior_m", "cost_m"), ("crdm_prior_m", "crdm_m"), ("eps_reported_prior", "eps_reported")):
        assert r[a] == o["raw"][b], (p["quarter"], a, r[a], o["raw"][b])
    assert p["quarter"] not in ADJ or r["eps_q_prior"] == o["raw"]["eps_q"]
assert [p["quarter"] for p in PRINTS if p["eps_pct"] is None] == ["Q4 FY16"]

# ── guides in numbers ────────────────────────────────────────────────────────────────────────────────────────────────────────
PLAIN = "diluted EPS without unusual charges or gains"
NOCOV = "diluted EPS without unusual charges or gains, given without Covidien"
B0 = "and any unusual charges or gains that might occur during the fiscal year"
B1 = "Earnings per share guidance excludes any unusual charges or gains that might occur during the fiscal year"
B2 = "as well as any unusual charges or gains that might occur during the fiscal year"
COV = "Furthermore, the revenue outlook and earnings per share guidance does not contemplate the expected closing of the Covidien transaction."
FY = lambda y: f"full year {F(y)}"
CB15 = (round(CCY[2015][2] / 1000, 4), "fiscal 2015 net sales with Covidien in every quarter, the base of that outlook (Q4 FY15 release)")
GD = [("Q3 FY14", 2014, [3.81, 3.83], "The company now expects fiscal year 2014 diluted EPS in the range of $3.81 to $3.83", PLAIN, B0,
       [3, 4], "the company continues to expect revenue growth in the range of 3 to 4 percent on a constant currency basis, both for the full fiscal year and Q4.", FY(2014)),
      ("Q4 FY14", 2015, [4.00, 4.10], "and diluted EPS in the range of $4.00 to $4.10", PLAIN, B1,
       [3, 5], "In fiscal year 2015, the company expects full-year revenue growth in the range of 3 to 5 percent on a constant currency basis", FY(2015)),
      ("Q1 FY15", 2015, [4.00, 4.10], "and diluted non-GAAP EPS in the range of $4.00 to $4.10", NOCOV, B0,
       [3, 5], "the company continues to expect full-year revenue growth in the range of 3 to 5 percent on a constant currency basis", FY(2015)),
      ("Q2 FY15", 2015, [4.00, 4.10], "the company continues to expect diluted non-GAAP EPS in the range of $4.00 to $4.10", NOCOV, B2,
       [4, 5], "In fiscal year 2015, the company now expects revenue growth in the range of 4 to 5 percent on a constant currency basis", FY(2015)),
      ("Q3 FY15", 2015, None, None, None, None,
       [4, 6], "In the fourth quarter of fiscal year 2015, the company expects constant currency revenue growth in the range of 4 to 6 percent on a combined pro forma basis.",
       "fourth quarter of FY15, Medtronic and Covidien combined"),
      ("Q4 FY15", 2016, "$4.30 to $4.40", "The company also expects diluted cash EPS in the range of $4.30 to $4.40", None, None,
       [4, 6], "In fiscal year 2016, the company expects full-year underlying operational revenue growth in the range of 4 to 6 percent", FY(2016)),
      ("Q1 FY16", 2016, "$4.30 to $4.40", "The company also expects diluted non-GAAP EPS in the range of $4.30 to $4.40", None, None,
       [4, 6], "the company continues to expect full-year revenue growth in the range of 4 to 6 percent on a comparable, constant currency basis", FY(2016)),
      ("Q2 FY16", 2016, "$4.33 to $4.40", "the company now expects fiscal year 2016 diluted non-GAAP EPS in the range of $4.33 to $4.40", None, None, None, None, None),
      ("JAN", 2016, "$4.36 to $4.40", "Medtronic now expects fiscal year 2016 diluted non-GAAP EPS in the range of $4.36 to $4.40", None, None, None, None, None),
      ("Q3 FY16", 2016, "$4.36 to $4.40", "The company expects fiscal year 2016 diluted non-GAAP EPS in the range of $4.36 to $4.40", None, None,
       [5.0, 5.5], "The company expects revenue growth for the fourth quarter of fiscal year 2016 to be in the range of 5.0 to 5.5 percent on a constant currency basis",
       "fourth quarter of FY16"),
      ("Q4 FY16", 2017, "$4.60 to $4.70", "In fiscal year 2017, the company expects non-GAAP diluted EPS in the range of $4.60 to $4.70", None, None,
       [5, 6], "the company expects constant currency revenue growth to be in the upper-half of the mid-single digit range, which is in the range of 5 to 6 percent", FY(2017)),
      ("Q1 FY17", 2017, "$4.60 to $4.70", "continues to imply fiscal year 2017 diluted non-GAAP EPS in the range of $4.60 to $4.70", None, None,
       [5, 6], "the company continues to expect fiscal year 2017 revenue growth to be in the range of 5 to 6 percent on a CCCW basis", FY(2017)),
      ("Q2 FY17", 2017, "$4.55 to $4.60", "this growth guidance implies fiscal year 2017 non-GAAP diluted EPS in the range of $4.55 to $4.60", None, None, None, None, None),
      ("Q3 FY17", 2017, "$4.55 to $4.60", "this growth guidance implies fiscal year 2017 non-GAAP diluted EPS in the range of $4.55 to $4.60", None, None, None, None, None),
      ("Q4 FY17", 2018, "growth of 9 to 10 percent", "the company expects diluted non-GAAP EPS growth to be in the range of 9 to 10 percent on a constant currency basis", None, None,
       [4, 5], "In fiscal year 2018, the company expects constant currency revenue growth to be in the range of 4 to 5 percent.", FY(2018)),
      ("Q1 FY18", 2018, "growth of 9 to 10 percent", "the company expects diluted non-GAAP EPS growth to be in the range of 9 to 10 percent on a comparable, constant currency basis",
       None, None, [4, 5], "In fiscal year 2018, the company expects comparable, constant currency revenue growth to be in the range of 4 to 5 percent.", FY(2018)),
      ("Q2 FY18", 2018, "growth of 9 to 10 percent", "the company continues to expect diluted non-GAAP EPS growth to be in the range of 9 to 10 percent", None, None,
       [4, 5], "the company continues to expect comparable, constant currency revenue growth to be in the range of 4 to 5 percent.", FY(2018))]
WORDS = {"Q2 FY16": "For the second half of fiscal year 2016, the company expects to be in the upper-half of its mid-single digit revenue growth range on a comparable, constant currency basis.",
         "JAN": "the company reiterated that it expects to be in the upper-half of its mid-single digit revenue growth range",
         "Q2 FY17": "the company now expects fiscal year 2017 revenue growth to be within the mid-single digit range on a constant currency, constant weeks basis, as opposed to "
                    "the upper half of the mid-single digit range signaled previously.",
         "Q3 FY17": "The company expects revenue growth for the fourth quarter of fiscal year 2017 to be in the lower half of the mid-single digit range on a constant currency basis."}
for q in ("Q1 FY15", "Q2 FY15"):
    quote(RP[q], COV)
assert "$4.00" not in text(RP["Q3 FY15"])[0]                            # that release neither repeats nor withdraws the EPS range
RP["JAN"] = path(JAN, "EX-99.1")
guides = []
for q, fy, e, eq, en, bq, r, rq, per in GD:
    p = RP[q]
    g = {"fy": fy, "published": pub_of(SID[q]), "source": SID[q], "doc": "release of January 11, 2016" if q == "JAN" else f"{q} release"}
    if isinstance(e, list):
        g.update(eps_guide=e, eps_guide_note=en, eps_quote=quote(p, eq), eps_basis_quote=quote(p, bq))
    elif e:                                                            # on a basis that also leaves out amortization: display only (the SYK 2014 rule)
        g.update(eps_guide_amort=e, eps_quote=quote(p, eq))
    if r:
        g.update(rev_guide_cc=r, rev_quote=quote(p, rq), rev_period=per)
        if fy == 2016:
            g.update(rev_base_b=CB15[0], rev_base_note=CB15[1])
    if q in WORDS:
        g["rev_words"] = quote(p, WORDS[q])
    guides.append(g)
assert len(guides) == len(REL) + 1

# ── dividends, the new parent and its listing ────────────────────────────────────────────────────────────────────────────────
dividends = []
for q, rate in DIVNEW.items():
    v, r = row(RP[q], r"Cash dividends declared per (common|ordinary) share")
    assert v[0] == rate, (q, v)
    dividends.append({"published": pub_of(SID[q]), "source": SID[q], "quarterly": rate, "quote": r, "note": "the quarter's dividend, as printed"})
CP = path(CLOSE, "8-K__")
LQ = quote(CP, "New Medtronic’s ordinary shares were approved for listing on the New York Stock Exchange (“NYSE”) and will trade under the symbol “MDT.”")
XQ = quote(CP, "was cancelled and automatically converted into the right to receive one New Medtronic ordinary share")
company_names = [{"published": pub_of(SID["CLOSE"]), "source": SID["CLOSE"], "name": "Medtronic plc", "shares": "ordinary shares", "quote": XQ,
                  "note": "one ordinary share of the Irish parent for each common share, so no price or per-share figure is restated"}]
listings = [{"published": pub_of(SID["CLOSE"]), "exchange": "NYSE", "symbol": "MDT", "source": SID["CLOSE"], "quote": LQ}]

facts = {"_doc": "Medtronic plc (NYSE: MDT, CIK 1613103), before 2015-01-27 Medtronic, Inc. (CIK 64670): dated facts for the 2008-2017 retrospective, generated by "
                 "retro/generators/mdt/gen_mdt.py, gen_mdt_2010.py and gen_mdt_2014.py from the company's own filings; every value carries its source and the "
                 "source's publication date (EDGAR acceptance time). Read by retro/build_mdt.py."}
for k, v in BASE.items():
    facts[k] = v
facts["sources"] = {**BASE["sources"], **SOURCES}
for k, v in (("history_vintages", VINT), ("prints", PRINTS), ("guides", guides), ("dividends", dividends), ("company_names", company_names), ("listings", listings)):
    facts[k] = BASE[k] + v
    assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
assert digest(base_of(facts)) == BASE_SHA
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
if A.check:
    same = open(OUT, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
with open(os.path.join(SP, "checklist_mdt_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{OUT}: {len(SOURCES)} new sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(guides)} guides; checklist {sum(map(len, CHECK.values()))} strings")
print("one-off tests (net income, listed charges, listed gains, amortization; $M after tax):", ONEOFF)
for v in VINT:
    print(v["published"], v["fy_label"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_gross_margin"],
          v["prev_fy_pretax_margin"], v["tax_rate"], v["prev_fy_cc_growth"], sep="\n   ")
for p in PRINTS:
    print({k: p[k] for k in ("quarter", "published", "sales_pct", "cc_pct", "crdm_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "release", "note")})
