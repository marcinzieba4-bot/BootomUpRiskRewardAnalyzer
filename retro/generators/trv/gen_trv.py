#!/usr/bin/env python3
"""
Generate retro/facts/TRV.json (2008-2009) from The Travelers Companies' own SEC filings (CIK 86312) and, for rule T's years before the
2004 merger, the 10-Ks of its accounting acquirer, Travelers Property Casualty Corp. (CIK 919482).

    python3 -I retro/generators/trv/gen_trv.py --filings <dir> [--out retro/facts/TRV.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 86312 <dir>
    python3 retro/tools/edgar.py fetch 86312 <dir> --from 2005-01-01 --to 2009-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A
    python3 retro/tools/edgar.py index 919482 <dir>/tpc
    python3 retro/tools/edgar.py fetch 919482 <dir>/tpc --from 2003-01-01 --to 2004-12-31 --forms 10-K

Every figure is read from its own labelled row (kept in the fact), every rate, margin, ratio change and rule-T value is computed here
and again by the builder, and every quotation and row is asserted in its own filing and written to <dir>/checklist_trv.json for
retro/tools/verbatim.py. No filing accepted after 2009-12-31 is opened.

Rules (retro/README.md, "TRV"; decided before any TRV model was built or scored):
  - a print is the earnings release (8-K Item 2.02): exhibit 99.1 and the financial supplement, exhibit 99.2, whose quarterly columns
    give total revenues, premiums, investment income, pre-tax income, the GAAP combined ratio, EPS, shares and book value per share for
    the quarter, the quarter before and the year-ago quarter;
  - EPS: diluted EPS from continuing operations, GAAP, each year from the latest 10-K that reports it. The company's operating income
    per share also removes realized investment gains and losses, which recur, so it and the guides on it are display only (the CB rule);
  - FY2004 is a distorted year ($1.07 billion after tax of merger-related adjustments charged to income, against $867 million of income
    from continuing operations), so the history and the P/E window start with FY2005;
  - rule T over 2001-2006 on the CB signal set, each change from the latest 10-K published by 2008-01-04 that reports both years.
Extending the sheet: append to SRC, RELEASES, GUIDES, TENK and DIVIDENDS.
"""
import argparse
import glob
import json
import math
import os
import re

CHECK = {}          # file -> the strings verbatim.py must find in it
norm = lambda x: re.sub(r"\s+", " ", x)
BO = "before the open"

# id: (CIK, accession, folder, published, filed, title, what it supports)
SRC = {
    "TV1": (919482, "0000950123-03-002429", "tpc/tenk", "2003-03-04", "accepted 2003-03-04 13:06 ET, during the session", "Travelers Property Casualty Corp. FY2002 10-K", "rule T 2000-2001"),
    "TV2": (919482, "0000950123-04-002628", "tpc/tenk", "2004-03-02", "accepted 2004-03-01 21:08 ET, after the close: the next trading day", "Travelers Property Casualty Corp. FY2003 10-K", "rule T 2001-2002"),
    "TV3": (86312, "0001193125-05-052696", "tenk", "2005-03-16", "accepted 2005-03-16 15:59 ET, during the session", "The St. Paul Travelers Companies FY2004 10-K", "rule T 2002-2003 and book value per share 2000-2001"),
    "TV4": (86312, "0001104659-06-005488", "eightk", "2006-02-02", "accepted 2006-02-02 08:33 ET, before the open", "The St. Paul Travelers Companies Q4 2005 earnings release (8-K, exhibit 99.1)", "the after-tax charges listed in the FY2005 result"),
    "TV5": (86312, "0001104659-06-012299", "tenk", "2006-02-28", "accepted 2006-02-27 17:38 ET, after the close: the next trading day", "The St. Paul Travelers Companies FY2005 10-K", "the 2004 merger-related charges; rule T 2003-2004 and book value per share 2001-2002"),
    "TV6": (86312, "0001104659-07-013516", "tenk", "2007-02-26", "accepted 2007-02-23 16:53 ET, after the close: the next trading day", "The St. Paul Travelers Companies FY2006 10-K", "2005-2006 EPS, revenue and diluted shares, the business and its segments; rule T 2004-2006 and book value per share 2002-2003"),
    "TV7": (86312, "0001104659-07-034899", "tenq", "2007-05-03", "accepted 2007-05-02 16:51 ET, after the close: the next trading day", "Travelers Q1 2007 10-Q", "the $0.29 dividend"),
    "TV8": (86312, "0001104659-07-056300", "eightk", "2007-07-26", "accepted 2007-07-26 07:37 ET, before the open", "Travelers Q2 2007 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q2 2007 print"),
    "TV9": (86312, "0001104659-07-076852", "eightk", "2007-10-25", "accepted 2007-10-25 07:49 ET, before the open", "Travelers Q3 2007 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q3 2007 print and the 2007 guidance"),
    "TV10": (86312, "0001104659-08-005266", "eightk", "2008-01-29", "accepted 2008-01-29 07:40 ET, before the open", "Travelers Q4 2007 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q4 2007 print, full-year 2007 and the 2008 guidance"),
    "TV11": (86312, "0001047469-08-001551", "tenk", "2008-02-22", "accepted 2008-02-21 17:26 ET, after the close: the next trading day", "Travelers FY2007 10-K", "2005-2007 EPS, revenue and diluted shares, the business and its segments"),
    "TV12": (86312, "0001104659-08-026282", "eightk", "2008-04-24", "accepted 2008-04-24 07:43 ET, before the open", "Travelers Q1 2008 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q1 2008 print and the 2008 guidance"),
    "TV13": (86312, "0001104659-08-047022", "eightk", "2008-07-23", "accepted 2008-07-23 07:01 ET, before the open", "Travelers Q2 2008 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q2 2008 print and the 2008 guidance"),
    "TV14": (86312, "0001104659-08-065109", "eightk", "2008-10-22", "accepted 2008-10-22 07:10 ET, before the open", "Travelers Q3 2008 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q3 2008 print and the 2008 guidance"),
    "TV15": (86312, "0001104659-09-004216", "eightk", "2009-01-27", "accepted 2009-01-27 07:01 ET, before the open", "Travelers Q4 2008 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q4 2008 print, full-year 2008 and the 2009 guidance"),
    "TV16": (86312, "0001047469-09-001591", "tenk", "2009-02-19", "accepted 2009-02-19 15:09 ET, during the session", "Travelers FY2008 10-K", "2005-2008 EPS and revenue, 2006-2008 diluted shares, the business and its segments; the $0.30 dividend"),
    "TV17": (86312, "0001104659-09-027253", "eightk", "2009-04-30", "accepted 2009-04-30 06:56 ET, before the open", "Travelers Q1 2009 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q1 2009 print and the 2009 guidance"),
    "TV18": (86312, "0001104659-09-045738", "eightk", "2009-07-30", "accepted 2009-07-30 07:06 ET, before the open", "Travelers Q2 2009 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q2 2009 print and the 2009 guidance"),
    "TV19": (86312, "0001104659-09-059857", "eightk", "2009-10-22", "accepted 2009-10-22 06:48 ET, before the open", "Travelers Q3 2009 earnings release and financial supplement (8-K, exhibits 99.1 and 99.2)", "the Q3 2009 print, the 2009 guidance and the $0.33 dividend"),
}
# the prints: source -> (year, quarter, the 10-Q whose statement of income must agree; a fourth quarter has none), next print
RELEASES = [("TV8", 2007, 2, "0001104659-07-056530", "Q3 2007 earnings (late October)"), ("TV9", 2007, 3, "0001104659-07-076908", "Q4 2007 earnings (late January)"),
            ("TV10", 2007, 4, None, "Q1 2008 earnings (late April)"), ("TV12", 2008, 1, "0001104659-08-026286", "Q2 2008 earnings (late July)"),
            ("TV13", 2008, 2, "0001104659-08-047023", "Q3 2008 earnings (late October)"), ("TV14", 2008, 3, "0001104659-08-065112", "Q4 2008 earnings (late January)"),
            ("TV15", 2008, 4, None, "Q1 2009 earnings (late April)"), ("TV17", 2009, 1, "0001104659-09-027256", "Q2 2009 earnings (late July)"),
            ("TV18", 2009, 2, "0001104659-09-045956", "Q3 2009 earnings (late October)"), ("TV19", 2009, 3, "0001104659-09-059858", "Q4 2009 earnings (late January)")]
# the annual guidance each release gives: source -> (fiscal year, the sentence)
GUIDES = [
    ("TV8", 2007, "Travelers is increasing its 2007 operating income per diluted share guidance to a range of $5.80 to $6.05, compared to the previously announced range of $5.60 to $5.85."),
    ("TV9", 2007, "Travelers is increasing its full year 2007 operating income per diluted share guidance to a range of $6.52 to $6.62, compared to the previously announced range of $5.80 to $6.05."),
    ("TV10", 2008, "Travelers expects 2008 operating income per diluted share in the range of $5.40 to $5.75."),
    ("TV12", 2008, "Travelers is revising its full year 2008 operating income per diluted share to a range of $5.55 to $5.85, compared with the previously announced guidance range of $5.40 to $5.75."),
    ("TV13", 2008, "Travelers continues to expect its full year 2008 operating income per diluted share will be in a range of $5.55 to $5.85, unchanged from the previously announced guidance range."),
    ("TV14", 2008, "Travelers is revising its range of full year 2008 operating income per diluted share to a range of $4.90 to $5.10, compared with the previously announced guidance range of $5.55 to $5.85."),
    ("TV15", 2009, "Travelers expects 2009 operating income per diluted share in the range of $4.50 to $4.90."),
    ("TV17", 2009, "Travelers continues to expect that its full year 2009 operating income per diluted share will be in the range of $4.50 to $4.90, unchanged from the previously announced guidance range."),
    ("TV18", 2009, "Travelers expects that its full year 2009 operating income per diluted share will be in the range of $4.80 to $5.05, as compared to the previously announced range of $4.55 to $4.95."),
    ("TV19", 2009, "Travelers expects that its full year 2009 operating income per diluted share will be in the range of $5.30 to $5.50, as compared to the previously announced range of $4.80 to $5.05."),
]
TENK = {"TV6": 2006, "TV11": 2007, "TV16": 2008}                       # the history vintages
FIRST_FY = 2005                                                        # FY2004 is a distorted year: the history starts after it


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
    """One converted document of a filing."""

    def __init__(self, root, sid, pat, src=None):
        _, acc, sub = (src or SRC[sid])[:3]
        fs = sorted(f for f in glob.glob(os.path.join(root, sub, acc, pat + "__*.rows.txt")))
        assert len(fs) == 1, (sid, pat, fs)
        self.sid, self.file = sid, fs[0]
        self.lines = open(fs[0], encoding="utf-8", errors="replace").read().split("\n")
        self.flat = norm(" ".join(self.lines))

    def quote(self, s):
        assert norm(s) in self.flat, (self.sid, "not in its filing", s[:160])
        if s not in CHECK.setdefault(self.file, []):
            CHECK[self.file].append(s)
        return s

    def index(self, rx, start=0):
        for i, ln in enumerate(self.lines[start:], start):
            if re.search(rx, ln):
                return i
        raise AssertionError((self.sid, "marker not found", rx))

    def row(self, label, n, start=0, end=None):
        """The first row in [start, end) whose first cell is the label (footnote marks allowed) and that holds exactly n numbers."""
        for ln in self.lines[start:end]:
            if re.fullmatch(f"(?:{label})" + r"(\s*\(\d\))*", ln.split("|")[0].strip()):
                v = [x for x in (num(c) for c in ln.split("|")[1:]) if x is not None]
                if len(v) == n:
                    return self.quote(ln), v
        raise AssertionError((self.sid, "row not found", label, n))


def pct(a, b):
    return (b / a - 1) * 100


r1 = lambda x: round(x + 0.0, 1)


def derived(r):
    """A print's growth rates, ratios and margins from its raw published figures ($ millions; ratios in %)."""
    m, m0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(pct(r["revenue_prior_m"], r["revenue_m"])),
                seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])), npe_pct=r1(pct(r["npe_prior_m"], r["npe_m"])), cr=r["cr"],
                cr_bp=r1((r["cr"] - r["cr_prior"]) * 100), nii_pct=r1(pct(r["nii_prior_m"], r["nii_m"])),
                bvps_pct=r1(pct(r["bvps_prior"], r["bvps"])), pretax_margin=round(m + 0.0, 2), pretax_margin_bp=r1((m - m0) * 100),
                npw_pct=r1(pct(r["npw_prior_m"], r["npw_m"])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "TRV.json"))
    a = ap.parse_args()
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    K = {sid: Doc(a.filings, sid, "10-Q" if SRC[sid][2] == "tenq" else "10-K") for sid in SRC if SRC[sid][2] != "eightk"}
    R = {sid: Doc(a.filings, sid, "EX-99.1") for sid in SRC if SRC[sid][2] == "eightk"}
    X = {r[0]: Doc(a.filings, r[0], "EX-99.2") for r in RELEASES}
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5],
                     "url": f"https://www.sec.gov/Archives/edgar/data/{s[0]}/{s[1].replace('-', '')}/{s[1]}.txt", "supports": s[6]} for sid, s in SRC.items()}

    # ── the 10-Ks' statements of income (three years each), the combined ratio and the selected financial data (five years) ──
    T, ROWS = {}, {}

    def put(sid, key, y, got):
        T.setdefault(sid, {})[key] = {y - i: v for i, v in enumerate(got[1])}
        ROWS.setdefault(sid, []).append(got[0])

    PRE = {"TV1": r"Income \(loss\) before federal income taxes, minority interest and cumulative effect of changes in accounting principles",
           "TV2": r"Income \(loss\) before federal income taxes, minority interest and cumulative effect of changes in accounting principles",
           "TV3": r"Income \(loss\) before income taxes, minority interest and cumulative effect of change in accounting principles",
           "TV5": r"Income from continuing operations before income taxes and minority interest", "TV6": r"Income from continuing operations before income taxes and minority interest",
           "TV11": r"Income from continuing operations before income taxes", "TV16": r"Income before income taxes"}
    for sid, y in {"TV1": 2002, "TV2": 2003, "TV3": 2004, "TV5": 2005, **TENK}.items():
        f = K[sid]
        s0 = f.index(r"^NOTES? TO|CONSOLIDATED STATEMENTS? OF INCOME( \(LOSS\))?|Consolidated Results of Operations", 400)
        if sid in ("TV1", "TV2"):
            s0 = next(i for i, x in enumerate(f.lines) if x.startswith("CONSOLIDATED STATEMENT OF INCOME (LOSS)") and any(z.startswith("Premiums |") for z in f.lines[i:i + 8]))
        put(sid, "npe", y, f.row("Premiums", 3, s0))
        put(sid, "nii", y, f.row("Net investment income", 3, s0))
        put(sid, "rev", y, f.row("Total revenues", 3, s0))
        put(sid, "pre", y, f.row(PRE[sid], 3, s0))
        put(sid, "cr", y, f.row("(Consolidated )?GAAP combined ratio", 3, 400))
        if sid not in ("TV1", "TV2"):
            put(sid, "bvps", y, f.row("Book value", 5, f.index("SELECTED FINANCIAL DATA", 400)))
    EPSROW = {"TV6": r"Income from continuing operations before cumulative effect of change in accounting principles", "TV11": r"Income from continuing operations",
              "TV16": r"Income from continuing operations"}
    for sid, y in TENK.items():
        f = K[sid]
        s0 = f.index("SELECTED FINANCIAL DATA", 400)
        put(sid, "rev5", y, f.row("Total revenues", 5, s0))
        put(sid, "eps", y, f.row(EPSROW[sid], 5, f.index(r"^Diluted earnings", s0)))
        assert all(T[sid]["rev5"][yy] == T[sid]["rev"][yy] for yy in (y, y - 1, y - 2)), (sid, "selected data against the statement")
        put(sid, "tax", y, f.row("Income tax expense", 3, f.index(r"^Total claims and expenses \|", s0)))
        # the statement's diluted share row, between the EPS lines and the balance sheet: three counts, all over 300 (million)
        i = next(i for i, x in enumerate(f.lines) if re.fullmatch(r"Diluted \| \d{3}\.\d \| \d{3}\.\d \| \d{3}\.\d", x))
        put(sid, "shares", y, f.row("Diluted", 3, i))
    # the years before a vintage repeat what the 10-K before printed
    assert all(T["TV11"]["eps"][y] == T["TV6"]["eps"][y] for y in (2005, 2006)) and all(T["TV16"]["eps"][y] == T["TV11"]["eps"][y] for y in (2005, 2006, 2007))

    # ── rule T: 2001-2006, each change from the latest 10-K published by 2008-01-04 that reports both years ──
    BY = {2001: "TV1", 2002: "TV2", 2003: "TV3", 2004: "TV5", 2005: "TV6", 2006: "TV6"}
    # book value per share: restated by the merged company for its years before 2004, five years in each 10-K
    BVS = {2001: "TV3", 2002: "TV5", 2003: "TV6", 2004: "TV6", 2005: "TV6", 2006: "TV6"}
    rt = {k: {"raw": {}, "values": {}, "sources": {}} for k in ("npe", "cr", "nii", "bvps", "pretax_margin")}
    for y, sid in BY.items():
        t, p = T[sid], y - 1
        for k, raw in (("npe", {"npe_m": [t["npe"][p], t["npe"][y]]}), ("nii", {"nii_m": [t["nii"][p], t["nii"][y]]}), ("cr", {"cr": [t["cr"][p], t["cr"][y]]}),
                       ("bvps", {"bvps": [T[BVS[y]]["bvps"][p], T[BVS[y]]["bvps"][y]]}),
                       ("pretax_margin", {"pre_m": [t["pre"][p], t["pre"][y]], "rev_m": [t["rev"][p], t["rev"][y]]})):
            rt[k]["raw"][str(y)] = raw
            rt[k]["sources"][str(y)] = BVS[y] if k == "bvps" else sid
            v = {"npe": lambda: round(pct(*raw["npe_m"]) + 0.0, 2), "nii": lambda: round(pct(*raw["nii_m"]) + 0.0, 2), "bvps": lambda: round(pct(*raw["bvps"]) + 0.0, 2),
                 "cr": lambda: round((raw["cr"][1] - raw["cr"][0]) * 100 + 0.0, 1),
                 "pretax_margin": lambda: round((raw["pre_m"][1] / raw["rev_m"][1] - raw["pre_m"][0] / raw["rev_m"][0]) * 10000 + 0.0, 1)}[k]()
            rt[k]["values"][str(y)] = v
    for k, (unit, lower) in {"npe": (1, False), "cr": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}.items():
        v = sorted(rt[k]["values"].values())
        med = (v[2] + v[3]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        rt[k].update(unit=unit, lower_is_better=lower, thresholds={"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)})
    rt["npe"]["note"] = "2001-2003 are Travelers Property Casualty Corp., the accounting acquirer; 2004 holds St. Paul's business from April 1, 2004, so 2004 and 2005 carry the merger, as published"
    rt["cr"]["note"] = "GAAP combined ratio, both years from one 10-K (the 2002 and 2003 10-Ks of Travelers Property Casualty Corp. print it before policyholder dividends)"
    rt["bvps"]["note"] = "restated by the merged company for 2000-2003 to reflect the merger; 2002 holds the $5.1 billion recapitalization dividend to Citigroup before the initial public offering"

    # ── the facts behind the start of the history ──
    m04 = K["TV5"].quote("certain second quarter 2004 adjustments totaling $1.63 billion ($1.07 billion after-tax). The Company recorded these adjustments as charges in its consolidated statement of income in the second quarter of 2004.")
    K["TV5"].quote("Income from continuing operations | 2,061 | 867 | 1,696")
    ra = K["TV6"].quote("the merger of SPC and TPC was accounted for as a reverse acquisition with TPC treated as the accounting acquirer")
    c05 = R["TV4"].quote("Full year 2005 results included after-tax charges of $1.472 billion ($2.189 billion pre-tax) for catastrophe losses and $566 million ($860 million pre-tax) for asbestos and environmental reserve development")
    ex04 = (f"a distorted year: '{m04}' (FY2005 10-K; the merger with St. Paul), more than the year's $867M of income from continuing operations ($1.40 a share), and no filing "
            "publishes the year without them")
    base = ("diluted EPS from continuing operations, GAAP, each year from the latest 10-K that reports it; the company's operating income per share also removes net realized "
            "investment gains and losses, which recur, so it is not used (display only). The history and the P/E window start with FY2005: FY2004 is distorted by the merger's charges, and "
            f"before April 1, 2004 the traded share was The St. Paul Companies' while the 10-Ks tabulate Travelers Property Casualty Corp.'s earnings ('{ra}'). FY2005 is kept: '{c05}', "
            "$2,038M together, under the year's $2,061M of income from continuing operations, and catastrophe losses recur")

    BL = "property and casualty insurance: Business Insurance, Financial, Professional & International Insurance, Personal Insurance"
    act = "is a holding company principally engaged, through its subsidiaries, in providing a wide range of commercial and personal property and casualty insurance products and services to businesses, government units, associations and individuals."
    comp = {"TV6": "The property and casualty insurance industry is highly competitive, and we believe that it will remain highly competitive in the foreseeable future.",
            "TV11": "The property and casualty insurance industry is highly competitive, and we believe that it will remain highly competitive in the foreseeable future.",
            "TV16": "The property and casualty insurance industry is highly competitive, and we believe that it will remain highly competitive for the foreseeable future."}
    sur = "frequency of losses in surety correlates with economic cycles as the primary cause of surety loss is the inability to perform financially."

    def groups(sid, y):
        """Net premiums earned by segment (note 2): the year's and the prior year's rows of the reportable segments."""
        f = K[sid]
        rows = [ln for ln in f.lines if re.fullmatch(r"Premiums \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+", ln)]
        hd = f.index(r"Business Insurance \| Financial, Professional & International Insurance \| Personal Insurance \| Total Reportable Segments")
        assert f.lines.index(rows[0]) > hd
        c, p = ([num(x) for x in ln.split("|")[1:]] for ln in rows[:2])
        assert sum(c[:3]) == c[3] == T[sid]["npe"][y] and sum(p[:3]) == p[3] == T[sid]["npe"][y - 1], (sid, "segment premiums")
        for ln in rows[:2]:
            f.quote(ln)
        names = ["Business Insurance", "Financial, Prof. & Intl", "Personal Insurance"]
        return {"groups": [[n, round(v / 1000, 3), r1(pct(w, v))] for n, v, w in zip(names, c, p)], "group_rows": rows[:2],
                "groups_basis": f"FY{y % 100:02d} net premiums earned by segment (FY{y % 100:02d} growth)"}

    vs = []
    for sid, y in TENK.items():
        order = [s for s in TENK if TENK[s] <= y]
        t, years = T[sid], range(max(FIRST_FY, y - 9), y + 1)
        es = {yy: next(s for s in reversed(order) if yy in T[s]["eps"]) for yy in years}
        ss = {yy: next(s for s in reversed(order) if yy in T[s]["shares"]) for yy in years}
        lbl, f = f"FY{y % 100:02d}", K[sid]
        for q in (act, comp[sid], sur):
            f.quote(q)
        assert "cyclical" not in f.flat.lower(), (sid, "the 10-K calls something cyclical: read it before DURABLE")
        v = {"published": pub(sid), "sources": [sid], "company": "The Travelers Companies, Inc.", "exchange": "NYSE", "business_line": BL, "fy_label": lbl,
             "eps_normalized": {str(yy): T[s]["eps"][yy] for yy, s in es.items()}, "eps_sources": {str(yy): s for yy, s in es.items()}, "eps_excluded": {},
             "eps_first_excluded": {"2004": ex04}, "normalization": base,
             "revenue_usd_b": {str(yy): round(T[s]["rev5"][yy] / 1000, 3) for yy, s in es.items()},
             "diluted_shares_m": {str(yy): T[s]["shares"][yy] for yy, s in ss.items()}, "shares_sources": {str(yy): s for yy, s in ss.items()},
             "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income before income taxes ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M (FY{y} 10-K)",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_npe_growth": r1(pct(t["npe"][y - 1], t["npe"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4),
             "tax_note": f"{lbl} income tax expense ${t['tax'][y]:,.0f}M on pre-tax ${t['pre'][y]:,.0f}M", "pe_window_start": f"{FIRST_FY}-01-01",
             "fiscal_year": "years ended December 31", "kind": "DURABLE",
             "why": (f"the company '{act}' (FY{y} 10-K, Item 1); '{comp[sid]}' (Item 1A); the 10-K never calls the company or its industry cyclical ('{sur}' is one line of business), so DURABLE "
                     "(label only)"), **groups(sid, y), "rows": ROWS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        vs.append(v)

    # ── the prints, from each release's financial supplement: columns 1Q-4Q of the year before, then the year's quarters, then totals ──
    prints, agree = [], 0
    for sid, y, q, tenq, nxt in RELEASES:
        x, rel = X[sid], R[sid]
        n = (4 + q) + (0 if q == 1 else 2)
        now, ago, before = 3 + q, q - 1, 2 + q                           # column indices
        s0 = x.index(r"Statement of Income - Consolidated")
        h = next(i for i in range(s0, s0 + 9) if re.match(r"1Q( \d{4})? \| 2Q", x.lines[i]))
        h += not re.match(r"1Q \d{4}", x.lines[h])                       # the years on the quarters' own line, or on the next
        yr = [int(c.split()[-1]) for c in x.lines[h].split("|")]
        assert len(yr) == n and yr[:4 + q] == [y - 1] * 4 + [y] * q, (sid, "the supplement's column heads", yr)
        x.quote(x.lines[h])
        g = {k: x.row(lab, n, s0) for k, lab in (("npe", "Premiums"), ("nii", "Net investment income"), ("rg", r"Net realized investment gains \(losses\)"), ("rev", "Total revenues"),
                                                 ("pre", "Income before income taxes"), ("cat", "Pre-tax"))}
        tx = x.row(r"Income tax expense( \(benefit\))?", n, s0)
        c0 = x.index(r"^GAAP Combined ratio", s0)
        g["cr"] = x.row("Combined ratio", n, c0, c0 + 6)
        g["ci"] = x.row("Impact of catastrophes on combined ratio", n, c0, c0 + 8)
        g["pi"] = x.row("Impact of prior year reserve development on combined ratio", n, c0, c0 + 8)
        g["npw"] = x.row("Net written premiums", n, x.index(r"^Net written premiums", c0))
        f0 = x.index("Financial Highlights")
        d0 = x.index(r"^Net income per share", f0)
        g["eps"] = x.row("Diluted", n, d0, d0 + 5)
        o0 = x.index(r"^Operating income per share", f0)
        g["op"] = x.row("Diluted", n, o0, o0 + 5)
        g["bv"] = x.row("Book value per share, at period end", n, f0)
        g["sh"] = x.row(r"Weighted average number of common shares outstanding and common stock equivalents \(diluted\)", n, f0)
        g["out"] = x.row("Common shares outstanding at period end", n, f0)
        v = lambda k, i=now: g[k][1][i]
        raw = {"revenue_m": v("rev"), "revenue_prior_m": v("rev", ago), "revenue_prev_q_m": v("rev", before), "npe_m": v("npe"), "npe_prior_m": v("npe", ago), "nii_m": v("nii"),
               "nii_prior_m": v("nii", ago), "pretax_m": v("pre"), "pretax_prior_m": v("pre", ago), "npw_m": v("npw"), "npw_prior_m": v("npw", ago), "cr": v("cr"),
               "cr_prior": v("cr", ago), "bvps": v("bv"), "bvps_prior": v("bv", ago)}
        d = derived(raw)
        # the release's own highlights table agrees with the supplement
        hl = lambda lab: next(ln for ln in rel.lines if re.match(lab + r" \|", ln))
        for lab, k in (("GAAP combined ratio", "cr"), ("Book value per share", "bv"), ("Net written premiums", "npw")):
            c = [num(z) for z in hl(lab).split("|")[1:3]]
            assert c == [v(k), v(k, ago)], (sid, lab, c, v(k), v(k, ago))
            rel.quote(hl(lab))
        if tenq:                                                         # checked, not used: the 10-Q's own three-month columns
            k10 = Doc(a.filings, tenq, "10-Q", (86312, tenq, "tenq"))
            m = 2 if q == 1 else 4
            for lab, k in (("Premiums", "npe"), ("Net investment income", "nii"), ("Total revenues", "rev"), ("Income before income taxes", "pre")):
                ln = next(z for z in k10.lines if z.split("|")[0].strip() == lab and len([1 for u in z.split("|")[1:] if num(u) is not None]) == m)
                c = [num(u) for u in ln.split("|")[1:]]
                assert [c[0], c[1]] == [v(k), v(k, ago)], (sid, lab, c, "the 10-Q differs")
                agree += 1
        us = lambda z: f"${z:,.2f}"
        mm = lambda z: f"${z:,.0f}M" if z >= 0 else f"$({-z:,.0f})M"
        pt = lambda z: f"{z:+.1f}"
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SRC[sid][4], "raw": raw, **d,
             "bvps_now": v("bv"), "eps_q": v("eps"), "eps_q_prior": v("eps", ago), "op_eps_q": v("op"), "op_eps_q_prior": v("op", ago), "diluted_shares_m": v("sh"), "next_print": nxt,
             "sales_note": f"total revenues {mm(v('rev'))} vs {mm(v('rev', ago))} a year earlier ({d['sales_pct']:+.1f}%), net realized investment gains (losses) of {mm(v('rg'))} vs {mm(v('rg', ago))} in",
             "npe_note": (f"net premiums earned {mm(v('npe'))} ({d['npe_pct']:+.1f}%), net written premiums {mm(v('npw'))} ({d['npw_pct']:+.1f}%), net investment income {mm(v('nii'))} ({d['nii_pct']:+.1f}%); "
                          f"GAAP combined ratio {v('cr'):.1f}% vs {v('cr', ago):.1f}%, of which catastrophes {pt(v('ci'))} vs {pt(v('ci', ago))} points ({mm(v('cat'))} vs {mm(v('cat', ago))} pre-tax) and prior year "
                          f"reserve development {pt(v('pi'))} vs {pt(v('pi', ago))} points"),
             "eps_note": f"quarter EPS {us(v('eps'))} vs {us(v('eps', ago))} (diluted); operating income per diluted share {us(v('op'))} vs {us(v('op', ago))}, without net realized investment gains and losses (display only)",
             "shares_note": f"{v('sh'):,.1f}M average diluted shares in the quarter; {v('out'):,.1f}M shares outstanding vs {v('out', ago):,.1f}M a year earlier; book value per share {us(v('bv'))} vs {us(v('bv', ago))}",
             "rows": [z[0] for z in g.values()]}
        if (y, q) == (2009, 1):
            x.quote("was effective January 1, 2009, all prior-period basic and diluted EPS data has been restated to reflect the retrospective application of this guidance")
            p["note"] = "the supplement restates the prior-period EPS for the participating-securities guidance effective January 1, 2009; it prints quarters, no full year, so no year of the history changes"
        if q == 4:
            i, j = n - 1, n - 2
            fe, fr, fs = v("eps", i), v("rev", i), v("sh", i)
            fp, ft = v("pre", i), tx[1][i]
            pmn = f"FY{y % 100:02d} income before income taxes ${fp:,.0f}M / total revenues ${fr:,.0f}M (Q4 {y} release)"
            p["fy_actual"] = {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": fe, "revenue_usd_b": round(fr / 1000, 3), "diluted_shares_m": fs,
                              "normalization_note": f"FY{y % 100:02d} ${fe:.2f} diluted EPS from the Q4 {y} release (operating income ${v('op', i):.2f} a share, display only)",
                              "op_margin": round(fp / fr * 100, 2), "op_margin_note": pmn, "pretax_margin": round(fp / fr * 100, 2), "pretax_margin_note": pmn, "combined_ratio": v("cr", i),
                              "sales_growth": r1(pct(v("rev", j), fr)), "npe_growth": r1(pct(v("npe", j), v("npe", i))), "book_value_ps": v("bv", i), "tax_rate": round(ft / fp, 4),
                              "tax_note": f"FY{y % 100:02d} income tax expense ${ft:,.0f}M on pre-tax ${fp:,.0f}M", "row": tx[0]}
            nxk = next(w for w in vs if w["fy_label"] == f"FY{y % 100:02d}")
            assert (fe, round(fr / 1000, 3), fs, v("cr", i)) == (nxk["eps_normalized"][str(y)], nxk["revenue_usd_b"][str(y)], nxk["diluted_shares_m"][str(y)], nxk["prev_fy_combined_ratio"]), (y, "release against 10-K")
        prints.append(p)
    for p in prints:                                                     # each year-ago column against the print of a year before
        o = next((w for w in prints if (w["fy"], w["q"]) == (p["fy"] - 1, p["q"])), None)
        for k in ("revenue", "npe", "nii", "pretax", "npw") if o else ():
            assert o["raw"][f"{k}_m"] == p["raw"][f"{k}_prior_m"], (p["quarter"], k, "year-ago column")

    # ── guides: a range of operating income per diluted share (no field: the guide line only) ──
    guides = []
    for sid, fy, s in GUIDES:
        f = R[sid]
        f.quote(s)
        lo, hi = (float(z) for z in re.search(r"range of \$(\d\.\d\d) to \$(\d\.\d\d)", s).groups())
        i = f.index(r"Annual Guidance")
        cat = next(ln for ln in f.lines[i:i + 12] if re.match(r"\W*Catastrophe losses of", ln))
        cat = f.quote(re.search(r"Catastrophe losses of .*", cat).group(0).rstrip(" ;"))
        doc = f"Q{next(r[2] for r in RELEASES if r[0] == sid)} {next(r[1] for r in RELEASES if r[0] == sid)} release"
        guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "eps_guide_operating": [lo, hi],
                       "eps_guide_operating_note": "operating income per diluted share, which also removes net realized investment gains and losses, so no field",
                       "quotes": [s, cat], "note": f"operating income of ${lo:.2f}-{hi:.2f} a diluted share ({doc}), assuming '{cat}' and no further prior year reserve development; no figure on the GAAP basis"})
        assert re.search(r"No (additional )?prior year reserve development, favorable or unfavorable", f.flat), (sid, "the reserve assumption")
        CHECK[f.file].append(re.search(r"No (additional )?prior year reserve development, favorable or unfavorable", f.flat).group(0))

    # ── dividends: each quarterly rate from the first filing that states it ──
    D = lambda sid, doc, r, s: {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ('" + doc.quote(s) + "')"}
    dividends = [
        D("TV7", K["TV7"], 0.29, "On May 2, 2007, the Company’s Board of Directors declared a quarterly dividend of $0.29 per share"),
        D("TV16", K["TV16"], 0.30, "On February 4, 2009, the Company's board of directors declared a quarterly dividend of $0.30 per share"),
        D("TV19", R["TV19"], 0.33, "The Board of Directors also declared a regular quarterly dividend of $0.33 per common share."),
    ]
    facts = {
        "_doc": "The Travelers Companies, Inc. (TRV), CIK 86312: dated facts for retro/build_trv.py, generated by retro/generators/trv/gen_trv.py from the filings; every fact carries the date it became public. See retro/README.md, \"TRV\".",
        "ticker": "TRV", "sources": sources, "history_vintages": vs, "prints": prints, "guides": guides, "dividends": dividends, "events": [], "company_names": [], "listings": [],
        "splits": [], "distributions": [], "rule_t": rt,
        "price_basis": "Yahoo TRV; its two split factors (1994, 1998) precede the P/E window, so every close a model reads is the price as traded on its date",
    }
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chk = {f: list(dict.fromkeys(s)) for f, s in CHECK.items()}
    json.dump(chk, open(os.path.join(a.filings, "checklist_trv.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(vs)} vintages, {len(prints)} prints, {len(guides)} guides, {len(dividends)} dividends, {len(sources)} sources; {sum(map(len, chk.values()))} strings to verify; {agree} quarter rows equal the 10-Qs'")


if __name__ == "__main__":
    main()
