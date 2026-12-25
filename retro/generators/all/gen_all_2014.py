#!/usr/bin/env python3
"""
Extend retro/facts/ALL.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

    git show 463ae2071:retro/facts/ALL.json > <sheet0813>             # or gen_all_2010.py --out <sheet0813>
    python3 -I retro/generators/all/gen_all_2014.py --filings <dir> --facts-in <sheet0813> [--out retro/facts/ALL.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 899051 <dir>
    python3 retro/tools/edgar.py fetch 899051 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

Same discipline as gen_all.py, whose document reader it uses: every figure from its own labelled row (kept in the fact), every rate, margin
and ratio change computed here and again by the builder, every quotation asserted in its own filing and written to
<dir>/checklist_all_2014.json for retro/tools/verbatim.py. No filing accepted after 2017-12-31 is opened.

Rules (retro/README.md, "ALL 2014-2017"; decided before any 2014-2017 model was built or scored):
  - EPS as before: GAAP diluted EPS, each year from the latest filing that reports it. No 10-K of the range restates a year;
  - FY2008 stays out: it is a loss, inside the ten years of every vintage of the range, and no filing gives it without one-offs alone;
  - FY2013 is tested on its own Q4 release: the one-offs listed there are a net loss smaller than the year's net income, so GAAP stays;
  - FY2016 is kept at GAAP although its catastrophe losses before tax exceed its net income: they recur (the FY2005 rule);
  - no filing guides EPS or revenue: the outlook is the underlying combined ratio (text);
  - rule T, the signals and the thresholds are unchanged;
  - repurchases, deals, sales, charges and the announced segment structure are text: no number of them enters a rule;
  - the kind follows the builder's rule on each 10-K's own words: the FY2014 and FY2015 10-Ks do not call the market cyclical (label only);
  - CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION are read on the 10-Ks' own words ('theme_reads').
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
_num = g.num
g.num = lambda c: 0.0 if c.replace("$", "").strip() == "--" else _num(c)       # the 2014 releases print a dash as '--' (Doc.row reads this name)
num, pct, r1, derived, CHECK, Doc, AC, DS = g.num, g.pct, g.r1, g.derived, g.CHECK, g.Doc, g.AC, g.DS
BO = "before the open"

REL = lambda acc, pub, at, q, more="": (acc, "eightk", "EX-99.1", pub, f"accepted {at} ET, {AC}", f"Allstate {q} results release (8-K, exhibit 99.1)", f"the {q} print{more}")
K = lambda acc, pub, at, y, more: (acc, "tenk", "10-K", pub, f"accepted {pub} {at} ET, {DS}", f"Allstate FY{y} 10-K",
                                   f"{y - 4}-{y} EPS and revenue, {y - 2}-{y} diluted shares, the business and its segments, {more}")
SRC = {
    "AL52": REL("0001104659-14-006771", "2014-02-06", "2014-02-05 16:15", "Q4 2013", ", full-year 2013, the 2014 outlook, the repurchases and the settlement charge"),
    "AL53": K("0001047469-14-001083", "2014-02-20", "12:59", 2013, "the $0.28 dividend and the $2.5 billion repurchase program"),
    "AL54": ("0001104659-14-026165", "eightk", "EX-99.2", "2014-04-08", f"accepted 2014-04-07 16:25 ET, {AC}", "Allstate news release on Lincoln Benefit Life (8-K, exhibit 99.2)", "the closed sale (text)"),
    "AL55": REL("0001104659-14-035217", "2014-05-07", "2014-05-06 16:13", "Q1 2014", ", the 2014 outlook and the repurchases"),
    "AL56": REL("0001104659-14-054941", "2014-07-31", "2014-07-30 16:12", "Q2 2014", ", the 2014 outlook and the repurchases"),
    "AL57": REL("0001104659-14-074827", "2014-10-30", "2014-10-29 16:08", "Q3 2014", " and the 2014 outlook"),
    "AL58": REL("0001104659-15-006657", "2015-02-05", "2015-02-04 16:09", "Q4 2014", ", full-year 2014, the 2015 outlook, the $0.30 dividend and the repurchases"),
    "AL59": K("0001047469-15-000935", "2015-02-19", "09:41", 2014, "the wording on competition"),
    "AL60": REL("0000899051-15-000010", "2015-05-06", "2015-05-05 16:07", "Q1 2015", ", the 2015 outlook and the repurchases"),
    "AL61": REL("0000899051-15-000024", "2015-08-04", "2015-08-03 16:46", "Q2 2015", ", the 2015 outlook and the repurchases"),
    "AL62": REL("0000899051-15-000030", "2015-11-03", "2015-11-02 16:16", "Q3 2015", ", the 2015 outlook and the repurchases"),
    "AL63": REL("0000899051-16-000037", "2016-02-04", "2016-02-03 16:26", "Q4 2015", ", full-year 2015, the 2016 outlook and the repurchases"),
    "AL64": K("0000899051-16-000040", "2016-02-19", "14:04", 2015, "the $0.33 dividend"),
    "AL65": REL("0000899051-16-000047", "2016-05-05", "2016-05-04 16:30", "Q1 2016", " and the repurchases"),
    "AL66": REL("0000899051-16-000069", "2016-08-04", "2016-08-03 16:16", "Q2 2016", ", the 2016 outlook and the repurchases"),
    "AL67": REL("0000899051-16-000081", "2016-11-03", "2016-11-02 16:21", "Q3 2016", ", the 2016 outlook and the repurchases"),
    "AL68": ("0001104659-16-159327", "eightk", "EX-99.1", "2016-11-29", f"accepted 2016-11-28 16:37 ET, {AC}", "Allstate news release on SquareTrade (8-K, exhibit 99.1)", "an agreed acquisition (text)"),
    "AL69": ("0001104659-17-000379", "eightk", "EX-99.1", "2017-01-04", f"accepted 2017-01-04 07:00 ET, {BO}", "Allstate news release on SquareTrade (8-K, exhibit 99.1)", "the closed acquisition (text)"),
    "AL70": REL("0000899051-17-000002", "2017-02-02", "2017-02-01 16:22", "Q4 2016", ", full-year 2016, the 2017 outlook and the repurchases"),
    "AL71": K("0000899051-17-000005", "2017-02-17", "14:43", 2016, "the $0.37 dividend"),
    "AL72": REL("0000899051-17-000010", "2017-05-03", "2017-05-02 16:16", "Q1 2017", ", the 2017 outlook and the repurchases"),
    "AL73": REL("0000899051-17-000043", "2017-08-02", "2017-08-01 16:19", "Q2 2017", ", the 2017 outlook, the repurchases and the planned segments"),
    "AL74": REL("0000899051-17-000053", "2017-11-02", "2017-11-01 16:18", "Q3 2017", ", the 2017 outlook, the repurchases and the planned segments"),
}
_N = {1: "Q2 {} earnings (late July or early August)", 2: "Q3 {} earnings (late October or early November)", 3: "Q4 {} earnings (early February)", 4: "Q1 {} earnings (early May)"}
# source -> (year, quarter, the 10-Q whose statement of operations must agree; a fourth quarter has none), next print
RELEASES = [(s, y, q, t, _N[q].format(y + (q == 4))) for s, y, q, t in (
    ("AL52", 2013, 4, None), ("AL55", 2014, 1, "0001104659-14-035224"), ("AL56", 2014, 2, "0001104659-14-054946"), ("AL57", 2014, 3, "0001104659-14-074832"),
    ("AL58", 2014, 4, None), ("AL60", 2015, 1, "0000899051-15-000011"), ("AL61", 2015, 2, "0000899051-15-000025"), ("AL62", 2015, 3, "0000899051-15-000032"),
    ("AL63", 2015, 4, None), ("AL65", 2016, 1, "0000899051-16-000048"), ("AL66", 2016, 2, "0000899051-16-000070"), ("AL67", 2016, 3, "0000899051-16-000082"),
    ("AL70", 2016, 4, None), ("AL72", 2017, 1, "0000899051-17-000012"), ("AL73", 2017, 2, "0000899051-17-000044"), ("AL74", 2017, 3, "0000899051-17-000055"))]
# the Q1 2016 release repeats no range (its footnote only says that one is provided), so the outlook of the Q4 2015 release stands
GUIDES = [
    ("AL52", 2014, (87.0, 89.0), "Our 2014 full-year outlook is an underlying combined ratio in the range of 87 to 89, reflecting continued growth across our brands, stable auto margins and the sustainability of homeowners margin improvement."),
    ("AL55", 2014, (87.0, 89.0), "The underlying combined ratio of 88.4 for the first quarter was 0.7 points higher than the same period of last year, and remains within the full-year outlook range of 87 to 89."),
    ("AL56", 2014, (87.0, 89.0), "The property-liability underlying combined ratio was 84.7 for the quarter, achieving our goal of maintaining profitability with first half results better than the full year outlook of 87 to 89."),
    ("AL57", 2014, (87.0, 89.0), "Net income was $750 million and operating income was $598 million for the quarter, as the underlying combined ratio was better than the annual outlook range of 87 - 89 and limited partnership results were higher than the prior year."),
    ("AL58", 2015, (87.0, 89.0), "As a result, we are maintaining the underlying combined ratio outlook range at 87 to 89 for 2015."),
    ("AL60", 2015, (87.0, 89.0), "The underlying combined ratio was 89.0 for the first quarter of 2015, within the full-year outlook range of 87 - 89."),
    ("AL61", 2015, (87.0, 89.0), "Overall results for 2015 are still expected to be within the established goal of 87 to 89 for the full year."),
    ("AL62", 2015, (87.0, 89.0), "The property-liability underlying combined ratio was 89.1 for the nine months ended September 30, 2015, and was slightly above our annual outlook range of 87 - 89. We now expect the full-year underlying combined ratio to be no higher than 89.5."),
    ("AL63", 2016, (88.0, 90.0), "We expect the property-liability underlying combined ratio for the full year 2016 to be between 88 and 90."),
    ("AL66", 2016, (88.0, 90.0), "The underlying combined ratio was 88.6 for the quarter and 87.9 for the first six months of 2016 in comparison to the full year outlook range between 88 and 90"),
    ("AL67", 2016, (88.0, 90.0), "The property-liability underlying combined ratio of 88.0 for the first three quarters was at the favorable end of our annual outlook range of 88 - 90"),
    ("AL70", 2017, (87.0, 89.0), "Continuation of these initiatives are expected to result in an annual underlying combined ratio* of 87-89"),
    ("AL72", 2017, (87.0, 89.0), "The annual outlook range for the underlying combined ratio is 87-89"),
    ("AL73", 2017, (87.0, 89.0), "Assuming current loss trends continue, we expect to be at or below the lower end of the annual outlook range of 87-89 for the full year."),
    ("AL74", 2017, (87.0, 89.0), "The full year result for 2017 is expected to be below the lower end of the annual outlook range of 87-89"),
]
# capital, text only: (source, kind, document, sentence)
CAPITAL = [
    ("AL52", "buyback", "Q4 2013 release", "As of December 31, 2013, $139 million remained under the company’s authorized $2.00 billion share repurchase programs."),
    ("AL52", "charge", "Q4 2013 release", "2013 included previously announced settlement charges of $103 million, after-tax, related to the level of lump sum pension benefit payments made to retiring employees (“settlement charges”) in the quarter."),
    ("AL53", "buyback", "FY2013 10-K", "In February 2014, a new $2.5 billion common share repurchase program was authorized and is expected to be completed by August 2015."),
    ("AL54", "deal", "release of 2014-04-01", "has completed the sale of Lincoln Benefit Life Company to Resolution Life Holdings, Inc."),
    ("AL55", "buyback", "Q1 2014 release", "We repurchased common shares under the new $2.5 billion authorization through open market purchases and the execution of a $750 million accelerated share repurchase agreement."),
    ("AL56", "buyback", "Q2 2014 release", "The $2.5 billion share repurchase program announced in February is 40% complete as of June 30, 2014."),
    ("AL57", "buyback", "Q3 2014 release", "During the third quarter, we returned $1.05 billion to shareholders through common stock dividends and repurchasing 3.6% of our outstanding shares."),
    ("AL58", "buyback", "Q4 2014 release", "In addition, a new $3 billion share repurchase program was approved to start immediately upon completion of the current $2.5 billion program, which is expected in the first quarter of 2015."),
    ("AL60", "buyback", "Q1 2015 release", "As of March 31, 2015, $2.4 billion remained on our common share repurchase program."),
    ("AL61", "buyback", "Q2 2015 release", "As of June 30, 2015, $1.9 billion remained on our current $3 billion common share repurchase authorization."),
    ("AL62", "buyback", "Q3 2015 release", "As of September 30, 2015, $1.1 billion remained on the current $3 billion common share repurchase authorization."),
    ("AL63", "buyback", "Q4 2015 release", "As of December 31, 2015, $532 million remained under Allstate’s $3 billion common share repurchase program, which is expected to be completed by July 2016."),
    ("AL65", "buyback", "Q1 2016 release", "The new $1.5 billion common share repurchase authorization approved today is expected to be completed no later than November 2017."),
    ("AL66", "buyback", "Q2 2016 release", "As of June 30, 2016, there was $1.2 billion remaining on the common share repurchase authorization."),
    ("AL67", "buyback", "Q3 2016 release", "As of September 30, 2016, there was $938 million remaining on the $1.5 billion authorization, which is expected to be completed by November 2017."),
    ("AL68", "deal", "release of 2016-11-28", "has agreed to acquire SquareTrade, a rapidly growing consumer protection plan provider that distributes through many of America’s major retailers. The privately held company will be purchased for approximately $1.4 billion"),
    ("AL69", "deal", "release of 2017-01-04", "has obtained all required regulatory approvals and closed its acquisition of SquareTrade, a consumer protection plan provider that distributes through many of America’s major retailers."),
    ("AL70", "buyback", "Q4 2016 release", "As of December 31, 2016, $691 million remained on the $1.5 billion authorization."),
    ("AL72", "buyback", "Q1 2017 release", "As of March 31, 2017, there was $442 million remaining on the $1.5 billion common share repurchase program."),
    ("AL73", "buyback", "Q2 2017 release", "A new $2 billion share repurchase program, approved today, will begin following the completion of our current program and is expected to conclude by February 2019"),
    ("AL74", "buyback", "Q3 2017 release", "Our strong capital position enabled us to remain on track with our $2 billion stock repurchase program that was approved in August."),
]
# sentences of a release that its figures need: source -> ((words before, the sentence, words after), ...)
ONEOFF13 = ("Net income for the year includes a number of previously announced unusual after-tax items, including an estimated $521 million loss on the pending disposition of LBL; "
            "a $319 million loss on extinguishment of debt; $150 million in settlement charges and a $118 million curtailment gain arising from changes in other postretirement benefit offerings.")
NOTES = {
    "AL52": (("", ONEOFF13, " (LBL is Lincoln Benefit Life)"),),
    "AL55": (("the pre-tax margin includes a $59M loss on the sale of Lincoln Benefit Life: '", "(Loss) gain on disposition of operations | (59) | 2", "'"),),
    "AL56": (("the year-ago pre-tax margin includes the debt repurchase: '", "Loss on extinguishment of debt | 1 | 480 | 1 | 480", "'"),),
    "AL57": (("", "The quarterly comparison was affected by a number of after-tax items in the 2013 quarter, including a $475 million estimated loss on the disposition of LBL and a $118 million postretirement benefits curtailment gain.", " (LBL is Lincoln Benefit Life)"),),
    "AL72": (("", "The acquisition of SquareTrade closed in January, expanding our product offerings and distribution and increasing policies in force to over 73 million.", ""),),
    "AL73": (("", "The new reporting structure will change from our current four segments to seven segments that will include a separate segment for service businesses, broken out from traditional property and casualty, and Allstate Financial will transition to individual segments for Life, Benefits and Annuities.",
              " It is planned for the fourth quarter of 2017, so the segment lines here stay on the four reported"),),
    "AL74": (("", "These improvements were partially offset by elevated catastrophe losses related to Hurricanes Harvey and Irma.", ""),
             ("", "A new reporting structure that will expand the reportable segments from four to seven will be initiated in the fourth quarter to enhance transparency around short-term results and long-term value creation.", " The segment lines here stay on the four reported")),
}
VINT = {"AL53": 2013, "AL59": 2014, "AL64": 2015, "AL71": 2016}          # the history vintages
ACT = {"AL53": "Allstate is primarily engaged in the property-liability insurance and life insurance business.",
       "AL71": "Allstate is primarily engaged in the property-liability insurance business and the life insurance, retirement and investment products business."}
ACT["AL59"] = ACT["AL64"] = ACT["AL53"]
_C = ("characterized by relatively high levels of price competition, less restrictive underwriting standards and relatively low premium rates, followed by periods of relatively lower levels of competition, "
      "more selective underwriting standards and relatively high premium rates.")
CYC = {"AL53": f"The property and casualty market can be cyclical and has experienced periods {_C}", "AL59": f"The property and casualty market has experienced periods {_C}",
       "AL71": f"The property and casualty market historically has been cyclical with periods {_C}"}
CYC["AL64"] = CYC["AL59"].split(", more selective")[0]                  # a page break cuts the sentence here
CLIMATE = {"AL59": "Climate change, to the extent it produces changes in weather patterns, could affect the frequency or severity of weather events and wildfires, the affordability and availability of homeowners insurance, and the results for our Allstate Protection segment.",
           "AL64": "Climate change, solar flares, eruption of volcanoes, El Niño, La Niña and other events to the extent any one of these produces changes in weather patterns, could affect the frequency or severity of weather events and wildfires, the affordability and availability of homeowners insurance, the results for our Allstate Protection segment and the value of our investment portfolio.",
           "AL71": "Climate change, solar flares, eruption of volcanoes, El Niño, La Niña and other events to the extent any one of these produces changes in weather patterns, could affect the frequency or severity of weather events and wildfires and the demand, price and availability of homeowners insurance, the results for our Allstate Protection segment and the value of our investment portfolio."}
SQT = "SquareTrade Holding Company, Inc. (“SquareTrade”), a consumer product protection plan provider that distributes through many of America’s major retailers."
TECH = "Allstate{}s four business segments use shared services, including human resources, investment, finance, information technology and legal services, provided by Allstate Insurance Company and other affiliates."
UNDER = r"Underlying combined ratio\* \(excludes catastrophes, prior year reserve reestimates{} amortization of purchased intangibles\)"


def statement(d, n):
    """gen_all's statement of operations with the labels of 2013-2017 (income available, later applicable, to common shareholders)."""
    i = d.index(r"(?i)CONSOLIDATED STATEMENTS OF OPERATIONS")
    while not any(re.match(r"Property-liability insurance premiums", x) for x in d.lines[i:i + 10]):
        i = d.index(r"(?i)CONSOLIDATED STATEMENTS OF OPERATIONS", i + 1)
    j = d.index(r"^Costs and expenses", i)
    pl = d.row(r"Property-liability insurance premiums( \(net of .*\))?", n, i, j, n)
    la = d.row(r"Life and annuity premiums and contract charges( \(net of .*\))?", n, i, j, n)
    ni = d.row("Net investment income", n, i, j, n)
    cg = d.row(r"Total realized capital gains and losses", n, i, j, n)
    rl = next(x for x in reversed(d.lines[i:j]) if re.search(r"\d", x))     # the total is the last row with figures before the costs, without a label
    rv = [x for x in (num(c) for c in rl.split("|")) if x is not None][:n]
    assert len(rv) == n and all(p + q + r + s == t for p, q, r, s, t in zip(pl[1], la[1], ni[1], cg[1], rv)), (d.id, "the parts add up to total revenues", rl)
    rev = (d.quote(rl), rv)
    k = next(z for z in range(j, j + 40) if re.fullmatch(g.OPS, d.lines[z].split("|")[0].strip()))
    pre = d.row(g.OPS, n, k, k + 1, n)
    tax = d.row(r"Income tax expense", n, k, k + 3, n)
    net = d.row(r"Net income", n, k, k + 4, n)
    assert all(p - t == x for p, t, x in zip(pre[1], tax[1], net[1])), (d.id, "pre-tax less tax")
    pref = d.row(r"Preferred stock dividends", n, k, k + 6, n)
    com = d.row(r"Net income (available|applicable) to common shareholders", n, k, k + 8, n)
    assert all(x - p == c for x, p, c in zip(net[1], pref[1], com[1])), (d.id, "net income less preferred dividends")
    eps = d.row(r"Net income (available|applicable) to common shareholders per common share ?(-|—|–) ?Diluted", n, k, k + 40, n)
    sh = d.row(r"Weighted average common shares ?(-|—|–) ?Diluted", n, k, k + 40, n)
    return dict(pl=pl, la=la, nii=ni, rev=rev, pre=pre, tax=tax, com=com, eps=eps, shares=sh, cg=cg)


def highlight(d, label, col=3, start=0):
    """A cell of a Q4 release's highlights: the quarter, the year-ago quarter, the change, the year (3), the year before (4), the change."""
    ln = next(x for x in d.lines[start:60] if re.fullmatch(label, x.split("|")[0].strip()))
    c = ln.split("|")[1:]
    assert len(c) == 6, (d.id, ln)
    d.quote(ln)
    return num(c[col])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the committed 2008-2013 sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "ALL.json"))
    a = ap.parse_args()
    old = json.load(open(a.facts_in, encoding="utf-8"))
    assert max(s["published"] for s in old["sources"].values()) < "2014-01-01" and len(old["sources"]) == 51, "--facts-in must be the 2008-2013 sheet"
    out = json.loads(json.dumps(old))
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC) and pub("AL74") <= "2017-12-31", "source ids follow publication order"
    D = {sid: Doc(a.filings, s[0], s[1], s[2]) for sid, s in SRC.items()}
    out["sources"].update({sid: {"published": s[3], "filed": s[4], "title": s[5],
                                 "url": f"https://www.sec.gov/Archives/edgar/data/899051/{s[0].replace('-', '')}/{s[0]}.txt", "supports": s[6]} for sid, s in SRC.items()})

    # ── the 10-Ks: the statement of operations (three years), the summary of selected data (five) ──
    v12 = old["history_vintages"][-1]
    assert v12["fy_label"] == "FY12"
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
        for key, lab in (("sprem", "Insurance premiums and contract charges"), ("snii", "Net investment income"), ("srev", "Total revenues"),
                         ("sni", r"Net income (available|applicable) to common shareholders"),
                         ("eps", r"Net income (available|applicable) to common shareholders per common share ?(—|–|-)? ?[Dd]iluted"),
                         ("bvps", r"Shareholders['’] equity per diluted common share"), ("cr", "Combined ratio")):
            put(sid, key, y, f.row(lab, 5, s0, s0 + 50))
        for key, k2, src in (("sprem", "prem", None), ("snii", "nii", None), ("srev", "rev", None), ("eps", None, st["eps"][1]), ("sni", None, st["com"][1])):
            for i, yy in enumerate((y, y - 1, y - 2)):
                assert T[sid][key][yy] == (T[sid][k2][yy] if k2 else src[i]), (sid, key, yy, "summary against the statement")
        for key, okey, scale in (("eps", "eps_normalized", 1), ("srev", "revenue_usd_b", 1000), ("shares", "diluted_shares_m", 1)):   # no 10-K restates a year
            for yy, v in T[sid][key].items():
                if str(yy) in v12[okey]:
                    assert round(v / scale, 3) == v12[okey][str(yy)], (sid, key, yy, "a year restated since the FY2012 10-K")
    names = list(VINT)
    for s in names:
        for o in names[:names.index(s)]:
            for key in ("eps", "srev", "shares", "cr", "prem", "nii", "pre", "sni"):
                for yy, v in T[s][key].items():
                    assert T[o].get(key, {}).get(yy, v) == v, (s, o, key, yy, "a year restated")

    # ── catastrophe losses of each year against its net income (kept as recurring), and FY2013's listed one-offs ──
    CAT = {2009: 2069, 2010: 2207, 2011: 3815, 2012: 2345}                # asserted by gen_all_2010.py
    NI = {2009: 888, 2010: 911, 2011: 787, 2012: 2306}
    for sid, y in (("AL52", 2013), ("AL58", 2014), ("AL63", 2015), ("AL70", 2016)):
        CAT[y] = highlight(D[sid], "Catastrophe losses")
        NI[y] = T[next(s for s, yy in VINT.items() if yy == y)]["sni"][y]
    for yy in (2009, 2010, 2011, 2012):
        assert f"FY{yy} (${CAT[yy]:,.0f}M against ${NI[yy]:,.0f}M)" in v12["normalization"], yy
    assert (CAT[2013], CAT[2014], CAT[2015], CAT[2016]) == (1251, 1993, 1719, 2572), CAT
    assert [y for y in range(2013, 2017) if CAT[y] > NI[y]] == [2016]
    D["AL52"].quote(ONEOFF13)
    one13 = 521 + 319 + 150 - 118
    assert one13 == 872 < NI[2013] == 2263
    note13 = "FY2013 is kept at GAAP: the after-tax items its Q4 2013 release lists (losses of $521M on Lincoln Benefit Life and $319M on retired debt, settlement charges of $150M and a curtailment gain of $118M) net to $872M, less than its $2,263M of net income"
    k05 = "Catastrophe losses in 2005 totaled $5.67 billion, net of reinsurance and other recoveries"
    x08 = v12["eps_excluded"]["2008"]
    assert k05 in v12["normalization"] and x08.endswith(" (FY2012 10-K)") and x08.startswith("a loss of $(2.81) a share, $1,542M,")

    def normalization(y):
        first = y - 9
        kept = [yy for yy in range(2009, y + 1) if CAT[yy] > NI[yy]]
        lst = ", ".join(f"FY{yy} (${CAT[yy]:,.0f}M against ${NI[yy]:,.0f}M)" for yy in kept)
        t = "GAAP diluted EPS, each year from the latest filing that reports it"
        if first <= 2004:
            t += ", before the cumulative effect of a change in accounting principle in the years to 2004 (the summaries from 2005 on show none)"
        t += "; the company's operating income per share also removes realized capital gains and losses, which recur, so it is not used (display only). "
        if first <= 2005:
            t += (f"FY2005 is kept although its catastrophe losses, before tax, exceed its $1,765M of net income: '{k05}' (FY2005 10-K), and catastrophe losses recur in every year; for the same reason {lst} are kept"
                  "; the FY2009 10-K restates 2005 to 2008 by one cent for the participating-securities guidance")
        else:
            t += f"Catastrophe losses recur in every year, so {lst} are kept although those losses, before tax, exceed the year's net income"
        t += "; the 8-K of 2012-05-02 restates 2007 to 2011 for the acquisition-cost guidance adopted on January 1, 2012" + (", and the years before 2007 stay as reported" if first < 2007 else "")
        return t + f"; {note13}; FY2008 is out: {x08}"

    def groups(sid, y):
        """Total revenues by segment (the segment note): the year's and the prior year's."""
        f = D[sid]
        s0 = f.index(r"^Total Property-Liability \| [\d,]+ \| [\d,]+ \| [\d,]+$", f.index(r"^The measure of segment profit or loss used by Allstate"))
        rows = [f.row(lab, 3, s0) for lab in ("Total Property-Liability", "Total Allstate Financial", "Total Corporate and Other")]
        for i, yy in ((0, y), (1, y - 1)):
            assert sum(r[1][i] for r in rows) == T[sid]["rev"][yy], (sid, yy, "segment revenues")
        return {"groups": [[n, round(r[1][0] / 1000, 3), r1(pct(r[1][1], r[1][0]))] for n, r in zip(("Property-Liability", "Allstate Financial", "Corporate and Other"), rows)],
                "group_rows": [r[0] for r in rows], "groups_basis": f"FY{y % 100:02d} total revenues by segment (FY{y % 100:02d} growth)"}

    def theme_reads(sid, y):
        f, doc = D[sid], f"FY{y} 10-K"
        tech = next(t for t in (TECH.format("'"), TECH.format("’")) if t in f.flat)
        assert not re.search(r"\bcloud", f.flat, re.I), (sid, "the word cloud: read it")
        assert not re.search(r"e-?commerce|amazon", f.flat, re.I), (sid, "e-commerce: read it")
        assert not re.search(r"\bstreaming|cord-cut", f.flat, re.I), (sid, "streaming: read it")
        assert not re.search(r"carbon|fossil|energy transition", f.flat, re.I), (sid, "energy transition: read it")
        r = {"CLOUD": f"the {doc} does not contain the word; '{f.quote(tech)}' (Item 1) makes the company a user of technology, not a seller of what the theme displaces, so out of scope",
             "ECOMMERCE": f"the {doc} contains neither 'e-commerce' nor the name of an online retailer, and the company runs no stores, malls or distribution of goods, so out of scope"}
        if sid == "AL71":
            r["ECOMMERCE"] = (f"the {doc} contains neither 'e-commerce' nor the name of an online retailer; '{f.quote(SQT)}' (Item 1) sells protection plans through retailers and is not itself a retailer, so out of scope")
        if sid != "AL53":                                                # live only after the FY2014 10-K
            r["STREAMING"] = f"the {doc} contains neither 'streaming' nor 'cord-cutting', and the company owns no television network or pay-TV service, so out of scope"
            r["ENERGY_TRANSITION"] = (f"the {doc} does not mention carbon or fossil fuels; its climate sentence is about weather losses, '{f.quote(CLIMATE[sid])}' (Item 1A), and the company owns no "
                                      "oil, gas or coal reserves or refineries, so out of scope")
        return r

    vs = []
    for sid, y in VINT.items():
        have = names[:names.index(sid) + 1]
        t, years, lbl, f, doc = T[sid], range(y - 9, y + 1), f"FY{y % 100:02d}", D[sid], f"FY{y} 10-K"

        def pick(key, okey, osrc, scale=lambda x: x):                      # each year from the latest filing that reports it
            v, s_ = {}, {}
            for yy in years:
                s = next((s for s in reversed(have) if yy in T[s][key]), None)
                v[str(yy)], s_[str(yy)] = (scale(T[s][key][yy]), s) if s else (v12[okey].get(str(yy)), v12[osrc].get(str(yy)))
            return v, s_
        eps, es = pick("eps", "eps_normalized", "eps_sources")
        rev, rs = pick("srev", "revenue_usd_b", "revenue_sources", lambda x: round(x / 1000, 3))
        sh, ss = pick("shares", "diluted_shares_m", "shares_sources")
        assert [k for k, x in eps.items() if x is None] == ["2008"] and None not in [*rev.values(), *sh.values()], (sid, eps)
        eps.pop("2008"), es.pop("2008")
        cyc = bool(re.search("cyclical", CYC[sid]))
        f.quote(ACT[sid]), f.quote(CYC[sid])
        # the builder's rule: CYCLICAL where the vintage 10-K calls the property and casualty market cyclical (issuers in the bond tables aside)
        assert cyc == bool(re.search("cyclical", re.sub(r"\(cyclical and non-cyclical\)", "", f.flat))), (sid, "cyclical: read it")
        why = f"'{ACT[sid]}' ({doc}, Item 1); '{CYC[sid]}' (Item 1A), " + ("so CYCLICAL (label only)" if cyc else "without calling the market cyclical, so DURABLE (label only)")
        v = {"published": pub(sid), "sources": [sid, "AL52"] + (["AL8"] if y - 9 <= 2005 else []) + ["AL46"], "company": "The Allstate Corporation", "exchange": "NYSE",
             "business_line": v12["business_line"], "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": es, "eps_excluded": {"2008": x08}, "normalization": normalization(y),
             "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income from operations before income tax ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M ({doc})",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_prem_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax ${t['tax'][y]:,.0f}M on pre-tax ${t['pre'][y]:,.0f}M",
             "fiscal_year": "years ended December 31", "kind": "CYCLICAL" if cyc else "DURABLE", "why": why, **groups(sid, y), "rows": ROWS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        v["theme_reads"] = theme_reads(sid, y)
        vs.append(v)
    assert [v["kind"] for v in vs] == ["CYCLICAL", "DURABLE", "DURABLE", "CYCLICAL"]

    # ── the prints ──
    prints, agree = [], 0
    before = old["prints"][-1]["raw"]["revenue_m"]
    assert old["prints"][-1]["quarter"] == "Q3 2013"
    for sid, y, q, tenq, nxt in RELEASES:
        f = D[sid]
        st = statement(f, 2)
        top = f.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS")
        prem = [p + s for p, s in zip(st["pl"][1], st["la"][1])]
        cr = f.row(r"Recorded", 2, 0, 60, 2)
        bv = f.row(r"Book value per common share", 2, 0, 60, 2)
        o1 = f.index(r"^Operating income\* \|")
        op = f.row(r"per diluted common share", 2, o1, o1 + 2, 2)
        pw = f.row(r"Premiums written", 2, top, None, 2)
        cat = f.row(r"Catastrophe losses", 2, 0, 60, 2)
        ce = f.row(r"Effect of catastrophe losses on combined ratio", 2, top, None, 2)
        re_ = f.row(r"Effect of prior year reserve reestimates on combined ratio", 2, top, None, 2)
        c2 = f.row(r"Combined ratio", 2, top, None, 2)
        assert c2[1] == cr[1], (sid, c2, cr, "the release's two combined ratio rows")
        assert st["eps"][1] == f.row(r"per diluted common share", 2, 0, o1, 2)[1], (sid, "the release's two EPS rows")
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
            p["note"] = "; ".join(f"{b}{f.quote(s_)}{e_}" if b.endswith("'") else f"{b}'{f.quote(s_).rstrip('.') if not e_ else f.quote(s_)}'{e_}" for b, s_, e_ in NOTES[sid])
        if q == 4:
            y4 = statement(f, 4)                                         # the quarter's two columns, then the twelve months' two
            fr, fp, ft, fe, fs = (y4[k][1][2:] for k in ("rev", "pre", "tax", "eps", "shares"))
            fpre = [u + w for u, w in zip(y4["pl"][1][2:], y4["la"][1][2:])]
            fc = f.row(r"Combined ratio", 4, top)[1][2:]
            fo = highlight(f, r"per diluted common share\*", 3, o1)
            lab = f"FY{y % 100:02d}"
            pmn = f"{lab} income from operations before income tax ${fp[0]:,.0f}M / total revenues ${fr[0]:,.0f}M (Q4 {y} release)"
            p["fy_actual"] = {"fy": y, "fy_label": lab, "eps_normalized": fe[0], "revenue_usd_b": round(fr[0] / 1000, 3), "diluted_shares_m": fs[0],
                              "normalization_note": f"{lab} ${fe[0]:.2f} diluted EPS from the Q4 {y} release (operating income ${fo:.2f} a share, display only)" + (f"; {note13}" if y == 2013 else ""),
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
        o = next(w for w in allp if (w["fy"], w["q"]) == (p["fy"] - 1, p["q"]))
        for k in ("revenue_m", "prem_m", "nii_m", "pretax_m", "pw_m", "cr", "bvps"):
            kp = k.replace("_m", "_prior_m") if k.endswith("_m") else f"{k}_prior"
            if o["raw"][k] != p["raw"][kp]:
                print("year-ago column restated:", p["quarter"], k, o["raw"][k], "->", p["raw"][kp])

    # ── the outlook: a combined ratio without catastrophes and reserve reestimates (no field: the guide line only) ──
    guides, qn = [], {r[0]: f"Q{r[2]} {r[1]} release" for r in RELEASES}
    for sid, fy, (lo, hi), s in GUIDES:
        q = D[sid].quote(s)
        first = sid == "AL52"
        assert any(re.match(UNDER.format(", business combination expenses and" if first else " and"), x) for x in D[sid].lines[:60]), (sid, "what the ratio leaves out")
        more = (" business combination expenses and the" if first else " the") + " amortization of purchased intangible assets"
        guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": qn[sid], "combined_ratio_guide": [lo, hi],
                       "combined_ratio_guide_note": f"a ratio without catastrophes, reserve reestimates{',' if first else ' and'}{more}, no EPS, so no field",
                       "quotes": [q], "note": f"'{q.rstrip('.')}' ({qn[sid]}); no figure per share"})
    dv = lambda sid, r, s, doc: {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ('{D[sid].quote(s)}' {doc})"}
    dividends = [dv("AL53", 0.28, "On February 19, 2014, we declared a common shareholder dividend of $0.28 to be payable on April 1, 2014.", "FY2013 10-K"),
                 dv("AL58", 0.30, "The board decided to raise the quarterly dividend by 7% to 30 cents per share for the first quarter of 2015.", "Q4 2014 release"),
                 dv("AL64", 0.33, "On February 12, 2016, we declared a common shareholder dividend of $0.33 payable on April 1, 2016.", "FY2015 10-K"),
                 dv("AL71", 0.37, "On February 10, 2017, we declared a common shareholder dividend of $0.37 payable on April 3, 2017.", "FY2016 10-K")]
    for sid, r, r0 in (("AL55", 0.28, 0.25), ("AL60", 0.30, 0.28), ("AL65", 0.33, 0.30), ("AL72", 0.37, 0.33)):     # the next release's own row
        assert D[sid].row("Cash dividends declared per common share", 2)[1] == [r, r0], (sid, "dividend")
    capital = [{"published": pub(sid), "source": sid, "kind": kind, "text": f"'{D[sid].quote(s).rstrip('.')}' ({doc})"} for sid, kind, doc, s in CAPITAL]
    for k, new in (("history_vintages", vs), ("prints", prints), ("guides", guides), ("dividends", dividends), ("capital", capital)):
        out[k] = old[k] + new
        assert out[k][:len(old[k])] == old[k] and [x["published"] for x in out[k]] == sorted(x["published"] for x in out[k]), k
    out["_doc"] = old["_doc"].replace("gen_all.py and gen_all_2010.py from", "gen_all.py, gen_all_2010.py and gen_all_2014.py from")
    assert out["_doc"] != old["_doc"]
    assert all(out["sources"][s] == x for s, x in old["sources"].items()) and out["rule_t"] == old["rule_t"]
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chk = {os.path.join(os.path.dirname(f), glob.escape(os.path.basename(f))): list(dict.fromkeys(s)) for f, s in CHECK.items()}
    json.dump(chk, open(os.path.join(a.filings, "checklist_all_2014.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(guides)} guides, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(SRC)} sources; {sum(map(len, chk.values()))} strings to verify; {agree} rows equal the 10-Qs'")


if __name__ == "__main__":
    main()
