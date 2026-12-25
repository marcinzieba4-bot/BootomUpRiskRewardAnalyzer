#!/usr/bin/env python3
"""
Extend retro/facts/AIG.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

    git show 7ff9d7f9a5:retro/facts/AIG.json > <sheet0813>
    python3 -I retro/generators/aig/gen_aig_2014.py --filings <dir> --facts-in <sheet0813> [--out retro/facts/AIG.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 5272 <dir>
    python3 retro/tools/edgar.py fetch 5272 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A

Same discipline as gen_aig.py and gen_aig_2010.py, whose Filing reader it uses: every figure from its own labelled row (kept in the fact),
every rate computed here and again by the builder, every quotation asserted in its own filing and written to <dir>/checklist_aig_2014.json
for retro/tools/verbatim.py. No filing accepted after 2017-12-31 is opened.

Rules (retro/README.md, "AIG 2014-2017"; decided before any 2014-2017 model was built or scored):
  - EPS: diluted EPS from continuing operations, GAAP, each year from the latest filing that reports it (the section's rule);
    'after-tax operating income' stays display only (it also removes realized gains and losses and hedging effects, which recur);
  - every year is tested for one-offs net of all the listed items: 2010 and 2011 stay out, 2012 to 2015 are kept, 2016 is a loss and out;
  - a quarter counts from the first filing with its consolidated revenues: the 10-Q or 10-K, where it follows the release by days;
  - the property and casualty line is AIG Property Casualty to Q3 2014, then the Commercial Insurance segment's own published line;
  - a year-ago book value the release does not print is the one the release of a year earlier gave;
  - the dividend is the latest declared quarterly rate; repurchases, sales and the National Indemnity agreement are 'capital' text.
"""
import argparse
import importlib.util
import json
import os
import re

_s = importlib.util.spec_from_file_location("gen_aig_2010", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_aig_2010.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)
g = G.g
norm, num, pct, r1, derived, CHECK = g.norm, g.num, g.pct, g.r1, g.derived, g.CHECK

# id: (accession, folder, main-document glob, published, filed, title, what it supports)
SRC = {
    "AG95": ("0001193125-14-051043", "eightk", "EX-99.1__*", "2014-02-14", "accepted 2014-02-13 16:04 ET, after the close: the next trading day", "AIG Q4 2013 results release (8-K, exhibit 99.1)", "the Q4 2013 General Insurance figures, EPS, one-off items and book value"),
    "AG96": ("0001193125-14-051411", "eightk", "EX-99.1__*", "2014-02-14", "accepted 2014-02-13 17:08 ET, after the close: the next trading day", "AIG press release of 2014-02-13 (8-K, exhibit 99.1)", "the $0.125 dividend and the repurchase authorization"),
    "AG97": ("0001047469-14-001096", "tenk", "10-K__*", "2014-02-21", "accepted 2014-02-20 16:11 ET, after the close: the next trading day", "AIG FY2013 10-K", "2009-2013 EPS and revenue, the 2011-2013 diluted share counts, the business and the quarterly table"),
    "AG98": ("0000005272-14-000007", "tenq", "10-Q__*", "2014-05-06", "accepted 2014-05-05 16:02 ET, after the close: the next trading day", "AIG Q1 2014 10-Q", "the Q1 2014 statement of income"),
    "AG99": ("0001193125-14-182428", "eightk", "EX-99.1__*", "2014-05-06", "accepted 2014-05-05 16:10 ET, after the close: the next trading day", "AIG Q1 2014 results release (8-K, exhibit 99.1)", "the Q1 2014 print"),
    "AG100": ("0001193125-14-199289", "eightk", "EX-99.1__*", "2014-05-15", "accepted 2014-05-14 17:16 ET, after the close: the next trading day", "AIG press release of 2014-05-14 (8-K, exhibit 99.1)", "the closing of the ILFC sale"),
    "AG101": ("0001193125-14-227901", "eightk", "EX-99.1__*", "2014-06-06", "accepted 2014-06-06 08:34 ET, before the open", "AIG press release of 2014-06-05 (8-K, exhibit 99.1)", "the June 2014 repurchase authorization"),
    "AG102": ("0000005272-14-000010", "tenq", "10-Q__*", "2014-08-05", "accepted 2014-08-04 16:04 ET, after the close: the next trading day", "AIG Q2 2014 10-Q", "the Q2 2014 statement of income"),
    "AG103": ("0001193125-14-293471", "eightk", "EX-99.1__*", "2014-08-05", "accepted 2014-08-04 16:10 ET, after the close: the next trading day", "AIG Q2 2014 results release (8-K, exhibit 99.1)", "the Q2 2014 print"),
    "AG104": ("0000005272-14-000013", "tenq", "10-Q__*", "2014-11-04", "accepted 2014-11-03 16:06 ET, after the close: the next trading day", "AIG Q3 2014 10-Q", "the Q3 2014 statement of income"),
    "AG105": ("0001193125-14-394070", "eightk", "EX-99.1__*", "2014-11-04", "accepted 2014-11-03 16:14 ET, after the close: the next trading day", "AIG Q3 2014 results release (8-K, exhibits 99.1 and 99.2)", "the Q3 2014 print and the repurchase authorization"),
    "AG106": ("0001193125-15-046735", "eightk", "EX-99.1__*", "2015-02-13", "accepted 2015-02-12 16:12 ET, after the close: the next trading day", "AIG Q4 2014 results release (8-K, exhibits 99.1 and 99.2)", "the Q4 2014 insurance figures, EPS, one-off items and book value; the repurchase authorization"),
    "AG107": ("0000005272-15-000002", "tenk", "10-K__*", "2015-02-23", "accepted 2015-02-20 17:07 ET, after the close: the next trading day", "AIG FY2014 10-K", "2010-2014 EPS and revenue, the 2012-2014 diluted share counts, the business and the quarterly table"),
    "AG108": ("0001193125-15-161887", "eightk", "EX-99.1__*", "2015-05-01", "accepted 2015-04-30 16:13 ET, after the close: the next trading day", "AIG Q1 2015 results release (8-K, exhibits 99.1 and 99.2)", "the Q1 2015 insurance figures and book value; the repurchase authorization"),
    "AG109": ("0000005272-15-000006", "tenq", "10-Q__*", "2015-05-05", "accepted 2015-05-04 16:02 ET, after the close: the next trading day", "AIG Q1 2015 10-Q", "the Q1 2015 statement of income"),
    "AG110": ("0001193125-15-212622", "eightk", "EX-99.1__*", "2015-06-04", "accepted 2015-06-04 08:01 ET, before the open", "AIG press release of 2015-06-03 (8-K, exhibit 99.1)", "the sale of the AerCap shares"),
    "AG111": ("0000005272-15-000009", "tenq", "10-Q__*", "2015-08-04", "accepted 2015-08-03 16:10 ET, after the close: the next trading day", "AIG Q2 2015 10-Q", "the Q2 2015 statement of income"),
    "AG112": ("0001193125-15-274857", "eightk", "EX-99.1__*", "2015-08-04", "accepted 2015-08-03 16:17 ET, after the close: the next trading day", "AIG Q2 2015 results release (8-K, exhibits 99.1 and 99.2)", "the Q2 2015 print, the $0.28 dividend and the repurchase authorization"),
    "AG113": ("0000005272-15-000018", "tenq", "10-Q__*", "2015-11-03", "accepted 2015-11-02 16:23 ET, after the close: the next trading day", "AIG Q3 2015 10-Q", "the Q3 2015 statement of income"),
    "AG114": ("0001193125-15-362365", "eightk", "EX-99.1__*", "2015-11-03", "accepted 2015-11-02 16:24 ET, after the close: the next trading day", "AIG Q3 2015 results release (8-K, exhibit 99.1)", "the Q3 2015 print"),
    "AG115": ("0001193125-15-405000", "eightk", "EX-99.1__*", "2015-12-17", "accepted 2015-12-16 17:13 ET, after the close: the next trading day", "AIG press release of 2015-12-16 (8-K, exhibit 99.1)", "the December 2015 repurchase authorization"),
    "AG116": ("0001193125-16-437433", "eightk", "EX-99.1__*", "2016-01-26", "accepted 2016-01-26 07:14 ET, before the open", "AIG strategy update of 2016-01-26 (8-K, exhibits 99.1 and 99.3)", "the capital return commitment to 2017 and the reserve charge"),
    "AG117": ("0001193125-16-459857", "eightk", "EX-99.1__*", "2016-02-12", "accepted 2016-02-11 16:24 ET, after the close: the next trading day", "AIG Q4 2015 results release (8-K, exhibits 99.1 and 99.2)", "the Q4 2015 insurance figures, EPS, one-off items and book value; the $0.32 dividend"),
    "AG118": ("0000005272-16-000035", "tenk", "10-K__*", "2016-02-22", "accepted 2016-02-19 17:15 ET, after the close: the next trading day", "AIG FY2015 10-K", "2011-2015 EPS and revenue, the 2013-2015 diluted share counts, the business and the quarterly table"),
    "AG119": ("0000005272-16-000041", "tenq", "10-Q__*", "2016-05-03", "accepted 2016-05-02 16:20 ET, after the close: the next trading day", "AIG Q1 2016 10-Q", "the Q1 2016 statement of income"),
    "AG120": ("0001193125-16-572639", "eightk", "EX-99.1__*", "2016-05-03", "accepted 2016-05-02 16:21 ET, after the close: the next trading day", "AIG Q1 2016 results release (8-K, exhibit 99.1)", "the Q1 2016 print"),
    "AG121": ("0001193125-16-668375", "eightk", "EX-99.1__*", "2016-08-03", "accepted 2016-08-02 16:22 ET, after the close: the next trading day", "AIG Q2 2016 results release (8-K, exhibits 99.1 and 99.2)", "the Q2 2016 print and the repurchase authorization"),
    "AG122": ("0000005272-16-000046", "tenq", "10-Q__*", "2016-08-03", "accepted 2016-08-02 16:24 ET, after the close: the next trading day", "AIG Q2 2016 10-Q", "the Q2 2016 statement of income"),
    "AG123": ("0001193125-16-682511", "eightk", "8-K__*", "2016-08-16", "accepted 2016-08-16 07:28 ET, before the open", "AIG 8-K of 2016-08-16 (Item 1.01)", "the agreement to sell United Guaranty"),
    "AG124": ("0001193125-16-757096", "eightk", "EX-99.1__*", "2016-11-03", "accepted 2016-11-02 16:23 ET, after the close: the next trading day", "AIG Q3 2016 results release (8-K, exhibits 99.1 and 99.2)", "the Q3 2016 insurance figures and book value; the repurchase authorization"),
    "AG125": ("0000005272-16-000052", "tenq", "10-Q__*", "2016-11-04", "accepted 2016-11-03 16:37 ET, after the close: the next trading day", "AIG Q3 2016 10-Q", "the Q3 2016 statement of income"),
    "AG126": ("0001193125-17-000334", "eightk", "EX-99.1__*", "2017-01-03", "accepted 2017-01-03 08:13 ET, before the open", "AIG press release of 2017-01-03 (8-K, exhibit 99.1)", "the closing of the United Guaranty sale"),
    "AG127": ("0001193125-17-013683", "eightk", "EX-99.1__*", "2017-01-20", "accepted 2017-01-20 08:07 ET, before the open", "AIG press release of 2017-01-20 (8-K, exhibit 99.1)", "the reinsurance agreement with National Indemnity"),
    "AG128": ("0001193125-17-043498", "eightk", "EX-99.1__*", "2017-02-15", "accepted 2017-02-14 16:28 ET, after the close: the next trading day", "AIG Q4 2016 results release (8-K, exhibits 99.1 and 99.2)", "the Q4 2016 insurance figures, EPS and book value; the repurchase authorization"),
    "AG129": ("0000005272-17-000017", "tenk", "10-K__*", "2017-02-24", "accepted 2017-02-23 16:09 ET, after the close: the next trading day", "AIG FY2016 10-K", "2012-2016 EPS and revenue, the 2014-2016 diluted share counts, the business and the quarterly table"),
    "AG130": ("0001193125-17-156268", "eightk", "EX-99.1__*", "2017-05-04", "accepted 2017-05-03 16:23 ET, after the close: the next trading day", "AIG Q1 2017 results release (8-K, exhibits 99.1 and 99.2)", "the Q1 2017 insurance figures and book value; the repurchase authorization"),
    "AG131": ("0000005272-17-000024", "tenq", "10-Q__*", "2017-05-05", "accepted 2017-05-04 16:23 ET, after the close: the next trading day", "AIG Q1 2017 10-Q", "the Q1 2017 statement of income"),
    "AG132": ("0001193125-17-245867", "eightk", "EX-99.1__*", "2017-08-03", "accepted 2017-08-02 16:31 ET, after the close: the next trading day", "AIG Q2 2017 results release (8-K, exhibit 99.1)", "the Q2 2017 insurance figures and book value"),
    "AG133": ("0000005272-17-000031", "tenq", "10-Q__*", "2017-08-04", "accepted 2017-08-03 16:09 ET, after the close: the next trading day", "AIG Q2 2017 10-Q", "the Q2 2017 statement of income"),
    "AG134": ("0001193125-17-331048", "eightk", "EX-99.1__*", "2017-11-03", "accepted 2017-11-02 16:23 ET, after the close: the next trading day", "AIG Q3 2017 results release (8-K, exhibit 99.1)", "the Q3 2017 insurance figures and book value"),
    "AG135": ("0000005272-17-000044", "tenq", "10-Q__*", "2017-11-06", "accepted 2017-11-03 16:05 ET, after the close: the next trading day", "AIG Q3 2017 10-Q", "the Q3 2017 statement of income"),
}
OLD_IDS = 94                            # AG1 .. AG94 are the 2008-2013 sources
G.SRC = SRC                             # the 2010 reader looks its files up here


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the 2008-2013 fact sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "AIG.json"))
    a = ap.parse_args()
    base = json.load(open(a.facts_in, encoding="utf-8"))
    assert len(base["sources"]) == OLD_IDS and not set(base["sources"]) & set(SRC) and base["prints"][-1]["quarter"] == "Q3 2013"
    g.SRC = SRC
    X2 = {sid: G.Filing(a.filings, sid, "EX-99.2__*") for sid in ("AG105", "AG106", "AG108", "AG112", "AG117", "AG121", "AG124", "AG128", "AG130")}
    RES = G.Filing(a.filings, "AG116", "EX-99.3__*")
    F = {sid: G.Filing(a.filings, sid) for sid in SRC}
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    assert all("2014-01-01" <= pub(s) <= "2017-12-31" for s in SRC)
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5], "url": g.URL.format(nodash=s[0].replace("-", ""), acc=s[0]), "supports": s[6]}
               for sid, s in SRC.items()}
    cells = lambda ln: [num(c) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
    zeros = lambda ln: [0.0 if x is None else x for x in cells(ln)]
    m2 = lambda x: f"${x:,.2f}" if x >= 0 else f"$({-x:,.2f})"
    sg = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

    # ── the five-year tables of the four 10-Ks ──
    TABLES = {"AG97": 2013, "AG107": 2014, "AG118": 2015, "AG129": 2016}
    T, ROWS, GROUPS, SH, CR = {}, {}, {}, {}, {}
    for sid, y in TABLES.items():
        f, span, rows, t = F[sid], list(range(y, y - 5, -1)), [], {}
        end = next(i for i, x in enumerate(f.lines) if x.startswith("Total revenues |") and len(zeros(x)) == 5)
        s0 = max(i for i in range(end) if f.lines[i].startswith("Revenues"))
        assert any(re.search(r"\| " + r"(\(\w\))? \| ".join(str(k) for k in span), x) for x in f.lines[s0 - 3:s0]), (sid, "the table's years")

        def put(key, ln):
            v = zeros(ln)
            assert len(v) == 5, (sid, key, ln)
            rows.append(f.quote(ln))
            t[key] = dict(zip(span, v))

        comp = [(ln, zeros(ln)) for ln in f.lines[s0 + 1:end]]
        tot = zeros(f.lines[end])
        assert all(len(v) == 5 for _, v in comp) and all(abs(sum(v[k] for _, v in comp) - tot[k]) <= 2 for k in range(5)), (sid, "revenue components")
        put("rev", f.lines[end])
        prem = [(ln, v) for ln, v in comp if ln.startswith(("Premiums |", "Policy fees |"))]
        assert len(prem) == 2
        rows += [f.quote(ln) for ln, _ in prem]
        t["prem"] = {yy: sum(v[k] for _, v in prem) for k, yy in enumerate(span)}
        put("nii", next(ln for ln, _ in comp if ln.startswith("Net investment income |")))
        put("pre", next(x for x in f.lines[end:] if x.startswith("Income (loss) from continuing operations before income taxes") and len(zeros(x)) == 5))
        put("tax", next(x for x in f.lines[end:] if x.startswith("Income tax expense (benefit) |")))
        d0 = next(i for i in range(end, end + 60) if re.match(r"Diluted:?\s*$", f.lines[i]))
        assert re.match(r"Income( \(loss\))? from continuing operations \|", f.lines[d0 + 1]), f.lines[d0 + 1]
        put("eps", f.lines[d0 + 1])
        T[sid], ROWS[sid], gl = t, rows, []
        for ln, v in comp:
            f.quote(ln)
            if v[0] == 0:                       # a line without revenue in the year (aircraft leasing after its sale)
                continue
            gl.append([re.sub(r" \((losses|loss)\)", "", ln.split("|")[0].strip()), round(v[0] / 1000, 3), r1(pct(v[1], v[0])) if min(v[:2]) > 0 else None])
        assert abs(sum(x[1] for x in gl) - tot[0] / 1000) < 0.004
        GROUPS[sid] = {"groups": gl, "group_rows": [ln for ln, _ in comp], "groups_basis": f"FY{y % 100:02d} total revenues by line (FY{y % 100:02d} growth)"}
        i = next(i for i, x in enumerate(f.lines) if x.startswith("Weighted average shares outstanding:") and len(zeros(f.lines[i + 2])) == 3)
        assert f.lines[i + 2].startswith("Diluted |")
        SH[sid] = {yy: (round(x / 1e6, 6), f.quote(f.lines[i + 2])) for yy, x in zip((y, y - 1, y - 2), zeros(f.lines[i + 2]))}
        row, v = f.begins({"AG97": "Combined ratio | 101.3 | 108.5 | 108.7", "AG107": "Combined ratio | 100.2 | 101.6 | 110.9", "AG118": "Combined ratio | 115.0 | 100.2 | 101.6",
                           "AG129": "Combined ratio(b) | 133.1 | 114.5 | 100.0"}[sid])
        CR[sid] = v[0]
    PC, CP, CI = "AIG Property Casualty", "Commercial Insurance Property Casualty", "Commercial Insurance"

    # ── EPS: the readings, each year tested for one-offs net of all the listed items (after tax) ──
    prev = base["history_vintages"][-1]             # the FY2012 10-K's vintage: the years no later 10-K reports
    assert prev["published"] == "2013-02-22" and prev["sources"] == ["AG85"]
    OLD8 = -725.89
    assert m2(OLD8) in prev["eps_excluded"]["2008"]
    # 2010 and 2011: the tests of the earlier range on the revised income (attributable to AIG, from continuing operations)
    f = F["AG97"]
    f.quote("Income (loss) from continuing operations | 9,008 | 3,699 | 18,863 | 12,930 | (12,387)")
    f.quote("Net income (loss) attributable to AIG | 9,085 | 3,438 | 20,622 | 10,058 | (8,362)")
    f.quote("Income (loss) from discontinued operations, net of taxes | 84 | 1 | 2,467 | (645) | 2,661")
    F["AG107"].quote("Adjustment to federal deferred tax valuation allowance | (181) | (3,165) | (1,907) | (18,307) | 1,361")
    assert 13527 > 12930 - 13527 and 18307 > 20622 - 2467
    # 2012, now with the loss on the ILFC sale in continuing operations: the Q4 2013 release's own after-tax list
    f = F["AG95"]
    f.quote("Loss from divested businesses | 97 | 4,323 | (97.8) | 117 | 4,039 | (97.1)")
    f.quote("Uncertain tax positions and other tax adjustments | 65 | 200 | (67.5) | 791 | 543 | 45.7")
    f.quote("Legal reserves (settlements) related to legacy crisis matters | (399) | (129) | (209.3) | (460) | 353 | NM")
    f.quote("Deferred income tax valuation allowance releases | (540) | (116) | (365.5) | (3,237) | (1,911) | (69.4)")
    f.quote("Loss on extinguishment of debt | 125 | — | NM | 423 | 21 | NM")
    f.quote("Total net income (loss) from continuing operations attributable to noncontrolling interests | (5) | 9 | NM | 7 | 262 | (97.3)")
    f.quote("Income (loss) from continuing operations | 1,962 | (3,941) | NM | 9,008 | 3,699 | 143.5")
    n12, n13 = 4039 + 543 + 353 - 1911 + 21, 117 + 791 - 460 - 3237 + 423
    assert 0 < n12 < 3699 - 262 and 4039 > 3699 - 262, "FY2012: the items net are under the year's income, the sale loss alone is above it"
    assert n13 < 0 and -n13 < (9008 - 7) + n13, "FY2013: the net benefit is under the year's income without it"
    f = F["AG106"]
    f.quote("(Income) loss from divested businesses, including gain on sale of ILFC | (9) | 97 | NM | (1,462) | 117 | NM")
    f.quote("Loss on extinguishment of debt | 824 | 125 | NM | 1,483 | 423 | 250.6")
    f.quote("Deferred income tax valuation allowance releases | (20) | (540) | 96.3 | (181) | (3,237) | 94.4")
    f.quote("Legal settlements related to legacy crisis matters | (100) | (399) | 74.9 | (350) | (460) | 23.9")
    f.quote("Uncertain tax positions and other tax adjustments | 73 | 65 | 12.3 | 59 | 791 | (92.5)")
    n14 = -1462 + 1483 - 181 - 350 + 59
    assert abs(n14) < 1000
    f = F["AG117"]
    for x in ("Uncertain tax positions and other tax adjustments | (30) | 73 | NM | 112 | 59 | 89.8", "Deferred income tax valuation allowance (releases) charges | 49 | (20) | NM | 110 | (181) | NM",
              "Loss on extinguishment of debt | — | 824 | NM | 491 | 1,483 | (66.9)", "(Income) loss from divested businesses | 2 | (9) | NM | 16 | (1,462) | NM",
              "Non-operating litigation reserves and settlements | 3 | (100) | NM | (53) | (350) | 84.9", "Other (income) expense—net | 151 | — | NM | 151 | — | NM",
              "Reserve development related to non-operating run-off insurance business | — | — | NM | 20 | — | NM", "Restructuring and other costs | 145 | — | NM | 322 | — | NM",
              "After-tax operating income (loss) attributable to AIG | (1,348) | 1,371 | NM | 2,927 | 6,630 | (55.9)"):
        f.quote(x)
    n15 = 112 + 110 + 491 + 16 - 53 + 151 + 20 + 322
    assert 0 < n15 < 2222 - 26, "FY2015: the listed items are under the year's income"
    RES.quote("AIG STRENGTHENS LOSS RESERVES IN ITS NON-LIFE BUSINESS BY $3.6 BILLION PRE-TAX")
    F["AG129"].quote("Prior year unfavorable development | 5,788 | 4,119 | 703 | 557 | 421")
    F["AG128"].quote("After-tax operating income attributable to AIG per diluted share (a) | (2.72) | (1.07) | (154.2 | )% | 0.36 | 2.15 | (83.3 | )%")
    assert T["AG129"]["eps"][2016] == -0.70 and [T["AG118"]["eps"][y] for y in (2015, 2014, 2013, 2012)] == [1.65, 5.24, 6.08, 2.04]

    e = lambda sid, yy: m2(T[sid]["eps"][yy])
    loss = lambda x: f"a loss, {x} a share from continuing operations, and a loss on the company's adjusted figure too"
    ex10 = ("$16.02 a share from continuing operations with the $13.5 billion after-tax gain on sales of businesses, mostly the AIA public offering, in it, more than the year's "
            "income without it (a loss): a year distorted by a one-off benefit")
    ex11 = ("$9.65 a share from continuing operations with the $18.3 billion deferred tax valuation allowance release in it, more than all of the year's income attributable to AIG: a year distorted by a one-off benefit")
    ex16 = ("a loss, $(0.70) a share from continuing operations; the company's after-tax operating figure of $0.36 also removes realized capital losses and hedging effects, which recur, so no "
            "company figure leaves out only one-offs")
    opn = "the company's 'after-tax operating income' also removes realized capital gains and losses and hedging effects, which recur, so it is not used"
    keep7 = prev["normalization"][prev["normalization"].index("FY07 is kept"):prev["normalization"].index("; FY12 is kept")]
    keep12 = (f"FY12 is kept at $2.04: the after-tax loss of $4.0 billion on businesses sold or to be sold, mostly ILFC, is above the year's $3.4 billion of income, but the year's listed one-off "
              f"items net of the $1.9 billion valuation allowance release are ${n12 / 1000:.1f} billion, under it")
    keep13 = f"FY13 is kept at $6.08: its listed one-off items, the $3.2 billion valuation allowance release among them, add ${-n13 / 1000:.1f} billion net to $9.0 billion of income"
    keep14 = "FY14 is kept at $5.24: the after-tax gain on the ILFC sale ($1.5 billion) and the losses on debt repurchases ($1.5 billion) offset each other"
    keep15 = (f"FY15 is kept at $1.65: its listed one-off items are ${n15 / 1000:.1f} billion after tax against $2.2 billion of income; the $3.6 billion pre-tax reserve charge of the fourth quarter is "
              "prior year development, which recurs and which the company leaves inside its own operating figure")

    # ── the 10-Ks' words ──
    k13, k14, k15, k16 = F["AG97"], F["AG107"], F["AG118"], F["AG129"]
    for q in (k13, k14):
        assert not re.search(r"\bcloud", q.flat, re.I), q.sid
    for q in (k15, k16):
        q.quote("Customer’s Accounting for Fees Paid in a Cloud Computing Arrangement")
        n = len(re.findall(r"\bcloud", q.flat, re.I))
        i = q.flat.index("Accounting for Fees Paid in a Cloud Computing Arrangement")
        assert n and all(abs(m.start() - i) < 2500 or "Cloud Computing Arrangement" in q.flat[m.start():m.start() + 40] for m in re.finditer(r"\bcloud", q.flat, re.I)), q.sid
    for q in (k13, k14, k15, k16):
        assert not re.search(r"e-commerce|ecommerce|online retail|\bstreaming|cord.cutting|fossil|decarboni|low.carbon|stranded", q.flat, re.I), q.sid
        assert not re.search(r"cyclical", re.sub(r"Consumer (non)?cyclical", "", q.flat), re.I), q.sid
    cat = "with implications for the insurance industry in areas such as catastrophe risk perception, pricing and modeling assumptions."
    ecom = lambda y: f"the FY{y} 10-K does not mention e-commerce"
    strm = lambda y: f"the FY{y} 10-K does not mention streaming"
    ener = lambda q, y: f"the FY{y} 10-K speaks of climate change as a risk '{q.quote(cat)}', not of stranded reserves"
    cl_acct = lambda y: f"the FY{y} 10-K names cloud computing only in an accounting standard on software fees"
    NOTES = {"AG97": {"cloud_note": "the FY2013 10-K does not contain the word cloud", "theme_notes": {"ECOMMERCE": ecom(2013)}},
             "AG107": {"cloud_note": "the FY2014 10-K does not contain the word cloud", "theme_notes": {"ECOMMERCE": ecom(2014), "STREAMING": strm(2014), "ENERGY_TRANSITION": ener(k14, 2014)}},
             "AG118": {"cloud_note": cl_acct(2015), "theme_notes": {"ECOMMERCE": ecom(2015), "STREAMING": strm(2015), "ENERGY_TRANSITION": ener(k15, 2015)}},
             "AG129": {"cloud_note": cl_acct(2016), "theme_notes": {"ECOMMERCE": ecom(2016), "STREAMING": strm(2016), "ENERGY_TRANSITION": ener(k16, 2016)}}}
    dur = "the 10-K never calls AIG or its insurance business cyclical, so DURABLE (label only)"
    L13 = "leading international insurance organization serving customers in more than 130 countries."
    LG = "leading global insurance organization serving customers in more than {} countries and jurisdictions."
    seg13 = k13.quote("We report the results of our operations through two reportable segments: AIG Property Casualty and AIG Life and Retirement.")
    seg14 = k14.quote("The new operating structure includes two reportable segments, Commercial Insurance and Consumer Insurance, and a Corporate and Other category.")
    seg15 = k15.quote("We report the results of our operations through two reportable segments: Commercial Insurance and Consumer Insurance.")
    res15 = k15.quote("in the fourth quarter of 2015, we recorded a net charge of $3.6 billion to strengthen our Non-Life Insurance Companies' loss reserves")
    res16 = k16.quote("in the fourth quarters of 2016 and 2015, we recorded net charges of $5.6 billion and $3.6 billion, respectively, to strengthen")
    WHY = {"AG97": f"AIG is 'a {k13.quote(L13)}' (FY2013 10-K, Note 1); '{seg13}' (Item 7); {dur}",
           "AG107": f"AIG is 'a {k14.quote(LG.format(100))}' (FY2014 10-K, Note 1); '{seg14}' (Item 7); {dur}",
           "AG118": f"AIG is 'a {k15.quote(LG.format(100))}' (FY2015 10-K, Note 1); '{seg15}' (Item 7); '{res15}' (Item 1A); {dur}",
           "AG129": f"AIG is 'a {k16.quote(LG.format(80))}' (FY2016 10-K, Note 1); '{res16}' its loss reserves (Item 1A); {dur}"}
    BL = {"AG97": "insurance: AIG Property Casualty and AIG Life and Retirement", "AG107": "insurance: Commercial Insurance and Consumer Insurance",
          "AG118": "insurance: Commercial Insurance and Consumer Insurance", "AG129": "insurance: Commercial Insurance and Consumer Insurance"}
    ilfc = "with International Lease Finance Corporation back in continuing operations"
    old = "2007 from the 8-K of 2012-05-04"
    SC = {"AG97": f"2009-2013 {ilfc}, the FY2013 10-K; 2008 from the FY2012 10-K; {old}, 2006 from the FY2010 10-K and 2005 from the 8-K of 2010-11-05; the year before 2005 as an earlier 10-K reports it",
          "AG107": f"2010-2014 {ilfc} to its sale, the FY2014 10-K; 2009 from the FY2013 10-K, 2008 from the FY2012 10-K; {old}, 2006 from the FY2010 10-K and 2005 from the 8-K of 2010-11-05",
          "AG118": f"2011-2015 from the FY2015 10-K, 2010 from the FY2014 10-K, 2009 from the FY2013 10-K, 2008 from the FY2012 10-K; {old} and 2006 from the FY2010 10-K",
          "AG129": f"2012-2016 from the FY2016 10-K, 2011 from the FY2015 10-K, 2010 from the FY2014 10-K, 2009 from the FY2013 10-K, 2008 from the FY2012 10-K; {old}"}
    KEEP = {"AG97": [keep12, keep13], "AG107": [keep12, keep13, keep14], "AG118": [keep12, keep13, keep14, keep15], "AG129": [keep12, keep13, keep14, keep15]}
    BV = {"AG97": 68.62, "AG107": 77.69, "AG118": 75.10, "AG129": 76.66}
    GN = {"AG97": PC, "AG107": CP, "AG118": CP, "AG129": CI}
    ORDER = list(TABLES)

    def vintage(sid):
        y, order, t = TABLES[sid], ORDER[:ORDER.index(sid) + 1], T[sid]
        years = [str(k) for k in range(y - 9, y + 1)]
        eps, es, ep, rev, rs, sh, ss, sp, sr = ({} for _ in range(9))
        for k in years:
            s = next((s for s in reversed(order) if int(k) in T[s]["eps"]), None)
            if s:
                eps[k], es[k], ep[k], rev[k], rs[k] = T[s]["eps"][int(k)], s, pub(s), round(T[s]["rev"][int(k)] / 1000, 3), s
            else:
                eps[k] = prev["eps_normalized"].get(k, OLD8 if k == "2008" else None)
                es[k], ep[k], rev[k], rs[k] = (prev[x][k] for x in ("eps_sources", "eps_published", "revenue_usd_b", "revenue_sources"))
            s = next((s for s in reversed(order) if int(k) in SH[s]), None)
            if s:
                sh[k], sr[k], ss[k], sp[k] = *SH[s][int(k)], s, pub(s)
            else:
                sh[k], sr[k], ss[k], sp[k] = (prev[x][k] for x in ("diluted_shares_m", "shares_rows", "shares_sources", "shares_published"))
        assert None not in eps.values()
        excl = {k: v for k, v in {"2008": loss(m2(OLD8)), "2009": loss(e("AG97", 2009)), "2010": ex10, "2011": ex11, "2016": ex16}.items() if k in eps}
        assert eps.get("2010", 16.02) == 16.02 and eps.get("2011", 9.65) == 9.65
        lbl = f"FY{y % 100:02d}"
        v = {"published": pub(sid), "sources": [sid], "company": "American International Group, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": {k: x for k, x in eps.items() if k not in excl}, "eps_sources": es, "eps_published": ep, "eps_excluded": excl, "eps_first_excluded": {},
             "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss, "shares_published": sp, "shares_rows": sr,
             "margin_signal_name": "Pre-tax margin change", "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income (loss) from continuing operations before income taxes {sg(t['pre'][y])} / total revenues {sg(t['rev'][y])} ({SRC[sid][5]})",
             "prev_fy_combined_ratio": CR[sid], "gi_name": GN[sid], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])),
             "prev_fy_npe_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income taxes {sg(t['tax'][y])} on pre-tax {sg(t['pre'][y])}, as published",
             "pe_window_start": None, "fiscal_year": "years ended December 31", "dividend_annual": 0.0, "rows": ROWS[sid], "business_line": BL[sid], "kind": "DURABLE",
             "why": WHY[sid], "book_value_ps": BV[sid], **GROUPS[sid],
             "normalization": "; ".join(["diluted EPS from continuing operations before the cumulative effect of accounting changes, GAAP, each year from the latest filing that reports it "
                                         f"({SC[sid]})", opn, keep7, *KEEP[sid]]), **NOTES[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        return v

    vs = [vintage(s) for s in TABLES]
    assert [len(v["eps_normalized"]) for v in vs] == [6, 6, 6, 5]

    # ── the prints ──
    prints, ST = [], {}
    rows13 = base["prints"][-1]["rows"]["statement"]               # the nine months of 2013, as the Q3 2013 10-Q printed them
    nine = lambda *labs: [sum(cells(next(x for x in rows13 if x.startswith(lab)))[k] for lab in labs) for k in (2, 3)]
    ST[(2013, 3)] = {"npe": ([x for x in rows13 if x.startswith(("Premiums |", "Policy fees |"))], [0, 0] + nine("Premiums |", "Policy fees |")),
                     "nii": ([x for x in rows13 if x.startswith("Net investment income |")], [0, 0] + nine("Net investment income |"))}
    MARKS = "realized capital gains and losses and the fair value marks"
    pc = lambda x: "no value over a negative base" if x is None else f"{x:+.1f}%"

    def statement(sid, n):
        f = F[sid]
        end = next(i for i, x in enumerate(f.lines) if x.startswith("Total revenues |") and len(zeros(x)) == n)
        s0 = max(i for i in range(end) if f.lines[i].startswith("Revenues"))
        assert end - s0 < 16
        rn = lambda ln: (f.quote(ln), zeros(ln))
        pr = [rn(ln) for ln in f.lines[s0:end] if ln.startswith(("Premiums |", "Policy fees |"))]
        nii = rn(next(ln for ln in f.lines[s0:end] if ln.startswith("Net investment income |")))
        j = next(i for i in range(end, end + 30) if re.match(r"Income( \(loss\))? from continuing operations before", f.lines[i]))
        pre = rn(f.lines[j] if "|" in f.lines[j] else f.lines[j + 1])
        d = next(i for i in range(j, j + 40) if re.match(r"Diluted:", f.lines[i]))
        eps = rn(f.lines[d + 1])
        w = next(i for i in range(d, d + 8) if f.lines[i].startswith("Weighted average shares outstanding"))
        shs = rn(f.lines[w + 2])
        assert "from continuing operations" in eps[0] and shs[0].startswith("Diluted") and len(pr) == 2
        out = {"npe": ([x[0] for x in pr], [sum(x[1][k] for x in pr) for k in range(n)]), "nii": ([nii[0]], nii[1]), "rev": ([f.quote(f.lines[end])], zeros(f.lines[end])),
               "pre": ([pre[0]], pre[1]), "eps": ([eps[0]], eps[1]), "shs": ([shs[0]], shs[1])}
        assert all(len(v[1]) == n for v in out.values()), (sid, out)
        return out

    def fourth(sid):
        """The last quarter's revenues, pre-tax income, diluted EPS and shares of a 10-K's quarterly table (labels may wrap)."""
        f = F[sid]
        j = next(i for i, x in enumerate(f.lines) if re.match(r"\d+\. quarterly financial information \(unaudited\)", x, re.I) and
                 any(z.startswith("Total revenues |") for z in f.lines[i:i + 12]))
        nxt = lambda i: next(x for x in f.lines[i:i + 6] if len(cells(x)) >= 8 and None not in cells(x)[-2:])
        at = lambda rx, i: next(k for k in range(i, i + 70) if re.match(rx, f.lines[k]))
        d = at(r"Diluted:", j)
        got = {"rev": nxt(at(r"Total revenues \|", j)), "pre": nxt(at(r"Income( \(loss\))? from continuing", j)), "eps": nxt(d + 1), "shs": nxt(at(r"Diluted \|", d + 1))}
        assert "operations before income tax" in got["pre"] and "operations |" in got["eps"], got
        return {k: ([f.quote(x)], cells(x)[-2:]) for k, x in got.items()}

    def add(q, y, rel, fil, gi, next_print, late=False, note="", lab=None, bv_from=None, npe_rows=None, npe_less=None):
        fr = F[rel]
        lab = lab or {}
        npw = fr.begins(lab.get("npw", "Net premiums written |"))
        cr = fr.begins(lab.get("cr", "Combined ratio |"))
        if npe_rows:                                  # the segment's earned premiums from the 10-Q's or 10-K's own lines
            z = [F[fil].begins(x) for x in npe_rows]
            npe = ([x[0] for x in z], [sum(x[1][k] for x in z) for k in (0, 1)])
            if npe_less:
                z = F[npe_less[0]].begins(npe_less[1])
                npe = (npe[0] + [z[0]], [npe[1][k] - z[1][3 + k] for k in (0, 1)])
        else:
            z = fr.begins("Net premiums earned |")
            npe = ([z[0]], z[1])
        npw2 = npw[1][1]
        extra = []
        if lab.get("npw_prior"):                      # the release prints the two years' quarters in two tables
            z = fr.begins(lab["npw_prior"])
            npw2, extra = z[1][0], [z[0]]
        ln = next(x for x in fr.lines if re.match(r"Book value per common share( \(\w\))? \|", x) and len([z for z in cells(x) if z is not None]) >= 2)
        bv = (fr.quote(ln), [z for z in cells(ln) if z is not None])
        op = fr.begins("After-tax operating income " + ("(loss) " if (q, y) == (3, 2017) else "") + "attributable to AIG per diluted share")
        rows = {"release": [npw[0], *extra, *npe[0], cr[0], bv[0], op[0]]}
        if q < 4:
            st = statement(fil, 2 if q == 1 else 4)
            ST[(y, q)] = st
            v = {k: st[k][1][:2] for k in st}
            rows["statement"] = [x for k in ("npe", "nii", "rev", "pre", "eps", "shs") for x in st[k][0]]
            basis = "the 10-Q's statement of income"
        else:
            z, t, st = fourth(fil), T[fil], ST[(y, 3)]
            v = {k: x[1] for k, x in z.items()}
            for k, tk in (("npe", "prem"), ("nii", "nii")):
                v[k] = [t[tk][y] - st[k][1][2], t[tk][y - 1] - st[k][1][3]]
            rows["statement"] = [x for k in ("rev", "pre", "eps", "shs") for x in z[k][0]] + [x for k in ("npe", "nii") for x in st[k][0]]
            basis = "the 10-K: revenues and pre-tax income from its quarterly table, premiums and investment income the year less the nine months"
        bv0 = bv[1][1]
        if bv_from:
            bv0 = next(p for p in prints if p["quarter"] == bv_from)["bvps_now"]
            note = "; ".join(x for x in (note, f"the release compares book value per share with the quarter before; the year-ago figure is the one the {bv_from} release gave") if x)
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": (prints or base["prints"])[-1]["raw"]["revenue_m"], "npe_m": v["npe"][0],
               "npe_prior_m": v["npe"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "gi_npw_m": npw[1][0], "gi_npw_prior_m": npw2, "gi_npe_m": npe[1][0], "gi_npe_prior_m": npe[1][1], "cr": cr[1][0], "cr_prior": cr[1][1], "bvps": bv[1][0], "bvps_prior": bv0}
        d, shares = derived(raw), round(v["shs"][0] / 1e6, 3)
        published, filed = pub(rel), SRC[rel][4]
        form = "10-Q" if q < 4 else "10-K"
        if late:
            published = pub(fil)
            filed = f"release {SRC[rel][4]}; its {form}, the first filing with the quarter's consolidated revenues, {SRC[fil][4]}"
            n_ = f"the release of {re.search(r'accepted (\S+)', SRC[rel][4]).group(1)} prints no consolidated revenues, so the quarter counts from its {form}"
            note = "; ".join(x for x in (n_, note) if x)
            assert f"{raw['revenue_m']:,.0f}" not in fr.flat, (rel, "the release prints the quarter's revenues")
        prints.append({
            "quarter": f"Q{q} {y}", "fy": y, "q": q, "published": published, "source": rel, "extra_sources": [fil], "release": SRC[rel][3], "release_time": filed, "raw": raw, **d,
            "bvps_now": raw["bvps"], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": shares, "next_print": next_print,
            "sales_note": f"total revenues {sg(raw['revenue_m'])} vs {sg(raw['revenue_prior_m'])} a year earlier ({pc(d['sales_pct'])}; {basis}), {MARKS} in",
            "npe_note": f"premiums and policy fees {sg(raw['npe_m'])} ({pc(d['npe_pct'])}), net investment income {sg(raw['nii_m'])} ({pc(d['nii_pct'])}); {gi} net premiums written {sg(raw['gi_npw_m'])} ({pc(d['npw_pct'])}), combined ratio {raw['cr']:.1f} vs {raw['cr_prior']:.1f}",
            "eps_note": f"quarter EPS from continuing operations {m2(v['eps'][0])} vs {m2(v['eps'][1])} (diluted); the company's after-tax operating figure {m2(op[1][0])} vs {m2(op[1][1])}; pre-tax income (loss) from continuing operations {sg(raw['pretax_m'])} vs {sg(raw['pretax_prior_m'])}",
            "shares_note": f"{shares:,.1f}M average diluted shares in the quarter; book value per share {m2(raw['bvps'])} vs {m2(raw['bvps_prior'])} a year earlier", "gi_name": gi, "rows": rows,
            "note": "each year-ago figure is this report's own column unless a note says otherwise; the quarter before is as its own report printed it" + (f"; {note}" if note else "")})

    N1, N2, N3, N4 = "Q2 {} earnings (August)", "Q3 {} earnings (early November)", "Q4 {} earnings (February)", "Q1 {} earnings (May)"
    add(4, 2013, "AG95", "AG97", PC, N4.format(2014), late=True, note="this report has the aircraft lessor back in continuing operations, the nine months and the quarter before were printed without it")
    add(1, 2014, "AG99", "AG98", PC, N1.format(2014))
    add(2, 2014, "AG103", "AG102", PC, N2.format(2014), note="the aircraft lessor's revenues end with its sale on May 14, 2014")
    add(3, 2014, "AG105", "AG104", PC, N3.format(2014))
    seg = "the combined ratio is that of the Commercial Insurance segment's property casualty business from this report on, because the former property and casualty total is no longer published"
    add(4, 2014, "AG106", "AG107", CP, N4.format(2015), late=True, note=seg)
    add(1, 2015, "AG108", "AG109", CP, N1.format(2015), late=True)
    add(2, 2015, "AG112", "AG111", CP, N2.format(2015))
    add(3, 2015, "AG114", "AG113", CP, N3.format(2015))
    add(4, 2015, "AG117", "AG118", CP, N4.format(2016), late=True)
    add(1, 2016, "AG120", "AG119", CP, N1.format(2016))
    add(2, 2016, "AG121", "AG122", CP, N2.format(2016), bv_from="Q2 2015")
    add(3, 2016, "AG124", "AG125", CP, N3.format(2016), late=True, bv_from="Q3 2015")
    add(4, 2016, "AG128", "AG129", CI, N4.format(2017), late=True, bv_from="Q4 2015",
        lab={"npw": "Total Commercial Insurance | 3,702 |", "npw_prior": "Total Commercial Insurance | 4,639 |", "cr": "Combined ratio | 241.6 | 163.3"}, npe_rows=["Premiums | 18,100 | 19,715"], npe_less=("AG125", "Net premiums earned | 4,495 | 5,040"),
        note="the segment's line covers all of Commercial Insurance from this report on; its earned premiums (a record, not shown) are the year less the nine months, whose line covered property casualty only")
    assert "75.10" in prints[-1]["rows"]["release"][-2]
    add(1, 2017, "AG130", "AG131", CI, N1.format(2017), late=True, bv_from="Q1 2016", npe_rows=["Net premiums earned | 2,157 | 2,834", "Net premiums earned | 1,595 | 1,911"])
    add(2, 2017, "AG132", "AG133", CI, N2.format(2017), late=True, npe_rows=["Net premiums earned | 2,110 | 2,726", "Net premiums earned | 1,609 | 1,962"])
    add(3, 2017, "AG134", "AG135", CI, N3.format(2017), late=True, npe_rows=["Net premiums earned | 2,245 | 2,610", "Net premiums earned | 1,570 | 1,865"])
    for p in prints[-2:]:                             # these releases print the year-ago book value themselves
        assert p["raw"]["bvps_prior"] == next(x for x in prints if x["quarter"] == f"Q{p['q']} 2016")["bvps_now"]
    assert [p["bvps_now"] for p in prints if p["q"] == 4] == list(BV.values())
    assert {p["quarter"]: p["eps_q"] for p in prints if p["q"] == 4} == {"Q4 2013": 1.33, "Q4 2014": 0.49, "Q4 2015": -1.50, "Q4 2016": -2.93}

    # ── dividends and capital ──
    D = lambda sid, f, rate, q_: {"published": pub(sid), "quarterly": rate, "source": sid, "note": f"${rate * 4:.2f} a year, ${rate:g} a quarter ('" + f.quote(q_) + "')"}
    dividends = [D("AG96", F["AG96"], 0.125, "Declared a dividend of $0.125 per share on AIG common stock, par value $2.50 per share (AIG Common Stock), an increase of $0.025."),
                 D("AG112", X2["AG112"], 0.28, "Declared a 124 percent increase in the quarterly dividend to $0.28 per share on AIG Common Stock"),
                 D("AG117", X2["AG117"], 0.32, "Declared a 14 percent increase in the quarterly dividend to $0.32 per share on AIG Common Stock")]
    C = lambda sid, text, *qs, f=None: {"published": pub(sid), "source": sid, "text": text.format(*["'" + (f or F[sid]).quote(q) + "'" for q in qs])}
    rep = lambda amt: f"repurchase of additional shares of AIG Common Stock with an aggregate purchase price of up to ${amt} billion"
    R = lambda sid, day, amt, f=None: C(sid, f"the Board on {day} authorized the {{0}}", rep(amt), f=f)
    capital = [
        R("AG96", "February 13, 2014", "1.0"),
        C("AG100", "on May 14, 2014 AIG completed the sale of International Lease Finance Corporation to AerCap {0}", "in exchange for consideration of $3.0 billion of cash and 97,560,976 newly issued AerCap common shares"),
        R("AG101", "June 5, 2014", "2.00"),
        R("AG105", "November 3, 2014", "1.5", X2["AG105"]),
        R("AG106", "February 12, 2015", "2.5", X2["AG106"]),
        R("AG108", "April 30, 2015", "3.5", X2["AG108"]),
        C("AG110", "on June 3, 2015 AIG {0}", "priced the sale of a total of 86,883,274 ordinary shares of AerCap Holdings N.V."),
        R("AG112", "August 3, 2015", "5.0", X2["AG112"]),
        R("AG115", "December 16, 2015", "3.0"),
        C("AG116", "on January 26, 2016 {0}, and AIG set out {1}", "The Board of Directors has committed to return at least $25 billion of capital to shareholders over the next two years",
          "an initial public offering of United Guaranty Corporation (UGC) in mid-2016 to sell up to 19.9% of the outstanding shares"),
        R("AG117", "February 11, 2016", "5.0", X2["AG117"]),
        R("AG121", "August 2, 2016", "3.0", X2["AG121"]),
        C("AG123", "an agreement of August 15, 2016 {0} to Arch Capital Group; {1}", "to sell its 100 percent interest (the “Transaction”) in United Guaranty Corporation (“UGC”)", "Total consideration for the Transaction is $3.4 billion"),
        R("AG124", "November 2, 2016", "3.0", X2["AG124"]),
        C("AG126", "on December 31, 2016 AIG {0}", "successfully completed the sale of United Guaranty Corporation (UGC) to Arch Capital Group Limited"),
        C("AG127", "AIG has {0}, for {1}", "entered into a binding term sheet for an adverse development reinsurance agreement, effective January 1, 2016, with National Indemnity Company (NICO), a subsidiary of Berkshire Hathaway Inc.",
          "$9.8 billion payable in full by June 30, 2017"),
        R("AG128", "February 14, 2017", "3.5", X2["AG128"]),
        R("AG130", "May 3, 2017", "2.5", X2["AG130"]),
    ]

    # ── recorded, not encoded ──
    f = F["AG116"]
    targets = {"source": "AG116", "published": pub("AG116"), "quotes": [f.quote("a consolidated ROE target of ~9% by 2017, reflecting 10.3% to 10.7% in the operating portfolio."),
                                                                        f.quote("Reducing $1.6 Billion in Expenses within Two Years")],
               "use": "targets to 2017 for the return on equity, expenses and an accident year loss ratio, none for EPS or revenue: not a guide, not encoded"}

    out = json.loads(json.dumps(base))
    out["sources"].update(sources)
    out["history_vintages"] += vs
    out["prints"] += prints
    out["dividends"] += dividends
    out["capital"] += capital
    out["targets_2016"] = targets
    for k, v in base.items():                         # every earlier fact is unchanged
        if isinstance(v, list):
            assert out[k][:len(v)] == v, k
        elif k == "sources":
            assert list(out[k].items())[:len(v)] == list(v.items())
        else:
            assert out[k] == v, k
    for k in ("history_vintages", "prints", "dividends", "capital"):
        d = [x["published"] for x in out[k]]
        assert d == sorted(d), (k, d)
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(CHECK, open(os.path.join(a.filings, "checklist_aig_2014.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(capital)} capital notes, +{len(sources)} sources; {sum(map(len, CHECK.values()))} strings to verify")


if __name__ == "__main__":
    main()
