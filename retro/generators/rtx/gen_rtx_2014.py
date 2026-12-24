#!/usr/bin/env python3
"""
Extend retro/facts/RTX.json with 2014-2017 (retro/README.md, "RTX 2014-2017"). It runs gen_rtx_2010.py first (which runs gen_rtx.py), appends
the filings accepted from 2014-01-22 to 2017-12-31, and asserts that each earlier fact is unchanged.

    the downloads of gen_rtx_2010.py, then
    python3 retro/tools/edgar.py fetch 101829 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/rtx/gen_rtx_2014.py DIR     # -> retro/facts/RTX.json, DIR/checklist.json, DIR/adjusted_margins.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Do not run gen_rtx.py or gen_rtx_2010.py by itself any more: each writes its own shorter sheet.

What changes in these filings, each read from its own document:
- the Q4 2014 release came after the close of 2015-01-26 and counts from 2015-01-27; every other release came before the open;
- from the Q3 2015 release Sikorsky is in discontinued operations, and four segments remain. The Q4 2015 release is the first filing with 2014
  on that basis ('restates'), and the FY2015 10-K recasts 2011-2014;
- the guides of June and July 2015 come with and without Sikorsky: see the notes on them;
- the Q4 2015 release is the first filing with a full year's 'Adjusted Diluted Earnings Per Share from Continuing Operations', for 2015 and 2014,
  and every guide from then on is on it. EPS takes the company's figure from there (method r2: a one-off charge with a company-published figure
  without it), and each year keeps its reported figure in 'eps_detail' ('reported');
- the signals stay as reported, restructuring and one-time items included, as in every earlier print. The company's adjusted segment margins go
  to DIR/adjusted_margins.json, for the sensitivity only.

Extending: write the next range's generator the same way, on top of this one.
"""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[:]
DIR = ARGS[1]
_src = open(os.path.join(HERE, "gen_rtx_2010.py"), encoding="utf-8").read()
_out = 'OUT = os.path.join(G["ROOT"], "retro", "facts", "RTX.json")'
assert _src.count(_out) == 1
P0 = {"__file__": os.path.join(HERE, "gen_rtx_2010.py"), "__name__": "gen_rtx_2010"}
sys.argv = [ARGS[0], DIR]
exec(compile(_src.replace(_out, 'OUT = os.path.join(DIR, "RTX_2008_2013.json")'), "gen_rtx_2010.py", "exec"), P0)
sys.argv = ARGS
old = json.loads(json.dumps(P0["facts"]))
G = P0["G"]
OUT = os.path.join(G["ROOT"], "retro", "facts", "RTX.json")
SRC, ROWS, TXT, SOURCES, DAYS, PX, LATER = (G[k] for k in ("SRC", "ROWS", "TXT", "SOURCES", "DAYS", "PX", "LATER"))
load, need, row, num, norm, pub, pct, mg, r4, f_ = (G[k] for k in ("load", "need", "row", "num", "norm", "pub", "pct", "mg", "r4", "f_"))
NUM, FIVE, OWN, SEG, TEN_K, COMPANY, MON, NEXT, QEND, BIZ = (G[k] for k in ("NUM", "FIVE", "OWN", "SEG", "TEN_K", "COMPANY", "MON", "NEXT", "QEND", "BIZ"))
CCS, CONT, CYC, AT, half_up = (P0[k] for k in ("CCS", "CONT", "CYC", "AT", "half_up"))
dt, ET = G["dt"], G["ET"]

U, W = "0000101829-", "0000898822-"
NEW = {
    "UT51": (U + "14-000003", "eightk", "EX-99", "Q4 and full-year 2013 results (8-K exhibit 99)", "the Q4 2013 print, the 2013 figures and the 2014 guide"),
    "UT52": (U + "14-000006", "tenk", "EX-13", "FY2013 Form 10-K (annual report, exhibit 13)", "the FY2013 history vintage: 2009-2013"),
    "UT53": (U + "14-000014", "eightk", "EX-99", "Q1 2014 results (8-K exhibit 99)", "the Q1 2014 print and the 2014 guide"),
    "UT54": (U + "14-000030", "eightk", "EX-99", "Q2 2014 results (8-K exhibit 99)", "the Q2 2014 print and the 2014 EPS guide"),
    "UT55": (U + "14-000035", "eightk", "EX-99", "Q3 2014 results (8-K exhibit 99)", "the Q3 2014 print and the 2014 guide"),
    "UT56": (W + "14-000433", "eightk", "EX-99.1", "change of chief executive (8-K exhibit 99.1)", "the 2014 guide, reaffirmed"),
    "UT57": (U + "15-000002", "eightk", "EX-99", "Q4 and full-year 2014 results (8-K exhibit 99)", "the Q4 2014 print, the 2014 figures and the 2015 guide"),
    "UT58": (U + "15-000005", "tenk", "EX-13", "FY2014 Form 10-K (annual report, exhibit 13)", "the FY2014 history vintage: 2010-2014"),
    "UT59": (U + "15-000013", "eightk", "EX-99", "Q1 2015 results (8-K exhibit 99)", "the Q1 2015 print and the 2015 guide"),
    "UT60": (U + "15-000015", "tenq", "10-Q", "Q1 2015 Form 10-Q", "the $0.64 quarterly dividend"),
    "UT61": (W + "15-000160", "eightk", "EX-99.1", "intended separation of Sikorsky (8-K exhibit 99.1)", "the 2015 EPS guide with Sikorsky"),
    "UT62": (U + "15-000032", "eightk", "EX-99", "Q2 2015 results (8-K exhibit 99)", "the Q2 2015 print and the 2015 guide for continuing operations"),
    "UT63": (W + "15-000218", "eightk", "8-K", "2015 expectations (8-K, item 7.01)", "the 2015 guide, reaffirmed"),
    "UT64": (U + "15-000040", "eightk", "EX-99", "Q3 2015 results (8-K exhibit 99)", "the Q3 2015 print and the 2015 guide"),
    "UT65": (W + "15-000258", "eightk", "EX-99.1", "closing of the Sikorsky sale (8-K exhibit 99.1)", "the 2015 guide, reaffirmed"),
    "UT66": (U + "16-000044", "eightk", "EX-99", "Q4 and full-year 2015 results (8-K exhibit 99)", "the Q4 2015 print, adjusted EPS for 2015 and 2014, and the 2016 guide"),
    "UT67": (U + "16-000050", "tenk", "EX-13", "FY2015 Form 10-K (annual report, exhibit 13)", "the FY2015 history vintage: 2011-2015 without Sikorsky"),
    "UT68": (U + "16-000059", "eightk", "EX-99", "Q1 2016 results (8-K exhibit 99)", "the Q1 2016 print and the 2016 guide"),
    "UT69": (U + "16-000062", "tenq", "10-Q", "Q1 2016 Form 10-Q", "the $0.66 quarterly dividend"),
    "UT70": (U + "16-000065", "eightk", "8-K", "2016 expectations of May 17, 2016 (8-K, item 7.01)", "the 2016 guide, reaffirmed"),
    "UT71": (U + "16-000078", "eightk", "EX-99", "Q2 2016 results (8-K exhibit 99)", "the Q2 2016 print and the 2016 guide"),
    "UT72": (U + "16-000083", "eightk", "8-K", "2016 expectations of August 29, 2016 (8-K, item 7.01)", "the 2016 guide, reaffirmed"),
    "UT73": (U + "16-000089", "eightk", "EX-99", "Q3 2016 results (8-K exhibit 99)", "the Q3 2016 print and the 2016 guide"),
    "UT74": (U + "17-000002", "eightk", "EX-99", "Q4 and full-year 2016 results (8-K exhibit 99)", "the Q4 2016 print, the 2016 figures and the 2017 guide"),
    "UT75": (U + "17-000007", "tenk", "EX-13", "FY2016 Form 10-K (annual report, exhibit 13)", "the FY2016 history vintage: 2012-2016"),
    "UT76": (U + "17-000013", "eightk", "EX-99", "Q1 2017 results (8-K exhibit 99)", "the Q1 2017 print and the 2017 guide"),
    "UT77": (U + "17-000032", "eightk", "EX-99", "Q2 2017 results (8-K exhibit 99)", "the Q2 2017 print and the 2017 guide"),
    "UT78": (U + "17-000034", "tenq", "10-Q", "Q2 2017 Form 10-Q", "the $0.70 quarterly dividend"),
    "UT79": ("0001193125-17-276053", "eightk", "EX-99.1", "agreement to buy Rockwell Collins (8-K exhibit 99.1)", "the 2017 guide, reaffirmed"),
    "UT80": (U + "17-000042", "eightk", "EX-99", "Q3 2017 results (8-K exhibit 99)", "the Q3 2017 print and the 2017 guide"),
    # the 10-K documents themselves (business and risk-factor sentences); same accession and date as UT52, UT58, UT67 and UT75
    "UT52K": (U + "14-000006", "tenk", "10-K", "FY2013 Form 10-K", "the business and risk-factor sentences"),
    "UT58K": (U + "15-000005", "tenk", "10-K", "FY2014 Form 10-K", "the business and risk-factor sentences"),
    "UT67K": (U + "16-000050", "tenk", "10-K", "FY2015 Form 10-K", "the business and risk-factor sentences"),
    "UT75K": (U + "17-000007", "tenk", "10-K", "FY2016 Form 10-K", "the business and risk-factor sentences"),
}
assert not set(NEW) & set(SRC)
SRC.update(NEW)
late = []
for sid, (acc, folder, typ, title, supports) in NEW.items():
    r = G["ACC"][acc]
    assert not re.search(r"T0[45]:00:00", r[1]), (sid, "no acceptance time")
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
        late.append(sid)
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert "2014-01-22" <= day <= "2017-12-31", (sid, day)
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{COMPANY}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/101829/{acc.replace('-', '')}/{r[4]}", "supports": supports}
assert late == ["UT57"], late

# ── the annual reports: five-year summaries, the year's own figures and the segment note ──
TK = {"UT52": 2013, "UT58": 2014, "UT67": 2015, "UT75": 2016}
TEN_K.update(TK)
DILC = "Diluted earnings per share—Net income from continuing operations attributable to common shareowners"
PTC = "Income from continuing operations before income taxes"
for sid, last in TK.items():
    d = {"rev": row(sid, "Net sales", 5, AT), "cfo": row(sid, "Cash flows provided by operating activities of continuing operations", 5, AT),
         "sh": row(sid, "Diluted", 5, r"^Average number of shares of Common Stock outstanding:$"), "eps": row(sid, DILC, 5, AT)}
    FIVE[sid] = {last - i: {k: v[i] for k, v in d.items()} for i in range(5)}
    pt, tx = row(sid, PTC, 3), row(sid, "Income tax expense", 3, "^" + PTC)
    OWN[sid] = dict(capex=row(sid, r"Capital expenditures \d(?:, \d)*", 5, AT)[0], rep=row(sid, r"Repurchases of Common Stock \d", 5, AT)[0], pt=pt[0], tx=tx[0])
five_a = P0["five_a"]
four = [n for n in five_a if n != "Sikorsky"]
for sid in TK:
    names, out = (five_a if TK[sid] <= 2014 else four), {}
    vals = lambda l: [num(x) for x in re.findall(NUM, l.split("|", 1)[1].replace("|", " "))] if "|" in l else []
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"Total segment \|", l) and len(vals(l)) >= 6)
    for nm in names + ["Total segment"]:
        l = next(ROWS[sid][k] for k in range(i, i - 8, -1) if ROWS[sid][k].startswith(nm + " |"))
        v = vals(need(sid, l))
        out[nm] = (v[:3], v[3:6])
    for k in range(3):
        for s in (0, 1):
            assert abs(sum(out[n][s][k] for n in names) - out["Total segment"][s][k]) <= 1, (sid, "segments do not add", k, s)
    SEG[sid] = out
assert SEG["UT67"]["Otis"][0][1:] == SEG["UT58"]["Otis"][0][:2]          # without Sikorsky, the other segments stay
ORDER = ["UT75", "UT67", "UT58", "UT52"] + P0["ORDER"]

# ── adjusted EPS: the first filing with a full-year figure, and the next one ──
ADJL = "Adjusted Diluted Earnings Per Share from Continuing Operations"
for sid in ("UT51", "UT53", "UT54", "UT55", "UT57", "UT59", "UT62", "UT64"):
    assert "Adjusted Diluted Earnings Per Share" not in TXT[load(sid)], (sid, "prints an adjusted EPS")
ADJ = {}
for sid, fy in (("UT66", 2015), ("UT74", 2016)):
    v, rp = row(sid, ADJL, 4), row(sid, "Diluted Earnings Per Share from Continuing Operations", 4)
    ADJ[sid] = {fy: (v[2], rp[2]), fy - 1: (v[3], rp[3])}
assert ADJ["UT66"][2015] == ADJ["UT74"][2015] == (6.30, 4.53)
ADJ_FOR = {"UT67": {2014: "UT66", 2015: "UT66"}, "UT75": {2014: "UT66", 2015: "UT74", 2016: "UT74"}}


def history(tenks):
    last = TEN_K[tenks[0]]
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(last - 9, last + 1):
        k = next(s for s in tenks if y in FIVE[s])
        d, f = FIVE[k][y], f_(k)
        a = ADJ_FOR.get(tenks[0], {}).get(y)
        e = d["eps"]
        if a:
            assert f == 1 and ADJ[a][y][1] == d["eps"], (k, y, "the 10-K's reported EPS differs from the release's")
            e = ADJ[a][y][0]
            src.append(a)
        eps[str(y)], rev[str(y)], sh[str(y)] = r4(e / f), r4(d["rev"] / 1000), round(d["sh"] * f, 1)
        de[str(y)] = {"printed": e, "source": a or k, "divided_by": f, **({"reported": d["eps"]} if a else {})}
        ds[str(y)] = {"printed_m": d["sh"], "source": k, "times": f}
        src.append(k)
    ks = [s for s in ORDER if s in src]
    return eps, rev, sh, de, ds, ks + sorted(set(src) - set(ks), reverse=True)


# ── prints ──
PRINTS = [("Q4 2013", "UT51"), ("Q1 2014", "UT53"), ("Q2 2014", "UT54"), ("Q3 2014", "UT55"), ("Q4 2014", "UT57"), ("Q1 2015", "UT59"), ("Q2 2015", "UT62"), ("Q3 2015", "UT64"),
          ("Q4 2015", "UT66"), ("Q1 2016", "UT68"), ("Q2 2016", "UT71"), ("Q3 2016", "UT73"), ("Q4 2016", "UT74"), ("Q1 2017", "UT76"), ("Q2 2017", "UT77"), ("Q3 2017", "UT80")]
ITEMS = {     # the release's own words on EPS without restructuring and one-time items
    "UT51": "Adjusted for restructuring costs and net one-time items, earnings per share grew 29 percent,",
    "UT53": "Excluding these items in both quarters, earnings per share increased 10 percent year over year.",
    "UT54": "Excluding these items in both quarters, earnings per share increased 12 percent year over year.",
    "UT55": "Excluding these items in both quarters, earnings per share increased 12 percent year over year.",
    "UT57": "Adjusted for restructuring and net one-time items in both years, earnings per share grew 13 percent,",
    "UT59": "Excluding these items in both quarters, earnings per share of $1.51 increased 7 percent year over year.",
    "UT62": "Excluding these items in both quarters, earnings per share of $1.81 decreased 2 percent year over year.",
    "UT64": "Excluding these items in both quarters, earnings per share of $1.67 decreased 2 percent year-over-year.",
    "UT66": "Fourth quarter Adjusted EPS of $1.53 was down 8 percent.",
    "UT68": "First quarter Adjusted EPS of $1.47 was up 2 percent versus the prior year.",
    "UT71": "Adjusted EPS of $1.82 was up 9 percent versus the prior year.",
    "UT73": "Adjusted EPS of $1.76 was up 5 percent versus the prior year.",
    "UT74": "Adjusted EPS of $1.56 was up 2 percent versus the prior year.",
    "UT76": "Adjusted EPS of $1.48 was up 1 percent.", "UT77": "Adjusted EPS of $1.85 was up 2 percent.", "UT80": "Adjusted EPS of $1.73 was down 2 percent."}
ORGANIC = {   # the release's own split of sales growth, and the growth it states
    "UT51": ("Sales of $16.8 billion increased 2 percent, reflecting the benefit of organic growth (4 points) partially offset by net divestitures (2 points).", 2),
    "UT53": ("Sales of $14.75 billion increased 2 percent, reflecting the benefit of organic growth (5 points) partially offset by net divestitures (2 points) and adverse foreign exchange (1 point).", 2),
    "UT54": ("Sales of $17.2 billion increased 7 percent, reflecting the benefit of organic growth (3 points) and a cumulative adjustment for the CMHP (5 points) partially offset by net divestitures (1 point).", 7),
    "UT55": ("Sales of $16.2 billion increased 5 percent, all driven by organic growth.", 5),
    "UT57": ("Sales of $17.0 billion increased 1 percent, reflecting the benefit of organic growth (4 points) partially offset by unfavorable foreign exchange (3 points).", 1),
    "UT59": ("Sales of $14.5 billion decreased by 1 percent, reflecting the impact of adverse foreign exchange (4 points), which was partially offset by the benefit of organic growth (3 points).", -1),
    "UT62": ("Sales of $16.3 billion decreased by 5 percent, reflecting the impact of adverse foreign exchange (4 points) and absence of the prior year Sikorsky Canadian Maritime Helicopter Program adjustment "
             "(5 points), which were partially offset by the benefit of organic growth (3 points) and acquisitions (1 point) in 2015.", -5),
    "UT64": ("Sales of $13.8 billion decreased by 6 percent in the quarter, driven by 5 points of adverse foreign exchange and a 1 point decline in organic sales", -6),
    "UT66": ("Sales of $14.3 billion were down 5 percent driven primarily by 4 points of unfavorable foreign exchange, with organic sales up slightly in the quarter.", -5),
    "UT68": ("Sales of $13.4 billion were flat year-over-year as 2 points of organic growth in the quarter was offset by 2 points of unfavorable foreign exchange.", 0),
    "UT71": ("Sales of $14.9 billion were up 1 percent, with 1 point of organic and 1 point of net acquisition growth offset by 1 point of unfavorable foreign exchange.", 1),
    "UT73": ("Sales of $14.4 billion were up 4 percent, driven by 5 points of organic growth partially offset by 1 point of adverse foreign exchange.", 4),
    "UT74": ("Fourth quarter sales of $14.7 billion were up 3 percent over the prior year.", 3),
    "UT76": ("Sales of $13.8 billion were up 3 percent, driven by 3 points of organic growth and 1 point of net acquisition growth, partially offset by 1 point of adverse foreign exchange.", 3),
    "UT77": ("Sales of $15.3 billion were up 3 percent, driven by 3 points of organic growth and 1 point of net acquisition growth, partially offset by 1 point of adverse foreign exchange.", 3),
    "UT80": ("Third quarter reported sales of $15.1 billion were up 5 percent, including 6 points of organic growth and 1 point of favorable foreign exchange, offset by 2 points of non-recurring items.", 5)}
ORDERS = {    # the first sentence of each release on how orders moved
    "UT51": "New equipment orders at Otis increased 8 percent over the year ago quarter.",
    "UT53": "New equipment orders at Otis increased 9 percent over the year ago first quarter, led by 27 percent growth in China.",
    "UT54": "Otis new equipment orders increased 3 percent over the year ago second quarter at constant currency, led by 44 percent growth in North America.",
    "UT55": "Otis new equipment orders in the quarter increased 4 percent over the prior year at constant currency.",
    "UT57": "Otis new equipment orders in the quarter increased 12 percent over the prior year at constant currency.",
    "UT59": "Otis new equipment orders in the quarter increased 8 percent over the prior year at constant currency.",
    "UT62": "Otis new equipment orders in the quarter increased 5 percent over the prior year at constant currency, with growth in the Americas and in EMEA offset by a 10 percent orders decline in China.",
    "UT64": "Otis new equipment orders in the quarter increased 2 percent over the prior year at constant currency.",
    "UT66": "Otis new equipment orders in the quarter increased 2 percent over the prior year at constant currency, and grew 11 percent excluding China.",
    "UT68": "Otis new equipment orders in the quarter increased 1 percent over the prior year at constant currency, and grew 6 percent excluding China.",
    "UT71": "Otis new equipment orders in the quarter decreased 4 percent over the prior year at constant currency, and grew 3 percent excluding China.",
    "UT73": "Otis new equipment orders in the quarter increased 2 percent over the prior year at constant currency and grew 8 percent excluding China.",
    "UT74": "In the fourth quarter, Otis new equipment orders increased 3 percent versus the prior year at constant currency, including China where new equipment orders were flat.",
    "UT76": "In the quarter, Otis new equipment orders increased 4 percent versus the prior year at constant currency and grew 11 percent excluding China.",
    "UT77": "In the quarter, new equipment orders at Otis were flat versus the prior year",
    "UT80": "In the quarter, new equipment orders at Otis were down 4 percent at constant currency versus the prior year."}
NOSIK = "; Sikorsky is in discontinued operations"
prints, by = copy.deepcopy(old["prints"]), {p["quarter"]: p for p in old["prints"]}
ST, SG = r"^Condensed Consolidated Statement of (?:Operations|Comprehensive Income)$", r"^Segment Net Sales and Operating Profit$"
ADJM = {}
for qn, sid in PRINTS:
    q, fy, n = int(qn[1]), int(qn[-4:]), 2 if qn[1] == "1" else 4
    rows = {}
    load(sid)

    def g(label, after, key=None, ops=False, nth=0):
        a = next(i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l)))
        if ops:
            a = next(i for i in range(a, len(ROWS[sid])) if norm(ROWS[sid][i]) == "Operating Profit")
        for l in ROWS[sid][a + 1:]:
            m = re.match(rf"(?:{label}) \|", l)
            if m:
                if nth:
                    nth -= 1
                    continue
                v = [num(c) for c in l[m.end():].split("|")]
                assert len(v) == n, (sid, l)
                if key != "":
                    rows[key or norm(m[0]).rstrip(" |").lower()] = need(sid, l)
                return v
        raise SystemExit(f"{sid}: no row {label!r} after {after!r}")

    cont = qn not in ("Q1 2015", "Q2 2015")          # those two releases print no discontinued operation
    sold = (fy, q) >= (2015, 3)
    names = four if sold else five_a
    rev = g("Net [Ss]ales", ST)
    if cont:
        pti = g(PTC, ST, "pretax")
        eps = g("From continuing operations attributable to common shareowners", r"^Earnings (?:\(Loss\) )?Per Share of Common Stock ?[-–—] ?Diluted:$", "diluted eps, continuing operations")
    else:
        assert "iscontinued operations" not in "".join(ROWS[sid][next(i for i, l in enumerate(ROWS[sid]) if re.search(ST, norm(l))):][:30])
        pti, eps = g("Income before income taxes", ST, "pretax"), g("Diluted", ST, "diluted eps")
    if sold:
        need(sid, "All results in this release reflect continuing operations unless otherwise noted.")
    sh = g("Diluted shares", r"(?i)^(?:Weighted )?average number of shares", "diluted shares")
    seg = {nm: g(re.escape(nm), SG, "sales: " + nm) for nm in names}
    so = {nm: g(re.escape(nm), SG, "operating profit: " + nm, ops=True) for nm in names}
    st, sop = g("Segment Sales", SG), g("Segment Operating Profit", SG)
    assert g("Consolidated Net Sales", SG)[0] == rev[0]
    for k in range(n):
        assert abs(sum(v[k] for v in seg.values()) - st[k]) <= 1 and abs(sum(v[k] for v in so.values()) - sop[k]) <= 1, (sid, "segments", k)
    as_, ao = g("Segment Sales", SG, "", nth=1), g("Segment Operating Profit", SG, "", nth=1)      # the company's adjusted table, for the sensitivity only
    ADJM[qn] = {"sales": as_[:2], "profit": ao[:2], "bp": round((mg(ao[0], as_[0]) - mg(ao[1], as_[1])) * 100 + 0.0, 1)}
    c, p = seg[CCS], seg["Pratt & Whitney"]
    cash = row(sid, r"Cash and cash equivalents", 2, r"^Condensed Consolidated Balance Sheet$")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "carrier_m": c[0], "carrier_prior_m": c[1], "pw_m": p[0], "pw_prior_m": p[1], "segrev_m": st[0], "segrev_prior_m": st[1],
           "sp_m": sop[0], "sp_prior_m": sop[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0]}
    segm, ptm = mg(sop[0], st[0]), mg(pti[0], rev[0])
    org, stated = ORGANIC[sid]
    for t in (ITEMS[sid], org, ORDERS[sid]):
        need(sid, t)
    first = re.search(r"(?i)new equipment orders (?:at Otis )?(?:in the quarter )?(?:increased|decreased|were)", TXT[sid]).start()      # the release's first sentence on how orders moved
    at = TXT[sid].index(norm(ORDERS[sid]))
    assert at <= first < at + len(ORDERS[sid]), sid
    sg = {nm: pct(v[1], v[0]) for nm, v in seg.items()}
    d = dt.date.fromisoformat(pub(sid))
    eps_t = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "carrier_pct": pct(c[1], c[0]), "pw_pct": pct(p[1], p[0]),
         "segm": segm, "segm_bp": round((segm - mg(sop[1], st[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
         "sales_note": f"net sales ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier ('{org.rstrip('.')}')" + (f"; {CONT}" if cont else "") + (NOSIK if (2015, 3) <= (fy, q) <= (2016, 2) else ""),
         "seg_note": ", ".join(f"{nm} {sg[nm]:+.1f}%" for nm in names if nm not in (CCS, "Pratt & Whitney")),
         "margin_note": f"segment operating profit ${sop[0]:,.0f}M vs ${sop[1]:,.0f}M, income {'from continuing operations ' if cont else ''}before income taxes ${pti[0]:,.0f}M vs ${pti[1]:,.0f}M",
         "eps_note": f"diluted{', continuing operations,' if cont else ''} {eps_t(eps[0])} vs {eps_t(eps[1])} as reported ('{ITEMS[sid].rstrip('.,')}')", "orders_note": f"'{ORDERS[sid].rstrip('.,')}'",
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at {QEND[q]}, {fy}", "next_print": NEXT[q], "source_title": SRC[sid][3], "carrier_name": CCS}
    assert abs(P["sales_pct"] - stated) <= 0.6, (sid, stated, P["sales_pct"])
    ago = by[f"Q{q} {fy - 1}"]
    if (2015, 3) <= (fy, q) <= (2016, 2):            # Sikorsky left the year-ago quarter: the other segments stay
        same = ("carrier_m", "pw_m")
    elif qn == "Q1 2017":                            # the release prints $1.41 for the first quarter of 2016, reported as $1.42
        same = ("rev_m", "carrier_m", "pw_m", "segrev_m", "sp_m", "pti_m")
        assert (ago["raw"]["eps_q"], eps[1]) == (1.42, 1.41)
    else:
        same = ("rev_m", "carrier_m", "pw_m", "segrev_m", "sp_m", "pti_m", "eps_q")
    for k in same:
        assert ago["raw"][k] == raw[k + "_prior" if k == "eps_q" else k[:-2] + "_prior_m"], (qn, k, ago["raw"][k])
    if q == 3:
        nine = (rev[2], sop[2], pti[2])
    if q == 4:
        tx = row(sid, "Income tax(?:es| expense)", 4, "^" + PTC)
        assert abs(nine[0] + rev[0] - rev[2]) <= 1 and nine[1] + sop[0] == sop[2] and abs(nine[2] + pti[0] - pti[2]) <= 1 if qn != "Q4 2013" else True, qn
        L = f"FY{fy % 100:02d}"
        a = ADJ.get(sid)
        e1, e0 = (a[fy][0], a[fy - 1][0]) if a else (eps[2], eps[3])
        assert not a or (a[fy][1], a[fy - 1][1]) == (eps[2], eps[3])
        P["fy_actual"] = {"fy": fy, "fy_label": L, "eps_normalized": e1, "revenue_usd_b": round(rev[2] / 1000, 4), "diluted_shares_m": sh[2],
                          "op_margin": mg(sop[2], st[2]), "op_margin_note": f"{L} segment operating profit ${sop[2]:,.0f}M / segment sales ${st[2]:,.0f}M, as reported ({qn} release)",
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{L} income from continuing operations before income taxes ${pti[2]:,.0f}M / net sales ${rev[2]:,.0f}M, as reported ({qn} release)",
                          "tax_rate": r4(abs(tx[2]) / pti[2]), "tax_note": f"{L} income taxes ${abs(tx[2]):,.0f}M / income before income taxes ${pti[2]:,.0f}M", "sales_growth": pct(rev[3], rev[2]),
                          "groups": [[nm, round(seg[nm][2] / 1000, 3), pct(seg[nm][3], seg[nm][2])] for nm in names], "groups_basis": f"{L} segment sales ({qn} release)",
                          "normalization_note": (f"{L} ${e1:.2f}, the company's adjusted EPS from continuing operations (${eps[2]:.2f} as reported), from the {qn} release, until the 10-K" if a else
                                                 f"{L} ${e1:.2f} from the {qn} release's full year, continuing operations, as reported, until the 10-K")}
        P["_prior"] = (e0, round(rev[3] / 1000, 4), f"the company's adjusted EPS from continuing operations (${eps[3]:.2f} as reported)" if a else "")
    by[qn] = P
    prints.append(P)

# ── vintages ──
VT = {"UT52": ("UT52K", "which generated approximately 53 percent of our consolidated sales in 2013", 0.59, "Fourth quarter | 113.80 | 102.76 | 0.590 | 83.64 | 74.44 | 0.535"),
      "UT58": ("UT58K", "which generated approximately 55 percent of our consolidated sales in 2014", 0.59, "Fourth quarter | 117.24 | 99.17 | 0.590 | 113.80 | 102.76 | 0.590"),
      "UT67": ("UT67K", None, 0.64, "Fourth quarter | 100.80 | 88.36 | 0.64 | 117.24 | 99.17 | 0.59"),
      "UT75": ("UT75K", "which generated approximately 50 percent of our consolidated sales in 2016", 0.66, "Fourth quarter | 110.98 | 98.67 | 0.66 | 100.80 | 88.36 | 0.64")}
m = re.search(r"commercial and military aerospace businesses, (which generated approximately \d+ percent of our consolidated sales in 2015)", TXT[load("UT67K")])
VT["UT67"] = ("UT67K", m[1]) + VT["UT67"][2:]
one_off = dict(P0["one_off"])
for y, sid in ((2013, "UT51"), (2014, "UT57"), (2015, "UT66"), (2016, "UT74")):
    lab = "Impact on Diluted Earnings Per Share from Continuing Operations"
    e, amt = FIVE[{2013: "UT52", 2014: "UT58", 2015: "UT67", 2016: "UT75"}[y]][y]["eps"], row(sid, lab, 4)[2]
    l = next(l for l in ROWS[sid] if l.startswith(lab + " |"))
    ratio = round(e / (e - amt), 3)
    assert 0.5 < ratio < 2, (y, ratio)
    if sid in ADJ:
        assert round(e - amt, 2) == ADJ[sid][y][0]
    one_off[str(y)] = {"source": sid, "eps_effect": amt, "eps": e, "ratio": ratio, "note": f"'{norm(l)}': reported EPS over EPS without them {ratio:.2f}, "
                       + ("not a distorted year; the company publishes the figure without them, which is used" if sid in ADJ else "so the year stays at its reported figure")}
CLOUD_ATK = "attacks on the IT infrastructure of third parties (both on premises and in the cloud)"
CLIMATE = "Changes in climate change concerns, or in the regulation of such concerns, including greenhouse gas emissions, could subject us to additional costs and restrictions, including compliance costs and increased energy and raw materials costs."


def vintage(sid):
    y, k = TEN_K[sid], f"FY{TEN_K[sid] % 100:02d}"
    kid, share, dq, dq_row = VT[sid]
    for t in (BIZ, CYC, share, CLIMATE):
        need(kid, t)
    need(sid, dq_row)
    eps, rev, sh, de, ds, srcs = history(ORDER[ORDER.index(sid):])
    s, o, d = SEG[sid], OWN[sid], FIVE[sid][y]
    names = [n for n in s if n != "Total segment"]
    t, doc = s["Total segment"], f"FY{y} 10-K"
    assert all(x["divided_by"] == 1 for x in de.values())
    seam = {"UT52": "; from 2009 on for the operations continuing in 2013, 2008 as the FY2012 10-K restates it, 2006 and 2007 as reported before the disposals, revenues with other income before 2006",
            "UT58": "; from 2008 on for the operations continuing in 2012, 2006 and 2007 as reported before the disposals, revenues with other income before 2006",
            "UT67": "; from 2011 on without Sikorsky, 2008-2010 with it, 2006 and 2007 as reported before the disposals of 2012",
            "UT75": "; from 2011 on without Sikorsky, 2008-2010 with it, 2007 as reported before the disposals of 2012"}[sid]
    norm_ = ("diluted EPS from continuing operations before the cumulative effect of accounting changes, as reported, each year from the latest filing that reports it")
    if sid in ADJ_FOR:
        ay = sorted(ADJ_FOR[sid])
        norm_ += (f"; from {ay[0]}, the first year a filing gives it for, the company's adjusted EPS from continuing operations, without restructuring costs and significant "
                  "non-recurring and non-operational items (" + ", ".join(f"{x} ${de[str(x)]['printed']:.2f}, reported ${de[str(x)]['reported']:.2f}" for x in ay) + "); 2011-2013 without Sikorsky, earlier years with it")
    v = {"published": pub(sid), "doc": doc, "sources": srcs + [kid], "company": COMPANY, "exchange": "NYSE", "symbol": "UTX",
         "business_line": "elevators, heating and cooling, fire and security, aircraft engines, aerospace systems" + (", helicopters" if "Sikorsky" in names else ""),
         "fy_label": k, "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in eps}, "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
         "eps_excluded": {}, "shares_note": "average diluted shares, millions", "normalization": norm_,
         "one_off_test": {yy: x for yy, x in one_off.items() if int(yy) <= y}, "pe_window_start": f"{y - 9}-01-01",
         "prev_fy_op_margin": mg(t[1][0], t[0][0]), "prev_fy_op_margin_note": f"{k} segment operating profit ${t[1][0]:,.0f}M / segment sales ${t[0][0]:,.0f}M, as reported ({doc})",
         "check_pretax_margin": mg(o["pt"], d["rev"]), "check_pretax_note": f"{k} income from continuing operations before income taxes ${o['pt']:,.0f}M / net sales ${d['rev']:,.0f}M, as reported ({doc})",
         "tax_rate": r4(o["tx"] / o["pt"]), "tax_note": f"{k} income taxes ${o['tx']:,.0f}M / income from continuing operations before income taxes ${o['pt']:,.0f}M ({doc})",
         "prev_fy_sales_growth": pct(FIVE[sid][y - 1]["rev"], d["rev"]), "dividend_annual": round(dq * 4, 4), "dividend_note": f"${dq:g} a quarter: '{dq_row}' (high, low and dividend, the FY{y} annual report)",
         "fcf_label": k, "fcf_b": round((d["cfo"] - abs(o["capex"])) / 1000, 3), "fcf_note": f"cash flow from operations ${d['cfo']:,.0f}M less capital expenditures ${abs(o['capex']):,.0f}M ({doc})",
         "cash_return_text": f"share repurchase ${o['rep']:,.0f}M in {y}", "groups": [[n, round(s[n][0][0] / 1000, 3), pct(s[n][0][1], s[n][0][0])] for n in names], "groups_basis": f"{k} segment sales ({doc})",
         "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL", "kind_text": "A building systems and aerospace company",
         "why": f"'{BIZ}' The aerospace businesses, '{share}': '{CYC}' (the {doc}'s own word, so CYCLICAL; the kind changes the class label only)", "revenue_note": "net sales, USD bn" + seam}
    both = TXT[load(sid)] + " " + TXT[load(kid)]
    cl = re.findall(r"(?i)\bcloud\b", both)
    if sid == "UT75":
        assert len(cl) == 1
        v["cloud_reading"] = f"the {doc} names the cloud only as a place of cyber attacks, '{need(kid, CLOUD_ATK)}'"
    else:
        assert not cl, (sid, "mentions cloud")
        v["cloud_reading"] = f"the {doc} does not mention cloud computing"
    assert not re.search(r"(?i)e-commerce|ecommerce|\bonline\b|streaming|cable television|pay-?tv", both), (sid, "names retail or television themes")
    v["theme_readings"] = {"ECOMMERCE": f"the {doc} does not mention e-commerce", "STREAMING": f"the {doc} does not mention streaming",
                           "ENERGY_TRANSITION": f"the company holds no oil, gas or coal reserves, and of climate rules the {doc} says '{CLIMATE.rstrip('.')}'"}
    return v


VINT = copy.deepcopy(old["history_vintages"]) + [vintage(sid) for sid in TK]
assert [x["published"] for x in VINT] == sorted(x["published"] for x in VINT)
for p in prints:                                # each Q4 release: its year is the 10-K's that follows, and a year before it that it prints on a new basis is restated
    prior = p.pop("_prior", None)
    if not prior:
        continue
    a, y, y0 = p["fy_actual"], str(p["fy"]), str(p["fy"] - 1)
    v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        assert v[k][y] == a[k], (p["quarter"], k, v[k][y], a[k])
    assert v["prev_fy_op_margin"] == a["op_margin"] and v["check_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], p["quarter"]
    assert (v["eps_normalized"][y0], v["revenue_usd_b"][y0]) == prior[:2], (p["quarter"], prior)
    h = [x for x in VINT if x["published"] < p["published"]][-1]
    if (h["eps_normalized"][y0], h["revenue_usd_b"][y0]) != prior[:2]:
        a["restates"] = {y0: {"eps": prior[0], "revenue_usd_b": prior[1], "note": f"FY{y0[2:]} ${prior[0]:.2f}, {prior[2]}, on net sales of ${prior[1]:.3f}B without Sikorsky, as the {p['quarter']} release shows it"}}
assert [p["quarter"] for p in prints if p["fy"] >= 2013 and p.get("fy_actual", {}).get("restates")] == ["Q4 2015"]

# ── guides ──
CO, AD = " from continuing operations, without Sikorsky", ", the company's adjusted figure from continuing operations"
SK = "sales without Sikorsky, read on 2014 as last published, with it"
GUIDES = [
    dict(fy=2014, sid="UT51", doc="Q4 2013 release", eps=[6.55, 6.85], rev=[64, 64], quote="We are confident in our ability to deliver 2014 earnings per share of $6.55 to $6.85 on sales of approximately $64 billion,"),
    dict(fy=2014, sid="UT52", doc="FY2013 10-K", eps=None, rev=None, quote="We expect organic sales growth in 2014 to be 3% to 4%", note="organic sales growth: the release's sales figure in dollars stands"),
    dict(fy=2014, sid="UT53", doc="Q1 2014 release", eps=[6.65, 6.85], rev=[64, 64], quote="We now expect earnings per share of $6.65 to $6.85, up from $6.55 to $6.85 previously.",
         more=["Continued organic growth and orders strength give us confidence in our sales expectation of $64 billion for 2014,"]),
    dict(fy=2014, sid="UT54", doc="Q2 2014 release", eps=[6.75, 6.85], rev=None, quote="We now expect earnings per share of $6.75 to $6.85, up from $6.65 to $6.85 previously.", note="no sales figure in the release: $64 billion stands"),
    dict(fy=2014, sid="UT55", doc="Q3 2014 release", eps=[6.75, 6.85], rev=[65, 65], quote="Our solid backlog and organic growth trends continue to give us confidence in our earnings per share range of $6.75 to $6.85, on sales of about $65 billion."),
    dict(fy=2014, sid="UT56", doc="8-K of November 24, 2014", eps=[6.75, 6.85], rev=[65, 65], quote="UTC today also reaffirmed its expectations of 2014 earnings per share of $6.75 to $6.85 and sales of about $65 billion."),
    dict(fy=2015, sid="UT57", doc="Q4 2014 release", eps=[6.85, 7.05], rev=[65, 66], quote="we now expect 2015 EPS of $6.85 to $7.05, on sales of $65 to $66 billion."),
    dict(fy=2015, sid="UT58", doc="FY2014 10-K", eps=None, rev=None, quote="we expect organic sales growth in 2015 to be 3% to 5%", note="organic sales growth: the release's sales figure in dollars stands"),
    dict(fy=2015, sid="UT59", doc="Q1 2015 release", eps=[6.85, 7.05], rev=[65, 66],
         quote="We remain confident in our expectations of 3 to 5 percent organic top line growth and sales of $65 to $66 billion, and this continues to support our earnings per share guidance of $6.85 to $7.05 in 2015."),
    dict(fy=2015, sid="UT61", doc="8-K of June 15, 2015", eps=[6.55, 6.85], rev=None, ex=", with Sikorsky, as the accounts are",
         quote="Including Sikorsky, the company now anticipates earnings per share of $6.55 to $6.85, down from the previous expectation of $6.85 to $7.05.",
         more=["Excluding Sikorsky, UTC now expects 2015 earnings per share of $6.35 to $6.55 on sales of approximately $58 to $59 billion."],
         note="the figures without Sikorsky are pro forma and the accounts hold it, so they are not used; no sales figure with it, so $65-66 billion stands"),
    dict(fy=2015, sid="UT62", doc="Q2 2015 release", eps=[6.15, 6.30], rev=[57, 58], ex=CO, quote="Expectations from continuing operations are now $6.15 to $6.30.",
         more=["Sikorsky will be reported in discontinued operations beginning in the third quarter.", "The company now expects full year EPS of $6.45 to $6.60 from operations including Sikorsky, but excluding an expected gain related to its sale.",
               "Sales expectations from continuing operations have also been revised to $57 to $58 billion from the prior expectation of $58 to $59 billion."], note=SK),
    dict(fy=2015, sid="UT63", doc="8-K of August 25, 2015", eps=[6.15, 6.30], rev=[57, 58], ex=CO,
         quote="The Company plans to affirm today the expectations it previously disclosed for 2015 earnings per share of $6.15 to $6.30 from continuing operations, on sales of $57 billion to $58 billion, each of which exclude Sikorsky Aircraft,", note=SK),
    dict(fy=2015, sid="UT64", doc="Q3 2015 release", eps=[6.15, 6.30], rev=[57, 58], ex=CO,
         quote="We are on track to deliver results within our previous guidance ranges for full-year EPS of $6.15 to $6.30 and sales between $57 and $58 billion.", note=SK),
    dict(fy=2015, sid="UT65", doc="8-K of November 6, 2015", eps=[6.15, 6.30], rev=[57, 58], ex=CO,
         quote="For continuing operations in 2015, UTC continues to expect earnings per share in a range of $6.15 to $6.30 and sales of between $57 billion and $58 billion.", note=SK),
    dict(fy=2016, sid="UT66", doc="Q4 2015 release", eps=[6.30, 6.60], rev=[56, 58], ex=AD, quote="We remain confident in our full year 2016 Adjusted EPS expectations of $6.30 to $6.60 on sales of $56 billion to $58 billion,"),
    dict(fy=2016, sid="UT67", doc="FY2015 10-K", eps=None, rev=None, quote="we expect organic sales growth in 2016 to be 1% to 3%", note="organic sales growth: the release's sales figure in dollars stands"),
    dict(fy=2016, sid="UT68", doc="Q1 2016 release", eps=[6.30, 6.60], rev=[56, 58], ex=AD, quote="Adjusted EPS of $6.30 to $6.60 on sales of $56 billion to $58 billion;"),
    dict(fy=2016, sid="UT70", doc="8-K of May 17, 2016", eps=[6.30, 6.60], rev=[56, 58], ex=AD, quote="Adjusted earnings per share (EPS) of $6.30 to $6.60 on sales of $56 billion to $58 billion;"),
    dict(fy=2016, sid="UT71", doc="Q2 2016 release", eps=[6.45, 6.60], rev=[57, 58], ex=AD, quote="Adjusted EPS of $6.45 to $6.60 up from $6.30 to $6.60",
         more=["Sales of $57 billion to $58 billion, up from $56 billion to $58 billion (year over year growth of 2% to 3%, including organic sales growth of 1% to 3%"]),
    dict(fy=2016, sid="UT72", doc="8-K of August 29, 2016", eps=[6.45, 6.60], rev=[57, 58], ex=AD, quote="Adjusted EPS of $6.45 to $6.60", more=["Sales of $57 billion to $58 billion (year over year growth of 2% to 3%,"]),
    dict(fy=2016, sid="UT73", doc="Q3 2016 release", eps=[6.55, 6.60], rev=[57, 58], ex=AD, quote="Adjusted EPS of $6.55 to $6.60 up from $6.45 to $6.60", more=["Total sales unchanged ($57 to $58 billion, year over year growth of 2 to 3 percent)"]),
    dict(fy=2017, sid="UT74", doc="Q4 2016 release", eps=[6.30, 6.60], rev=[57.5, 59], ex=AD, quote="Affirms 2017 expectations for Adjusted EPS of $6.30 to $6.60* on sales of $57.5 billion to $59 billion"),
    dict(fy=2017, sid="UT75", doc="FY2016 10-K", eps=None, rev=None, quote="we expect organic sales growth in 2017 to be 2% to 4%", note="organic sales growth: the release's sales figure in dollars stands"),
    dict(fy=2017, sid="UT76", doc="Q1 2017 release", eps=[6.30, 6.60], rev=[57.5, 59], ex=AD, quote="Reaffirms 2017 expectations for Adjusted EPS of $6.30 to $6.60* on sales of $57.5 billion to $59 billion"),
    dict(fy=2017, sid="UT77", doc="Q2 2017 release", eps=[6.45, 6.60], rev=[58.5, 59.5], ex=AD, quote="Adjusted EPS of $6.45 to $6.60, up from $6.30 to $6.60", more=["Sales of $58.5 billion to $59.5 billion, up from $57.5 billion to $59 billion (up 2 to 4 percent,"]),
    dict(fy=2017, sid="UT79", doc="8-K of September 5, 2017", eps=[6.45, 6.60], rev=[58.5, 59.5], ex=AD,
         quote="UTC today also reaffirmed its expectations for 2017 sales of approximately $58.5 to $59.5 billion and adjusted earnings in the range of $6.45 to $6.60 per share.", note="the agreed purchase of Rockwell Collins is outside the year's figures"),
    dict(fy=2017, sid="UT80", doc="Q3 2017 release", eps=[6.58, 6.63], rev=[59, 59.5], ex=AD, quote="Adjusted EPS of $6.58 to $6.63, up from $6.45 to $6.60", more=["Sales of $59.0 to $59.5 billion, up from $58.5 to $59.5 billion"]),
]
guides = copy.deepcopy(old["guides"])
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []):
        need(x["sid"], t)
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"], "more_quotes": x.get("more", []), "eps_guide": x["eps"],
                   "eps_guide_note": "diluted EPS range" + x.get("ex", "") if x["eps"] else None, "rev_guide_usd_b": x["rev"], "note": x.get("note")})
gr = lambda base, *v: [half_up(pct(base, x)) for x in v]          # the growth the filings attach to each range, on the last full year
assert gr(56.098, 57, 58) == [2, 3] and gr(57.244, 58.5, 59.5) == [2, 4]

# ── dividends: each rate from the first filing found that states it in numbers ──
DIV = copy.deepcopy(old["dividends"])
for sid, r, t in (("UT60", 0.64, "dividends on common stock of $0.64 per share in the first quarter of 2015 totaling $553 million in the aggregate"),
                  ("UT69", 0.66, "a dividend of $0.66 per share payable June 10, 2015 to shareowners of record at the close of business"),
                  ("UT78", 0.70, "a dividend of $0.70 per share payable September 10, 2017 to shareowners of record at the close of business")):
    DIV.append({"published": pub(sid), "source": sid, "quarterly": r, "note": f"${r:.2f} a quarter: '{need(sid, t)}'" + (" (the filing's own year, a slip for 2016)" if sid == "UT69" else "")})
old_sids = [s for s in old["sources"]]
for r, sid in ((0.64, "UT60"), (0.66, "UT69"), (0.70, "UT78")):          # no earlier release or annual report of the range states the new rate as a dividend
    for s in NEW:
        if pub(s) < pub(sid):
            assert not re.search(rf"(?i)dividends?[^.]{{0,80}}(?:\$ ?0?{f'{r:.2f}'[1:]}|{round(r * 100)} cents)", TXT[load(s)]), (s, r)

# ── prices: the quarterly highs and lows the FY2013-FY2016 annual reports print against Yahoo's series, as traded ──
cl, outside, hl, off_ = 0, [], 0, []
for sid, y1 in TK.items():
    a = max(i for i, l in enumerate(ROWS[sid]) if re.search(r"(?i)comparative stock data", l))
    qs = [l for l in ROWS[sid][a:a + 25] if re.match(r"\s*(?:First|Second|Third|Fourth) quarter", l, re.I)][:4]
    assert len(qs) == 4, (sid, qs)
    for i, l in enumerate(qs):
        need(sid, l)
        v = [float(x) for x in re.findall(r"\d*\.\d+", l)]
        assert len(v) == 6
        for y, hi, lo in ((y1, v[0], v[1]), (y1 - 1, v[3], v[4])):
            ds_ = [d for d in DAYS if f"{y}-{G['Q_'][i][0]}" <= d <= f"{y}-{G['Q_'][i][1]}"]
            for d_ in ds_:
                cl += 1
                if not lo * 0.998 <= PX[d_][2] * LATER <= hi * 1.002:
                    outside.append((sid, d_, round(PX[d_][2] * LATER, 2), lo, hi))
            if y < 2013:                     # 2012 is printed as in the older reports, intraday
                continue
            for x, z in ((hi, max(PX[d][2] for d in ds_) * LATER), (lo, min(PX[d][2] for d in ds_) * LATER)):      # these reports print closing prices
                hl += 1
                if abs(x - z) > 0.0051:
                    off_.append((sid, y, i + 1, x, round(z, 2)))
print("2012-2016 price checks:", hl, "quarterly highs and lows of 2013-2016 against the closes, off by a cent or more:", off_, "|", cl, "closes, outside the printed range:", outside)
assert not outside and not off_

facts = {**old, "_doc": old["_doc"].replace("gen_rtx_2010.py (2008-2009: gen_rtx.py)", "gen_rtx_2014.py (2008-2009: gen_rtx.py, 2010-2013: gen_rtx_2010.py)"),
         "sources": json.loads(json.dumps(SOURCES)), "history_vintages": VINT, "prints": prints, "guides": guides, "dividends": DIV}
assert "gen_rtx_2014" in facts["_doc"]
for k in old:                                    # every earlier fact unchanged, in place
    if isinstance(old[k], list):
        assert json.loads(json.dumps(facts[k]))[:len(old[k])] == old[k], k
    elif k == "sources":
        assert all(facts[k][s] == x for s, x in old[k].items())
    elif k != "_doc":
        assert facts[k] == old[k], k
if "--check" in ARGS:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
for path, x in ((OUT, facts), (os.path.join(DIR, "checklist.json"), G["CHECK"]), (os.path.join(DIR, "adjusted_margins.json"), ADJM)):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(x, fh, ensure_ascii=False, indent=1)
        if path == OUT:
            fh.write("\n")
print(f"{len(facts['sources'])} sources, {len(VINT)} vintages, {len(prints)} prints, {len(guides)} guides, {sum(map(len, G['CHECK'].values()))} strings on the checklist")
