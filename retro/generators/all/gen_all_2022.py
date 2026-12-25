#!/usr/bin/env python3
"""
Extend retro/facts/ALL.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is unchanged.

    git show 0cb79abaa:retro/facts/ALL.json > <sheet0821>             # or gen_all_2018.py --out <sheet0821>
    python3 -I retro/generators/all/gen_all_2022.py --filings <dir> --facts-in <sheet0821> [--out retro/facts/ALL.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 899051 <dir>
    python3 retro/tools/edgar.py fetch 899051 <dir> --from 2022-01-01 --to 2026-12-19 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

Same discipline as gen_all.py, whose document reader it uses: every figure from its own labelled row (kept in the fact), every rate, margin
and ratio change computed here and again by the builder, every quotation asserted in its own filing and written to
<dir>/checklist_all_2022.json for retro/tools/verbatim.py. No filing accepted after 2026-12-18 is opened.

Rules (retro/README.md, "ALL 2022-2026"; decided before any 2022-2026 model was built or scored):
  - EPS as before, GAAP diluted, each year from the latest filing that reports it; where the filing splits it, the figure of continuing
    operations, as the 2021 prints already are. FY2021 is $16.98; the FY2021 10-K recasts 2019 and 2020, earlier years stay as reported.
    The total, $4.96, holds the loss on the life and annuity businesses, a one-off larger than the year's income, so it fails the AAPL test;
  - FY2022 and FY2023 are losses and are out from their own releases. FY2022's adjusted figure is a loss too. FY2023's $0.95 of adjusted
    net income leaves out investment gains and losses, which recur (the FY2008 rule), and its listed one-offs are far below the loss;
  - the FY2023 10-K restates 2021 and 2022 for the long-duration insurance guidance of January 1, 2023, a vintage of its own day;
  - FY2024 is kept at GAAP with catastrophes above net income (the FY2005 rule); FY2025 is tested on its own release for one-off benefits:
    the gains on the two businesses sold are a small part of net income, so GAAP stays;
  - acquisitions and sales stay in growth as published (the BJ Services rule); the benefits businesses are no discontinued operations;
  - no filing guides EPS, revenue or the combined ratio in numbers. Announced quarterly results before the release (three quarters of 2022)
    are no field; rule T, the signals and the thresholds are unchanged; repurchases, deals and sales are text.
"""
import argparse
import glob
import importlib.util
import json
import os
import re

_s = importlib.util.spec_from_file_location("gen_all_2018", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_all_2018.py"))
h18 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(h18)
g, h14 = h18.g, h18.h14
num, pct, r1, derived, CHECK, Doc, AC, DS, REL, highlight, N8 = g.num, g.pct, g.r1, g.derived, g.CHECK, g.Doc, g.AC, g.DS, h14.REL, h14.highlight, h18.N8


def K10(acc, pub, at, when, y, what):
    return (acc, "tenk", "10-K", pub, f"accepted {at} ET, {when}", f"Allstate FY{y} 10-K", what)


def Q10(acc, pub, at, q, what):
    return (acc, "tenq", "10-Q", pub, f"accepted {at} ET, {AC}", f"Allstate {q} 10-Q", what)


SRC = {
    "AL106": REL("0000899051-22-000009", "2022-02-03", "2022-02-02 16:16", "Q4 2021", " and full-year 2021"),
    "AL107": K10("0000899051-22-000015", "2022-02-18", "2022-02-18 15:17", DS, 2021, "2019-2021 EPS and revenue from continuing operations, diluted shares, the business and its segments"),
    "AL108": REL("0000899051-22-000029", "2022-05-05", "2022-05-04 16:18", "Q1 2022", ", the $0.85 dividend and the repurchases"),
    "AL109": REL("0000899051-22-000050", "2022-08-04", "2022-08-03 16:16", "Q2 2022", " and the repurchases"),
    "AL110": REL("0000899051-22-000078", "2022-11-03", "2022-11-02 16:16", "Q3 2022", " and the repurchases"),
    "AL111": REL("0000899051-23-000013", "2023-02-02", "2023-02-01 16:16", "Q4 2022", ", full-year 2022 and the repurchases"),
    "AL112": K10("0000899051-23-000020", "2023-02-17", "2023-02-16 17:32", AC, 2022, "2020-2022 EPS, revenue and diluted shares, the business and its segments"),
    "AL113": REL("0000899051-23-000036", "2023-05-04", "2023-05-03 16:16", "Q1 2023", " and the repurchases"),
    "AL114": Q10("0000899051-23-000037", "2023-05-04", "2023-05-03 16:18", "Q1 2023", "the $0.89 dividend"),
    "AL115": REL("0000899051-23-000062", "2023-08-02", "2023-08-01 16:15", "Q2 2023", " and the suspended repurchases"),
    "AL116": REL("0000899051-23-000075", "2023-11-02", "2023-11-01 16:16", "Q3 2023"),
    "AL117": REL("0000899051-24-000005", "2024-02-08", "2024-02-07 16:16", "Q4 2023", " and full-year 2023"),
    "AL118": K10("0000899051-24-000013", "2024-02-21", "2024-02-21 14:09", DS, 2023, "2021-2023 EPS and revenue, 2021 and 2022 restated, diluted shares, the business and its segments"),
    "AL119": REL("0000899051-24-000023", "2024-05-02", "2024-05-01 16:15", "Q1 2024"),
    "AL120": Q10("0000899051-24-000024", "2024-05-02", "2024-05-01 16:17", "Q1 2024", "the $0.92 dividend and the expired repurchase authorization"),
    "AL121": REL("0000899051-24-000053", "2024-08-01", "2024-07-31 16:15", "Q2 2024"),
    "AL122": ("0000899051-24-000058", "eightk", "EX-99", "2024-08-14", f"accepted 2024-08-13 17:15 ET, {AC}", "Allstate news release on Employer Voluntary Benefits (8-K, exhibit 99)", "an agreed sale (text)"),
    "AL123": REL("0000899051-24-000082", "2024-10-31", "2024-10-30 16:15", "Q3 2024"),
    "AL124": ("0000899051-25-000003", "eightk", "EX-99", "2025-01-31", f"accepted 2025-01-30 16:27 ET, {AC}", "Allstate news release on Group Health (8-K, exhibit 99)", "an agreed sale (text)"),
    "AL125": REL("0000899051-25-000009", "2025-02-06", "2025-02-05 16:15", "Q4 2024", " and full-year 2024"),
    "AL126": K10("0000899051-25-000015", "2025-02-24", "2025-02-24 12:23", DS, 2024, "2022-2024 EPS, revenue and diluted shares, the business and its segments"),
    "AL127": N8("0000899051-25-000022", "EX-99", "2025-04-01", f"accepted 2025-04-01 11:20 ET, {DS}", "news release on Employer Voluntary Benefits", "a closed sale (text)"),
    "AL128": REL("0000899051-25-000040", "2025-05-01", "2025-04-30 16:16", "Q1 2025", ", the $1.00 dividend and the new repurchase program"),
    "AL129": N8("0000899051-25-000060", "EX-99", "2025-07-01", f"accepted 2025-07-01 11:37 ET, {DS}", "news release on Group Health", "a closed sale (text)"),
    "AL130": REL("0000899051-25-000068", "2025-07-31", "2025-07-30 16:16", "Q2 2025", " and the repurchases"),
    "AL131": REL("0000899051-25-000100", "2025-11-06", "2025-11-05 16:17", "Q3 2025", " and the repurchases"),
    "AL132": REL("0000899051-26-000013", "2026-02-05", "2026-02-04 16:17", "Q4 2025", ", full-year 2025, the $1.08 dividend and the new repurchase program"),
    "AL133": K10("0000899051-26-000031", "2026-02-20", "2026-02-19 19:01", AC, 2025, "2023-2025 EPS, revenue and diluted shares, the business and its segments"),
    "AL134": REL("0000899051-26-000074", "2026-04-30", "2026-04-29 16:15", "Q1 2026", " and the repurchases"),
    "AL135": REL("0000899051-26-000117", "2026-08-06", "2026-08-05 16:15", "Q2 2026", " and the repurchases"),
    "AL136": REL("0000899051-26-000156", "2026-11-05", "2026-11-04 16:16", "Q3 2026", " and the repurchases"),
}
_K = "0000899051-"
RELEASES = [(s, y, q, t and _K + t, h14._N[q].format(y + (q == 4))) for s, y, q, t in (
    ("AL106", 2021, 4, None), ("AL108", 2022, 1, "22-000030"), ("AL109", 2022, 2, "22-000051"), ("AL110", 2022, 3, "22-000079"),
    ("AL111", 2022, 4, None), ("AL113", 2023, 1, "23-000037"), ("AL115", 2023, 2, "23-000063"), ("AL116", 2023, 3, "23-000076"),
    ("AL117", 2023, 4, None), ("AL119", 2024, 1, "24-000024"), ("AL121", 2024, 2, "24-000054"), ("AL123", 2024, 3, "24-000083"),
    ("AL125", 2024, 4, None), ("AL128", 2025, 1, "25-000042"), ("AL130", 2025, 2, "25-000070"), ("AL131", 2025, 3, "25-000102"),
    ("AL132", 2025, 4, None), ("AL134", 2026, 1, "26-000075"), ("AL135", 2026, 2, "26-000118"), ("AL136", 2026, 3, "26-000157"))]
# capital, text only: (source, kind, document, sentence)
CAPITAL = [
    ("AL106", "buyback", "Q4 2021 release", "We also returned $4.1 billion to common shareholders in 2021 through a combination of $3.3 billion in share repurchases and $885 million of shareholder dividends."),
    ("AL108", "buyback", "Q1 2022 release", "We have $2.5 billion remaining on the current $5 billion share repurchase authorization, which is expected to be completed early next year."),
    ("AL109", "buyback", "Q2 2022 release", "Shares outstanding have been reduced by 8.7% over the last twelve months and $1.8 billion remains on the current $5 billion share repurchase authorization, which is expected to be completed early next year"),
    ("AL110", "buyback", "Q3 2022 release", "We have $1.2 billion remaining on our current $5 billion share repurchase authorization, which is expected to be completed after the first quarter of 2023 as we moderate the pace of share repurchases"),
    ("AL111", "buyback", "Q4 2022 release", "In the fourth quarter we returned $582 million to common shareholders through a combination of $354 million in share repurchases and $228 million in common shareholder dividends."),
    ("AL113", "buyback", "Q1 2023 release", "Common shareholders received dividends of $224 million and $153 million of shares were repurchased in the first quarter"),
    ("AL115", "buyback", "Q2 2023 release", "Share repurchases under the current $5 billion authorization were suspended in July reflecting underwriting losses"),
    ("AL120", "buyback", "Q1 2024 10-Q", "On March 31, 2024, our $5.00 billion share repurchase authorization expired with $472 million remaining."),
    ("AL122", "deal", "release of 2024-08-13", "announced a definitive agreement to sell the Employer Voluntary Benefits business to StanCorp Financial Group, Inc., (The Standard) for $2.0 billion."),
    ("AL124", "deal", "release of 2025-01-30", "announced a definitive agreement to sell its Group Health business to Nationwide for $1.25 billion in cash, adjusted for the closing balance sheet, and subject to standard closing conditions including regulatory approvals."),
    ("AL127", "deal", "release of 2025-04-01", "today completed the sale of its Employer Voluntary Benefits business to StanCorp Financial Group, Inc., (The Standard) for $2.0 billion."),
    ("AL128", "buyback", "Q1 2025 release", "We continue to proactively manage capital, as evidenced by our previously announced $1.5 billion share repurchase program and quarterly dividend increase to $1.00 per common share."),
    ("AL129", "deal", "release of 2025-07-01", "today completed the sale of its Group Health business to Nationwide for $1.25 billion."),
    ("AL130", "buyback", "Q2 2025 release", "Shareholders also benefited from a 9% increase in the quarterly dividend to $1.00 per common share, and we repurchased $341 million of common stock."),
    ("AL131", "buyback", "Q3 2025 release", "Allstate returned $624 million to common shareholders through a combination of $360 million in share repurchases and $264 million in common shareholder dividends in the third quarter."),
    ("AL132", "buyback", "Q4 2025 release", "In addition, a $4.0 billion share repurchase program, over 24 months, will commence once the existing $1.5 billion program has been fully executed"),
    ("AL134", "buyback", "Q1 2026 release", "Increased capital was deployed to investment opportunities, and $881 million of cash was provided to shareholders through dividends and share repurchases"),
    ("AL135", "buyback", "Q2 2026 release", "In the second quarter, we returned $1.3 billion to shareholders through $1.0 billion in share repurchases and $280 million in dividends."),
    ("AL136", "buyback", "Q3 2026 release", "As of Sept. 30, $1.3 billion remains under the $4.0 billion share repurchase authorization initiated in February 2026."),
]
_RC = "Prior periods have been recast to reflect the impact of the adoption of Financial Accounting Standard Board (“FASB”) guidance revising the accounting for certain long-duration insurance contracts in the Health and Benefits segment."
# sentences of a release that its figures need: source -> ((words before, the sentence, words after), ...)
NOTES = {
    "AL106": (("rate increases: ", "We are adapting to higher auto claim costs by raising premiums with Allstate brand implemented rate increases in the quarter at 2.9% of countrywide premiums, reducing expenses and managing loss costs.", ""),),
    "AL108": (("rate increases: ", "Allstate brand implemented auto rate increases were made in 28 locations in the first quarter at an average of 9.3%, or 3.6% on total premiums.", ""),),
    "AL109": (("rate increases: ", "Allstate brand implemented auto rate increases in 30 locations in the second quarter at an average of 8.7%, or 2.5% on total premiums, bringing the year to date impact to 6.1% on total premiums.", ""),),
    "AL110": (("rate increases: ", "Allstate brand implemented auto rate increases in 19 locations in the third quarter at an average of 14.0%, or 4.7% on total premiums, bringing the year-to-date impact to 10.8% on total premiums and the trailing twelve-month impact to 13.7%.", ""),),
    "AL111": (("rate increases: ", "Total rate increases in 2022 for Allstate brand auto insurance are expected to raise annualized written premiums by approximately 16.9% or $4.1 billion.", ""),
              ("other revenue: ", "Includes $83 million related to the gain on sale of headquarters in the fourth quarter of 2022 reported as other revenue in Corporate and Other segment.", "")),
    "AL113": (("the year-ago quarter is restated: ", _RC, ""),
              ("rate increases: ", "Allstate brand implemented auto rate increases in 28 locations in the first quarter at an average of 8.4%, or 1.7% on total premiums, which should raise annualized written premiums by approximately $454 million.", "")),
    "AL115": (("the year-ago quarter is restated: ", _RC, ""),
              ("rate increases: ", "Allstate brand auto rate increases were implemented in 34 locations in the second quarter at an average of 10.0%, resulting in an annualized total brand premium impact of 5.8% in the quarter and 7.5% through the first six months of 2023.", "")),
    "AL116": (("the year-ago quarter is restated: ", _RC, ""),
              ("rate increases: ", "Allstate brand auto rate increases were implemented in 25 locations in the third quarter at an average of 5.9%, resulting in an annualized total brand premium impact of 2.0% in the quarter and 9.5% through the first nine months of 2023.", "")),
    "AL117": (("the year-ago quarter is restated: ", _RC, ""),
              ("rate increases: ", "Allstate brand auto rate increases were implemented in 33 locations in the fourth quarter at an average of 13.5%, resulting in an annualized total brand premium impact of 6.9% in the quarter and 16.4% for the year.", "")),
    "AL119": (("rate increases: ", "Allstate brand auto rate increases were implemented in 27 locations in the first quarter at an average of 8.4%, resulting in an annualized total brand premium impact of 2.4% in the quarter.", ""),),
    "AL121": (("rate increases: ", "Allstate brand auto rate increases were implemented in 21 locations in the second quarter at an average of 5.7%, resulting in an annualized total brand premium impact of 1.0% in the quarter.", ""),),
    "AL123": (("rate increases: ", "Allstate brand auto rate increases result in an annualized total brand premium impact of 2.9% in the quarter and 6.3% through the first nine months of 2024.", ""),),
    "AL125": (("rate increases: ", "Auto rate increases result in an annualized premium impact of 0.9% in the quarter and 7.5% in 2024.", ""),
              ("", "The expected combined proceeds of $3.25 billion from the sale of Employer Voluntary Benefits and Group Health will generate a financial book gain of approximately $1.0 billion in 2025.", "")),
    "AL128": (("catastrophe losses: ", "Net of reinsurance recoveries of $1.1 billion; gross losses before reinsurance recoveries and reinstatement premiums were $3.3 billion.", ""),
              ("rate increases: ", "Auto rate increases result in an annualized premium impact of 1.4% in the first quarter.", ""),
              ("", "The sale of the Employer Voluntary Benefits business closed on April 1, 2025, generating a financial book gain of approximately $625 million that will be recorded in the second quarter of 2025.", "")),
    "AL130": (("rate increases: ", "Auto insurance rate increases result in an annualized premium impact of 0.4% in the second quarter, reflecting continued moderation in loss cost trends.", ""),
              ("in pre-tax income: ", "The sale of the Employer Voluntary Benefits business closed on April 1, 2025, generating a financial book gain of $643 million, after-tax, in the second quarter of 2025.", "")),
    "AL131": (("rate increases: ", "Auto insurance rate increases resulted in an annualized premium impact of 0.6% in the third quarter, reflecting continued moderation in loss cost trends.", ""),),
    "AL132": (("rate increases: ", "Auto insurance rate increases resulted in an annualized premium impact of 0.2% in the fourth quarter and 2.6% in 2025.", ""),),
}
YEAR = {"AL107": 2021, "AL112": 2022, "AL118": 2023, "AL126": 2024, "AL133": 2025}                # the history vintages
ACT = dict.fromkeys(YEAR, ("Allstate is primarily engaged in the property and casualty insurance business in the United States and Canada.", "Item 1"))
_C = "Allstate is one of the country’s largest personal property and casualty insurers and is organized into "
ACT["AL126"] = (_C + "five reportable segments: Allstate Protection, Run-off Property-Liability, Protection Services, Allstate Health and Benefits, and Corporate and Other.", "notes")
ACT["AL133"] = (_C + "four reportable segments: Allstate Protection, Run-off Property-Liability, Protection Services and Corporate.", "notes")
LINE = "personal property and casualty insurance (Allstate Protection), protection plans and services (Protection Services), and accident and health insurance (Allstate Health and Benefits)"
LINE25 = "personal property and casualty insurance (Allstate Protection) and protection plans and services (Protection Services)"
CYC = h18.CYC["AL98"]
CLOUD = {"AL107": h18.CLOUD["AL98"], "AL112": h18.CLOUD["AL98"], "AL118": h18.CLOUD["AL98"],
         "AL126": "Use of third-party services (e.g., cloud technology, software as a service and artificial intelligence) can make it more difficult to identify and respond to cyberattacks",
         "AL133": "cybersecurity operational risks, including those posed by the use of third-party services (e.g., cloud technology, software as a service) and artificial intelligence"}
_E = "highly specialized knowledge in areas such as underwriting, data and analytics, technology and e-commerce, "
ECOM = {"AL107": _E + "has often been intense", "AL112": _E + "is intense", "AL118": _E + "is intense"}
CLIMATE = dict.fromkeys(YEAR, "Climate change affects the occurrence of certain natural events, such as increasing the frequency or severity of wind, tornado, hailstorm and thunderstorm events due to increased convection in the atmosphere.")
CLIMATE["AL133"] = "Climate change may also impair our ability to identify and quantify potential losses and offer customers products at an affordable price."
_G = "Allstate has publicly reported its greenhouse gas inventory since 2010"
GHG = {"AL112": "The required information about climate-related risks would also include disclosure of a registrant’s greenhouse gas emissions", "AL118": _G, "AL126": _G, "AL133": _G}
_T = "Technological changes, such as autonomous or partially autonomous vehicles or technologies that facilitate ride, car or home sharing could disrupt the demand for products from current customers"
AUTO = {"AL107": h18.AUTO, "AL112": h18.AUTO, "AL118": _T, "AL126": _T,
        "AL133": "Increasing adoption of newer technologies such as advanced driver assistance systems and autonomous vehicles or changes in business models that increase ride or car sharing could disrupt the demand for products"}
_AI = "Our competitive position could be impacted if we are unable to deploy, in a cost effective and competitive "
AI = {"AL112": _AI + "manner, technology such as artificial intelligence and machine learning that collects and analyzes data to inform underwriting or other decisions",
      "AL118": _AI + "manner, technology such as artificial intelligence, large language models and machine learning that collects and analyzes data to inform underwriting or other decisions",
      "AL126": _AI + "and minimally disruptive manner, technology such as artificial intelligence, large language models, machine learning and predictive analytics that collects and analyzes data to inform our decisions",
      "AL133": "Using generative and agentic artificial intelligence to improve customer value"}
_NI = r"(?:Net income(?: \(loss\))?|Net \(loss\) income|Net loss)"
PRE = r"(?:\(Loss\) income|Income(?: \(loss\))?|Loss) from operations before income tax(?:es| expense(?: \(benefit\))?| \(benefit\) expense| benefit)?"
TAX = r"Income tax (?:expense(?: \(benefit\))?|\(benefit\) expense|benefit)"

# (filing, figure) -> year: (as last reported, as restated)
CHANGED = {("AL107", "eps"): {2020: (17.31, 16.84), 2019: (14.03, 12.47)}, ("AL107", "rev"): {2020: (44791, 41909), 2019: (44675, 41541)},
           ("AL118", "eps"): {2022: (-5.22, -5.14), 2021: (16.98, 17.03)}, ("AL118", "rev"): {2022: (51412, 51411), 2021: (50588, 50601)}}


def statement(d, n):
    """The statement of operations as printed in 2022-2026: five revenue lines, noncontrolling interest, discontinued operations to the FY2023 10-K."""
    head = r"(?i)^(THE ALLSTATE CORPORATION AND SUBSIDIARIES )?(CONDENSED )?CONSOLIDATED STATEMENTS OF OPERATIONS( \(UNAUDITED\))?$"
    i = d.index(head)
    while not any(re.match(r"Property and casualty insurance premiums", x) for x in d.lines[i:i + 10]):
        i = d.index(head, i + 1)
    j = d.index(r"^Costs and expenses", i)
    pl = d.row(r"Property and casualty insurance premiums( \(net of .*\))?", n, i, j, n)
    la = d.row(r"Accident and health insurance premiums and contract charges( \(net of .*\))?", n, i, j, n)
    ot, ni, cg = d.row("Other revenue", n, i, j, n), d.row("Net investment income", n, i, j, n), d.row(r"Net gains \(losses\) on investments and derivatives", n, i, j, n)
    rev = d.row("Total revenues", n, i, j, n)
    assert all(sum(p) == t for *p, t in zip(pl[1], la[1], ot[1], ni[1], cg[1], rev[1])), (d.id, "the parts add up to total revenues")
    k = next(z for z in range(j, j + 40) if re.fullmatch(PRE, d.lines[z].split("|")[0].strip()))
    pre, tax = d.row(PRE, n, k, k + 1, n), d.row(TAX, n, k, k + 3, n)
    disc = bool(re.match(_NI + " from continuing operations", d.lines[k + 2]))
    com, pref = d.row(_NI + r" applicable to common shareholders", n, k, k + 12, n), d.row(r"Less: Preferred stock dividends", n, k, k + 12, n)
    nci = d.row(r"Less: Net (?:income|loss|income \(loss\)|\(loss\) income) attributable to noncontrolling interest", n, k, k + 9, n)
    net = d.row(_NI, n, k, k + 7, n)
    cont = d.row(_NI + " from continuing operations", n, k, k + 4, n) if disc else net
    if disc:
        dis = d.row(r"(?:Loss|Income \(loss\)|\(Loss\) income|Income) from discontinued operations, net of tax", n, k, k + 5, n)
        assert all(a + b == c for a, b, c in zip(cont[1], dis[1], net[1])), (d.id, "continuing and discontinued")
        z = next(q for q in range(k, k + 40) if d.lines[q].strip() == "Diluted")
        eps, ed, et = (d.row(lab, n, z, z + 5, n) for lab in ("Continuing operations", "Discontinued operations", "Total"))
        assert all(abs(a + b - c) < 0.011 for a, b, c in zip(eps[1], ed[1], et[1])), (d.id, "EPS parts")
    else:
        eps = et = d.row(_NI + r" applicable to common shareholders per common share ?(-|—|–) ?Diluted", n, k, k + 40, n)
    assert all(c - m - p == x for c, m, p, x in zip(net[1], nci[1], pref[1], com[1])), (d.id, "net income to common")
    assert all(p - t == x for p, t, x in zip(pre[1], tax[1], cont[1])), (d.id, "pre-tax less tax")
    sh = d.row(r"Weighted average common shares ?(-|—|–) ?Diluted", n, k, k + 40, n)
    ccom = [c - m - p for c, m, p in zip(cont[1], nci[1], pref[1])]          # continuing operations' income to common shareholders
    assert all(abs(c / s - e) < 0.02 for c, s, e in zip(ccom, sh[1], eps[1])), (d.id, "EPS against income and shares")
    return dict(pl=pl, la=la, nii=ni, rev=rev, pre=pre, tax=tax, com=com, ccom=ccom, eps=eps, total=et, shares=sh, cg=cg, disc=disc)


def cells(d, label, start, end, n=2):
    """gen_all's row for a line whose cells carry footnote marks of their own ('2,202 | (1) | 731')."""
    for ln in d.lines[start:end]:
        c = [x.strip() for x in ln.split("|")]
        if re.fullmatch(f"(?:{label})" + r"( ?\(\d\))*\*?( ?\(\d\))*", c[0]):
            v = [x for x in (num(y) for y in c[1:] if not re.fullmatch(r"\(\d\)", y)) if x is not None]
            if len(v) >= n:
                return d.quote(ln), v[:n]
    raise AssertionError((d.id, "row not found", label))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the committed 2008-2021 sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "ALL.json"))
    a = ap.parse_args()
    old = json.load(open(a.facts_in, encoding="utf-8"))
    assert max(s["published"] for s in old["sources"].values()) < "2022-01-01" and len(old["sources"]) == 105, "--facts-in must be the 2008-2021 sheet"
    out = json.loads(json.dumps(old))
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC) and pub("AL136") <= "2026-12-18", "source ids follow publication order"
    D = {sid: Doc(a.filings, s[0], s[1], s[2]) for sid, s in SRC.items()}
    out["sources"].update({sid: {"published": s[3], "filed": s[4], "title": s[5],
                                 "url": f"https://www.sec.gov/Archives/edgar/data/899051/{s[0].replace('-', '')}/{s[0]}.txt", "supports": s[6]} for sid, s in SRC.items()})
    v20 = old["history_vintages"][-1]
    assert v20["fy_label"] == "FY20"
    us = lambda z: f"${z:,.2f}" if z >= 0 else f"$({-z:,.2f})"
    mm = lambda z: f"${z:,.0f}M" if z >= 0 else f"$({-z:,.0f})M"

    # ── the 10-Ks: the statement of operations (three years; none prints a longer summary) ──
    T, ROWS, names = {}, {}, list(YEAR)
    for sid, y in YEAR.items():
        f, st = D[sid], statement(D[sid], 3)
        assert f.lines[f.index(r"^Item 6\. \|")], sid
        yrs = (y, y - 1, y - 2)
        t = {k: dict(zip(yrs, st[k][1])) for k in ("nii", "rev", "pre", "tax", "shares", "eps", "total", "com")}
        t["prem"] = {yy: p + q for yy, p, q in zip(yrs, st["pl"][1], st["la"][1])}
        t["ccom"] = dict(zip(yrs, st["ccom"]))
        cr = f.row("Combined ratio", 3)
        t["cr"] = dict(zip(yrs, cr[1]))
        q = f.quote(re.search(rf"Book value per diluted common share \(ratio of (?:Allstate )?common shareholders’ equity to total common shares outstanding and dilutive potential common shares outstanding\) was \$[\d.]+ as of December 31, {y}", f.flat).group(0))
        t["bvps"] = {y: float(re.search(r"\$([\d.]+)", q).group(1))}
        T[sid] = t
        ROWS[sid] = [st[k][0] for k in ("pl", "la", "nii", "rev", "pre", "tax", "com", "eps", "total", "shares")] + [cr[0]]
        ROWS[sid] = list(dict.fromkeys(ROWS[sid]))
    # what each 10-K restates since the last filing that reports the year: the two businesses sold in 2021 (FY2021), long-duration contracts (FY2023)
    last = {"eps": {int(y): v for y, v in v20["eps_normalized"].items()}, "rev": {int(y): round(v * 1000) for y, v in v20["revenue_usd_b"].items()},
            "shares": {int(y): v for y, v in v20["diluted_shares_m"].items()}}
    changed = {}
    for s in names:
        for key, seen in last.items():
            for yy, v in T[s][key].items():
                if yy in seen and seen[yy] != v:
                    changed.setdefault((s, key), {})[yy] = (seen[yy], v)
                seen[yy] = v
    assert changed == CHANGED, changed

    # ── each year's tests on its own Q4 release ──
    CAT = {y: highlight(D[s], r"Catastrophe losses( \(\d\))?") for s, y in (("AL106", 2021), ("AL111", 2022), ("AL117", 2023), ("AL125", 2024), ("AL132", 2025))}
    assert CAT == {2021: 3339, 2022: 3112, 2023: 5636, 2024: 4964, 2025: 4959}, CAT

    def adj(sid, lab):
        """A line of a release's reconciliation for the twelve months: the year and the year before, in $ millions, then per share."""
        f = D[sid]
        i = f.index(r"^Twelve months ended December 31,$", f.index("reconcile net income"))
        return cells(f, lab, i, i + 24, 4)[1]
    a21, a22, a23, a25 = adj("AL106", r"\(Income\) loss from discontinued operations"), adj("AL111", r"Adjusted net income \(loss\) \*"), adj("AL117", r"Adjusted net income \(loss\) \*"), adj("AL132", "Gain on disposition")
    assert a21[0] == 3612 and (a22[0], a22[2]) == (-262, -0.97) and (a23[0], a23[1]) == (251, -239) and a23[2:] == [0.95, -0.88] and a25[0] == -1616, (a21, a22, a23, a25)
    n23, g23 = adj("AL117", r"Non-recurring costs")[0], adj("AL117", r"Net \(gains\) losses on investments and derivatives")[0]
    d23 = num(D["AL117"].quote("(Gain) loss on disposition | (4) | (89) | (3) | (0.01) | (0.33)").split("|")[1])     # -4, no footnote mark; the (3) is one
    r23 = cells(D["AL117"], "Restructuring and related charges", D["AL117"].index("CONSOLIDATED STATEMENTS OF OPERATIONS"), None, 4)[1][2]
    assert (n23, g23, d23, r23) == (90, 300, -4, 169)
    # the AAPL test for FY2021: the listed loss exceeds the year's income; FY2023 stays a loss without its listed one-offs and even without its restructuring charges
    assert T["AL107"]["com"][2021] == 1485 < 3593 and T["AL107"]["total"][2021] < T["AL107"]["eps"][2021] / 2
    assert T["AL118"]["com"][2023] + 0.79 * (n23 + d23 + r23) < 0
    assert 1616 < T["AL133"]["com"][2025] - 1616, "a benefit larger than the year's income without it"
    note21 = "FY2021 is from continuing operations: the total of $4.96 holds a loss of $3,593M on the discontinued life and annuity businesses, more than the year's $1,485M of net income"
    note22 = ("a loss of $(5.22) a share, $1,416M; the company's adjusted net loss, which leaves out investment losses, is $(0.97) a share, so no figure replaces the loss",
              "a loss of $(5.14) a share, $1,394M, as restated; the company's adjusted net loss, which leaves out investment losses, is $(0.88) a share, so no figure replaces the loss")
    note23 = ("a loss of $(1.20) a share, $316M; the company's adjusted net income of $0.95 a share leaves out net losses on investments and derivatives ($300M before tax), pension remeasurement and the amortization of purchased "
              "intangibles, which recur, not one-offs alone, and the $90M of non-recurring costs it lists are far below the loss, so no figure replaces it")
    note24 = f"FY2024 is kept although its catastrophe losses of ${CAT[2024]:,.0f}M before tax exceed its ${T['AL126']['com'][2024]:,.0f}M of net income: they recur"
    note25 = f"FY2025 is kept at GAAP: the gain on disposition its Q4 2025 release lists ($1,616M before tax, two benefits businesses) is a small part of its ${T['AL133']['com'][2025]:,.0f}M of net income"
    s20 = v20["normalization"]
    old_cat = {int(y): t for y, t in re.findall(r"FY(\d{4}) (\(\$[\d,]+M against \$[\d,]+M\))", s20)}
    assert sorted(old_cat) == [2011, 2012, 2016, 2018]
    note13, note17 = (re.search(rf"FY{y} is kept at GAAP: .*?of net income(?: as first reported)?(?=;|$)", s20).group(0) for y in (2013, 2017))
    assert note13.endswith("less than its $2,263M of net income") and note17.endswith("as first reported")

    def excluded(y):
        return {**({"2022": note22[y >= 2023]} if y >= 2022 else {}), **({"2023": note23} if y >= 2023 else {})}

    def normalization(sid, y):
        first = y - 9
        kept = [f"FY{yy} {t}" for yy, t in old_cat.items() if yy >= first]
        t = ("GAAP diluted EPS, from continuing operations where the filing splits it, each year from the latest filing that reports it; the company's adjusted net income per share also removes net gains and losses on investments, which recur, "
             "so it is not used (display only). Catastrophe losses recur in every year, so " + ", ".join(kept) + " are kept although those losses, before tax, exceed the year's net income")
        t += "; the 8-K of 2019-05-16 restates 2014 to 2018 for the pension accounting change of January 1, 2019, under which remeasurement gains and losses go straight through earnings" + (", and the years before 2014 stay as reported" if first < 2014 else "")
        t += "; the FY2021 10-K puts 2019 and 2020 on continuing operations, without the life and annuity businesses sold in 2021, and the years before 2019 stay as reported, with them"
        if y >= 2023:
            t += "; the FY2023 10-K restates 2021 and 2022 for the guidance on long-duration insurance contracts adopted on January 1, 2023"
        t += (f"; {note13}" if first <= 2013 else "") + f"; {note17}; {note21}" + (" as first reported" if y >= 2023 else "")
        t += (f"; {note24}" if y >= 2024 else "") + (f"; {note25}" if y >= 2025 else "")
        return t + "".join(f"; FY{yy} is out: {x}" for yy, x in excluded(y).items())

    def groups(sid, y):
        """Total revenues by segment (the segment note), the service segment without the intersegment revenues that the note eliminates."""
        f = D[sid]
        s0 = f.index(r"^Reportable segments revenue information")
        if y < 2025:
            rows = [f.row(lab, 3, s0, s0 + 60) for lab in ("Total Property-Liability", "Total Protection Services", "Total Allstate Health and Benefits", "Total Corporate and Other")]
            lab = [r[0].split(" | ")[0].replace("Total ", "") for r in rows]
            vals = [r[1][:2] for r in rows]
        else:                                                            # the investment result of property-liability is a line of its own, and so is the rest ('All other')
            rows = [f.row(lab, 3, s0, s0 + 60) for lab in ("Total Allstate Protection", "Total Protection Services", "Total Allstate Health and Benefits", "Total Corporate",
                                                           "Allstate Protection and Run-off Property-Liability net investment income",
                                                           r"Allstate Protection and Run-off Property-Liability net gains \(losses\) on investments and derivatives", "All other")]
            lab = ["Allstate Protection", "Protection Services", "Allstate Health and Benefits", "Corporate", "Property-Liability investment income and net gains", "All other"]
            vals = [r[1][:2] for r in rows]
            vals[4:6] = [[p + q for p, q in zip(vals[4], vals[5])]]
        el = f.row(r"Intersegment eliminations", 3, s0, s0 + 60)
        for i, yy in ((0, y), (1, y - 1)):
            assert sum(v[i] for v in vals) + el[1][i] == T[sid]["rev"][yy], (sid, yy, "segment revenues")
        vals[1] = [p + q for p, q in zip(vals[1], el[1])]
        return {"groups": [[n, round(v[0] / 1000, 3), r1(pct(v[1], v[0]))] for n, v in zip(lab, vals)], "group_rows": [r[0] for r in rows] + [el[0]],
                "groups_basis": f"FY{y % 100:02d} total revenues by segment, {lab[1]} without intersegment revenues (FY{y % 100:02d} growth)"}

    def theme_reads(sid, y):
        f, doc = D[sid], f"FY{y} 10-K"
        cnt = lambda rx, fl=re.I: len(re.findall(rx, f.flat, fl))
        for rx in (r"\bstreaming|cord-cut", r"carbon|fossil|energy transition", r"electric (vehicle|car)", r"crypto|bitcoin|blockchain|digital currenc", r"amazon", r"ChatGPT|OpenAI|chatbot", r"GLP-1|obesity|semaglutide|weight.loss"):
            assert not cnt(rx), (sid, rx, "read it")
        assert (cnt(r"e-?commerce"), cnt(r"\bcloud"), cnt("greenhouse") > 0) == (int(sid in ECOM), 2, sid in GHG), (sid, "read it")
        assert (cnt(r"artificial intelligence|\bAI\b|large language") > 0) == (sid in AI), (sid, "artificial intelligence: read it")
        r = {"CLOUD": f"the {doc} names it as a tool the company buys: '{f.quote(CLOUD[sid])}' (Item 1A), which makes the company a user of technology, not a seller of what the theme displaces, so out of scope",
             "ECOMMERCE": (f"the {doc} names e-commerce only as a skill it recruits for ('{f.quote(ECOM[sid])}', Item 1A)" if sid in ECOM else f"the {doc} contains neither 'e-commerce' nor the name of an online retailer")
             + ", and the company runs no stores, malls or distribution of goods, so out of scope",
             "STREAMING": f"the {doc} contains neither 'streaming' nor 'cord-cutting', and the company owns no television network or pay-TV service, so out of scope",
             "ENERGY_TRANSITION": (f"the {doc} does not mention carbon or fossil fuels" + (f" and names greenhouse gas only in passages on disclosure ('{f.quote(GHG[sid])}', Item 1)" if sid in GHG else "")
                                   + f"; its climate sentence is about losses, '{f.quote(CLIMATE[sid]).rstrip('.')}' (Item 1A), and the company owns no oil, gas or coal reserves or refineries, so out of scope"),
             "EV": f"the {doc} does not mention electric vehicles; what it says of the car is '{f.quote(AUTO[sid]).rstrip('.')}' (Item 1A), and the company insures cars and makes neither engines nor parts nor sells fuel, so out of scope",
             "CRYPTO": f"the {doc} mentions neither crypto-assets nor blockchain, and the company is no payments network, bank, exchange or remittance firm, so out of scope"}
        r["GENAI"] = ((f"the {doc} does not mention artificial intelligence" if sid not in AI else f"the {doc} names artificial intelligence as a tool of the company's own work: '{f.quote(AI[sid])}' ({'Item 1' if y == 2025 else 'Item 1A'})")
                      + "; what it sells is cover against property and casualty risks, not software, services by the hour or information that such a model could replace, and its sentence on autonomous vehicles is a risk to the demand for auto insurance, "
                        "not a mobility service of its own, so out of scope")
        if y >= 2022:                                                    # in force on or after 2023-08-08
            r["GLP1"] = f"the {doc} mentions neither GLP-1 drugs nor obesity, and the company sells no food, beverages or medical devices, so out of scope"
        return r

    vs = []
    for sid, y in YEAR.items():
        have, t, f = names[:names.index(sid) + 1], T[sid], D[sid]
        years, lbl, doc = range(y - 9, y + 1), f"FY{y % 100:02d}", f"FY{y} 10-K"

        def pick(key, okey, osrc, scale=lambda x: x):                      # each year from the latest filing that reports it
            v, s_ = {}, {}
            for yy in years:
                s = next((s for s in reversed(have) if yy in T[s][key]), None)
                v[str(yy)], s_[str(yy)] = (scale(T[s][key][yy]), s) if s else (v20[okey][str(yy)], v20[osrc][str(yy)])
            return v, s_
        eps, es = pick("eps", "eps_normalized", "eps_sources")
        rev, rs = pick("rev", "revenue_usd_b", "revenue_sources", lambda x: round(x / 1000, 3))
        sh, ss = pick("shares", "diluted_shares_m", "shares_sources")
        x = excluded(y)
        assert [k for k, e in eps.items() if e <= 0] == list(x), (sid, eps)
        eps, es = ({k: e for k, e in z.items() if k not in x} for z in (eps, es))
        body = re.sub(r"\(cyclical and non-cyclical\)", "", " ".join(z for z in f.lines if not re.match(r"(Total )?(non-)?cyclical\b", z, re.I)))
        assert not re.search("cyclical", body), (sid, "cyclical: read it")
        why = f"'{f.quote(ACT[sid][0])}' ({doc}, {ACT[sid][1]}); '{f.quote(CYC)}' (Item 1A), and the 10-K nowhere calls the market cyclical, so DURABLE (label only)"
        cited = (["AL52"] if y - 9 <= 2013 else []) + ["AL75", "AL85", "AL106"] + [s for s, yy in (("AL111", 2022), ("AL117", 2023), ("AL125", 2024), ("AL132", 2025)) if y >= yy] + (["AL107"] if y > 2021 else []) + (["AL118"] if y > 2023 else [])
        v = {"published": pub(sid), "sources": [sid] + cited, "company": "The Allstate Corporation", "exchange": "NYSE", "business_line": LINE25 if y == 2025 else LINE, "insurer": "property and casualty insurer",
             "fy_label": lbl, "eps_normalized": eps, "eps_sources": es, "eps_excluded": x, "normalization": normalization(sid, y),
             "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income from operations before income tax {mm(t['pre'][y])} / total revenues ${t['rev'][y]:,.0f}M ({doc})",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_prem_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax {mm(t['tax'][y])} on pre-tax {mm(t['pre'][y])}",
             "fiscal_year": "years ended December 31", "kind": "DURABLE", "why": why, **groups(sid, y), "rows": ROWS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        v["theme_reads"] = theme_reads(sid, y)
        vs.append(v)

    # ── the prints ──
    prints, agree = [], 0
    before = old["prints"][-1]["raw"]["revenue_m"]
    assert old["prints"][-1]["quarter"] == "Q3 2021"
    for sid, y, q, tenq, nxt in RELEASES:
        f = D[sid]
        st = statement(f, 2)
        top = next(i for i in range(len(f.lines)) if re.match(r"(?i)(condensed )?CONSOLIDATED STATEMENTS OF OPERATIONS", f.lines[i]))
        prem = [p + s for p, s in zip(st["pl"][1], st["la"][1])]
        cr = f.row(r"Recorded(?: combined ratio)?", 2, 0, 60, 2)
        bv = f.row(r"Book value per common share", 2, 0, 60, 2)
        o1 = f.index(r"^Adjusted net income( \(loss\))?\*[^|]*\|")
        op = cells(f, r"per diluted common share\*?", o1, o1 + 2)
        assert f.lines[o1 + 1].startswith("per diluted common share*"), sid
        cat = cells(f, r"Catastrophe losses", 0, 60)
        assert st["total"][1] == cells(f, r"per diluted common share", 0, o1)[1], (sid, "the release's two EPS rows")
        assert st["com"][1] == f.row(_NI + r" applicable to common shareholders", 2, 0, o1, 2)[1], sid
        k = f.index(r"^Combined ratio \|", top)
        ce, re_ = (f.row(lab, 2, k, k + 5, 2) for lab in ("Effect of catastrophe losses", r"Effect of (?:prior year non-catastrophe reserve reestimates|non-catastrophe prior year reserve reestimates|prior year reserve reestimates, excluding catastrophes)"))
        und = f.row(r"Underlying combined ratio", 2, k, k + 6, 2)
        if (y, q) in ((2022, 1), (2022, 2), (2022, 3)):                  # these releases print premiums earned only: the same filing's investor supplement, equal to the 10-Q
            sup = Doc(a.filings, SRC[sid][0], "eightk", "EX-99.2")
            t_ = next(x for x in sup.lines if "Premiums written" in x and re.match(r"[A-Z][a-z]+\.? 3\d, 2022 ", x))
            s_ = re.match(r"(?:[A-Z][a-z]+\.? 3\d, 20\d\d )+(?:[\d,]+\$ ){5}", t_).group(0).strip()
            n_ = [num(x) for x in re.findall(r"([\d,]+)\$", s_)]
            pw = (sup.quote(s_), [n_[0], n_[4]])
            assert pw[1] == Doc(a.filings, tenq, "tenq", "10-Q").row("Premiums written", 2, take=2)[1], (sid, pw)
        else:
            pw = f.row(r"Premiums written", 2, 30, top, 2)
        c2 = f.row(r"Combined ratio", 2, top, None, 2)
        assert c2[1] == cr[1], (sid, c2, cr, "the release's two combined ratio rows")
        ce, re_ = ((r[0], [-x + 0.0 for x in r[1]]) for r in (ce, re_))    # the reconciliation takes them out, so the sign turns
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
        pt = lambda z: f"{z:+.1f}"
        e, s, tot = st["eps"][1], st["shares"][1], st["total"][1]
        both = e != tot
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SRC[sid][4], "raw": raw, **d,
             "bvps_now": bv[1][0], "eps_q": e[0], "eps_q_prior": e[1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": s[0], "next_print": nxt,
             "sales_note": f"total revenues {mm(raw['revenue_m'])} vs {mm(raw['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%), net gains (losses) on investments and derivatives of {mm(cg[1][0])} vs {mm(cg[1][1])} in" + (", continuing operations" if both else ""),
             "prem_note": (f"insurance premiums and contract charges {mm(prem[0])} ({d['prem_pct']:+.1f}%), of which property and casualty premiums earned {mm(st['pl'][1][0])} vs {mm(st['pl'][1][1])} and accident and health premiums and contract charges {mm(st['la'][1][0])} vs {mm(st['la'][1][1])}; "
                           f"property-liability premiums written {mm(raw['pw_m'])} ({d['pw_pct']:+.1f}%), net investment income {mm(raw['nii_m'])} ({d['nii_pct']:+.1f}%); Property-Liability combined ratio {cr[1][0]:.1f}% vs {cr[1][1]:.1f}%, of which "
                           f"catastrophes {pt(ce[1][0])} vs {pt(ce[1][1])} points ({mm(cat[1][0])} vs {mm(cat[1][1])} pre-tax) and prior year non-catastrophe reserve reestimates {pt(re_[1][0])} vs {pt(re_[1][1])} points; underlying combined ratio {und[1][0]:.1f}% vs {und[1][1]:.1f}%"),
             "eps_note": (f"quarter EPS {us(e[0])} vs {us(e[1])} (diluted" + (f", continuing operations; {us(tot[0])} vs {us(tot[1])} with the discontinued life and annuity businesses)" if both else ")")
                          + f"; adjusted net income per diluted share {us(op[1][0])} vs {us(op[1][1])}, without net gains and losses on investments (display only)"),
             "shares_note": f"{s[0]:,.1f}M average diluted shares in the quarter vs {s[1]:,.1f}M a year earlier; book value per share {us(bv[1][0])} vs {us(bv[1][1])}",
             "rows": [z[0] for z in (st["pl"], st["la"], st["nii"], st["rev"], st["pre"], st["eps"], st["total"], st["shares"], cr, bv, op, pw, cat, ce, re_, und, cg)]}
        p["rows"] = list(dict.fromkeys(p["rows"]))
        if sid in NOTES:
            p["note"] = "; ".join(f"{b}'{f.quote(s_).rstrip('.')}'{e_}" for b, s_, e_ in NOTES[sid])
        if q == 4:
            y4 = statement(f, 4)                                         # the quarter's two columns, then the twelve months' two
            fr, fp, ft, fe, fs = (y4[k][1][2:] for k in ("rev", "pre", "tax", "eps", "shares"))
            fpre = [u + w for u, w in zip(y4["pl"][1][2:], y4["la"][1][2:])]
            fc = highlight(f, r"Recorded( combined ratio)?", 3)
            fo = highlight(f, r"per diluted common share\*( \(\d\))?", 3, o1)
            lab = f"FY{y % 100:02d}"
            pmn = f"{lab} income from operations before income tax {mm(fp[0])} / total revenues ${fr[0]:,.0f}M (Q4 {y} release)"
            loss = fe[0] <= 0
            xn = {2022: note22[0], 2023: note23}.get(y)
            assert loss == bool(xn)
            more = {2021: f"; {note21}", 2024: f"; {note24}", 2025: f"; {note25}"}.get(y, "")
            p["fy_actual"] = {"fy": y, "fy_label": lab, "eps_normalized": None if loss else fe[0], "revenue_usd_b": round(fr[0] / 1000, 3), "diluted_shares_m": fs[0],
                              "normalization_note": f"FY{y} is out: {xn} (Q4 {y} release)" if loss else f"{lab} ${fe[0]:.2f} diluted EPS from the Q4 {y} release (adjusted net income ${fo:.2f} a share, display only){more}",
                              "op_margin": round(fp[0] / fr[0] * 100, 2), "op_margin_note": pmn, "pretax_margin": round(fp[0] / fr[0] * 100, 2), "pretax_margin_note": pmn, "combined_ratio": fc,
                              "sales_growth": r1(pct(fr[1], fr[0])), "prem_growth": r1(pct(fpre[1], fpre[0])), "book_value_ps": bv[1][0], "tax_rate": round(ft[0] / fp[0], 4),
                              "tax_note": f"{lab} income tax {mm(ft[0])} on pre-tax {mm(fp[0])}"}
            if loss:
                p["fy_actual"]["excluded_note"] = f"{xn} (Q4 {y} release)"
            nx = next(w for w in vs if w["fy_label"] == lab)               # the 10-K that follows
            tk = next(k for k, yy in YEAR.items() if yy == y)
            got = (fe[0], round(fr[0] / 1000, 3), fs[0], fc, r1(pct(fpre[1], fpre[0])), bv[1][0], round(ft[0] / fp[0], 4), p["fy_actual"]["op_margin"], p["fy_actual"]["sales_growth"])
            assert got == (T[tk]["eps"][y], nx["revenue_usd_b"][str(y)], nx["diluted_shares_m"][str(y)], nx["prev_fy_combined_ratio"], nx["prev_fy_prem_growth"], nx["book_value_ps"], nx["tax_rate"],
                           nx["prev_fy_op_margin"], nx["prev_fy_sales_growth"]), (y, "release against 10-K", got)
        prints.append(p)
    allp = old["prints"] + prints
    for p in prints:                                                     # each year-ago column against the print of a year before
        o = next(w for w in allp if (w["fy"], w["q"]) == (p["fy"] - 1, p["q"]))
        for k in ("revenue_m", "prem_m", "nii_m", "pretax_m", "pw_m", "cr", "bvps"):
            kp = k.replace("_m", "_prior_m") if k.endswith("_m") else f"{k}_prior"
            if o["raw"][k] != p["raw"][kp]:
                print("year-ago column restated:", p["quarter"], k, o["raw"][k], "->", p["raw"][kp])

    dv = lambda sid, r, s, doc: {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ('{D[sid].quote(s)}' {doc})"}
    dividends = [dv("AL108", 0.85, "In February, we announced a quarterly dividend of $0.85, representing a 5% increase, that was paid on April 1st, 2022.", "Q1 2022 release"),
                 dv("AL114", 0.89, "On February 17, 2023, we declared a common shareholder dividend of $0.89 payable on April 3, 2023.", "Q1 2023 10-Q"),
                 dv("AL120", 0.92, "On February 23, 2024, we declared a common shareholder dividend of $0.92 payable on April 1, 2024.", "Q1 2024 10-Q"),
                 dv("AL128", 1.00, "We continue to proactively manage capital, as evidenced by our previously announced $1.5 billion share repurchase program and quarterly dividend increase to $1.00 per common share.", "Q1 2025 release"),
                 dv("AL132", 1.08, "the common dividend will increase to $1.08 per share to be paid in the second quarter", "Q4 2025 release")]
    capital = [{"published": pub(sid), "source": sid, "kind": kind, "text": f"'{D[sid].quote(s).rstrip('.')}' ({doc})"} for sid, kind, doc, s in CAPITAL]
    for k, new in (("history_vintages", vs), ("prints", prints), ("dividends", dividends), ("capital", capital)):
        out[k] = old[k] + new
        assert out[k][:len(old[k])] == old[k] and [x["published"] for x in out[k]] == sorted(x["published"] for x in out[k]), k
    out["_doc"] = old["_doc"].replace("gen_all_2014.py and gen_all_2018.py from", "gen_all_2014.py, gen_all_2018.py and gen_all_2022.py from")
    assert out["_doc"] != old["_doc"]
    assert all(out["sources"][s] == x for s, x in old["sources"].items()) and out["rule_t"] == old["rule_t"] and out["guides"] == old["guides"]
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chk = {os.path.join(os.path.dirname(f), glob.escape(os.path.basename(f))): list(dict.fromkeys(s)) for f, s in CHECK.items()}
    json.dump(chk, open(os.path.join(a.filings, "checklist_all_2022.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(SRC)} sources; {sum(map(len, chk.values()))} strings to verify; {agree} rows equal the 10-Qs'")


if __name__ == "__main__":
    main()
