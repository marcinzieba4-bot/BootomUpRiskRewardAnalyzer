#!/usr/bin/env python3
"""
Extend retro/facts/ALL.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

    git show 391df5e8d:retro/facts/ALL.json > <sheet0817>             # or gen_all_2014.py --out <sheet0817>
    python3 -I retro/generators/all/gen_all_2018.py --filings <dir> --facts-in <sheet0817> [--out retro/facts/ALL.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 899051 <dir>
    python3 retro/tools/edgar.py fetch 899051 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

Same discipline as gen_all.py, whose document reader it uses: every figure from its own labelled row (kept in the fact), every rate, margin
and ratio change computed here and again by the builder, every quotation asserted in its own filing and written to
<dir>/checklist_all_2018.json for retro/tools/verbatim.py. No filing accepted after 2021-12-31 is opened.

Rules (retro/README.md, "ALL 2018-2021"; decided before any 2018-2021 model was built or scored):
  - EPS as before: GAAP diluted EPS, each year from the latest filing that reports it. The 8-K of 2019-05-16 restates 2014 to 2018 for the
    pension accounting change and is a vintage from its own day (the rule of the 8-K of 2012-05-02);
  - FY2008 leaves the ten years with FY2018's release;
  - FY2017 is tested on its own Q4 release for one-off benefits: the Tax Act benefit less the goodwill impairment is far below half of net
    income, so GAAP stays; FY2018 is kept at GAAP although its catastrophe losses before tax exceed its net income (the FY2005 rule);
  - from the Q1 2021 release the life and annuity businesses are discontinued: each quarter's revenues, pre-tax income and EPS are those of
    continuing operations, against the year-ago quarter as the same release recasts it. No filing of the range recasts a full year; the pro
    forma statements of 2021-04-30 and 2021-11-01 are not used (the BJ Services rule), so FY2020's GAAP EPS stands;
  - acquisitions stay in growth as published (the BJ Services rule);
  - no filing guides EPS or revenue: the outlook is the underlying combined ratio (text), and none is given from February 2020 on;
  - rule T, the signals and the thresholds are unchanged; repurchases, deals, sales and charges are text.
Extending the sheet: write the next range's generator on this one's output; append, never edit.
"""
import argparse
import glob
import importlib.util
import json
import os
import re

_s = importlib.util.spec_from_file_location("gen_all_2014", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_all_2014.py"))
h14 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(h14)
g = h14.g
num, pct, r1, derived, CHECK, Doc, AC, DS, BO, REL, highlight = g.num, g.pct, g.r1, g.derived, g.CHECK, g.Doc, g.AC, g.DS, h14.BO, h14.REL, h14.highlight


def N8(acc, typ, pub, at, title, what):
    return (acc, "eightk", typ, pub, at, f"Allstate {title} (8-K, exhibit {typ[3:]})", what)


SRC = {
    "AL75": REL("0000899051-18-000003", "2018-02-08", "2018-02-07 16:15", "Q4 2017", ", full-year 2017, the 2018 outlook, the $0.46 dividend and the repurchases"),
    "AL76": ("0000899051-18-000007", "tenk", "10-K", "2018-02-27", f"accepted 2018-02-26 17:10 ET, {AC}", "Allstate FY2017 10-K", "2013-2017 EPS and revenue, 2015-2017 diluted shares, the business and its seven segments"),
    "AL77": REL("0000899051-18-000016", "2018-05-02", "2018-05-01 16:46", "Q1 2018", ", the 2018 outlook and the repurchases"),
    "AL78": REL("0000899051-18-000043", "2018-08-02", "2018-08-01 16:16", "Q2 2018", ", the 2018 outlook and the repurchases"),
    "AL79": N8("0001104659-18-053622", "EX-99.1", "2018-08-27", f"accepted 2018-08-27 08:00 ET, {BO}", "news release on InfoArmor", "an agreed acquisition (text)"),
    "AL80": N8("0001104659-18-060710", "EX-99.1", "2018-10-05", f"accepted 2018-10-05 12:30 ET, {DS}", "news release on InfoArmor", "the closed acquisition (text)"),
    "AL81": REL("0000899051-18-000055", "2018-11-01", "2018-10-31 16:15", "Q3 2018", ", the 2018 outlook and the new repurchase program"),
    "AL82": REL("0000899051-19-000004", "2019-02-06", "2019-02-05 16:40", "Q4 2018", ", full-year 2018, the 2019 outlook and the repurchases"),
    "AL83": ("0000899051-19-000007", "tenk", "10-K", "2019-02-15", f"accepted 2019-02-15 13:43 ET, {DS}", "Allstate FY2018 10-K", "2014-2018 EPS and revenue, 2016-2018 diluted shares, the business and its segments, the $0.50 dividend"),
    "AL84": REL("0000899051-19-000021", "2019-05-02", "2019-05-01 16:15", "Q1 2019", " and the repurchases"),
    "AL85": N8("0000899051-19-000031", "EX-99.1", "2019-05-17", f"accepted 2019-05-16 16:28 ET, {AC}", "8-K revising items of the 2018 annual report", "2014-2018 EPS and 2016-2018 pre-tax income restated for the pension accounting change"),
    "AL86": REL("0000899051-19-000059", "2019-07-31", "2019-07-30 16:19", "Q2 2019", ", the 2019 outlook and the repurchases"),
    "AL87": REL("0000899051-19-000071", "2019-10-30", "2019-10-29 19:15", "Q3 2019", " and the repurchases"),
    "AL88": REL("0000899051-20-000005", "2020-02-05", "2020-02-04 16:15", "Q4 2019", ", full-year 2019, the end of the combined ratio outlook and the repurchases"),
    "AL89": ("0000899051-20-000013", "tenk", "10-K", "2020-02-21", f"accepted 2020-02-21 11:07 ET, {DS}", "Allstate FY2019 10-K", "2015-2019 EPS and revenue, 2017-2019 diluted shares, the business and its segments, the $0.54 dividend"),
    "AL90": REL("0000899051-20-000028", "2020-05-06", "2020-05-05 16:16", "Q1 2020", " and the repurchases"),
    "AL91": N8("0001104659-20-081933", "EX-99.2", "2020-07-08", f"accepted 2020-07-08 07:36 ET, {BO}", "news release on National General", "an agreed acquisition (text)"),
    "AL92": REL("0000899051-20-000053", "2020-08-05", "2020-08-04 16:16", "Q2 2020", " and the repurchases"),
    "AL93": N8("0000899051-20-000066", "EX-99", "2020-10-01", f"accepted 2020-09-30 16:15 ET, {AC}", "news release on expected third-quarter charges", "the restructuring charge (text)"),
    "AL94": REL("0000899051-20-000077", "2020-11-05", "2020-11-04 16:15", "Q3 2020", " and the repurchases"),
    "AL95": N8("0001104659-21-000331", "EX-99.1", "2021-01-05", f"accepted 2021-01-04 16:25 ET, {AC}", "news release on National General", "the closed acquisition (text)"),
    "AL96": N8("0000899051-21-000005", "EX-99.1", "2021-01-27", f"accepted 2021-01-26 20:27 ET, {AC}", "news release on Allstate Life Insurance Company", "an agreed sale (text)"),
    "AL97": REL("0000899051-21-000008", "2021-02-04", "2021-02-03 16:15", "Q4 2020", ", full-year 2020 and the repurchases"),
    "AL98": ("0000899051-21-000011", "tenk", "10-K", "2021-02-22", f"accepted 2021-02-19 17:37 ET, {AC}", "Allstate FY2020 10-K", "2018-2020 EPS, revenue and diluted shares, the business and its segments"),
    "AL99": N8("0000899051-21-000019", "EX-99.1", "2021-03-29", f"accepted 2021-03-29 07:48 ET, {BO}", "news release on Allstate Life Insurance Company of New York", "an agreed sale (text)"),
    "AL100": REL("0000899051-21-000035", "2021-05-06", "2021-05-05 16:20", "Q1 2021", ", the $0.81 dividend and the repurchases"),
    "AL101": N8("0000899051-21-000049", "EX-99", "2021-06-02", f"accepted 2021-06-01 16:17 ET, {AC}", "news release on SafeAuto", "an agreed acquisition (text)"),
    "AL102": REL("0000899051-21-000070", "2021-08-05", "2021-08-04 16:20", "Q2 2021", " and the new repurchase program"),
    "AL103": N8("0000899051-21-000086", "EX-99", "2021-10-01", f"accepted 2021-10-01 11:30 ET, {DS}", "news release on Allstate Life Insurance Company of New York", "a closed sale (text)"),
    "AL104": N8("0000899051-21-000095", "EX-99.2", "2021-11-02", f"accepted 2021-11-01 16:15 ET, {AC}", "news release on Allstate Life Insurance Company", "a closed sale (text)"),
    "AL105": REL("0000899051-21-000101", "2021-11-04", "2021-11-03 16:17", "Q3 2021", " and the repurchases"),
}
# source -> (year, quarter, the 10-Q whose statement of operations must agree; a fourth quarter has none), next print
RELEASES = [(s, y, q, t, h14._N[q].format(y + (q == 4))) for s, y, q, t in (
    ("AL75", 2017, 4, None), ("AL77", 2018, 1, "0000899051-18-000017"), ("AL78", 2018, 2, "0000899051-18-000044"), ("AL81", 2018, 3, "0000899051-18-000056"),
    ("AL82", 2018, 4, None), ("AL84", 2019, 1, "0000899051-19-000022"), ("AL86", 2019, 2, "0000899051-19-000060"), ("AL87", 2019, 3, "0000899051-19-000072"),
    ("AL88", 2019, 4, None), ("AL90", 2020, 1, "0000899051-20-000029"), ("AL92", 2020, 2, "0000899051-20-000054"), ("AL94", 2020, 3, "0000899051-20-000078"),
    ("AL97", 2020, 4, None), ("AL100", 2021, 1, "0000899051-21-000036"), ("AL102", 2021, 2, "0000899051-21-000071"), ("AL105", 2021, 3, "0000899051-21-000103"))]
# the Q1 and Q3 2019 releases repeat no range, so the last one stands; the Q4 2019 release ends the practice
GUIDES = [
    ("AL75", 2018, (86.0, 88.0), "We expect the underlying combined ratio* for the Property-Liability business to be between 86 and 88(1) for 2018, including additional growth investments as a result of the recent tax cuts."),
    ("AL77", 2018, (86.0, 88.0), "First quarter results were better than the annual outlook range of 86 to 88(1) as the continued reduction in accident frequency favorably impacted auto insurance profitability."),
    ("AL78", 2018, (85.0, 87.0), "We are improving our underlying combined ratio* outlook range by one point to 85 to 87(1) for the full year 2018"),
    ("AL81", 2018, (85.0, 87.0), "The Property-Liability underlying combined ratio* of 85.4 for the first nine months is at the favorable end of the annual outlook range of 85 to 87(1)."),
    ("AL82", 2019, (86.0, 88.0), "Reflecting these results, the underlying combined ratio* for the Property-Liability business is expected to be between 86 and 88(1) in 2019"),
    ("AL86", 2019, (84.5, 86.5), "This is supported by excellent operating results which have led us to improve our outlook for the 2019 Property-Liability underlying combined ratio* by 1.5 points to 84.5 to 86.5(1)."),
]
# capital, text only: (source, kind, document, sentence)
CAPITAL = [
    ("AL75", "buyback", "Q4 2017 release", "As of December 31, 2017, there was $1.27 billion remaining on the $2.0 billion common share repurchase program, which would represent 3.7% of shares outstanding at the current share price"),
    ("AL77", "buyback", "Q1 2018 release", "As of March 31, 2018, there was $935 million remaining on the $2 billion common share repurchase authorization"),
    ("AL78", "buyback", "Q2 2018 release", "As of June 30, 2018, there was $376 million remaining on the $2 billion common share repurchase authorization"),
    ("AL79", "deal", "release of 2018-08-27", "has agreed to acquire InfoArmor, Inc., a leading provider of employee identity protection to more than 1 million employees and their family members at over 1,400 firms, including more than 100 of the Fortune 500 companies."),
    ("AL80", "deal", "release of 2018-10-05", "has closed its acquisition of InfoArmor Inc., a leading provider of employee identity protection coverage."),
    ("AL81", "buyback", "Q3 2018 release", "A new $3 billion share repurchase authorization, approved today, will begin following the completion of our current program and is expected to conclude by April 2020."),
    ("AL82", "buyback", "Q4 2018 release", "We returned $2.8 billion to common shareholders through a combination of $2.2 billion in common share repurchases and $614 million in common stock dividends"),
    ("AL84", "buyback", "Q1 2019 release", "Upon completion of the ASR in the second quarter, about $1.9 billion will remain on the $3 billion common share repurchase program."),
    ("AL86", "buyback", "Q2 2019 release", "Allstate also returned $664 million of capital to shareholders during the second quarter through a combination of $166 million in common stock dividends and repurchasing $498 million of outstanding shares, including the settlement of the accelerated share repurchase program."),
    ("AL87", "buyback", "Q3 2019 release", "Allstate has repurchased 6.7% of common stock outstanding (23.0 million shares) over the past 12 months and has $962 million remaining on its current share repurchase authorization."),
    ("AL88", "buyback", "Q4 2019 release", "The $3 billion share repurchase program we announced in October 2018 was completed in late January 2020, and today the board approved a new $3 billion share repurchase authorization to be completed by the end of 2021."),
    ("AL90", "buyback", "Q1 2020 release", "In the first quarter we generated strong returns on capital and plan to continue share repurchases under the current $3 billion program, which is expected to be completed by the end of 2021"),
    ("AL91", "deal", "release of 2020-07-07", "has agreed to acquire National General Holdings Corporation for approximately $4 billion in cash, or $34.50 per share."),
    ("AL92", "buyback", "Q2 2020 release", "The acquisition will not impact our $3 billion share repurchase program, which is expected to be completed by the end of 2021."),
    ("AL93", "charge", "release of 2020-09-30", "As a result of these actions, Allstate expects to incur a restructuring charge totaling approximately $290 million, pre-tax, with approximately $210 million to $220 million, pre-tax, to be recognized during the third quarter of 2020, $50 million to $60 million, pre-tax, to be recognized in the fourth quarter of 2020 and any remaining charges to be recognized in the first half of 2021."),
    ("AL94", "buyback", "Q3 2020 release", "In the third quarter, we returned $967 million in cash to shareholders through a combination of $169 million in common shareholder dividends and $798 million in share repurchases, including a $750 million accelerated share repurchase agreement in September."),
    ("AL95", "deal", "release of 2021-01-04", "today announced that it closed its $4 billion acquisition of National General Holdings Corp."),
    ("AL96", "deal", "release of 2021-01-26", "has agreed to sell Allstate Life Insurance Company (ALIC) to entities managed by Blackstone for $2.8 billion. ALIC holds approximately 80% (or $23 billion) of Allstate’s life and annuity reserves"),
    ("AL97", "buyback", "Q4 2020 release", "We acquired National General for $4 billion while providing $2.4 billion in cash returns to shareholders in 2020 through $668 million in common shareholder dividends and the repurchase of $1.7 billion in common shares, or 5.5% of the common shares outstanding."),
    ("AL99", "deal", "release of 2021-03-29", "This transaction, along with the previously announced agreement to sell Allstate Life Insurance Company (ALIC) and certain affiliates to entities managed by Blackstone, completes Allstate’s exit from the life and annuity businesses."),
    ("AL100", "buyback", "Q1 2021 release", "In the first quarter, Allstate returned $765 million to shareholders through a combination of $601 million in share repurchases and $164 million in common share dividends."),
    ("AL101", "deal", "release of 2021-06-01", "has agreed to acquire SafeAuto, a non-standard auto insurance carrier focused on providing state-minimum private-passenger auto insurance with coverage options in 28 states."),
    ("AL102", "buyback", "Q2 2021 release", "The new $5 billion share repurchase program, which is expected to be completed by March 31, 2023, represents 13% of current market capitalization and will be initiated in the third quarter upon completion of the prior $3 billion program."),
    ("AL103", "deal", "release of 2021-10-01", "has obtained all required regulatory approvals and closed the sale of Allstate Life Insurance Company of New York (ALNY) to Wilton Re for approximately $400 million."),
    ("AL104", "deal", "release of 2021-11-01", "has closed the sale of Allstate Life Insurance Company (ALIC) and certain subsidiaries to entities managed by Blackstone for total proceeds of $4 billion"),
    ("AL105", "buyback", "Q3 2021 release", "Through a combination of dividends and share repurchases, Allstate returned nearly $1.5 billion to shareholders in the third quarter. This included executing a $750 million accelerated share repurchase program as part of the current $5 billion authorization."),
]
TAX17 = "2017 results include a tax legislation benefit of $506 million related to the Tax Cuts and Jobs Act of 2017, primarily due to the revaluation of Allstate’s deferred tax assets and liabilities."
GW17 = "The creation of new segments for financial reporting led to goodwill impairment of $125 million related to goodwill that was reallocated to the new Allstate Annuities segment, as previously disclosed."
# sentences of a release that its figures need: source -> ((words before, the sentence, words after), ...)
NOTES = {
    "AL75": (("", TAX17, ""), ("", GW17, "")),
    "AL77": (("the statement shows 'Other revenue' as a line of its own from this release, in the year-ago quarter too, so the comparison with Q4 2017's $9,843M, printed without it, is not like for like; ", "Realized capital losses were $134 million compared to a gain of $134 million in the prior year quarter, which reduced year-over-year revenue growth by 2.8 points.", ""),),
    "AL82": (("", "Realized capital losses, principally from mark to market losses on the public equity portfolio, more than offset adjusted net income* of $430 million in the fourth quarter.", ""),),
    "AL84": (("the year-ago quarter is restated for the pension accounting change of January 1, 2019: ", "Under the new principle, remeasurement of plan assets and projected liabilities are immediately recognized through earnings.", ""),),
    "AL88": (("", "Allstate will no longer provide such guidance and instead focus on the broader measure of adjusted net income return on equity.", " (the guidance is the underlying combined ratio)"),),
    "AL90": (("the quarter's costs include a premium refund for the pandemic: '", "Shelter-in-Place Payback expense | 210 | —", "'"),),
    "AL92": (("the quarter's costs include a premium refund for the pandemic: '", "Shelter-in-Place Payback expense | 738 | — | 948 | —", "'"),),
    "AL94": (("", "2020 catastrophe losses are net of $495 million favorable prior year reserve reestimates related to California wildfire subrogation settlements.", ""),),
    "AL97": (("", "We expect our long-term adjusted net income return on equity to be between 14% and 17% while generating higher growth in personal property-liability and expanding protection services", " (a long-term ambition, no figure for the year)"),),
    "AL100": (("", "Total revenues of $12.5 billion in the first quarter of 2021 increased 26.2% compared to the prior year quarter, primarily reflecting the acquisition of National General.", ""),
              ("", "This was driven by the previously announced agreements to sell Allstate Life Insurance Company and Allstate Life Insurance Company of New York, which generated an aggregate net loss of approximately $4 billion in the quarter.",
               " Those businesses are discontinued operations from this release, out of revenues and pre-tax income in both quarters; the $12,018M of Q4 2020 includes them")),
    "AL105": (("", "SafeAuto was acquired on October 1, 2021 to consolidate into National General’s platform, further increasing personal lines market share", ""),),
}
YEAR = {"AL76": 2017, "AL83": 2018, "AL85": 2018, "AL89": 2019, "AL98": 2020}                     # the history vintages
WORDS = {"AL85": "AL83"}                                                 # the 10-K whose words a vintage carries, where it is not its own
REC = "the 8-K of 2019-05-16, which revises the FY2018 10-K"
_A = "Allstate is primarily engaged in the property and casualty insurance business in the United States and Canada."
ACT = {"AL76": "Allstate is primarily engaged in the property and casualty insurance business and the sale of life and accident and health insurance products in the United States and Canada.",
       "AL83": _A, "AL89": _A, "AL98": _A}
_L = "life, accident and health insurance and annuities"
LINE = {"AL76": f"personal property and casualty insurance (Allstate Protection), protection plans and services (Service Businesses), and {_L}"}
LINE["AL83"] = LINE["AL89"] = LINE["AL76"]
LINE["AL98"] = LINE["AL76"].replace("Service Businesses", "Protection Services")
_H = "The personal property-liability market is highly competitive with carriers competing through"
CYC = {"AL76": h14.CYC["AL71"], "AL83": f"{_H} advertising, price and customer service and distribution.",
       "AL89": f"{_H} underwriting, advertising, price, customer service, innovation and distribution."}
CYC["AL98"] = CYC["AL89"]
_W = "Climate change may affect the occurrence of certain natural events, such as an increase in the frequency or severity of wind"
CLIMATE = {"AL76": "Climate change, solar flares, eruption of volcanoes, El Niño, La Niña and other events to the extent any one of these produces changes in weather patterns may increase the frequency and severity of weather events and natural catastrophes.",
           "AL83": f"{_W} and thunderstorm events, eruptions of volcanoes and tornado or hailstorm events due to increased convection in the atmosphere",
           "AL89": f"{_W}, tornado, hailstorm and thunderstorm events due to increased convection in the atmosphere."}
CLIMATE["AL98"] = CLIMATE["AL89"]
CLOUD = {"AL83": "Our increased use of third party services (e.g. cloud technology and software as a service) can make it more difficult to identify and respond to cyberattacks",
         "AL89": "Our increased use of third-party services (e.g., cloud technology and software as a service) can make it more difficult to identify and respond to cyberattacks"}
CLOUD["AL98"] = CLOUD["AL89"]
TECH = "Allstate’s seven reportable segments use shared services, including human resources, investment, finance, information technology and legal services, provided by Allstate Insurance Company and other affiliates."
ECOM = "highly specialized knowledge in areas such as underwriting, data and analytics, technology and e-commerce, has often been intense"
AUTO = "technological changes, such as autonomous or partially autonomous vehicles or technologies that facilitate ride, car or home sharing."
SEG = ("Total Property-Liability", "Total (?:Service Businesses|Protection Services)", "Total Allstate Life", "Total Allstate Benefits", "Total Allstate Annuities", "Total Corporate and Other")
PRE = r"(\(Loss\) income|Income( \(loss\))?) from operations before income tax (expense|\(benefit\) expense|expense \(benefit\))"
INC = r"(?:Net income(?: \(loss\))?|Net \(loss\) income)"


def statement(d, n):
    """The statement of operations as printed in 2018-2021: total revenues labelled or not, 'Other revenue' from 2018, discontinued operations from 2021."""
    head = r"(?i)^(THE ALLSTATE CORPORATION AND SUBSIDIARIES )?(CONDENSED )?CONSOLIDATED STATEMENTS OF OPERATIONS( \(UNAUDITED\))?$"
    i = d.index(head)
    while not any(re.match(r"Property and casualty insurance premiums", x) for x in d.lines[i:i + 10]):
        i = d.index(head, i + 1)
    j = d.index(r"^Costs and expenses", i)
    pl = d.row(r"Property and casualty insurance premiums( \(net of .*\))?", n, i, j, n)
    la = d.row(r"(Life|Accident and health insurance) premiums and contract charges( \(net of .*\))?", n, i, j, n)
    ni = d.row("Net investment income", n, i, j, n)
    cg = d.row(r"(Total realized capital gains and losses|Realized capital gains \(losses\))", n, i, j, n)
    ot = d.row("Other revenue", n, i, j, n) if any(x.startswith("Other revenue") for x in d.lines[i:j]) else (None, [0.0] * n)
    rl = next(x for x in reversed(d.lines[i:j]) if re.search(r"\d", x))     # the total is the last row with figures before the costs
    assert rl.lower().startswith("total revenues") or num(rl.split("|")[0]) is not None, (d.id, rl)
    rv = [x for x in (num(c) for c in rl.split("|")) if x is not None][:n]
    assert len(rv) == n and all(sum(p) == t for *p, t in zip(pl[1], la[1], ot[1], ni[1], cg[1], rv)), (d.id, "the parts add up to total revenues", rl)
    rev = (d.quote(rl), rv)
    k = next(z for z in range(j, j + 40) if re.fullmatch(PRE, d.lines[z].split("|")[0].strip()))
    pre = d.row(PRE, n, k, k + 1, n)
    tax = d.row(r"Income tax (expense( \(benefit\))?|\(benefit\) expense)", n, k, k + 3, n)
    disc = d.lines[k + 2].startswith("Net income from continuing operations")
    com = d.row(INC + r" applicable to common shareholders", n, k, k + 12, n)
    pref = d.row(r"(Less: )?Preferred stock dividends", n, k, k + 12, n)
    if disc:
        cont = d.row("Net income from continuing operations", n, k, k + 4, n)
        dis = d.row(r"(Loss|Income \(loss\)|Income) from discontinued operations, net of tax", n, k, k + 5, n)
        net = d.row(INC, n, k, k + 6, n)
        nci = d.row(r"Less: Net (income|loss) attributable to noncontrolling interest", n, k, k + 7, n)
        assert all(a + b == c for a, b, c in zip(cont[1], dis[1], net[1])), (d.id, "continuing and discontinued")
        assert all(c - m - p == x for c, m, p, x in zip(net[1], nci[1], pref[1], com[1])), (d.id, "net income to common")
        z = next(q for q in range(k, k + 40) if d.lines[q].strip() == "Diluted")
        eps, ed, et = (d.row(lab, n, z, z + 4, n) for lab in ("Continuing operations", "Discontinued operations", "Total"))
        assert all(abs(a + b - c) < 0.011 for a, b, c in zip(eps[1], ed[1], et[1])), (d.id, "EPS parts")
    else:
        cont = net = d.row(INC, n, k, k + 4, n)
        assert all(x - p == c for x, p, c in zip(net[1], pref[1], com[1])), (d.id, "net income less preferred dividends")
        eps = et = d.row(INC + r" applicable to common shareholders per common share ?(-|—|–) ?Diluted", n, k, k + 40, n)
    assert all(p - t == x for p, t, x in zip(pre[1], tax[1], cont[1])), (d.id, "pre-tax less tax")
    sh = d.row(r"Weighted average common shares ?(-|—|–) ?Diluted", n, k, k + 40, n)
    return dict(pl=pl, la=la, nii=ni, rev=rev, pre=pre, tax=tax, com=com, eps=eps, total=et, shares=sh, cg=cg, disc=disc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the committed 2008-2017 sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "ALL.json"))
    a = ap.parse_args()
    old = json.load(open(a.facts_in, encoding="utf-8"))
    assert max(s["published"] for s in old["sources"].values()) < "2018-01-01" and len(old["sources"]) == 74, "--facts-in must be the 2008-2017 sheet"
    out = json.loads(json.dumps(old))
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC) and pub("AL105") <= "2021-12-31", "source ids follow publication order"
    D = {sid: Doc(a.filings, s[0], s[1], s[2]) for sid, s in SRC.items()}
    out["sources"].update({sid: {"published": s[3], "filed": s[4], "title": s[5],
                                 "url": f"https://www.sec.gov/Archives/edgar/data/899051/{s[0].replace('-', '')}/{s[0]}.txt", "supports": s[6]} for sid, s in SRC.items()})

    # ── the 10-Ks and the revising 8-K: the statement of operations (three years), the summary of selected data (five; the FY2020 10-K prints none) ──
    v16 = old["history_vintages"][-1]
    assert v16["fy_label"] == "FY16"
    T, ROWS = {}, {}

    def put(sid, key, y, got):
        T.setdefault(sid, {})[key] = {y - i: v for i, v in enumerate(got[1])}
        ROWS.setdefault(sid, []).append(got[0])

    for sid, y in YEAR.items():
        f = D[sid]
        st = statement(f, 3)
        for key, k2 in (("nii", "nii"), ("rev", "rev"), ("pre", "pre"), ("tax", "tax"), ("shares", "shares"), ("eps3", "eps"), ("ni3", "com")):
            put(sid, key, y, st[k2])
        put(sid, "prem", y, (st["pl"][0] + " / " + st["la"][0], [p + q for p, q in zip(st["pl"][1], st["la"][1])]))
        if sid != "AL98":
            s0 = f.index(r"^Insurance premiums and contract charges \|")
            assert re.search(r"\| " + r" \| ".join(str(y - i) for i in range(5)) + "$", f.lines[s0 - 2]), (sid, f.lines[s0 - 2])
            for key, lab in (("sprem", "Insurance premiums and contract charges"), ("snii", "Net investment income"), ("srev", "Total revenues"), ("sni", "Net income applicable to common shareholders"),
                             ("eps", r"Net income applicable to common shareholders per common share ?(—|–|-) ?Diluted"), ("bvps", r"Shareholders['’] equity per diluted common share")):
                put(sid, key, y, f.row(lab, 5, s0, s0 + 40))
            for key, k2 in (("sprem", "prem"), ("snii", "nii"), ("srev", "rev"), ("eps", "eps3"), ("sni", "ni3")):
                assert all(T[sid][key][yy] == T[sid][k2][yy] for yy in (y, y - 1, y - 2)), (sid, key, "summary against the statement")
        else:
            assert f.lines[f.index(r"^Item 6\. \| Selected Financial Data")], sid
            for key, k2 in (("sprem", "prem"), ("snii", "nii"), ("srev", "rev"), ("eps", "eps3"), ("sni", "ni3")):
                T[sid][key] = dict(T[sid][k2])
            q = f.quote("Book value per diluted common share (ratio of common shareholders’ equity to total common shares outstanding and dilutive potential common shares outstanding) was $91.50 as of December 31, 2020")
            T[sid]["bvps"] = {2020: float(re.search(r"\$([\d.]+)", q).group(1))}
        put(sid, "cr", y, f.row("Combined ratio", 3))
    # what each filing restates since the last one that reports the year: revenues by the new 'Other revenue' line (the FY2018 10-K), EPS by the
    # pension accounting change (the 8-K of 2019-05-16), nothing else
    names = list(YEAR)
    last = {"eps": {int(y): v for y, v in v16["eps_normalized"].items()}, "srev": {int(y): round(v * 1000) for y, v in v16["revenue_usd_b"].items()},
            "shares": {int(y): v for y, v in v16["diluted_shares_m"].items()}}
    changed = {}
    for s in names:
        for key, seen in last.items():
            for yy, v in T[s][key].items():
                if yy in seen and seen[yy] != v:
                    changed.setdefault((s, key), {})[yy] = (seen[yy], v)
                seen[yy] = v
    assert changed == {("AL83", "srev"): {2014: (35239, 36098), 2015: (35653, 36516), 2016: (36534, 37399), 2017: (38524, 39407)},
                       ("AL85", "eps"): {2014: (6.27, 4.71), 2015: (5.05, 5.26), 2016: (4.67, 4.48), 2017: (8.36, 9.35), 2018: (5.96, 5.70)}}, changed
    cover = Doc(a.filings, SRC["AL85"][0], "eightk", "8-K")
    PENSION = cover.quote("on January 1, 2019, the Company changed its accounting principle for recognizing actuarial gains and losses and expected return on plan assets for pension and other postretirement plans to a more preferable policy under U.S. GAAP.")
    for lab, vals in (("As adjusted", (5.70, 9.35, 4.48)), ("Previously reported", (5.96, 8.36, 4.67))):
        i = cover.index(f"^{lab}")
        assert tuple(cover.row("Net income applicable to common shareholders per common share - diluted", 3, i, i + 8)[1]) == vals, lab

    # ── catastrophe losses of each year against its net income (kept as recurring), and FY2017's listed one-offs ──
    CAT = {2009: 2069, 2010: 2207, 2011: 3815, 2012: 2345, 2013: 1251, 2014: 1993, 2015: 1719, 2016: 2572}              # asserted by gen_all_2010.py and gen_all_2014.py
    NI0 = {2009: 888, 2010: 911, 2011: 787, 2012: 2306, 2013: 2263, 2014: 2746, 2015: 2055, 2016: 1761}
    for yy in (2009, 2010, 2011, 2012, 2016):
        assert f"FY{yy} (${CAT[yy]:,.0f}M against ${NI0[yy]:,.0f}M)" in v16["normalization"], yy
    for sid, y in (("AL75", 2017), ("AL82", 2018), ("AL88", 2019), ("AL97", 2020)):
        CAT[y] = highlight(D[sid], r"Catastrophe losses( \(\d\))?")
    assert (CAT[2017], CAT[2018], CAT[2019], CAT[2020]) == (3234, 2855, 2557, 2811), CAT
    D["AL75"].quote(TAX17), D["AL75"].quote(GW17)
    ni17 = T["AL76"]["sni"][2017]
    assert (506 - 125) < ni17 - (506 - 125), "a benefit larger than the year's income without it"
    note17 = f"FY2017 is kept at GAAP: the one-off items its Q4 2017 release lists (a Tax Act benefit of $506M and a goodwill impairment of $125M) net to a benefit of $381M, a small part of its ${ni17:,.0f}M of net income"
    note13 = re.search(r"FY2013 is kept at GAAP: .*? of net income(?=;)", v16["normalization"]).group(0)
    x08 = v16["eps_excluded"]["2008"]
    assert x08.startswith("a loss of $(2.81) a share, $1,542M,") and note13.endswith("less than its $2,263M of net income")

    def net_income(sid, yy):                                             # as the latest filing to date reports it
        return next((T[s]["sni"][yy] for s in reversed(names[:names.index(sid) + 1]) if yy in T[s]["sni"]), NI0.get(yy))

    def normalization(sid, y):
        first = y - 9
        kept = [yy for yy in range(max(first, 2009), y + 1) if CAT[yy] > net_income(sid, yy)]
        t = ("GAAP diluted EPS, each year from the latest filing that reports it; the company's adjusted net income per share (operating income until the third quarter of 2017) also removes realized capital gains and losses, which recur, "
             "so it is not used (display only). Catastrophe losses recur in every year, so " + ", ".join(f"FY{yy} (${CAT[yy]:,.0f}M against ${net_income(sid, yy):,.0f}M)" for yy in kept)
             + " are kept although those losses, before tax, exceed the year's net income; the 8-K of 2012-05-02 restates 2007 to 2011 for the acquisition-cost guidance adopted on January 1, 2012")
        if names.index(sid) >= names.index("AL85"):
            t += "; the 8-K of 2019-05-16 restates 2014 to 2018 for the pension accounting change of January 1, 2019, under which remeasurement gains and losses go straight through earnings, and the years before 2014 stay as reported"
        t += f"; {note13}; {note17}" + (" as first reported" if names.index(sid) >= names.index("AL85") else "")
        return t + (f"; FY2008 is out: {x08}" if first <= 2008 else "")

    def groups(sid, y):
        """Total revenues by segment (the segment note), the service segment without the intersegment revenues that the note eliminates."""
        f = D[sid]
        s0 = f.index(r"^Reportable segments revenue information")
        rows = [f.row(lab, 3, s0, s0 + 80) for lab in SEG]
        el = f.row(r"Intersegment eliminations", 3, s0, s0 + 80)
        for i, yy in ((0, y), (1, y - 1)):
            assert sum(r[1][i] for r in rows) + el[1][i] == T[sid]["rev"][yy], (sid, yy, "segment revenues")
        vals = [[r[1][0], r[1][1]] for r in rows]
        vals[1] = [vals[1][0] + el[1][0], vals[1][1] + el[1][1]]
        lab = [r[0].split(" | ")[0].replace("Total ", "") for r in rows]
        return {"groups": [[n, round(v[0] / 1000, 3), r1(pct(v[1], v[0]))] for n, v in zip(lab, vals)], "group_rows": [r[0] for r in rows] + [el[0]],
                "groups_basis": f"FY{y % 100:02d} total revenues by segment, {lab[1]} without intersegment revenues (FY{y % 100:02d} growth)"}

    def theme_reads(sid, y):
        ws = WORDS.get(sid, sid)
        f, doc = D[ws], f"FY{y} 10-K"
        for rx in (r"\bstreaming|cord-cut", r"carbon|fossil|energy transition|greenhouse", r"electric (vehicle|car)", r"crypto|bitcoin|blockchain|digital currenc", r"amazon"):
            assert not re.search(rx, f.flat, re.I), (sid, rx, "read it")
        assert len(re.findall(r"e-?commerce", f.flat, re.I)) == (1 if ws in ("AL89", "AL98") else 0), (sid, "e-commerce: read it")
        assert len(re.findall(r"\bcloud", f.flat, re.I)) == (0 if ws == "AL76" else 2), (sid, "cloud: read it")
        r = {"CLOUD": (f"the {doc} does not contain the word; '{f.quote(TECH)}' (Item 1)" if ws == "AL76" else f"the {doc} names it as a tool the company buys: '{f.quote(CLOUD[ws])}' (Item 1A), which")
             + " makes the company a user of technology, not a seller of what the theme displaces, so out of scope",
             "ECOMMERCE": (f"the {doc} contains neither 'e-commerce' nor the name of an online retailer" if ws in ("AL76", "AL83") else f"the {doc} names e-commerce only as a skill it recruits for ('{f.quote(ECOM)}', Item 1A)")
             + ", and the company runs no stores, malls or distribution of goods, so out of scope",
             "STREAMING": f"the {doc} contains neither 'streaming' nor 'cord-cutting', and the company owns no television network or pay-TV service, so out of scope",
             "ENERGY_TRANSITION": (f"the {doc} does not mention carbon or fossil fuels; its climate sentence is about weather losses, '{f.quote(CLIMATE[ws]).rstrip('.')}' (Item 1A), and the company owns no oil, gas or coal "
                                   "reserves or refineries, so out of scope")}
        if sid in ("AL85", "AL89", "AL98"):                              # in force on or after 2020-01-01
            r["EV"] = (f"the {doc} does not mention electric vehicles; what it says of the car is '{f.quote(AUTO).rstrip('.')}' (Item 1A), and the company insures cars and makes neither engines nor parts nor sells fuel, so out of scope")
        if sid in ("AL89", "AL98"):                                      # in force on or after 2020-10-21
            r["CRYPTO"] = f"the {doc} mentions neither crypto-assets nor blockchain, and the company is no payments network, bank, exchange or remittance firm, so out of scope"
        return r

    vs = []
    for sid, y in YEAR.items():
        have = names[:names.index(sid) + 1]
        ws = WORDS.get(sid, sid)
        t, years, lbl, f, w = T[sid], range(y - 9, y + 1), f"FY{y % 100:02d}", D[sid], D[ws]
        doc, wdoc = REC if sid == "AL85" else f"FY{y} 10-K", f"FY{y} 10-K"

        def pick(key, okey, osrc, scale=lambda x: x):                      # each year from the latest filing that reports it
            v, s_ = {}, {}
            for yy in years:
                s = next((s for s in reversed(have) if yy in T[s][key]), None)
                v[str(yy)], s_[str(yy)] = (scale(T[s][key][yy]), s) if s else (v16[okey].get(str(yy)), v16[osrc].get(str(yy)))
            return v, s_
        eps, es = pick("eps", "eps_normalized", "eps_sources")
        rev, rs = pick("srev", "revenue_usd_b", "revenue_sources", lambda x: round(x / 1000, 3))
        sh, ss = pick("shares", "diluted_shares_m", "shares_sources")
        assert [k for k, x in eps.items() if x is None] == (["2008"] if y == 2017 else []) and None not in [*rev.values(), *sh.values()], (sid, eps)
        eps.pop("2008", None), es.pop("2008", None)
        # the builder's rule: CYCLICAL where the vintage 10-K calls the property and casualty market cyclical (issuers in the bond tables aside)
        body = " ".join(x for x in w.lines if not re.match(r"(Total )?(non-)?cyclical\b", x, re.I))
        cyc = bool(re.search("cyclical", re.sub(r"\(cyclical and non-cyclical\)", "", body)))
        assert cyc == bool(re.search("cyclical", CYC[ws])) == (y == 2017), (sid, "cyclical: read it")
        why = f"'{w.quote(ACT[ws])}' ({wdoc}, Item 1); '{w.quote(CYC[ws])}' (Item 1A), " + ("so CYCLICAL (label only)" if cyc else "and the 10-K nowhere calls the market cyclical, so DURABLE (label only)")
        v = {"published": pub(sid), "sources": [sid] + ([ws] if ws != sid else []) + ["AL52", "AL75"] + (["AL46"] if y - 9 <= 2008 else []) + (["AL85"] if y > 2018 else []),
             "company": "The Allstate Corporation", "exchange": "NYSE", "business_line": LINE[ws], "fy_label": lbl, "eps_normalized": eps, "eps_sources": es,
             "eps_excluded": {"2008": x08} if y - 9 <= 2008 else {}, "normalization": normalization(sid, y),
             "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income from operations before income tax ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M ({doc})",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_prem_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax ${t['tax'][y]:,.0f}M on pre-tax ${t['pre'][y]:,.0f}M",
             "fiscal_year": "years ended December 31", "kind": "CYCLICAL" if cyc else "DURABLE", "why": why, **groups(sid, y), "rows": ROWS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        v["theme_reads"] = theme_reads(sid, y)
        vs.append(v)

    # ── the prints ──
    prints, agree = [], 0
    before = old["prints"][-1]["raw"]["revenue_m"]
    assert old["prints"][-1]["quarter"] == "Q3 2017"
    for sid, y, q, tenq, nxt in RELEASES:
        f = D[sid]
        st = statement(f, 2)
        top = f.index(r"CONSOLIDATED STATEMENTS OF OPERATIONS")
        prem = [p + s for p, s in zip(st["pl"][1], st["la"][1])]
        cr = f.row(r"Recorded", 2, 0, 60, 2)
        bv = f.row(r"Book value per common share", 2, 0, 60, 2)
        o1 = f.index(r"^Adjusted net income\*")
        op = f.row(r"per diluted common share", 2, o1, o1 + 2, 2)
        cat = f.row(r"Catastrophe losses", 2, 0, 60, 2)
        assert st["total"][1] == f.row(r"per diluted common share", 2, 0, o1, 2)[1], (sid, "the release's two EPS rows")
        assert [abs(x) for x in st["com"][1]] == [abs(x) for x in f.row(INC + r" applicable to common shareholders", 2, 0, o1, 2)[1]], sid
        if (y, q) < (2018, 4):                                           # the release's property-liability table prints the ratio effects and premiums written
            pw = f.row(r"Premiums written", 2, top, None, 2)
            ce = f.row(r"Effect of catastrophe losses on combined ratio", 2, top, None, 2)
            re_ = f.row(r"Effect of prior year reserve reestimates on combined ratio", 2, top, None, 2)
            rl = "prior year reserve reestimates"
        else:                                                            # later ones only the reconciliation of the underlying ratio: what is taken out, so the sign turns
            k = f.index(r"^Combined ratio \|", top)
            ce, re_ = (f.row(lab, 2, k, k + 8, 2) for lab in ("Effect of catastrophe losses", "Effect of prior year non-catastrophe reserve reestimates"))
            ce, re_ = ((r[0], [-x + 0.0 for x in r[1]]) for r in (ce, re_))
            rl = "prior year non-catastrophe reserve reestimates"
            if (y, q) < (2019, 4):                                       # the same filing's investor supplement: five or more quarters, the fifth is the year-ago one
                sup = Doc(a.filings, SRC[sid][0], "eightk", "EX-99.2")
                t_ = next(x for x in sup.lines if x.startswith("The Allstate Corporation Property-Liability Results"))
                s_ = re.search(r"Premiums written( \$ [\d,]+){5}", t_).group(0)
                n_ = [num(x) for x in re.findall(r"\$ ([\d,]+)", s_)]
                pw = (sup.quote(s_), [n_[0], n_[4]])
            else:
                pw = f.row(r"Premiums written", 2, 30, top, 2)
        c2 = f.row(r"Combined ratio", 2, top, None, 2)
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
        e, s, tot = st["eps"][1], st["shares"][1], st["total"][1]
        lab2 = "accident and health premiums and contract charges" if st["disc"] else "life premiums and contract charges"
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SRC[sid][4], "raw": raw, **d,
             "bvps_now": bv[1][0], "eps_q": e[0], "eps_q_prior": e[1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": s[0], "next_print": nxt,
             "sales_note": f"total revenues {mm(raw['revenue_m'])} vs {mm(raw['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%), realized capital gains (losses) of {mm(cg[1][0])} vs {mm(cg[1][1])} in" + (", continuing operations" if st["disc"] else ""),
             "prem_note": (f"insurance premiums and contract charges {mm(prem[0])} ({d['prem_pct']:+.1f}%), of which property and casualty premiums earned {mm(st['pl'][1][0])} vs {mm(st['pl'][1][1])} and {lab2} {mm(st['la'][1][0])} vs {mm(st['la'][1][1])}; "
                           f"property-liability premiums written {mm(raw['pw_m'])} ({d['pw_pct']:+.1f}%), net investment income {mm(raw['nii_m'])} ({d['nii_pct']:+.1f}%); Property-Liability combined ratio {cr[1][0]:.1f}% vs {cr[1][1]:.1f}%, of which "
                           f"catastrophes {pt(ce[1][0])} vs {pt(ce[1][1])} points ({mm(cat[1][0])} vs {mm(cat[1][1])} pre-tax) and {rl} {pt(re_[1][0])} vs {pt(re_[1][1])} points"),
             "eps_note": (f"quarter EPS {us(e[0])} vs {us(e[1])} (diluted" + (f", continuing operations; {us(tot[0])} vs {us(tot[1])} with the discontinued life and annuity businesses)" if st["disc"] else ")")
                          + f"; adjusted net income per diluted share {us(op[1][0])} vs {us(op[1][1])}, without realized capital gains and losses (display only)"),
             "shares_note": f"{s[0]:,.1f}M average diluted shares in the quarter vs {s[1]:,.1f}M a year earlier; book value per share {us(bv[1][0])} vs {us(bv[1][1])}",
             "rows": [z[0] for z in (st["pl"], st["la"], st["nii"], st["rev"], st["pre"], st["eps"], st["total"], st["shares"], cr, bv, op, pw, cat, ce, re_, cg)]}
        p["rows"] = list(dict.fromkeys(p["rows"]))
        if sid in NOTES:
            p["note"] = "; ".join(f"{b}{f.quote(s_)}{e_}" if b.endswith("'") else f"{b}'{f.quote(s_).rstrip('.')}'{e_}" for b, s_, e_ in NOTES[sid])
        if q == 4:
            y4 = statement(f, 4)                                         # the quarter's two columns, then the twelve months' two
            fr, fp, ft, fe, fs = (y4[k][1][2:] for k in ("rev", "pre", "tax", "eps", "shares"))
            fpre = [u + w for u, w in zip(y4["pl"][1][2:], y4["la"][1][2:])]
            fc = [highlight(f, "Recorded", c) for c in (3, 4)]
            fo = highlight(f, r"per diluted common share\*", 3, o1)
            lab = f"FY{y % 100:02d}"
            pmn = f"{lab} income from operations before income tax ${fp[0]:,.0f}M / total revenues ${fr[0]:,.0f}M (Q4 {y} release)"
            more = {2017: f"; {note17}", 2018: f"; its catastrophe losses of ${CAT[2018]:,.0f}M before tax exceed its $2,104M of net income and recur, so it is kept; FY2008 has left the ten years"}.get(y, "")
            assert y != 2018 or y4["com"][1][2] == 2104
            p["fy_actual"] = {"fy": y, "fy_label": lab, "eps_normalized": fe[0], "revenue_usd_b": round(fr[0] / 1000, 3), "diluted_shares_m": fs[0],
                              "normalization_note": f"{lab} ${fe[0]:.2f} diluted EPS from the Q4 {y} release (adjusted net income ${fo:.2f} a share, display only){more}",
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
        assert any(re.match(h14.UNDER.format(" and"), x) for x in D[sid].lines[:60]), (sid, "what the ratio leaves out")
        assert all(re.search(rf"\b{x:g}\b", q) for x in (lo, hi)), (sid, lo, hi)
        guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": qn[sid], "combined_ratio_guide": [lo, hi],
                       "combined_ratio_guide_note": "a ratio without catastrophes, reserve reestimates and the amortization of purchased intangible assets, no EPS, so no field",
                       "quotes": [q], "note": f"'{q.rstrip('.')}' ({qn[sid]}); no figure per share"})
    dv = lambda sid, r, s, doc: {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ('{D[sid].quote(s)}' {doc})"}
    dividends = [dv("AL75", 0.46, "Reflecting this outlook and a reduction in the U.S. federal income tax rate, the quarterly dividend has been increased 24% to 46 cents per share for the first quarter of 2018.", "Q4 2017 release"),
                 dv("AL83", 0.50, "On February 8, 2019, we declared a common shareholder dividend of $0.50, payable on April 1, 2019.", "FY2018 10-K"),
                 dv("AL89", 0.54, "On February 20, 2020, we declared a common shareholder dividend of $0.54, payable on April 1, 2020.", "FY2019 10-K"),
                 dv("AL100", 0.81, "In February, we announced a quarterly dividend of $0.81, an increase of 50%, reflecting our growth strategy and sustainable earnings potential", "Q1 2021 release")]
    capital = [{"published": pub(sid), "source": sid, "kind": kind, "text": f"'{D[sid].quote(s).rstrip('.')}' ({doc})"} for sid, kind, doc, s in CAPITAL]
    for k, new in (("history_vintages", vs), ("prints", prints), ("guides", guides), ("dividends", dividends), ("capital", capital)):
        out[k] = old[k] + new
        assert out[k][:len(old[k])] == old[k] and [x["published"] for x in out[k]] == sorted(x["published"] for x in out[k]), k
    out["_doc"] = old["_doc"].replace("gen_all_2010.py and gen_all_2014.py from", "gen_all_2010.py, gen_all_2014.py and gen_all_2018.py from")
    assert out["_doc"] != old["_doc"]
    assert all(out["sources"][s] == x for s, x in old["sources"].items()) and out["rule_t"] == old["rule_t"]
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chk = {os.path.join(os.path.dirname(f), glob.escape(os.path.basename(f))): list(dict.fromkeys(s)) for f, s in CHECK.items()}
    json.dump(chk, open(os.path.join(a.filings, "checklist_all_2018.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(guides)} guides, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(SRC)} sources; {sum(map(len, chk.values()))} strings to verify; {agree} rows equal the 10-Qs'")


if __name__ == "__main__":
    main()
