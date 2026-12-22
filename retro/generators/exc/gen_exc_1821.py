#!/usr/bin/env python3
"""Extend retro/facts/EXC.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_exc.py, gen_exc_1013.py and gen_exc_1417.py: only Exelon's consolidated figures and per-share data
are read from the combined filings (Item 6's first table, headed "Exelon", and the statements headed "Exelon Corporation and Subsidiary
Companies", each asserted); each raw figure is read from its own labelled row (the row text is kept in the fact and written to the
verbatim checklist); every rate, margin and change is computed, never typed; every quoted sentence is asserted present in its own filing
word for word. Each column and row is located from its own header, never by position: the consolidating statements' header moves above
the period line from the Q3 2019 release (and its last column is headed "Exelon" from the Q4 2020 release), the Generation statistics
table gives the quarter and the year-ago quarter in two or four columns from the Q3 2019 release, and ComEd's and PECO's retail
deliveries row is labelled "Total rate-regulated electric revenues" (its first two cells GWh) from the Q4 2019 release, each total
checked against the sum of its four customer-class rows. From the Q4 2019 release the consolidated reconciliation prints no per-share
effect of each adjustment, so the year's listed items are read from the reconciliation by business unit ('<year> GAAP Net Income' to
'<year> Adjusted (non-GAAP) Operating Earnings', the per-share column). The FY2020 10-K has no Item 6, so its years are its statement
of operations' three, ComEd's and PECO's revenues their own statements'. Only filings accepted on or before 2021-12-31 are read. The
downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1109357 <dir>
    python3 retro/tools/edgar.py fetch 1109357 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/exc/gen_exc_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/EXC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_exc_1821.json

--facts-in is the 2008-2017 sheet gen_exc_1417.py writes (default: retro/facts/EXC.json, which must then hold 2008-2017 only). What the
batch reads and decides is in retro/README.md, "EXC 2018-2021". Later ranges append the same way (a gen_exc_2226.py reading this
sheet), keeping every source id and fact written here.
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
CIK = 1109357
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EXC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "EXC.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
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


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\)(,\s?\([a-z]\))*)+$")


def cells_of(line):
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None, lead=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after `start` and the first
    line matching `anchor` (then `after`), whose other cells are numbers (footnote markers dropped); returns (numbers, the row's text,
    its line index). With `lead`, only the first `lead` cells after the label must be numbers and only they are returned. The row goes
    to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, stop if stop is not None else len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if lead:
            rest = rest[:lead] if len(rest) >= lead else []
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def line_at(p, regex, start=0):
    lines = text(p)[1]
    return next(k for k in range(start, len(lines)) if re.search(regex, lines[k]))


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


NEW_SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in old["sources"], sid
    NEW_SOURCES[sid] = {"published": day, "filed": when, "title": title,
                        "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                        "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the 10-Ks ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {2017: ("EX69", "0001628280-18-001324"), 2018: ("EX70", "0001628280-19-001107"), 2019: ("EX71", "0001109357-20-000053"),
     2020: ("EX72", "0001109357-21-000022")}
for fy, (sid, acc) in K.items():
    src(sid, acc, f"Exelon Corporation FY{fy} 10-K", f"history vintage FY{fy}; the 'why'; the live themes' words")
DK = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in K.items()}

# ── the earnings releases (the prints) ──────────────────────────────────────────────────────────────────────────────────────────
REL = [("EX73", "0001628280-18-001163", "Q4 2017", 2017, 4, "Feb 7", "Q1 print (late April or early May)"),
       ("EX74", "0001628280-18-005612", "Q1 2018", 2018, 1, "May 2", "Q2 print (late July or early August)"),
       ("EX75", "0001628280-18-010253", "Q2 2018", 2018, 2, "Aug 2", "Q3 print (late October or early November)"),
       ("EX76", "0001628280-18-013229", "Q3 2018", 2018, 3, "Nov 1", "Q4 print (late January or February)"),
       ("EX77", "0001628280-19-001096", "Q4 2018", 2018, 4, "Feb 8", "Q1 print (late April or early May)"),
       ("EX78", "0001628280-19-005619", "Q1 2019", 2019, 1, "May 2", "Q2 print (late July or early August)"),
       ("EX79", "0001628280-19-009683", "Q2 2019", 2019, 2, "Aug 1", "Q3 print (late October or early November)"),
       ("EX80", "0001109357-19-000110", "Q3 2019", 2019, 3, "Oct 31", "Q4 print (late January or February)"),
       ("EX81", "0001109357-20-000050", "Q4 2019", 2019, 4, "Feb 11", "Q1 print (late April or early May)"),
       ("EX82", "0001109357-20-000106", "Q1 2020", 2020, 1, "May 8", "Q2 print (late July or early August)"),
       ("EX83", "0001109357-20-000161", "Q2 2020", 2020, 2, "Aug 4", "Q3 print (late October or early November)"),
       ("EX84", "0001109357-20-000204", "Q3 2020", 2020, 3, "Nov 3", "Q4 print (late January or February)"),
       ("EX85", "0001109357-21-000018", "Q4 2020", 2020, 4, "Feb 24", "Q1 print (late April or early May)"),
       ("EX86", "0001109357-21-000047", "Q1 2021", 2021, 1, "May 5", "Q2 print (late July or early August)"),
       ("EX87", "0001109357-21-000077", "Q2 2021", 2021, 2, "Aug 4", "Q3 print (late October or early November)"),
       ("EX88", "0001109357-21-000104", "Q3 2021", 2021, 3, "Nov 3", "Q4 print (late January or February)")]
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Exelon {qtr} earnings (8-K exhibit 99.1)", f"the {qtr} print" + (" and its full year" if qn == 4 else ""))
src("EX89", "0001628280-19-011701", "Exelon 8-K of 2019-09-13 (Item 3.01: the transfer of the listing to Nasdaq)",
    "the listing: Nasdaq from 2019-09-25, the symbol unchanged")
src("EX90", "0001109357-21-000017", "Exelon 8-K of 2021-02-24 (Item 8.01: the planned separation of Generation)",
    "a separation announced and not completed by any built date: text only (the pending-deal rule)")
MON_RE = r"(March 31|June 30|September 30|December 31)"
HDR_RE = re.compile(r"^(Generation|ComEd) \| (ComEd|PECO) \|")


def consolidating(p, period, fy):
    """Operating revenues and operating income, Exelon consolidated: the consolidating statement's last column ('Exelon
    Consolidated', or 'Consolidated' under an 'Exelon' line, or 'Exelon' from the Q4 2020 release). The column header follows the
    period line to the Q2 2019 release and precedes the first period block from the Q3 2019 release (the year-ago block takes the
    nearest header above it)."""
    k = line_at(p, rf"^{period} Months Ended {MON_RE}, {fy}( \([a-z]\))?$")
    lines = text(p)[1]
    after = [k + j for j in (1, 2) if HDR_RE.match(lines[k + j])]
    hk = after[0] if after else next(j for j in range(k - 1, k - 40, -1) if HDR_RE.match(lines[j]))
    hdr = cells_of(lines[hk])
    assert (re.fullmatch(r"Exelon ?(Consolidated)?( \([a-z]\))?", hdr[-1]) or (hdr[-1] == "Consolidated" and lines[hk - 1].strip() == "Exelon")), \
        (p, hdr)
    n = len(hdr)
    rv, rr, _ = row(p, r"(Total )?[Oo]perating revenues", start=k, stop=k + 25, n=n)
    oi, ro, _ = row(p, r"Operating (income( \(loss\))?|\(loss\) income)", start=k, stop=k + 25, n=n)
    return rv[-1], oi[-1], [lines[k], lines[hk], rr, ro]


GAAP_HDR = re.compile(r"GAAP ?\([a-z]\)( \([a-z]\))? \| Non-GAAP ?Adjustments \| GAAP ?\([a-z]\)( \([a-z]\))? \| Non-GAAP ?Adjustments")


def recon(p, period, fy):
    """GAAP diluted EPS and the diluted share counts (current, year-ago) from the GAAP consolidated statement of operations with its
    adjusted (non-GAAP) reconciling adjustments (two columns per period: GAAP and the adjustments, as from the Q2 2017 release)."""
    k = line_at(p, rf"^{period} Months Ended ?{MON_RE}, ?{fy}( \([a-z]\))? \| {period} Months Ended ?{MON_RE}, ?{fy - 1}( \([a-z]\))?$")
    lines = text(p)[1]
    assert GAAP_HDR.fullmatch(lines[k + 1]), (p, lines[k + 1])
    g, re_, _ = row(p, "Diluted", start=k, stop=k + 50, n=2)
    s2, rs, _ = row(p, "Diluted", start=line_at(p, r"^Average common shares outstanding", k), stop=k + 60, n=2)
    return g, s2, [lines[k], lines[k + 1], re_, rs], k


def seg_recon(p, period, fy, gaap):
    """The reconciliation by business unit for the period ('<period> Months Ended <Mon dd>, <fy> and <fy-1>'): for each year, the
    per-share column's GAAP net income, the listed adjustments ({label: value}) and the adjusted (non-GAAP) operating earnings, each
    year's GAAP figure asserted equal to the consolidated statement's."""
    k = line_at(p, rf"^{period} Months Ended {MON_RE}, {fy} and {fy - 1}$")
    lines = text(p)[1]
    h = next(j for j in range(k + 1, k + 5) if re.match(r"^ExelonEarnings ?per ?Diluted ?Share \|", lines[j]))
    end = next((j for j in range(h + 1, len(lines)) if re.match(r"^(Three|Six|Nine|Twelve) Months Ended .*\d{4} and \d{4}$", lines[j])),
               len(lines))
    out = {}
    for y, gv in ((fy - 1, gaap[1]), (fy, gaap[0])):
        g0, rg, kg = row(p, rf"{y} GAAP Net Income( \(Loss\))?( \([a-z]\))?", start=h, stop=end, lead=1)
        a0, ra, ka = row(p, rf"{y} Adjusted \(non-GAAP\) Operating Earnings( \(Loss\))?( \([a-z]\))?", start=h, stop=end, lead=1)
        assert abs(g0[0] - gv) < 0.005, (p, y, g0, gv)
        # to the Q3 2019 release the current year runs from adjusted operating earnings to GAAP (each line signed as GAAP less
        # adjusted): read either order, each line as an add-back (a charge positive)
        sign = 1 if kg < ka else -1
        adj = {}
        for j in range(min(kg, ka) + 1, max(kg, ka)):
            c = cells_of(lines[j])
            if c[0].startswith("Year Over Year"):
                break
            if len(c) < 2 or not NUMCELL.match(c[1]):
                continue
            lab = re.sub(r"\s*\((net of tax(es)?|entire amount)[^)]*\)\s*(\(\d+\))?\s*$", "", c[0]).strip()
            lab = re.sub(r"\s*\(\d+\)$", "", lab)
            adj[lab] = [sign * num(c[1]) + 0.0]
            CHECK.setdefault(p, []).append(lines[j])
        assert abs(sum(v[0] for v in adj.values()) - (a0[0] - g0[0])) < 0.025, (p, y, adj, g0, a0)
        out[y] = (g0[0], adj, a0[0], [rg, ra])
    return out


def adj_lines(p, start, ncols):
    """The 'Effect of adjustments on earnings per average diluted common share' lines from line `start` (to the Q4 2018 release):
    {label: [values]}, the total."""
    lines = text(p)[1]
    k = line_at(p, r"^Effect of adjustments on earnings per average diluted common share", start)
    out = {}
    for j in range(k + 1, k + 30):
        c = cells_of(lines[j])
        if c[0].startswith("Total adjustments"):
            CHECK.setdefault(p, []).append(lines[j])
            return out, [num(x) for x in c[1:]]
        lab = re.sub(r"\s*\([a-z]\)$", "", c[0])
        vals = [num(x) for x in c[1:]]
        assert len(vals) == ncols, (lines[j], ncols)
        out[lab] = vals
        CHECK.setdefault(p, []).append(lines[j])
    raise AssertionError("no total")


# the one-off tests on each Q4 release's twelve-month adjustment lines (the 2008, 2012 and 2014 readings): the marks (economic hedging,
# the trust funds' unrealized results), the purchase accounting's amortization of acquired commodity contract intangibles and the
# non-controlling interests' share of the excluded items (by the releases' footnotes chiefly the CENG units' share of the trust funds'
# unrealized results) are recurring, so they are left out; every other line is summed (each line's label read as the release gives it)
RECURRING = (r"(?i)mark-to-market impact of economic hedging", r"(?i)unrealized", r"(?i)amortization of commodity contract intangibles",
             r"(?i)amortization of the fair value of certain debt", r"(?i)(CENG )?non ?-?controlling interest")


def one_off(adj, col, gaap, adjusted, total, recurring=RECURRING, tol=0.011):
    """(net listed one-offs per share as charges positive, the year's EPS without them): the releases sign the lines as add-backs (a
    charge positive: the total is adjusted less GAAP)."""
    assert abs((adjusted - gaap) - total) < tol, (gaap, adjusted, total)
    net = round(sum(v[col] for lab, v in adj.items() if not any(re.match(r_, lab) for r_ in recurring)), 2)
    return net, round(gaap + net, 2)


NUC_FOOT = re.compile(r"^\([a-z]\)( \| )?Includes the proportionate share of output where Generation has an undivided ownership interest in "
                      r"jointly-owned generating plants( and includes the total output of plants that are fully consolidated \(e\.g\. "
                      r"CENG\)\.|\. Includes the total output for fully owned plants and the total output for CENG prior to the acquisition "
                      r"of EDF’s interest on August 6, 2021 as CENG was fully consolidated\.)")
MON3 = {4: "December 31", 3: "September 30", 2: "June 30", 1: "March 31"}
CLASS_ROWS = (r"Residential", r"Small [Cc]ommercial & [Ii]ndustrial", r"Large [Cc]ommercial & [Ii]ndustrial",
              r"Public [Aa]uthorities & [Ee]lectric [Rr]ailroads")


def retail(p, start, who):
    """A utility's total retail electric deliveries (GWh) for the quarter and the year-ago quarter: the 'Total Retail' row (ComEd),
    'Total Electric Retail' (PECO) or, from the Q4 2019 release, 'Total rate-regulated electric revenues' (its first two cells are the
    deliveries in GWh), each checked against the sum of its four customer-class rows."""
    lines = text(p)[1]
    assert lines[start + 1].startswith("Three Months Ended"), (p, who, "the first table is the quarter's")
    if lines[start + 2] == "Revenue (in millions)":
        # (the Q4 2018 to Q3 2019 releases) ComEd's statistics give revenue only, no deliveries: not reported
        assert who == "ComEd", (p, who)
        CHECK.setdefault(p, []).append(lines[start + 2])
        return None, lines[start + 2]
    tot, rt, kt = row(p, r"Total (Electric )?Retail|Total rate-regulated electric revenues ?(\([a-z]\))?", start=start, stop=start + 40,
                      lead=2)
    parts = [row(p, lab, start=start, stop=kt, lead=2)[0] for lab in CLASS_ROWS]
    for i in (0, 1):
        assert abs(sum(x[i] for x in parts) - tot[i]) <= 2, (p, who, parts, tot)
    return tot, rt


PRINTS, TESTS, ADJ12 = [], {}, {}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    L = text(p)[1]
    r0, o0, rows0 = consolidating(p, "Three", fy)
    r1, o1, rows1 = consolidating(p, "Three", fy - 1)
    g, s, rowse, kr = recon(p, "Three", fy)
    sq = seg_recon(p, "Three", fy, g)
    e = [g[0], round(sq[fy][2] - g[0], 2), sq[fy][2], g[1], round(sq[fy - 1][2] - g[1], 2), sq[fy - 1][2]]
    rowse += sq[fy][3] + sq[fy - 1][3]
    ks = line_at(p, r"^(Exelon )?Generation Statistics$")
    hk = next(j for j in range(ks + 1, ks + 4) if re.search(rf"{MON3[qn]}, ?{fy}", L[j]) and re.search(rf"{MON3[qn]}, ?{fy - 1}", L[j]))
    hq = L[hk]
    dates = [re.sub(r"\s*\([a-z]\)$", "", c).replace(".", "") for c in cells_of(hq)]
    iq = next(i for i, c in enumerate(dates) if re.fullmatch(rf"{MON3[qn][:3]}[a-z]* \d+, ?{fy}", c))
    iy = next(i for i, c in enumerate(dates) if re.fullmatch(rf"{MON3[qn][:3]}[a-z]* \d+, ?{fy - 1}", c))
    assert iq == 0 and iy in (1, 4), (qtr, dates)
    nv, rn, kn = row(p, r"Total Nuclear Generation", start=hk, stop=hk + 14, n=len(dates))
    foot = [NUC_FOOT.match(l).group(0) for l in L[ks:ks + 80] if NUC_FOOT.match(l)][:1]
    assert foot, (qtr, "the nuclear supply footnote")
    quote(p, foot[0])
    cs = line_at(p, r"^ComEd (Sales )?Statistics$")
    cvals, rc = retail(p, cs, "ComEd")
    ps = line_at(p, r"^PECO (Sales )?Statistics$")
    pvals, rp = retail(p, ps, "PECO")
    nr_c = cvals is None
    assert (nr_c or 60000 > cvals[0] > 15000) and 15000 > pvals[0] > 7000, (qtr, cvals, pvals, "ComEd's and PECO's electric retail GWh")
    assert nr_c == (qtr in ("Q4 2018", "Q1 2019", "Q2 2019", "Q3 2019")), (qtr, "ComEd's deliveries")
    label_rr = "rate-regulated" in rp
    if nr_c:
        cvals = [None, None]
    raw = {"rev_m": r0, "rev_prior_m": r1, "oi_m": o0, "oi_prior_m": o1, "nuc_gwh": nv[iq], "nuc_prior_gwh": nv[iy],
           "comed_gwh": cvals[0], "comed_prior_gwh": cvals[1], "peco_gwh": pvals[0], "peco_prior_gwh": pvals[1],
           "eps_q": e[0], "eps_q_prior": e[3], "eps_adj_q": e[2], "eps_adj_q_prior": e[5], "dil_sh_m": s[0]}
    dl0, dl1 = (None, None) if nr_c else (cvals[0] + pvals[0], cvals[1] + pvals[1])
    ceng_buy = "August 6, 2021" in foot[0]
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": NEW_SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": NEW_SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenue_oi": rows0 + rows1, "eps_shares": rowse, "nuclear": [hq, rn, foot[0]], "comed": rc, "peco": rp},
        "sales_b": round(r0 / 1000, 3), "sales_pct": g1(r1, r0), "opm": mg(o0, r0),
        "opm_bp": round((mg(o0, r0) - mg(o1, r1)) * 100, 1),
        "nuc_pct": g1(nv[iy], nv[iq]), "dlv_pct": None if nr_c else g1(dl1, dl0),
        "eps_q": e[0], "eps_q_prior": e[3], "eps_pct": g1(e[3], e[0]), "diluted_shares_m": s[0],
        "sales_note": (f"operating revenues ${r0:,.0f}M vs ${r1:,.0f}M, operating income ${o0:,.0f}M vs ${o1:,.0f}M (the release's "
                       "consolidating statements of operations; PHI, BGE and Generation in as published)"),
        "nuc_note": (f"Generation's nuclear supply {nv[iq]:,.0f} vs {nv[iy]:,.0f} GWh ('Total Nuclear Generation'; CENG's units at their "
                     "total output, fully consolidated" + ("; Generation acquired EDF's interest in CENG on 2021-08-06, as the "
                                                           "release's footnote states" if ceng_buy else "") + ")"),
        "dlv_note": ((f"ComEd's and PECO's total retail electric deliveries not reported: ComEd's statistics give revenue only "
                      f"('{rc}', no GWh; PECO {pvals[0]:,.0f} vs {pvals[1]:,.0f} GWh), so the signal is n/r and scores BASE; BGE's and "
                      "PHI's are not in the signal") if nr_c else
                     (f"ComEd's and PECO's total retail electric deliveries {dl0:,.0f} vs {dl1:,.0f} GWh (ComEd {cvals[0]:,.0f} vs "
                      f"{cvals[1]:,.0f}, PECO {pvals[0]:,.0f} vs {pvals[1]:,.0f}" + ("; the rows the releases label 'Total "
                                                                                      "rate-regulated electric revenues', their first two "
                                                                                      "cells the deliveries in GWh, each the sum of its "
                                                                                      "four customer classes" if label_rr else "")
                      + "; BGE's and PHI's are not in the signal)")),
        "eps_note": f"GAAP {usd(e[0])} vs {usd(e[3])} diluted (adjusted (non-GAAP) operating {usd(e[2])} vs {usd(e[5])})",
        "next_print": nxt, "source_title": NEW_SOURCES[sid]["title"]}
    if qn == 4:      # the release's full year, until the 10-K
        gy, sy, rowsy, ky = recon(p, "Twelve", fy)
        ry, oy, rowsr = consolidating(p, "Twelve", fy)
        rp_, op_, _ = consolidating(p, "Twelve", fy - 1)
        sy_ = seg_recon(p, "Twelve", fy, gy)
        try:
            adj, tot = adj_lines(p, ky, 2)
            how = "the consolidated reconciliation's per-share effects"
            net, x = one_off(adj, 0, gy[0], sy_[fy][2], tot[0])
        except StopIteration:
            adj = sy_[fy][1]
            how = "the reconciliation by business unit's per-share column"
            net, x = one_off(adj, 0, gy[0], sy_[fy][2], round(sy_[fy][2] - gy[0], 2), tol=0.025)
        ADJ12[fy] = (adj, gy, net, x, sy_[fy][2])
        listed = "; ".join(f"{lab} {v[0]:+.2f}" for lab, v in adj.items() if v[0])
        assert gy[0] > x / 2 and (net >= 0 or gy[0] < 2 * x), (fy, gy[0], x, "an unexpected verdict")
        TESTS[str(fy)] = (f"FY{fy % 100:02d} kept: GAAP ${gy[0]:.2f} against net listed one-offs of {usd(net)} a share (the {fy} items the "
                          f"{qtr} release lists, from {how}: {listed}; the recurring marks, the purchase accounting's amortization and the "
                          f"non-controlling interests' share left out), ${x:.2f} without them: neither the AAPL FY2002 test nor its "
                          "mirror is met")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": gy[0], "eps_gaap": gy[0],
                           "revenue_usd_b": round(ry / 1000, 3), "diluted_shares_m": sy[0],
                           "sales_growth": round((ry / rp_ - 1) * 100, 1),
                           "normalization_note": (f"FY{fy % 100:02d} GAAP diluted EPS ${gy[0]:.2f} (adjusted (non-GAAP) operating "
                                                  f"${sy_[fy][2]:.2f}), operating revenues ${ry:,.0f}M and {sy[0]:.0f} million diluted "
                                                  f"shares from the {qtr} release until the 10-K; " + TESTS[str(fy)]),
                           "rows": rowsy + rowsr}
    PRINTS.append(pr)
assert [p["eps_q"] for p in PRINTS if p["q"] == 4] == [1.94, 0.16, 0.79, 0.37], [p["eps_q"] for p in PRINTS if p["q"] == 4]
assert [ADJ12[y][1][0] for y in (2017, 2018, 2019, 2020)] == [3.97, 2.07, 3.01, 2.01], ADJ12
assert set(TESTS) == {"2017", "2018", "2019", "2020"}

# the alternative readings the sensitivity rebuilds (README, "EXC 2018-2021"): each year with the non-controlling interests' line and
# the annual asset retirement obligation update counted as one-offs too (the verdicts stay)
ALT = {}
for y, (_a, _g, _n, _x, _ad) in ADJ12.items():
    ALT[y] = one_off(_a, 0, _g[0], _ad, round(sum(v[0] for v in _a.values()), 2),
                     recurring=tuple(r_ for r_ in RECURRING if "controlling" not in r_), tol=0.025)
    assert _g[0] > ALT[y][1] / 2 and (ALT[y][0] >= 0 or _g[0] < 2 * ALT[y][1]), (y, ALT[y])

# ── the history vintages: FY2017-FY2020 ───────────────────────────────────────────────────────────────────────────────────────────
BUSINESS = old["history_vintages"][-1]["business_line"]
WHY = {2017: ("Exelon, incorporated in Pennsylvania in February 1999, is a utility services holding company engaged, through Generation, "
              "in the energy generation business, and through ComEd, PECO, BGE, PHI, Pepco, DPL and ACE in the energy delivery businesses "
              "discussed below.",
              "Generation’s integrated business consists of the generation, physical delivery and marketing of power across multiple "
              "geographical regions through its customer-facing business, Constellation, which sells electricity and natural gas to both "
              "wholesale and retail customers."),
       2018: ("Exelon, incorporated in Pennsylvania in February 1999, is a utility services holding company engaged, through Generation, "
              "in the energy generation business, and through ComEd, PECO, BGE, PHI, Pepco, DPL and ACE in the energy delivery businesses "
              "discussed below.",
              "Generation’s integrated business consists of the generation, physical delivery and marketing of power across multiple "
              "geographical regions through its customer-facing business, Constellation, which sells electricity and natural gas to both "
              "wholesale and retail customers."),
       2019: ("Exelon is a utility services holding company engaged in the generation, delivery and marketing of energy through Generation "
              "and the energy distribution and transmission businesses through ComEd, PECO, BGE, Pepco, DPL and ACE.",
              "Generation’s integrated business consists of the generation, physical delivery and marketing of power across multiple "
              "geographical regions through its customer-facing business, Constellation, which sells electricity and natural gas to both "
              "wholesale and retail customers."),
       2020: ("Exelon is a utility services holding company engaged in the generation, delivery, and marketing of energy through "
              "Generation and the energy distribution and transmission businesses through ComEd, PECO, BGE, Pepco, DPL, and ACE.",
              "Generation’s integrated business consists of the generation, physical delivery, and marketing of power across multiple "
              "geographical regions through its customer-facing business, Constellation, which sells electricity and natural gas to both "
              "wholesale and retail customers.")}
LISTING = {2017: "Exelon’s common stock is listed on the New York Stock Exchange.",
           2018: "Exelon’s common stock is listed on the New York Stock Exchange (trading symbol: EXC).",
           2019: "Exelon’s common stock is listed on the Nasdaq (trading symbol: EXC).",
           2020: "Exelon’s common stock is listed on the Nasdaq (trading symbol: EXC)."}
DIVQ = re.compile(r"On (\w+ \d+, \d{4}),? (?:the )?Exelon(?:’s|'s)? Board of Directors declared a (?:first quarter \d{4} )?regular quarterly "
                  r"dividend of \$(0\.\d+) per share on Exelon’s common stock")
SOLD = ("In December 2016, substantially all of the Upstream natural gas and oil exploration and production assets were sold for $37 "
        "million.")
GLOSS = "Upstream | Natural gas and oil exploration and production activities"
RESERVES = old["history_vintages"][-2]["reserves_quote"]
OFFSHORE18 = "requires the NJBPU to increase its offshore wind energy credit program to 3,500 MW"
CLOUD_STD = "Cloud Computing Arrangements (Issued August 2018)"
CLOUD_SW = "Similar costs incurred for cloud-based solutions treated as service arrangements are capitalized"
EV20 = ("Conversely, new demand sources such as electrification of transportation could increase demand and change demand patterns.")


def sel_anchor(p):
    lines = text(p)[1]
    k = [i for i, l in enumerate(lines) if re.match(r"^ITEM 6\.( \|)? SELECTED FINANCIAL DATA$", l)][-1]
    assert lines[k + 1].strip() == "Exelon", (os.path.basename(p), "Item 6's first table is Exelon's")
    return k


def stmt_anchor(p, title_re, who="Exelon Corporation and Subsidiary Companies"):
    lines = text(p)[1]
    return next(i for i in range(1, len(lines)) if re.fullmatch(title_re, lines[i].strip()) and lines[i - 1].strip() == who)


def years_of(line):
    return [int(re.sub(r"\s*\(.*\)$", "", c)) for c in cells_of(line)[1:]]


OPS = r"Consolidated Statements of Operations( and Comprehensive Income)?"
V = []
prev = old["history_vintages"][-1]
for fy, (sid, acc) in K.items():
    p = DK[fy]
    ks = stmt_anchor(p, OPS)
    shdr = years_of(text(p)[1][line_at(p, r"(?i)^\(?in millions[^|]*\| 20", ks)])
    assert shdr == [fy, fy - 1, fy - 2], (fy, shdr)
    srev, rsrev, _ = row(p, r"(Total o|O)perating revenues", start=ks, stop=ks + 14)
    soi, rsoi, _ = row(p, "Operating income", start=ks, stop=ks + 30)
    pti, rpti, _ = row(p, r"Income (from continuing operations )?before income taxes", start=ks, stop=ks + 32)
    tax, rtax, _ = row(p, "Income taxes", start=ks, stop=ks + 34)
    ksh = line_at(p, r"^Average shares of common stock outstanding:$", ks)
    ssh, rssh, _ = row(p, r"Diluted( ?\([a-z]\))?", start=ksh, stop=ksh + 4, n=3)
    kep = line_at(p, r"^Earnings per average common share:?$", ks)
    seps, rseps, _ = row(p, r"Diluted( ?\([a-z]\))?", start=kep, stop=kep + 4, n=3)
    if fy <= 2019:       # Item 6: five years of revenue, operating income and diluted EPS (no share count: the statement's three)
        k0 = sel_anchor(p)
        hdr = line_at(p, r"(?i)^\(?in millions, except (for )?per share data\)? \|", k0)
        cols = years_of(text(p)[1][hdr])
        assert cols == list(range(fy, fy - 5, -1)), (fy, cols)
        kend = line_at(p, r"^Balance Sheet data:$", hdr)
        rev, rrev, _ = row(p, "Operating revenues", start=k0, stop=kend)
        oi5, roi5, _ = row(p, "Operating income", start=k0, stop=kend)
        cont, rcont, _ = row(p, "Income from continuing operations|Net income", start=k0, stop=kend,
                             after=r"^Earnings per average common share \(diluted\):")
        dps, rdps, _ = row(p, "Dividends per common share", start=k0, stop=kend)
        kc = line_at(p, r"^ComEd$", k0 + 5)
        cv, rcv, _ = row(p, "Operating revenues", start=kc)
        kp = line_at(p, r"^PECO$", kc + 5)
        pv, rpv, _ = row(p, "Operating revenues", start=kp)
        assert seps[:3] == cont[:3] and srev[0] == rev[0] and soi[0] == oi5[0], (fy, "the statement equals the selected data")
        hdr_line, sel_rows = text(p)[1][hdr], [rrev, roi5, rcont, rdps]
    else:                # the FY2020 10-K has no Item 6: the statement of operations' three years, ComEd's and PECO's statements
        assert not re.search(r"(?m)^ITEM 6\.", "\n".join(text(p)[1])), (fy, "an Item 6")
        cols, rev, oi5, cont, dps = shdr, srev, soi, seps, None
        kc = stmt_anchor(p, OPS, "Commonwealth Edison Company and Subsidiary Companies")
        cv, rcv, _ = row(p, "Total operating revenues", start=kc, stop=kc + 12, n=3)
        kp = stmt_anchor(p, OPS, "PECO Energy Company and Subsidiary Companies")
        pv, rpv, _ = row(p, "Total operating revenues", start=kp, stop=kp + 12, n=3)
        hdr_line, sel_rows = text(p)[1][line_at(p, r"(?i)^\(?in millions[^|]*\| 20", ks)], []
    kc2 = stmt_anchor(p, "Consolidated Statements of Cash Flows")
    ocf, rocf, _ = row(p, "Net cash flows provided by operating activities", start=kc2, stop=kc2 + 40)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc2, stop=kc2 + 45)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc2, stop=kc2 + 80)
    try:
        buy, rbuy, _ = row(p, "Purchase of treasury stock", start=kc2, stop=kc2 + 80)
    except (AssertionError, StopIteration):
        buy, rbuy = [0.0], None
    hold, gen = WHY[fy]
    for s_ in (hold, gen, LISTING[fy]):
        quote(p, s_)
    low = text(p)[0].lower()
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical")
    assert not re.search(r"e-?commerce|streaming|online retail", low), (fy, "a 10-K that names e-commerce or streaming")
    assert not re.search(r"crypto|bitcoin|blockchain|digital currenc", low), (fy, "a 10-K that names crypto")
    assert "electric vehicle" not in low and not re.search(r"\bevs?\b", low), (fy, "a 10-K that names electric vehicles")
    elec = [l for l in text(p)[1] if "electrification" in l.lower()]
    assert (not elec) if fy < 2020 else len(elec) == 2, (fy, elec)
    clouds = [l for l in text(p)[1] if "cloud" in l.lower()]
    assert (not clouds) if fy == 2017 else all(CLOUD_STD in l or CLOUD_SW in l for l in clouds), (fy, clouds)
    offs = [l for l in text(p)[1] if "offshore" in l.lower()]
    assert (len(offs) == 1 and OFFSHORE18 in offs[0]) if fy == 2018 else not offs, (fy, offs)
    assert RESERVES not in text(p)[0], (fy, "Generation's Upstream reserves")
    m = DIVQ.search(text(p)[0])
    assert m, (fy, "the declared dividend sentence")
    quote(p, m.group(0))
    # the live themes' readings on the vintage's own words (README, "EXC 2018-2021")
    if fy in (2017, 2018):
        quote(p, SOLD)
    if fy == 2019:
        quote(p, GLOSS)
        assert SOLD not in text(p)[0]
    if fy == 2020:
        assert "upstream natural gas" not in low and "Upstream" not in text(p)[0]
        quote(p, EV20)
    if fy == 2018:
        quote(p, OFFSHORE18)
    if fy >= 2018:
        quote(p, CLOUD_STD) if fy < 2020 else None
    if fy >= 2019:
        quote(p, CLOUD_SW)
    cloud_words = {2017: "out of scope: scoped to on-premise IT; the 10-K does not contain the word cloud",
                   2018: f"out of scope: scoped to on-premise IT; the 10-K's cloud words are an accounting standard ('{CLOUD_STD}')",
                   2019: (f"out of scope: scoped to on-premise IT; the 10-K's cloud words are an accounting standard ('{CLOUD_STD}') and "
                          f"Exelon's own software costs ('{CLOUD_SW}')"),
                   2020: f"out of scope: scoped to on-premise IT; the 10-K's cloud words are Exelon's own software costs ('{CLOUD_SW}')"}[fy]
    et = {2017: f"out of scope: '{SOLD}' (the 10-K; Exelon holds no oil, gas or coal reserves or refining after it)",
          2018: f"out of scope: '{SOLD}' (the 10-K; Exelon holds no oil, gas or coal reserves or refining after it)",
          2019: (f"out of scope: the 10-K names Upstream only in its glossary ('{GLOSS}') and in a table of debt; Exelon holds no oil, gas "
                 "or coal reserves or refining"),
          2020: "out of scope: the 10-K does not name Upstream; Exelon holds no oil, gas or coal reserves or refining"}[fy]
    reads = {"OFFSHORE": (f"out of scope: scoped to IT services; the 10-K's one 'offshore' is a New Jersey law's wind program ('{OFFSHORE18}')"
                          if fy == 2018 else "out of scope: scoped to IT services; the 10-K does not contain the word"),
             "CLOUD": cloud_words,
             "ECOMMERCE": "out of scope: scoped to physical retail and distribution; the 10-K names neither e-commerce nor online retail",
             "STREAMING": "out of scope: scoped to linear and pay television; the 10-K does not contain the word streaming",
             "ENERGY_TRANSITION": et,
             "EV": (f"out of scope: scoped to ICE powertrains, auto parts suppliers and fuel retail; the 10-K names electric vehicles only "
                    f"as load an electric utility and a generator serve ('{EV20}')" if fy == 2020 else
                    "out of scope: scoped to ICE powertrains, auto parts suppliers and fuel retail; the 10-K does not name electric "
                    "vehicles"),
             "CRYPTO": ("out of scope: scoped to payments networks, banks, exchanges and remittance; the 10-K does not name crypto, "
                        "blockchain or digital currencies")}
    # the years: the ten fiscal years to the latest one (2008-2017 in the FY2017 vintage, to 2011-2020 in the FY2020 vintage), this
    # 10-K's five where Item 6 prints them (its statement's three for the shares, and for every figure in the FY2020 10-K), the rest
    # carried from the latest earlier vintage
    first = fy - 9
    keep = [y for y in cols if y >= first]
    carried = [y for y in range(first, fy + 1) if y not in keep]
    sh_keep = [y for y in shdr if y >= first]
    sh_carried = [y for y in range(first, fy + 1) if y not in sh_keep]
    eps_n = {**{str(y): prev["eps_normalized"][str(y)] for y in carried}, **{str(y): cont[cols.index(y)] for y in keep}}
    revb = {**{str(y): prev["revenue_usd_b"][str(y)] for y in carried}, **{str(y): round(rev[cols.index(y)] / 1000, 3) for y in keep}}
    shm = {**{str(y): prev["diluted_shares_m"][str(y)] for y in sh_carried}, **{str(y): ssh[shdr.index(y)] for y in sh_keep}}
    carried_from = {str(y): prev.get("carried_from", {}).get(str(y), prev["sources"][0]) for y in sorted(set(carried) | set(sh_carried))}
    # the normalization: the head, each kept year's test (the years leaving the ten drop theirs), FY2016's exclusion in eps_excluded
    head, *tests = prev["normalization"].split("; FY")
    tests = {2000 + int(t[:2]): "FY" + t for t in tests}
    tests.update({int(y): t for y, t in TESTS.items() if int(y) <= fy})
    norm = "; ".join([head] + [tests[y] for y in sorted(tests) if first <= y <= fy and y != 2016])
    ex16 = prev["eps_excluded"]["2016"]
    if fy >= 2018 and "restates" not in ex16:
        ex16 += (f"; the FY2018 10-K restates the year to ${eps_n['2016']:.2f} (recast for the revenue and pension cost standards "
                 f"adopted in 2018), re-tested on the same lines: still under half the year without them, so still excluded")
    v = {"published": NEW_SOURCES[sid]["published"], "sources": [sid] + sorted(set(carried_from.values()), key=lambda x: int(x[2:])),
         "company": "Exelon Corporation", "exchange": "NYSE" if fy <= 2018 else "NASDAQ", "symbol": "EXC",
         "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(first, fy + 1)},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(eps_n.items())),
         "eps_first_excluded": {},
         "revenue_usd_b": dict(sorted(revb.items())), "diluted_shares_m": dict(sorted(shm.items())),
         "carried_from": carried_from,
         "shares_note": ("average shares of common stock outstanding, diluted, millions (Item 6 prints none, so the latest three years "
                         "from the statement of operations, the rest carried)"),
         "normalization": norm,
         "pe_window_start": "2006-01-01",
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${oi5[0]:,.0f}M / operating revenues ${rev[0]:,.0f}M ("
                                    + ("selected data)" if fy <= 2019 else "the statement of operations; the 10-K has no Item 6)")),
         "check_pretax_margin": mg(pti[0], srev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / operating revenues ${srev[0]:,.0f}M",
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(nuclear fuel, the utilities' delivery systems and generation)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.0f}M in {fy}" + (f" (${dps[0]:.2f} a share)" if dps else "")
                              + (f" and treasury stock purchased ${-buy[0]:,.0f}M" if rbuy else "; no treasury stock purchased")),
         "dividend_annual": round(float(m.group(2)) * 4, 3),
         "dividend_note": (f"${float(m.group(2)):.4g} a quarter declared {m.group(1)}, ${float(m.group(2)) * 4:.2f} a year (the "
                           f"FY{fy % 100:02d} 10-K)"),
         "groups": [["ComEd", round(cv[0] / 1000, 3), round((cv[0] / cv[1] - 1) * 100, 1)],
                    ["PECO", round(pv[0] / 1000, 3), round((pv[0] / pv[1] - 1) * 100, 1)],
                    ["Generation, BGE, PHI and other (net of the intercompany sales)",
                     round((rev[0] - cv[0] - pv[0]) / 1000, 3),
                     round(((rev[0] - cv[0] - pv[0]) / (rev[1] - cv[1] - pv[1]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues by registrant (" + ("the selected data" if fy <= 2019 else
                                                                                   "the registrants' statements of operations")
                          + ": ComEd's and PECO's own, the rest of Exelon's total)"),
         "margin_signal_name": "EPS growth (GAAP)",
         "kind": "DURABLE",
         "kind_text": "A utility services holding company (merchant nuclear generation with regulated electric and gas delivery)",
         "why": (f"'{hold}' '{gen}' (the FY{fy} 10-K's own words; no Exelon 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "theme_note": prev["theme_note"] if fy == 2017 else cloud_words.split("; ", 1)[1],
         "theme_reads": reads,
         "eps_excluded": {"2016": ex16},
         "rows": [hdr_line] + sel_rows + [rcv, rpv, rsrev, rsoi, rpti, rtax, rssh, rseps, rocf, rcapex, rdivp] + ([rbuy] if rbuy else [])}
    if fy == 2017:
        v["theme_note"] = "the FY2017 10-K does not contain the word cloud"
    qa = next(p_["fy_actual"] for p_ in PRINTS if p_["q"] == 4 and p_["fy"] == fy)
    assert qa["eps_gaap"] == cont[0] and qa["diluted_shares_m"] == ssh[0], (fy, qa, cont[0], ssh[0])
    V.append(v)
    prev = v
assert V[-1]["eps_normalized"] == {"2011": 3.75, "2012": 1.42, "2013": 2.00, "2014": 1.88, "2015": 2.54, "2016": 1.21, "2017": 3.98,
                                   "2018": 2.07, "2019": 3.01, "2020": 2.01}, V[-1]["eps_normalized"]

# ── EPS guides: every 2018-2021 range is adjusted (non-GAAP) operating EPS, display only (no filing gives a GAAP range) ──
GUIDES = [  # (sid, acc, doc, fy, range, quote)
    ("EX73", "0001628280-18-001163", "Q4 2017 release", 2018, [2.90, 3.20],
     "Exelon introduced a guidance range for 2018 Adjusted (non-GAAP) Operating Earnings of $2.90 to $3.20 per share."),
    ("EX76", "0001628280-18-013229", "Q3 2018 release", 2018, [3.05, 3.20],
     "Raising the lower end of our guidance range for full year 2018 Adjusted (non-GAAP) Operating Earnings from $2.90 - $3.20 per "
     "share to $3.05 - $3.20 per share"),
    ("EX77", "0001628280-19-001096", "Q4 2018 release", 2019, [3.00, 3.30],
     "Exelon introduced a guidance range for 2019 Adjusted (non-GAAP) Operating Earnings of $3.00 to $3.30 per share."),
    ("EX80", "0001109357-19-000110", "Q3 2019 release", 2019, [3.05, 3.20],
     "Narrowing guidance range for full year 2019 Adjusted (non-GAAP) Operating Earnings from $3.00- $3.30 per share to $3.05 - $3.20 "
     "per share"),
    ("EX81", "0001109357-20-000050", "Q4 2019 release", 2020, [3.00, 3.30],
     "Exelon introduced a guidance range for 2020 Adjusted (non-GAAP) Operating Earnings of $3.00-$3.30 per share."),
    ("EX82", "0001109357-20-000106", "Q1 2020 release", 2020, [2.80, 3.10],
     "Revising range for full year 2020 adjusted (non-GAAP) operating earnings guidance to $2.80-$3.10 per share from original guidance "
     "of $3.00-$3.30 per share"),
    ("EX84", "0001109357-20-000204", "Q3 2020 release", 2020, [3.00, 3.20],
     "Raising our guidance range for full year 2020 Adjusted (non-GAAP) Operating Earnings from $2.80 - $3.10 per share to $3.00 - $3.20 "
     "per share"),
    ("EX85", "0001109357-21-000018", "Q4 2020 release", 2021, [2.60, 3.00],
     "Exelon introduced a guidance range for 2021 Adjusted (non-GAAP) Operating Earnings of $2.60-$3.00 per share."),
    ("EX88", "0001109357-21-000104", "Q3 2021 release", 2021, [2.70, 2.90],
     "Narrowing guidance range for full year 2021 Adjusted (non-GAAP) Operating Earnings from $2.60-$3.00 per share to $2.70-$2.90 per "
     "share"),
]
G = []
for gsid, gacc, doc, gfy, rng, q_ in GUIDES:
    G.append({"fy": gfy, "published": NEW_SOURCES[gsid]["published"], "source": gsid, "doc": doc, "basis": "adjusted",
              "eps_guide": rng, "quote": quote(path(gacc, "EX-99.1__*.rows.txt"), q_)})
# no filing of 2018-2021 gives a GAAP EPS range for any year: every exhibit 99 of the range searched (the earnings releases, their slides
# and the Item 7.01 and 8.01 exhibits); the 8-K of 2021-04-28 affirms the adjusted range and estimates the quarter's GAAP loss (no year)
EX_ALL = sorted(set(glob.glob(os.path.join(SP, "eightk", "*", "EX-99*.rows.txt"))))
for f_ in EX_ALL:
    acc_ = os.path.basename(os.path.dirname(f_))
    if not (START <= ROWS[acc_][0] <= CUT):
        continue
    t_ = text(f_)[0]
    assert not re.search(r"estimates GAAP earnings|GAAP earnings guidance|GAAP EPS (guidance|range) of|GAAP earnings (in|for) 20\d\d will",
                         t_), (acc_, "a GAAP EPS range")
BASIS = quote(path("0001109357-21-000018", "EX-99.1__*.rows.txt"),
              "The outlook for 2021 Adjusted (non-GAAP) Operating Earnings for Exelon and its subsidiaries excludes the following items:")
AFFIRM = quote(path("0001109357-21-000032", "8-K__*.rows.txt"),
               "On April 28, 2021, Exelon Corporation (Exelon) affirmed the range for full year 2021 Adjusted (non-GAAP) Operating "
               "Earnings guidance of $2.60 - $3.00 per share.")

# ── the listing: Nasdaq from 2019-09-25 (the 8-K of 2019-09-13, Item 3.01) ──
p_l = path("0001628280-19-011701", "8-K__*.rows.txt")
LQ = quote(p_l, "Exelon expects the listing and trading of its Common Stock on the NYSE and NYSE Chicago will cease at market close on "
                "Tuesday, September 24, 2019, and that trading of its Common Stock will commence on Nasdaq at market open on the following "
                "business day, Wednesday, September 25, 2019.")
quote(p_l, "The Common Stock has been approved for listing on Nasdaq, where it will continue to trade under the symbol “EXC”.")
LISTINGS_NEW = [{"symbol": "EXC", "exchange": "NASDAQ", "published": NEW_SOURCES["EX89"]["published"], "effective": "2019-09-25",
                 "source": "EX89", "note": f"the 8-K of 2019-09-13 (Item 3.01): '{LQ}' The symbol stays EXC"}]

# ── the planned separation of Generation: announced 2021-02-24, not completed by 2021-12-31 (text only, the pending-deal rule) ──
p_s = path("0001109357-21-000017", "8-K__*.rows.txt")
SQ = quote(p_s, "Exelon is targeting to complete the separation in the first quarter of 2022, which would be effected by a dividend "
                "distribution to Exelon’s shareholders.")
SQ0 = quote(p_s, "On February 24, 2021, Exelon Corporation (Exelon) announced that on February 21, 2021 its Board of Directors approved a "
                 "plan to separate its utilities business, comprised of the company’s six regulated electric and gas utilities, and "
                 "Exelon Generation Company, LLC (Generation), its competitive power generation and customer-facing energy businesses, "
                 "creating two publicly traded companies")
PENDING = [{"published": NEW_SOURCES["EX90"]["published"], "source": "EX90", "kind": "separation",
            "note": (f"the planned separation of Generation is pending, text only, in no figure (the pending-deal rule): '{SQ0} ...' "
                     "(the 8-K of 2021-02-24; its target date and conditions are not quoted)")}]

# ── assemble: every earlier fact unchanged, the new ones appended ──
f["_doc"] = ("Point-in-time fact sheet for EXC retrospectives (retro/build_exc.py): Exelon Corporation (NYSE: EXC, Nasdaq: EXC from "
             "2019-09-25). Generated by retro/generators/exc/gen_exc.py (2008-2009), gen_exc_1013.py (2010-2013), gen_exc_1417.py "
             "(2014-2017) and gen_exc_1821.py (2018-2021) from the company's filings; do not edit by hand. Every value carries its source "
             "and the source's publication date (EDGAR's acceptance time, ET).")
f["sources"].update(NEW_SOURCES)
f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["listings"] += LISTINGS_NEW
f["pending_deals"] = PENDING
f["eps_guide_basis_1821"] = (f"from 2018 the releases' own words: '{BASIS}' (the Q4 2020 release; the marks from economic hedging and the "
                             "trust funds' unrealized results among them), and the 8-K of 2021-04-28: "
                             f"'{AFFIRM}'; no filing of 2018-2021 gives a GAAP EPS range, so the last full year's GAAP EPS stands")
for k in old:
    if k in ("_doc",):
        continue
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
    else:
        assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "EXC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_exc_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: +{len(NEW_SOURCES)} sources, +{len(V)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; checklist {ck} "
      f"({sum(len(s) for s in CHECK.values())} strings)")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["release_time"][-30:], pr["sales_pct"], pr["opm_bp"], pr["nuc_pct"], pr["dlv_pct"],
          pr["eps_q"], pr["eps_q_prior"], pr["eps_pct"], pr["diluted_shares_m"], pr["raw"]["eps_adj_q"],
          pr.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["dividend_annual"],
          v["groups"], v["carried_from"])
for y, t in TESTS.items():
    print(y, t)
print("with the non-controlling interests' line as a one-off:", ALT)
