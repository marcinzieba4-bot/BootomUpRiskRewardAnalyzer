#!/usr/bin/env python3
"""
Extend retro/facts/ALL.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

    git show 0b2e440d5:retro/facts/ALL.json > <sheet0809>             # or gen_all.py --out <sheet0809>
    python3 -I retro/generators/all/gen_all_2010.py --filings <dir> --facts-in <sheet0809> [--out retro/facts/ALL.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 899051 <dir>
    python3 retro/tools/edgar.py fetch 899051 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

Same discipline as gen_all.py, whose document reader it uses: every figure from its own labelled row (kept in the fact), every rate, margin
and ratio change computed here and again by the builder, every quotation asserted in its own filing and written to
<dir>/checklist_all_2010.json for retro/tools/verbatim.py. No filing accepted after 2013-12-31 is opened.

Rules (retro/README.md, "ALL 2010-2013"; decided before any 2010-2013 model was built or scored):
  - EPS as before: GAAP diluted EPS, each year from the latest filing that reports it. The FY2009 10-K restates 2005-2008 for the
    participating-securities guidance; the 8-K of 2012-05-02 restates 2007-2011 for the acquisition-cost guidance, so it is a history
    vintage from its own day;
  - FY2008 stays out: every restatement leaves it a loss, and no filing gives it without one-offs alone;
  - FY2009 to FY2011 are kept at GAAP although each year's catastrophe losses before tax exceed its net income: they recur (the FY2005 rule);
  - no filing guides EPS or revenue: the outlook is the underlying combined ratio (text);
  - rule T, the signals and the thresholds are unchanged;
  - repurchases, deals, sales and announced charges are text ('capital'): no number of them enters a rule;
  - CLOUD, live from 2012-10-30, is read on the 10-K's own words ('theme_reads').
"""
import argparse
import glob
import importlib.util
import json
import os
import re

_s = importlib.util.spec_from_file_location("gen_all", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_all.py"))
g = importlib.util.module_from_spec(_s)
_s.loader.exec_module(g)
num, pct, r1, derived, CHECK, Doc, AC, DS = g.num, g.pct, g.r1, g.derived, g.CHECK, g.Doc, g.AC, g.DS
BO = "before the open"

REL = lambda acc, pub, at, q, more="", when=AC: (acc, "eightk", "EX-99.1", pub, f"accepted {at} ET, {when}", f"Allstate {q} results release (8-K, exhibit 99.1)", f"the {q} print{more}")
SRC = {
    "AL27": REL("0001104659-10-006076", "2010-02-11", "2010-02-10 16:10", "Q4 2009", ", full-year 2009 and the 2010 outlook"),
    "AL28": ("0001047469-10-001355", "tenk", "10-K", "2010-02-26", f"accepted 2010-02-25 16:32 ET, {AC}", "Allstate FY2009 10-K", "2005-2009 EPS and revenue, 2007-2009 diluted shares, the business and its segments"),
    "AL29": REL("0001104659-10-022533", "2010-04-29", "2010-04-28 16:09", "Q1 2010", " and the 2010 outlook"),
    "AL30": REL("0001104659-10-041880", "2010-08-05", "2010-08-04 16:11", "Q2 2010", " and the 2010 outlook"),
    "AL31": REL("0001104659-10-054004", "2010-10-28", "2010-10-27 16:10", "Q3 2010", " and the 2010 outlook"),
    "AL32": REL("0001104659-11-005926", "2011-02-10", "2011-02-09 16:15", "Q4 2010", ", full-year 2010, the 2011 outlook and the repurchases"),
    "AL33": ("0001047469-11-001286", "tenk", "10-K", "2011-02-25", f"accepted 2011-02-24 16:50 ET, {AC}", "Allstate FY2010 10-K", "2006-2010 EPS and revenue, 2008-2010 diluted shares, the business and its segments"),
    "AL34": REL("0001104659-11-022955", "2011-04-28", "2011-04-27 16:14", "Q1 2011", ", the 2011 outlook, the $0.21 dividend and the repurchases"),
    "AL35": ("0001104659-11-029917", "eightk", "EX-99.1", "2011-05-18", f"accepted 2011-05-18 15:24 ET, {DS}", "Allstate news release on Esurance and Answer Financial (8-K, exhibit 99.1)", "an agreed acquisition (text)"),
    "AL36": REL("0001104659-11-041965", "2011-08-01", "2011-08-01 06:02", "Q2 2011", ", the 2011 outlook and the repurchases", BO),
    "AL37": ("0001104659-11-055320", "eightk", "EX-99", "2011-10-07", f"accepted 2011-10-07 10:28 ET, {DS}", "Allstate news release on Esurance and Answer Financial (8-K, exhibit 99)", "the closed acquisition (text)"),
    "AL38": REL("0001104659-11-059200", "2011-11-01", "2011-10-31 16:20", "Q3 2011", ", the 2011 outlook and the repurchases"),
    "AL39": REL("0001104659-12-005866", "2012-02-02", "2012-02-01 16:11", "Q4 2011", ", full-year 2011, the 2012 outlook and the repurchases"),
    "AL40": ("0001047469-12-001250", "tenk", "10-K", "2012-02-22", f"accepted 2012-02-22 09:12 ET, {BO}", "Allstate FY2011 10-K", "2007-2011 EPS and revenue, 2009-2011 diluted shares, the business and its segments, the $0.22 dividend"),
    "AL41": REL("0001104659-12-032026", "2012-05-03", "2012-05-02 16:08", "Q1 2012", ", the 2012 outlook and the repurchases"),
    "AL42": ("0001047469-12-005254", "eightk", "EX-99.1", "2012-05-03", f"accepted 2012-05-02 16:18 ET, {AC}", "Allstate 8-K revising items of the 2011 annual report (exhibit 99.1)", "2007-2011 EPS and 2009-2011 pre-tax income restated for the acquisition-cost guidance"),
    "AL43": REL("0001104659-12-052727", "2012-08-01", "2012-07-31 16:13", "Q2 2012", ", the 2012 outlook and the repurchases"),
    "AL44": REL("0001104659-12-072702", "2012-11-01", "2012-10-31 16:09", "Q3 2012", ", the 2012 outlook and the repurchases"),
    "AL45": REL("0001104659-13-008020", "2013-02-07", "2013-02-06 16:11", "Q4 2012", ", full-year 2012, the 2013 outlook, the $0.25 dividend and the repurchases"),
    "AL46": ("0001047469-13-001288", "tenk", "10-K", "2013-02-20", f"accepted 2013-02-20 09:42 ET, {DS}", "Allstate FY2012 10-K", "2008-2012 EPS and revenue, 2010-2012 diluted shares, the business and its segments"),
    "AL47": REL("0001104659-13-035965", "2013-05-02", "2013-05-01 16:11", "Q1 2013", ", the 2013 outlook and the repurchases"),
    "AL48": ("0001104659-13-055433", "eightk", "EX-99*", "2013-07-22", f"accepted 2013-07-19 18:20 ET, {AC}", "Allstate news release on Lincoln Benefit Life (8-K, exhibit 99)", "an agreed sale (text)"),
    "AL49": REL("0001104659-13-058363", "2013-08-01", "2013-07-31 16:10", "Q2 2013", ", the 2013 outlook and the repurchases"),
    "AL50": REL("0001104659-13-079236", "2013-10-31", "2013-10-30 16:12", "Q3 2013", ", the 2013 outlook and the repurchases"),
    "AL51": ("0001104659-13-091161", "eightk", "EX-99", "2013-12-19", f"accepted 2013-12-19 12:24 ET, {DS}", "Allstate news release on a pension settlement charge (8-K, exhibit 99)", "a charge expected for Q4 2013 (text)"),
}
_N = {1: "Q2 {} earnings (late July or early August)", 2: "Q3 {} earnings (late October or early November)", 3: "Q4 {} earnings (early February)", 4: "Q1 {} earnings (late April or early May)"}
# source -> (year, quarter, the 10-Q whose statement of operations must agree; a fourth quarter has none), next print
RELEASES = [(s, y, q, t, _N[q].format(y + (q == 4))) for s, y, q, t in (
    ("AL27", 2009, 4, None), ("AL29", 2010, 1, "0001104659-10-022539"), ("AL30", 2010, 2, "0001104659-10-041885"), ("AL31", 2010, 3, "0001104659-10-054017"),
    ("AL32", 2010, 4, None), ("AL34", 2011, 1, "0001104659-11-022958"), ("AL36", 2011, 2, "0001104659-11-041971"), ("AL38", 2011, 3, "0001104659-11-059208"),
    ("AL39", 2011, 4, None), ("AL41", 2012, 1, "0001104659-12-032030"), ("AL43", 2012, 2, "0001104659-12-052735"), ("AL44", 2012, 3, "0001104659-12-072705"),
    ("AL45", 2012, 4, None), ("AL47", 2013, 1, "0001104659-13-035969"), ("AL49", 2013, 2, "0001104659-13-058369"), ("AL50", 2013, 3, "0001104659-13-079237"))]
GUIDES = [
    ("AL27", 2010, (88.0, 90.0), "Management’s outlook for the 2010 underlying combined ratio is 88 to 90."),
    ("AL29", 2010, (88.0, 90.0), "was in the middle of management’s full year outlook range of 88 to 90."),
    ("AL30", 2010, (88.0, 90.0), "Allstate’s Property-Liability business produced an underlying combined ratio within the company’s full-year outlook range of 88 to 90."),
    ("AL31", 2010, (88.0, 90.0), "We remain comfortable with our range of 88 to 90 for the year."),
    ("AL32", 2011, (88.0, 91.0), "Management’s priority is to maintain the profitability of the auto business and improve homeowners profitability, which results in an outlook for the 2011 underlying combined ratio of 88 to 91."),
    ("AL34", 2011, (88.0, 91.0), "The first quarter ratio was within the full-year 2011 outlook range for the underlying combined ratio of 88 to 91."),
    ("AL36", 2011, (88.0, 91.0), "well within Allstate’s full-year guidance range of 88 to 91."),
    ("AL38", 2011, (88.0, 91.0), "The Property-Liability underlying combined ratio of 88.9 for the first three quarters of 2011 continued to compare favorably with our full-year guidance range of 88 to 91."),
    ("AL39", 2012, (88.0, 91.0), "We expect the underlying combined ratio for 2012 to be between 88 to 91 as improvements in auto insurance in New York and Florida and homeowners returns are offset by investments in growth, particularly in the Esurance brand."),
    ("AL41", 2012, (88.0, 91.0), "The underlying Property-Liability combined ratio was 88.1, 1.8 points better than the prior year and within the outlook range of 88 to 91 for the year."),
    ("AL43", 2012, (88.0, 91.0), "The underlying combined ratio was 86.3, an improvement of 1.2 points from the second quarter of 2011 and below the outlook range of 88 to 91 for the full year 2012."),
    ("AL44", 2012, (88.0, 91.0), "The underlying combined ratio was 87.8, an improvement of 1.4 points from the prior year quarter and below our annual outlook range of 88 to 91, reflecting favorable margins in the Allstate and Encompass brands."),
    ("AL45", 2013, (88.0, 90.0), "The underlying property-liability combined ratio is expected to be between 88 and 90 for 2013."),
    ("AL47", 2013, (88.0, 90.0), "The property-liability underlying combined ratio was 87.7, a 0.4 point improvement from first quarter 2012, and slightly better than the full year 2013 outlook of 88 to 90."),
    ("AL49", 2013, (88.0, 90.0), "Should trends continue, the underlying combined ratio could be at the low end or below the full year outlook range."),
    ("AL50", 2013, (88.0, 90.0), "the underlying combined ratio was 86.9, a 0.9 point improvement from the prior year quarter and better than the full-year outlook range of 88 to 90."),
]
# capital, text only: (source, kind, document, sentence)
CAPITAL = [
    ("AL28", "buyback", "FY2009 10-K", "Our $2.00 billion share repurchase program was suspended in October 2008 and ended on March 31, 2009."),
    ("AL32", "buyback", "Q4 2010 release", "In November we commenced a $1 billion share repurchase program and acquired 5.2 million of our outstanding shares for $160 million by the end of the year."),
    ("AL34", "buyback", "Q1 2011 release", "We repurchased $300 million of our stock in the first quarter, leaving $540 million remaining on the $1 billion share repurchase program."),
    ("AL35", "deal", "release of 2011-05-18", "has entered into a definitive agreement with White Mountains Insurance Group, Ltd. (NYSE: WTM) in which Allstate will purchase Esurance and Answer Financial for $700 million plus the tangible book value of the entities acquired at close."),
    ("AL36", "buyback", "Q2 2011 release", "At June 30, 2011, $308 million remained on the $1 billion share repurchase program."),
    ("AL37", "deal", "release of 2011-10-07", "closed its acquisition of Esurance and Answer Financial from White Mountains Insurance Group, Ltd. (NYSE: WTM). The purchase price was approximately $1 billion."),
    ("AL38", "buyback", "Q3 2011 release", "Allstate repurchased shares totaling $308 million during the third quarter of 2011, completing the $1 billion share repurchase program authorized in November of 2010."),
    ("AL39", "buyback", "Q4 2011 release", "We repurchased 4 million shares at a cost of $106 million in the fourth quarter, bringing the total for the year to 33 million shares repurchased for $946 million."),
    ("AL41", "buyback", "Q1 2012 release", "During the quarter, Allstate repurchased shares worth $300 million, bringing total repurchases to $406 million under the current $1 billion authorization."),
    ("AL43", "buyback", "Q2 2012 release", "In the second quarter, Allstate repurchased shares worth $275 million, bringing total purchases to $681 million under the current $1 billion authorization."),
    ("AL44", "buyback", "Q3 2012 release", "Shares repurchased under the current $1 billion authorization totaled $834 million."),
    ("AL45", "buyback", "Q4 2012 release", "Today the Board took additional actions to improve shareholder value by increasing the quarterly dividend to $0.25 and authorizing an additional $1 billion repurchase program expected to be completed by March 2014, bringing the total buyback authorization to $2.0 billion."),
    ("AL47", "buyback", "Q1 2013 release", "As of March 31, 2013, $1.33 billion remains in our share repurchase programs."),
    ("AL48", "deal", "release of 2013-07-17", "announced a definitive agreement to sell its Lincoln Benefit Life Company (“LBL”) to Resolution Life Holdings, Inc. (“Resolution Life”) for $600 million"),
    ("AL49", "buyback", "Q2 2013 release", "As of June 30, 2013, $1.08 billion remained in our share repurchase programs."),
    ("AL50", "buyback", "Q3 2013 release", "As of September 30, 2013, Allstate had $589 million remaining under its common share repurchase authorization."),
    ("AL51", "charge", "release of 2013-12-19", "Allstate expects to report a fourth quarter 2013 settlement charge of $100 to $125 million, after-tax, in the annual remeasurement of its pension obligations as of December 31, 2013."),
]
# a sentence of a release that its figures need: source -> (words before, the sentence, words after)
NOTES = {
    "AL27": ("", "As a result of the adoption of new earnings per share accounting guidance in the first quarter of 2009, prior periods have been restated.", " It restates the year-ago quarter and 2008, which is out of the EPS history"),
    "AL41": ("the year-ago column is as adjusted: ", "Allstate adopted new deferred acquisition costs “DAC” accounting guidance on a retrospective basis as of January 1, 2012. Accordingly, all prior period balances have been adjusted.", ""),
    "AL49": ("", "During the second quarter of 2013, Allstate repurchased principal amounts of $1.83 billion of debt and recognized a pre-tax loss on extinguishment of $480 million.", " That loss is in the quarter's pre-tax margin"),
    "AL50": ("the decline in net income ", "was driven primarily by an estimated $475 million after-tax loss on disposition of Lincoln Benefit Life Company (LBL) partially offset by the favorable impact from changes in employee benefit plans.", " That loss is in the quarter's pre-tax margin"),
}
VINT = {"AL28": 2009, "AL33": 2010, "AL40": 2011, "AL42": 2011, "AL46": 2012}      # the history vintages
TECH = "Allstate's four business segments use shared services, including human resources, investment, finance, information technology and legal services, provided by Allstate Insurance Company and other affiliates."


def statement(d, n):
    """gen_all's statement of operations with the per-share labels of 2010-2013 (common shareholders from 2013)."""
    i = d.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS")
    while not any(re.match(r"Property-liability insurance premiums", x) for x in d.lines[i:i + 10]):
        i = d.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS", i + 1)
    j = d.index(r"^Costs and expenses", i)
    pl = d.row(r"Property-liability insurance premiums( earned)?( \(net of .*\))?", n, i, j, n)
    la = d.row(r"Life and annuity premiums and contract charges( \(net of .*\))?", n, i, j, n)
    ni = d.row("Net investment income", n, i, j, n)
    cg = d.row(r"Total realized capital gains and losses", n, i, j, n)
    rl = d.lines[j - 1]                                                   # the total is the last row before the costs, labelled or not
    rv = [x for x in (num(c) for c in rl.split("|")) if x is not None][:n]
    assert len(rv) == n and all(p + q + r + s == t for p, q, r, s, t in zip(pl[1], la[1], ni[1], cg[1], rv)), (d.id, "the parts add up to total revenues", rl)
    rev = (d.quote(rl), rv)
    k = next(z for z in range(j, j + 40) if re.fullmatch(g.OPS, d.lines[z].split("|")[0].strip()))
    pre = d.row(g.OPS, n, k, k + 1, n)
    tax = d.row(r"Income tax( \(benefit\))? expense( \(benefit\))?", n, k, k + 3, n)
    net = d.row(r"Net( \(loss\))? [Ii]ncome( \(loss\))?", n, k, k + 4, n)
    assert all(p - t == x for p, t, x in zip(pre[1], tax[1], net[1])), (d.id, "pre-tax less tax")
    eps = d.row(r"Net( \(loss\))? [Ii]ncome( \(loss\))?( available to common shareholders)? per (common )?share ?(-|—|–) ?[Dd]iluted|Net income available to common shareholders per common share ?(-|—|–) ?[Dd]iluted", n, k, k + 20, n)
    sh = d.row(r"Weighted average (common )?shares ?(-|—|–) ?[Dd]iluted", n, k, k + 20, n)
    return dict(pl=pl, la=la, nii=ni, rev=rev, pre=pre, tax=tax, net=net, eps=eps, shares=sh, cg=cg)


def highlight(d, label, col=3):
    """A cell of a Q4 release's highlights: the quarter, the year-ago quarter, the change, the year (3), the year before (4), the change."""
    ln = next(x for x in d.lines[:60] if re.fullmatch(label, x.split("|")[0].strip()))
    c = ln.split("|")[1:]
    assert len(c) == 6, (d.id, ln)
    d.quote(ln)
    return num(c[col])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the committed 2008-2009 sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "ALL.json"))
    a = ap.parse_args()
    old = json.load(open(a.facts_in, encoding="utf-8"))
    assert max(s["published"] for s in old["sources"].values()) < "2010-01-01" and len(old["sources"]) == 26, "--facts-in must be the 2008-2009 sheet"
    out = json.loads(json.dumps(old))
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC) and pub("AL51") <= "2013-12-31", "source ids follow publication order"
    rows_ = json.load(open(os.path.join(a.filings, "allrows.json"), encoding="utf-8"))
    D = {sid: Doc(a.filings, s[0], s[1], s[2]) for sid, s in SRC.items()}
    out["sources"].update({sid: {"published": s[3], "filed": s[4], "title": s[5],
                                 "url": f"https://www.sec.gov/Archives/edgar/data/899051/{s[0].replace('-', '')}/{s[0]}.txt", "supports": s[6]} for sid, s in SRC.items()})
    assert rows_, "the filing index"

    # ── the 10-Ks and the revised items of 2012: the statement of operations (three years), the summary of selected data (five) ──
    T, ROWS = {}, {}

    def put(sid, key, y, got):
        T.setdefault(sid, {})[key] = {y - i: v for i, v in enumerate(got[1])}
        ROWS.setdefault(sid, []).append(got[0])

    for sid, y in VINT.items():
        f = D[sid]
        st = statement(f, 3)
        for key in ("nii", "rev", "pre", "tax", "shares"):
            put(sid, key, y, st[key])
        put(sid, "prem", y, (st["pl"][0] + " / " + st["la"][0], [p + q for p, q in zip(st["pl"][1], st["la"][1])]))
        s0 = f.index(r"^Insurance premiums and contract charges \|")
        assert re.search(r"\| " + r" \| ".join(str(y - i) for i in range(5)) + "$", f.lines[s0 - 2]), (sid, f.lines[s0 - 2])
        for key, lab in (("sprem", "Insurance premiums and contract charges"), ("snii", "Net investment income"), ("srev", "Total revenues"), ("sni", r"Net income \(loss\)"),
                         ("eps", r"Net income \(loss\) per share (—|–|-) diluted"), ("bvps", "Shareholders' equity per diluted share"), ("cr", "Combined ratio")):
            put(sid, key, y, f.row(lab, 5, s0, s0 + 50))
        for key, k2, src in (("sprem", "prem", None), ("snii", "nii", None), ("srev", "rev", None), ("eps", None, st["eps"][1]), ("sni", None, st["net"][1])):
            for i, yy in enumerate((y, y - 1, y - 2)):
                assert T[sid][key][yy] == (T[sid][k2][yy] if k2 else src[i]), (sid, key, yy, "summary against the statement")
    names = list(VINT)
    for s in names:                                                      # what each later filing restates, and nothing else
        for o in names[:names.index(s)]:
            for key in ("eps", "srev", "shares", "cr", "prem", "nii"):
                for yy, v in T[s][key].items():
                    if T[o].get(key, {}).get(yy, v) != v:
                        assert key == "eps" and s in ("AL42", "AL46") and o in ("AL28", "AL33", "AL40"), (s, o, key, yy)
    v08 = old["history_vintages"][-1]
    assert v08["fy_label"] == "FY08"
    oldeps = {**{int(y): e for y, e in v08["eps_normalized"].items()}, 2008: -3.07}
    assert {yy: (oldeps[yy], T["AL28"]["eps"][yy]) for yy in range(2005, 2009)} == {2005: (2.64, 2.65), 2006: (7.84, 7.83), 2007: (7.77, 7.76), 2008: (-3.07, -3.06)}
    assert {yy: (T["AL40"]["eps"][yy], T["AL42"]["eps"][yy]) for yy in range(2007, 2012)} == {2007: (7.76, 7.73), 2008: (-3.06, -2.81), 2009: (1.58, 1.64), 2010: (1.71, 1.68), 2011: (1.51, 1.50)}
    assert all(v08["revenue_usd_b"][str(yy)] == round(T["AL28"]["srev"][yy] / 1000, 3) for yy in range(2005, 2009))

    # ── catastrophe losses of each year against its net income (kept as recurring) ──
    CAT = {}
    for sid, y in (("AL27", 2009), ("AL32", 2010), ("AL39", 2011), ("AL45", 2012)):
        CAT[y] = highlight(D[sid], "Catastrophe losses")
    assert CAT == {2009: 2069, 2010: 2207, 2011: 3815, 2012: 2345}, CAT
    assert highlight(D["AL27"], r"Operating income per diluted share\*", 4) == 3.21
    k05 = "Catastrophe losses in 2005 totaled $5.67 billion, net of reinsurance and other recoveries"
    assert k05 in v08["normalization"]
    NOTE09 = "As a result of the adoption of new accounting guidance related to determining whether instruments granted in share-based payment transactions are participating securit"
    i9 = D["AL28"].index(re.escape(f"(1){NOTE09}"))
    D["AL28"].quote(NOTE09)
    dac = "This Current Report on Form 8-K is being filed to reflect the impact of the adoption on the Company's previously issued financial statements."
    cover = Doc(a.filings, SRC["AL42"][0], "eightk", "8-K")
    cover.quote(dac)
    assert i9 > 0

    def xnote(sid):
        e, n = T[sid]["eps"][2008] if 2008 in T[sid]["eps"] else None, T[sid]["sni"][2008]
        after = sid in ("AL42", "AL46")
        return (f"a loss of $({-e:.2f}) a share, ${-n:,.0f}M, with $5,090M of realized capital losses before tax in it; the company's operating income per share of $3.21"
                + (", published before the change in accounting for acquisition costs," if after else "") + " leaves all realized gains and losses out, not one-offs alone, so no figure replaces the loss")

    def normalization(sid, y):
        kept = [yy for yy in (2009, 2010, 2011, 2012) if yy <= y and CAT[yy] > T[sid]["sni"][yy]]
        t = ("GAAP diluted EPS, each year from the latest filing that reports it, before the cumulative effect of a change in accounting principle in the years to 2004 (the summaries from 2005 on show none); the company's "
             "operating income per share also removes realized capital gains and losses, which recur, so it is not used (display only). FY2005 is kept although its catastrophe losses, before tax, exceed its $1,765M of net "
             f"income: '{k05}' (FY2005 10-K), and catastrophe losses recur in every year; for the same reason " + ", ".join(f"FY{yy} (${CAT[yy]:,.0f}M against ${T[sid]['sni'][yy]:,.0f}M)" for yy in kept) + (" is" if len(kept) == 1 else " are") + " kept")
        t += "; the FY2009 10-K restates 2005 to 2008 by one cent for the participating-securities guidance"
        if sid in ("AL42", "AL46"):
            t += "; the 8-K of 2012-05-02 restates 2007 to 2011 for the acquisition-cost guidance adopted on January 1, 2012, and the years before 2007 stay as reported"
        return t + f"; FY2008 is out: {xnote(sid)}"

    act = "Allstate is primarily engaged in the personal property and casualty insurance business and the life insurance, retirement and investment products business."
    cyc = "The property and casualty market is cyclical and has experienced periods characterized by relatively high levels of price competition, less restrictive underwriting standards and relatively low premium rates, followed by periods of relatively lower levels of competition, more selective underwriting standards and relatively high premium rates."

    def groups(sid, y):
        """Total revenues by segment (the segment note): the year's and the prior year's."""
        f = D[sid]
        s0 = f.index(r"^Total Property-Liability \| [\d,]+ \| [\d,]+ \| [\d,]+$", f.index(r"^The measure of segment profit or loss used by Allstate"))
        rows = [f.row(lab, 3, s0) for lab in ("Total Property-Liability", "Total Allstate Financial", "Total Corporate and Other")]
        for i, yy in ((0, y), (1, y - 1)):
            assert sum(r[1][i] for r in rows) == T[sid]["rev"][yy], (sid, yy, "segment revenues")
        return {"groups": [[n, round(r[1][0] / 1000, 3), r1(pct(r[1][1], r[1][0]))] for n, r in zip(("Property-Liability", "Allstate Financial", "Corporate and Other"), rows)],
                "group_rows": [r[0] for r in rows], "groups_basis": f"FY{y % 100:02d} total revenues by segment (FY{y % 100:02d} growth)"}

    vs = []
    for sid, y in VINT.items():
        have = names[:names.index(sid) + 1]
        t, years, lbl = T[sid], range(y - 9, y + 1), f"FY{y % 100:02d}"
        ksid = "AL40" if sid == "AL42" else sid                           # the 10-K whose words the vintage carries
        f, doc = D[ksid], ("the 8-K of 2012-05-02, which revises the FY2011 10-K" if sid == "AL42" else f"FY{y} 10-K")

        def pick(key, okey, osrc, scale=lambda x: x):                      # each year from the latest filing that reports it
            v, s_ = {}, {}
            for yy in years:
                s = next((s for s in reversed(have) if yy in T[s][key]), None)
                v[str(yy)], s_[str(yy)] = (scale(T[s][key][yy]), s) if s else (v08[okey].get(str(yy)), v08[osrc].get(str(yy)))
            return v, s_
        eps, es = pick("eps", "eps_normalized", "eps_sources")
        rev, rs = pick("srev", "revenue_usd_b", "revenue_sources", lambda x: round(x / 1000, 3))
        sh, ss = pick("shares", "diluted_shares_m", "shares_sources")
        assert [k for k, x in eps.items() if x < 0] == ["2008"] and None not in [*eps.values(), *rev.values(), *sh.values()], (sid, eps)
        eps.pop("2008"), es.pop("2008")
        f.quote(act), f.quote(cyc)
        n = ROWS[sid]
        v = {"published": pub(sid), "sources": [sid] + (["AL40"] if sid == "AL42" else []) + ["AL8"], "company": "The Allstate Corporation", "exchange": "NYSE", "business_line": v08["business_line"], "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": es, "eps_excluded": {"2008": f"{xnote(sid)} ({doc})"}, "normalization": normalization(sid, y),
             "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income from operations before income tax ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M ({doc})",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_prem_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax ${t['tax'][y]:,.0f}M on pre-tax ${t['pre'][y]:,.0f}M",
             "fiscal_year": "years ended December 31", "kind": "CYCLICAL", "why": f"'{act}' (FY{y} 10-K, Item 1); '{cyc}' (Item 1A), so CYCLICAL (label only)", **groups(sid, y), "rows": n}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        if sid in ("AL42", "AL46"):
            assert not re.search(r"\bcloud", f.flat, re.I), (sid, "the word cloud: read it")
            v["theme_reads"] = {"CLOUD": f"the FY{y} 10-K does not contain the word; '{f.quote(TECH)}' (Item 1) makes the company a user of technology, not a seller of what the theme displaces, so out of scope"}
        vs.append(v)

    # ── the prints ──
    prints, agree = [], 0
    before = old["prints"][-1]["raw"]["revenue_m"]
    assert old["prints"][-1]["quarter"] == "Q3 2009"
    CR = r"(Property-Liability combined ratio|Combined ratio)( \(GAAP\))?"
    for sid, y, q, tenq, nxt in RELEASES:
        f = D[sid]
        st = statement(f, 2)
        top = f.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS")
        prem = [p + s for p, s in zip(st["pl"][1], st["la"][1])]
        cr = f.row(r"Property-Liability combined ratio", 2, 0, 60, 2)
        bv = f.row(r"Book value per (diluted )?(common )?share", 2, 0, 60, 2)
        op = f.row(r"Operating (\(loss\) )?income( \(loss\))? per diluted (common )?share", 2, 0, 60, 2)
        pw = f.row(r"Premiums written", 2, top, None, 2)
        cat = f.row(r"Catastrophe losses", 2, 0, 60, 2)
        ce = f.row(r"Effect of catastrophe losses on combined ratio", 2, top, None, 2)
        re_ = f.row(r"Effect of prior year reserve reestimates on combined ratio", 2, top, None, 2)
        c2 = f.row(CR, 2, top, None, 2)
        assert c2[1] == cr[1], (sid, c2, cr, "the release's two combined ratio rows")
        raw = {"revenue_m": st["rev"][1][0], "revenue_prior_m": st["rev"][1][1], "revenue_prev_q_m": before, "prem_m": prem[0], "prem_prior_m": prem[1], "nii_m": st["nii"][1][0],
               "nii_prior_m": st["nii"][1][1], "pretax_m": st["pre"][1][0], "pretax_prior_m": st["pre"][1][1], "pw_m": pw[1][0], "pw_prior_m": pw[1][1], "cr": cr[1][0], "cr_prior": cr[1][1],
               "bvps": bv[1][0], "bvps_prior": bv[1][1]}
        before = raw["revenue_m"]
        d = derived(raw)
        if tenq:                                                         # checked, not used: the 10-Q's own three-month columns
            s10 = statement(Doc(a.filings, tenq, "tenq", "10-Q"), 2)
            for k in ("pl", "la", "nii", "rev", "pre", "eps", "shares"):
                assert s10[k][1] == st[k][1], ("10-Q differs", y, q, k, st[k][1], s10[k][1])
                agree += 1
        cg = st["cg"]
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
        if sid in NOTES:
            b, s_, e_ = NOTES[sid]
            p["note"] = f"{b}'{f.quote(s_)}'{e_}"
        if q == 4:
            y4 = statement(f, 4)                                         # the quarter's two columns, then the twelve months' two
            fr, fp, ft, fe, fs = (y4[k][1][2:] for k in ("rev", "pre", "tax", "eps", "shares"))
            fpre = [u + w for u, w in zip(y4["pl"][1][2:], y4["la"][1][2:])]
            fc = f.row(CR, 4, top)[1][2:]
            fo = highlight(f, r"Operating income per diluted share\*")
            lab = f"FY{y % 100:02d}"
            pmn = f"{lab} income from operations before income tax ${fp[0]:,.0f}M / total revenues ${fr[0]:,.0f}M (Q4 {y} release)"
            assert fe[0] > 0
            p["fy_actual"] = {"fy": y, "fy_label": lab, "eps_normalized": fe[0], "revenue_usd_b": round(fr[0] / 1000, 3), "diluted_shares_m": fs[0],
                              "normalization_note": f"{lab} ${fe[0]:.2f} diluted EPS from the Q4 {y} release (operating income ${fo:.2f} a share, display only)",
                              "op_margin": round(fp[0] / fr[0] * 100, 2), "op_margin_note": pmn, "pretax_margin": round(fp[0] / fr[0] * 100, 2), "pretax_margin_note": pmn, "combined_ratio": fc[0],
                              "sales_growth": r1(pct(fr[1], fr[0])), "prem_growth": r1(pct(fpre[1], fpre[0])), "book_value_ps": bv[1][0], "tax_rate": round(ft[0] / fp[0], 4),
                              "tax_note": f"{lab} income tax ${ft[0]:,.0f}M on pre-tax ${fp[0]:,.0f}M"}
            nx = next(w for w in vs if w["fy_label"] == lab)               # the 10-K that follows
            got = (fe[0], round(fr[0] / 1000, 3), fs[0], fc[0], r1(pct(fpre[1], fpre[0])), bv[1][0], round(ft[0] / fp[0], 4), p["fy_actual"]["op_margin"])
            assert got == (nx["eps_normalized"][str(y)], nx["revenue_usd_b"][str(y)], nx["diluted_shares_m"][str(y)], nx["prev_fy_combined_ratio"], nx["prev_fy_prem_growth"], nx["book_value_ps"], nx["tax_rate"],
                           nx["prev_fy_op_margin"]), (y, "release against 10-K", got)
        prints.append(p)
    allp = old["prints"] + prints
    for p in prints:                                                     # each year-ago column against the print of a year before
        o = next((w for w in allp if (w["fy"], w["q"]) == (p["fy"] - 1, p["q"])), None)
        for k in ("revenue_m", "prem_m", "nii_m", "pretax_m", "pw_m", "cr", "bvps") if o else ():
            kp = k.replace("_m", "_prior_m") if k.endswith("_m") else f"{k}_prior"
            if o["raw"][k] != p["raw"][kp]:
                print("year-ago column restated:", p["quarter"], k, o["raw"][k], "->", p["raw"][kp])

    # ── the outlook: a combined ratio without catastrophes and reserve reestimates (no field: the guide line only) ──
    guides, qn = [], {r[0]: f"Q{r[2]} {r[1]} release" for r in RELEASES}
    D["AL49"].quote("better than the full year outlook of 88 to 90.")      # its guide sentence names no numbers: the sentence before does
    for sid, fy, (lo, hi), s in GUIDES:
        q = D[sid].quote(s)
        more = " business combination expenses and the amortization of purchased intangible assets" if fy >= 2012 else ""
        guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": qn[sid], "combined_ratio_guide": [lo, hi],
                       "combined_ratio_guide_note": f"a ratio without catastrophes{',' if more else ' and'} reserve reestimates{',' + more if more else ''}, no EPS, so no field",
                       "quotes": [q], "note": f"'{q.rstrip('.')}' ({qn[sid]}); no figure per share"})
    dv = lambda sid, r, s: {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ({s})"}
    d21 = D["AL34"].row("Cash dividends declared per share", 2)
    assert d21[1] == [0.21, 0.20]
    dividends = [dv("AL34", 0.21, f"Q1 2011 release: '{d21[0]}'"),
                 dv("AL40", 0.22, "'" + D["AL40"].quote("On February 21, 2012, we declared a quarterly shareholder dividend of $0.22 payable on April 2, 2012.") + "' FY2011 10-K"),
                 dv("AL45", 0.25, "'" + D["AL45"].quote("Allstate will pay a quarterly dividend of $0.25 on each outstanding share of the Corporation’s common stock, payable in cash on April 1, 2013") + "' Q4 2012 release")]
    capital = [{"published": pub(sid), "source": sid, "kind": kind, "text": f"'{D[sid].quote(s).rstrip('.')}' ({doc})"} for sid, kind, doc, s in CAPITAL]
    for k, new in (("history_vintages", vs), ("prints", prints), ("guides", guides), ("dividends", dividends), ("capital", capital)):
        out[k] = old[k] + new
        assert out[k][:len(old[k])] == old[k] and [x["published"] for x in out[k]] == sorted(x["published"] for x in out[k]), k
    out["_doc"] = old["_doc"].replace("gen_all.py from", "gen_all.py and gen_all_2010.py from")
    assert all(out["sources"][s] == x for s, x in old["sources"].items()) and out["rule_t"] == old["rule_t"]
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chk = {os.path.join(os.path.dirname(f), glob.escape(os.path.basename(f))): list(dict.fromkeys(s)) for f, s in CHECK.items()}
    json.dump(chk, open(os.path.join(a.filings, "checklist_all_2010.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(guides)} guides, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(SRC)} sources; {sum(map(len, chk.values()))} strings to verify; {agree} rows equal the 10-Qs'")


if __name__ == "__main__":
    main()
