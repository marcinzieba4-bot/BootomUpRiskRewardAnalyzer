#!/usr/bin/env python3
"""Extend retro/facts/AEP.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_aep.py, gen_aep_1013.py and gen_aep_1417.py: only the parent's consolidated figures and per-share data
are read from the combined filings (each table asserted directly under the "AMERICAN ELECTRIC POWER COMPANY, INC. AND SUBSIDIARY
COMPANIES" heading); each raw figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim
checklist); every rate, margin and change is computed, never typed; every quoted sentence is asserted present in its own filing word for
word; every column is located from its own header row. Only filings accepted on or before 2021-12-31 are read. The downloads (outside the
repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 4904 <dir>
    python3 retro/tools/edgar.py fetch 4904 <dir> --from 2017-12-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/aep/gen_aep_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/AEP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_aep_1821.json

--facts-in is the 2008-2017 sheet gen_aep_1417.py writes (default: retro/facts/AEP.json, which must then hold 2008-2017 only). What
the batch reads and decides is in retro/README.md, "AEP 2018-2021". In short: the operating measure still removes the mark-to-market
impact of commodity hedging activities, a recurring item, so the history stays GAAP basic EPS from continuing operations and every
operating guide is display only ('unused'), the Q4 2017 release's 2018 range included (its headline says "GAAP and operating", its
guidance section the operating range with no GAAP equivalent); FY2017-FY2020 pass both one-off tests on each Q4 release's listed items
('one_off_tests'); the Q4 2017 and Q4 2018 prints extend the history until their 10-Ks, the Q4 2019 and Q4 2020 releases came the morning
of their 10-Ks; the FY2020 10-K omits Item 6 and the quarterly data, so its vintage takes the statements' three years and carries the
rest, and the Q4 2020 quarter is the year less the Q3 2020 10-Q's nine months; from the 2019 10-Qs the quarter's dividend is the
statement of changes in equity's; NASDAQ: AEP from 2020-10-01 ('listings'); EV (2020-01-01) and CRYPTO (2020-10-21) join the theme
readings, and ENERGY_TRANSITION stays on the watch list on each 10-K's lignite-mine sentence and CO2 risk factor. Later ranges append
the same way (a gen_aep_2226.py reading this sheet), keeping every source id and fact written here.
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 4904
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AEP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "AEP.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
    line = re.sub(r"(?<=\| )([—–-])%", r"\1", line)   # a nil change printed "—%" (the Q4 2018 release)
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
TENK = {2017: "0000004904-18-000009", 2018: "0000004904-19-000009", 2019: "0000004904-20-000007", 2020: "0000004904-21-000010"}
TENQ = {(2018, 1): "0000004904-18-000019", (2018, 2): "0000004904-18-000039", (2018, 3): "0000004904-18-000055",
        (2019, 1): "0000004904-19-000020", (2019, 2): "0000004904-19-000040", (2019, 3): "0000004904-19-000050",
        (2020, 1): "0000004904-20-000046", (2020, 2): "0000004904-20-000062", (2020, 3): "0000004904-20-000084",
        (2021, 1): "0000004904-21-000033", (2021, 2): "0000004904-21-000052", (2021, 3): "0000004904-21-000069"}
REL = [("0000004904-18-000002", 2017, 4, "Jan 25", "Q1 print (late April)"),
       ("0000004904-18-000016", 2018, 1, "Apr 26", "Q2 print (late July)"),
       ("0000004904-18-000032", 2018, 2, "Jul 25", "Q3 print (late October)"),
       ("0000004904-18-000051", 2018, 3, "Oct 25", "Q4 print (late January)"),
       ("0000004904-19-000003", 2018, 4, "Jan 24", "Q1 print (late April)"),
       ("0000004904-19-000016", 2019, 1, "Apr 25", "Q2 print (late July)"),
       ("0000004904-19-000037", 2019, 2, "Jul 25", "Q3 print (late October)"),
       ("0000004904-19-000046", 2019, 3, "Oct 24", "Q4 print (late January)"),
       ("0000004904-20-000005", 2019, 4, "Feb 20", "Q1 print (late April)"),
       ("0000004904-20-000045", 2020, 1, "May 6", "Q2 print (late July)"),
       ("0000004904-20-000061", 2020, 2, "Aug 6", "Q3 print (late October)"),
       ("0000004904-20-000083", 2020, 3, "Oct 22", "Q4 print (late February)"),
       ("0000004904-21-000009", 2020, 4, "Feb 25", "Q1 print (late April)"),
       ("0000004904-21-000032", 2021, 1, "Apr 22", "Q2 print (late July)"),
       ("0000004904-21-000051", 2021, 2, "Jul 22", "Q3 print (late October)"),
       ("0000004904-21-000066", 2021, 3, "Oct 28", "Q4 print (late February)")]
LIST8K = "0000004904-20-000069"      # the 8-K of 2020-09-15 (Item 3.01): the transfer of the listing to NASDAQ

# sources, in publication order within each kind (ids continue from the 2008-2017 sheet's AE100)
KSID = {fy: src(acc, f"American Electric Power FY{fy} 10-K" + (" (annual report, exhibit 13)" if fy <= 2019 else " (Items 1, 1A, 5, 7 and 8)"),
                f"history vintage FY{fy}; the Q4 {fy} quarter (" + ("Unaudited Quarterly Financial Information" if fy <= 2019 else
                "the year's statement of income less the Q3 2020 10-Q's nine months") + "); the 'why' and the theme readings")
        for fy, acc in TENK.items()}
RSID = {}
for acc, fy, q, *_ in REL:
    RSID[acc] = src(acc, f"AEP Q{q} {fy} earnings (8-K exhibit 99.1)", f"the Q{q} {fy} print and its earnings guidance")
QSID = {k: src(acc, f"American Electric Power Q{k[1]} {k[0]} 10-Q (condensed consolidated statements of income and of changes in equity)",
               f"the Q{k[1]} {k[0]} quarter's revenues, operating income and dividend") for k, acc in TENQ.items()}
LSID = src(LIST8K, "American Electric Power 8-K (Item 3.01, transfer of listing)", "the listing on The NASDAQ Stock Market from 2020-10-01")
for s_ in SOURCES.values():
    assert s_["published"] >= START


# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────
def cols(header, fy):
    """(current, prior) column indexes in a release header row: '2018 | 2017 | Variance ...' or '1Q 18 | 1Q 17 | ...' (a leading
    label cell dropped)."""
    cells = [c for c in cells_of(header) if c]
    if not re.search(r"\d", cells[0]) or cells[0] in ("GAAP Earnings", "Operating Earnings", "Operating Earnings (non-GAAP)", "ENERGY & DELIVERY SUMMARY"):
        cells = cells[1:]
    yy = [re.search(r"(\d{2,4}),?$", c) for c in cells[:2]]
    ys = [int(m.group(1)) % 100 for m in yy]
    assert sorted(ys) == [(fy - 1) % 100, fy % 100], (header, fy)
    return ys.index(fy % 100), ys.index((fy - 1) % 100)


SHARE_PAT = re.compile(r"(\d+) ?(?:mm|million)(?: shares)?(?: in)? (Q\d \d{4}|\dQ \d{4}|\d+ mo\. \d{4}|YTD \d{4})")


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
    eo, reo, _ = row(p, r"Operating( \(non-GAAP\))?", start=ke)
    sh_line = next(l for l in L[ke:] if l.startswith("EPS based on"))
    CHECK.setdefault(p, []).append(sh_line)
    qsh, ysh = shares(sh_line, fy, q)
    kseg = next(k for k, l in enumerate(L) if re.match(r"^Operating Earnings( \(non-GAAP\))? \| ", l))
    sci, spi = cols(L[kseg], fy)
    kt = next(k for k, l in enumerate(L) if re.match(r"^Three Months End(ing|ed)", l, re.I))
    kkh = next(k for k in range(kt, kt + 4) if L[k].startswith("ENERGY & DELIVERY SUMMARY"))
    kci, kpi = cols(L[kkh], fy)
    # the regulated utilities are two segments, Vertically Integrated Utilities and Transmission & Distribution Utilities (the 2014
    # reading): the Utility signal is their sum, each print's own two columns; retail KWH the two segments' retail totals
    va, rva, _ = row(p, r"Vertically Integrated Utilities( \([a-z]\))?", start=kseg, stop=kseg + 4)
    vb, rvb, _ = row(p, r"Transmission & Distribution Utilities( \([a-z]\))?", start=kseg, stop=kseg + 4)
    ka, rka, ia = row(p, r"Total Retail( ?\([a-z]\))*", start=kkh, stop=kkh + 12)     # footnote markers from Q1 2019
    kb, rkb, ib = row(p, r"Total Retail( ?\([a-z]\))+", start=ia + 1, stop=ia + 14)    # T&D's: "energy delivered to distribution customers"
    assert re.search(r"^Vertically Integrated Utilities$", "\n".join(L[kkh:ia]), re.M), "the first retail total is VIU's"
    assert re.search(r"^Transmission & Distribution Utilities$", "\n".join(L[ia:ib]), re.M), "the second retail total is T&D's"
    out = {"p": p, "rev": (rv[ci], rv[pi]), "eg": (eg[ci], eg[pi]), "eo": (eo[ci], eo[pi]), "qsh": qsh,
           "rows": {"revenue": rrv, "eps_gaap": reg, "eps_operating": reo, "shares": sh_line}, "header": L[kh],
           "util": (round(va[sci] + vb[sci], 3), round(va[spi] + vb[spi], 3)), "util_parts": ((va[sci], vb[sci]), (va[spi], vb[spi])),
           "kwh": (ka[kci] + kb[kci], ka[kpi] + kb[kpi])}
    out["rows"].update(utility=rva, utility_td=rvb, kwh=rka, kwh_td=rkb)
    # the mark-to-market line of every reconciliation table: never in the two utility segments' columns (asserted)
    mt = [l for l in L if MTM.match(cells_of(l)[0]) and len(cells_of(l)) >= 8]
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


OILAB = r"OPERATING INCOME( \(LOSS\))?"


def q_dividend(p, fy, q):
    """The quarter's cash dividends declared per share: the 10-Q's statement of income row (2018), else the statement of changes in
    equity's last 'Common Stock Dividends' row before the quarter-end total, its per-share figure in its label or its footnote."""
    L = text(p)[1]
    ks = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
    try:
        dv, rd, _ = row(p, r"CASH DIVIDENDS (PAID|DECLARED) PER SHARE", start=ks, stop=ks + 60)
        return dv[0], rd, f"the statement of income's '{cells_of(rd)[0].lower()}'"
    except (AssertionError, StopIteration):
        pass
    ke = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF CHANGES IN EQUITY")
    end = {1: "MARCH 31", 2: "JUNE 30", 3: "SEPTEMBER 30"}[q]
    kt = next(k for k in range(ke, ke + 80) if re.match(rf"^TOTAL EQUITY [–-] {end}, {fy} \|", L[k]))
    kd = max(k for k in range(ke, kt) if L[k].startswith("Common Stock Dividends"))
    CHECK.setdefault(p, []).append(L[kd])
    m = re.search(r"\(\$(\d\.\d\d) per share\)", L[kd])
    if m:
        return float(m.group(1)), L[kd], "the statement of changes in equity's common stock dividends row"
    mk = re.search(r"\| \(([a-z])\) \|", L[kd])
    fl = next(l for l in L[kt:kt + 20] if re.match(rf"^\({mk.group(1)}\)( \| | )?(Cash|Common Stock) dividends declared per AEP common "
                                                   r"share were \$", l))
    CHECK.setdefault(p, []).append(fl)
    m2 = re.search(r"were \$(\d\.\d\d)(?: and \$(\d\.\d\d) for the three months ended \w+ \d+, (\d{4}) and (\d{4})(?:, respectively)?)?\.", fl)
    assert m2.group(2) is None or (int(m2.group(3)), int(m2.group(4))) == (fy, fy - 1), fl
    return float(m2.group(1)), fl, "the statement of changes in equity's footnote on the common stock dividends row"


def statement(fy, q):
    """The quarter's revenues and operating income (current, year-ago) and, from a 10-Q, the quarter's dividend per share."""
    if q != 4:
        p = path(TENQ[(fy, q)], "10-Q__*.rows.txt")
        ks = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
        rv, rr, _ = row(p, "TOTAL REVENUES", start=ks)
        oi, ro, _ = row(p, OILAB, start=ks)
        dv, rd, dlab = q_dividend(p, fy, q)
        return ({"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "rows": [rr, ro, rd]}, dv, dlab,
                QSID[(fy, q)], f"the Q{q} {fy} 10-Q")
    if fy <= 2019:          # a block per quarter end, a column per registrant, AEP's first (the FY2015-FY2016 layout)
        p = EXH[fy]
        L = text(p)[1]
        ka = next(k for k, l in enumerate(L) if re.match(r"^\d\d\.( \|)? UNAUDITED QUARTERLY FINANCIAL INFORMATION", l))
        assert re.search(r"Quarterly Periods Ended: \| AEP \|", "\n".join(L[ka:ka + 8])), "AEP is the first registrant column"
        kc = next(k for k in range(ka, len(L)) if L[k].strip() == f"December 31, {fy}")
        kp = next(k for k in range(ka, len(L)) if L[k].strip() == f"December 31, {fy - 1}")
        rv, rr, _ = row(p, "Total Revenues", start=kc, stop=kc + 3)
        oi, ro, _ = row(p, r"Operating Income( \([a-z]\))?( \(Loss\))?", start=kc, stop=kc + 4)    # (b): ASU 2017-07's recast 2017
        rv0, rr0, _ = row(p, "Total Revenues", start=kp, stop=kp + 3)
        oi0, ro0, _ = row(p, r"Operating Income( \([a-z]\))?( \(Loss\))?", start=kp, stop=kp + 4)
        return ({"rev_m": rv[0], "rev_prior_m": rv0[0], "oi_m": oi[0], "oi_prior_m": oi0[0], "rows": [rr, ro, rr0, ro0]}, None, None,
                KSID[fy], f"the FY{fy} 10-K quarterly data")
    # FY2020: the 10-K omits the quarterly data (SEC Release No. 33-10890), so the quarter is the year's statement of income less the
    # Q3 2020 10-Q's nine months, for both years (the NEM and PCG year-less-nine-months reading)
    p = K10[fy]
    ks = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF INCOME")
    yr, ryr, _ = row(p, "TOTAL REVENUES", start=ks)
    yo, ryo, _ = row(p, OILAB, start=ks)
    q3 = path(TENQ[(fy, 3)], "10-Q__*.rows.txt")
    k3 = aep_anchor(q3, r"^CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
    assert re.search(r"Nine Months Ended", "\n".join(text(q3)[1][k3:k3 + 6])), "the Q3 10-Q prints nine months"
    nr, rnr, _ = row(q3, "TOTAL REVENUES", start=k3)
    no, rno, _ = row(q3, OILAB, start=k3)
    assert len(nr) == 4 and len(yr) == 3
    cur = (round(yr[0] - nr[2], 1), round(yo[0] - no[2], 1))
    pri = (round(yr[1] - nr[3], 1), round(yo[1] - no[3], 1))
    return ({"rev_m": cur[0], "rev_prior_m": pri[0], "oi_m": cur[1], "oi_prior_m": pri[1], "rows": [ryr, ryo, rnr, rno]}, None, None,
            KSID[fy], f"the FY{fy} 10-K's statement of income less the Q3 {fy} 10-Q's nine months (no quarterly data in the 10-K)")


EXH = {fy: path(acc, "EX-13__*.rows.txt") for fy, acc in TENK.items() if fy <= 2019}
K10 = {fy: path(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
EXH[2020] = K10[2020]                  # the FY2020 10-K carries its financial statements in the document itself

PRINTS, DIV, RELD = [], [], {}
for acc, fy, q, rel, nxt in REL:
    r_ = release(acc, fy, q)
    RELD[(fy, q)] = r_
    st, dv, dlab, qsid, qdoc = statement(fy, q)
    sid = RSID[acc]
    raw = {"rev_b_release": r_["rev"][0], "rev_b_release_prior": r_["rev"][1], "util_m": r_["util"][0], "util_prior_m": r_["util"][1],
           "kwh_m": r_["kwh"][0], "kwh_prior_m": r_["kwh"][1], "eps_q": r_["eo"][0], "eps_q_prior": r_["eo"][1],
           "eps_gaap_q": r_["eg"][0], "eps_gaap_q_prior": r_["eg"][1], "dil_sh_m": r_["qsh"]}
    uo, ku, eq = r_["util"], r_["kwh"], r_["eg"]
    (a0, b0), (a1, b1) = r_["util_parts"]
    unote = (f"regulated utilities' operating earnings ${uo[0]:,.1f}M vs ${uo[1]:,.1f}M (Vertically Integrated Utilities ${a0:,.1f}M vs "
             f"${a1:,.1f}M plus Transmission & Distribution Utilities ${b0:,.1f}M vs ${b1:,.1f}M, both columns as this release shows them; "
             "their special items are one-offs, the mark-to-market line falling in Generation & Marketing)")
    knote = f"total retail sales {ku[0]:,.0f} vs {ku[1]:,.0f} million KWH (the two utility segments' retail totals)"
    enote = (f"GAAP {usd(r_['eg'][0])} vs {usd(r_['eg'][1])} (operating {usd(r_['eo'][0])} vs {usd(r_['eo'][1])}: the operating "
             "measure also removes the mark-to-market impact of commodity hedging activities, a recurring item)")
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
                          f"${st['oi_prior_m']:,.1f}M ({qdoc})")},
        "eps_basis": "GAAP"}
    assert pr["stmt"]["published"] >= pr["published"], (pr["quarter"], "the statements follow the release")
    PRINTS.append(pr)
    if dv is not None:
        DIV.append({"published": SOURCES[qsid]["published"], "quarterly": dv, "source": qsid,
                    "note": f"${dv:.2f} a quarter, ${dv * 4:.2f} a year: the Q{q} {fy} 10-Q's cash dividends declared per share for the "
                            f"quarter ({dlab})"})

# the one-off tests on FY2017-FY2020 (the AAPL FY2002 test and its mirror): each Q4 release's year-to-date special items other than
# the mark-to-market line, summed, against the year's GAAP earnings; none is met, so each year is GAAP basic EPS from continuing
# operations (the 2014-2017 reading)
ONE_OFF = {}
for fy in (2017, 2018, 2019, 2020):
    p_ = RELD[(fy, 4)]["p"]
    L_ = text(p_)[1]
    k_ = next(k for k, l in enumerate(L_) if l.startswith(f"Financial Results for Year-to-Date {fy}"))
    g_, _, i_ = row(p_, r"GAAP Earnings( \(Loss\))?", start=k_)
    o_, _, j_ = row(p_, r"Operating Earnings( \(non-GAAP\))?( \(Loss\))?( \(non-GAAP\))?", start=i_)
    items = []
    for k in range(i_ + 1, j_):
        cs = cells_of(L_[k])
        if cs[0] in ("Special Items", "Total Special Items") or not cs[0]:
            continue
        vals = [c for c in cs[1:] if c and not NOTE.match(c) and not re.fullmatch(r"\(?[a-z]\)?", c)]
        items.append((cs[0], num(vals[-2]), L_[k]))
        CHECK.setdefault(p_, []).append(L_[k])
    one = [(n, m) for n, m, _ in items if not MTM.match(n)]
    mtm = [m for n, m, _ in items if MTM.match(n)]
    ni, net = g_[-2], round(sum(m for _, m in one), 1)
    assert round(ni + net + sum(mtm), 1) == o_[-2], (fy, ni, net, mtm, o_)
    without = round(ni + net, 1)
    assert net <= ni and -net <= without, (fy, "a one-off test is met")
    ONE_OFF[str(fy)] = (f"FY{fy % 100:02d} kept: the Q4 {fy} release's listed special items other than the mark-to-market line ("
                        + ", ".join((f"{n} ${m:,.1f}M" if m >= 0 else f"{n} (a ${-m:,.1f}M benefit)") for n, m in one)
                        + f") net ${abs(net):,.1f}M " + ("of charges" if net >= 0 else "of benefits")
                        + f" against ${ni:,.1f}M of GAAP earnings (${without:,.1f}M without them): neither the AAPL FY2002 test nor its "
                        "mirror is met")

# a Q4 release that comes before its 10-K extends the vintage until then (Q4 2017, Q4 2018); the Q4 2019 and Q4 2020 releases came the
# morning of their 10-Ks (asserted), so the 10-K's vintage is public on the print's own date
for (fy, q), r_ in RELD.items():
    if q != 4:
        continue
    acc = [a for a, y, qq, *_ in REL if (y, qq) == (fy, 4)][0]
    rp, kp_ = SOURCES[RSID[acc]]["published"], SOURCES[KSID[fy]]["published"]
    if fy >= 2019:
        assert rp == kp_, (fy, "the release and the 10-K the same day")
        continue
    assert rp < kp_
    pr = [p for p in PRINTS if (p["fy"], p["q"]) == (fy, 4)][0]
    rvy, eoy, egy = r_["fy_rev"], r_["fy_eo"], r_["fy_eg"]
    nn = f"FY{fy % 100:02d} GAAP {usd(egy[0])} (operating {usd(eoy[0])}, which also removes the mark-to-market line)"
    pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": egy[0], "eps_gaap": egy[0],
                       "revenue_usd_b": rvy[0], "diluted_shares_m": r_["fy_sh"],
                       "sales_growth": round((rvy[0] / rvy[1] - 1) * 100, 1),
                       "normalization_note": (f"{nn}, revenue ${rvy[0]:.1f}B (to $0.1 billion) and {r_['fy_sh']:.0f} million shares "
                                              f"from the Q4 {fy} release until the 10-K")}

# ── the history vintages: the FY2017-FY2019 10-Ks' exhibit 13, the FY2020 10-K's statements ────────────────────────────────────────
v_old = old["history_vintages"][-1]
EXCL16 = v_old["eps_excluded"]["2016"]
WHY_HOLD = ("It is a public utility holding company that owns, directly or indirectly, all of the outstanding common stock of its "
            "public utility subsidiaries and varying percentages of other subsidiaries.")
WHY_SEASON = {2017: "The sale of electric power is generally a seasonal business.",
              2018: "The consumption of electric power is generally seasonal.", 2019: "The consumption of electric power is generally seasonal.",
              2020: "The consumption of electric power is generally seasonal."}
LISTING = {2017: "AEP common stock is traded principally on the New York Stock Exchange.",
           2018: "AEP common stock is principally traded using the trading symbol “AEP” on the New York Stock Exchange.",
           2019: "AEP common stock is principally traded using the trading symbol “AEP” on the New York Stock Exchange.",
           2020: "AEP common stock is principally traded using the trading symbol “AEP” on the NASDAQ Stock Market."}
MINE = {2017: "SWEPCo also owns and operates a lignite coal mining operation.", 2018: "SWEPCo also owns and operates a lignite coal mining operation.",
        2019: "SWEPCo also owns and operates a lignite coal mining operation.", 2020: "SWEPCo also owns and operates a lignite coal-mining operation."}
CO2_STD = ("CO2 standards could require significant increases in capital expenditures and operating costs and could impact the dates for "
           "retirement of AEP’s coal-fired units.")
CO2 = {2017: CO2_STD, 2018: CO2_STD, 2019: CO2_STD,
       2020: ("Costs of compliance with the environmental regulation of CO2 emissions, if any, could reduce future net income and negatively "
              "impact financial condition and/or could cause AEP to retire generating capacity prior to the end of its estimated useful life.")}
CO2_HEAD = ("Regulation of CO2 emissions could materially increase costs to AEP and its customers or cause some electric generating units to "
            "be uneconomical to operate or maintain.")
CLOUD_ASU = "Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service Contract"
SEGS = ["Vertically Integrated Utilities", "Transmission and Distribution Utilities", "AEP Transmission Holdco", "Generation & Marketing"]


def business(fy, k):
    """The vintage's business line in its own 10-K's segment names (each asserted in the 10-K)."""
    t = text(k)[0]
    for s_ in SEGS:
        assert s_ in t, (fy, s_)
    return ("an electric utility holding company: rate-regulated utilities (the Vertically Integrated Utilities and Transmission and "
            "Distribution Utilities segments: AEP Ohio, AEP Texas, Appalachian Power, Indiana Michigan Power, Kentucky Power, Public "
            "Service Company of Oklahoma, Southwestern Electric Power), the transmission-only companies (AEP Transmission Holdco) and "
            "competitive generation and marketing (Generation & Marketing)")


def theme_reads(fy, k, p):
    """Each live theme's reading on the vintage's own words (OFFSHORE, CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION as in 2014-2017;
    EV from 2020-01-01 and CRYPTO from 2020-10-21, read on every vintage of the range), every word asserted."""
    t = (text(k)[0] + " " + (text(p)[0] if p != k else "")).lower()
    for w in ("e-commerce", "ecommerce", "streaming", "offshore", "electric vehicle", "crypto", "blockchain", "bitcoin", "digital currenc"):
        assert w not in t, (fy, w)
    cloud = t.count("cloud")
    if cloud:            # the only cloud words: ASU 2018-15 on implementation costs in a cloud computing arrangement (asserted)
        quote(p, CLOUD_ASU)
        for m in re.finditer("cloud", t):
            ctx = t[max(0, m.start() - 700): m.end() + 700]
            assert "asu 2018-15" in ctx or "hosting arrangement" in ctx, (fy, "a cloud word outside ASU 2018-15", ctx[600:900])
    return {"OFFSHORE": "out of scope: its scope is IT services; no AEP 10-K or annual report contains the word offshore",
            "CLOUD": ("out of scope: its scope is on-premise IT; " + (f"the FY{fy} annual report names the cloud only in an accounting "
                      f"standard, ASU 2018-15 ('{CLOUD_ASU}'; text only)" if cloud else f"no FY{fy} 10-K or annual report contains the word cloud")),
            "ECOMMERCE": f"out of scope: its scope is physical retail; no FY{fy} 10-K or annual report contains e-commerce",
            "STREAMING": f"out of scope: its scope is linear TV; no FY{fy} 10-K or annual report contains streaming",
            "ENERGY_TRANSITION": ("in scope: its scope names coal reserves, and the 10-K says SWEPCo owns and operates a lignite "
                                  "mine; with its CO2 risk factor, company-acknowledged, no market read (the SO encoding)"),
            "EV": (f"out of scope: its scope is ICE powertrains, auto parts suppliers and fuel retail, none of them AEP's business; no FY{fy} "
                   "10-K or annual report contains the words electric vehicle"),
            "CRYPTO": (f"out of scope: its scope is payments networks, banks, exchanges and remittance; no FY{fy} 10-K or annual report "
                       "contains crypto, blockchain, bitcoin or digital currency")}


def vintage(fy, ong, carried):
    """One 10-K vintage: the parent's five-year selected data (FY2017-FY2019) or its statement of income's three years (FY2020, no
    Item 6), its statements of income and cash flows, and Item 1's words. `ong` maps each year to (its EPS, the source id, the row);
    the history keeps the ten fiscal years to the latest one, years a vintage no longer prints carried from the latest earlier one."""
    p, k = EXH[fy], K10[fy]
    sid = KSID[fy]
    ks = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF INCOME")
    L = text(p)[1]
    if fy <= 2019:
        k0 = aep_anchor(p, r"^SELECTED CONSOLIDATED FINANCIAL DATA")
        rev, rrev, _ = row(p, "Total Revenues", start=k0)
        oi5, roi5, _ = row(p, r"Operating Income( \([a-z]\))?", start=k0)
        cont, rcont, _ = row(p, r"From Continuing Operations", start=k0, after=r"^Basic Earnings")
        sh, rsh, _ = row(p, r"Weighted Average Number of Basic Shares Outstanding \(in millions\)", start=k0)
        dps, rdps, _ = row(p, r"Cash Dividends (Paid|Declared) per AEP Common Share", start=k0)
        assert len(rev) == len(oi5) == len(cont) == len(sh) == len(dps) == 5
        dlab = re.match(r"Cash Dividends (Paid|Declared)", rdps).group(1).lower()
        dnote = f"the FY{fy % 100:02d} 10-K's selected data"
    else:
        assert "selected financial data previously required by item 301 of regulation s-k has been omitted" in text(k)[0].lower()
        rev, rrev, _ = row(p, "TOTAL REVENUES", start=ks)
        oi5, roi5, _ = row(p, OILAB, start=ks)
        cont, rcont, _ = row(p, r"TOTAL BASIC EARNINGS PER SHARE ATTRIBUTABLE TO AEP COMMON SHAREHOLDERS", start=ks)
        shu, rsh, _ = row(p, r"WEIGHTED AVERAGE NUMBER OF BASIC AEP COMMON SHARES OUTSTANDING", start=ks)
        kx = next(i for i in range(ks, len(L)) if L[i].startswith("CONSOLIDATED STATEMENTS OF COMPREHENSIVE"))
        assert "DISCONTINUED" not in "\n".join(L[ks:kx]).upper(), "no discontinued operations: total basic EPS is from continuing operations"
        sh = [round(x / 1e6, 1) for x in shu]
        rdps = next(l for l in L if l.startswith("(a) Cash dividends declared per AEP common share were $"))
        CHECK.setdefault(p, []).append(rdps)
        mm = re.search(r"were \$(\d\.\d\d), \$(\d\.\d\d) and \$(\d\.\d\d) for the years ended December 31, (\d{4}), (\d{4}) and (\d{4})", rdps)
        assert [int(mm.group(i)) for i in (4, 5, 6)] == [fy, fy - 1, fy - 2]
        dps = [float(mm.group(i)) for i in (1, 2, 3)]
        dlab, dnote = "declared", f"the FY{fy % 100:02d} 10-K's statement of changes in equity"
        assert len(rev) == len(oi5) == len(cont) == len(sh) == 3
    kt = next(i for i in range(ks, len(L)) if L[i].startswith("TOTAL REVENUES"))
    kr = next(i for i in range(ks, kt) if L[i].strip() == "REVENUES")
    lines_ = []
    for i in range(kr + 1, kt):
        vv, rl, _ = row(p, re.escape(cells_of(L[i])[0]), start=i, stop=i + 1)
        lines_.append((cells_of(L[i])[0], vv, rl))
    trev, rtrev, _ = row(p, "TOTAL REVENUES", start=ks)
    assert abs(sum(v[0] for _, v, _ in lines_) - trev[0]) < 0.2, (fy, "the revenue lines sum to the total")
    oi3, _, _ = row(p, OILAB, start=ks)
    pti, rpti, _ = row(p, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAX EXPENSE( \((CREDIT|BENEFIT)\))? AND EQUITY EARNINGS", start=ks)
    tax, rtax, _ = row(p, r"Income Tax Expense( \((Credit|Benefit)\))?", start=ks)
    kc = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Flows from Operating Activities", start=kc)
    capex, rcapex, _ = row(p, "Construction Expenditures", start=kc)
    divp, rdivp, _ = row(p, "Dividends Paid on Common Stock", start=kc)
    assert trev[0] == rev[0] and oi3[0] == oi5[0], (fy, "the statement's revenue and operating income equal the selected data's")
    for s_ in (WHY_HOLD, WHY_SEASON[fy], MINE[fy], CO2[fy], CO2_HEAD):
        quote(k, s_)
    quote(p if fy <= 2019 and LISTING[fy] in text(p)[0] else k, LISTING[fy])
    for t_ in {text(k)[0], text(p)[0]}:
        assert "cyclical" not in t_.lower(), (fy, "a 10-K that says cyclical")
    reads = theme_reads(fy, k, p)
    n = len(rev)
    yrs = list(range(fy, fy - n, -1))
    gaap, revs, shs, rsrc = (dict(carried[x]) for x in ("eps_gaap", "revenue", "shares", "revenue_sources"))
    for i, y in enumerate(yrs):
        gaap[str(y)] = cont[i]
        revs[str(y)] = round(rev[i] / 1000, 4)
        shs[str(y)] = sh[i]
        rsrc[str(y)] = sid
        if y >= 2014 and y != 2016:      # GAAP basic EPS from continuing operations from 2014 (the vintage's own); FY2016 excluded
            ong[y] = (cont[i], sid, rcont)
    excluded = {"2016": EXCL16} if fy - 10 < 2016 else {}
    keep = [str(y) for y in sorted(set(ong) | {int(x) for x in excluded}) if y > fy - 10]
    keep_n = [y for y in keep if y not in excluded]
    eps_n = {y: ong[int(y)][0] for y in keep_n}
    eps_s = {y: ong[int(y)][1] for y in keep_n}
    for y in keep:
        assert y in gaap and y in revs and y in shs, (fy, y, "a year with no carried figure")
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({s_ for s_ in list(eps_s.values()) + [rsrc[y] for y in keep] if s_ != sid},
                                   key=lambda x: int(x[2:])),
         "company": "American Electric Power Company, Inc.", "exchange": "NASDAQ" if fy >= 2020 else "NYSE", "symbol": "AEP",
         "business_line": business(fy, k),
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s,
         "eps_first_excluded": {},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rsrc[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: rsrc[y] for y in keep},
         "shares_note": v_old["shares_note"] + ("; the FY2020 10-K's statement of income for 2018-2020, in shares, divided by a million"
                                                if fy >= 2020 else ""),
         "normalization": ("the company's operating EPS to 2013 (GAAP earnings excluding the special items each Q4 release lists, every "
                           "one a one-off; each year from the latest release that prints it, the ACN rule); GAAP basic EPS from continuing "
                           "operations from 2014, as the operating measure from the Q1 2014 release also removes the mark-to-market impact "
                           "of commodity hedging activities, a recurring item (a seam); FY2017-FY" + str(fy) + " each pass both one-off "
                           "tests on its Q4 release's listed special items; the ten fiscal years to the latest one"
                           + ("; the FY2020 10-K omits Item 6, so 2018-2020 from its statement of income and the earlier years "
                              "carried from the FY2019 vintage" if fy >= 2020 else "")),
         "pe_window_start": v_old["pe_window_start"],
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${oi5[0]:,.1f}M / total revenues ${rev[0]:,.1f}M ("
                                    + ("selected data)" if fy <= 2019 else "the statement of income)")),
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income tax expense and equity earnings ${pti[0]:,.1f}M / revenues "
                               f"${trev[0]:,.1f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${tax[0]:,.1f}M / pre-tax income ${pti[0]:,.1f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows from operating activities ${ocf[0]:,.1f}M less construction expenditures ${-capex[0]:,.1f}M "
                      "(the utilities' generation, transmission and distribution build-out)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.1f}M in {fy} (${dps[0]:.2f} a share {dlab}); no "
                              "repurchase program in the statement of cash flows"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share {dlab} in {fy} ({dnote})",
         "groups": [[nm, round(vv[0] / 1000, 3), round((vv[0] / vv[1] - 1) * 100, 1)] for nm, vv, _ in lines_],
         "groups_basis": f"FY{fy % 100:02d} revenues by line (the statement of income's revenue lines)",
         "margin_signal_name": "EPS growth (GAAP)",
         "kind": "DURABLE",
         "kind_text": v_old["kind_text"],
         "why": (f"'{WHY_HOLD}' '{WHY_SEASON[fy]}' (the FY{fy} 10-K's own words; no AEP 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "theme_reads": reads, "reserves_quote": MINE[fy], "transition_quote": CO2[fy],
         "rows": [rrev, roi5, rcont, rsh, rdps, rtrev, rpti, rtax, rocf, rcapex, rdivp] + [r for _, _, r in lines_]}
    if excluded:
        v["eps_excluded"] = excluded
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rsrc}


ONG = {int(y): (e, v_old["eps_sources"][y], None) for y, e in v_old["eps_normalized"].items()}
V = []
carry = {"eps_gaap": dict(v_old["eps_gaap"]), "revenue": dict(v_old["revenue_usd_b"]), "shares": dict(v_old["diluted_shares_m"]),
         "revenue_sources": dict(v_old["revenue_sources"])}
for fy in (2017, 2018, 2019, 2020):
    v, carry = vintage(fy, ONG, carry)
    assert all(SOURCES.get(x, old["sources"].get(x))["published"] <= v["published"] for x in v["sources"]), (fy, "a vintage cites a later source")
    V.append(v)
for v_ in V:
    for d_ in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources"):
        v_[d_] = dict(sorted(v_[d_].items()))
# each Q4 print's year (Q4 2017, Q4 2018) equals the 10-K's GAAP figure (asserted)
for p in PRINTS:
    if "fy_actual" in p:
        v_ = [x for x in V if x["fy_label"] == p["fy_actual"]["fy_label"]][0]
        assert v_["eps_normalized"][str(p["fy"])] == p["fy_actual"]["eps_normalized"], (p["quarter"], "the release's year and the 10-K's")

# ── EPS guides: the operating EPS ranges (the company gives no GAAP equivalent; its 'estimated earnings per share on a GAAP basis'
# reflect only the special items recorded to date, not a GAAP forecast of the year): every one display only ──────────────────────
G = []
UNUSED = ("display only: the operating measure also removes the mark-to-market impact of commodity hedging activities, a recurring item, "
          "and AEP gives no GAAP forecast of the year")
HEAD17 = "Company reaffirms 2018 GAAP and operating earnings guidance range of $3.75 to $3.95 per share"
RG = {(2017, 4): (2018, [3.75, 3.95], "Management reaffirms its 2018 operating earnings guidance range of $3.75 to $3.95 per share."),
      (2018, 1): (2018, [3.75, 3.95], "Management reaffirmed its 2018 operating earnings guidance range of $3.75 to $3.95 per share."),
      (2018, 2): (2018, [3.75, 3.95], "Management reaffirmed its 2018 operating earnings guidance range of $3.75 to $3.95 per share."),
      (2018, 3): (2018, [3.88, 3.98], "Management increased and narrowed its 2018 operating earnings guidance range to $3.88 to $3.98 per "
                                      "share from $3.75 to $3.95 per share."),
      (2018, 4): (2019, [4.00, 4.20], "Management reaffirms its 2019 operating earnings guidance range of $4.00 to $4.20 per share."),
      (2019, 1): (2019, [4.00, 4.20], "AEP management reaffirmed its 2019 operating earnings guidance range of $4.00 to $4.20 per share."),
      (2019, 2): (2019, [4.00, 4.20], "AEP management reaffirmed its 2019 operating earnings guidance range of $4.00 to $4.20 per share."),
      (2019, 3): (2019, [4.14, 4.24], "AEP management increased and narrowed its 2019 operating earnings guidance range to $4.14 to $4.24 "
                                      "per share from $4.00 to $4.20 per share."),
      (2019, 4): (2020, [4.25, 4.45], "Management reaffirms its 2020 operating earnings guidance range of $4.25 to $4.45 per share."),
      (2020, 1): (2020, [4.25, 4.45], "AEP management reaffirmed its 2020 operating earnings guidance range of $4.25 to $4.45 per share."),
      (2020, 2): (2020, [4.25, 4.45], "AEP management reaffirmed its 2020 operating earnings guidance range to $4.25 to $4.45 per share."),
      (2020, 3): (2020, [4.25, 4.45], "AEP management reaffirmed its 2020 operating earnings guidance range of $4.25 to $4.45 per share."),
      (2020, 4): (2021, [4.55, 4.75], "AEP management raised its 2021 operating earnings guidance range to $4.55 to $4.75 per share."),
      (2021, 1): (2021, [4.55, 4.75], "AEP management reaffirmed its 2021 operating earnings guidance range of $4.55 to $4.75 per share."),
      (2021, 2): (2021, [4.55, 4.75], "AEP management reaffirmed its 2021 operating earnings guidance range of $4.55 to $4.75 per share."),
      (2021, 3): (2021, [4.65, 4.75], "AEP management narrowed its 2021 operating earnings guidance range to $4.65 to $4.75 per share.")}
GQ = {(2018, 1): ("first quarter", "$3.71 to $3.91 per share"), (2018, 2): ("second quarter", "$3.78 to $3.98 per share"),
      (2018, 3): ("third quarter", "$3.82 to $3.92 per share"), (2019, 1): ("first quarter", "$3.97 to $4.17 per share"),
      (2019, 2): ("second quarter", "$3.91 to $4.11"), (2019, 3): ("third quarter", "$4.07 to $4.17"),
      (2020, 1): ("first quarter", "$4.23 to $4.43 per share"), (2020, 2): ("second quarter", "$4.20 to $4.40 per share"),
      (2020, 3): ("third quarter", "$4.25 to $4.45 per share"), (2021, 1): ("first quarter", "$4.56 to $4.76 per share"),
      (2021, 2): ("second quarter", "$4.53 to $4.73 per share"), (2021, 3): ("third quarter", "$4.79 to $4.89 per share")}
for acc, fy, q, *_ in REL:
    gfy, rng, q_ = RG[(fy, q)]
    assert f"${rng[0]:.2f} to ${rng[1]:.2f}" in q_
    u = UNUSED
    if (fy, q) == (2017, 4):
        u = (UNUSED + f"; the release's headline reads '{quote(RELD[(fy, q)]['p'], HEAD17)}', but its guidance section reaffirms the "
             "operating range and gives no GAAP equivalent")
    g = {"fy": gfy, "published": SOURCES[RSID[acc]]["published"], "source": RSID[acc], "doc": f"Q{q} {fy} release", "eps_guide": rng,
         "quote": quote(RELD[(fy, q)]["p"], q_), "measure": "operating", "unused": u}
    if (fy, q) in GQ:
        w, fig = GQ[(fy, q)]
        g["gaap_quote"] = quote(RELD[(fy, q)]["p"], f"Reflecting special items recorded through the {w}, the estimated earnings per share "
                                                    f"on a GAAP basis would be {fig}" + ("." if fig.endswith("share") or fig.endswith("17")
                                                                                         or fig.endswith("11") else ""))
    G.append(g)
for (fy, q), r_ in RELD.items():
    assert re.search(r"AEP is not able to provide a corresponding GAAP equivalent for earnings guidance\.", text(r_["p"])[0]), (fy, q)

# ── the listing: NYSE to 2020-09-30, The NASDAQ Stock Market from the opening of trading on 2020-10-01 ──────────────────────────────
pl = path(LIST8K, "8-K__*.rows.txt")
LQ = quote(pl, "intends to transfer the listing of its Common Stock and its Corporate Units to The NASDAQ Stock Market LLC (NASDAQ) "
               "effective as of the opening of trading on October 1, 2020.")
LISTINGS = [{"symbol": "AEP", "exchange": "NASDAQ", "published": SOURCES[LSID]["published"], "effective": "2020-10-01", "source": LSID,
             "note": f"the 8-K of {SOURCES[LSID]['published']} (Item 3.01): AEP {LQ}"}]

f["sources"] = {**old["sources"], **SOURCES}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PRINTS
f["eps_guides"] = old["eps_guides"] + sorted(G, key=lambda g: (g["published"], int(g["source"][2:]), g["fy"]))
f["dividends"] = old["dividends"] + DIV
f["listings"] = old["listings"] + LISTINGS
f["one_off_tests"] = {**old.get("one_off_tests", {}), **ONE_OFF}
f["_doc"] = old["_doc"].replace("gen_aep_1417.py (2014-2017)", "gen_aep_1417.py (2014-2017) and gen_aep_1821.py (2018-2021)")
assert f["_doc"] != old["_doc"]
for k in ("guides", "events", "company_names", "rule_t", "price_basis", "splits", "distributions", "eps_guide_basis",
          "eps_guide_withdrawals", "eps_guide_words"):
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
ck = A.checklist or os.path.join(SP, "checklist_aep_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["util_pct"], p["kwh_pct"], p["eps_q"], p["eps_q_prior"], p["stmt"]["published"],
          p["stmt"]["sales_pct"], p["stmt"]["opm_bp"], p.get("fy_actual", {}).get("eps_normalized"))
for d in DIV:
    print("div", d["published"], d["quarterly"])
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded", {}).keys())
for g in G:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"], "unused" if "unused" in g else "FIELD")
for y, t in ONE_OFF.items():
    print(t)
print(f"wrote {out}: {len(SOURCES)} new sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
