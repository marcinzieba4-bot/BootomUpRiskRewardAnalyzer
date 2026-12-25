#!/usr/bin/env python3
"""
Generate retro/facts/ALL.json (2008-2009) from The Allstate Corporation's own SEC filings (CIK 899051).

    python3 -I retro/generators/all/gen_all.py --filings <dir> [--out retro/facts/ALL.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 899051 <dir>
    python3 retro/tools/edgar.py fetch 899051 <dir> --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 899051 <dir> --from 1999-01-01 --to 2003-12-31 --forms "DEF 14A"
    python3 retro/tools/edgar.py fetch 899051 <dir> --from 2007-01-01 --to 2009-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A

The annual reports for 1998-2002 are appendices of the proxy statements (the 10-Ks of those years refer to them). Every figure is read from
its own labelled row (kept in the fact), every rate, margin, ratio change and rule-T value is computed here and again by the builder, and
every quotation and row is asserted in its own filing and written to <dir>/checklist_all.json for retro/tools/verbatim.py. No filing accepted
after 2009-12-31 is opened.

Rules (retro/README.md, "ALL"; decided before any ALL model was built or scored):
  - a print is the results release (8-K Item 2.02, exhibit 99), which holds the statement of operations for the quarter and the year-ago
    quarter; the quarter before comes from the release before;
  - EPS: diluted EPS before the cumulative effect of a change in accounting principle, GAAP, each year from the latest filing that reports
    it. The company's operating income per share also removes realized capital gains and losses, which recur: display only (the CB rule);
  - FY2008 is a loss with no figure that leaves out one-offs alone, so it is excluded as the latest year from its own release;
  - the only guide in numbers is a combined ratio range, which feeds nothing: text;
  - rule T over 1997-2006 on CB's signal set, each change from the latest filing published by 2008-01-04 that reports both years.
Extending the sheet: append to SRC, RELEASES, GUIDES, CAPITAL, TENK and the dividends.
"""
import argparse
import glob
import json
import math
import os
import re

CHECK = {}          # file -> the strings verbatim.py must find in it
norm = lambda x: re.sub(r"\s+", " ", x)
AC = "after the close: the next trading day"
DS = "during the session"
DO = "EDGAR gives the date only: treated as before the open"

# id: (accession, folder, document type, published, filed, title, what it supports)
SRC = {
    "AL1": ("0000950131-99-001724", "other", "DEF 14A", "1999-03-25", f"filed 1999-03-25 ({DO})", "Allstate 1999 proxy statement, appendix with the 1998 annual report", "rule T: the 1997 pre-tax margin change"),
    "AL2": ("0000950131-00-002020", "other", "DEF 14A", "2000-03-27", f"filed 2000-03-27 ({DO})", "Allstate 2000 proxy statement, appendix with the 1999 annual report", "1997 diluted shares; rule T: the 1998 pre-tax margin change"),
    "AL3": ("0000912057-01-008198", "other", "DEF 14A", "2001-03-26", f"filed 2001-03-26 ({DO})", "Allstate 2001 proxy statement, appendix with the 2000 annual report", "1998 diluted shares; rule T: the 1999 pre-tax margin change"),
    "AL4": ("0000912057-02-011417", "other", "DEF 14A", "2002-03-25", f"filed 2002-03-25 ({DO})", "Allstate 2002 proxy statement, appendix with the 2001 annual report", "1999 diluted shares; rule T: the 2000 pre-tax margin change"),
    "AL5": ("0001047469-03-010772", "other", "DEF 14A", "2003-03-28", f"accepted 2003-03-28 12:20 ET, {DS}", "Allstate 2003 proxy statement, appendix with the 2002 annual report", "1997-1998 EPS and revenue, 2000 diluted shares; rule T 1997-1999 and the 2001 pre-tax margin change"),
    "AL6": ("0001047469-04-007369", "tenk", "10-K", "2004-03-11", f"accepted 2004-03-10 18:10 ET, {AC}", "Allstate FY2003 10-K", "1999 EPS and revenue, 2001 diluted shares; rule T 2000 and the 2002 pre-tax margin change"),
    "AL7": ("0001047469-05-004614", "tenk", "10-K", "2005-02-25", f"accepted 2005-02-24 16:56 ET, {AC}", "Allstate FY2004 10-K", "2000 EPS and revenue, 2002 diluted shares; rule T 2001 and the 2003 pre-tax margin change"),
    "AL8": ("0001047469-06-002356", "tenk", "10-K", "2006-02-24", f"accepted 2006-02-23 16:14 ET, {AC}", "Allstate FY2005 10-K", "2001 EPS and revenue, 2003 diluted shares, the 2005 hurricanes; rule T 2002 and the 2004 pre-tax margin change"),
    "AL9": ("0001047469-07-001347", "tenk", "10-K", "2007-02-23", f"accepted 2007-02-22 17:15 ET, {AC}", "Allstate FY2006 10-K", "2002-2006 EPS and revenue, 2004-2006 diluted shares, the business and its segments; rule T 2003-2006"),
    "AL10": ("0001104659-07-029179", "eightk", "EX-99", "2007-04-19", f"accepted 2007-04-18 16:36 ET, {AC}", "Allstate Q1 2007 results release (8-K, exhibit 99)", "the $0.38 dividend and Q1 2007 revenues"),
    "AL11": ("0001104659-07-054703", "eightk", "EX-99", "2007-07-19", f"accepted 2007-07-18 18:15 ET, {AC}", "Allstate Q2 2007 results release (8-K, exhibit 99)", "the Q2 2007 print"),
    "AL12": ("0001104659-07-075371", "eightk", "EX-99", "2007-10-18", f"accepted 2007-10-17 17:06 ET, {AC}", "Allstate Q3 2007 results release (8-K, exhibit 99)", "the Q3 2007 print and the 2007 outlook"),
    "AL13": ("0001104659-07-089638", "eightk", "EX-99", "2007-12-19", f"accepted 2007-12-18 17:22 ET, {AC}", "Allstate news release on fourth-quarter catastrophes (8-K, exhibit 99)", "the 2007 outlook"),
    "AL14": ("0001104659-08-005487", "eightk", "EX-99", "2008-01-30", f"accepted 2008-01-29 16:56 ET, {AC}", "Allstate Q4 2007 results release (8-K, exhibit 99)", "the Q4 2007 print, full-year 2007 and the 2008 outlook"),
    "AL15": ("0001047469-08-001846", "tenk", "10-K", "2008-02-28", f"accepted 2008-02-27 17:19 ET, {AC}", "Allstate FY2007 10-K", "2003-2007 EPS and revenue, 2005-2007 diluted shares, the business and its segments, the $2.00 billion repurchase program"),
    "AL16": ("0001104659-08-026173", "eightk", "EX-99", "2008-04-24", f"accepted 2008-04-23 17:30 ET, {AC}", "Allstate Q1 2008 results release (8-K, exhibit 99)", "the Q1 2008 print, the 2008 outlook and the $0.41 dividend"),
    "AL17": ("0001104659-08-040584", "eightk", "EX-99", "2008-06-18", f"accepted 2008-06-18 11:10 ET, {DS}", "Allstate news release on Partnership Marketing Group (8-K, exhibit 99)", "an acquisition (text)"),
    "AL18": ("0001104659-08-047244", "eightk", "EX-99", "2008-07-24", f"accepted 2008-07-23 20:14 ET, {AC}", "Allstate Q2 2008 results release (8-K, exhibit 99)", "the Q2 2008 print and the 2008 outlook"),
    "AL19": ("0001104659-08-065281", "eightk", "EX-99", "2008-10-23", f"accepted 2008-10-22 17:31 ET, {AC}", "Allstate Q3 2008 results release (8-K, exhibit 99)", "the Q3 2008 print and the 2008 outlook"),
    "AL20": ("0001104659-09-004643", "eightk", "EX-99", "2009-01-29", f"accepted 2009-01-28 17:03 ET, {AC}", "Allstate Q4 2008 results release (8-K, exhibit 99)", "the Q4 2008 print, full-year 2008 and the 2009 outlook"),
    "AL21": ("0001047469-09-001878", "tenk", "10-K", "2009-02-26", f"accepted 2009-02-26 15:31 ET, {DS}", "Allstate FY2008 10-K", "2004-2008 EPS and revenue, 2006-2008 diluted shares, the business and its segments, the $0.20 dividend"),
    "AL22": ("0001104659-09-030495", "eightk", "EX-99", "2009-05-08", f"accepted 2009-05-07 16:07 ET, {AC}", "Allstate Q1 2009 results release (8-K, exhibit 99)", "the Q1 2009 print and the 2009 outlook"),
    "AL23": ("0001104659-09-032988", "eightk", "EX-99", "2009-05-15", f"accepted 2009-05-15 15:55 ET, {DS}", "Allstate news release on the Capital Purchase Program (8-K, exhibit 99)", "preliminary approval to participate (text)"),
    "AL24": ("0001104659-09-033614", "eightk", "EX-99", "2009-05-20", f"accepted 2009-05-19 16:37 ET, {AC}", "Allstate news release: quarterly dividend, no participation in the Capital Purchase Program (8-K, exhibit 99)", "the decision not to participate (text)"),
    "AL25": ("0001104659-09-047377", "eightk", "EX-99", "2009-08-06", f"accepted 2009-08-05 16:17 ET, {AC}", "Allstate Q2 2009 results release (8-K, exhibit 99)", "the Q2 2009 print and the 2009 outlook"),
    "AL26": ("0001104659-09-062524", "eightk", "EX-99", "2009-11-05", f"accepted 2009-11-04 16:17 ET, {AC}", "Allstate Q3 2009 results release (8-K, exhibit 99)", "the Q3 2009 print and the 2009 outlook"),
}
# the prints: source -> (year, quarter, the 10-Q whose statement of operations must agree; a fourth quarter has none), next print
RELEASES = [("AL11", 2007, 2, "0001104659-07-057980", "Q3 2007 earnings (mid-October)"), ("AL12", 2007, 3, "0001104659-07-078333", "Q4 2007 earnings (late January)"),
            ("AL14", 2007, 4, None, "Q1 2008 earnings (late April)"), ("AL16", 2008, 1, "0001104659-08-030846", "Q2 2008 earnings (late July)"),
            ("AL18", 2008, 2, "0001104659-08-050254", "Q3 2008 earnings (late October)"), ("AL19", 2008, 3, "0001104659-08-068270", "Q4 2008 earnings (late January)"),
            ("AL20", 2008, 4, None, "Q1 2009 earnings (late April or early May)"), ("AL22", 2009, 1, "0001104659-09-030498", "Q2 2009 earnings (late July or early August)"),
            ("AL25", 2009, 2, "0001104659-09-047380", "Q3 2009 earnings (late October or early November)"), ("AL26", 2009, 3, "0001104659-09-062522", "Q4 2009 earnings (late January or early February)")]
# the outlook for the year: source -> (fiscal year, the range, document, the sentence)
GUIDES = [
    ("AL12", 2007, (84.0, 86.0), "Q3 2007 release", "We are reaffirming our previous outlook that the Property-Liability combined ratio, excluding the effect of catastrophes and prior year reserve reestimates, will be within the range of 84.0 to 86.0 for 2007"),
    ("AL13", 2007, (84.0, 86.0), "release of 2007-12-18", "Allstate expects its 2007 Property-Liability combined ratio for total year 2007, excluding the effect of catastrophes and prior year reserve re-estimates*, to be at the high end of the previously affirmed outlook of 84.0 to 86.0."),
    ("AL14", 2008, (87.0, 89.0), "Q4 2007 release", "We expect our Property-Liability combined ratio, excluding the effects of catastrophes and prior year reserve reestimates, will be within the range of 87.0 to 89.0 for 2008"),
    ("AL16", 2008, (87.0, 89.0), "Q1 2008 release", "Allstate is leaving in place the expectation that its Property-Liability combined ratio, excluding the effect of catastrophes and prior year reserve re-estimates, will be within the range of 87.0 and 89.0 for the full year 2008."),
    ("AL18", 2008, (86.0, 88.0), "Q2 2008 release", "The Corporation now expects its underlying combined ratio will be within 86.0 – 88.0 for the full year of 2008, an improvement from the full-year outlook of 87.0 – 89.0 provided in January."),
    ("AL19", 2008, (86.0, 88.0), "Q3 2008 release", "Allstate expects its Property-Liability underlying combined ratio, which excludes the effects of catastrophes and prior year reserve re-estimates, to be at the favorable end of the previously stated range of 86.0 and 88.0 for the full year 2008."),
    ("AL20", 2009, (87.0, 89.0), "Q4 2008 release", "Property-Liability combined ratio, excluding the effects of catastrophes and prior year reserve reestimates, to be between 87.0% and 89.0% for the full year of 2009"),
    ("AL22", 2009, (87.0, 89.0), "Q1 2009 release", "Allstate anticipates that the underlying combined ratio will remain within previously announced outlook for the full year 2009."),
    ("AL25", 2009, (87.0, 89.0), "Q2 2009 release", "Management anticipates that the underlying combined ratio will finish the year within the previously announced outlook range."),
    ("AL26", 2009, (87.0, 89.0), "Q3 2009 release", "Management anticipates that the underlying combined ratio for the full year 2009 will be within its previous outlook range."),
]
# capital, text only: (source, kind, document, sentence)
CAPITAL = [
    ("AL12", "buyback", "Q3 2007 release", "As of September 30, 2007, $820 million remained under the current $4.00 billion repurchase program."),
    ("AL14", "buyback", "Q4 2007 release", "In 2007, Allstate repurchased 61 million common shares for $3.55 billion, representing nearly 10 percent of shares outstanding at the beginning of the year."),
    ("AL15", "buyback", "FY2007 10-K", "On February 26, 2008, Allstate announced the approval of a new share repurchase program for $2.00 billion."),
    ("AL16", "buyback", "Q1 2008 release", "In the first quarter, the Corporation repurchased 8.8 million shares for $424 million, completing its $4.0 billion share repurchase program, and beginning a new $2.0 billion share repurchase program announced in February that is expected to be completed by March 31, 2009."),
    ("AL17", "deal", "release of 2008-06-16", "announced a definitive agreement to acquire Partnership Marketing Group (PMG), a business unit of GE Money."),
    ("AL18", "buyback", "Q2 2008 release", "During the quarter, Allstate repurchased 8.8 million shares for $434 million; $1.4 billion remains of the $2 billion share repurchase program which the Corporation expects to complete in the first quarter of 2009."),
    ("AL18", "deal", "Q2 2008 release", "The three months and six months ended June 30, 2008 includes $49 million in unearned premiums related to the acquisition of Partnership Marketing Group."),
    ("AL19", "buyback", "Q3 2008 release", "In October, Allstate suspended its $2.0 billion share repurchase program and does not plan to complete it by the original target date of March, 2009."),
    ("AL20", "buyback", "Q4 2008 release", "To preserve capital, we also suspended our share repurchase program."),
    ("AL23", "treasury", "release of 2009-05-15", "the company received preliminary approval to participate in the U.S. Treasury Department’s Capital Purchase Program (CPP)."),
    ("AL24", "treasury", "release of 2009-05-19", "given improved financial market conditions and the success of Allstate’s efforts to maintain strong capital and liquidity positions, we have elected not to participate"),
]
TENK = {"AL9": 2006, "AL15": 2007, "AL21": 2008}                        # the history vintages
ANNUAL = {"AL1": 1998, "AL2": 1999, "AL3": 2000, "AL4": 2001, "AL5": 2002, "AL6": 2003, "AL7": 2004, "AL8": 2005, **TENK}   # the fiscal year of each annual report


def num(c):
    """A cell's number: '(1,234.5)' -> -1234.5, '88.9%' -> 88.9, a dash -> 0; a label -> None."""
    c = c.replace("$", "").replace("%", "").strip()
    if c in ("—", "-", "–"):
        return 0.0
    m = re.fullmatch(r"(\()?\s*(-?[\d,]*\.?\d+)\s*(\))?", c)
    if not m:
        return None
    v = float(m.group(2).replace(",", ""))
    return -v if m.group(1) else v


class Doc:
    """One converted document of a filing (a plain-text one is read as filed)."""

    def __init__(self, root, acc, sub, typ):
        fs = [f for f in glob.glob(os.path.join(root, sub, acc, typ.replace("/", "_") + "__*")) if not f.endswith(".htm")]
        rows = sorted(f for f in fs if f.endswith(".rows.txt"))
        fs = rows or sorted(fs)[:1]
        assert len(fs) == 1, (acc, typ, fs)
        self.id, self.file = acc, fs[0]
        self.lines = open(fs[0], encoding="utf-8", errors="replace").read().split("\n")
        self.flat = norm(" ".join(self.lines))

    def quote(self, s):
        assert norm(s) in self.flat, (self.id, "not in its filing", s[:160])
        if s not in CHECK.setdefault(self.file, []):
            CHECK[self.file].append(s)
        return s

    def index(self, rx, start=0):
        for i, ln in enumerate(self.lines[start:], start):
            if re.search(rx, ln):
                return i
        raise AssertionError((self.id, "marker not found", rx))

    def row(self, label, n, start=0, end=None, take=None):
        """The first row in [start, end) whose first cell is the label (footnote marks allowed) with exactly n numbers, or its first `take`."""
        for ln in self.lines[start:end]:
            if re.fullmatch(f"(?:{label})" + r"(\s*\(\d\))*\*?", ln.split("|")[0].strip()):
                v = [x for x in (num(c) for c in ln.split("|")[1:]) if x is not None]
                if len(v) == n or (take and len(v) >= take):
                    return self.quote(ln), v[:take] if take else v
        raise AssertionError((self.id, "row not found", label, n, take))


def pct(a, b):
    return (b / a - 1) * 100


r1 = lambda x: round(x, 1) + 0.0             # no negative zero


def derived(r):
    """A print's growth rates, ratios and margins from its raw published figures ($ millions; ratios in %)."""
    m, m0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(pct(r["revenue_prior_m"], r["revenue_m"])),
                seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])), prem_pct=r1(pct(r["prem_prior_m"], r["prem_m"])), cr=r["cr"],
                cr_bp=r1((r["cr"] - r["cr_prior"]) * 100), nii_pct=r1(pct(r["nii_prior_m"], r["nii_m"])),
                bvps_pct=r1(pct(r["bvps_prior"], r["bvps"])), pretax_margin=round(m + 0.0, 2), pretax_margin_bp=r1((m - m0) * 100),
                pw_pct=r1(pct(r["pw_prior_m"], r["pw_m"])))


OPS = r"(\(Loss\) income|Income( \(loss\))?) from operations before income tax( \(benefit\))? expense.*"


def statement(d, n, start=0):
    """The statement of operations: (premiums rows, investment income, revenues, pre-tax income, tax), each (row, values)."""
    i = d.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS", start)
    while not any(re.match(r"Property-liability insurance premiums", x) for x in d.lines[i:i + 10]):
        i = d.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS", i + 1)
    j = d.index(r"^Costs and expenses", i)
    pl = d.row(r"Property-liability insurance premiums( earned)?( \(net of .*\))?", n, i, j, n)
    la = d.row(r"Life and annuity premiums and contract charges( \(net of .*\))?", n, i, j, n)
    ni = d.row("Net investment income", n, i, j, n)
    rl = d.lines[j - 1]                                                   # the total is the last row before the costs, labelled or not
    rv = [x for x in (num(c) for c in rl.split("|")) if x is not None][:n]
    assert len(rv) == n, (d.id, rl)
    rev = (d.quote(rl), rv)
    k = next(z for z in range(j, j + 40) if re.fullmatch(OPS, d.lines[z].split("|")[0].strip()))
    pre = d.row(OPS, n, k, k + 1, n)
    tax = d.row(r"Income tax( \(benefit\))? expense( \(benefit\))?", n, k, k + 3, n)
    eps = d.row(r"Net( \(loss\))? [Ii]ncome( \(loss\))? per share ?(-|—|–) ?[Dd]iluted", n, k, k + 20, n)
    sh = d.row(r"Weighted average shares ?(-|—|–) ?[Dd]iluted", n, k, k + 20, n)
    return dict(pl=pl, la=la, nii=ni, rev=rev, pre=pre, tax=tax, eps=eps, shares=sh)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "ALL.json"))
    a = ap.parse_args()
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC) and pub("AL26") <= "2009-12-31", "source ids follow publication order"
    D = {sid: Doc(a.filings, s[0], s[1], s[2]) for sid, s in SRC.items()}
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5],
                     "url": f"https://www.sec.gov/Archives/edgar/data/899051/{s[0].replace('-', '')}/{s[0]}.txt", "supports": s[6]} for sid, s in SRC.items()}

    # ── the annual reports: the statement of operations (three years each) and the summary of selected financial data ──
    T, ROWS = {}, {}

    def put(sid, key, y, got):
        T.setdefault(sid, {}).setdefault(key, {}).update({y - i: v for i, v in enumerate(got[1])})
        ROWS.setdefault(sid, []).append(got[0])

    for sid, y in ANNUAL.items():
        f = D[sid]
        if sid == "AL1":                                                 # plain text: the three figures of the statement's own lines
            i = next(i for i, x in enumerate(f.lines) if "CONSOLIDATED STATEMENTS OF OPERATIONS" in x and any("Property-liability insurance premiums" in z for z in f.lines[i:i + 14]))
            j = next(j for j in range(i, i + 40) if f.lines[j].startswith("Costs and expenses"))
            k = next(k for k in range(j, j + 40) if f.lines[k].startswith("Income from operations before income tax expense"))
            tail = lambda ln: [float(z.replace(",", "")) for z in re.findall(r"\d[\d,]*", ln)]
            for key, ln in (("rev", f.lines[j - 2]), ("pre", f.lines[k + 2])):
                assert len(tail(ln)) == 3, ln
                put(sid, key, y, (f.quote(norm(ln).strip()), tail(ln)))
            continue
        st = statement(f, 3)
        for key in ("nii", "rev", "pre", "tax", "shares"):
            put(sid, key, y, st[key])
        put(sid, "prem", y, (st["pl"][0] + " / " + st["la"][0], [p + q for p, q in zip(st["pl"][1], st["la"][1])]))
        if sid not in ("AL2", "AL3", "AL4"):                             # the summary: five years (AL5: eleven, in two parts)
            n = 4 if sid == "AL5" else 5
            s0 = f.index(r"^Insurance premiums and contract charges \|")
            for key, lab in (("sprem", "Insurance premiums and contract charges"), ("snii", "Net investment income"), ("srev", "Total revenues"),
                             ("bvps", r"Shareholders' equity per diluted share(\(4\)\(5\))?"), ("cr", "Combined ratio")):
                put(sid, key, y, f.row(lab, n, s0, s0 + 50))
            e0 = f.index(r"^Diluted", s0)
            put(sid, "eps", y, f.row(r"(Income( \(loss\))?|\(Loss\) income) before cumulative effect of changes? in accounting principle, after-tax", n, e0, e0 + 2))
            if sid == "AL5":                                             # the second part: 1998-1992, rows without labels in the order of the first part
                h = f.index(r"^1998 \| 1997 \| 1996 \| 1995 \| 1994 \| 1993 \| 1992$", s0)
                part = f.lines[h + 1:next(i for i in range(h + 1, h + 80) if len(f.lines[i].split("|")) != 7)]
                f.quote(f.lines[h])
                first = [ln for ln in f.lines[s0:h] if len(ln.split("|")) == 5]
                assert len(first) == len(part), (len(first), len(part), "the two parts' rows pair one to one")
                want = {"Insurance premiums and contract charges": "sprem", "Total revenues": "srev"}
                seen = set()
                for ln, ln2 in zip(first, part):
                    lab = re.sub(r"(\s*\(\d\))+$", "", ln.split("|")[0].strip())
                    key = want.get(lab) or {"Shareholders' equity per diluted share": "bvps", "Combined ratio": "cr"}.get(lab)
                    if lab == "Net investment income" and "snii" not in seen:
                        key = "snii"
                    if lab.startswith("Income (loss) before cumulative effect") and "eps" not in seen:
                        key = "eps"
                    if key and key not in seen:
                        seen.add(key)
                        put(sid, key, 1998, (f.quote(ln2), [num(c) for c in ln2.split("|")]))
                assert seen == {"sprem", "snii", "srev", "bvps", "cr", "eps"}, seen
                f.quote("Per share amounts for years prior to 1998 have been restated for a 2-for-1 stock split in 1998.")
            for key, k2 in (("sprem", "prem"), ("snii", "nii"), ("srev", "rev")):
                assert all(T[sid][key][yy] == T[sid][k2][yy] for yy in (y, y - 1, y - 2)), (sid, key, "summary against the statement")
    S = ["AL5", "AL6", "AL7", "AL8", "AL9", "AL15", "AL21"]
    for s in S:                                                          # a later filing repeats every EPS and revenue the earlier ones print
        for o in S[:S.index(s)]:
            for key in ("eps", "srev"):
                for yy, v in T[s][key].items():
                    assert T[o][key].get(yy, v) == v, (s, o, key, yy)

    # ── rule T: 1997-2006, each change from the latest filing published by 2008-01-04 that reports both years ──
    early = [s for s in ANNUAL if pub(s) <= "2008-01-04"]
    rt = {k: {"raw": {}, "values": {}, "sources": {}} for k in ("prem", "cr", "nii", "bvps", "pretax_margin")}
    for y in range(1997, 2007):
        p = y - 1
        last = lambda key: next(s for s in reversed(early) if {y, p} <= set(T[s].get(key, {})))
        for k, key in (("prem", "sprem"), ("nii", "snii"), ("cr", "cr"), ("bvps", "bvps"), ("pretax_margin", "pre")):
            s = last(key)
            t = T[s]
            raw = {"pre_m": [t["pre"][p], t["pre"][y]], "rev_m": [t["rev"][p], t["rev"][y]]} if k == "pretax_margin" else {k if k in ("cr", "bvps") else f"{k}_m": [t[key][p], t[key][y]]}
            x = list(raw.values())
            v = {"cr": lambda: round((x[0][1] - x[0][0]) * 100 + 0.0, 1), "pretax_margin": lambda: round((x[0][1] / x[1][1] - x[0][0] / x[1][0]) * 10000 + 0.0, 1)}.get(
                k, lambda: round(pct(*x[0]) + 0.0, 2))()
            rt[k]["raw"][str(y)], rt[k]["sources"][str(y)], rt[k]["values"][str(y)] = raw, s, v
    for k, (unit, lower) in {"prem": (1, False), "cr": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}.items():
        v = sorted(rt[k]["values"].values())
        med = (v[4] + v[5]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        rt[k].update(unit=unit, lower_is_better=lower, thresholds={"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)})
    rt["prem"]["note"] = "insurance premiums and contract charges: property-liability premiums earned with life and annuity premiums and contract charges, the first row of the summary of selected financial data"
    rt["cr"]["note"] = "Property-Liability combined ratio, catastrophes and prior year reserve reestimates in"
    rt["bvps"]["note"] = "shareholders' equity per diluted share"

    # ── the facts behind the history's judgement calls ──
    k05 = D["AL8"].quote("Catastrophe losses in 2005 totaled $5.67 billion, net of reinsurance and other recoveries, primarily due to Hurricanes Katrina, Rita and Wilma, with an impact to the combined ratio of 21.0 points, compared to $2.47 billion in 2004, with a combined ratio impact of 9.5 points.")
    base = ("diluted EPS before the cumulative effect of a change in accounting principle, GAAP, each year from the latest filing that reports it; the company's operating income per share also removes "
            "realized capital gains and losses, which recur, so it is not used (display only). FY2005 is kept although its catastrophe losses, before tax, exceed its $1,765M of net income: "
            f"'{k05}' (FY2005 10-K), and catastrophe losses recur in every year")
    BL = "personal property and casualty insurance (Allstate Protection), and life insurance, retirement and investment products (Allstate Financial)"
    act = "Allstate is primarily engaged in the personal property and casualty insurance business and the life insurance, retirement and investment products business."
    cyc = "The property and casualty market is cyclical and has experienced periods characterized by relatively high levels of price competition, less restrictive underwriting standards and relatively low premium rates, followed by periods of relatively lower levels of competition, more selective underwriting standards and relatively high premium rates."
    XNOTE = "a loss of $(3.07) a share, $1,679M, with $5,090M of realized capital losses before tax in it; the company's operating income per share of $3.22 leaves all realized gains and losses out, not one-offs alone, so no figure replaces the loss"

    def groups(sid, y):
        """Total revenues by segment (the segment note): the year's and the prior year's."""
        f = D[sid]
        s0 = f.index(r"^Total Property-Liability \| [\d,]+ \| [\d,]+ \| [\d,]+$", f.index(r"^The measure of segment profit or loss used by Allstate"))
        rows = [f.row(lab, 3, s0) for lab in ("Total Property-Liability", "Total Allstate Financial", "Total Corporate and Other")]
        for i, yy in ((0, y), (1, y - 1)):
            assert sum(r[1][i] for r in rows) == T[sid]["rev"][yy], (sid, yy, "segment revenues")
        return {"groups": [[n, round(r[1][0] / 1000, 3), r1(pct(r[1][1], r[1][0]))] for n, r in zip(("Property-Liability", "Allstate Financial", "Corporate and Other"), rows)],
                "group_rows": [r[0] for r in rows], "groups_basis": f"FY{y % 100:02d} total revenues by segment (FY{y % 100:02d} growth)"}

    order = list(ANNUAL)
    vs = []
    for sid, y in TENK.items():
        have = [s for s in order if pub(s) <= pub(sid)]
        t, years = T[sid], list(range(y - 9, y + 1))
        src = lambda key: {yy: next(s for s in reversed(have) if yy in T[s].get(key, {})) for yy in years}
        es, rs, ss = src("eps"), src("srev"), src("shares")
        loss = [yy for yy in years if T[es[yy]]["eps"][yy] < 0]
        assert loss == ([2008] if y == 2008 else []), (sid, loss)
        lbl, f = f"FY{y % 100:02d}", D[sid]
        f.quote(act), f.quote(cyc)
        v = {"published": pub(sid), "sources": [sid, "AL8"], "company": "The Allstate Corporation", "exchange": "NYSE", "business_line": BL, "fy_label": lbl,
             "eps_normalized": {str(yy): T[s]["eps"][yy] for yy, s in es.items() if yy not in loss}, "eps_sources": {str(yy): s for yy, s in es.items() if yy not in loss},
             "eps_excluded": {str(yy): f"{XNOTE} (FY{y} 10-K)" for yy in loss}, "normalization": base + "".join(f"; FY{yy} is out: {XNOTE}" for yy in loss),
             "revenue_usd_b": {str(yy): round(T[s]["srev"][yy] / 1000, 3) for yy, s in rs.items()}, "revenue_sources": {str(yy): s for yy, s in rs.items()},
             "diluted_shares_m": {str(yy): T[s]["shares"][yy] for yy, s in ss.items()}, "shares_sources": {str(yy): s for yy, s in ss.items()},
             "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income from operations before income tax ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M (FY{y} 10-K)".replace("$-", "-$"),
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_prem_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4),
             "tax_note": f"{lbl} income tax ${t['tax'][y]:,.0f}M on pre-tax ${t['pre'][y]:,.0f}M".replace("$-", "-$"), "fiscal_year": "years ended December 31", "kind": "CYCLICAL",
             "why": f"'{act}' (FY{y} 10-K, Item 1); '{cyc}' (Item 1A), so CYCLICAL (label only)", **groups(sid, y), "rows": ROWS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        vs.append(v)

    # ── the prints, from each release's statement of operations and segment tables: the quarter, then the year-ago quarter ──
    prints, agree = [], 0
    f = D["AL10"]
    before = statement(f, 2)["rev"][1][0]                                 # Q1 2007, the quarter before the first print
    for sid, y, q, tenq, nxt in RELEASES:
        f = D[sid]
        st = statement(f, 2)
        prem = [p + s for p, s in zip(st["pl"][1], st["la"][1])]
        top = f.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS")
        cr = f.row(r"Property-Liability combined ratio", 2, 0, 60, 2)
        bv = f.row(r"Book value per share", 2, 0, 60, 2)
        op = f.row(r"Operating (\(loss\) )?income( \(loss\))? per diluted share[1*]?", 2, 0, 60, 2)
        pw = f.row(r"(Property-Liability premiums written|Premiums written)", 2, 0, None, 2)
        cat = f.row(r"Catastrophe losses", 2, 0, 60, 2)
        ce = f.row(r"Effect of catastrophe losses( on combined ratio)?", 2, 0, None, 2)
        re_ = f.row(r"Effect of prior year reserve reestimates on combined ratio", 2, 0, None, 2)
        c2 = f.row(r"Combined ratio( \(GAAP\))?", 2, 60, None, 2)
        assert c2[1] == cr[1], (sid, c2, cr, "the release's two combined ratio rows")
        raw = {"revenue_m": st["rev"][1][0], "revenue_prior_m": st["rev"][1][1], "revenue_prev_q_m": before, "prem_m": prem[0], "prem_prior_m": prem[1], "nii_m": st["nii"][1][0],
               "nii_prior_m": st["nii"][1][1], "pretax_m": st["pre"][1][0], "pretax_prior_m": st["pre"][1][1], "pw_m": pw[1][0], "pw_prior_m": pw[1][1], "cr": cr[1][0], "cr_prior": cr[1][1],
               "bvps": bv[1][0], "bvps_prior": bv[1][1]}
        before = raw["revenue_m"]
        d = derived(raw)
        if tenq:                                                         # checked, not used: the 10-Q's own three-month columns
            s10 = statement(Doc(a.filings, tenq, "tenq", "10-Q"), 2)
            for k in ("pl", "la", "nii", "rev", "pre", "eps", "shares"):
                if s10[k][1] != st[k][1]:
                    print("10-Q differs:", y, q, k, st[k][1], s10[k][1])
                else:
                    agree += 1
        cg = f.row(r"(Realized capital gains and losses|Total realized capital gains and losses)", 2, top, None, 2)
        us = lambda z: f"${z:,.2f}" if z >= 0 else f"$({-z:,.2f})"
        mm = lambda z: f"${z:,.0f}M" if z >= 0 else f"$({-z:,.0f})M"
        pt = lambda z: f"{z:+.1f}"
        e, s = st["eps"][1], st["shares"][1]
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SRC[sid][4], "raw": raw, **d,
             "bvps_now": bv[1][0], "eps_q": e[0], "eps_q_prior": e[1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": s[0], "next_print": nxt,
             "sales_note": f"total revenues {mm(raw['revenue_m'])} vs {mm(raw['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%), realized capital gains (losses) of {mm(cg[1][0])} vs {mm(cg[1][1])} in",
             "prem_note": (f"insurance premiums and contract charges {mm(prem[0])} ({d['prem_pct']:+.1f}%), of which property-liability premiums earned {mm(st['pl'][1][0])} vs {mm(st['pl'][1][1])}; property-liability premiums "
                           f"written {mm(raw['pw_m'])} ({d['pw_pct']:+.1f}%), net investment income {mm(raw['nii_m'])} ({d['nii_pct']:+.1f}%); Property-Liability combined ratio {cr[1][0]:.1f}% vs {cr[1][1]:.1f}%, of which "
                           f"catastrophes {pt(ce[1][0])} vs {pt(ce[1][1])} points ({mm(cat[1][0])} vs {mm(cat[1][1])} pre-tax) and prior year reserve reestimates {pt(re_[1][0])} vs {pt(re_[1][1])} points"),
             "eps_note": f"quarter EPS {us(e[0])} vs {us(e[1])} (diluted); operating income per diluted share {us(op[1][0])} vs {us(op[1][1])}, without realized capital gains and losses (display only)",
             "shares_note": f"{s[0]:,.1f}M average diluted shares in the quarter vs {s[1]:,.1f}M a year earlier; book value per share {us(bv[1][0])} vs {us(bv[1][1])}",
             "rows": [z[0] for z in (st["pl"], st["la"], st["nii"], st["rev"], st["pre"], st["eps"], st["shares"], cr, bv, op, pw, cat, ce, re_, cg)]}
        if sid == "AL20":
            p["note"] = "'" + f.quote("Beginning in the fourth quarter of 2008, income from EMA LP is reported in realized capital gains and losses.") + "' (limited partnerships): earlier investment income holds it, so the year-ago comparison is not like for like"
        if sid == "AL26":
            p["note"] = "'" + f.quote("As a result of the adoption of new earnings per share accounting guidance in the first quarter of 2009, prior periods have been restated.") + "' It restates quarters; no full year is printed, so no year of the history changes"
        if q == 4:
            i0 = f.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS")

            def year(lab):                                               # the twelve months' two columns, after the quarter's two (and its change)
                for ln in f.lines[i0:i0 + 45]:
                    if re.fullmatch(lab + r"(\s*\(\d\))*", ln.split("|")[0].strip()):
                        c = [x for x in ln.split("|")[1:]]
                        w = [num(x) for x in c]
                        k = 3 if len(c) == 6 else 2
                        f.quote(ln)
                        return w[k], w[k + 1]
                raise AssertionError((sid, lab))
            fr, fp, ft = year("Total revenues"), year(OPS), year(r"Income tax( \(benefit\))? expense")
            fe, fs = year(r"Net( \(loss\))? income per share - Diluted"), year("Weighted average shares - Diluted")
            fpl, fla = year("Property-liability insurance premiums"), year("Life and annuity premiums and contract charges")
            crow = next(ln for ln in f.lines[60:] if re.match(r"(Property-Liability combined ratio|Combined ratio)( \(GAAP\))? \|", ln) and len(ln.split("|")) == 5)
            fc = [num(x) for x in f.quote(crow).split("|")[1:]]
            fpre = [u + w for u, w in zip(fpl, fla)]
            lab = f"FY{y % 100:02d}"
            pmn = f"{lab} income from operations before income tax ${fp[0]:,.0f}M / total revenues ${fr[0]:,.0f}M (Q4 {y} release)".replace("$-", "-$")
            fopr = next(ln for ln in f.lines[:60] if ln.startswith("Operating income per diluted share"))
            fo = [x for x in (num(c) for c in fopr.split("|")[1:]) if x is not None][4]
            p["fy_actual"] = {"fy": y, "fy_label": lab, "eps_normalized": fe[0] if fe[0] > 0 else None, "revenue_usd_b": round(fr[0] / 1000, 3), "diluted_shares_m": fs[0],
                              "normalization_note": f"{lab} ${fe[0]:.2f} diluted EPS from the Q4 {y} release (operating income ${fo:.2f} a share, display only)" if fe[0] > 0 else f"FY{y} is out: {XNOTE} (Q4 {y} release)",
                              "op_margin": round(fp[0] / fr[0] * 100, 2), "op_margin_note": pmn, "pretax_margin": round(fp[0] / fr[0] * 100, 2), "pretax_margin_note": pmn, "combined_ratio": fc[2],
                              "sales_growth": r1(pct(fr[1], fr[0])), "prem_growth": r1(pct(fpre[1], fpre[0])), "book_value_ps": bv[1][0], "tax_rate": round(ft[0] / fp[0], 4),
                              "tax_note": f"{lab} income tax ${ft[0]:,.0f}M on pre-tax ${fp[0]:,.0f}M".replace("$-", "-$")}
            if fe[0] < 0:
                assert (fe[0], fo) == (-3.07, 3.22)
                p["fy_actual"]["excluded_note"] = f"{XNOTE} (Q4 {y} release)"
            nx = next(w for w in vs if w["fy_label"] == lab)
            got = (fe[0], round(fr[0] / 1000, 3), fs[0], fc[2], r1(pct(fpre[1], fpre[0])), bv[1][0], round(ft[0] / fp[0], 4))
            tk = next(k for k, yy in TENK.items() if yy == y)
            assert got == (T[tk]["eps"][y], nx["revenue_usd_b"][str(y)], nx["diluted_shares_m"][str(y)], nx["prev_fy_combined_ratio"], nx["prev_fy_prem_growth"], nx["book_value_ps"], nx["tax_rate"]), (y, "release against 10-K", got)
        prints.append(p)
    for p in prints:                                                     # each year-ago column against the print of a year before
        o = next((w for w in prints if (w["fy"], w["q"]) == (p["fy"] - 1, p["q"])), None)
        for k in ("revenue_m", "prem_m", "nii_m", "pretax_m", "pw_m", "cr", "bvps") if o else ():
            kp = k.replace("_m", "_prior_m") if k.endswith("_m") else f"{k}_prior"
            if o["raw"][k] != p["raw"][kp]:
                print("year-ago column restated:", p["quarter"], k, o["raw"][k], "->", p["raw"][kp])

    # ── the outlook: a combined ratio without catastrophes and reserve reestimates (no field: the guide line only) ──
    guides = []
    for sid, fy, (lo, hi), doc, s in GUIDES:
        f = D[sid]
        f.quote(s)
        if sid in ("AL22", "AL25", "AL26"):                              # words only: the release names the range in the sentence before
            f.quote({"AL22": "which was within Allstate’s 87-89 outlook for the year", "AL25": "which was within Allstate’s 87-89 outlook range for the full year",
                     "AL26": "within the company’s 87-89 outlook range for the full year"}[sid])
        guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "combined_ratio_guide": [lo, hi], "combined_ratio_guide_note": "a ratio without catastrophes and reserve reestimates, no EPS, so no field",
                       "quotes": [s], "note": f"'{s.rstrip('.')}' ({doc}); no figure per share"})
    f = D["AL20"]
    af = f.quote("will result in operating income of approximately $300 million in 2009")
    g = next(g for g in guides if g["source"] == "AL20")
    g["quotes"].append(af)
    g["note"] += f"; for Allstate Financial alone, investment spread compression '{af}', a segment's operating income (text)"
    assert "Allstate is no longer providing guidance on operating income earnings per diluted share." in Doc(a.filings, "0001104659-07-005834", "eightk", "EX-99").flat

    # ── dividends: each quarterly rate from the first filing that states it ──
    drow = D["AL10"].row("Cash dividends declared per share", 2)[0]
    dv = lambda sid, r, s: {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ({s})"}
    dividends = [
        dv("AL10", 0.38, "Q1 2007 release: '" + drow + "'"),
        dv("AL16", 0.41, "'" + D["AL16"].quote("In February, Allstate announced a quarterly dividend of $0.41 per share, representing a 7.9% increase over the first quarter 2007 dividend.") + "' Q1 2008 release"),
        dv("AL21", 0.20, "'" + D["AL21"].quote("On February 25, 2009, we announced that our shareholder dividend was being revised to $.20.") + "' FY2008 10-K"),
    ]
    capital = [{"published": pub(sid), "source": sid, "kind": kind, "text": f"'{D[sid].quote(s).rstrip('.')}' ({doc})"} for sid, kind, doc, s in CAPITAL]
    facts = {
        "_doc": "The Allstate Corporation (ALL), CIK 899051: dated facts for retro/build_all.py, generated by retro/generators/all/gen_all.py from the filings; every fact carries the date it became public. See retro/README.md, \"ALL\".",
        "ticker": "ALL", "sources": sources, "history_vintages": vs, "prints": prints, "guides": guides, "dividends": dividends, "capital": capital, "events": [], "company_names": [], "listings": [],
        "splits": [], "distributions": [], "rule_t": rt,
        "price_basis": "Yahoo ALL; its one split factor (2-for-1, 1998-07-02) precedes every built date, so each date's close is the price as traded; closes before it are on the same basis as the EPS the filings restated for the split",
    }
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chk = {os.path.join(os.path.dirname(f), glob.escape(os.path.basename(f))): list(dict.fromkeys(s)) for f, s in CHECK.items()}
    json.dump(chk, open(os.path.join(a.filings, "checklist_all.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(vs)} vintages, {len(prints)} prints, {len(guides)} guides, {len(dividends)} dividends, {len(capital)} capital notes, {len(sources)} sources; {sum(map(len, chk.values()))} strings to verify; {agree} rows equal the 10-Qs'")


if __name__ == "__main__":
    main()
