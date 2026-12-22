#!/usr/bin/env python3
"""Extend retro/facts/EXC.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_exc.py and gen_exc_1013.py: only Exelon's consolidated figures and per-share data are read from the
combined filings (Item 6's first table, headed "Exelon", and the statements headed "Exelon Corporation and Subsidiary Companies", each
asserted); each raw figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist);
every rate, margin and change is computed, never typed; every quoted sentence is asserted present in its own filing word for word. The
release tables gain a PHI column from the Q1 2016 release (Pepco Holdings, merged into Exelon on 2016-03-23), and the consolidated
column is headed "Exelon / Consolidated" from the Q2 2015 release, so each column and row is located from its own header, never by
position. The Q1 2016 release prints no consolidated reconciliation (its EPS is the headline table's and its segment reconciliation's;
its diluted share count is the Q1 2016 10-Q's, from that filing's own date). Only filings accepted on or before 2017-12-31 are read. The
downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1109357 <dir>
    python3 retro/tools/edgar.py fetch 1109357 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/exc/gen_exc_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/EXC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_exc_1417.json

--facts-in is the 2008-2013 sheet gen_exc_1013.py writes (default: retro/facts/EXC.json, which must then hold 2008-2013 only). What the
batch reads and decides is in retro/README.md, "EXC 2014-2017". Later ranges append the same way (a gen_exc_1821.py reading this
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
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1109357
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EXC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "EXC.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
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

pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the 10-Ks ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {2013: ("EX48", "0001193125-14-051838"), 2014: ("EX49", "0001193125-15-049964"), 2015: ("EX50", "0001193125-16-457652"),
     2016: ("EX51", "0001193125-17-039639")}
for fy, (sid, acc) in K.items():
    src(sid, acc, f"Exelon Corporation FY{fy} 10-K", f"history vintage FY{fy}; the 'why'; the live themes' words")
DK = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in K.items()}

# ── the earnings releases (the prints) ──────────────────────────────────────────────────────────────────────────────────────────
REL = [("EX52", "0001193125-14-037938", "Q4 2013", 2013, 4, "Feb 6", "Q1 print (late April or early May)"),
       ("EX53", "0001193125-14-168865", "Q1 2014", 2014, 1, "Apr 30", "Q2 print (late July or early August)"),
       ("EX54", "0001193125-14-288224", "Q2 2014", 2014, 2, "Jul 31", "Q3 print (late October)"),
       ("EX55", "0001193125-14-386089", "Q3 2014", 2014, 3, "Oct 29", "Q4 print (late January or February)"),
       ("EX56", "0001193125-15-048339", "Q4 2014", 2014, 4, "Feb 13", "Q1 print (late April or early May)"),
       ("EX57", "0001193125-15-154550", "Q1 2015", 2015, 1, "Apr 29", "Q2 print (late July or early August)"),
       ("EX58", "0001193125-15-267135", "Q2 2015", 2015, 2, "Jul 29", "Q3 print (late October)"),
       ("EX59", "0001193125-15-359142", "Q3 2015", 2015, 3, "Oct 30", "Q4 print (late January or February)"),
       ("EX60", "0001193125-16-448479", "Q4 2015", 2015, 4, "Feb 3", "Q1 print (late April or early May)"),
       ("EX61", "0001193125-16-580963", "Q1 2016", 2016, 1, "May 6", "Q2 print (late July or early August)"),
       ("EX62", "0001193125-16-676047", "Q2 2016", 2016, 2, "Aug 9", "Q3 print (late October)"),
       ("EX63", "0001193125-16-747307", "Q3 2016", 2016, 3, "Oct 26", "Q4 print (late January or February)"),
       ("EX64", "0001193125-17-033925", "Q4 2016", 2016, 4, "Feb 8", "Q1 print (late April or early May)"),
       ("EX65", "0001193125-17-155095", "Q1 2017", 2017, 1, "May 3", "Q2 print (late July or early August)"),
       ("EX66", "0001193125-17-245039", "Q2 2017", 2017, 2, "Aug 2", "Q3 print (late October or early November)"),
       ("EX67", "0001628280-17-010601", "Q3 2017", 2017, 3, "Nov 2", "Q4 print (late January or February)")]
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Exelon {qtr} earnings (8-K exhibit 99.1)", f"the {qtr} print" + (" and its full year" if qn == 4 else ""))
src("EX68", "0001193125-16-585702", "Exelon Q1 2016 10-Q",
    "the Q1 2016 diluted share count (the release prints none); the declared quarterly dividend, $0.318 (from the second quarter of 2016)")
MON_RE = r"(March 31|June 30|September 30|December 31)"


def consolidating(p, period, fy):
    """Operating revenues and operating income, Exelon consolidated (the consolidating statement's last column, headed 'Exelon
    Consolidated', or 'Consolidated' under an 'Exelon' line from the Q2 2015 release; a PHI column from the Q1 2016 release)."""
    k = line_at(p, rf"^{period} Months Ended {MON_RE}, {fy}( \([a-z]\))?$")
    lines = text(p)[1]
    j = next(j for j in (1, 2) if lines[k + j].startswith("Generation | ComEd | PECO |"))
    hdr = cells_of(lines[k + j])
    assert re.fullmatch(r"Exelon ?Consolidated", hdr[-1]) or (hdr[-1] == "Consolidated" and lines[k + j - 1].strip() == "Exelon"), (p, hdr)
    n = len(hdr)
    rv, rr, _ = row(p, "Operating revenues", start=k, stop=k + 25, n=n)
    oi, ro, _ = row(p, r"Operating (income( \(loss\))?|\(loss\) income)", start=k, stop=k + 25, n=n)
    return rv[-1], oi[-1], [lines[k], lines[k + j], rr, ro]


def recon(p, period, fy):
    """GAAP and adjusted (non-GAAP) diluted EPS and the diluted share counts (current, year-ago) from the reconciliation of adjusted
    operating earnings to GAAP for Exelon: the EPS row is 'Diluted' with six figures, the share row 'Diluted' with four."""
    k = line_at(p, rf"^{period} Months Ended ?{MON_RE}, ?{fy}( \([a-z]\))? \| {period} Months Ended ?{MON_RE}, ?{fy - 1}( \([a-z]\))?$")
    lines = text(p)[1]
    if re.fullmatch(r"GAAP \(a\) \| Non-GAAP ?Adjustments \| GAAP \(a\) \| Non-GAAP ?Adjustments", lines[k + 1]):
        # from the Q2 2017 release: GAAP and the adjustments only; the adjusted (non-GAAP) EPS is GAAP plus the total adjustments
        # (display only)
        g, re_, _ = row(p, "Diluted", start=k, stop=k + 50, n=2)
        s2, rs, _ = row(p, "Diluted", start=line_at(p, r"^Average common shares outstanding", k), stop=k + 60, n=2)
        _, tot = adj_lines(p, k, 2)
        e = [g[0], tot[0], round(g[0] + tot[0], 2), g[1], tot[1], round(g[1] + tot[1], 2)]
        return e, [s2[0], s2[0], s2[1], s2[1]], [lines[k], lines[k + 1], re_, rs], k
    assert any(re.match(r"GAAP ?\([a-z]\) \| Adjustments \|", lines[k + j]) for j in (1, 2, 3)), (p, k)
    e, re_, _ = row(p, "Diluted", start=k, stop=k + 50, n=6)
    s, rs, _ = row(p, "Diluted", start=line_at(p, r"^Average common shares outstanding", k), stop=k + 60, n=4)
    return e, s, [lines[k], re_, rs], k


def adj_lines(p, start, ncols):
    """The 'Effect of adjustments on earnings per average diluted common share' lines from line `start`: {label: [values]}."""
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


# the one-off tests on each Q4 release's twelve-month adjustment lines (the 2008 and 2012 readings): the marks (economic hedging, the
# trust funds' unrealized results), the purchase accounting's amortization of acquired commodity contract intangibles (Constellation,
# then Integrys in 2014 and ConEdison Solutions in 2016) and of the fair value of certain debt, and the CENG non-controlling interest's
# share of the excluded items (by the releases' footnotes chiefly the trust funds' unrealized results) are recurring, so they are left out;
# the mark-to-market of the forward-starting interest rate swaps for the PHI acquisition financing is one deal's financing, a one-off
RECURRING = (r"Mark-to-market impact of economic hedging", r"Unrealized", r"Amortization of commodity contract intangibles",
             r"Amortization of the fair value of certain debt", r"(?i)(CENG )?non-?controlling interest")


def one_off(adj, col, gaap, adjusted, total, recurring=RECURRING):
    """(net listed one-offs per share as charges positive, the year's EPS without them): the releases sign the lines as add-backs (a
    charge positive: the total is adjusted less GAAP)."""
    assert abs((adjusted - gaap) - total) < 0.011, (gaap, adjusted, total)
    net = round(sum(v[col] for lab, v in adj.items() if not any(re.match(r_, lab) for r_ in recurring)), 2)
    return net, round(gaap + net, 2)


NUC_FOOT = re.compile(r"^\([a-z]\) \| Includes the proportionate share of output where Generation has an undivided ownership interest in "
                      r"jointly-owned generating plants and (does not include ownership through equity method investments|includes the "
                      r"total output of plants that are fully consolidated) \(e\.g\. CENG\)\.")
PRINTS, TESTS, ADJ12 = [], {}, {}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    L = text(p)[1]
    r0, o0, rows0 = consolidating(p, "Three", fy)
    r1, o1, rows1 = consolidating(p, "Three", fy - 1)
    shares_later = None
    if qtr == "Q1 2016":
        # the release prints its EPS in the headline table and the segment reconciliation only (no consolidated reconciliation, no share
        # count): the GAAP and adjusted rows of the headline table, each checked against the segment reconciliation's first column
        ka = line_at(p, r"^Adjusted \(non-GAAP\) Operating Results:$")
        ea, rea, _ = row(p, "Diluted Earnings per Share", start=ka, stop=ka + 4, n=2)
        kg = line_at(p, r"^GAAP Results:$")
        eg_, reg, _ = row(p, "Diluted Earnings per Share", start=kg, stop=kg + 4, n=2)
        s15, rs15, _ = row(p, r"2015 GAAP Earnings \(Loss\)", n=8)
        s16, rs16, _ = row(p, r"2016 GAAP Earnings \(Loss\)", n=8)
        a16, ra16, _ = row(p, r"2016 Adjusted \(non-GAAP\) Operating Earnings \(Loss\)", n=8)
        assert (s16[0], s15[0], a16[0]) == (eg_[0], eg_[1], ea[0]), (s16, s15, a16, eg_, ea)
        e = [eg_[0], round(ea[0] - eg_[0], 2), ea[0], eg_[1], round(ea[1] - eg_[1], 2), ea[1]]
        # the diluted share count: carried from the Q4 2015 print until the Q1 2016 10-Q prints the quarter's (its own date)
        s = [PRINTS[-1]["raw"]["dil_sh_m"]]
        rowse = [rea, reg, rs16, rs15, ra16]
        q10 = path("0001193125-16-585702", "10-Q__*.rows.txt")
        k10 = line_at(q10, r"^Average shares of common stock outstanding:$")
        sh10, rsh10, _ = row(q10, "Diluted", start=k10, stop=k10 + 3, n=2)
        shares_later = {"published": NEW_SOURCES["EX68"]["published"], "source": "EX68", "dil_sh_m": sh10[0],
                        "note": f"{sh10[0]:.0f} million diluted shares for the quarter (the Q1 2016 10-Q's statement of operations)",
                        "row": rsh10}
    else:
        e, s, rowse, kr = recon(p, "Three", fy)
    ks = line_at(p, r"^Exelon Generation Statistics$")
    mon = {4: "Dec", 3: "Sep", 2: "Jun", 1: "Mar"}[qn]
    hq = next(L[j] for j in range(ks + 1, ks + 5)
              if re.match(rf"^{mon}[a-z]*\.? \d+, ?{fy}( \(a\))? \|.* \| {mon}[a-z]*\.? \d+, ?{fy - 1}( \(a\))?$", L[j]))
    assert len(cells_of(hq)) == 5, (qtr, hq)     # the quarter first, the year-ago quarter fifth
    nv, rn, kn = row(p, r"Total Nuclear Generation", start=ks, stop=ks + 14, n=5)
    foot = [NUC_FOOT.match(l).group(0) for l in L[ks:ks + 70] if NUC_FOOT.match(l)][:1]
    assert foot, (qtr, "the nuclear supply footnote")
    quote(p, foot[0])                            # its first sentence (later ones give CENG's volumes)
    ceng_in = "includes the total output" in foot[0]
    cs = line_at(p, r"^ComEd (Sales )?Statistics$")
    assert L[cs + 1].startswith("Three Months Ended"), (qtr, "ComEd's first table is the quarter's")
    cvals, rc, _ = row(p, r"Total Retail", start=cs, stop=cs + 40, lead=2)
    ps = line_at(p, r"^PECO (Sales )?Statistics$")
    assert L[ps + 1].startswith("Three Months Ended"), (qtr, "PECO's first table is the quarter's")
    pvals, rp, _ = row(p, r"Total (Electric )?Retail", start=ps, stop=ps + 40, lead=2)
    assert 60000 > cvals[0] > 15000 and 15000 > pvals[0] > 7000, (qtr, cvals, pvals, "ComEd's and PECO's electric retail GWh")
    raw = {"rev_m": r0, "rev_prior_m": r1, "oi_m": o0, "oi_prior_m": o1, "nuc_gwh": nv[0], "nuc_prior_gwh": nv[4],
           "comed_gwh": cvals[0], "comed_prior_gwh": cvals[1], "peco_gwh": pvals[0], "peco_prior_gwh": pvals[1],
           "eps_q": e[0], "eps_q_prior": e[3], "eps_adj_q": e[2], "eps_adj_q_prior": e[5], "dil_sh_m": s[0]}
    dl0, dl1 = cvals[0] + pvals[0], cvals[1] + pvals[1]
    merged = ""
    if (fy, qn) >= (2016, 1):
        # Pepco Holdings (Pepco, DPL and ACE) is in the figures from the day after the merger's completion on 2016-03-23, as each
        # release states (a PHI column in the consolidating statements)
        q_p = next(l for l in L if re.match(r"^\([a-z]\) \| PHI includes the consolidated results of Potomac Electric Power Company", l))
        quote(p, q_p)
        merged = f"; Pepco Holdings (PHI) from 2016-03-24 as published ('{q_p.split(' | ', 1)[1]}')"
    ceng = ""
    if (fy, qn) >= (2014, 2) and (fy, qn) <= (2015, 1):
        ceng = "; the year-ago quarter is before CENG's units were consolidated (from 2014-04-01), a seam as published"
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": NEW_SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": NEW_SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenue_oi": rows0 + rows1, "eps_shares": rowse, "nuclear": [hq, rn, foot[0]], "comed": rc, "peco": rp},
        "sales_b": round(r0 / 1000, 3), "sales_pct": g1(r1, r0), "opm": mg(o0, r0),
        "opm_bp": round((mg(o0, r0) - mg(o1, r1)) * 100, 1),
        "nuc_pct": g1(nv[4], nv[0]), "dlv_pct": g1(dl1, dl0),
        "eps_q": e[0], "eps_q_prior": e[3], "eps_pct": g1(e[3], e[0]), "diluted_shares_m": s[0],
        "sales_note": (f"operating revenues ${r0:,.0f}M vs ${r1:,.0f}M, operating income ${o0:,.0f}M vs ${o1:,.0f}M (the release's "
                       f"consolidating statements of operations{merged})"),
        "nuc_note": (f"Generation's nuclear supply {nv[0]:,.0f} vs {nv[4]:,.0f} GWh ('Total Nuclear Generation'; "
                     + ("CENG's units at their total output, fully consolidated" if ceng_in else
                        "CENG's units, an equity method investment, not included") + f"{ceng})"),
        "dlv_note": (f"ComEd's and PECO's total retail electric deliveries {dl0:,.0f} vs {dl1:,.0f} GWh (ComEd {cvals[0]:,.0f} vs "
                     f"{cvals[1]:,.0f}, PECO {pvals[0]:,.0f} vs {pvals[1]:,.0f}; BGE's" + (" and PHI's" if merged else "")
                     + " are not in the signal)"),
        "eps_note": f"GAAP {usd(e[0])} vs {usd(e[3])} diluted (adjusted (non-GAAP) operating {usd(e[2])} vs {usd(e[5])})",
        "next_print": nxt, "source_title": NEW_SOURCES[sid]["title"]}
    if shares_later:
        pr["shares_note"] = f"the release prints no share count: {s[0]:.0f} million, the Q4 2015 print's, carried"
        pr["shares_later"] = shares_later
    if qn == 4:      # the release's full year, until the 10-K (accepted about a week later)
        ey, sy, rowsy, ky = recon(p, "Twelve", fy)
        ry, oy, rowsr = consolidating(p, "Twelve", fy)
        rp_, op_, _ = consolidating(p, "Twelve", fy - 1)
        adj, tot = adj_lines(p, ky, 2)
        assert abs(sum(v[0] for v in adj.values()) - tot[0]) < 0.011, (fy, adj, tot)
        net, x = one_off(adj, 0, ey[0], ey[2], tot[0])
        amort = round(sum(v[0] for lab, v in adj.items() if re.match(r"Amortization of", lab)), 2)
        ADJ12[fy] = (adj, ey, net, x, amort)
        listed = "; ".join(f"{lab} {v[0]:+.2f}" for lab, v in adj.items() if v[0])
        if ey[0] > x / 2 and (net >= 0 or ey[0] < 2 * x):
            TESTS[str(fy)] = (f"FY{fy % 100:02d} kept: GAAP ${ey[0]:.2f} against net listed one-offs of ${net:.2f} a share (the {fy} items "
                              f"the {qtr} release lists, the recurring marks, the purchase accounting's amortization and the CENG "
                              f"non-controlling interest left out), ${x:.2f} without them: neither the AAPL FY2002 test nor its mirror "
                              "is met")
            excl = None
        else:
            assert ey[0] < x / 2 and fy == 2016, (fy, ey[0], x, "an unexpected verdict")
            excl = (f"excluded by the AAPL FY2002 test: GAAP ${ey[0]:.2f} a diluted share against net listed one-offs of ${net:.2f} "
                    f"(the {fy} items the {qtr} release lists, the recurring marks, the purchase accounting's amortization and the CENG "
                    f"non-controlling interest left out: {listed}), so reported EPS is under half the year's ${x:.2f} without them; no "
                    "filing prints the year's EPS excluding only them (the adjusted (non-GAAP) figure also removes the recurring "
                    "items), so the year is excluded, its own days out of the P/E window, and the last kept year's EPS stands (the NKE "
                    "FY2018 and AEP FY2016 rule)")
            TESTS[str(fy)] = f"FY{fy % 100:02d} {excl}"
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ey[0], "eps_gaap": ey[0],
                           "revenue_usd_b": round(ry / 1000, 3), "diluted_shares_m": sy[0],
                           "sales_growth": round((ry / rp_ - 1) * 100, 1),
                           "normalization_note": (f"FY{fy % 100:02d} GAAP diluted EPS ${ey[0]:.2f} (adjusted (non-GAAP) operating "
                                                  f"${ey[2]:.2f}), operating revenues ${ry:,.0f}M and {sy[0]:.0f} million diluted "
                                                  f"shares from the {qtr} release until the 10-K; " + TESTS[str(fy)]),
                           "rows": rowsy + rowsr}
        if excl:
            pr["fy_actual"]["excluded"] = excl
    PRINTS.append(pr)
assert [p["eps_q"] for p in PRINTS if p["q"] == 4] == [0.58, 0.02, 0.33, 0.22], [p["eps_q"] for p in PRINTS if p["q"] == 4]
assert [ADJ12[y][1][0] for y in (2013, 2014, 2015, 2016)] == [2.00, 1.88, 2.54, 1.22], ADJ12
assert set(TESTS) == {"2013", "2014", "2015", "2016"} and "excluded" in TESTS["2016"] and "kept" in TESTS["2015"]

# FY2016 read the other ways: the alternatives the sensitivity rebuilds, not the encoding (README, "EXC 2014-2017")
_a, _e, _n, _x, _am = ADJ12[2016]
ALT16_NCI = one_off(_a, 0, _e[0], _e[2], round(sum(v[0] for v in _a.values()), 2),
                    recurring=tuple(r_ for r_ in RECURRING if "controlling" not in r_))
assert _e[0] < ALT16_NCI[1] / 2, ("with the CENG non-controlling interest as a one-off FY2016 still fails the test", ALT16_NCI)

# ── the history vintages: FY2013-FY2016 ───────────────────────────────────────────────────────────────────────────────────────────
BUSINESS12 = old["history_vintages"][-1]["business_line"]
BUSINESS16 = ("a utility services holding company: Exelon Generation (the nation's largest nuclear fleet, CENG's units consolidated, "
              "with fossil, hydro and renewable units and Constellation's wholesale and retail supply), ComEd (electric delivery in "
              "northern Illinois), PECO (electric and gas delivery in southeastern Pennsylvania), BGE (electric and gas delivery in "
              "central Maryland) and PHI (Pepco, DPL and ACE: electric and gas delivery in the District of Columbia, Maryland, Delaware "
              "and New Jersey)")
WHY = {2013: ("Exelon, incorporated in Pennsylvania in February 1999, is a utility services holding company engaged, through Generation, "
              "in the energy generation business, and through ComEd, PECO and BGE, in the energy delivery businesses discussed below.",
              "Generation’s integrated business consists of its owned and contracted electric generating facilities and investments "
              "in generation ventures that are marketed through its leading customer-facing activities."),
       2014: ("Exelon, incorporated in Pennsylvania in February 1999, is a utility services holding company engaged, through Generation, "
              "in the energy generation business, and through ComEd, PECO and BGE, in the energy delivery businesses discussed below.",
              "Generation’s integrated business consists of the generation, physical delivery and marketing of power across multiple "
              "geographical regions through its customer-facing business, Constellation, which sells electricity and natural gas to both "
              "wholesale and retail customers."),
       2015: ("Exelon, incorporated in Pennsylvania in February 1999, is a utility services holding company engaged, through Generation, "
              "in the energy generation and power marketing business, and through ComEd, PECO and BGE, in the energy delivery businesses "
              "discussed below.",
              "Generation’s integrated business consists of the generation, physical delivery and marketing of power across multiple "
              "geographical regions through its customer-facing business, Constellation, which sells electricity and natural gas to both "
              "wholesale and retail customers."),
       2016: ("Exelon, incorporated in Pennsylvania in February 1999, is a utility services holding company engaged, through Generation, "
              "in the energy generation business, and through ComEd, PECO, BGE, PHI, Pepco, DPL and ACE in the energy delivery businesses "
              "discussed below.",
              "Generation’s integrated business consists of the generation, physical delivery and marketing of power across multiple "
              "geographical regions through its customer-facing business, Constellation.")}
LISTING = "Exelon’s common stock is listed on the New York Stock Exchange."
DIVQ = re.compile(r"On (\w+ \d+, \d{4}),? the Exelon Board of Directors declared a (?:first quarter \d{4} )?regular quarterly dividend "
                  r"of \$(0\.\d+) per share on Exelon’s common stock")
OFFSHORE12 = "State funding for offshore wind development projects"
# the live themes' words (README, "EXC 2014-2017"): Generation's Upstream natural gas and oil properties (sold in December 2016) put
# ENERGY_TRANSITION, scoped to oil, gas and coal reserves, in scope while a vintage says Generation holds them
RESERVES = ("In addition to the electric generating stations, Generation has working interests in 9 natural gas and oil exploration and "
            "production properties (Upstream) across the United States.")
TRANSITION = ("Various stakeholders, including legislators and regulators, shareholders and non-governmental organizations, as well as "
              "other companies in many business sectors, including utilities, are considering ways to address the effect of GHG "
              "emissions on climate change.")
SOLD = ("In December 2016, substantially all of the Upstream natural gas and oil exploration and production assets were sold for $37 "
        "million.")
CLOUD_STD = "Customer’s Accounting for Fees Paid in a Cloud Computing Arrangement"
UPSTREAM13 = ("Depletion of oil and gas exploration and production activities is recorded using the units-of-production method over the "
              "remaining life of the estimated proved reserves at the field level for acquisition costs and over the remaining life of "
              "proved developed reserves at the field level for development costs.")


def sel_anchor(p):
    lines = text(p)[1]
    k = [i for i, l in enumerate(lines) if re.match(r"^ITEM 6\.( \|)? SELECTED FINANCIAL DATA$", l)][-1]
    assert lines[k + 1].strip() == "Exelon", (os.path.basename(p), "Item 6's first table is Exelon's")
    return k


def stmt_anchor(p, title_re):
    lines = text(p)[1]
    return next(i for i in range(1, len(lines))
                if re.fullmatch(title_re, lines[i].strip()) and lines[i - 1].strip() == "Exelon Corporation and Subsidiary Companies")


def years_of(line):
    return [int(re.sub(r"\s*\(.*\)$", "", c)) for c in cells_of(line)[1:]]


V = []
prev = old["history_vintages"][-1]
for fy, (sid, acc) in K.items():
    p = DK[fy]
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
    try:
        sh, rsh, _ = row(p, r"Average shares of common stock outstanding—\s?diluted", start=k0, stop=kend)
    except AssertionError:
        sh, rsh = None, None                     # the FY2016 10-K's Item 6 prints no share count: the statement's three years
    kc = line_at(p, r"^ComEd$", k0 + 5)
    cv, rcv, _ = row(p, "Operating revenues", start=kc)
    kp = line_at(p, r"^PECO$", kc + 5)
    pv, rpv, _ = row(p, "Operating revenues", start=kp)
    ks = stmt_anchor(p, r"Consolidated Statements of Operations( and Comprehensive Income)?")
    shdr = years_of(text(p)[1][line_at(p, r"(?i)^\(?in millions[^|]*\| 20", ks)])
    assert shdr == [fy, fy - 1, fy - 2], (fy, shdr)
    srev, rsrev, _ = row(p, r"(Total o|O)perating revenues", start=ks, stop=ks + 12)
    pti, rpti, _ = row(p, r"Income (from continuing operations )?before income taxes", start=ks, stop=ks + 30)
    tax, rtax, _ = row(p, "Income taxes", start=ks, stop=ks + 32)
    ksh = line_at(p, r"^Average shares of common stock outstanding:$", ks)
    ssh, rssh, _ = row(p, "Diluted", start=ksh, stop=ksh + 3, n=3)
    kc2 = stmt_anchor(p, "Consolidated Statements of Cash Flows")
    ocf, rocf, _ = row(p, "Net cash flows provided by operating activities", start=kc2, stop=kc2 + 40)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc2, stop=kc2 + 45)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc2, stop=kc2 + 80)
    try:
        buy, rbuy, _ = row(p, "Purchase of treasury stock", start=kc2, stop=kc2 + 80)
    except (AssertionError, StopIteration):
        buy, rbuy = [0.0], None
    assert srev[0] == rev[0] and ssh[0] == (sh[0] if sh else ssh[0]), (fy, "the statement's revenue and shares equal the selected data's")
    hold, gen = WHY[fy]
    for s_ in (hold, gen, LISTING):
        quote(p, s_)
    low = text(p)[0].lower()
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical")
    assert not re.search(r"e-?commerce|streaming", low), (fy, "a 10-K that names e-commerce or streaming")
    clouds = [l for l in text(p)[1] if "cloud" in l.lower()]
    assert (not clouds) if fy < 2015 else (all("Cloud Computing Arrangement" in l or "cloud computing" in l for l in clouds)), (fy, clouds)
    offs = [l for l in text(p)[1] if "offshore" in l.lower()]
    assert all(l.startswith(OFFSHORE12 + " |") for l in offs) and len(offs) == (1 if fy < 2015 else 0), (fy, offs)
    m = DIVQ.search(text(p)[0])
    assert m, (fy, "the declared dividend sentence")
    quote(p, m.group(0))
    # the live themes' readings on the vintage's own words (README, "EXC 2014-2017")
    if fy < 2015:
        quote(p, OFFSHORE12)
    if fy in (2014, 2015):
        quote(p, RESERVES)
        quote(p, TRANSITION)
    if fy == 2013:
        quote(p, UPSTREAM13)
    if fy >= 2015:
        quote(p, CLOUD_STD)
    if fy == 2016:
        quote(p, SOLD)
        assert RESERVES not in text(p)[0]
    reads = {"OFFSHORE": (f"out of scope: scoped to IT services; the 10-K's one 'offshore' is '{OFFSHORE12}', a line of the 2012 merger "
                          "commitments' costs" if fy < 2015 else "out of scope: scoped to IT services; the 10-K does not contain the word"),
             "CLOUD": ("out of scope: scoped to on-premise IT; the 10-K does not contain the word cloud" if fy < 2015 else
                       f"out of scope: scoped to on-premise IT; the 10-K's cloud words are an accounting standard ('{CLOUD_STD}')"),
             "ECOMMERCE": "out of scope: scoped to physical retail and distribution; the 10-K names neither e-commerce nor online retail",
             "STREAMING": "out of scope: scoped to linear and pay television; the 10-K does not contain the word streaming",
             "ENERGY_TRANSITION": (f"in scope: '{RESERVES}' (Generation's Upstream natural gas and oil reserves), and of climate "
                                   f"policy, '{TRANSITION}'" if fy in (2014, 2015) else
                                   f"out of scope: '{SOLD}' (the 10-K; Exelon holds no oil, gas or coal reserves or refining after it)"
                                   if fy == 2016 else
                                   "in scope while Generation holds its Upstream natural gas properties (not yet live)")}
    # the years: the ten fiscal years to the latest one (from 2006 to FY2015, then 2007-2016), this 10-K's five where it prints them
    # (its statement's three for the FY2016 shares), the rest carried from the latest earlier vintage
    first = max(2006, fy - 9)
    keep = [y for y in cols if y >= first]
    carried = [y for y in range(first, fy + 1) if y not in keep]
    sh_keep = [y for y in (cols if sh else shdr) if y >= first]
    sh_carried = [y for y in range(first, fy + 1) if y not in sh_keep]
    eps_n = {**{str(y): prev["eps_normalized"][str(y)] for y in carried}, **{str(y): cont[cols.index(y)] for y in keep}}
    revb = {**{str(y): prev["revenue_usd_b"][str(y)] for y in carried}, **{str(y): round(rev[cols.index(y)] / 1000, 3) for y in keep}}
    shm = {**{str(y): prev["diluted_shares_m"][str(y)] for y in sh_carried},
           **{str(y): (sh[cols.index(y)] if sh else ssh[shdr.index(y)]) for y in sh_keep}}
    carried_from = {str(y): prev.get("carried_from", {}).get(str(y), prev["sources"][0]) for y in sorted(set(carried) | set(sh_carried))}
    tests = "; ".join(TESTS[str(y)] for y in range(2013, fy + 1) if y != 2016)
    norm = prev["normalization"] if fy == 2013 else V[-1]["normalization"].rsplit("; FY13 kept", 1)[0]
    if fy == 2016:      # 2006 leaves the ten years, and its test with it
        a_, b_ = norm.split("; FY2006 kept: ", 1)
        norm = a_ + "; FY07 kept" + b_.split("; FY07 kept", 1)[1]
        assert "FY2006" not in norm and "2006" not in norm, norm
    norm = norm + "; " + tests
    v = {"published": NEW_SOURCES[sid]["published"], "sources": [sid] + sorted(set(carried_from.values()), key=lambda x: int(x[2:])),
         "company": "Exelon Corporation", "exchange": "NYSE", "symbol": "EXC",
         "business_line": BUSINESS16 if fy == 2016 else BUSINESS12,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(first, fy + 1)},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(eps_n.items())),
         "eps_first_excluded": prev["eps_first_excluded"] if first == 2006 else {},
         "revenue_usd_b": dict(sorted(revb.items())), "diluted_shares_m": dict(sorted(shm.items())),
         "carried_from": carried_from,
         "shares_note": ("average shares of common stock outstanding, diluted, millions (the selected financial data" +
                         (")" if sh else "; the FY2016 10-K's Item 6 prints none, so 2014-2016 from its statement of operations)")),
         "normalization": norm,
         "pe_window_start": "2006-01-01",
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi5[0]:,.0f}M / operating revenues ${rev[0]:,.0f}M (selected data)",
         "check_pretax_margin": mg(pti[0], srev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / operating revenues ${srev[0]:,.0f}M",
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(nuclear fuel, the utilities' delivery systems and generation)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share)"
                              + (f" and treasury stock purchased ${-buy[0]:,.0f}M" if rbuy else "; no treasury stock purchased")),
         "dividend_annual": round(float(m.group(2)) * 4, 3),
         "dividend_note": (f"${float(m.group(2)):.4g} a quarter declared {m.group(1)}, ${float(m.group(2)) * 4:.2f} a year (the "
                           f"FY{fy % 100:02d} 10-K)"),
         "groups": [["ComEd", round(cv[0] / 1000, 3), round((cv[0] / cv[1] - 1) * 100, 1)],
                    ["PECO", round(pv[0] / 1000, 3), round((pv[0] / pv[1] - 1) * 100, 1)],
                    ["Generation, BGE" + (", PHI" if fy == 2016 else "") + " and other (net of the intercompany sales)",
                     round((rev[0] - cv[0] - pv[0]) / 1000, 3),
                     round(((rev[0] - cv[0] - pv[0]) / (rev[1] - cv[1] - pv[1]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues by registrant (the selected data: ComEd's and PECO's own, the rest of "
                          "Exelon's total)"),
         "margin_signal_name": "EPS growth (GAAP)",
         "kind": "DURABLE",
         "kind_text": "A utility services holding company (merchant nuclear generation with regulated electric and gas delivery)",
         "why": (f"'{hold}' '{gen}' (the FY{fy} 10-K's own words; no Exelon 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "theme_note": (f"no Exelon 10-K of FY2009-FY{fy} contains the word cloud" if fy < 2015 else
                        f"the FY{fy} 10-K's cloud words are an accounting standard ('{CLOUD_STD}')")
         + (f"; the FY{fy} 10-K's one 'offshore' is '{OFFSHORE12}', a line of the 2012 merger commitments' costs" if fy < 2015 else ""),
         "theme_reads": reads,
         "rows": [text(p)[1][hdr], rrev, roi5, rcont, rdps] + ([rsh] if rsh else []) + [rcv, rpv, rsrev, rpti, rtax, rssh, rocf, rcapex,
                                                                                         rdivp] + ([rbuy] if rbuy else [])}
    if fy in (2014, 2015):
        v.update(reserves_quote=RESERVES, transition_quote=TRANSITION)
    if fy == 2016:
        v["eps_excluded"] = {"2016": next(p_["fy_actual"]["excluded"] for p_ in PRINTS if p_["q"] == 4 and p_["fy"] == 2016)}
    # the Q4 release's full year equals the 10-K's (EPS, diluted shares)
    qa = next(p_["fy_actual"] for p_ in PRINTS if p_["q"] == 4 and p_["fy"] == fy)
    assert qa["eps_gaap"] == cont[0] and qa["diluted_shares_m"] == ssh[0], (fy, qa, cont[0], ssh[0])
    V.append(v)
    prev = v
assert V[-1]["eps_normalized"] == {"2007": 4.03, "2008": 4.10, "2009": 4.09, "2010": 3.87, "2011": 3.75, "2012": 1.42, "2013": 2.00,
                                   "2014": 1.88, "2015": 2.54, "2016": 1.22}, V[-1]["eps_normalized"]

# ── EPS guides: every 2014-2017 range is adjusted (non-GAAP) operating EPS, display only (no filing gives a GAAP range) ──
GUIDES = [  # (sid, acc, doc, file pattern, fy, range, quote)
    ("EX52", "0001193125-14-037938", "Q4 2013 release", "EX-99.1__*.rows.txt", 2014, [2.25, 2.55],
     "Exelon introduced a guidance range for 2014 adjusted (non-GAAP) operating earnings of $2.25 to $2.55 per share."),
    ("EX55", "0001193125-14-386089", "Q3 2014 release", "EX-99.1__*.rows.txt", 2014, [2.30, 2.50],
     "we are narrowing our full-year operating earnings guidance to $2.30 to $2.50 per share"),
    ("EX56", "0001193125-15-048339", "Q4 2014 release", "EX-99.1__*.rows.txt", 2015, [2.25, 2.55],
     "Exelon introduced a guidance range for 2015 adjusted (non-GAAP) operating earnings of $2.25 to $2.55 per share."),
    ("EX58", "0001193125-15-267135", "Q2 2015 release", "EX-99.1__*.rows.txt", 2015, [2.35, 2.55],
     "we are narrowing our full-year operating earnings guidance to $2.35 to $2.55 per share"),
    ("EX59", "0001193125-15-359142", "Q3 2015 release", "EX-99.1__*.rows.txt", 2015, [2.40, 2.60],
     "we are raising our full-year operating earnings guidance range to $2.40 to $2.60 per share"),
    ("EX60", "0001193125-16-448479", "Q4 2015 release", "EX-99.1__*.rows.txt", 2016, [2.40, 2.70],
     "Exelon introduced a guidance range for 2016 adjusted (non-GAAP) operating earnings of $2.40 to $2.70 per share."),
    ("EX63", "0001193125-16-747307", "Q3 2016 release", "EX-99.1__*.rows.txt", 2016, [2.55, 2.75],
     "For the full year, we are raising our guidance from $2.55 to $2.75 per share"),
    ("EX64", "0001193125-17-033925", "Q4 2016 release", "EX-99.1__*.rows.txt", 2017, [2.50, 2.80],
     "Exelon introduced a guidance range for 2017 Adjusted (non-GAAP) Operating Earnings of $2.50 to $2.80 per share."),
    ("EX66", "0001193125-17-245039", "Q2 2017 release", "EX-99.1__*.rows.txt", 2017, [2.50, 2.80],
     "Reaffirming full year 2017 Adjusted Operating Earnings guidance of $2.50 to $2.80 per share"),
    ("EX67", "0001628280-17-010601", "Q3 2017 release", "EX-99.1__*.rows.txt", 2017, [2.55, 2.75],
     "Narrowing guidance range for full year 2017 Adjusted (non-GAAP) Operating Earnings from $2.50 - $2.80 per share to $2.55 - "
     "$2.75 per share"),
]
G = []
for gsid, gacc, doc, pat, gfy, rng, q_ in GUIDES:
    G.append({"fy": gfy, "published": NEW_SOURCES[gsid]["published"], "source": gsid, "doc": doc, "basis": "adjusted",
              "eps_guide": rng, "quote": quote(path(gacc, pat), q_)})
# no filing of 2014-2017 gives a GAAP EPS range for any year: every earnings release and its slides (exhibit 99.2), and every Item 7.01
# exhibit, searched; the slides' 'GAAP to Operating Adjustments' page lists the excluded items only (asserted, quoted below)
EX_ALL = sorted(set(glob.glob(os.path.join(SP, "eightk", "*", "EX-99*.rows.txt"))))
for f_ in EX_ALL:
    acc_ = os.path.basename(os.path.dirname(f_))
    if not (START <= ROWS[acc_][0] <= CUT):
        continue
    t_ = text(f_)[0]
    assert not re.search(r"estimates GAAP earnings|GAAP earnings guidance|GAAP EPS (guidance|range) of", t_), (acc_, "a GAAP EPS range")
SLIDE = path("0001193125-16-448479", "EX-99.2__*.rows.txt")
GAAP_TO_OP = quote(SLIDE, "Exelon’s 2016 adjusted (non-GAAP) operating earnings excludes the earnings effects of the following: – "
                          "Mark-to-market adjustments from economic hedging activities – Unrealized gains and losses from NDT fund "
                          "investments to the extent not offset by contractual accounting as described in the notes to the consolidated "
                          "financial statements")

# ── dividends: the $0.318 quarterly rate, from the first filing that states it as declared (the Q4 2015 release's revised policy and
# the Q1 2016 slides' 2.5% a year are intentions); $0.3275 is the FY2016 10-K's own sentence (the vintage's) ──
DQ = ("Exelon’s Board of Directors declared the second quarter 2016 dividends of $0.318 per share each on Exelon’s common stock and is "
      "payable on June 10, 2016.")
DIV_NEW = [{"published": NEW_SOURCES["EX68"]["published"], "quarterly": 0.318, "source": "EX68",
            "note": f"$0.318 a quarter, $1.27 a year: '{quote(path('0001193125-16-585702', '10-Q__*.rows.txt'), DQ)}' (the Q1 2016 10-Q)"}]
POLICY16 = quote(path("0001193125-16-448479", "EX-99.1__*.rows.txt"),
                 "Exelon’s Board of Directors declared a first quarter 2016 dividend of $0.31 per share and approved a revised dividend "
                 "policy.")

# ── assemble: every earlier fact unchanged, the new ones appended ──
f["_doc"] = ("Point-in-time fact sheet for EXC retrospectives (retro/build_exc.py): Exelon Corporation (NYSE: EXC). Generated by "
             "retro/generators/exc/gen_exc.py (2008-2009), gen_exc_1013.py (2010-2013) and gen_exc_1417.py (2014-2017) from the "
             "company's filings; do not edit by hand. Every value carries its source and the source's publication date (EDGAR's "
             "acceptance time, ET).")
f["sources"].update(NEW_SOURCES)
f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["dividends"] += DIV_NEW
f["eps_guide_basis_1417"] = (f"from 2014 the slides' own words: '{GAAP_TO_OP}' (the Q4 2015 release's exhibit 99.2); no filing of "
                             "2014-2017 gives a GAAP EPS range, so the last full year's GAAP EPS stands")
f["dividend_policy_note_1417"] = (f"'{POLICY16}' (the Q4 2015 release, 2016-02-03): an intention until the Q1 2016 10-Q states the "
                                  "$0.318 declared, so the $0.31 stands to 2016-05-10")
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
ck = A.checklist or os.path.join(SP, "checklist_exc_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: +{len(NEW_SOURCES)} sources, +{len(V)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIV_NEW)} "
      f"dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["release_time"][-30:], pr["sales_pct"], pr["opm_bp"], pr["nuc_pct"], pr["dlv_pct"],
          pr["eps_q"], pr["eps_q_prior"], pr["eps_pct"], pr["diluted_shares_m"], pr.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["dividend_annual"],
          v["groups"], v["carried_from"])
for y, t in TESTS.items():
    print(y, t)
print("FY2016 with the CENG non-controlling interest as a one-off:", ALT16_NCI)
