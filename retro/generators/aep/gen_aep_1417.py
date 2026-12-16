#!/usr/bin/env python3
"""Extend retro/facts/AEP.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_aep.py and gen_aep_1013.py: only the parent's consolidated figures and per-share data are read from
the combined filings (each table asserted directly under the "AMERICAN ELECTRIC POWER COMPANY, INC. AND SUBSIDIARY COMPANIES" heading);
each raw figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate,
margin and change is computed, never typed; every quoted sentence is asserted present in its own filing word for word; every column is
located from its own header row. Only filings accepted on or before 2017-12-31 are read. The downloads (outside the repo, e.g. the
session scratchpad):

    python3 retro/tools/edgar.py index 4904 <dir>
    python3 retro/tools/edgar.py fetch 4904 <dir> --from 2013-12-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/aep/gen_aep_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/AEP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_aep_1417.json

--facts-in is the 2008-2013 sheet gen_aep_1013.py writes (default: retro/facts/AEP.json, which must then hold 2008-2013 only). What
the batch reads and decides is in retro/README.md, "AEP 2014-2017". In short: from the Q1 2014 release the operating measure also removes
the mark-to-market impact of economic hedging activities, a recurring item, so the history is GAAP basic EPS from continuing operations
from FY2014 and every operating guide from that release is display only ('unused'); the prints' EPS is GAAP from Q1 2014 ('eps_basis');
the Utility signal is Vertically Integrated Utilities plus Transmission & Distribution Utilities and retail KWH their two retail totals;
FY2016 is excluded by the AAPL FY2002 test ('eps_excluded', 'fy_actual.excluded'); each vintage carries its own reading of every live
theme ('theme_reads') and the words that put ENERGY_TRANSITION on the watch list ('reserves_quote', 'transition_quote'). Later ranges
append the same way (a gen_aep_1821.py reading this sheet), keeping every source id and fact written here.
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
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 4904
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AEP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "AEP.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
AEPHEAD = "AMERICAN ELECTRIC POWER COMPANY, INC. AND SUBSIDIARY COMPANIES"


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        raw = open(p, encoding="utf-8", errors="replace").read().replace(" ", " ")
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)%?\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$|^[a-e]$")


def cells_of(line):
    line = line.replace(" | )%", ")%")      # a percent cell split by the converter: "(5.9 | )%"
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after `start` and the
    first line matching `anchor` (then `after`), whose other cells are numbers (footnote markers dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, stop if stop is not None else len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def aep_anchor(p, heading):
    """The line index of the first `heading` directly under the parent's own heading (the combined filing's AEP section)."""
    lines = text(p)[1]
    for k in range(1, len(lines)):
        if re.search(heading, lines[k]) and lines[k - 1].strip() == AEPHEAD:
            return k
    raise AssertionError((os.path.basename(p), heading))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}
_n = [max(int(k[2:]) for k in old["sources"])]


def src(acc, title, supports):
    _n[0] += 1
    sid = f"AE{_n[0]}"
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
# ── the filings ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {2013: "0000004904-14-000019", 2014: "0000004904-15-000008", 2015: "0000004904-16-000056", 2016: "0000004904-17-000019"}
TENQ = {(2014, 1): "0000004904-14-000049", (2014, 2): "0000004904-14-000090", (2014, 3): "0000004904-14-000097",
        (2015, 1): "0000004904-15-000018", (2015, 2): "0000004904-15-000031", (2015, 3): "0000004904-15-000048",
        (2016, 1): "0000004904-16-000071", (2016, 2): "0000004904-16-000086", (2016, 3): "0000004904-16-000102",
        (2017, 1): "0000004904-17-000030", (2017, 2): "0000004904-17-000045", (2017, 3): "0000004904-17-000060"}
REL = [("0001144204-14-004074", 2013, 4, "Jan 27", "Q1 print (late April)"),
       ("0001144204-14-024780", 2014, 1, "Apr 25", "Q2 print (late July)"),
       ("0001144204-14-044832", 2014, 2, "Jul 25", "Q3 print (late October)"),
       ("0001144204-14-062435", 2014, 3, "Oct 23", "Q4 print (late January)"),
       ("0001144204-15-004159", 2014, 4, "Jan 28", "Q1 print (late April)"),
       ("0001144204-15-024455", 2015, 1, "Apr 23", "Q2 print (late July)"),
       ("0001144204-15-043785", 2015, 2, "Jul 23", "Q3 print (late October)"),
       ("0000004904-15-000044", 2015, 3, "Oct 22", "Q4 print (late January)"),
       ("0000004904-16-000052", 2015, 4, "Jan 28", "Q1 print (late April)"),
       ("0000004904-16-000067", 2016, 1, "Apr 28", "Q2 print (late July)"),
       ("0000004904-16-000082", 2016, 2, "Jul 28", "Q3 print (late October)"),
       ("0000004904-16-000098", 2016, 3, "Nov 1", "Q4 print (late January)"),
       ("0000004904-17-000003", 2016, 4, "Jan 26", "Q1 print (late April)"),
       ("0000004904-17-000026", 2017, 1, "Apr 27", "Q2 print (late July)"),
       ("0000004904-17-000040", 2017, 2, "Jul 27", "Q3 print (late October)"),
       ("0000004904-17-000056", 2017, 3, "Oct 26", "Q4 print (late January)")]

# sources, in publication order within each kind (ids continue from the 2008-2013 sheet's AE68)
KSID = {fy: src(acc, f"American Electric Power FY{fy} 10-K (annual report, exhibit 13)",
                f"history vintage FY{fy}; the Q4 {fy} quarter (Unaudited Quarterly Financial Information); the 'why' and the theme readings")
        for fy, acc in TENK.items()}
RSID = {}
for acc, fy, q, *_ in REL:
    RSID[acc] = src(acc, f"AEP Q{q} {fy} earnings (8-K exhibit 99.1)", f"the Q{q} {fy} print and its earnings guidance")
QSID = {k: src(acc, f"American Electric Power Q{k[1]} {k[0]} 10-Q (condensed consolidated statements of income)",
               f"the Q{k[1]} {k[0]} quarter's revenues, operating income and dividend") for k, acc in TENQ.items()}
for s_ in SOURCES.values():
    assert s_["published"] >= START

# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────
def cols(header, fy):
    """(current, prior) column indexes in a release header row: '2014 | 2013 | Variance ...' or '1Q 14 | 1Q 13 | ...' or
    '4Q 13 | 4Q 12 | ...' (a leading label cell dropped)."""
    cells = [c for c in cells_of(header) if c]
    if not re.search(r"\d", cells[0]) or cells[0] in ("GAAP Earnings", "Operating Earnings", "Operating Earnings (non-GAAP)", "ENERGY & DELIVERY SUMMARY"):
        cells = cells[1:]
    yy = [re.search(r"(\d{2,4})$", c) for c in cells[:2]]
    ys = [int(m.group(1)) % 100 for m in yy]
    assert sorted(ys) == [(fy - 1) % 100, fy % 100], (header, fy)
    return ys.index(fy % 100), ys.index((fy - 1) % 100)


SHARE_PAT = re.compile(r"(\d+) ?mm(?: shares)?(?: in)? (Q\d \d{4}|\dQ \d{4}|\d+ mo\. \d{4}|YTD \d{4})")


def shares(line, fy, q):
    got = {}
    for n, lab in SHARE_PAT.findall(re.sub(r"\s+", " ", line)):
        m = re.match(r"(\d)Q (\d{4})", lab)
        got[f"Q{m.group(1)} {m.group(2)}" if m else lab] = float(n)
    qq = got[f"Q{q} {fy}"]
    yr = got.get(f"12 mo. {fy}", got.get(f"YTD {fy}")) if q == 4 else None
    return qq, yr


MTM = re.compile(r"Mark-to-Market ?[Ii]mpact of (Economic|Commodity|commodity) ?[Hh]edging ?Activities")
DASH = {"-", "—", "–", "$ -", "$ —"}


def release(acc, fy, q):
    p = path(acc, "EX-99.1__*.rows.txt")
    L = text(p)[1]
    kh = next(k for k, l in enumerate(L) if re.match(r"^20\d\d \| 20\d\d \| Variance", l))
    ci, pi = cols(L[kh], fy)
    rv, rrv, _ = row(p, r"Revenue \(\$ ?in billions\):?", start=kh)
    ke = next(k for k in range(kh, len(L)) if L[k].startswith("EPS ($)"))
    eg, reg, _ = row(p, "GAAP", start=ke)
    eo, reo, _ = row(p, r"Operating( \(non-GAAP\))?", start=ke)     # "(non-GAAP)" from Q3 2017
    sh_line = next(l for l in L[ke:] if l.startswith("EPS based on"))
    CHECK.setdefault(p, []).append(sh_line)
    qsh, ysh = shares(sh_line, fy, q)
    kseg = next(k for k, l in enumerate(L) if re.match(r"^Operating Earnings( \(non-GAAP\))? \| ", l))
    sci, spi = cols(L[kseg], fy)
    kt = next(k for k, l in enumerate(L) if re.match(r"^Three Months End(ing|ed)", l, re.I))
    kkh = next(k for k in range(kt, kt + 4) if L[k].startswith("ENERGY & DELIVERY SUMMARY"))
    kci, kpi = cols(L[kkh], fy)
    out = {"p": p, "rev": (rv[ci], rv[pi]), "eg": (eg[ci], eg[pi]), "eo": (eo[ci], eo[pi]), "qsh": qsh,
           "rows": {"revenue": rrv, "eps_gaap": reg, "eps_operating": reo, "shares": sh_line}, "header": L[kh]}
    if (fy, q) == (2013, 4):
        # the last release on the old segments: Utility Operations and one retail total (the 2010-2013 reading)
        uv, ru, _ = row(p, "Utility Operations", start=kseg, stop=kseg + 3)
        kv, rk, _ = row(p, r"Total Retail \(a\)", start=kkh, stop=kkh + 10)
        out.update(util=(uv[sci], uv[spi]), kwh=(kv[kci], kv[kpi]), segments="old")
        out["rows"].update(utility=ru, kwh=rk)
        assert not any(MTM.search(l) for l in L), "no mark-to-market line before Q1 2014"
    else:
        # from Q1 2014 the regulated utilities are two segments, Vertically Integrated Utilities and Transmission & Distribution
        # Utilities; the Utility signal is their sum, each print's own two columns; retail KWH the two segments' retail totals
        va, rva, _ = row(p, r"Vertically Integrated Utilities( \([a-z]\))?", start=kseg, stop=kseg + 4)
        vb, rvb, _ = row(p, r"Transmission & Distribution Utilities( \([a-z]\))?", start=kseg, stop=kseg + 4)
        ka, rka, ia = row(p, r"Total Retail", start=kkh, stop=kkh + 12)
        kb, rkb, _ = row(p, r"Total Retail \(b\)", start=ia + 1, stop=ia + 14)
        assert re.search(r"^Vertically Integrated Utilities$", "\n".join(L[kkh:ia]), re.M), "the first retail total is VIU's"
        out.update(util=(round(va[sci] + vb[sci], 3), round(va[spi] + vb[spi], 3)), util_parts=((va[sci], vb[sci]), (va[spi], vb[spi])),
                   kwh=(ka[kci] + kb[kci], ka[kpi] + kb[kpi]), segments="new")
        out["rows"].update(utility=rva, utility_td=rvb, kwh=rka, kwh_td=rkb)
        # the mark-to-market line of every reconciliation table: never in the two utility segments' columns (asserted)
        mt = [l for l in L if MTM.match(cells_of(l)[0]) and len(cells_of(l)) >= 8]   # the tables, not the EPS bridge's one-cell rows
        assert mt, (acc, "a reconciliation with no mark-to-market line")
        for l in mt:
            cs = [c for c in cells_of(l)[1:] if c and not NOTE.match(c) and c not in ("a", "(a)")]
            assert cs[0] in DASH and cs[1] in DASH, (acc, "a mark-to-market amount in a utility segment's column", l)
        out["mtm_row"] = mt[0]
        CHECK.setdefault(p, []).append(mt[0])
    if q == 4:
        out["fy_rev"] = (rv[3 + ci], rv[3 + pi])
        out["fy_eo"] = (eo[3 + ci], eo[3 + pi])
        out["fy_eg"] = (eg[3 + ci], eg[3 + pi])
        out["fy_sh"] = ysh
    return out


def statement(fy, q):
    """The quarter's revenues and operating income (current, year-ago) and, from a 10-Q, the quarter's dividend per share."""
    if q != 4:
        p = path(TENQ[(fy, q)], "10-Q__*.rows.txt")
        ks = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")   # OPERATIONS: Q3 2016, a loss quarter
        rv, rr, _ = row(p, "TOTAL REVENUES", start=ks)
        oi, ro, _ = row(p, r"OPERATING INCOME( \(LOSS\))?", start=ks)
        dv, rd, _ = row(p, r"CASH DIVIDENDS (PAID|DECLARED) PER SHARE", start=ks)
        return ({"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "rows": [rr, ro, rd]}, dv[0], rd,
                QSID[(fy, q)], f"the Q{q} {fy} 10-Q")
    p = EXH[fy]
    L = text(p)[1]
    ka = next(k for k, l in enumerate(L) if re.match(r"^\d\d\.( \|)? UNAUDITED QUARTERLY FINANCIAL INFORMATION", l))
    if fy <= 2014:          # 'YYYY Quarterly Periods Ended' blocks, four quarter columns (the 2010-2013 layout)
        kc = next(k for k in range(ka, len(L)) if L[k].startswith(f"{fy} Quarterly Periods Ended"))
        kp = next(k for k in range(ka, len(L)) if L[k].startswith(f"{fy - 1} Quarterly Periods Ended"))
        rv, rr, _ = row(p, "(Total )?Revenues", start=kc, n=4)
        oi, ro, _ = row(p, r"Operating Income", start=kc, n=4)
        rv0, rr0, _ = row(p, "(Total )?Revenues", start=kp, n=4)
        oi0, ro0, _ = row(p, r"Operating Income", start=kp, n=4)
        cur, pri = (rv[3], oi[3]), (rv0[3], oi0[3])
        rows_ = [rr, ro, rr0, ro0]
    else:                   # from the FY2015 10-K: a block per quarter end, a column per registrant, AEP's first
        assert re.search(r"Quarterly Periods Ended: \| AEP \|", "\n".join(L[ka:ka + 8])), "AEP is the first registrant column"
        kc = next(k for k in range(ka, len(L)) if L[k].strip() == f"December 31, {fy}")
        kp = next(k for k in range(ka, len(L)) if L[k].strip() == f"December 31, {fy - 1}")
        rv, rr, _ = row(p, "Total Revenues", start=kc, stop=kc + 3)
        oi, ro, _ = row(p, r"Operating Income( \(Loss\))?", start=kc, stop=kc + 4)
        rv0, rr0, _ = row(p, "Total Revenues", start=kp, stop=kp + 3)
        oi0, ro0, _ = row(p, r"Operating Income( \(Loss\))?", start=kp, stop=kp + 4)
        cur, pri = (rv[0], oi[0]), (rv0[0], oi0[0])
        rows_ = [rr, ro, rr0, ro0]
    return ({"rev_m": cur[0], "rev_prior_m": pri[0], "oi_m": cur[1], "oi_prior_m": pri[1], "rows": rows_}, None, None,
            KSID[fy], f"the FY{fy} 10-K quarterly data")


EXH = {fy: path(acc, "EX-13__*.rows.txt") for fy, acc in TENK.items()}
K10 = {fy: path(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}

PRINTS, DIV, RELD = [], [], {}
for acc, fy, q, rel, nxt in REL:
    r_ = release(acc, fy, q)
    RELD[(fy, q)] = r_
    st, dv, rd, qsid, qdoc = statement(fy, q)
    sid = RSID[acc]
    new = r_["segments"] == "new"
    raw = {"rev_b_release": r_["rev"][0], "rev_b_release_prior": r_["rev"][1], "util_m": r_["util"][0], "util_prior_m": r_["util"][1],
           "kwh_m": r_["kwh"][0], "kwh_prior_m": r_["kwh"][1], "eps_q": r_["eo"][0], "eps_q_prior": r_["eo"][1],
           "eps_gaap_q": r_["eg"][0], "eps_gaap_q_prior": r_["eg"][1], "dil_sh_m": r_["qsh"]}
    uo, ku = r_["util"], r_["kwh"]
    eq = r_["eg"] if new else r_["eo"]          # from Q1 2014 the print's EPS is GAAP (the operating measure removes MTM marks)
    if new:
        (a0, b0), (a1, b1) = r_["util_parts"]
        unote = (f"regulated utilities' operating earnings ${uo[0]:,.1f}M vs ${uo[1]:,.1f}M (Vertically Integrated Utilities ${a0:,.1f}M vs "
                 f"${a1:,.1f}M plus Transmission & Distribution Utilities ${b0:,.1f}M vs ${b1:,.1f}M; the two segments that succeed Utility "
                 "Operations from the Q1 2014 release, both columns as this release shows them; their special items are one-offs, the "
                 "mark-to-market line falling in Generation & Marketing)")
        knote = f"total retail sales {ku[0]:,.0f} vs {ku[1]:,.0f} million KWH (the two utility segments' retail totals)"
        enote = (f"GAAP {usd(r_['eg'][0])} vs {usd(r_['eg'][1])} (operating {usd(r_['eo'][0])} vs {usd(r_['eo'][1])}: the operating "
                 "measure also removes the mark-to-market impact of economic hedging activities, a recurring item)")
    else:
        unote = (f"Utility Operations operating earnings ${uo[0]:,.0f}M vs ${uo[1]:,.0f}M (Transmission Operations a segment of its own "
                 "from the Q1 2012 release; both columns as this release shows them)")
        knote = f"total retail sales {ku[0]:,.0f} vs {ku[1]:,.0f} million KWH"
        enote = f"operating {usd(r_['eo'][0])} vs {usd(r_['eo'][1])} (GAAP {usd(r_['eg'][0])} vs {usd(r_['eg'][1])})"
    pr = {
        "quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": r_["rows"],
        "sales_b": r_["rev"][0], "sales_pct": g1(r_["rev"][1], r_["rev"][0]), "util_pct": g1(uo[1], uo[0]),
        "kwh_pct": g1(ku[1], ku[0]), "eps_q": eq[0], "eps_q_prior": eq[1], "eps_pct": g1(eq[1], eq[0]),
        "diluted_shares_m": r_["qsh"],
        "sales_note": f"revenue ${r_['rev'][0]:.1f}B vs ${r_['rev'][1]:.1f}B a year earlier (the release, to $0.1 billion)",
        "util_note": unote, "kwh_note": knote, "eps_note": enote,
        "next_print": nxt, "source_title": SOURCES[sid]["title"],
        "stmt": {"published": SOURCES[qsid]["published"], "source": qsid, **st,
                 "sales_pct": g1(st["rev_prior_m"], st["rev_m"]), "opm": mg(st["oi_m"], st["rev_m"]),
                 "opm_bp": round((mg(st["oi_m"], st["rev_m"]) - mg(st["oi_prior_m"], st["rev_prior_m"])) * 100, 1),
                 "note": (f"revenues ${st['rev_m']:,.1f}M vs ${st['rev_prior_m']:,.1f}M, operating income ${st['oi_m']:,.1f}M vs "
                          f"${st['oi_prior_m']:,.1f}M ({qdoc})")}}
    if new:
        pr["eps_basis"] = "GAAP"
    assert pr["stmt"]["published"] >= pr["published"], (pr["quarter"], "the statements follow the release")
    PRINTS.append(pr)
    if dv is not None:
        lab = re.match(r"CASH DIVIDENDS (PAID|DECLARED)", rd).group(1).lower()
        DIV.append({"published": SOURCES[qsid]["published"], "quarterly": dv, "source": qsid,
                    "note": f"${dv:.2f} a quarter, ${dv * 4:.2f} a year: the Q{q} {fy} 10-Q's cash dividends {lab} per share for the quarter"})

# the one-off test on FY2016 (the AAPL FY2002 test): the Q4 2016 release's year-to-date special items other than the mark-to-market line
p16 = RELD[(2016, 4)]["p"]
L16 = text(p16)[1]
k16 = next(k for k, l in enumerate(L16) if l.startswith("Financial Results for Year-to-Date 2016"))
g16, rg16, i16 = row(p16, r"GAAP Earnings( \(Loss\))?", start=k16)
o16, ro16, j16 = row(p16, r"Operating Earnings( \(Loss\))?", start=i16)
items16 = []
for k in range(i16 + 1, j16):
    cs = cells_of(L16[k])
    if cs[0] in ("Special Items", "Total Special Items") or not cs[0]:
        continue
    vals = [c for c in cs[1:] if c and not NOTE.match(c) and not re.fullmatch(r"\(?[a-z]\)?", c)]
    items16.append((cs[0], num(vals[-2]), num(vals[-1]), L16[k]))
    CHECK.setdefault(p16, []).append(L16[k])
one16 = [(n, m, e) for n, m, e, _ in items16 if not MTM.match(n)]
mtm16 = [(n, m, e) for n, m, e, _ in items16 if MTM.match(n)]
ni16, sum16 = g16[-2], sum(m for _, m, _ in one16)
assert round(ni16 + sum16 + sum(m for _, m, _ in mtm16), 1) == o16[-2], (ni16, sum16, mtm16, o16)
assert sum16 > ni16, "FY2016's listed one-offs exceed its net income (the AAPL FY2002 test)"
EXCL16 = (f"FY16 excluded (the AAPL FY2002 test): the Q4 2016 release's listed one-off special items, "
          + ", ".join((f"{n} ${m:,.1f}M" if m >= 0 else f"{n} (a ${-m:,.1f}M benefit)") for n, m, _ in one16)
          + f", ${sum16:,.1f}M net after tax, exceed the year's ${ni16:,.1f}M of GAAP earnings (GAAP {usd(RELD[(2016, 4)]['fy_eg'][0])}, "
          f"under half the year's EPS without them); no filing prints the year's EPS excluding only them (the operating "
          f"{usd(RELD[(2016, 4)]['fy_eo'][0])} also removes the mark-to-market line)")

# every Q4 release comes weeks before its 10-K (asserted), so its year extends the vintage until then
for (fy, q), r_ in RELD.items():
    if q == 4:
        acc = [a for a, y, qq, *_ in REL if (y, qq) == (fy, 4)][0]
        assert SOURCES[RSID[acc]]["published"] < SOURCES[KSID[fy]]["published"]
        pr = [p for p in PRINTS if (p["fy"], p["q"]) == (fy, 4)][0]
        rvy, eoy, egy = r_["fy_rev"], r_["fy_eo"], r_["fy_eg"]
        if fy == 2013:
            norm, nn = eoy[0], f"FY13 operating ${eoy[0]:.2f} (GAAP ${egy[0]:.2f})"
        else:
            norm, nn = egy[0], (f"FY{fy % 100:02d} GAAP {usd(egy[0])} (operating {usd(eoy[0])}, which also removes the mark-to-market line"
                                + ("; the release prints no EPS from continuing operations, so its total, with the barge disposition in "
                                   "discontinued operations, until the 10-K" if fy == 2015 else "") + ")")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": norm, "eps_gaap": egy[0],
                           "revenue_usd_b": rvy[0], "diluted_shares_m": r_["fy_sh"],
                           "sales_growth": round((rvy[0] / rvy[1] - 1) * 100, 1),
                           "normalization_note": (f"{nn}, revenue ${rvy[0]:.1f}B (to $0.1 billion) and {r_['fy_sh']:.0f} million shares "
                                                  f"from the Q4 {fy} release until the 10-K")}
        if fy == 2016:
            pr["fy_actual"]["excluded"] = EXCL16

# ── the history vintages: the FY2013-FY2016 10-Ks' exhibit 13 ────────────────────────────────────────────────────────────────────
v_old = old["history_vintages"][-1]
WHY_HOLD = ("It is a public utility holding company that owns, directly or indirectly, all of the outstanding common stock of its "
            "public utility subsidiaries and varying percentages of other subsidiaries.")
WHY_SEASON = "The sale of electric power is generally a seasonal business."
LISTING = "AEP common stock is traded principally on the New York Stock Exchange."
MINE = "SWEPCo also owns and operates a lignite coal mining operation."
CO2 = {2013: ("If substantial CO2 emission reductions are required, there will be significant increases in capital expenditures and "
              "operating costs which would hasten the ultimate retirement of older, less-efficient, coal-fired units."),
       2014: ("If substantial CO2 emission reductions are required, there will be significant increases in capital expenditures and "
              "operating costs which would hasten the ultimate retirement of older, less-efficient, coal-fired units."),
       2015: ("If substantial additional CO2 emission reductions are required, there will be significant increases in capital "
              "expenditures and operating costs which would hasten the ultimate retirement of older, less-efficient, coal-fired units."),
       2016: ("If substantial additional CO2 emission reductions are required, there will be significant increases in capital "
              "expenditures and operating costs which would hasten the ultimate retirement of older, less-efficient, coal-fired units.")}
CLOUD_ASU = "whether a cloud computing arrangement includes a software license"
SEGS = ["Vertically Integrated Utilities", "Transmission and Distribution Utilities", "AEP Transmission Holdco", "Generation & Marketing"]


def business(fy, k):
    """The vintage's business line in its own 10-K's segment names (each asserted in the 10-K; AEP River Operations, the commercial
    barges, while the 10-K reports it as a segment)."""
    t = text(k)[0]
    for s_ in SEGS:
        assert s_ in t, (fy, s_)
    river = fy <= 2014
    return ("an electric utility holding company: rate-regulated utilities (the Vertically Integrated Utilities and Transmission and "
            "Distribution Utilities segments: AEP Ohio, AEP Texas, Appalachian Power, Indiana Michigan Power, Kentucky Power, Public "
            "Service Company of Oklahoma, Southwestern Electric Power), the transmission-only companies (AEP Transmission Holdco) and "
            "competitive generation and marketing (Generation & Marketing)" + ("; the commercial barges (AEP River Operations)" if river else ""))
ITEMS = {2013: "2013's plant impairments (Muskingum River 5, Big Sandy FGD, Turk), the Amos Unit 3 disallowance, the reversed Virginia storm "
               "deferral, the restructuring and the UK windfall tax credit"}


def theme_reads(fy, k, p):
    """Each live theme's reading on the vintage's own words (ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04, ENERGY_TRANSITION
    from 2015-12-12; OFFSHORE and CLOUD as before), every word asserted."""
    t = (text(k)[0] + " " + text(p)[0]).lower()
    for w in ("e-commerce", "ecommerce", "streaming", "offshore"):
        assert w not in t, (fy, w)
    cloud = t.count("cloud")
    if cloud:                                       # the only cloud words: ASU 2015-05 on fees paid in a cloud computing arrangement
        quote(p, CLOUD_ASU)
        assert t.count("cloud") == 2 * t.count("cloud computing arrangement includes a software license"), (fy, "other cloud words")
    return {"OFFSHORE": "out of scope: its scope is IT services; no AEP 10-K or annual report contains the word offshore",
            "CLOUD": ("out of scope: its scope is on-premise IT; " + (f"the FY{fy} annual report names the cloud only in an accounting "
                      f"standard, ASU 2015-05 ('{CLOUD_ASU}'; text only)" if cloud else f"no FY{fy} 10-K or annual report contains the word cloud")),
            "ECOMMERCE": f"out of scope: its scope is physical retail; no FY{fy} 10-K or annual report contains e-commerce",
            "STREAMING": f"out of scope: its scope is linear TV; no FY{fy} 10-K or annual report contains streaming",
            "ENERGY_TRANSITION": ("in scope: its scope names coal reserves, and the 10-K says SWEPCo owns and operates a lignite "
                                  "mine; with its CO2 risk factor, company-"
                                  "acknowledged, no market read (the SO encoding)")}


def vintage(fy, ong, carried):
    """One 10-K vintage: the parent's five-year selected data, statement of income and statement of cash flows, and Item 1's words.
    `ong` maps each year to (its EPS, the source id, the row or sentence that holds it); the history keeps the ten fiscal years to
    the latest one."""
    p, k = EXH[fy], K10[fy]
    sid = KSID[fy]
    k0 = aep_anchor(p, r"^SELECTED CONSOLIDATED FINANCIAL DATA")
    rev, rrev, _ = row(p, "Total Revenues", start=k0)
    oi5, roi5, _ = row(p, "Operating Income", start=k0)
    cont, rcont, _ = row(p, r"Income Before Extraordinary Items|From Continuing Operations", start=k0, after=r"^Basic Earnings")
    sh, rsh, _ = row(p, r"Weighted Average Number of Basic Shares Outstanding \(in millions\)", start=k0)
    dps, rdps, _ = row(p, r"Cash Dividends (Paid|Declared) per AEP Common Share", start=k0)
    assert len(rev) == len(oi5) == len(cont) == len(sh) == len(dps) == 5
    dlab = re.match(r"Cash Dividends (Paid|Declared)", rdps).group(1).lower()
    ks = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF INCOME")
    kt = next(i for i in range(ks, len(text(p)[1])) if text(p)[1][i].startswith("TOTAL REVENUES"))
    kr = next(i for i in range(ks, kt) if text(p)[1][i].strip() == "REVENUES")
    lines_ = []
    for i in range(kr + 1, kt):
        vv, rl, _ = row(p, re.escape(cells_of(text(p)[1][i])[0]), start=i, stop=i + 1)
        lines_.append((cells_of(text(p)[1][i])[0], vv, rl))
    trev, rtrev, _ = row(p, "TOTAL REVENUES", start=ks)
    assert abs(sum(v[0] for _, v, _ in lines_) - trev[0]) < 0.2, (fy, "the revenue lines sum to the total")
    oi3, _, _ = row(p, "OPERATING INCOME", start=ks)
    pti, rpti, _ = row(p, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAX EXPENSE( \(CREDIT\))? AND EQUITY EARNINGS", start=ks)
    tax, rtax, _ = row(p, r"Income Tax Expense( \(Credit\))?", start=ks)
    kc = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Flows from Operating Activities", start=kc)
    capex, rcapex, _ = row(p, "Construction Expenditures", start=kc)
    divp, rdivp, _ = row(p, "Dividends Paid on Common Stock", start=kc)
    assert trev[0] == rev[0] and oi3[0] == oi5[0], (fy, "the statement's revenue and operating income equal the selected data's")
    for s_ in (WHY_HOLD, WHY_SEASON, MINE, CO2[fy]):
        quote(k, s_)
    quote(p, LISTING)
    for t_ in (text(k)[0], text(p)[0]):
        assert "cyclical" not in t_.lower(), (fy, "a 10-K that says cyclical")
    reads = theme_reads(fy, k, p)
    yrs = list(range(fy, fy - 5, -1))
    gaap, revs, shs, rsrc = (dict(carried[x]) for x in ("eps_gaap", "revenue", "shares", "revenue_sources"))
    for i, y in enumerate(yrs):
        gaap[str(y)] = cont[i]
        revs[str(y)] = round(rev[i] / 1000, 4)
        shs[str(y)] = sh[i]
        rsrc[str(y)] = sid
    if fy >= 2014:                       # from FY2014 the history's EPS is GAAP basic EPS from continuing operations (the vintage's own)
        for i, y in enumerate(yrs):
            if y >= 2014:
                ong[y] = (cont[i], sid, rcont)
    excluded = {}
    if fy >= 2016:
        excluded["2016"] = EXCL16
        ong.pop(2016, None)
    keep = [str(y) for y in sorted(set(ong) | {int(x) for x in excluded}) if y > fy - 10]
    keep_n = [y for y in keep if y not in excluded]
    eps_n = {y: ong[int(y)][0] for y in keep_n}
    eps_s = {y: ong[int(y)][1] for y in keep_n}
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({s_ for s_ in list(eps_s.values()) + [rsrc[y] for y in keep] if s_ != sid},
                                   key=lambda x: int(x[2:])),
         "company": "American Electric Power Company, Inc.", "exchange": "NYSE", "symbol": "AEP", "business_line": business(fy, k),
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s,
         "eps_first_excluded": {},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rsrc[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: rsrc[y] for y in keep},
         "shares_note": v_old["shares_note"],
         "normalization": ("the company's operating EPS (ongoing to Q1 2012) to 2013 (GAAP earnings excluding the special items each Q4 "
                           "release lists, every one a one-off: dispositions, impairments, discontinued operations, accounting changes, "
                           "regulatory and litigation settlements, severance, plant retirements, the Texas stranded-cost decision, the UK "
                           "windfall tax items; " + ITEMS[2013] + "), each year from the latest release that prints it (the ACN rule)"
                           + ("; GAAP basic EPS from continuing operations from 2014, as the operating measure from the Q1 2014 release "
                              "also removes the mark-to-market impact of economic hedging activities, a recurring item (a seam)"
                              if fy >= 2014 else "")
                           + "; the ten fiscal years to the latest one"),
         "pe_window_start": v_old["pe_window_start"],
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi5[0]:,.1f}M / total revenues ${rev[0]:,.1f}M (selected data)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income tax expense and equity earnings ${pti[0]:,.1f}M / revenues "
                               f"${trev[0]:,.1f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${tax[0]:,.1f}M / pre-tax income ${pti[0]:,.1f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows from operating activities ${ocf[0]:,.1f}M less construction expenditures ${-capex[0]:,.1f}M "
                      "(the utilities' environmental, generation and transmission build-out)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.1f}M in {fy} (${dps[0]:.2f} a share {dlab}); no "
                              "repurchase program in the statement of cash flows"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share {dlab} in {fy} (the FY{fy % 100:02d} 10-K's selected data)",
         "groups": [[n, round(vv[0] / 1000, 3), round((vv[0] / vv[1] - 1) * 100, 1)] for n, vv, _ in lines_],
         "groups_basis": f"FY{fy % 100:02d} revenues by line (the statement of income's revenue lines)",
         "margin_signal_name": "EPS growth (GAAP)" if fy >= 2014 else v_old["margin_signal_name"],
         "kind": "DURABLE",
         "kind_text": v_old["kind_text"],
         "why": (f"'{WHY_HOLD}' '{WHY_SEASON}' (the FY{fy} 10-K's own words; no AEP 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "theme_reads": reads, "reserves_quote": MINE, "transition_quote": CO2[fy],
         "rows": [rrev, roi5, rcont, rsh, rdps, rtrev, rpti, rtax, rocf, rcapex, rdivp] + [r for _, _, r in lines_]}
    if excluded:
        v["eps_excluded"] = excluded
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rsrc}


# the operating EPS each Q4 release prints for 2013 (the Q4 2013 release, then the Q4 2014 release; 2013 has no mark-to-market line,
# asserted), each vintage taking the latest release public by its own date
ONG = {int(y): (e, v_old["eps_sources"][y], None) for y, e in v_old["eps_normalized"].items()}
V = []
carry = {"eps_gaap": dict(v_old["eps_gaap"]), "revenue": dict(v_old["revenue_usd_b"]), "shares": dict(v_old["diluted_shares_m"]),
         "revenue_sources": dict(v_old["revenue_sources"])}
for fy in (2013, 2014, 2015, 2016):
    if fy in (2013, 2014):
        r_ = RELD[(fy, 4)]
        rid = RSID[[a for a, y, qq, *_ in REL if (y, qq) == (fy, 4)][0]]
        if fy == 2013:
            assert ONG[2012][0] == r_["fy_eo"][1], "the Q4 2013 release's 2012 equals the FY2012 vintage's"
            ONG[2012] = (r_["fy_eo"][1], rid, r_["rows"]["eps_operating"])
            ONG[2013] = (r_["fy_eo"][0], rid, r_["rows"]["eps_operating"])
        else:
            assert r_["fy_eo"][1] == ONG[2013][0]
            ONG[2013] = (r_["fy_eo"][1], rid, r_["rows"]["eps_operating"])
    v, carry = vintage(fy, ONG, carry)
    assert all(SOURCES.get(x, old["sources"].get(x))["published"] <= v["published"] for x in v["sources"]), (fy, "a vintage cites a later source")
    V.append(v)
for v_ in V:
    for d_ in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources"):
        v_[d_] = dict(sorted(v_[d_].items()))

# ── EPS guides: the operating EPS ranges (the company gives no GAAP equivalent; from Q3 2016 a GAAP figure 'reflecting special items
# recorded' to date, not a GAAP forecast of the year) ───────────────────────────────────────────────────────────────────────────
G = []
UNUSED = ("display only: from the Q1 2014 release the operating measure also removes the mark-to-market impact of economic hedging "
          "activities, a recurring item, and AEP gives no GAAP forecast of the year")
RG = {(2013, 4): (2014, [3.20, 3.40], "Management reaffirmed 2014 operating earnings guidance of $3.20 to $3.40 per share."),
      (2014, 1): (2014, [3.35, 3.55], "Management is increasing 2014 operating earnings guidance to $3.35 to $3.55 per share, from $3.20 "
                                      "to $3.40 per share, while reaffirming 2015 and 2016 earnings guidance."),
      (2014, 2): (2014, [3.35, 3.55], "Management reaffirmed its 2014 operating earnings guidance range of $3.35 to $3.55 per share."),
      (2014, 3): (2014, [3.40, 3.50], "Management narrowed its 2014 operating earnings guidance range to $3.40 to $3.50 per share from $3.35 "
                                      "to $3.55 per share."),
      (2014, 4): (2015, [3.40, 3.60], "Management reaffirmed its 2015 operating earnings guidance range of $3.40 to $3.60 per share."),
      (2015, 1): (2015, [3.40, 3.60], "Management reaffirmed its 2015 operating earnings guidance range of $3.40 to $3.60 per share."),
      (2015, 2): (2015, [3.50, 3.65], "Management increased and narrowed its 2015 operating earnings guidance range to $3.50 to $3.65 per "
                                      "share from the previous 2015 operating earnings guidance of $3.40 to $3.60 per share."),
      (2015, 3): (2015, [3.67, 3.77], "Management has increased and narrowed its 2015 operating earnings guidance range to $3.67 to $3.77 "
                                      "per share from the previous 2015 operating earnings guidance of $3.50 to $3.65 per share."),
      (2015, 4): (2016, [3.60, 3.80], "Management reaffirmed its 2016 operating earnings guidance range of $3.60 to $3.80 per share."),
      (2016, 1): (2016, [3.60, 3.80], "Management reaffirmed its 2016 operating earnings guidance range of $3.60 to $3.80 per share."),
      (2016, 2): (2016, [3.60, 3.80], "Management reaffirmed its 2016 operating earnings guidance range of $3.60 to $3.80 per share."),
      (2016, 3): (2016, [3.75, 3.85], "AEP increased and narrowed its 2016 operating earnings guidance range to $3.75 to $3.85 per share."),
      (2016, 4): (2017, [3.55, 3.75], "AEP reaffirmed its 2017 operating earnings guidance range of $3.55 to $3.75 per share, reflecting "
                                      "dilution from the competitive generation asset sale announced in third-quarter 2016."),
      (2017, 1): (2017, [3.55, 3.75], "Management reaffirmed its 2017 operating earnings guidance range of $3.55 to $3.75 per share."),
      (2017, 2): (2017, [3.55, 3.75], "Management reaffirms its 2017 operating earnings guidance range of $3.55 to $3.75 per share."),
      (2017, 3): (2017, [3.55, 3.68], "Management narrowed its 2017 operating earnings guidance range to $3.55 to $3.68 per share.")}
GAAPQ = {(2016, 3): "Reflecting special items recorded through the third quarter, the estimated earnings per share on a GAAP basis would be "
                    "$0.96 to $1.06 per share.",
         (2016, 4): "Reflecting this expected gain, the estimated earnings per share on a GAAP basis would be $3.83 to $4.03.",
         (2017, 1): "Reflecting special items recorded through the first quarter, the estimated earnings per share on a GAAP basis would be "
                    "$3.79 to $3.99 per share.",
         (2017, 2): "Reflecting special items recorded through the second quarter, the estimated earnings per share on a GAAP basis would "
                    "be $3.80 to $4.00 per share.",
         (2017, 3): "Reflecting special items recorded through the third quarter, the estimated earnings per share on a GAAP basis would be "
                    "$3.80 to $3.93 per share."}
for acc, fy, q, *_ in REL:
    gfy, rng, q_ = RG[(fy, q)]
    g = {"fy": gfy, "published": SOURCES[RSID[acc]]["published"], "source": RSID[acc], "doc": f"Q{q} {fy} release", "eps_guide": rng,
         "quote": quote(RELD[(fy, q)]["p"], q_), "measure": "operating"}
    if (fy, q) != (2013, 4):
        g["unused"] = UNUSED
    if (fy, q) in GAAPQ:
        g["gaap_quote"] = quote(RELD[(fy, q)]["p"], GAAPQ[(fy, q)])
    G.append(g)
# the Q3 2017 release's 2018 range, given on both bases (GAAP and operating equal): a later year's guide, never current in 2014-2017
acc17 = "0000004904-17-000056"
G.append({"fy": 2018, "published": SOURCES[RSID[acc17]]["published"], "source": RSID[acc17], "doc": "Q3 2017 release",
          "eps_guide": [3.75, 3.95], "measure": "GAAP and operating",
          "quote": quote(RELD[(2017, 3)]["p"], "Company reaffirms 2018 GAAP and operating earnings guidance range of $3.75 to $3.95 per share")})
for (fy, q), r_ in RELD.items():      # (the Q4 2016 release instead estimates the year 'on a GAAP basis' with the expected gain)
    if (fy, q) != (2016, 4):
        quote(r_["p"], "Therefore, AEP is not able to provide a corresponding GAAP equivalent for earnings guidance.")
MTM_Q = quote(RELD[(2014, 1)]["p"], RELD[(2014, 1)]["mtm_row"].split(" | ")[0])

f["sources"] = {**old["sources"], **SOURCES}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PRINTS
f["eps_guides"] = old["eps_guides"] + sorted(G, key=lambda g: (g["published"], int(g["source"][2:]), g["fy"]))
f["dividends"] = old["dividends"] + DIV
f["_doc"] = old["_doc"].replace("gen_aep_1013.py (2010-2013)", "gen_aep_1013.py (2010-2013) and gen_aep_1417.py (2014-2017)")
for k in ("guides", "events", "company_names", "listings", "rule_t", "price_basis", "splits", "distributions", "eps_guide_basis"):
    assert f[k] == old[k]
for k, v in old.items():          # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif isinstance(v, dict) and k != "_doc":
        assert all(f[k][kk] == vv for kk, vv in v.items()), k
out = A.out or os.path.join(REPO, "retro", "facts", "AEP.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_aep_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["util_pct"], p["kwh_pct"], p["eps_q"], p["eps_q_prior"], p["stmt"]["published"],
          p["stmt"]["sales_pct"], p["stmt"]["opm_bp"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded"))
for g in G:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"], "unused" if "unused" in g else "FIELD")
print(EXCL16)
print(f"wrote {out}: {len(SOURCES)} new sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
