#!/usr/bin/env python3
"""Extend retro/facts/HPQ.json to 2010-2013 from Hewlett-Packard Company's own filings (edgar.py's converted documents).

Reads the 2008-2009 sheet (--facts-in, as gen_hpq.py writes it), keeps every earlier fact unchanged (asserted at the end) and appends this
range's sources (HQ34 on), history vintages (the FY2010-FY2013 10-Ks and the 8-K of 2013-02-21 that recasts fiscal 2012's segments), prints
(Q1 FY10 to Q4 FY13), the revision of the Q1 FY10 print, guides, notes and dividend rates. Every raw figure is read from its own filing's
labelled row (the row text is kept in the fact and written to the verbatim checklist); guided figures are read out of the quoted sentence by
pattern; every rate, margin and change is computed, never typed; every quotation is asserted word for word in its own filing. Only filings
accepted on or before 2013-12-31 are read. The downloads, beside gen_hpq.py's:

    python3 retro/tools/edgar.py index 47217 <dir>
    python3 retro/tools/edgar.py fetch 47217 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 10-K 10-Q

    python3 -I retro/generators/hpq/gen_hpq.py --filings <dir> --out <dir>/hpq_0809.json
    python3 -I retro/generators/hpq/gen_hpq_2010.py --filings <dir> --facts-in <dir>/hpq_0809.json [--out retro/facts/HPQ.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hpq_2010.json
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
CUT = "2013-12-31"
CIK = 47217
with open(A.facts_in, encoding="utf-8") as fh:
    OLD = json.load(fh)
facts = copy.deepcopy(OLD)
assert (len(OLD["sources"]), len(OLD["history_vintages"]), len(OLD["prints"]), len(OLD["guides"]), len(OLD["fy_guides"])) == (33, 3, 10, 13, 12)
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
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text)."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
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

# ── sources: every 8-K read for a figure or a sentence, and the four 10-Ks, in the order they became public ────────────────────────
D = {}     # key -> (sid, the main document read, accession)
n = 34
for key, acc, pat, title, sup in [
        ("Q110", "0000047217-10-000003", "EX-99.1__*", "Hewlett-Packard Q1 fiscal 2010 results (8-K exhibit 99.1)", "the Q1 FY10 print and the Q2 FY10 and FY2010 outlook"),
        ("REV", "0000047217-10-000006", "EX-99.1__*", "Hewlett-Packard revises its Q1 fiscal 2010 results (8-K exhibit 99.1)", "the revised Q1 FY10 net earnings and EPS"),
        ("PALM", "0001104659-10-022576", "EX-99.1__*", "Hewlett-Packard to acquire Palm (8-K exhibit 99.1)", "the terms (display)"),
        ("Q210", "0000047217-10-000018", "EX-99.1__*", "Hewlett-Packard Q2 fiscal 2010 results (8-K exhibit 99.1)", "the Q2 FY10 print and the Q3 FY10 and FY2010 outlook"),
        ("ESR", "0001104659-10-031672", "8-K__*", "Hewlett-Packard 8-K on the enterprise services plan", "the plan's size (display)"),
        ("P0810", "0001047469-10-007177", "EX-99.1__*", "Hewlett-Packard preliminary Q3 fiscal 2010 results and change of chief executive (8-K exhibit 99.1)",
         "preliminary Q3 FY10 revenue; the Q4 FY10 and FY2010 outlook"),
        ("Q310", "0000047217-10-000028", "EX-99.1__*", "Hewlett-Packard Q3 fiscal 2010 results (8-K exhibit 99.1)", "the Q3 FY10 print and the Q4 FY10 and FY2010 outlook"),
        ("BB10", "0001104659-10-046428", "8-K__*", "Hewlett-Packard 8-K on its share repurchase authorization", "the authorization (display)"),
        ("PAR", "0001104659-10-047382", "8-K__*", "Hewlett-Packard 8-K on the agreement to acquire 3PAR", "the terms (display)"),
        ("ARC", "0001104659-10-048327", "8-K__*", "Hewlett-Packard 8-K on the agreement to acquire ArcSight", "the terms (display)"),
        ("SAM10", "0000047217-10-000030", "8-K__*", "Hewlett-Packard 8-K on its fiscal 2011 outlook", "the FY2011 outlook"),
        ("CEO10", "0001104659-10-050820", "8-K__*", "Hewlett-Packard 8-K on its new chief executive", "the election (display)"),
        ("Q410", "0000047217-10-000041", "EX-99.1__*", "Hewlett-Packard Q4 fiscal 2010 results (8-K exhibit 99.1)", "the Q4 FY10 print, FY2010 and the Q1 FY11 and FY2011 outlook"),
        ("K10", "0001047469-10-010444", "10-K__*", "Hewlett-Packard FY2010 10-K", "history vintage FY2010 (selected data: FY2006-FY2010); the 'why'"),
        ("Q111", "0000047217-11-000002", "EX-99.1__*", "Hewlett-Packard Q1 fiscal 2011 results (8-K exhibit 99.1)", "the Q1 FY11 print and the Q2 FY11 and FY2011 outlook"),
        ("Q211", "0000047217-11-000019", "EX-99.1__*", "Hewlett-Packard Q2 fiscal 2011 results (8-K exhibit 99.1)", "the Q2 FY11 print and the Q3 FY11 and FY2011 outlook"),
        ("BB11", "0000047217-11-000032", "8-K__*", "Hewlett-Packard 8-K on its share repurchase authorization", "the authorization (display)"),
        ("Q311", "0000047217-11-000039", "EX-99.1__*", "Hewlett-Packard Q3 fiscal 2011 results (8-K exhibit 99.1)", "the Q3 FY11 print and the Q4 FY11 and FY2011 outlook; the $0.12 quarterly dividend"),
        ("CEO11", "0001104659-11-052939", "8-K__*", "Hewlett-Packard 8-K on the change of its chief executive", "the change (display)"),
        ("AUTC", "0001104659-11-054593", "8-K__*", "Hewlett-Packard 8-K on the offer for Autonomy", "the offer unconditional (display)"),
        ("PSG", "0000047217-11-000047", "8-K__*", "Hewlett-Packard 8-K on the Personal Systems Group", "the decision (display)"),
        ("Q411", "0000047217-11-000050", "EX-99.1__*", "Hewlett-Packard Q4 fiscal 2011 results (8-K exhibit 99.1)", "the Q4 FY11 print, FY2011 and the FY2012 outlook"),
        ("K11", "0001047469-11-010094", "10-K__*", "Hewlett-Packard FY2011 10-K", "history vintage FY2011 (selected data: FY2007-FY2011); the 'why'"),
        ("Q112", "0000047217-12-000009", "EX-99.1__*", "Hewlett-Packard Q1 fiscal 2012 results (8-K exhibit 99.1)", "the Q1 FY12 print and the FY2012 outlook"),
        ("DIV12", "0000047217-12-000013", "8-K__*", "Hewlett-Packard 8-K of March 2012 on its dividend", "the increase authorized (display)"),
        ("Q212", "0000047217-12-000018", "EX-99.1__*", "Hewlett-Packard Q2 fiscal 2012 results (8-K exhibit 99.1)", "the Q2 FY12 print and the FY2012 outlook"),
        ("IMP", "0001104659-12-055587", "EX-99.1__*", "Hewlett-Packard on the expected impairment in Services (8-K exhibit 99.1)", "the expected charge (display)"),
        ("Q312", "0000047217-12-000025", "EX-99.1__*", "Hewlett-Packard Q3 fiscal 2012 results (8-K exhibit 99.1)", "the Q3 FY12 print and the FY2012 outlook; the $0.132 quarterly dividend"),
        ("SAM12", "0000047217-12-000028", "8-K__*", "Hewlett-Packard 8-K on its fiscal 2013 outlook", "the FY2013 outlook"),
        ("Q412", "0000047217-12-000033", "EX-99.1__*", "Hewlett-Packard Q4 fiscal 2012 results (8-K exhibit 99.1)", "the Q4 FY12 print, FY2012 and the FY2013 outlook"),
        ("K12", "0001047469-12-011417", "10-K__*", "Hewlett-Packard FY2012 10-K", "history vintage FY2012 (selected data: FY2008-FY2012); the 'why'"),
        ("SEG", "0000047217-13-000004", "EX-99.1__*", "Hewlett-Packard revised segment results for fiscal 2012 and 2011 (8-K exhibit 99.1)", "fiscal 2012 revenue by segment on the new structure"),
        ("Q113", "0000047217-13-000007", "EX-99.1__*", "Hewlett-Packard Q1 fiscal 2013 results (8-K exhibit 99.1)", "the Q1 FY13 print and the FY2013 outlook"),
        ("DIV13", "0000047217-13-000012", "8-K__*", "Hewlett-Packard 8-K of March 2013 on its dividend", "the increase authorized (display)"),
        ("Q213", "0000047217-13-000031", "EX-99.1__*", "Hewlett-Packard Q2 fiscal 2013 results (8-K exhibit 99.1)", "the Q2 FY13 print and the FY2013 outlook; the 14.52-cent quarterly dividend"),
        ("Q313", "0000047217-13-000054", "EX-99.1__*", "Hewlett-Packard Q3 fiscal 2013 results (8-K exhibit 99.1)", "the Q3 FY13 print and the FY2013 outlook"),
        ("SAM13", "0000047217-13-000064", "8-K__*", "Hewlett-Packard 8-K on its fiscal 2014 outlook", "the FY2014 outlook"),
        ("Q413", "0000047217-13-000070", "EX-99.1__*", "Hewlett-Packard Q4 fiscal 2013 results (8-K exhibit 99.1)", "the Q4 FY13 print, FY2013 and the FY2014 outlook"),
        ("K13", "0001047469-13-011417", "10-K__*", "Hewlett-Packard FY2013 10-K", "history vintage FY2013 (selected data: FY2009-FY2013); the 'why'")]:
    D[key] = (src(f"HQ{n}", acc, title, sup), path(acc, pat), acc)
    n += 1
sidday = lambda key: SOURCES[D[key][0]]["published"]

# ── dividends: the quarterly rate, from the first filing that states it (the INTC rule); the March 8-Ks give an increase, no rate ──
DV = []
for key, rate, w, doc in [
        ("Q311", 0.12, "HP’s dividend payment of $0.12 per share in the third quarter resulted in cash usage of $248 million.", "Q3 FY11 release"),
        ("Q312", 0.132, "HP’s dividend payment of $0.132 per share in the third quarter resulted in cash usage of $260 million.", "Q3 FY12 release"),
        ("Q213", 0.1452, "the HP board of directors has declared a regular cash dividend of 14.52 cents per share on the company's common stock", "Q2 FY13 release")]:
    DV.append({"published": sidday(key), "source": D[key][0], "quarterly": rate, "doc": doc,
               "note": f"4 x ${rate:g}: '{quote(D[key][1], w)}' ({doc})"})

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
STMT = r"(?i)^total net revenue \|"
BAL = r"(?i)^Current assets:"
SELA = r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$"
EARN = r"(?i)((net )?earnings( \(loss\))?|\(loss\) earnings|net \(loss\) earnings)"
COMP = "The markets for each of our business segments are characterized by vigorous competition among major corporations with long-established " \
       "positions and a large number of new and rapidly growing firms."
OWN = "the combination of our expertise in infrastructure management with skilled global resources"
SEGS = {2010: ("Services", "Enterprise Storage and Servers", "HP Software", "Personal Systems Group", "Imaging and Printing Group",
               "HP Financial Services", "Corporate Investments"),
        2011: ("Services", "Enterprise Servers, Storage and Networking", "HP Software", "Personal Systems Group", "Imaging and Printing Group",
               "HP Financial Services", "Corporate Investments"),
        2012: ("Services", "Enterprise Servers, Storage and Networking", "Software", "Personal Systems", "Printing", "HP Financial Services",
               "Corporate Investments"),
        2013: ("Enterprise Group", "Enterprise Services", "Software", "Personal Systems", "Printing", "HP Financial Services", "Corporate Investments")}
DIVQ = "The trend has been to declare $0.16 per share in each first fiscal quarter and third fiscal quarter and to pay $0.08 per share in each fiscal " \
       "quarter."
CLOUDQ = {fy: "growing demand for an increasing array of mobile computing devices and the development of cloud-based solutions "
              f"{'has reduced' if fy == 2013 else 'may reduce'} demand for some of our existing hardware products." for fy in (2011, 2012, 2013)}
TENK_OF = {"HQ10": 2007, "HQ26": 2008, "HQ33": 2009, D["K10"][0]: 2010, D["K11"][0]: 2011, D["K12"][0]: 2012, D["K13"][0]: 2013}
EXCL12 = None      # why FY2012 is out of the EPS history, set from its own release and 10-K below


def years5(p, fy):
    """The five-year table: net revenue and diluted EPS of the fiscal years fy-4 .. fy."""
    rev, a = row(p, r"Net revenue", SELA, n=5)
    eps, b = row(p, r"Diluted", SELA, n=5)
    return {fy - i: dict(rev_m=rev[i], eps=eps[i], rows=[a, b]) for i in range(5)}


def statements(p, fy):
    """The three-year statement of earnings: revenue, every cost-of-sales line, operating and pre-tax earnings, net earnings, tax, shares."""
    one = lambda r, after=None: row(p, r, STMT, after, n=3)
    lab = dict(rev=[r"Total net revenue"], cos=[r"Cost of products", r"Cost of services", r"Financing interest"], oi=[EARN + " from operations"],
               pti=[EARN + " before taxes"], tax=[r"Provision for taxes"], ni=[r"(?i)Net (\(loss\) )?earnings( \(loss\))?"])
    v, rows = {}, {}
    for k, rs in lab.items():
        got = [one(r) for r in rs]
        v[k], rows[k] = [sum(c) for c in zip(*(g[0] for g in got))], [g[1] for g in got]
    sh, ln = one(r"Diluted", r"(?i)^Weighted[- ]average shares used")
    v["sh"], rows["sh"] = sh, [ln]
    v["tax"] = [abs(x) for x in v["tax"]]                 # the FY2012 and FY2013 10-Ks print the provision in parentheses
    assert all(round(a - b) == c for a, b, c in zip(v["pti"], v["tax"], v["ni"])), fy
    return {fy - i: {k: x[i] for k, x in v.items()} | {"rows": rows} for i in range(3)}


SEL, ST = {}, {}
for y in (2010, 2011, 2012, 2013):
    p = D[f"K{y - 2000}"][1]
    SEL[y], ST[y] = years5(p, y), statements(p, y)
    for z, d in ST[y].items():
        assert d["rev"] == SEL[y][z]["rev_m"], (y, z)
NEWV = []


def one_off(p, fy, own_ni):
    """The year's charges net of taxes as the selected data list them (amortization of purchased intangible assets included)."""
    v, a = row(p, r"Total charges, net of taxes", SELA, n=5)
    pre, b = row(p, r"Total charges before taxes", SELA, n=5)
    am, c = row(p, r"Amortization of (purchased )?intangible assets", SELA, n=5)
    return {"net_earnings_m": own_ni, "charges_net_of_tax_m": v[0], "charges_before_taxes_m": pre[0], "amortization_before_taxes_m": am[0],
            "rows": [a, b, c]}


def segments(p, fy):
    lines, groups, rows = text(p)[2], [], []
    i = next(k for k in range(len(lines)) if re.match(r"Eliminations of inter-?segment net revenue and other \|", lines[k]))
    for name in SEGS[fy]:
        ln = next(x for x in lines[i - 45:i] if re.match(re.escape(name) + r"(\(\d\))? \| [\d,]+ \| [\d,]+ \| [\d,]+$", x))
        c = cells_of(ln)
        CHECK.setdefault(p, []).append(ln)
        rows.append(ln)
        groups.append([name, round(num(c[1]) / 1000, 4), r1(pctu(num(c[2]), num(c[1])))])
    tot, _ = row(p, r"Total segments", re.escape(rows[0].split(" |")[0]) + r"(\(\d\))? \| [\d,]+ \| [\d,]+ \| [\d,]+$", n=3)
    eli, _ = row(p, r"Eliminations of inter-?segment net revenue and other", n=3)
    assert round(sum(g[1] for g in groups) * 1000) == tot[0] and tot[0] + eli[0] == SEL[fy][fy]["rev_m"], (fy, groups, tot, eli)
    return sorted(groups, key=lambda g: -g[1]), rows


def vintage(fy):
    sid, p, _ = D[f"K{fy - 2000}"]
    FY, prevv = f"FY{fy % 100:02d}", (NEWV or OLD["history_vintages"])[-1]
    years = [y for y in range(max(2003, fy - 9), fy + 1)]          # the ten fiscal years to the latest one, from FY2003 on
    g = {"eps": {}, "epss": {}, "rev": {}, "revs": {}, "sh": {}, "shs": {}, "rows": {}}
    for y in years:            # the latest 10-K by this vintage's date that reports the year; an older year keeps its earlier source
        s = str(y)
        if y in SEL[fy]:
            g["eps"][s], g["epss"][s], g["rev"][s], g["revs"][s] = SEL[fy][y]["eps"], sid, round(SEL[fy][y]["rev_m"] / 1000, 6), sid
        else:
            old_eps = prevv["eps_normalized"][s]
            g["eps"][s], g["epss"][s] = old_eps, prevv["eps_sources"][s]
            g["rev"][s], g["revs"][s] = prevv["revenue_usd_b"][s], prevv["revenue_sources"][s]
        if y in ST[fy]:
            g["sh"][s], g["shs"][s] = ST[fy][y]["sh"], sid
        else:
            g["sh"][s], g["shs"][s] = prevv["diluted_shares_m"][s], prevv["shares_sources"][s]
        g["rows"][s] = (SEL[fy][y]["rows"] if y in SEL[fy] else prevv["eps_rows"][s][:2]) + (
            ST[fy][y]["rows"]["sh"] if y in ST[fy] else prevv["eps_rows"][s][2:])
        if y != fy and s in prevv["eps_normalized"]:               # no 10-K of the range restates an earlier year's EPS or revenue
            assert (g["eps"][s], g["rev"][s], g["sh"][s]) == (prevv["eps_normalized"][s], prevv["revenue_usd_b"][s], prevv["diluted_shares_m"][s]), (fy, y)
    excluded = {}
    if 2012 in years:
        assert g["eps"].pop("2012") == -6.41
        g["epss"].pop("2012")
        excluded["2012"] = EXCL12
    t = text(p)[0]
    lead = quote(p, re.search(r"HP is a leading global provider of products[^.]*education sectors\.", t).group(0))
    econ = quote(p, re.search(r"Economic weakness and uncertainty[^.]* have resulted, and may result in the future[^.]*\.", t).group(0))
    rivals = quote(p, re.search(r"systems integration firms such as Accenture[^;]*?Tata Consultancy Services Ltd\.", t).group(0))
    quote(p, COMP)
    quote(p, OWN)
    assert "New York Stock Exchange" in t and not re.search(r"(?i)cyclical", t), fy
    why = (f"'{lead}' '{COMP}' '{econ}' (FY{fy} 10-K); DURABLE: no Hewlett-Packard 10-K of FY2007-FY{fy} calls its own business cyclical (the MU, "
           "INTC and CSCO rule: the word does not appear); of the themes in taxonomy_eras.json only OFFSHORE is live on this date, and its scope "
           "covers the services business (watch list)")
    d, prev = ST[fy][fy], ST[fy][fy - 1]
    ocf, rf = row(p, r"Net cash provided by operating activities", STMT, n=3)
    capex, rg = row(p, r"Investment in property, plant and equipment", STMT, n=3)
    groups, segrows = segments(p, fy)
    src10k = lambda s, y: f"FY{y % 100:02d} FY{TENK_OF[s]} 10-K"
    test = one_off(p, fy, d["ni"])
    tests = {k: v for k, v in prevv["one_off_test"].items() if int(k) in years} | {str(fy): test}
    if fy != 2012:
        assert test["charges_net_of_tax_m"] < d["ni"], fy          # the AAPL FY2002 test: the listed charges, amortization included
    kept = [y for y in range(2010, fy + 1) if str(y) not in excluded]
    listed = ", ".join(f"FY{y % 100:02d} ${tests[str(y)]['charges_net_of_tax_m']:,.0f}M against ${tests[str(y)]['net_earnings_m']:,.0f}M" for y in kept)
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it: " + ", ".join(src10k(g["epss"][str(y)], y) for y in years if y != 2012)
            + "; the releases' non-GAAP EPS leaves out the amortization of purchased intangible assets, which recurs (not used: the AVGO, PFE and CSCO "
              "rule), and no figure excluding only one-offs is published, so restructuring, impairment and acquisition charges stay in; every year kept "
              "passes the AAPL FY2002 test: FY05's listed items are $2,377M against net earnings of $2,398M; the charges net of taxes that the 10-Ks "
              f"list, amortization included, are {listed}")
    if excluded:
        norm += "; FY12 is out of the EPS history: " + EXCL12
    text_src = {"HQ8", "HQ33"} | (set() if 2003 not in years else {"HQ9", "HQ10", "HQ11"})
    first = {} if 2003 not in years else copy.deepcopy(prevv["eps_first_excluded"])
    dv = next((x for x in reversed(DV) if x["published"] <= SOURCES[sid]["published"]), None)     # the rate standing on the 10-K's day
    v = {
        "published": SOURCES[sid]["published"],
        "sources": sorted(set(g["epss"].values()) | set(g["revs"].values()) | set(g["shs"].values()) | {sid} | text_src | (
            {D["Q412"][0]} if excluded else set()), key=sidn),
        "fy_label": FY, "tenk": f"FY{fy}", "kind": "DURABLE", "why": why,
        "offshore": {"rivals": rivals, "own": OWN, "named": True},
        "eps_normalized": g["eps"], "eps_sources": g["epss"], "eps_published": {y: SOURCES[s]["published"] for y, s in g["epss"].items()},
        "eps_excluded": excluded, "eps_first_excluded": first,
        "revenue_usd_b": g["rev"], "revenue_sources": g["revs"], "diluted_shares_m": g["sh"], "shares_sources": g["shs"],
        "shares_published": {y: SOURCES[s]["published"] for y, s in g["shs"].items()}, "eps_rows": g["rows"],
        "one_off_test": tests, "normalization": norm, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": r2(d["oi"] / d["rev"] * 100),
        "prev_fy_op_margin_note": f"{FY} {'earnings' if d['oi'] > 0 else 'loss'} from operations {usd_m(d['oi'])} / net revenue {money(d['rev'])} (FY{fy} 10-K)",
        "prev_fy_pretax_margin": r2(d["pti"] / d["rev"] * 100),
        "prev_fy_pretax_margin_note": f"{FY} {'earnings' if d['pti'] > 0 else 'loss'} before taxes {usd_m(d['pti'])} / net revenue {money(d['rev'])} (FY{fy} 10-K)",
        "prev_fy_gross_margin": r2((d["rev"] - d["cos"]) / d["rev"] * 100), "prev_fy_sales_growth": r1(pctu(prev["rev"], d["rev"])),
        "tax_rate": round(d["tax"] / d["pti"], 4),
        "tax_note": f"{FY} provision for taxes {money(d['tax'])} / {'earnings' if d['pti'] > 0 else 'loss'} before taxes {usd_m(d['pti'])} (FY{fy} 10-K)",
        "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": FY,
        "fcf_note": f"net cash provided by operating activities {money(ocf[0])} less investment in property, plant and equipment {money(abs(capex[0]))}",
        "dividend_annual": 0.32 if not dv else round(4 * dv["quarterly"], 4),
        "dividend_note": dv["note"] if dv else f"4 x $0.08: '{quote(p, DIVQ)}' (FY2010 10-K)",
        "business_line": OLD["history_vintages"][-1]["business_line"], "groups": groups, "groups_rows": segrows,
        "groups_basis": f"{FY} net revenue by segment before inter-segment eliminations (FY{fy} 10-K)",
        "company": "Hewlett-Packard Company", "exchange": "New York Stock Exchange", "pe_window_start": "2002-11-01",
        "rows": [x for k in ("rev", "cos", "oi", "pti", "tax", "ni") for x in d["rows"][k]] + [rf, rg]}
    if fy >= 2011:
        v["cloud"] = {"doc": f"FY{fy} 10-K", "risk": quote(p, CLOUDQ[fy]), "offering": quote(p, {
            2011: "strong demand from public and private cloud customers",
            2012: "invest and expand into cloud computing, security, and information management and analytics",
            2013: "invest and expand into cloud computing, security, big data and mobility"}[fy])}
    NEWV.append(v)


vintage(2010)
vintage(2011)
# FY2012: a loss after its charges. The release's non-GAAP EPS is a profit, but it also leaves out the amortization of purchased intangible
# assets; what remains without the one-offs alone is no published figure, so the year is a distorted latest year (method r2)
P12, P12K = D["Q412"][1], D["K12"][1]
NG12 = quote(P12, "Full-year non-GAAP diluted EPS was $4.05, down 17% from the prior-year period.")
quote(P12, "related to the impairment of goodwill and purchased intangible assets, restructuring charges, amortization of purchased intangible assets, "
           "charges relating to the wind down of non-strategic businesses and acquisition-related charges.")
imp, IMPROW = row(P12K, r"Impairment of goodwill and purchased intangible assets", SELA, n=5)
t12 = one_off(P12K, 2012, ST[2012][2012]["ni"])
assert t12["net_earnings_m"] == -12650 and t12["net_earnings_m"] + t12["charges_net_of_tax_m"] - t12["amortization_before_taxes_m"] > 0
_ex = lambda charges: ("a loss of $(6.41) a diluted share, " + charges + "; the non-GAAP $4.05 also leaves out the amortization of purchased intangible "
                       "assets, so no figure excluding only one-offs is published, and method r2 leaves out a distorted latest year with its own days")
EXCL12 = _ex(f"after listed charges of ${t12['charges_net_of_tax_m']:,.0f}M net of taxes (the impairment of goodwill and purchased intangible assets alone is "
             f"${imp[0]:,.0f}M before taxes, FY2012 10-K)")
vintage(2012)
# the 8-K of 2013-02-21: fiscal 2012 by the segments of fiscal 2013, consolidated results unchanged; a vintage of its own for the segment lines
sid, p, acc = D["SEG"]
p8 = path(acc, "8-K__*")
SAME = quote(p8, "none of these changes impacted HP’s previously reported consolidated net revenue, earnings from operations, net earnings or net "
                 "earnings per share.")
lines = text(p)[2]
i0 = next(k for k in range(len(lines)) if re.match(r"Total HP consolidated net revenue \| 30,036 ", lines[k]))
j0 = next(k for k in range(len(lines)) if re.match(r"Total HP consolidated net revenue \| 32,302 ", lines[k]))
g_, r_ = [], []
for name in SEGS[2013]:
    a, b = (next(x for x in lines[k - 16:k] if x.startswith(name + " |")) for k in (i0, j0))
    CHECK.setdefault(p, []).extend([a, b])
    x1, x0 = num(cells_of(a)[5]), num(cells_of(b)[5])
    g_.append([name, round(x1 / 1000, 4), r1(pctu(x0, x1))])
    r_ += [a, b]
assert round(sum(x[1] for x in g_) * 1000) == 123537 and num(cells_of(lines[i0])[5]) == SEL[2012][2012]["rev_m"]
v = copy.deepcopy(NEWV[-1])
v.update(published=SOURCES[sid]["published"], sources=sorted({*v["sources"], sid}, key=sidn), groups=sorted(g_, key=lambda x: -x[1]), groups_rows=r_,
         groups_basis="FY12 net revenue by segment before inter-segment eliminations, on the segments of fiscal 2013 (8-K of 2013-02-21)",
         recast=SAME)
NEWV.append(v)
vintage(2013)
for w in SEGS[2013]:                                               # the FY2013 10-K repeats the recast fiscal 2012 (asserted)
    ln = next(x for x in NEWV[-1]["groups_rows"] if x.startswith(w))
    assert num(cells_of(ln)[2]) == round(next(x[1] for x in g_ if x[0] == w) * 1000), w

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
QTR = r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$"               # the three-month statement: the quarter, the quarter before, a year ago
YTD = r"^Net revenue \| [\d,]+ \| [\d,]+$"
BS = r"^Current assets:"
LAB = dict(sales=r"Net revenue", cos=r"Cost of sales", rd=r"Research and development", sga=r"Selling, general and administrative",
           op=EARN + r" from operations", pti=EARN + r" before taxes", tax=r"(?i)\(?(provision|benefit)\)?.* for taxes(\([a-z]\))?",
           ni=r"(?i)net (\(loss\) )?earnings( \(loss\))?")


def stmt(p, at, n):
    def one(label, after=None):
        lines = text(p)[2]
        i = next(k for k in range(len(lines)) if re.search(at, lines[k]))
        if after:
            i = next(k for k in range(i, len(lines)) if re.search(after, lines[k]))
        for ln in lines[i:]:
            c = cells_of(ln)
            body = [x for x in c[1:] if x and not re.fullmatch(r"\([a-z]\)", x)]
            if re.fullmatch(label, re.sub(r"\([a-z]\)$", "", c[0])) and len(body) == n and all(NUMCELL.match(x) for x in body):
                CHECK.setdefault(p, []).append(ln)
                return [num(x) for x in body], ln
        raise AssertionError((p, label))
    g = {k: one(r) for k, r in LAB.items()}
    g["eps"] = one(r"Diluted", r"(?i)^Net (\(loss\) )?earnings (\(loss\) )?per share")
    g["shares"] = one(r"Diluted", r"(?i)^Weighted[- ]average shares used")
    for a, b, c in zip(g["pti"][0], g["tax"][0], g["ni"][0]):       # the sign of the tax line varies between releases: pre-tax less net
        assert abs(abs(a - c) - abs(b)) < 1.5, (p, a, b, c)
    return g


def qtr(key, quarter, fy, q, period_end, release, inv_key, next_print, cc, lead, note=None):
    sid, p, acc = D[key]
    day, when = pub(acc)
    g = stmt(p, QTR, 3)
    v = {k: x[0] for k, x in g.items()}
    inv, inv_row = row(p, r"Inventory", BS, n=2)
    cash, c1 = row(p, r"Cash and cash equivalents", BS, n=2)
    try:                                       # the balance sheets of fiscal 2011 on show no short-term investments
        sti, c2 = row(p, r"Short-term investments", BS, n=2)
    except AssertionError:
        sti, c2 = None, None
    npay, c3 = row(p, r"Notes payable and short-term borrowings", BS, n=2)
    ltd, c4 = row(p, r"Long-term debt", BS, n=2)
    if inv_key == key:                         # a Q4: the release's prior year-end column
        ip = (inv[1], sid, inv_row)
    elif inv_key in D:
        x, ln = row(D[inv_key][1], r"Inventory", BS, n=2)
        ip = (x[0], D[inv_key][0], ln)
    else:                                      # a quarter of fiscal 2009: that print's own row in the 2008-2009 sheet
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
    buy = quote(p, re.search(r"HP’s dividend payment (of \$[\d.]+ per share )?in the .*? million\. HP also utilized .*? open market\.", text(p)[0]).group(0))
    quote(p, lead)
    before = when.endswith("before the open")
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release,
          "release_time": f"before the open: 8-K {when}" if before else f"after the close: 8-K {when}; public before the open of the next trading day",
          "period_end": period_end, "raw": raw,
          "rows": {k: x[1] for k, x in g.items()} | dict(inv=inv_row, cash=c1, investments=c2, notes_payable=c3, ltd=c4),
          "inventory_prior_row": {"source": ip[1], "row": ip[2]}, "extra_sources": sorted({ip[1]} - {sid}, key=sidn),
          "sales_b": round(s[0] / 1000, 4), "sales_pct": r1(sg), "sales_cc_pct": cc, "seq_pct": r1(pctu(s[1], s[0])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pctu(ox0, ox)), "opex_gap_pp": r1(pctu(ox0, ox) - sg),
          "inventory_b": round(inv[0] / 1000, 4), "inventory_pct": r1(pctu(ip[0], inv[0])), "inventory_gap_pp": r1(pctu(ip[0], inv[0]) - sg),
          "eps_q": v["eps"][0], "eps_q_prior": v["eps"][2], "diluted_shares_m": v["shares"][0],
          "cash_b": round((cash[0] + (sti[0] if sti else 0)) / 1000, 3), "ltd_b": round(ltd[0] / 1000, 3),
          "debt_note": f"debt ${(ltd[0] + npay[0]) / 1000:.3f}B",
          "sales_note": f"net revenue {money(s[0])} vs {money(s[2])} a year earlier, {money(s[1])} the quarter before; '{lead}'",
          "inventory_note": f"inventory {money(inv[0])} ({period_end}) vs {money(ip[0])} a year earlier (" +
                            ("the release's prior year-end column)" if inv_key == key else "the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS {loss(v['eps'][0])} vs {loss(v['eps'][2])}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print, "cash_return_text": f"'{buy}' ({quarter} release)"}
    if not sti:
        pr["cash_label"] = "Cash and cash equivalents"
    if note:
        pr["note"] = "'" + "' '".join(quote(p, x) for x in note) + "'"
    if q == 4:                                 # the full year extends the history from the release until the 10-K
        f, rel = f"FY{fy % 100:02d}", f"{quarter} release"
        yy = stmt(p, YTD, 2)
        y = {k: x[0] for k, x in yy.items()}
        word = lambda x: "earnings" if x > 0 else "loss"
        tax = y["pti"][0] - y["ni"][0]
        a = pr["fy_actual"] = {
            "fy": fy, "fy_label": f, "eps_normalized": y["eps"][0], "revenue_usd_b": round(y["sales"][0] / 1000, 6),
            "diluted_shares_m": y["shares"][0], "normalization_note": f"{f} from the {rel} (GAAP)",
            "op_margin": r2(y["op"][0] / y["sales"][0] * 100),
            "op_margin_note": f"{f} {word(y['op'][0])} from operations {usd_m(y['op'][0])} / net revenue {money(y['sales'][0])} ({rel})",
            "pretax_margin": r2(y["pti"][0] / y["sales"][0] * 100),
            "pretax_margin_note": f"{f} {word(y['pti'][0])} before taxes {usd_m(y['pti'][0])} / net revenue {money(y['sales'][0])} ({rel})",
            "gross_margin": r2((1 - y["cos"][0] / y["sales"][0]) * 100), "sales_growth": r1(pctu(y["sales"][1], y["sales"][0])),
            "tax_rate": round(tax / y["pti"][0], 4),
            "tax_note": f"{f} provision for taxes {money(tax)} / {word(y['pti'][0])} before taxes {usd_m(y['pti'][0])}", "rows": [x[1] for x in yy.values()]}
        d = ST[fy][fy]                         # the 10-K that follows agrees with the release (asserted)
        assert (d["sh"], d["rev"], SEL[fy][fy]["eps"], d["oi"], d["pti"], d["tax"]) == (
            y["shares"][0], y["sales"][0], y["eps"][0], y["op"][0], y["pti"][0], tax), fy
        if fy == 2012:                         # out of the history on the release's own words and figures
            ch = quote(p, "Full year non-GAAP earnings information excludes after tax costs of $20.7 billion, or $10.46 per diluted share")
            a.update(eps_normalized=None, eps_gaap=y["eps"][0], excluded_note=_ex("after charges the Q4 FY12 release puts at $20.7 billion after tax"),
                     excluded_quotes=[ch, NG12], normalization_note="FY12 is out of the EPS history: " + _ex(
                         "after charges the Q4 FY12 release puts at $20.7 billion after tax"))
    PR.append(pr)


L = "HP today announced financial results for its "
qtr("Q110", "Q1 FY10", 2010, 1, "2010-01-31", "Feb 17", "Q1 FY09", "Q2 FY10 print (May)", 5, L + "first fiscal quarter ended Jan. 31, 2010, with net "
    "revenue of $31.2 billion, up 8% from a year earlier and up 5% when adjusted for the effects of currency.")
qtr("Q210", "Q2 FY10", 2010, 2, "2010-04-30", "May 18", "Q2 FY09", "Q3 FY10 print (August)", 9, L + "second fiscal quarter ended April 30, 2010, with net "
    "revenue of $30.8 billion, up 13% from a year earlier including a favorable currency benefit of four percentage points.",
    ["ProCurve revenue increased 31%, and HP Networking overall increased 58% year-over-year including the impact of the 3Com acquisition."])
qtr("Q310", "Q3 FY10", 2010, 3, "2010-07-31", "Aug 19", "Q3 FY09", "Q4 FY10 print (November)", 10, L + "third fiscal quarter ended July 31, 2010, with net "
    "revenue of $30.7 billion, up 11.4% from a year earlier including a favorable currency benefit of approximately one percentage point.")
qtr("Q410", "Q4 FY10", 2010, 4, "2010-10-31", "Nov 22", "Q410", "Q1 FY11 print (February)", 9, L + "fourth fiscal quarter ended October 31, 2010, with net "
    "revenue of $33.3 billion, up 8% from the prior-year period including a slight negative currency impact of about one percentage point.")
qtr("Q111", "Q1 FY11", 2011, 1, "2011-01-31", "Feb 22", "Q110", "Q2 FY11 print (May)", 4,
    "Net revenue of $32.3 billion was up 4% from the prior-year period both as reported and in constant currency.")
qtr("Q211", "Q2 FY11", 2011, 2, "2011-04-30", "May 17", "Q210", "Q3 FY11 print (August)", 1,
    "Net revenue of $31.6 billion was up 3% from the prior-year period as reported and up 1% when adjusted for the effects of currency.",
    ["HP’s revised outlook for the third quarter and the full year fiscal 2011 reflects an expected near-term impact from the Japan earthquake and related "
     "events, continued softness in sales of consumer PCs, and reduced operating profit expectations for Services."])
qtr("Q311", "Q3 FY11", 2011, 3, "2011-07-31", "Aug 18", "Q310", "Q4 FY11 print (November)", -2,
    "For the quarter, net revenue of $31.2 billion was up 1% from the prior-year period as reported and down 2% when adjusted for the effects of currency.",
    ["HP announced that its board of directors has authorized the exploration of strategic alternatives for the company’s Personal Systems Group.",
     "HP will discontinue operations for webOS devices, specifically the TouchPad and webOS phones.",
     "HP announced the terms of a recommended transaction for all of the outstanding shares of Autonomy Corporation plc"])
qtr("Q411", "Q4 FY11", 2011, 4, "2011-10-31", "Nov 21", "Q411", "Q1 FY12 print (February)", None,
    "Non-GAAP net revenue of $32.3 billion was down 3% from the prior-year period as reported and down 6% when adjusted for the effects of currency.",
    ["related to the wind down of HP’s webOS device business, impairment of goodwill and purchased intangible assets, amortization of purchased intangible "
     "assets, restructuring charges and acquisition-related charges."])
qtr("Q112", "Q1 FY12", 2012, 1, "2012-01-31", "Feb 22", "Q111", "Q2 FY12 print (May)", -8,
    "For the quarter, net revenue of $30.0 billion was down 7% from the prior-year period, and down 8% when adjusted for the effects of currency.")
qtr("Q212", "Q2 FY12", 2012, 2, "2012-04-30", "May 23", "Q211", "Q3 FY12 print (August)", -3,
    "For the quarter, net revenue of $30.7 billion was down 3% year over year both as reported and when adjusted for the effects of currency.",
    ["Based on the preliminary results of that analysis, HP expects to record an impairment charge of up to approximately $1.2 billion that will be included "
     "in its GAAP financial results for its third fiscal quarter."])
qtr("Q312", "Q3 FY12", 2012, 3, "2012-07-31", "Aug 22", "Q311", "Q4 FY12 print (November)", -2,
    "For the quarter, net revenue of $29.7 billion was down 5% year over year and down 2% when adjusted for the effects of currency.",
    ["Third quarter non-GAAP earnings information excludes after-tax costs of $10.8 billion, or $5.49 per diluted share, related to the amortization and "
     "impairment of purchased intangible assets, the impairment of goodwill, restructuring charges, acquisition-related charges"])
qtr("Q412", "Q4 FY12", 2012, 4, "2012-10-31", "Nov 20", "Q412", "Q1 FY13 print (February)", -4,
    "net revenue of $30.0 billion was down 7% year over year and down 4% when adjusted for the effects of currency.",
    ["HP recorded a non-cash charge for the impairment of goodwill and intangible assets within its Software segment of approximately $8.8 billion in the "
     "fourth quarter of its 2012 fiscal year."])
qtr("Q113", "Q1 FY13", 2013, 1, "2013-01-31", "Feb 21", "Q112", "Q2 FY13 print (May)", -4,
    "For the first quarter, net revenue of $28.4 billion was down 6% year over year and down 4% when adjusted for the effects of currency.")
qtr("Q213", "Q2 FY13", 2013, 2, "2013-04-30", "May 22", "Q212", "Q3 FY13 print (August)", -9,
    "For the second quarter, net revenue of $27.6 billion was down 10% year over year and down 9% when adjusted for the effects of currency.")
qtr("Q313", "Q3 FY13", 2013, 3, "2013-07-31", "Aug 21", "Q312", "Q4 FY13 print (November)", -7,
    "For the third quarter, net revenue of $27.2 billion was down 8% year over year and down 7% when adjusted for the effects of currency.")
qtr("Q413", "Q4 FY13", 2013, 4, "2013-10-31", "Nov 26", "Q413", "Q1 FY14 print (February)", -1,
    "Fourth quarter net revenue of $29.1 billion was down 3% from the prior-year period and down 1% when adjusted for the effects of currency.")
BYQ = {p["quarter"]: p for p in OLD["prints"] + PR}
for a, b in zip(PR, PR[1:]):                   # a release's quarter-before column is the release before it: no revenue restated in the range
    assert b["raw"]["sales_prev_q_m"] == a["raw"]["sales_m"] and b["eps_q"] is not None, b["quarter"]
for p in PR[4:]:
    assert p["raw"]["sales_prior_m"] == BYQ[f"{p['quarter'][:5]}{p['fy'] - 2001:02d}"]["raw"]["sales_m"], p["quarter"]

# the revision of the Q1 FY10 print (8-K of 2010-03-05): a larger litigation reserve takes $73M from net earnings; it changes no line that a
# signal reads. The fields it moves, from its own date; no print of its own, so the weekly dates do not follow it
sid, p, acc = D["REV"]
g, o = stmt(p, QTR, 3), PR[0]
for k in ("sales", "cos", "rd", "sga", "op", "shares"):
    assert g[k][1].split(" |", 1)[1] == o["rows"][k].split(" |", 1)[1], k
inv, _ = row(p, r"Inventory", BS, n=2)
assert inv[0] == o["raw"]["inventory_m"] and (g["eps"][0][0], o["eps_q"]) == (0.93, 0.96)
assert BYQ["Q2 FY10"]["rows"]["eps"] == "Diluted | 0.91 | 0.93 | 0.71"
REVQ = quote(p, "The revisions reflect an increase in the amount of the contingency reserve previously established in connection with the litigation and "
                "resulted in a negative impact on HP’s first quarter net earnings of approximately $73 million, or $0.03 per diluted share.")
NOG = quote(p, "HP did not provide updated guidance for either its second fiscal quarter or the remainder of its 2010 fiscal year.")
REVISIONS = [{"published": SOURCES[sid]["published"], "source": sid, "quarter": "Q1 FY10", "eps_q": g["eps"][0][0],
              "eps_note": f"GAAP diluted EPS ${g['eps'][0][0]:.2f} (revised from ${o['eps_q']:.2f} by the 8-K of 2010-03-05) vs ${o['eps_q_prior']:.2f}",
              "note": f"'{REVQ}' '{NOG}'", "rows": [g[k][1] for k in ("pti", "tax", "ni", "eps")]}]

# ── guides: the next quarter's revenue and the fiscal year's revenue and GAAP EPS, in numbers. From the Q4 FY11 release on none guides revenue ─
G, FG = [], []
N = r"\$(\d+(?:\.\d+)?)"
WORD = {"eight": 8, "nine": 9}


def quote_parts(p, s):
    """A quotation in one piece, or in pieces joined by ' ... ' where the page break of the filing falls inside the sentence."""
    for x in s.split(" ... "):
        quote(p, x)
    return s


def base(quarter, by):
    """The net revenue of a quarter from the latest filing public on the guide's date that reports it."""
    best = None
    for x in OLD["prints"] + PR:
        if x["published"] <= by and x["quarter"] == quarter:
            best = (x["raw"]["sales_m"], x["source"])
        if x["published"] <= by and quarter in x.get("restated_quarters", {}):
            best = (x["restated_quarters"][quarter], x["source"])
    return best


def guide(key, doc, quarter, q, kind="level", display=None):
    sid, p, _ = D[key]
    prior_q = f"{quarter[:5]}{int(quarter[5:]) - 1:02d}"
    b, bsid = base(prior_q, sidday(key))
    x = [round(float(t) * 1000, 1) for t in re.findall(N, quote(p, q))]
    lv = [x[0], x[-1]]
    g = {"fy": 2000 + int(quarter[-2:]), "published": sidday(key), "source": sid, "doc": doc, "quarter": quarter, "quote": q, "kind": kind,
         "prior_label": prior_q, "prior_sales_m": b, "prior_source": bsid, "level_m": lv, "reported_pct": [r1(pctu(b, t)) for t in lv]}
    g["yoy_pct"] = list(g["reported_pct"])     # no release of the range states a currency effect for the guided quarter
    if display:
        g["display"] = quote(p, display)
    G.append(g)


def fyguide(key, doc, fy, eps_q, rev_q=None, scope=None):
    sid, p, _ = D[key]
    g = {"fy": fy, "published": sidday(key), "source": sid, "doc": doc, "eps_quote": quote_parts(p, eps_q)}
    e = eps_q.replace(" ... ", " ")
    G_ = r"(?<!non-)GAAP diluted (?:net )?(?:EPS|earnings per share)(?: is expected)?(?: to be)?(?: in the range)?(?: of)?(?: approximately)? "
    m = re.search(r"GAAP loss per share to be in the range of " + N + " to " + N, e)
    if m:                                      # a guided loss: no P/E, read as no numeric guide (the LLY 2008 and CRM rule)
        g["eps_loss_range"] = [float(m[1]), float(m[2])]
    elif re.search(G_ + "at least " + N, e):   # a one-sided bound: no field, the last numeric range stands (the UNH, IBM and CAT rule)
        g["eps_bound"] = float(re.search(G_ + "at least " + N, e)[1])
    else:
        m = re.search(G_ + N + "(?: to " + N + ")?", e)
        g["eps_range"] = [float(m[1]), float(m[2] or m[1])]
    if rev_q:
        g["revenue_quote"] = quote(p, rev_q)
        m = re.search(r"growth of approximately (\w+) to (\w+) percent", rev_q)
        if m:
            g["revenue_pct"] = [float(WORD[m[1]]), float(WORD[m[2]])]
        else:
            x = [round(float(t) * 1000, 1) for t in re.findall(N, rev_q)][:2]
            g["revenue_m"] = [x[0], x[-1]]
    if scope:
        g["scope"] = quote(p, scope)
    FG.append(g)


NO3 = "These estimates for both the second quarter and full year fiscal 2010 do not reflect the potential impact of the proposed acquisition of 3Com " \
      "Corporation that HP announced on Nov. 11, 2009."
NOP = "However, HP has not included any revenue associated with the Palm acquisition in its revenue outlook for either the third quarter or the full year " \
      "fiscal 2010."
guide("Q110", "Q1 FY10 release", "Q2 FY10", "For the second quarter of fiscal 2010, HP expects revenue of approximately $29.4 billion to $29.7 billion", display=NO3)
fyguide("Q110", "Q1 FY10 release", 2010, "HP expects full year fiscal 2010 GAAP diluted EPS to be in the range of $3.79 to $3.86",
        "HP estimates full year fiscal 2010 revenue will be approximately $121.5 billion to $122.5 billion", NO3)
guide("Q210", "Q2 FY10 release", "Q3 FY10", "For the third quarter of fiscal 2010, HP estimates revenue of approximately $29.7 billion to $30.0 billion", display=NOP)
fyguide("Q210", "Q2 FY10 release", 2010, "HP expects full year fiscal 2010 GAAP diluted EPS to be in the range of $3.76 to $3.81",
        "HP expects full year fiscal 2010 revenue growth of approximately eight to nine percent.", NOP)
guide("P0810", "8-K of 2010-08-06", "Q3 FY10", "HP is announcing preliminary results for the third fiscal quarter 2010, with revenue of approximately $30.7 billion",
      "preliminary")
guide("P0810", "8-K of 2010-08-06", "Q4 FY10", "For the fourth fiscal quarter of 2010, HP estimates revenue of approximately $32.5 billion to $32.7 billion")
fyguide("P0810", "8-K of 2010-08-06", 2010, "FY10 GAAP diluted EPS is expected to be in the range of ... $3.62 to $3.64",
        "For the full year, HP now expects revenue in the range of $125.3 billion to $125.5 billion.")
guide("Q310", "Q3 FY10 release", "Q4 FY10", "For the fourth quarter of fiscal 2010, HP estimates revenue of approximately $32.5 billion to $32.7 billion")
fyguide("Q310", "Q3 FY10 release", 2010, "HP expects FY10 GAAP diluted EPS to be in the range of $3.62 to $3.64",
        "For the full year, HP expects revenue in the range of $125.3 billion to $125.5 billion.")
fyguide("SAM10", "8-K of 2010-09-28", 2011, "GAAP diluted earnings per share in the range of $4.35 to $4.45",
        "For the full fiscal year, HP expects revenue of approximately $131.5 billion to $133.5 billion")
guide("Q410", "Q4 FY10 release", "Q1 FY11", "For the first quarter of fiscal 2011, HP estimates revenue of approximately $32.8 billion to $33.0 billion")
fyguide("Q410", "Q4 FY10 release", 2011, "GAAP diluted EPS in the range of $4.42 to $4.52",
        "HP expects full year fiscal 2011 revenue in the range $132 billion to $133.5 billion",
        "GAAP and non-GAAP diluted EPS includes a one-time gain of approximately $0.04 per share primarily related to the disposition of real estate.")
guide("Q111", "Q1 FY11 release", "Q2 FY11", "For the second quarter of fiscal 2011, HP estimates revenue of approximately $31.4 billion to $31.6 billion")
fyguide("Q111", "Q1 FY11 release", 2011, "GAAP diluted EPS in the range of $4.46 to $4.54",
        "HP expects full year fiscal 2011 revenue in the range $130 billion to $131.5 billion")
guide("Q211", "Q2 FY11 release", "Q3 FY11", "For the third quarter of fiscal 2011, HP estimates revenue of approximately $31.1 billion to $31.3 billion")
fyguide("Q211", "Q2 FY11 release", 2011, "GAAP diluted EPS of at least $4.27",
        "HP expects full year fiscal 2011 revenue in the range of $129 billion to $130 billion")
guide("Q311", "Q3 FY11 release", "Q4 FY11", "For the fourth quarter of fiscal 2011, HP estimates revenue of approximately $32.1 billion to $32.5 billion")
fyguide("Q311", "Q3 FY11 release", 2011, "GAAP diluted EPS of $3.59 to $3.70",
        "HP expects full year fiscal 2011 revenue in the range $127.2 billion to $127.6 billion")
fyguide("Q411", "Q4 FY11 release", 2012, "HP expects full year fiscal 2012 non-GAAP diluted EPS of at least $4.00 and GAAP diluted EPS of approximately $3.20.")
fyguide("Q112", "Q1 FY12 release", 2012, "There is no change to HP’s previously provided full year fiscal 2012 outlook of non-GAAP diluted EPS of at least $4.00 "
        "and GAAP diluted EPS of approximately $3.20.")
fyguide("Q212", "Q2 FY12 release", 2012, "For the full year fiscal 2012, HP now estimates non-GAAP diluted EPS to be in the range of $4.05 to $4.10 and GAAP "
        "diluted EPS to be in the range of $2.25 to $2.30.")
fyguide("Q312", "Q3 FY12 release", 2012, "HP now estimates its fiscal 2012 GAAP loss per share to be in the range of $2.23 to $2.25.")
fyguide("SAM12", "8-K of 2012-10-03", 2013, "For the full fiscal year, HP expects GAAP diluted earnings per share in the range of $2.10 to $2.30")
fyguide("Q412", "Q4 FY12 release", 2013, "GAAP diluted EPS to be in the range of $2.10 to $2.30, in-line with HP’s previously communicated outlook.")
fyguide("Q113", "Q1 FY13 release", 2013, "GAAP diluted EPS to be in the range of $2.30 to $2.50, in line with HP’s previously communicated outlook.")
fyguide("Q213", "Q2 FY13 release", 2013, "GAAP diluted EPS to be in the range of $2.50 to $2.60, in line with HP’s previously communicated outlook.")
fyguide("Q313", "Q3 FY13 release", 2013, "GAAP diluted EPS to be in the range of $2.67 to $2.71, in line with HP’s previously communicated outlook.")
fyguide("SAM13", "8-K of 2013-10-09", 2014, "For the full fiscal year, HP expects GAAP diluted earnings per share in the range of $2.85 to $3.05")
fyguide("Q413", "Q4 FY13 release", 2014, "GAAP diluted net EPS to be in the range of $2.85 to $3.05")
for k in ("Q411", "Q112", "Q212", "Q312", "Q412", "Q113", "Q213", "Q313", "Q413", "SAM12"):      # no outlook sentence on revenue
    assert not re.search(r"HP (now )?(expects|estimates) [^.]*(revenue of approximately|revenue in the range|revenue growth of|revenue will be)", text(D[k][1])[0]), k
a, b = (next(g for g in FG if g["source"] == D[k][0]) for k in ("P0810", "Q310"))   # the release repeats the preliminary 8-K's ranges
assert (a["eps_range"], a["revenue_m"]) == (b["eps_range"], b["revenue_m"]) and round(BYQ["Q3 FY10"]["raw"]["sales_m"], -2) == 30700

# ── notes: what an 8-K between two releases says (display only, until the next release) ───────────────────────────────────────────
NOTES = []
for key, lead, t in [
        ("PALM", "", "HP to Acquire Palm for $1.2 Billion"),
        ("ESR", "", "HP expects to eliminate the positions of approximately 9,000 employees over that multi-year period."),
        ("P0810", "", "Chairman, Chief Executive Officer and President Mark Hurd has decided with the Board of Directors, to resign his positions effective immediately."),
        ("P0810", "", "In the third quarter, preliminary GAAP diluted earnings per share (EPS) were approximately $0.75"),
        ("BB10", "", "On August 29, 2010, the Board of Directors of HP authorized an additional $10.0 billion for future repurchases of its outstanding shares "
         "of common stock."),
        ("PAR", "the agreement to buy 3PAR: ", "increase the purchase price to $33.00 per Share (the “Offer Price”), net to the seller in cash"),
        ("ARC", "", "commence a cash tender offer for all outstanding shares of ArcSight’s common stock (the “Shares”) at a purchase price of $43.50 per Share"),
        ("SAM10", "fiscal 2011 outlook: ", "GAAP diluted earnings per share in the range of $4.35 to $4.45"),
        ("CEO10", "", "its Board of Directors had elected Léo Apotheker as President and Chief Executive Officer of HP effective on November 1, 2010"),
        ("BB11", "", "authorized an additional $10.0 billion for future repurchases of its outstanding shares of common stock."),
        ("CEO11", "", "Léo Apotheker terminated as President and Chief Executive Officer of Hewlett-Packard Company (“HP”), effective immediately."),
        ("AUTC", "the offer for Autonomy: ", "all conditions relating to the Offer had been satisfied or waived, and the Offer was unconditional in all respects."),
        ("PSG", "", "HP announced that it has completed that evaluation and decided that PSG will remain part of HP."),
        ("DIV12", "", "the HP Board of Directors authorized a 10% increase in HP’s regular quarterly cash dividend"),
        ("IMP", "", "HP expects to record a non-cash pre-tax charge for the impairment of goodwill within its Services segment of approximately $8 billion in the "
         "third quarter of its fiscal 2012."),
        ("IMP", "", "HP now expects third quarter fiscal 2012 GAAP EPS to be in the range of ($4.31) to ($4.49) including the GAAP tax impact on the impairment."),
        ("SAM12", "fiscal 2013 outlook: ", "HP expects GAAP diluted earnings per share in the range of $2.10 to $2.30"),
        ("DIV13", "", "the HP Board of Directors authorized a 10% increase in HP’s regular quarterly cash dividend"),
        ("SAM13", "fiscal 2014 outlook: ", "HP expects GAAP diluted earnings per share in the range of $2.85 to $3.05")]:
    sid, p, acc = D[key]
    NOTES.append({"published": SOURCES[sid]["published"], "source": sid, "text": f"{lead}'{quote(p, t)}' (8-K accepted {SOURCES[sid]['filed'][9:19]})"})

facts["_doc"] = ("Dated fact sheet for the HPQ retrospectives (retro/README.md, 'HPQ'), generated by retro/generators/hpq/gen_hpq.py (2008-2009) and "
                 "gen_hpq_2010.py (2010-2013) from Hewlett-Packard's own filings. Every value carries a source id and its publication date; the builder "
                 "reads nothing published after AS_OF.")
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: sidn(kv[0])))
for k, x in (("history_vintages", NEWV), ("prints", PR), ("guides", G), ("fy_guides", FG), ("notes", NOTES), ("dividends", DV)):
    facts[k] = facts[k] + x
facts["print_revisions"] = REVISIONS
for k, x in OLD.items():                       # every earlier fact unchanged
    if k == "sources":
        assert all(facts[k][s] == x[s] for s in x)
    elif isinstance(x, list):
        assert facts[k][:len(x)] == x, k
    elif k != "_doc":
        assert facts[k] == x, k
for k in ("history_vintages", "prints", "guides", "fy_guides", "notes", "dividends"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), k
out = A.out or os.path.join(REPO, "retro", "facts", "HPQ.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
chk = A.checklist or os.path.join(SP, "checklist_hpq_2010.json")
with open(chk, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(facts['sources'])} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints, {len(facts['guides'])} quarter "
      f"guides, {len(facts['fy_guides'])} fiscal-year guides, {len(facts['notes'])} notes, {len(DV)} dividends")
for v in NEWV:
    print(v["published"], v["eps_normalized"], v["diluted_shares_m"], v["sources"], v["groups"], v["fcf_b"], v["tax_rate"], v["prev_fy_op_margin"])
for p in PR:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "sales_cc_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
          "op_margin_bp", "opex_gap_pp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior", "cash_b", "debt_note")))
for g in G:
    print(g["published"], g["quarter"], g["kind"], g["level_m"], g["prior_sales_m"], g["yoy_pct"])
for g in FG:
    print(g["published"], g["fy"], g.get("eps_range") or g.get("eps_loss_range") or g["eps_bound"], g.get("revenue_m") or g.get("revenue_pct"))
