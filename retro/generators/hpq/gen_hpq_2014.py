#!/usr/bin/env python3
"""Extend retro/facts/HPQ.json to 2014-2017 from the company's own filings (edgar.py's converted documents).

Reads the committed 2008-2013 sheet (--facts-in, as gen_hpq_2010.py writes it), keeps every earlier fact unchanged (asserted at the end) and
appends this range's sources (HQ73 on), history vintages (the FY2014-FY2017 10-Ks and the 8-K of 2016-04-27, which files the FY2015 10-K's
selected data and statements again with Hewlett Packard Enterprise as discontinued operations), prints (Q1 FY14 to Q4 FY17), guides, notes,
dividend rates, the distribution of 2015-11-01, what the filings say of it (separation_updates) and the change of name. Every raw figure is
read from its own filing's labelled row (the row text is kept in the fact and written to the verbatim checklist); guided figures are read out of
the quoted sentence by pattern; every rate, margin and change is computed, never typed; every quotation is asserted word for word in its own
filing. Only filings accepted on or before 2017-12-31 are read. The downloads:

    python3 retro/tools/edgar.py index 47217 <dir>
    python3 retro/tools/edgar.py fetch 47217 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    git show 4f239feafe:retro/facts/HPQ.json > <dir>/hpq_0813.json
    python3 -I retro/generators/hpq/gen_hpq_2014.py --filings <dir> --facts-in <dir>/hpq_0813.json [--out retro/facts/HPQ.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hpq_2014.json
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2017-12-31"
CIK = 47217
with open(A.facts_in, encoding="utf-8") as fh:
    OLD = json.load(fh)
facts = copy.deepcopy(OLD)
assert (len(OLD["sources"]), len(OLD["history_vintages"]), len(OLD["prints"]), len(OLD["guides"]), len(OLD["fy_guides"]), len(OLD["notes"])) == (
    72, 8, 26, 22, 32, 28)
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HPQ")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
SOURCES = facts["sources"]


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if not h.endswith(".htm")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), None, raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?$|^[—–-]$")
FOOT = re.compile(r"\(\d\)$")          # a footnote mark glued to a figure ('$ 7,333(2)')


def cells_of(line):
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (a tuple: one after the other, and then `after`), whose other cells are numbers; returns (numbers, the row's text)."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (*(anchor if isinstance(anchor, tuple) else (anchor,)), after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        c = cells_of(lines[k])
        body = [FOOT.sub("", x).strip() for x in c[1:] if x]
        if re.fullmatch(label, c[0]) and body and all(NUMCELL.match(x) for x in body):
            vals = [num(x) for x in body]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert day <= CUT
    return day, when


def src(sid, acc, title, supports):
    assert sid not in SOURCES, sid
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pctu = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
sidn = lambda s: int(s[2:])
money = lambda x: f"${x:,.0f}M"
loss = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
usd_m = lambda x: money(x) if x >= 0 else f"$({-x:,.0f})M"

# ── sources, in the order they became public ───────────────────────────────────────────────────────────────────────────────────────
D = {}     # key -> (sid, the main document read, accession)
n = 73
E1 = "EX-99.1__*"
REL = lambda q, fy: f"Hewlett-Packard Q{q} fiscal {fy} results (8-K exhibit 99.1)"
REN = lambda q, fy: f"HP Inc. Q{q} fiscal {fy} results (8-K exhibit 99.1)"
for key, acc, pat, title, sup in [
        ("Q114", "0000047217-14-000006", E1, REL(1, 2014), "the Q1 FY14 print and the FY2014 outlook"),
        ("DIV14", "0000047217-14-000008", "8-K__*", "Hewlett-Packard 8-K of March 2014 on its dividend", "the $0.16 quarterly dividend"),
        ("DOJ", "0000047217-14-000010", E1, "Hewlett-Packard settlement with the DOJ and the SEC (8-K exhibit 99.1)", "the amount (display)"),
        ("Q214", "0000047217-14-000017", E1, REL(2, 2014), "the Q2 FY14 print and the FY2014 outlook"),
        ("Q314", "0000047217-14-000030", E1, REL(3, 2014), "the Q3 FY14 print and the FY2014 outlook"),
        ("SPLIT", "0001104659-14-070141", "8-K__*", "Hewlett-Packard 8-K on its plan to separate into two companies", "the plan; the FY2014 and FY2015 outlook"),
        ("BB14", "0001104659-14-071679", E1, "Hewlett-Packard to resume its share repurchase program (8-K exhibit 99.1)", "the resumption (display)"),
        ("Q414", "0000047217-14-000034", E1, REL(4, 2014), "the Q4 FY14 print, FY2014 and the FY2015 outlook"),
        ("K14", "0001047469-14-009977", "10-K__*", "Hewlett-Packard FY2014 10-K", "history vintage FY2014 (selected data: FY2010-FY2014); the 'why'"),
        ("Q115", "0000047217-15-000004", E1, REL(1, 2015), "the Q1 FY15 print and the FY2015 outlook"),
        ("ARU", "0001104659-15-015870", "8-K__*", "Hewlett-Packard 8-K on the agreement to acquire Aruba Networks", "the terms (display)"),
        ("DIV15", "0000047217-15-000013", "8-K__*", "Hewlett-Packard 8-K of March 2015 on its dividend", "the $0.176 quarterly dividend"),
        ("ARUC", "0001104659-15-039183", "8-K__*", "Hewlett-Packard 8-K on the completion of the Aruba acquisition", "the completion (display)"),
        ("Q215", "0000047217-15-000026", E1, REL(2, 2015), "the Q2 FY15 print and the FY2015 outlook"),
        ("H3C", "0001104659-15-041202", "8-K__*", "Hewlett-Packard 8-K on the sale of 51% of H3C", "the terms (display)"),
        ("Q315", "0000047217-15-000042", E1, REL(3, 2015), "the Q3 FY15 print and the FY2015 outlook"),
        ("SAM15", "0001193125-15-320831", E1, "Fiscal 2016 outlook for HP Inc. (8-K exhibit 99.1)", "the FY2016 outlook without the enterprise businesses"),
        ("TERMS", "0001193125-15-334592", "8-K__*", "Hewlett-Packard 8-K on the terms of the separation", "the terms: one share for each share"),
        ("DONE", "0001193125-15-368382", "8-K__*", "HP Inc. 8-K on the completion of the separation", "the completion; the new name; the business that stays"),
        ("DIV15N", "0001193125-15-374512", "8-K__*", "HP Inc. 8-K of November 2015 on its dividend", "the $0.124 quarterly dividend"),
        ("Q415", "0000047217-15-000058", "EX-99.2__*", "HP Inc. Q4 fiscal 2015 results (8-K exhibits 99.1 and 99.2)", "the Q4 FY15 print, FY2015 and the FY2016 outlook"),
        ("K15", "0001047469-15-009251", "10-K__*", "HP Inc. FY2015 10-K", "history vintage FY2015 (selected data: FY2011-FY2015); the 'why'"),
        ("Q116", "0000047217-16-000062", E1, REN(1, 2016), "the Q1 FY16 print (continuing operations) and the FY2016 outlook"),
        ("REC", "0001104659-16-114711", "EX-99.3__*", "HP Inc. FY2015 10-K items with Hewlett Packard Enterprise as discontinued operations (8-K exhibits 99.1-99.3)",
         "history vintage: FY2011-FY2015 from continuing operations"),
        ("Q216", "0000047217-16-000071", E1, REN(2, 2016), "the Q2 FY16 print and the FY2016 outlook"),
        ("PRT", "0001104659-16-128609", E1, "HP Inc. update on its printing sales model (8-K exhibits 99.1 and 99.2)", "the FY2016 outlook reaffirmed; the divestiture gain (display)"),
        ("Q316", "0000047217-16-000078", E1, REN(3, 2016), "the Q3 FY16 print and the FY2016 outlook"),
        ("SAMS", "0001104659-16-144072", E1, "HP Inc. to acquire Samsung's printer business (8-K exhibit 99.1)", "the terms (display)"),
        ("SAM16", "0001104659-16-150081", E1, "HP Inc. 8-K of October 2016: fiscal 2017 outlook, dividend and restructuring plan", "the FY2017 outlook; the $0.1327 quarterly dividend"),
        ("Q416", "0000047217-16-000086", E1, REN(4, 2016), "the Q4 FY16 print, FY2016 and the FY2017 outlook"),
        ("K16", "0000047217-16-000093", "10-K__*", "HP Inc. FY2016 10-K", "history vintage FY2016 (selected data: FY2012-FY2016); the 'why'"),
        ("Q117", "0000047217-17-000004", E1, REN(1, 2017), "the Q1 FY17 print"),
        ("Q217", "0000047217-17-000014", E1, REN(2, 2017), "the Q2 FY17 print and the FY2017 outlook"),
        ("Q317", "0000047217-17-000026", E1, REN(3, 2017), "the Q3 FY17 print and the FY2017 outlook"),
        ("SAM17", "0000047217-17-000034", E1, "HP Inc. 8-K of October 2017: fiscal 2018 outlook and dividend", "the FY2018 outlook; the $0.1393 quarterly dividend"),
        ("SAMC", "0000047217-17-000037", E1, "HP Inc. completes the acquisition of Samsung's printer business (8-K exhibit 99.1)", "the completion (display)"),
        ("Q417", "0000047217-17-000040", E1, REN(4, 2017), "the Q4 FY17 print, FY2017 and the FY2018 outlook"),
        ("K17", "0000047217-17-000043", "10-K__*", "HP Inc. FY2017 10-K", "history vintage FY2017 (selected data: FY2013-FY2017); the 'why'")]:
    D[key] = (src(f"HQ{n}", acc, title, sup), path(acc, pat), acc)
    n += 1
_d = [SOURCES[D[k][0]]["published"] for k in D]
assert _d == sorted(_d), "sources out of order"
sidday = lambda key: SOURCES[D[key][0]]["published"]
P8 = lambda key: path(D[key][2], "8-K__*")
SEP_EX = "2015-11-02"                      # the first regular-way day without Hewlett Packard Enterprise

# ── dividends: the quarterly rate, from the first filing that states it (the INTC rule) ─────────────────────────────────────────────
DV = []
for key, rate, w in [
        ("DIV14", 0.16, "which will result in a dividend of $0.16 per share."),
        ("DIV15", 0.176, "which will result in a dividend of $0.176 per share."),
        ("DIV15N", 0.124, "declared a regular cash dividend of $0.124 per share on the company’s common stock."),
        ("SAM16", 0.1327, "which would result in a quarterly dividend of $0.1327 per share."),
        ("SAM17", 0.1393, "which would result in a quarterly dividend of $0.1393 per share.")]:
    doc = f"8-K of {SOURCES[D[key][0]]['filed'][9:19]}"
    assert float(re.search(r"\$(0\.\d+)", w)[1]) == rate
    DV.append({"published": sidday(key), "source": D[key][0], "quarterly": rate, "doc": doc, "note": f"4 x ${rate:g}: '{quote(P8(key), w)}' ({doc})"})

# ── the distribution of Hewlett Packard Enterprise, what the filings say of it, and the name ─────────────────────────────────────────
split = next(v for v in chart["events"]["splits"].values() if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() == SEP_EX)
TERMS = quote(P8("TERMS"), "Each HP Co. stockholder will receive one share of Hewlett Packard Enterprise common stock for every share of HP Co. common stock held as "
              "of the close of business on the Record Date.")
DIST = [{"published": sidday("TERMS"), "effective": SEP_EX, "source": D["TERMS"][0], "yahoo_factor": [split["numerator"], split["denominator"]],
         "text": TERMS, "note": "Yahoo books the distribution as a split; it is none: the factor is undone for the days before it, so every price stays as traded"}]
assert DIST[0]["yahoo_factor"] == [2202.0, 1000.0]
SEPU = []
for key, stage, t in [
        ("SPLIT", "planned", "announced plans to separate into two new publicly traded companies: one comprising HP’s enterprise technology infrastructure, software "
         "and services businesses, which will do business as Hewlett-Packard Enterprise, and one that will comprise HP’s printing and personal systems businesses, "
         "which will do business as HP Inc. and retain the current logo."),
        ("TERMS", "approved", TERMS),
        ("DONE", "completed", "HP Inc. completed the previously announced separation of its enterprise technology infrastructure, software, services and financing "
         "businesses from its personal systems and printing businesses (the “Separation”), which was accomplished by the distribution of the outstanding common stock "
         "of Hewlett Packard Enterprise to HP Inc. stockholders")]:
    SEPU.append({"published": sidday(key), "source": D[key][0], "stage": stage, "text": f"the separation, {stage}: '{quote(P8(key), t)}' (8-K accepted "
                 f"{SOURCES[D[key][0]]['filed'][9:19]})"})
SEPU[-1]["business_line"] = "personal systems and printing"
NAMES = [{"published": sidday("DONE"), "source": D["DONE"][0], "name": "HP Inc.", "text": quote(P8("DONE"), "HP Inc. (formerly Hewlett-Packard Company)")}]

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
NUM5 = r" \| [\d,()]+ \| [\d,()]+ \| [\d,()]+ \| [\d,()]+ \| [\d,()]+$"
SELA = r"^Net revenue" + NUM5
STMT = (r"(?i)^Consolidated Statements of Earnings$", r"^(Total net revenue|Net revenue) \| [\d,]+ \| [\d,]+ \| [\d,]+$")
CONT = r"Continuing operations"
WPS = r"(?i)^Weighted[- ]average shares used to compute net earnings"
COMPQ = "are characterized by strong competition among major corporations with long-established positions and a large number of new and rapidly growing firms."
OWN = "the combination of our expertise in infrastructure management with skilled global resources"
SEGS7 = ("Personal Systems", "Printing", "Enterprise Group", "Enterprise Services", "Software", "HP Financial Services", "Corporate Investments")
SEGS3 = ("Personal Systems", "Printing", "Corporate Investments")
CLOUD14 = "the development of cloud-based solutions has reduced demand for some of our existing hardware products."
TENK_OF = {"HQ10": "FY2007 10-K", "HQ26": "FY2008 10-K", "HQ33": "FY2009 10-K", "HQ47": "FY2010 10-K", "HQ56": "FY2011 10-K", "HQ64": "FY2012 10-K",
           "HQ72": "FY2013 10-K", D["K14"][0]: "FY2014 10-K", D["K15"][0]: "FY2015 10-K", D["REC"][0]: "8-K of 2016-04-27", D["K16"][0]: "FY2016 10-K",
           D["K17"][0]: "FY2017 10-K"}
assert {OLD["sources"][k]["title"].split()[-2] for k in ("HQ33", "HQ72")} == {"FY2009", "FY2013"}
# key, fiscal year, continuing operations only, the document with the selected data, the statements, the wording and the segments
VDOC = {"K14": (2014, False, D["K14"][1], D["K14"][1], D["K14"][1]), "K15": (2015, False, D["K15"][1], D["K15"][1], D["K15"][1]),
        "REC": (2015, True, path(D["REC"][2], "EX-99.1__*"), D["REC"][1], path(D["REC"][2], "EX-99.2__*")),
        "K16": (2016, True, D["K16"][1], D["K16"][1], D["K16"][1]), "K17": (2017, True, D["K17"][1], D["K17"][1], D["K17"][1])}


def years5(p, fy, cont):
    """The five-year table: net revenue and diluted EPS (from continuing operations once the table splits it) of fy-4 .. fy."""
    rev, a = row(p, r"Net revenue", SELA, n=5)
    eps, b = row(p, CONT, SELA, r"^Diluted$", n=5) if cont else row(p, r"Diluted", SELA, n=5)
    return {fy - i: dict(rev_m=rev[i], eps=eps[i], rows=[a, b]) for i in range(5)}


def statements(p, fy, cont):
    """The three-year statement of earnings: revenue, cost of sales, operating and pre-tax earnings, tax, earnings and diluted shares."""
    one = lambda r, after=None: row(p, r, STMT, after, n=3)
    e = r"(?i)earnings( \(loss\))? from "
    lab = (dict(rev=[r"Net revenue"], cos=[r"Cost of revenue"], oi=[e + r"continuing operations( before interest and taxes)?"],
                pti=[e + r"continuing operations before taxes"], tax=[r"(?i).*(provision for|benefit from).* taxes"], ni=[r"(?i)(net )?earnings from continuing operations"])
           if cont else
           dict(rev=[r"Total net revenue"], cos=[r"Cost of products", r"Cost of services", r"Financing interest"], oi=[e + "operations"],
                pti=[r"(?i)earnings( \(loss\))? before taxes"], tax=[r"Provision for taxes"], ni=[r"Net earnings( \(loss\))?"]))
    v, rows = {}, {}
    for k, rs in lab.items():
        got = [one(r, r"before taxes \|" if k == "ni" else None) for r in rs]
        v[k], rows[k] = [sum(c) for c in zip(*(g[0] for g in got))], [g[1] for g in got]
    v["sh"], ln = one(r"Diluted", WPS)
    rows["sh"] = [ln]
    v["tax"] = [a - b for a, b in zip(v["pti"], v["ni"])]      # the line's sign varies between filings: pre-tax less net earnings (a charge is positive)
    assert [abs(x) for x in v["tax"]] == [abs(x) for x in row(p, lab["tax"][0], STMT, n=3)[0]], fy
    return {fy - i: {k: x[i] for k, x in v.items()} | {"rows": rows} for i in range(3)}


SEL, ST = {}, {}
for key, (y, cont, p5, ps, _) in VDOC.items():
    SEL[key], ST[key] = years5(p5, y, cont), statements(ps, y, cont)
    for z, d in ST[key].items():
        assert d["rev"] == SEL[key][z]["rev_m"] and abs(d["ni"] / d["sh"] - SEL[key][z]["eps"]) < 0.0051, (key, z)
assert all(SEL["K16"][y][k] == SEL["REC"][y][k] for y in range(2012, 2016) for k in ("rev_m", "eps"))       # the recast repeated by the next two 10-Ks
assert all(SEL["K17"][y][k] == SEL["K16"][y][k] for y in range(2013, 2017) for k in ("rev_m", "eps"))
assert SEL["K14"][2012]["eps"] == SEL["K15"][2012]["eps"] == -6.41 and SEL["REC"][2012]["eps"] == 0.90
NEWV = []


def one_off(key, fy, own_ni):
    """A year's charges net of taxes as the selected data list them (amortization of purchased intangible assets included)."""
    p, top = VDOC[key][2], VDOC[key][0]
    i = top - fy
    (v, a), (pre, b), (am, c) = (row(p, r, SELA, n=5) for r in (r"Total charges, net of taxes", r"Total charges before taxes", r"Amortization of intangible assets"))
    return {"net_earnings_m": own_ni, "charges_net_of_tax_m": v[i], "charges_before_taxes_m": pre[i], "amortization_before_taxes_m": am[i], "rows": [a, b, c]}


def segments(p, fy, cont):
    names = SEGS3 if cont else SEGS7
    lines, groups, rows = text(p)[2], [], []
    i = next(k for k in range(len(lines)) if re.match(r"Total segment net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$", lines[k]))
    for name in names:
        ln = next((x for x in lines[i - 45:i] if re.match(re.escape(name) + r"(\(\d\))? \| [\d,]+ \| [\d,]+ \| [\d,]+$", x)), None)
        if ln is None:                       # a segment with one line of its own is printed under its name without the first column
            raise AssertionError((p, name))
        c = cells_of(ln)
        CHECK.setdefault(p, []).append(ln)
        rows.append(ln)
        groups.append([name, round(num(c[1]) / 1000, 4), r1(pctu(num(c[2]), num(c[1])))])
    tot, _ = row(p, r"Total segment net revenue", re.escape(rows[0]), n=3)
    eli, _ = row(p, r"Eliminations? of inter-?segment net revenue and other|(Intersegment net|Net) revenue eliminations and other", re.escape(rows[0]), n=3)
    return groups, rows, tot[0], eli[0]


def vintage(key):
    fy, cont, p5, ps, pw = VDOC[key]
    sid = D[key][0]
    FY, prevv, doc = f"FY{fy % 100:02d}", (NEWV or OLD["history_vintages"])[-1], TENK_OF[sid]
    years = list(range(fy - 9, fy + 1))
    sel, st = SEL[key], ST[key]
    excluded = {} if cont else dict(prevv["eps_excluded"])
    g = {k: {} for k in ("eps", "epss", "rev", "revs", "sh", "shs", "rows")}
    for y in years:            # the latest filing by this vintage's date that reports the year; an older year keeps its earlier source
        s = str(y)
        if y in sel:
            g["rev"][s], g["revs"][s] = round(sel[y]["rev_m"] / 1000, 6), sid
            if s not in excluded:
                g["eps"][s], g["epss"][s] = sel[y]["eps"], sid
        else:
            g["rev"][s], g["revs"][s] = prevv["revenue_usd_b"][s], prevv["revenue_sources"][s]
            g["eps"][s], g["epss"][s] = prevv["eps_normalized"][s], prevv["eps_sources"][s]
        g["sh"][s], g["shs"][s] = (st[y]["sh"], sid) if y in st else (prevv["diluted_shares_m"][s], prevv["shares_sources"][s])
        old = prevv["eps_rows"].get(s, [])
        g["rows"][s] = (sel[y]["rows"] if y in sel else old[:2]) + (st[y]["rows"]["sh"] if y in st else old[2:])
        if y != fy and s in prevv["eps_normalized"] and (key != "REC" or y < 2011):       # only the recast restates an earlier year
            assert (g["eps"][s], g["rev"][s], g["sh"][s]) == (prevv["eps_normalized"][s], prevv["revenue_usd_b"][s], prevv["diluted_shares_m"][s]), (key, y)
    t = text(pw)[0]
    where = pw if key != "REC" else D["K15"][1]                       # the 8-K files Items 6 to 8 again; Items 1 and 1A stay the 10-K's
    tw = text(where)[0]
    lead = quote(pw, re.search(r"(?:We are|HP is) a leading global provider of " + ("personal computing" if key in ("REC", "K16", "K17") else "products") +
                               r"[^.]*(education sectors|solutions and services)\.", t).group(0))
    econ = quote(where, re.search(r"(?:Economic|Recent economic) weakness and uncertainty[^.]* have resulted, and may result in the future[^.]*\.", tw).group(0))
    comp = quote(where, re.search(r"The markets for each of our (key )?business segments " + re.escape(COMPQ), tw).group(0))
    for q in (pw, where):
        assert not re.search(r"(?i)cyclical", text(q)[0]), key
    span = f"FY2007-FY{fy}"
    old_words = f"of the themes in taxonomy_eras.json only OFFSHORE is live on this date, and its scope covers the services business (watch list)"
    nocyc = f"DURABLE: no {'Hewlett-Packard ' if fy < 2015 else ''}10-K{' of the company' if fy >= 2015 else ''} of {span} calls its own business cyclical (the MU, " \
            "INTC and CSCO rule: the word does not appear); "
    wdoc = doc if key != "REC" else "8-K of 2016-04-27 and FY2015 10-K"
    why = f"'{lead}' '{comp}' '{econ}' ({wdoc}); {nocyc}{old_words}"
    d, prev = st[fy], st[fy - 1]
    ocf, rf = row(ps, r"Net cash provided by operating activities", r"^Cash flows from operating activities", n=3)
    capex, rg = row(ps, r"Investment in property, plant and equipment", r"^Cash flows from operating activities", n=3)
    groups, segrows, tot, eli = segments(ps, fy, cont)
    assert round(sum(x[1] for x in groups) * 1000) == tot and tot + eli == sel[fy]["rev_m"], (key, groups, tot, eli)
    tests = {k: x for k, x in prevv["one_off_test"].items() if int(k) in years and (key != "REC" or int(k) < 2011)}
    if key == "REC":           # each year on continuing operations, against its listed charges on the same basis
        ni = {y: (row(p5, r"Net earnings \(loss\)(\(1\))?", SELA, n=5)[0][2015 - y] - row(p5, r"Earnings \(loss\) from discontinued operations, net of taxes", SELA, n=5)[0][2015 - y])
              for y in range(2011, 2016)}
        assert all(ST["REC"][y]["ni"] == ni[y] for y in (2013, 2014, 2015))
        tests.update({str(y): one_off(key, y, ni[y]) for y in range(2011, 2016)})
        va, vrow = row(D["Q116"][1], r"Valuation allowances, net and separation taxes and adjustments", n=6)
        tests["2015"]["benefit_net_of_tax_m"], tests["2015"]["benefit_row"] = -va[2], vrow
        assert -va[2] < ni[2015] + va[2]                              # the mirror test (AVGO FY2018): the benefit under the year's earnings without it
    else:
        tests[str(fy)] = one_off(key, fy, d["ni"])
    for y, x in tests.items():
        if int(y) >= 2010 and y not in excluded:
            assert x["charges_net_of_tax_m"] < x["net_earnings_m"], (key, y)           # the AAPL FY2002 test: the listed charges, amortization included
    listed = ", ".join(f"FY{int(y) % 100:02d} ${x['charges_net_of_tax_m']:,.0f}M against ${x['net_earnings_m']:,.0f}M" for y, x in tests.items()
                       if int(y) >= 2010 and y not in excluded)
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it: " + ", ".join(f"FY{int(y) % 100:02d} {TENK_OF[s]}" for y, s in g["epss"].items())
            + "; the releases' non-GAAP EPS leaves out the amortization of purchased intangible assets, which recurs (not used: the AVGO, PFE and CSCO "
              "rule), and no figure excluding only one-offs is published, so restructuring, impairment and acquisition charges stay in; every year kept "
              "passes the AAPL FY2002 test: " + ("FY05's listed items are $2,377M against net earnings of $2,398M; " if 2005 in years else "")
            + f"the charges net of taxes that the filings list, amortization included, are {listed}")
    with_e = [y for y in years if y < 2011]
    if cont and with_e:
        norm += (f"; a seam, as published: FY{with_e[0] % 100:02d}-FY10 hold the enterprise businesses distributed on 2015-11-01, and FY11 on are from continuing "
                 "operations without them (no filing to date restates FY10 or an earlier year)")
    elif cont:
        norm += "; every year is from continuing operations, without the enterprise businesses distributed on 2015-11-01"
    if key == "REC":
        norm += ("; FY12 returns to the EPS history at $0.90: its loss of $(6.41) held the impairments of the distributed businesses; FY15's $2.02 holds a tax benefit "
                 f"of ${tests['2015']['benefit_net_of_tax_m']:,.0f}M, less than its earnings without it")
    if excluded:
        norm += "; FY12 is out of the EPS history: " + excluded["2012"]
    dv = [x for x in OLD["dividends"] + DV if x["published"] <= SOURCES[sid]["published"]][-1]            # the rate standing on the vintage's day
    word = "earnings from continuing operations" if cont else "earnings from operations"
    pword = "earnings from continuing operations before taxes" if cont else "earnings before taxes"
    v = {
        "published": SOURCES[sid]["published"],
        "sources": sorted(set(g["epss"].values()) | set(g["revs"].values()) | set(g["shs"].values()) | {sid} | ({"HQ33"} if 2005 in years else set()) | (
            {"HQ63", "HQ64"} if excluded else set()) | ({D["K15"][0], D["Q116"][0]} if key == "REC" else set()), key=sidn),
        "fy_label": FY, "tenk": f"FY{fy}", "kind": "DURABLE", "why": why,
        "eps_normalized": g["eps"], "eps_sources": g["epss"], "eps_published": {y: SOURCES[s]["published"] for y, s in g["epss"].items()},
        "eps_excluded": excluded, "eps_first_excluded": {},
        "revenue_usd_b": g["rev"], "revenue_sources": g["revs"], "diluted_shares_m": g["sh"], "shares_sources": g["shs"],
        "shares_published": {y: SOURCES[s]["published"] for y, s in g["shs"].items()}, "eps_rows": g["rows"],
        "one_off_test": tests, "normalization": norm, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": r2(d["oi"] / d["rev"] * 100),
        "prev_fy_op_margin_note": f"{FY} {word} {usd_m(d['oi'])} / net revenue {money(d['rev'])} ({doc})",
        "prev_fy_pretax_margin": r2(d["pti"] / d["rev"] * 100),
        "prev_fy_pretax_margin_note": f"{FY} {pword} {usd_m(d['pti'])} / net revenue {money(d['rev'])} ({doc})",
        "prev_fy_gross_margin": r2((d["rev"] - d["cos"]) / d["rev"] * 100), "prev_fy_sales_growth": r1(pctu(prev["rev"], d["rev"])),
        "tax_rate": round(d["tax"] / d["pti"], 4),
        "tax_note": f"{FY} {'provision for' if d['tax'] > 0 else 'benefit from'} taxes {usd_m(d['tax'])} / {pword} {usd_m(d['pti'])} ({doc})",
        "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": FY,
        "fcf_note": f"net cash provided by operating activities {money(ocf[0])} less investment in property, plant and equipment {money(abs(capex[0]))}" + (
            ", the distributed businesses included" if key == "REC" else ""),
        "dividend_annual": round(4 * dv["quarterly"], 4), "dividend_note": dv["note"],
        "business_line": OLD["history_vintages"][-1]["business_line"] if fy < 2015 else SEPU[-1]["business_line"],
        "groups": sorted(groups, key=lambda x: -x[1]), "groups_rows": segrows,
        "groups_basis": f"{FY} net revenue by segment before inter-segment eliminations ({doc})",
        "company": "Hewlett-Packard Company" if fy < 2015 else "HP Inc.", "exchange": "New York Stock Exchange", "pe_window_start": "2002-11-01",
        "basis": "continuing operations" if cont else "with the enterprise businesses",
        "rows": [x for k in ("rev", "cos", "oi", "pti", "tax", "ni") for x in d["rows"][k]] + [rf, rg]}
    if key == "K14":
        v["offshore"] = {"rivals": quote(pw, re.search(r"systems integration firms such as Accenture[^;]*?Tata Consultancy Services Ltd\.", t).group(0)),
                         "own": quote(pw, OWN), "named": True}
        v["cloud"] = {"doc": doc, "risk": quote(pw, CLOUD14), "offering": quote(pw, "invest and expand into cloud computing, security, big data and mobility")}
    if key == "REC":
        v["recast"] = quote(P8("REC"), "the reclassification of the historical results of operations and financial positions of Hewlett Packard Enterprise as "
                            "discontinued operations")
    # readings of the themes that go live in the range, on the filing's own words (recorded either way)
    v["theme_words"] = {w: len(re.findall(r"(?i)\b" + w, text(where)[0])) for w in ("e-commerce", "streaming", "cable television", "oil", "coal", "cloud")}
    NEWV.append(v)


for key in VDOC:
    vintage(key)

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
QTR = r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$"               # the three-month statement: the quarter, the quarter before, a year ago
YTD = r"^Net revenue \| [\d,]+ \| [\d,]+$"
BS = r"^Current assets:"
OPS, LAST = r"(?i)earnings from operations", r"(?i)earnings from continuing operations"
LAB = {False: dict(op=OPS, pti=r"(?i)earnings before taxes", ni=r"(?i)net earnings"),
       True: dict(op=LAST + r"( before interest and taxes)?", pti=LAST + r" before taxes", ni=r"(?i)(net )?earnings from continuing operations")}


def stmt(p, at, n, cont):
    def one(label, after=None, then=None):
        lines = text(p)[2]
        i = next(k for k in range(len(lines)) if re.search(at, lines[k]))
        for a in [x for x in (after, then) if x]:
            i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
        for ln in lines[i:]:
            c = cells_of(ln)
            body = [x for x in c[1:] if x]
            if re.fullmatch(label, c[0]) and len(body) == n and all(NUMCELL.match(x) for x in body):
                CHECK.setdefault(p, []).append(ln)
                return [num(x) for x in body], ln
        raise AssertionError((p, label))
    g = {k: one(r) for k, r in dict(sales=r"Net revenue", cos=r"Cost of (sales|revenue|products and services)", rd=r"Research and development",
                                    sga=r"Selling, general and administrative", op=LAB[cont]["op"], pti=LAB[cont]["pti"]).items()}
    g["ni"] = one(LAB[cont]["ni"], r"before taxes \|")
    g["tax"] = one(r"(?i).*(provision for|benefit for|benefit from).* taxes", r"before taxes \|")
    per = r"(?i)^Net earnings( \(loss\))? per share"
    g["eps"] = one(CONT, per, r"^Diluted$") if cont else one(r"Diluted", per)
    g["shares"] = one(r"Diluted", WPS)
    extra = [0.0] * n                      # Q4 FY15 prints the valuation allowances and separation taxes on a line of their own
    if any(x.startswith("Valuation allowances, net, and separation taxes |") for x in text(p)[2]):
        extra, ln = one(r"Valuation allowances, net, and separation taxes")
        g["tax2"] = (extra, ln)
    for a, b, x, c in zip(g["pti"][0], g["tax"][0], extra, g["ni"][0]):       # the sign of the tax line varies: pre-tax less net earnings
        assert min(abs(a + b + x - c), abs(a - b + x - c)) < 1.5, (p, a, b, x, c)
    return g


def qtr(key, q, fy, period_end, release, inv_key, next_print, cc, lead, note=None):
    sid, p, acc = D[key]
    pt = path(acc, E1)                     # the text (Q4 FY15's statements are in exhibit 99.2)
    quarter, cont = f"Q{q} FY{fy % 100:02d}", sidday(key) >= "2016-01-01"
    day, when = pub(acc)
    g = stmt(p, QTR, 3, cont)
    v = {k: x[0] for k, x in g.items()}
    inv, inv_row = row(p, r"Inventory", BS, n=2)
    cash, c1 = row(p, r"Cash and cash equivalents", BS, n=2)
    npay, c3 = row(p, r"Notes payable and short-term borrowings", BS, n=2)
    ltd, c4 = row(p, r"Long-term debt(\(a\))?", BS, n=2)
    if inv_key == key:                         # a Q4: the release's prior year-end column
        ip = (inv[1], sid, inv_row)
    elif inv_key is None:                      # no filing prints the year-ago balance without the distributed businesses
        ip = (None, sid, None)
    elif inv_key in D:
        x, ln = row(D[inv_key][1], r"Inventory", BS, n=2)
        ip = (x[0], D[inv_key][0], ln)
    else:                                      # a quarter of fiscal 2013: that print's own row in the 2010-2013 sheet
        o = next(x for x in OLD["prints"] if x["quarter"] == inv_key)
        ip = (o["raw"]["inventory_m"], o["source"], o["rows"]["inv"])
    s = v["sales"]
    raw = dict(sales_m=s[0], sales_prior_m=s[2], gross_profit_m=s[0] - v["cos"][0], gross_profit_prior_m=s[2] - v["cos"][2],
               rd_m=v["rd"][0], rd_prior_m=v["rd"][2], sga_m=v["sga"][0], sga_prior_m=v["sga"][2],
               op_income_m=v["op"][0], op_income_prior_m=v["op"][2], inventory_m=inv[0], inventory_prior_m=ip[0], sales_prev_q_m=s[1])
    gm, gm0 = raw["gross_profit_m"] / s[0] * 100, raw["gross_profit_prior_m"] / s[2] * 100
    om, om0 = raw["op_income_m"] / s[0] * 100, raw["op_income_prior_m"] / s[2] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    sg = pctu(s[2], s[0])
    buy = quote(pt, re.search(r"HP.s dividend payment of \$[\d.]+ per share in the .*? open market\.", text(pt)[0]).group(0))
    quote(pt, lead)
    before = when.endswith("before the open")
    rt = (f"before the open: 8-K {when}" if before else f"during the session: 8-K {when}, public before that day's close" if when.endswith("during the session") else
          f"after the close: 8-K {when}; public before the open of the next trading day")
    known = ip[0] is not None
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": rt,
          "period_end": period_end, "raw": raw, "rows": {k: x[1] for k, x in g.items()} | dict(inv=inv_row, cash=c1, investments=None, notes_payable=c3, ltd=c4),
          "inventory_prior_row": {"source": ip[1], "row": ip[2]} if known else None, "extra_sources": sorted({ip[1]} - {sid}, key=sidn),
          "sales_b": round(s[0] / 1000, 4), "sales_pct": r1(sg), "sales_cc_pct": cc, "seq_pct": r1(pctu(s[1], s[0])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pctu(ox0, ox)), "opex_gap_pp": r1(pctu(ox0, ox) - sg),
          "inventory_b": round(inv[0] / 1000, 4), "inventory_pct": r1(pctu(ip[0], inv[0])) if known else None,
          "inventory_gap_pp": r1(pctu(ip[0], inv[0]) - sg) if known else None,
          "eps_q": v["eps"][0], "eps_q_prior": v["eps"][2], "diluted_shares_m": v["shares"][0],
          "cash_b": round(cash[0] / 1000, 3), "ltd_b": round(ltd[0] / 1000, 3), "debt_note": f"debt ${(ltd[0] + npay[0]) / 1000:.3f}B",
          "cash_label": "Cash and cash equivalents",
          "sales_note": f"net revenue {money(s[0])} vs {money(s[2])} a year earlier, {money(s[1])} the quarter before; '{lead}'",
          "inventory_note": (f"inventory {money(inv[0])} ({period_end}) vs {money(ip[0])} a year earlier (" +
                             ("the release's prior year-end column)" if inv_key == key else "the year-ago quarter's release)") if known else
                             f"inventory {money(inv[0])} ({period_end}); no release prints the year-ago balance without the distributed enterprise businesses, so its "
                             "growth is not reported (n/r) and the signal scores BASE"),
          "eps_note": f"GAAP diluted EPS {'from continuing operations ' if cont else ''}{loss(v['eps'][0])} vs {loss(v['eps'][2])}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print, "cash_return_text": f"'{buy}' ({quarter} release)",
          "basis": "continuing operations" if cont else "as reported"}
    if note:
        pr["note"] = "'" + "' '".join(quote(pt, x) for x in note) + "'"
    if q == 4:                                 # the full year extends the history from the release until the 10-K
        f, rel = f"FY{fy % 100:02d}", f"{quarter} release"
        yy = stmt(p, YTD, 2, cont)
        y = {k: x[0] for k, x in yy.items()}
        tax = y["pti"][0] - y["ni"][0]
        w, pw = ("earnings from continuing operations", "earnings from continuing operations before taxes") if cont else ("earnings from operations", "earnings before taxes")
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f, "eps_normalized": y["eps"][0], "revenue_usd_b": round(y["sales"][0] / 1000, 6),
            "diluted_shares_m": y["shares"][0], "normalization_note": f"{f} from the {rel} (GAAP{', continuing operations' if cont else ''})",
            "op_margin": r2(y["op"][0] / y["sales"][0] * 100), "op_margin_note": f"{f} {w} {usd_m(y['op'][0])} / net revenue {money(y['sales'][0])} ({rel})",
            "pretax_margin": r2(y["pti"][0] / y["sales"][0] * 100),
            "pretax_margin_note": f"{f} {pw} {usd_m(y['pti'][0])} / net revenue {money(y['sales'][0])} ({rel})",
            "gross_margin": r2((1 - y["cos"][0] / y["sales"][0]) * 100), "sales_growth": r1(pctu(y["sales"][1], y["sales"][0])),
            "tax_rate": round(tax / y["pti"][0], 4), "tax_note": f"{f} provision for taxes {money(tax)} / {pw} {usd_m(y['pti'][0])}", "rows": [x[1] for x in yy.values()]}
        k = f"K{fy - 2000}"
        d = ST[k][fy]                          # the 10-K that follows agrees with the release (asserted)
        assert (d["sh"], d["rev"], SEL[k][fy]["eps"], d["oi"], d["pti"], d["tax"]) == (
            y["shares"][0], y["sales"][0], y["eps"][0], y["op"][0], y["pti"][0], tax), fy
        assert (y["eps"][1], y["sales"][1]) == (SEL[k][fy - 1]["eps"], SEL[k][fy - 1]["rev_m"]), fy       # and the prior-year column restates nothing
    PR.append(pr)


W1 = lambda q, b, r, c: f"{q} quarter net revenue of ${b} billion was {r} from the prior-year period and {c} on a constant currency basis."
qtr("Q114", 1, 2014, "2014-01-31", "Feb 20", "Q1 FY13", "Q2 FY14 print (May)", 0, W1("First", 28.2, "down 1%", "flat"))
qtr("Q214", 2, 2014, "2014-04-30", "May 22", "Q2 FY13", "Q3 FY14 print (August)", 0, W1("Second", 27.3, "down 1%", "flat"))
qtr("Q314", 3, 2014, "2014-07-31", "Aug 20", "Q3 FY13", "Q4 FY14 print (November)", 1, W1("Third", 27.6, "up 1%", "up 1%"))
qtr("Q414", 4, 2014, "2014-10-31", "Nov 25", "Q414", "Q1 FY15 print (February)", -3, W1("Fourth", 28.4, "down 2%", "down 3%"))
qtr("Q115", 1, 2015, "2015-01-31", "Feb 24", "Q114", "Q2 FY15 print (May)", -2, W1("First", 26.8, "down 5%", "down 2%"),
    ["reflecting an estimated currency impact of $0.30."])
qtr("Q215", 2, 2015, "2015-04-30", "May 21", "Q214", "Q3 FY15 print (August)", -2, W1("Second", 25.5, "down 7%", "down 2%"))
qtr("Q315", 3, 2015, "2015-07-31", "Aug 20", "Q314", "Q4 FY15 print (November)", -2, W1("Third", 25.3, "down 8%", "down 2%"))
qtr("Q415", 4, 2015, "2015-10-31", "Nov 24", "Q415", "Q1 FY16 print (February)", -3, W1("Fourth", 25.7, "down 9%", "down 3%"))
qtr("Q116", 1, 2016, "2016-01-31", "Feb 24", None, "Q2 FY16 print (May)", -5,
    "announced first quarter net revenue of $12.2 billion, down 12% from the prior-year period and down 5% in constant currency.")
W2 = lambda q, b, x: f"announced {q} quarter net revenue of ${b} billion, {x} from the prior-year period."
qtr("Q216", 2, 2016, "2016-04-30", "May 25", None, "Q3 FY16 print (August)", -5, W2("second", 11.6, "down 11% (down 5% in constant currency)"))
qtr("Q316", 3, 2016, "2016-07-31", "Aug 24", None, "Q4 FY16 print (November)", -1, W2("third", 11.9, "down 4% (down 1% in constant currency)"))
qtr("Q416", 4, 2016, "2016-10-31", "Nov 22", "Q416", "Q1 FY17 print (February)", 4,
    "Fourth quarter net revenue was $12.5 billion, up 2% (up 4% in constant currency) from the prior-year period.")
qtr("Q117", 1, 2017, "2017-01-31", "Feb 22", "Q116", "Q2 FY17 print (May)", 5, W2("first", 12.7, "up 4% (up 5% in constant currency)"))
qtr("Q217", 2, 2017, "2017-04-30", "May 24", "Q216", "Q3 FY17 print (August)", 7, W2("second", 12.4, "up 7% as reported and in constant currency"))
qtr("Q317", 3, 2017, "2017-07-31", "Aug 23", "Q316", "Q4 FY17 print (November)", 11, W2("third", 13.1, "up 10% as reported and up 11% in constant currency"))
qtr("Q417", 4, 2017, "2017-10-31", "Nov 21", "Q417", "Q1 FY18 print (February)", 12,
    "Fourth quarter net revenue was $13.9 billion, up 11% (up 12% in constant currency) from the prior-year period.")
BYQ = {p["quarter"]: p for p in OLD["prints"] + PR}
seq = [OLD["prints"][-1]] + PR
for a, b in zip(seq, seq[1:]):                 # a release's quarter-before column is the release before it, but across the separation
    same = b["raw"]["sales_prev_q_m"] == a["raw"]["sales_m"]
    assert same == (b["quarter"] != "Q1 FY16"), b["quarter"]
    if not same:
        b["prev_basis_note"] = "the distributed enterprise businesses included"
for p in PR:                                   # and its year-ago column the release of a year earlier, but in fiscal 2016
    same = p["raw"]["sales_prior_m"] == BYQ[f"{p['quarter'][:5]}{p['fy'] - 2001:02d}"]["raw"]["sales_m"]
    assert same == (p["fy"] != 2016), p["quarter"]

# ── guides: GAAP EPS for the fiscal year, in numbers; no filing of the range guides revenue in numbers ─────────────────────────────
FG = []
NN = r"\$(\d+(?:\.\d+)?)"


def fyguide(key, doc, fy, q, p=None):
    p = p or path(D[key][2], E1)
    g = {"fy": fy, "published": sidday(key), "source": D[key][0], "doc": doc, "eps_quote": quote(p, q)}
    m = re.search(r"(?<!non-)GAAP diluted (?:net )?(?:EPS|earnings per share)(?: from continuing operations)?(?: for fiscal 20\d\d)?(?: to be)? (?:in the range )?of " + NN + " to " + NN, q)
    assert float(m[1]) < float(m[2]) and not re.search("non-GAAP", q[m.start():m.end()]) and str(fy) in q, q
    g["eps_range"] = [float(m[1]), float(m[2])]
    FG.append(g)


R_ = lambda y, a, b, v="HP estimates": f"For fiscal {y}, {v} non-GAAP diluted net EPS to be in the range of {a} and GAAP diluted net EPS to be in the range of {b}."
fyguide("Q114", "Q1 FY14 release", 2014, R_(2014, "$3.60 to $3.75", "$2.85 to $3.00"))
fyguide("Q214", "Q2 FY14 release", 2014, R_(2014, "$3.63 to $3.75", "$2.68 to $2.80"))
fyguide("Q314", "Q3 FY14 release", 2014, R_(2014, "$3.70 to $3.74", "$2.75 to $2.79"))
fyguide("SPLIT", "8-K of 2014-10-06", 2014, "For the 2014 fiscal year, HP expects GAAP diluted net earnings per share in the range of $2.60 to $2.64", P8("SPLIT"))
fyguide("SPLIT", "8-K of 2014-10-06", 2015, "For the 2015 fiscal year, HP expects GAAP diluted net earnings per share in the range of $3.23 to $3.43", P8("SPLIT"))
fyguide("Q414", "Q4 FY14 release", 2015, R_(2015, "$3.83 to $4.03", "$3.23 to $3.43"))
g15 = "HP expects GAAP diluted net EPS to be in the range of $2.03 to $2.23, reflecting an estimated currency impact of $0.30."
quote(D["Q115"][1], g15)
assert re.search(r"For fiscal 2015, HP estimates non-GAAP [^|]{0,220}" + re.escape(g15), text(D["Q115"][1])[0])          # the sentence before names the year
FG.append({"fy": 2015, "published": sidday("Q115"), "source": D["Q115"][0], "doc": "Q1 FY15 release", "eps_quote": g15, "eps_range": [2.03, 2.23]})
fyguide("Q215", "Q2 FY15 release", 2015, R_(2015, "$3.53 to $3.73", "$2.03 to $2.23"))
fyguide("Q315", "Q3 FY15 release", 2015, R_(2015, "$3.59 to $3.65", "$1.87 to $1.93"))
fyguide("SAM15", "8-K of 2015-09-16", 2016, "For fiscal 2016, the new company estimates non-GAAP diluted EPS to be in the range of $1.67 to $1.77 and estimates GAAP diluted EPS "
        "to be in the range of $1.55 to $1.65.")
fyguide("Q415", "Q4 FY15 release", 2016, "for fiscal 2016, HP estimates non-GAAP diluted net EPS to be in the range of $1.59 to $1.69 and GAAP diluted net EPS to be in the range of "
        "$1.50 to $1.60.")
C_ = lambda y, a, b, v="HP estimates": (f"For fiscal {y}, {v} non-GAAP diluted net EPS from continuing operations to be in the range of {a} and GAAP diluted net EPS from continuing "
                                        f"operations to be in the range of {b}.")
fyguide("Q116", "Q1 FY16 release", 2016, C_(2016, "$1.59 to $1.69", "$1.52 to $1.62"))
fyguide("Q216", "Q2 FY16 release", 2016, C_(2016, "$1.59 to $1.65", "$1.52 to $1.58"))
fyguide("PRT", "8-K of 2016-06-21", 2016, "For the full year fiscal 2016, HP reaffirms non-GAAP diluted net EPS from continuing operations to be in the range of $1.59 to $1.65 and GAAP "
        "diluted net EPS from continuing operations to be in the range of $1.52 to $1.58.")
fyguide("Q316", "Q3 FY16 release", 2016, "For fiscal 2016, HP estimates GAAP diluted net EPS from continuing operations to be in the range of $1.46 to $1.49")
fyguide("SAM16", "8-K of 2016-10-13", 2017, "Estimates GAAP diluted net earnings per share from continuing operations for fiscal 2017 of $1.47 to $1.57")
fyguide("Q416", "Q4 FY16 release", 2017, "For fiscal 2017, HP estimates GAAP diluted net EPS from continuing operations to be in the range of $1.47 to $1.57")
fyguide("Q217", "Q2 FY17 release", 2017, "For fiscal 2017, HP estimates GAAP diluted net EPS from continuing operations to be in the range of $1.42 to $1.52")
q17 = "HP estimates GAAP diluted net EPS from continuing operations to be in the range of $1.46 to $1.50"
quote(D["Q317"][1], "For fiscal 2017, HP raises the midpoint of GAAP diluted net EPS from continuing operations")
FG.append({"fy": 2017, "published": sidday("Q317"), "source": D["Q317"][0], "doc": "Q3 FY17 release", "eps_quote": quote(D["Q317"][1], q17), "eps_range": [1.46, 1.50]})
fyguide("SAM17", "8-K of 2017-10-12", 2018, "For fiscal 2018, the company estimates GAAP diluted net earnings per share from continuing operations to be in the range of $1.69 to $1.79")
fyguide("Q417", "Q4 FY17 release", 2018, "For fiscal 2018, HP raises estimates for GAAP diluted net EPS from continuing operations to be in the range of $1.70 to $1.80")
assert not re.search(r"(?i)for (the )?(full year )?fiscal 2017, HP estimates", text(D["Q117"][1])[0])       # the Q1 FY17 release gives no yearly range
for k in ("Q114", "Q214", "Q314", "Q414", "Q115", "Q215", "Q315", "Q415", "Q116", "Q216", "Q316", "Q416", "Q117", "Q217", "Q317", "Q417", "SAM15", "SAM16", "SAM17", "PRT"):
    t = text(path(D[k][2], E1))[0]             # no outlook sentence on revenue in numbers
    assert not re.search(r"(?i)\b(now )?(expects|estimates) [^.]*(revenue of approximately|revenue (to be )?in the range|revenue growth of|revenue will be|revenue to (grow|decline))[^.]*\d", t), k

# ── notes: what an 8-K between two releases says (display only, until the next release) ───────────────────────────────────────────
NOTES = []
for key, lead, t, p in [
        ("DIV14", "", "the Board of Directors authorized a 10.2% increase in HP’s regular quarterly cash dividend", P8("DIV14")),
        ("DOJ", "the settlement of the foreign corrupt practices investigation: ", "HP will pay approximately $108 million to these two U.S. government agencies.", None),
        ("SPLIT", "fiscal 2015 outlook: ", "HP expects GAAP diluted net earnings per share in the range of $3.23 to $3.43", P8("SPLIT")),
        ("BB14", "", "it will resume its share repurchase program under its current authorization after previously suspending activity due to the possession of material "
         "non-public information.", None),
        ("ARU", "the agreement to buy Aruba Networks: ", "the right to receive $24.67 in cash, without interest thereon", P8("ARU")),
        ("DIV15", "", "authorized a 10% increase in HP’s regular quarterly cash dividend", P8("DIV15")),
        ("ARUC", "", "Aruba continuing as the surviving corporation and becoming a wholly-owned subsidiary of HP", P8("ARUC")),
        ("H3C", "", "H3C Holdings will sell to UNIS 51% of the equity interests of H3C Technologies Co. Limited", P8("H3C")),
        ("SAM15", "", "HP Co. expects up to approximately 33,300 employees to exit by the end of fiscal 2018, with up to approximately 30,000 employees exiting Hewlett Packard "
         "Enterprise and up to approximately 3,300 employees exiting HP Inc.", P8("SAM15")),
        ("SAM15", "fiscal 2016 outlook for HP Inc.: ", "estimates GAAP diluted EPS to be in the range of $1.55 to $1.65.", None),
        ("PRT", "", "Gains from sale of Marketing Optimization assets, announced on June 21th, of approximately $245 million in Q316 and $40 million in Q416, to be re-invested into "
         "the Printing business", path(D["PRT"][2], "EX-99.2__*")),
        ("SAMS", "", "announced a definitive agreement to acquire Samsung Electronics Co., Ltd.’s (005930.KS) printer business in a deal valued at $1.05 billion.", None),
        ("SAM16", "", "HP expects approximately 3,000 to 4,000 employees to exit between fiscal 2017 and fiscal 2019.", P8("SAM16")),
        ("SAM16", "fiscal 2017 outlook: ", "Estimates GAAP diluted net earnings per share from continuing operations for fiscal 2017 of $1.47 to $1.57", None),
        ("SAM17", "fiscal 2018 outlook: ", "GAAP diluted net earnings per share from continuing operations to be in the range of $1.69 to $1.79", None),
        ("SAMC", "", "announced the completion of its acquisition of Samsung Electronics Co., Ltd.’s printer business in a deal valued at $1.05 billion.", None)]:
    sid = D[key][0]
    NOTES.append({"published": SOURCES[sid]["published"], "source": sid, "text": f"{lead}'{quote(p or path(D[key][2], E1), t)}' (8-K accepted {SOURCES[sid]['filed'][9:19]})"})

facts["_doc"] = ("Dated fact sheet for the HPQ retrospectives (retro/README.md, 'HPQ'), generated by retro/generators/hpq/gen_hpq.py (2008-2009), gen_hpq_2010.py "
                 "(2010-2013) and gen_hpq_2014.py (2014-2017) from the company's own filings. Every value carries a source id and its publication date; the builder "
                 "reads nothing published after AS_OF.")
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: sidn(kv[0])))
for k, x in (("history_vintages", NEWV), ("prints", PR), ("fy_guides", FG), ("notes", NOTES), ("dividends", DV), ("company_names", NAMES)):
    facts[k] = facts[k] + x
facts["distributions"], facts["separation_updates"] = DIST, SEPU
for k, x in OLD.items():                       # every earlier fact unchanged
    if k == "sources":
        assert all(facts[k][s] == x[s] for s in x)
    elif isinstance(x, list):
        assert facts[k][:len(x)] == x, k
    elif k != "_doc":
        assert facts[k] == x, k
for k in ("history_vintages", "prints", "guides", "fy_guides", "notes", "dividends", "separation_updates"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), k
out = A.out or os.path.join(REPO, "retro", "facts", "HPQ.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
chk = A.checklist or os.path.join(SP, "checklist_hpq_2014.json")
with open(chk, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(facts['sources'])} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints, {len(facts['guides'])} quarter "
      f"guides, {len(facts['fy_guides'])} fiscal-year guides, {len(facts['notes'])} notes, {len(facts['dividends'])} dividends")
for v in NEWV:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["sources"], v["groups"], v["fcf_b"], v["tax_rate"], v["prev_fy_op_margin"],
          v["theme_words"], {y: (x["charges_net_of_tax_m"], x["net_earnings_m"]) for y, x in v["one_off_test"].items() if "charges_net_of_tax_m" in x})
for p in PR:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "sales_cc_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
          "op_margin_bp", "opex_gap_pp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior", "cash_b", "debt_note")))
for g in FG:
    print(g["published"], g["fy"], g["eps_range"])
