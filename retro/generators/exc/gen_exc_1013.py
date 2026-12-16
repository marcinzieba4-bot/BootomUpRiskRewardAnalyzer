#!/usr/bin/env python3
"""Extend retro/facts/EXC.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_exc.py: only Exelon's consolidated figures and per-share data are read from the combined filings
(Item 6's first table, headed "Exelon", and the statements headed "Exelon Corporation and Subsidiary Companies", each asserted); each
raw figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate,
margin and change is computed, never typed; every quoted sentence is asserted present in its own filing word for word. The release
tables gain a BGE column from the Q1 2012 release (Constellation Energy, BGE's parent, merged into Exelon on 2012-03-12), and the
reconciliation's diluted EPS row changes its label from the Q2 2010 release, so each column and row is located from its own header,
never by position. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the
session scratchpad):

    python3 retro/tools/edgar.py index 1109357 <dir>
    python3 retro/tools/edgar.py fetch 1109357 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/exc/gen_exc_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/EXC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_exc_1013.json

--facts-in is the 2008-2009 sheet gen_exc.py writes (default: retro/facts/EXC.json, which must then hold 2008-2009 only). What the
batch reads and decides is in retro/README.md, "EXC 2010-2013". Later ranges append the same way (a gen_exc_1417.py reading this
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
START, CUT = "2010-01-01", "2013-12-31"
CIK = 1109357
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EXC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "EXC.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
K = {2009: ("EX26", "0001193125-10-023280"), 2010: ("EX27", "0001193125-11-030543"), 2011: ("EX28", "0001193125-12-049043"),
     2012: ("EX29", "0001193125-13-069749")}
for fy, (sid, acc) in K.items():
    src(sid, acc, f"Exelon Corporation FY{fy} 10-K", f"history vintage FY{fy}; the 'why'; the live themes' words")
DK = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in K.items()}

# ── the earnings releases (the prints) ──────────────────────────────────────────────────────────────────────────────────────────
REL = [("EX30", "0001193125-10-010258", "Q4 2009", 2009, 4, "Jan 22", "Q1 print (late April)"),
       ("EX31", "0001193125-10-090877", "Q1 2010", 2010, 1, "Apr 23", "Q2 print (late July)"),
       ("EX32", "0001193125-10-163374", "Q2 2010", 2010, 2, "Jul 22", "Q3 print (late October)"),
       ("EX33", "0001193125-10-234180", "Q3 2010", 2010, 3, "Oct 22", "Q4 print (late January)"),
       ("EX34", "0001193125-11-014372", "Q4 2010", 2010, 4, "Jan 26", "Q1 print (late April)"),
       ("EX35", "0001193125-11-110725", "Q1 2011", 2011, 1, "Apr 27", "Q2 print (late July)"),
       ("EX36", "0001193125-11-198057", "Q2 2011", 2011, 2, "Jul 27", "Q3 print (late October)"),
       ("EX37", "0001193125-11-281264", "Q3 2011", 2011, 3, "Oct 26", "Q4 print (late January)"),
       ("EX38", "0001193125-12-022629", "Q4 2011", 2011, 4, "Jan 25", "Q1 print (late April or early May)"),
       ("EX39", "0001193125-12-210097", "Q1 2012", 2012, 1, "May 4", "Q2 print (late July or early August)"),
       ("EX40", "0001193125-12-327276", "Q2 2012", 2012, 2, "Aug 1", "Q3 print (late October or early November)"),
       ("EX41", "0001193125-12-445186", "Q3 2012", 2012, 3, "Nov 1", "Q4 print (late January or early February)"),
       ("EX42", "0001193125-13-042252", "Q4 2012", 2012, 4, "Feb 7", "Q1 print (late April or early May)"),
       ("EX43", "0001193125-13-189856", "Q1 2013", 2013, 1, "May 1", "Q2 print (late July)"),
       ("EX44", "0001193125-13-311511", "Q2 2013", 2013, 2, "Jul 31", "Q3 print (late October)"),
       ("EX45", "0001193125-13-417024", "Q3 2013", 2013, 3, "Oct 30", "Q4 print (late January or early February)")]
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Exelon {qtr} earnings (8-K exhibit 99.1)", f"the {qtr} print" + (" and its full year" if qn == 4 else ""))
MON_RE = r"(March 31|June 30|September 30|December 31)"
CONSTELLATION = "(a) | Includes financial results for Constellation Energy including BGE, beginning on March 12, 2012, the date the acquisition was completed."


def consolidating(p, period, fy):
    """Operating revenues and operating income, Exelon consolidated (the consolidating statement's last column, headed Exelon
    Consolidated; a BGE column from the Q1 2012 release)."""
    k = line_at(p, rf"^{period} Months Ended {MON_RE}, {fy}( \([a-z]\))?$")
    j = next(j for j in (1, 2) if text(p)[1][k + j].startswith("Generation | ComEd | PECO |"))
    hdr = cells_of(text(p)[1][k + j])
    assert re.fullmatch(r"Exelon ?Consolidated", hdr[-1]), (p, hdr)
    n = len(hdr)
    rv, rr, _ = row(p, "Operating revenues", start=k, stop=k + 25, n=n)
    oi, ro, _ = row(p, r"Operating income( \(loss\))?", start=k, stop=k + 25, n=n)
    return rv[-1], oi[-1], [text(p)[1][k], text(p)[1][k + j], rr, ro]


def recon(p, period, fy):
    """GAAP and adjusted (non-GAAP) diluted EPS and the diluted share counts (current, year-ago) from the reconciliation of adjusted
    operating earnings to GAAP for Exelon: the EPS row is 'Income from continuing operations' (Q4 2009) or 'Net income' (Q1 2010) under
    'Diluted:' or 'Diluted' with six figures (from the Q2 2010 release); the share row is 'Diluted' with four."""
    k = line_at(p, rf"^{period} Months Ended ?{MON_RE}, {fy}( \(a\))? \| {period} Months Ended ?{MON_RE}, {fy - 1}( \(a\))?$")
    assert any(re.match(r"GAAP ?\([a-z]\) \| Adjustments \|", text(p)[1][k + j]) for j in (1, 2)), (p, k)
    lines = text(p)[1]
    kd = next((j for j in range(k, k + 50) if lines[j] == "Diluted:"), None)
    if kd is not None:
        e, re_, _ = row(p, r"Income( \(loss\))? from continuing operations|Net income", start=kd, stop=kd + 2, n=6)
    else:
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


# the one-off tests on each Q4 release's twelve-month adjustment lines: the marks (economic hedging, the trust funds' unrealized
# results), the synthetic fuel investments' own earnings and, from 2012, the purchase accounting's amortization of the acquired
# Constellation commodity contract intangibles and of the fair value of certain debt are recurring (the NEE, AEP and D readings; the
# AVGO, PFE, V and TMO rule for acquired intangibles), so they are left out of the sums
RECURRING = (r"Mark-to-market", r"Investments in synthetic fuel-producing facilities", r"Unrealized (gains|losses|\(gains\) losses)",
             r"Amortization of commodity contract intangibles", r"Amortization of the fair value of certain debt")
AMORT = (r"Amortization of commodity contract intangibles", r"Amortization of the fair value of certain debt")


def one_off(adj, col, gaap, adjusted, total, recurring=RECURRING):
    """(net listed one-offs per share as charges positive, the year's EPS without them): the releases sign the lines as add-backs (a
    charge positive: the total is adjusted less GAAP)."""
    assert abs((adjusted - gaap) - total) < 0.011, (gaap, adjusted, total)
    net = round(sum(v[col] for lab, v in adj.items() if not any(re.match(r_, lab) for r_ in recurring)), 2)
    return net, round(gaap + net, 2)


PRINTS, TESTS, ADJ12 = [], {}, {}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    r0, o0, rows0 = consolidating(p, "Three", fy)
    r1, o1, rows1 = consolidating(p, "Three", fy - 1)
    e, s, rowse, kr = recon(p, "Three", fy)
    ks = line_at(p, r"^Exelon Generation Statistics$")
    hq = next(text(p)[1][j] for j in range(ks + 1, ks + 5) if re.match(r"^(Dec|Sept?|Jun|Mar)\. \d+, \d{4}( \(a\))? \|", text(p)[1][j]))
    assert len(cells_of(hq)) == 5, (qtr, hq)
    nv, rn, kn = row(p, r"Nuclear|Total Nuclear Generation", start=ks, stop=ks + 12, n=5)
    cs = line_at(p, r"^ComEd (Sales )?Statistics$")
    assert text(p)[1][cs + 1].startswith("Three Months Ended"), (qtr, "ComEd's first table is the quarter's")
    cvals, rc, _ = row(p, r"Total Retail", start=cs, stop=cs + 40, lead=2)
    ps = line_at(p, r"^PECO (Sales )?Statistics$")
    assert text(p)[1][ps + 1].startswith("Three Months Ended"), (qtr, "PECO's first table is the quarter's")
    pvals, rp, _ = row(p, r"Total (Electric )?Retail", start=ps, stop=ps + 40, lead=2)
    assert 60000 > cvals[0] > 15000 and 15000 > pvals[0] > 7000, (qtr, cvals, pvals, "ComEd's and PECO's electric retail GWh")
    raw = {"rev_m": r0, "rev_prior_m": r1, "oi_m": o0, "oi_prior_m": o1, "nuc_gwh": nv[0], "nuc_prior_gwh": nv[4],
           "comed_gwh": cvals[0], "comed_prior_gwh": cvals[1], "peco_gwh": pvals[0], "peco_prior_gwh": pvals[1],
           "eps_q": e[0], "eps_q_prior": e[3], "eps_adj_q": e[2], "eps_adj_q_prior": e[5], "dil_sh_m": s[0]}
    dl0, dl1 = cvals[0] + pvals[0], cvals[1] + pvals[1]
    merged = ""
    if (fy, qn) >= (2012, 1):
        # Constellation Energy (with BGE) is in the figures from the merger's completion on 2012-03-12, as each release states
        q_c = next(l for l in text(p)[1] if re.match(r"^\([a-z]\) \| Includes financial results for Constellation( Energy including| and) BGE", l))
        quote(p, q_c)
        merged = f"; Constellation Energy, BGE included, from 2012-03-12 as published ('{q_c.split(' | ', 1)[1]}')"
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": NEW_SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": NEW_SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenue_oi": rows0 + rows1, "eps_shares": rowse, "nuclear": [hq, rn], "comed": rc, "peco": rp},
        "sales_b": round(r0 / 1000, 3), "sales_pct": g1(r1, r0), "opm": mg(o0, r0),
        "opm_bp": round((mg(o0, r0) - mg(o1, r1)) * 100, 1),
        "nuc_pct": g1(nv[4], nv[0]), "dlv_pct": g1(dl1, dl0),
        "eps_q": e[0], "eps_q_prior": e[3], "eps_pct": g1(e[3], e[0]), "diluted_shares_m": s[0],
        "sales_note": (f"operating revenues ${r0:,.0f}M vs ${r1:,.0f}M, operating income ${o0:,.0f}M vs ${o1:,.0f}M (the release's "
                       f"consolidating statements of operations{merged})"),
        "nuc_note": f"Generation's nuclear supply {nv[0]:,.0f} vs {nv[4]:,.0f} GWh ('{cells_of(rn)[0]}')",
        "dlv_note": (f"ComEd's and PECO's total retail electric deliveries {dl0:,.0f} vs {dl1:,.0f} GWh (ComEd {cvals[0]:,.0f} vs "
                     f"{cvals[1]:,.0f}, PECO {pvals[0]:,.0f} vs {pvals[1]:,.0f}" + ("; BGE's are not in the signal" if merged else "")
                     + ")"),
        "eps_note": f"GAAP {usd(e[0])} vs {usd(e[3])} diluted (adjusted (non-GAAP) operating {usd(e[2])} vs {usd(e[5])})",
        "next_print": nxt, "source_title": NEW_SOURCES[sid]["title"]}
    if qn == 4:      # the release's full year, until the 10-K (accepted about two weeks later)
        ey, sy, rowsy, ky = recon(p, "Twelve", fy)
        ry, oy, rowsr = consolidating(p, "Twelve", fy)
        rp_, op_, _ = consolidating(p, "Twelve", fy - 1)
        adj, tot = adj_lines(p, ky, 2)
        assert abs(sum(v[0] for v in adj.values()) - tot[0]) < 0.011, (fy, adj, tot)
        net, x = one_off(adj, 0, ey[0], ey[2], tot[0])
        assert ey[0] > x / 2 and (net >= 0 or ey[0] < 2 * x), (fy, "a year near the one-off tests", net, x)
        amort = round(sum(v[0] for lab, v in adj.items() if any(re.match(r_, lab) for r_ in AMORT)), 2)
        ADJ12[fy] = (adj, ey, net, x, amort)
        TESTS[str(fy)] = (f"FY{fy % 100:02d} kept: GAAP ${ey[0]:.2f} against net listed one-offs of ${net:.2f} a share (the {fy} items "
                          f"the {qtr} release lists, the recurring marks"
                          + (" and the purchase accounting's amortization (the commodity contract intangibles and the fair value of "
                             f"certain debt, ${amort:.2f})" if amort else "")
                          + f" left out), ${x:.2f} without them: neither the AAPL FY2002 test nor its mirror is met")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ey[0], "eps_gaap": ey[0],
                           "revenue_usd_b": round(ry / 1000, 3), "diluted_shares_m": sy[0],
                           "sales_growth": round((ry / rp_ - 1) * 100, 1),
                           "normalization_note": (f"FY{fy % 100:02d} GAAP diluted EPS ${ey[0]:.2f} (adjusted (non-GAAP) operating "
                                                  f"${ey[2]:.2f}), operating revenues ${ry:,.0f}M and {sy[0]:.0f} million diluted "
                                                  f"shares from the {qtr} release until the 10-K; " + TESTS[str(fy)]),
                           "rows": rowsy + rowsr}
    PRINTS.append(pr)
assert [p["eps_q"] for p in PRINTS if p["q"] == 4] == [0.88, 0.79, 0.91, 0.44], "the Q4 releases' GAAP quarters"
# the nuclear supply row leaves out the Constellation Energy Nuclear Group plants held through an equity method investment (README)
quote(path("0001193125-13-042252", "EX-99.1__*.rows.txt"), "(b) | Includes the proportionate share of output where Generation has an "
      "undivided ownership interest in jointly-owned generating plants and does not include ownership through equity method "
      "investments (e.g. CENG).")
assert ADJ12[2012][1][0] == 1.42 and ADJ12[2012][4] == 0.92, ADJ12[2012]

# FY2012 read the other way (the amortization as a one-off): the sensitivity, not the encoding (README, "EXC 2010-2013")
_a, _e, _n, _x, _am = ADJ12[2012]
ALT12 = one_off(_a, 0, _e[0], _e[2], round(sum(v[0] for v in _a.values()), 2),
                recurring=tuple(r_ for r_ in RECURRING if r_ not in AMORT))
assert _e[0] < ALT12[1] / 2, ("with the amortization as a one-off FY2012 fails the AAPL FY2002 test", ALT12)

# ── the history vintages: FY2009-FY2012 ───────────────────────────────────────────────────────────────────────────────────────────
BUSINESS = old["history_vintages"][-1]["business_line"]
BUSINESS12 = ("a utility services holding company: Exelon Generation (the nation's largest nuclear fleet with fossil, hydro and "
              "renewable units, wholesale marketing and competitive retail supply, Constellation's from the 2012 merger), ComEd "
              "(electric delivery in northern Illinois), PECO (electric and gas delivery in southeastern Pennsylvania) and BGE "
              "(electric and gas delivery in central Maryland)")
WHY = {2009: ("Exelon, a utility services holding company, operates through its principal subsidiaries—Generation, ComEd and PECO—as "
              "described below, each of which is treated as an operating segment by Exelon.",
              "Generation’s business consists of its owned and contracted electric generating facilities, its wholesale energy "
              "marketing operations and its competitive retail supply operations."),
       2011: ("Exelon, incorporated in Pennsylvania in February 1999, is a utility services holding company engaged, through its "
              "principal subsidiaries, Generation, in the energy generation business, and ComEd and PECO, in the energy delivery "
              "businesses discussed below.",
              "Generation’s business consists of its owned and contracted electric generating facilities, its wholesale energy "
              "marketing operations and its competitive retail supply operations."),
       2012: ("Exelon, incorporated in Pennsylvania in February 1999, is a utility services holding company engaged, through its "
              "principal subsidiary, Generation, in the energy generation business, and through its principal subsidiaries ComEd, "
              "PECO and BGE, in the energy delivery businesses discussed below.",
              "Generation’s integrated business consists of its owned and contracted electric generating facilities and investments "
              "in generation ventures that are marketed through its leading customer-facing activities.")}
WHY[2010] = (WHY[2009][0].replace("an operating segment", "a reportable segment"), WHY[2009][1])
LISTING = "Exelon’s common stock is listed on the New York Stock Exchange."
DIVQ = re.compile(r"On (\w+ \d+, \d{4}),? the Exelon Board of Directors declared a (?:first quarter \d{4} )?regular quarterly dividend "
                  r"of \$(0\.\d+) per share on Exelon’s common stock")
OFFSHORE12 = "State funding for offshore wind development projects"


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
    rev, rrev, _ = row(p, "Operating revenues", start=k0)
    oi5, roi5, _ = row(p, "Operating income", start=k0)
    cont, rcont, _ = row(p, "Income from continuing operations", start=k0, after=r"^Earnings per average common share \(diluted\):")
    dps, rdps, _ = row(p, "Dividends per common share", start=k0)
    sh, rsh, _ = row(p, r"Average shares of common stock outstanding—\s?diluted", start=k0)
    kc = line_at(p, r"^ComEd$", k0 + 5)
    cv, rcv, _ = row(p, "Operating revenues", start=kc)
    kp = line_at(p, r"^PECO$", kc + 5)
    pv, rpv, _ = row(p, "Operating revenues", start=kp)
    ks = stmt_anchor(p, r"Consolidated Statements of Operations( and Comprehensive Income)?")
    shdr = years_of(text(p)[1][line_at(p, r"(?i)^\(?in millions[^|]*\| 20", ks)])
    assert shdr == [fy, fy - 1, fy - 2], (fy, shdr)
    srev, rsrev, _ = row(p, "Operating revenues", start=ks)
    pti, rpti, _ = row(p, r"Income (from continuing operations )?before income taxes", start=ks)
    tax, rtax, _ = row(p, "Income taxes", start=ks)
    kc2 = stmt_anchor(p, "Consolidated Statements of Cash Flows")
    ocf, rocf, _ = row(p, "Net cash flows provided by operating activities", start=kc2)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc2)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc2)
    try:
        buy, rbuy, _ = row(p, "Purchase of treasury stock", start=kc2, stop=kc2 + 60)
    except (AssertionError, StopIteration):
        buy, rbuy = [0.0], None
    assert srev[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    hold, gen = WHY[fy]
    for s_ in (hold, gen, LISTING):
        quote(p, s_)
    low = text(p)[0].lower()
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical")
    assert "cloud" not in low, (fy, "a 10-K that names the cloud")
    offs = [l for l in text(p)[1] if "offshore" in l.lower()]
    assert len(offs) == (1 if fy == 2012 else 0) and all(l.startswith(OFFSHORE12 + " |") for l in offs), (fy, offs)
    if fy == 2012:
        quote(p, OFFSHORE12)
    m = DIVQ.search(text(p)[0])
    assert m, (fy, "the declared dividend sentence")
    quote(p, m.group(0))
    # the years from 2006 (the history's first): this 10-K's five where it prints them, the rest carried from the latest earlier
    # vintage that reports them (each year from the latest filing that reports it)
    keep = [y for y in cols if y >= 2006]
    carried = [y for y in range(2006, fy + 1) if y not in keep]
    eps_n = {**{str(y): prev["eps_normalized"][str(y)] for y in carried}, **{str(y): cont[cols.index(y)] for y in keep}}
    revb = {**{str(y): prev["revenue_usd_b"][str(y)] for y in carried}, **{str(y): round(rev[cols.index(y)] / 1000, 3) for y in keep}}
    shm = {**{str(y): prev["diluted_shares_m"][str(y)] for y in carried}, **{str(y): sh[cols.index(y)] for y in keep}}
    carried_from = {str(y): prev.get("carried_from", {}).get(str(y), prev["sources"][0]) for y in carried}
    # FY2012's revenue rows in the FY2012 10-K revise FY2011's (19,063 against 18,924): each year from the latest 10-K that reports it
    tests = "; ".join(TESTS[str(y)] for y in range(2009, fy + 1))
    norm = prev["normalization"] if fy == 2009 else V[-1]["normalization"].rsplit("; FY09 kept", 1)[0]
    if fy == 2012:
        norm = norm.replace("and the nuclear decommissioning trust funds' unrealized gains and losses, so it is never used",
                            "and the nuclear decommissioning trust funds' unrealized gains and losses, and from 2012 the purchase "
                            "accounting's amortization of the acquired Constellation commodity contract intangibles and of the fair "
                            "value of certain debt (acquired intangibles: the AVGO, PFE, V and TMO rule), so it is never used")
        assert "from 2012 the purchase" in norm
    norm = norm + "; " + tests
    grp_rest = "Generation, BGE and other (net of the intercompany sales)" if fy == 2012 else \
        "Generation and other (net of its sales to ComEd and PECO)"
    v = {"published": NEW_SOURCES[sid]["published"], "sources": [sid] + sorted(set(carried_from.values()), key=lambda x: int(x[2:])),
         "company": "Exelon Corporation", "exchange": "NYSE", "symbol": "EXC",
         "business_line": BUSINESS12 if fy == 2012 else BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(2006, fy + 1)},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(eps_n.items())),
         "eps_first_excluded": prev["eps_first_excluded"],
         "revenue_usd_b": dict(sorted(revb.items())), "diluted_shares_m": dict(sorted(shm.items())),
         "carried_from": carried_from,
         "shares_note": "average shares of common stock outstanding, diluted, millions (the selected financial data)",
         "normalization": norm,
         "pe_window_start": "2006-01-01",
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi5[0]:,.0f}M / operating revenues ${rev[0]:,.0f}M (selected data)",
         "check_pretax_margin": mg(pti[0], srev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income {'from continuing operations ' if fy < 2012 else ''}before income taxes "
                               f"${pti[0]:,.0f}M / operating revenues ${srev[0]:,.0f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(nuclear fuel, the utilities' delivery systems and generation)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share)"
                              + (f" and treasury stock purchased ${-buy[0]:,.0f}M" if rbuy else "; no treasury stock purchased")),
         "dividend_annual": round(float(m.group(2)) * 4, 3),
         "dividend_note": (f"${float(m.group(2)):.3g} a quarter declared {m.group(1)}, ${float(m.group(2)) * 4:.2f} a year (the "
                           f"FY{fy % 100:02d} 10-K)"),
         "groups": [["ComEd", round(cv[0] / 1000, 3), round((cv[0] / cv[1] - 1) * 100, 1)],
                    ["PECO", round(pv[0] / 1000, 3), round((pv[0] / pv[1] - 1) * 100, 1)],
                    [grp_rest, round((rev[0] - cv[0] - pv[0]) / 1000, 3),
                     round(((rev[0] - cv[0] - pv[0]) / (rev[1] - cv[1] - pv[1]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues by registrant (the selected data: ComEd's and PECO's own, the rest of "
                          "Exelon's total)"),
         "margin_signal_name": "EPS growth (GAAP)",
         "kind": "DURABLE",
         "kind_text": "A utility services holding company (merchant nuclear generation with regulated electric and gas delivery)",
         "why": (f"'{hold}' '{gen}' (the FY{fy} 10-K's own words; no Exelon 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "theme_note": (f"no Exelon 10-K of FY2009-FY{fy} contains the word cloud"
                        + (f"; the FY2012 10-K's one 'offshore' is '{OFFSHORE12}', a line of its merger commitments' costs"
                           if fy == 2012 else "")),
         "rows": [text(p)[1][hdr], rrev, roi5, rcont, rdps, rsh, rcv, rpv, rsrev, rpti, rtax, rocf, rcapex, rdivp]
         + ([rbuy] if rbuy else [])}
    # the Q4 release's full year equals the 10-K's (EPS, diluted shares; revenue as the 10-K prints it)
    qa = next(p_["fy_actual"] for p_ in PRINTS if p_["q"] == 4 and p_["fy"] == fy)
    assert qa["eps_gaap"] == cont[0] and qa["diluted_shares_m"] == sh[0], (fy, qa, cont[0], sh[0])
    V.append(v)
    prev = v
assert V[-1]["eps_normalized"] == {"2006": 2.35, "2007": 4.03, "2008": 4.10, "2009": 4.09, "2010": 3.87, "2011": 3.75, "2012": 1.42}, \
    V[-1]["eps_normalized"]

# ── EPS guides: every 2010-2013 range is adjusted (non-GAAP) operating EPS, display only (no filing gives a GAAP range) ──
GUIDES = [  # (sid, acc, doc, file pattern, fy, range, quote)
    ("EX30", "0001193125-10-010258", "Q4 2009 release", "EX-99.1__*.rows.txt", 2010, [3.60, 4.00],
     "Exelon reaffirms its guidance range for 2010 adjusted (non-GAAP) operating earnings of $3.60 to $4.00 per share."),
    ("EX31", "0001193125-10-090877", "Q1 2010 release", "EX-99.1__*.rows.txt", 2010, [3.70, 4.00],
     "Exelon narrowed its guidance range for 2010 adjusted (non-GAAP) operating earnings from $3.60 to $4.00 per share to $3.70 to "
     "$4.00 per share."),
    ("EX32", "0001193125-10-163374", "Q2 2010 release", "EX-99.1__*.rows.txt", 2010, [3.80, 4.10],
     "Exelon raised its guidance range for 2010 adjusted (non-GAAP) operating earnings from $3.70 to $4.00 per share to $3.80 to "
     "$4.10 per share."),
    ("EX33", "0001193125-10-234180", "Q3 2010 release", "EX-99.1__*.rows.txt", 2010, [3.95, 4.10],
     "Exelon revised its guidance range upward for 2010 adjusted (non-GAAP) operating earnings from $3.80 to $4.10 per share to "
     "$3.95 to $4.10 per share."),
    ("EX34", "0001193125-11-014372", "Q4 2010 release", "EX-99.1__*.rows.txt", 2011, [3.90, 4.20],
     "Exelon introduced a guidance range for 2011 adjusted (non-GAAP) operating earnings of $3.90 to $4.20 per share."),
    ("EX35", "0001193125-11-110725", "Q1 2011 release", "EX-99.1__*.rows.txt", 2011, [3.90, 4.20],
     "Exelon reaffirmed a guidance range for 2011 adjusted (non-GAAP) operating earnings of $3.90 to $4.20 per share."),
    ("EX36", "0001193125-11-198057", "Q2 2011 release", "EX-99.1__*.rows.txt", 2011, [4.05, 4.25],
     "Exelon raised its guidance range for 2011 adjusted (non-GAAP) operating earnings to $4.05 to $4.25 per share from $3.90 to "
     "$4.20 per share."),
    ("EX37", "0001193125-11-281264", "Q3 2011 release", "EX-99.1__*.rows.txt", 2011, [4.05, 4.25],
     "Exelon reaffimed its guidance range for 2011 adjusted (non-GAAP) operating earnings of $4.05 to $4.25 per share."),
    ("EX46", "0001193125-12-262623", "8-K of 2012-06-07 (exhibit 99.1)", "EX-99.1__*.rows.txt", 2012, [2.55, 2.85],
     "Expect to deliver full-year 2012 adjusted (non-GAAP) operating EPS within guidance range of $2.55 - $2.85/share"),
    ("EX40", "0001193125-12-327276", "Q2 2012 release", "EX-99.1__*.rows.txt", 2012, [2.55, 2.85],
     "are reaffirming our full-year operating earnings guidance of $2.55 to $2.85 per share."),
    ("EX41", "0001193125-12-445186", "Q3 2012 release", "EX-99.1__*.rows.txt", 2012, [2.75, 2.95],
     "Exelon revised upward its guidance range for 2012 adjusted (non-GAAP) operating earnings to $2.75 to $2.95 per share."),
    ("EX42", "0001193125-13-042252", "Q4 2012 release", "EX-99.1__*.rows.txt", 2013, [2.35, 2.65],
     "Exelon introduced a guidance range for 2013 adjusted (non-GAAP) operating earnings of $2.35 to $2.65 per share."),
    ("EX44", "0001193125-13-311511", "Q2 2013 release", "EX-99.1__*.rows.txt", 2013, [2.35, 2.65],
     "Exelon also reaffirmed its full-year operating earnings guidance of $2.35 - $2.65 per share."),
    ("EX45", "0001193125-13-417024", "Q3 2013 release", "EX-99.1__*.rows.txt", 2013, [2.40, 2.60],
     "we are narrowing our full-year operating earnings guidance range to $2.40 to $2.60 per share."),
]
src("EX46", "0001193125-12-262623", "Exelon 8-K of 2012-06-07 (Item 7.01, exhibit 99.1: the 2012 analyst meeting slides)",
    "FY2012 adjusted (non-GAAP) operating EPS guidance $2.55-2.85 (display only)")
G = []
for gsid, gacc, doc, pat, gfy, rng, q_ in GUIDES:
    G.append({"fy": gfy, "published": NEW_SOURCES[gsid]["published"], "source": gsid, "doc": doc, "basis": "adjusted",
              "eps_guide": rng, "quote": quote(path(gacc, pat), q_)})
# no filing of 2010-2013 gives a GAAP EPS range for any year (asserted over every earnings release and Item 7.01 exhibit read)
for acc in [r[1] for r in REL] + ["0001193125-12-262623"]:
    t_ = text(path(acc, "EX-99.1__*.rows.txt"))[0]
    assert not re.search(r"estimates GAAP earnings|GAAP earnings guidance", t_), (acc, "a GAAP EPS range")

# ── dividends: the $0.31 quarterly rate, from the first filing that states it as approved (the Q4 2012 release's policy is an
# intention: "The second quarter dividend will be based on ..."; the Q1 2013 10-Q states the approval) ──
src("EX47", "0001193125-13-211545", "Exelon Q1 2013 10-Q", "the declared quarterly dividend, $0.31 (from the second quarter of 2013)")
DQ = ("The second quarter 2013 quarterly dividend of $0.31 per share on Exelon’s common stock was approved by the Exelon Board of "
      "Directors on April 23, 2013 and will be paid during the second quarter.")
DIV_NEW = [{"published": NEW_SOURCES["EX47"]["published"], "quarterly": 0.31, "source": "EX47",
            "note": f"$0.31 a quarter, $1.24 a year: '{quote(path('0001193125-13-211545', '10-Q__*.rows.txt'), DQ)}' (the Q1 2013 10-Q)"}]
POLICY = quote(path("0001193125-13-042252", "EX-99.1__*.rows.txt"),
               "Exelon’s Board of Directors declared the first quarter 2013 dividend of $0.525 per share and approved a revised "
               "dividend policy going forward.")

# ── assemble: every earlier fact unchanged, the new ones appended ──
f["_doc"] = ("Point-in-time fact sheet for EXC retrospectives (retro/build_exc.py): Exelon Corporation (NYSE: EXC). Generated by "
             "retro/generators/exc/gen_exc.py (2008-2009) and gen_exc_1013.py (2010-2013) from the company's filings; do not edit by "
             "hand. Every value carries its source and the source's publication date (EDGAR's acceptance time, ET).")
f["sources"].update(NEW_SOURCES)
f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["dividends"] += DIV_NEW
f["dividend_policy_note"] = (f"'{POLICY}' (the Q4 2012 release, 2013-02-07): an intention until the Q1 2013 10-Q states the $0.31 "
                             "approved, so the $0.525 stands to 2013-05-10")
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
ck = A.checklist or os.path.join(SP, "checklist_exc_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: +{len(NEW_SOURCES)} sources, +{len(V)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIV_NEW)} "
      f"dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["opm_bp"], pr["nuc_pct"], pr["dlv_pct"], pr["eps_q"], pr["eps_q_prior"],
          pr["eps_pct"], pr["diluted_shares_m"], pr.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["dividend_annual"],
          v["groups"], v["carried_from"])
for y, t in TESTS.items():
    print(y, t)
print("FY2012 with the amortization as a one-off:", ALT12)
