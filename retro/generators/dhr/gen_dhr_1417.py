#!/usr/bin/env python3
"""
Extend retro/facts/DHR.json (Danaher Corporation, NYSE: DHR, CIK 313616) with 2014-2017: filings accepted 2013-12-20 to 2017-12-31,
asserting every earlier fact unchanged. Same discipline as gen_dhr.py and gen_dhr_1013.py: every figure is typed once beside the row
(or plain-text snippet) that holds it and the script asserts the row is in its filing (whitespace collapsed); every rate, margin and
change is computed here; every quotation is written to the verbatim checklist. Nothing accepted after 2017-12-31 is read.

    python3 retro/tools/edgar.py index 313616 <dir>
    python3 retro/tools/edgar.py fetch 313616 <dir> --from 2013-12-20 --to 2018-02-28 --forms 8-K 8-K/A 10-K 10-K/A
    python3 -I retro/generators/dhr/gen_dhr_1417.py --filings <dir> [--facts-in <2008-2013 sheet>]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dhr_1417.json

--facts-in is the 2008-2013 sheet gen_dhr_1013.py writes (default: retro/facts/DHR.json, which must then hold 2008-2013 only). What
the batch reads and decides is in retro/README.md, "DHR 2014-2017". Later batches append with their own generator (gen_dhr_1821.py and
on).
"""
import argparse
import copy
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "DHR.json")
A = "https://www.sec.gov/Archives/edgar/data/313616/"
START, CUT = "2014-01-01", "2017-12-31"

R = lambda acc, doc: f"eightk/{acc}/{doc}"
K = lambda acc, doc: f"tenk/{acc}/{doc}"
AC = "after the close), so dated the next trading day"
# id: (published, filed, title, accession, document, supports)
SRC = {
    "DH47": ("2014-01-14", "accepted 2014-01-14 09:00 ET (before the open)",
             "Danaher Corporation 8-K of 2014-01-14 (Item 2.02, exhibit 99.1: the chief executive to comment on the fourth quarter)",
             "0000313616-14-000014", R("0000313616-14-000014", "EX-99.1__dhr-2014114xex991.rows.txt"),
             "text only: Q4 2013 adjusted EPS and core growth anticipated approximately at the high end of guidance"),
    "DH48": ("2014-01-29", f"accepted 2014-01-28 18:50 ET ({AC}", "Danaher Corporation Q4 2013 earnings release (8-K, exhibit 99.1)",
             "0000313616-14-000017", R("0000313616-14-000017", "EX-99.1__dhr-2014128xex991.rows.txt"),
             "the Q4 2013 print and FY2013 actuals (FY2013 adjusted EPS $3.42); the FY2014 EPS and core revenue guides"),
    "DH49": ("2014-02-21", "accepted 2014-02-21 08:57 ET (before the open)", "Danaher Corporation FY2013 10-K", "0000313616-14-000023",
             K("0000313616-14-000023", "10-K__dhr-20131231x10xk.rows.txt"), "Item 6 (2009-2013), the statements, segments, risk factors"),
    "DH50": ("2014-04-17", f"accepted 2014-04-16 16:06 ET ({AC}", "Danaher Corporation Q1 2014 earnings release (8-K, exhibit 99.1)",
             "0000313616-14-000043", R("0000313616-14-000043", "EX-99.1__dhr-2014328xex991.rows.txt"), "the Q1 2014 print and FY2014 guide"),
    "DH51": ("2014-07-18", f"accepted 2014-07-17 17:50 ET ({AC}", "Danaher Corporation Q2 2014 earnings release (8-K, exhibit 99.1)",
             "0000313616-14-000084", R("0000313616-14-000084", "EX-99.1__dhr-2014627xex991.rows.txt"), "the Q2 2014 print and FY2014 guide"),
    "DH52": ("2014-10-15", f"accepted 2014-10-14 16:09 ET ({AC}",
             "Danaher Corporation 8-K of 2014-10-14 (Items 2.02 and 8.01, exhibit 99.1: the NetScout combination and the third quarter)",
             "0001193125-14-371108", R("0001193125-14-371108", "EX-99.1__d804048dex991.rows.txt"),
             "text only: the Communications business combination with NetScout (pending); Q3 2014 adjusted EPS and core growth estimates"),
    "DH53": ("2014-10-17", f"accepted 2014-10-16 18:16 ET ({AC}", "Danaher Corporation Q3 2014 earnings release (8-K, exhibit 99.1)",
             "0000313616-14-000105", R("0000313616-14-000105", "EX-99.1__dhr-2014926xex991.rows.txt"), "the Q3 2014 print"),
    "DH54": ("2015-01-13", "accepted 2015-01-13 12:05 ET (during the session)",
             "Danaher Corporation 8-K of 2015-01-13 (Item 2.02, exhibit 99.1: J.P. Morgan Healthcare Conference presentation)",
             "0001193125-15-009053", R("0001193125-15-009053", "EX-99.1__d851076dex991.rows.txt"),
             "text only: the 2015 adjusted EPS range and core growth words (a year not yet current)"),
    "DH55": ("2015-01-27", "accepted 2015-01-27 06:06 ET (before the open)", "Danaher Corporation Q4 2014 earnings release (8-K, exhibit 99.1)",
             "0000313616-15-000026", R("0000313616-15-000026", "EX-99.1__dhr-2015127xex991.rows.txt"),
             "the Q4 2014 print and FY2014 actuals (FY2014 adjusted EPS $3.68); the FY2015 EPS forecast table and core revenue guide"),
    "DH56": ("2015-02-26", f"accepted 2015-02-25 18:01 ET ({AC}", "Danaher Corporation FY2014 10-K", "0000313616-15-000038",
             K("0000313616-15-000038", "10-K__dhr-20141231x10xk.rows.txt"), "Item 6 (2010-2014), the statements, segments, risk factors"),
    "DH57": ("2015-04-24", f"accepted 2015-04-23 18:24 ET ({AC}", "Danaher Corporation Q1 2015 earnings release (8-K, exhibit 99.1)",
             "0000313616-15-000054", R("0000313616-15-000054", "EX-99.1__dhr-201543xex991.rows.txt"), "the Q1 2015 print and FY2015 guide"),
    "DH58": ("2015-05-14", f"accepted 2015-05-13 16:12 ET ({AC}",
             "Danaher Corporation 8-K of 2015-05-13 (Items 1.01 and 8.01: the Pall merger agreement and the intended separation)",
             "0001193125-15-185890", R("0001193125-15-185890", "8-K__d925751d8k.rows.txt"),
             "text only: the pending Pall acquisition and the intention to separate into two public companies"),
    "DH59": ("2015-07-24", f"accepted 2015-07-23 18:39 ET ({AC}", "Danaher Corporation Q2 2015 earnings release (8-K, exhibit 99.1)",
             "0000313616-15-000082", R("0000313616-15-000082", "EX-99.1__dhr-201573xex991.rows.txt"),
             "the Q2 2015 print and FY2015 guide (the Communications business as a discontinued operation)"),
    "DH60": ("2015-08-31", "accepted 2015-08-31 09:25 ET (before the open)",
             "Danaher Corporation 8-K of 2015-08-31 (Items 2.01, 3.01, 8.01: the Pall acquisition completed)", "0001193125-15-307569",
             R("0001193125-15-307569", "8-K__d53694d8k.rows.txt"), "text only: Pall in the figures from its completion"),
    "DH61": ("2015-10-23", f"accepted 2015-10-22 17:55 ET ({AC}", "Danaher Corporation Q3 2015 earnings release (8-K, exhibit 99.1)",
             "0000313616-15-000099", R("0000313616-15-000099", "EX-99.1__dhr-2015102xex991.rows.txt"),
             "the Q3 2015 print (continuing operations, the Communications business discontinued)"),
    "DH62": ("2015-11-25", f"accepted 2015-11-24 18:15 ET ({AC}",
             "Danaher Corporation 8-K updating the FY2014 10-K's Items 6, 7 and 8 for the Communications business (discontinued)",
             "0000313616-15-000110", R("0000313616-15-000110", "EX-99.1__dhr-20141231x8xkxexx991.rows.txt"),
             "the recast vintage: 2010-2014 from continuing operations (selected data, statements, segments)"),
    "DH63": ("2016-01-12", "accepted 2016-01-12 07:06 ET (before the open)",
             "Danaher Corporation 8-K of 2016-01-12 (Item 2.02, exhibits 99.1 and 99.2: the chief executive to comment on the fourth quarter)",
             "0001193125-16-427271", R("0001193125-16-427271", "EX-99.1__d115160dex991.rows.txt"),
             "text only: Q4 2015 adjusted EPS approximately at the midpoint of guidance"),
    "DH64": ("2016-01-27", f"accepted 2016-01-26 18:10 ET ({AC}", "Danaher Corporation Q4 2015 earnings release (8-K, exhibit 99.1)",
             "0000313616-16-000132", R("0000313616-16-000132", "EX-99.1__dhr-2016126xex991.rows.txt"),
             "the Q4 2015 print and FY2015 actuals; the FY2016 EPS forecast table"),
    "DH65": ("2016-02-25", f"accepted 2016-02-24 18:11 ET ({AC}", "Danaher Corporation FY2015 10-K", "0000313616-16-000145",
             K("0000313616-16-000145", "10-K__dhr-20151231x10xk.rows.txt"), "Item 6 (2011-2015), the statements, segments, risk factors"),
    "DH66": ("2016-04-22", f"accepted 2016-04-21 17:58 ET ({AC}", "Danaher Corporation Q1 2016 earnings release (8-K, exhibit 99.1)",
             "0000313616-16-000162", R("0000313616-16-000162", "EX-99.1__dhr-2016421xex991.rows.txt"), "the Q1 2016 print and FY2016 guide"),
    "DH67": ("2016-06-02", f"accepted 2016-06-01 16:16 ET ({AC}",
             "Danaher Corporation 8-K of 2016-06-01 (Items 5.02 and 8.01: the Fortive distribution's record date, distribution date and ratio)",
             "0001193125-16-609932", R("0001193125-16-609932", "8-K__d16636d8k.rows.txt"),
             "the Fortive distribution: one Fortive share for every two Danaher shares, distribution date July 2, 2016"),
    "DH68": ("2016-07-11", "accepted 2016-07-08 19:10 ET (after the close), so dated the next trading day",
             "Danaher Corporation 8-K of 2016-07-08 (Items 1.01, 2.01, 7.01, 8.01, 9.01: the Fortive separation completed)",
             "0001193125-16-643649", R("0001193125-16-643649", "8-K__d205135d8k.rows.txt"),
             "the Fortive distribution completed (the pro forma statements, exhibit 99.2, unused)"),
    "DH69": ("2016-07-25", "accepted 2016-07-25 06:14 ET (before the open)", "Danaher Corporation Q2 2016 earnings release (8-K, exhibit 99.1)",
             "0000313616-16-000208", R("0000313616-16-000208", "EX-99.1__dhr-2016725xex991.rows.txt"),
             "the Q2 2016 print (Fortive included) and the FY2016 guide (Fortive as a discontinued operation)"),
    "DH70": ("2016-10-21", f"accepted 2016-10-20 18:04 ET ({AC}", "Danaher Corporation Q3 2016 earnings release (8-K, exhibit 99.1)",
             "0000313616-16-000221", R("0000313616-16-000221", "EX-99.1__dhr-20161020xex991.rows.txt"),
             "the Q3 2016 print (continuing operations, Fortive discontinued) and FY2016 guide"),
    "DH71": ("2017-01-10", "accepted 2017-01-10 08:00 ET (before the open)",
             "Danaher Corporation 8-K of 2017-01-10 (Item 2.02, exhibit 99.1: J.P. Morgan Healthcare Conference slides)",
             "0001193125-17-006335", R("0001193125-17-006335", "8-K__d328490d8k.rows.txt"),
             "text only: 2016 estimates (free cash flow, net earnings to $0.1 billion, ~$17B revenue)"),
    "DH72": ("2017-02-01", f"accepted 2017-01-31 18:17 ET ({AC}", "Danaher Corporation Q4 2016 earnings release (8-K, exhibit 99.1)",
             "0000313616-17-000023", R("0000313616-17-000023", "EX-99.1__dhr-2017131xex991.rows.txt"),
             "the Q4 2016 print and FY2016 actuals; FY2015 from continuing operations without Fortive; the FY2017 EPS forecast table"),
    "DH73": ("2017-02-23", f"accepted 2017-02-22 18:11 ET ({AC}", "Danaher Corporation FY2016 10-K", "0000313616-17-000066",
             K("0000313616-17-000066", "10-K__dhr-20161231x10xk.rows.txt"),
             "Item 6 (2012-2016 from continuing operations, Fortive discontinued), the statements, segments, risk factors"),
    "DH74": ("2017-04-21", f"accepted 2017-04-20 17:55 ET ({AC}", "Danaher Corporation Q1 2017 earnings release (8-K, exhibit 99.1)",
             "0000313616-17-000125", R("0000313616-17-000125", "EX-99.1__dhr-2017420xex991.rows.txt"), "the Q1 2017 print and FY2017 guide"),
    "DH75": ("2017-06-19", "accepted 2017-06-19 10:21 ET (during the session)",
             "Danaher Corporation 8-K of 2017-06-19 (Item 8.01: the FY2016 statements revised for the finance subsidiaries' guarantees)",
             "0000313616-17-000201", R("0000313616-17-000201", "EX-99.1__dhr-201706198kex991.rows.txt"),
             "no vintage: the statements are 'otherwise unchanged' (asserted on the rows the models read)"),
    "DH76": ("2017-07-21", f"accepted 2017-07-20 18:34 ET ({AC}", "Danaher Corporation Q2 2017 earnings release (8-K, exhibit 99.1)",
             "0000313616-17-000205", R("0000313616-17-000205", "EX-99.1__dhr-2017720xex991.rows.txt"), "the Q2 2017 print and FY2017 guide"),
    "DH77": ("2017-10-20", f"accepted 2017-10-19 18:27 ET ({AC}", "Danaher Corporation Q3 2017 earnings release (8-K, exhibit 99.1)",
             "0000313616-17-000220", R("0000313616-17-000220", "EX-99.1__dhr-20171019xex991.rows.txt"), "the Q3 2017 print and FY2017 guide"),
}

CHECK = []
_TEXT = {}
D = None


def text(sid):
    p = os.path.join(D, SRC[sid][4])
    if p not in _TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TEXT[p] = re.sub(r"\s+", " ", fh.read().replace("&nbsp;", " "))
    return _TEXT[p]


def need(sid, snippet):
    """Assert a row or snippet is in the filing (whitespace collapsed) and record it for verbatim.py."""
    s = re.sub(r"\s+", " ", snippet)
    assert s in text(sid), (sid, snippet)
    CHECK.append({"source": sid, "file": SRC[sid][4], "text": snippet})
    return snippet


def find(sid, pattern):
    """The first sentence in the filing that matches a regular expression, recorded like need()."""
    m = re.search(pattern, text(sid))
    assert m, (sid, pattern)
    return need(sid, m.group(0))


def pct(a, b, n=1):
    return round((a / b - 1) * 100 + 0.0, n)


def margin(x, s):
    return round(x / s * 100, 2)


def main():
    global D
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in")
    ap.add_argument("--out")
    a = ap.parse_args()
    D = a.filings
    old = json.load(open(a.facts_in or OUT, encoding="utf-8"))
    assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
    f = copy.deepcopy(old)
    sources = {k: {"published": v[0], "filed": v[1], "title": v[2], "url": A + v[3].replace("-", "") + "/" + v[3] + ".txt",
                   "supports": v[5]} for k, v in SRC.items()}

    # ── annual EPS, sales, operating profit (each 10-K's Item 6; the recast 8-K's Item 6) ──
    need("DH49", "Sales | 19,118.0 | 18,260.4 | 16,090.5 | 12,550.0 | 10,516.7")
    need("DH49", "Operating profit | 3,274.9 | 3,165.1 | 2,617.2 | 2,049.6 | 1,439.7")
    need("DH49", "Diluted | 3.80 | (a) | 3.23 | 2.77 | 2.53 | (d) | 1.63")
    need("DH49", "Dividends declared per share | 0.10 | 0.10 | 0.09 | 0.08 | 0.06")
    need("DH56", "Sales | 19,913.8 | 19,118.0 | 18,260.4 | 16,090.5 | 12,550.0")
    need("DH56", "Operating profit | 3,431.3 | 3,274.9 | 3,165.1 | 2,617.2 | 2,049.6")
    need("DH56", "Diluted | 3.63 | (a) | 3.80 | (b) | 3.23 | 2.77 | 2.53 | (e)")
    need("DH56", "Dividends declared per share | 0.40 | (f) | 0.10 | 0.10 | 0.09 | 0.08")
    need("DH62", "Sales | 19,154.0 | 18,283.1 | 17,474.8 | 15,418.8 | 12,061.6")
    need("DH62", "Operating profit | 3,346.6 | 3,120.5 | 2,979.6 | 2,479.4 | 1,986.7")
    need("DH62", "Diluted | 3.56 | (a) | 3.65 | (b) | 3.07 | 2.58 | 2.47 | (e)")
    need("DH62", "Dividends declared per share | 0.40 | (f) | 0.10 | 0.10 | 0.09 | 0.08")
    recast_q = need("DH62", "The accounting requirements for reporting the disposition of the communications business as a discontinued "
                            "operation were met when the separation and merger were completed.")
    need("DH65", "Sales | 20,563.1 | 19,154.0 | 18,283.1 | 17,474.8 | 15,418.8")
    need("DH65", "Operating profit | 3,469.1 | 3,346.6 | 3,120.5 | 2,979.6 | 2,479.4")
    need("DH65", "Diluted | 3.67 | (b) | 3.56 | (c) | 3.65 | (d) | 3.07 | 2.58")
    need("DH65", "Dividends declared per share | 0.54 | (g) | 0.40 | (h) | 0.10 | 0.10 | 0.09")
    need("DH73", "Sales | 16,882.4 | 14,433.7 | 12,866.9 | 12,360.9 | 11,720.8")
    need("DH73", "Operating profit | 2,750.9 | 2,162.2 | 2,045.0 | 1,929.9 | 1,812.9")
    need("DH73", "Diluted | 3.08 | (a)(b) | 2.47 | (d) | 2.29 | (f) | 2.46 | (g) | 1.98")
    need("DH73", "Dividends declared per share | 0.57 | (i) | 0.54 | (j) | 0.40 | (k) | 0.10 | 0.10")
    div16 = need("DH73", "The Company increased its quarterly dividend rate in 2016 to $0.16 per share and subsequently reduced its quarterly "
                         "dividend rate to $0.125 per share as a result of the Separation of Fortive in the third quarter of 2016.")
    # the 8-K of 2017-06-19: the FY2016 statements 'otherwise unchanged' (asserted on every row the models read): no vintage
    for row in ("Sales | 16,882.4 | 14,433.7 | 12,866.9", "Earnings from continuing operations before income taxes | 2,611.3 | 2,039.4 | 2,086.2",
                "Diluted | 3.08 | 2.47 | 2.29", "Diluted | 699.8 | 708.5 | 716.1"):
        need("DH75", row)
        need("DH73", row)
    unchanged17 = ("its Item 8.01 says the statements were revised solely to acknowledge the Company's guarantees of its finance subsidiaries' "
                   "debt and are otherwise unchanged")

    # adjusted EPS as each release reconciles the year (the ACN rule while every item is a one-off; from the 2015 guidance the adjusted
    # figures also remove the amortization of acquisition-related intangible assets, which recurs, so GAAP stands)
    adj13 = need("DH48", "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 0.96 | 3.42")
    items13 = [need("DH48", x) for x in (
        "Gain on the sale of investment in Apex Tool Group LLC in the first quarter of 2013 ($230 million pre-tax, $144 million after-tax) | — | (0.20)",
        "Retroactive reinstatement of certain federal tax provisions contained in the American Tax Relief Act of 2012 and other discrete tax items | — | (0.03)",
        "Gain on sale of shares in Align Technologies, Inc. ($202 million pre-tax, $125 million after-tax) | (0.18) | (0.18)",
        "Impairment of intangible assets associated with a technology investment in the Communications platform ($31 million pre-tax, $19 million after-tax) | 0.03 | 0.03")]
    adj14 = need("DH55", "Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 1.04 | 0.96 | 8.3% | 3.68 | 3.42 | 7.6%")
    items14 = [need("DH55", x) for x in (
        "Impact of discrete tax items in 2014 and 2013 and lower than expected effective tax rate (due primarily to year-end 2014 tax law changes) in the three months and year ended December 31, 2014 | 0.09 | — | 0.08 | (0.03)",
        "Restructuring charges in excess of amounts originally budgeted and publicly communicated in December 2013 for the three months and year ended December 31, 2014 ($94 million pre-tax and $72 million after-tax) | 0.10 | — | 0.10 | —",
        "Gain on sale of electric vehicle systems product line in the year ended December 31, 2014 ($34 million pre-tax, $26 million after-tax) | — | — | (0.04) | —")]
    need("DH55", "Diluted Net Earnings Per Share (GAAP) | 0.92 | 1.11 | 3.63 | 3.80")
    amort15 = need("DH55", "Amortization of acquisition-related intangible assets in the three months ending April 3, 2015 ($111 million pre-tax, $85 million "
                           "after-tax) and the year ending December 31, 2015 ($441 million pre-tax, $337 million after-tax) | 0.12 | 0.12 | 0.47 | 0.47")
    need("DH64", "Diluted Net Earnings Per Share From Continuing Operations (GAAP) | 1.06 | 0.91 | 3.67 | 3.56")
    adj15 = need("DH64", "Adjusted Diluted Net Earnings Per Share From Continuing Operations (Non-GAAP) | 1.27 | 1.12 | 4.30 | 3.97")
    need("DH72", "Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 1.07 | 0.75 | 3.08 | 2.47")
    adj16 = need("DH72", "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 1.05 | 0.91 | 3.61 | 2.98")
    lim = need("DH48", "The items described above have been excluded from this measure because items of this nature and/or size occur with "
                       "inconsistent frequency, occur for reasons that may be unrelated to Danaher’s commercial performance during the period "
                       "and/or we believe are not indicative of Danaher’s ongoing operating costs or gains in a given period")

    # ── statements: pre-tax income, income taxes, operating cash flow, capital spending, diluted shares ──
    st = {
        "DH49": ["Earnings from continuing operations before income taxes | 3,566.0 | 3,010.8 | 2,447.8", "Income taxes | (871.0) | (711.5) | (512.5)",
                 "Total operating cash provided by continuing operations | 3,585.3 | 3,502.1 | 2,732.1",
                 "Payments for additions to property, plant and equipment | (551.5) | (458.3) | (334.5)", "Diluted | 711.0 | 713.1 | 701.2"],
        "DH56": ["Earnings from continuing operations before income taxes | 3,481.8 | 3,566.0 | 3,010.8", "Income taxes | (883.4) | (871.0) | (711.5)",
                 "Total operating cash provided by continuing operations | 3,758.4 | 3,585.3 | 3,502.1",
                 "Payments for additions to property, plant and equipment | (597.5) | (551.5) | (458.3)", "Diluted | 716.1 | 711.0 | 713.1"],
        "DH62": ["Earnings from continuing operations before income taxes | 3,400.7 | 3,416.3 | 2,830.1", "Income taxes | (857.6) | (825.7) | (648.8)",
                 "Total operating cash provided by continuing operations | 3,618.0 | 3,467.4 | 3,306.4",
                 "Payments for additions to property, plant and equipment | (580.6) | (538.1) | (445.8)", "Diluted | 716.1 | 711.0 | 713.1"],
        "DH65": ["Earnings from continuing operations before income taxes | 3,324.0 | 3,400.7 | 3,416.3", "Income taxes | (725.3) | (857.6) | (825.7)",
                 "Total operating cash provided by continuing operations | 3,828.0 | 3,618.0 | 3,467.4",
                 "Payments for additions to property, plant and equipment | (633.0) | (580.6) | (538.1)", "Diluted | 708.5 | 716.1 | 711.0"],
        "DH73": ["Earnings from continuing operations before income taxes | 2,611.3 | 2,039.4 | 2,086.2", "Income taxes | (457.9) | (292.7) | (447.5)",
                 "Total operating cash provided by continuing operations | 3,087.5 | 2,832.2 | 2,671.2",
                 "Payments for additions to property, plant and equipment | (589.6) | (512.9) | (465.4)", "Diluted | 699.8 | 708.5 | 716.1"]}
    for sid, rows in st.items():
        for r in rows:
            need(sid, r)

    # segments ($ millions), current year and prior year
    seg13 = [("Life Sciences & Diagnostics", need("DH49", "Life Sciences & Diagnostics | 6,856.4 | 6,485.1 | 4,627.4"), 6856.4, 6485.1),
             ("Test & Measurement", need("DH49", "Test & Measurement | 3,417.3 | 3,381.0 | 3,390.9"), 3417.3, 3381.0),
             ("Industrial Technologies", need("DH49", "Industrial Technologies | 3,432.5 | 3,307.9 | 3,121.4"), 3432.5, 3307.9),
             ("Environmental", need("DH49", "Environmental | 3,316.9 | 3,063.5 | 2,939.6"), 3316.9, 3063.5),
             ("Dental", need("DH49", "Dental | 2,094.9 | 2,022.9 | 2,011.2"), 2094.9, 2022.9)]
    seg14 = [("Life Sciences & Diagnostics", need("DH56", "Life Sciences & Diagnostics | 7,185.7 | 6,856.4 | 6,485.1"), 7185.7, 6856.4),
             ("Environmental", need("DH56", "Environmental | 3,547.3 | 3,316.9 | 3,063.5"), 3547.3, 3316.9),
             ("Industrial Technologies", need("DH56", "Industrial Technologies | 3,525.8 | 3,432.5 | 3,307.9"), 3525.8, 3432.5),
             ("Test & Measurement", need("DH56", "Test & Measurement | 3,461.9 | 3,417.3 | 3,381.0"), 3461.9, 3417.3),
             ("Dental", need("DH56", "Dental | 2,193.1 | 2,094.9 | 2,022.9"), 2193.1, 2094.9)]
    seg14r = [("Life Sciences & Diagnostics", need("DH62", "Life Sciences & Diagnostics | 7,185.7 | 6,856.4 | 6,485.1"), 7185.7, 6856.4),
              ("Environmental", need("DH62", "Environmental | 3,547.3 | 3,316.9 | 3,063.5"), 3547.3, 3316.9),
              ("Industrial Technologies", need("DH62", "Industrial Technologies | 3,525.8 | 3,432.5 | 3,307.9"), 3525.8, 3432.5),
              ("Test & Measurement", need("DH62", "Test & Measurement | 2,702.1 | 2,582.4 | 2,595.4"), 2702.1, 2582.4),
              ("Dental", need("DH62", "Dental | 2,193.1 | 2,094.9 | 2,022.9"), 2193.1, 2094.9)]
    seg15 = [("Life Sciences & Diagnostics", need("DH65", "Life Sciences & Diagnostics | 8,213.1 | 7,185.7 | 6,856.4"), 8213.1, 7185.7),
             ("Environmental", need("DH65", "Environmental | 3,635.4 | 3,547.3 | 3,316.9"), 3635.4, 3547.3),
             ("Industrial Technologies", need("DH65", "Industrial Technologies | 3,323.0 | 3,525.8 | 3,432.5"), 3323.0, 3525.8),
             ("Dental", need("DH65", "Dental | 2,736.8 | 2,193.1 | 2,094.9"), 2736.8, 2193.1),
             ("Test & Measurement", need("DH65", "Test & Measurement | 2,654.8 | 2,702.1 | 2,582.4"), 2654.8, 2702.1)]
    seg16 = [("Life Sciences", need("DH73", "Life Sciences | 5,365.9 | 3,314.6 | 2,511.5"), 5365.9, 3314.6),
             ("Diagnostics", need("DH73", "Diagnostics | 5,038.3 | 4,832.5 | 4,618.8"), 5038.3, 4832.5),
             ("Environmental & Applied Solutions", need("DH73", "Environmental & Applied Solutions | 3,692.8 | 3,549.8 | 3,543.5"), 3692.8, 3549.8),
             ("Dental", need("DH73", "Dental | 2,785.4 | 2,736.8 | 2,193.1"), 2785.4, 2736.8)]
    seg = lambda rows: [[n, round(c / 1000, 4), pct(c, p)] for n, _, c, p in rows]

    # company-wide core growth (sales from existing businesses) as each 10-K states it
    core13 = need("DH49", "Sales from existing businesses contributed 2.5% growth and sales from acquired businesses contributed 2.5% growth on a "
                          "year-over-year basis.")
    core14 = need("DH56", "Sales from existing businesses contributed 3.5% growth and sales from acquired businesses contributed 1.5% growth on a "
                          "year-over-year basis.")
    core14r = need("DH62", "Sales from existing businesses contributed 4.0% growth and sales from acquired businesses contributed 1.5% growth on a "
                           "year-over-year basis.")
    core15 = need("DH65", "Sales from existing businesses contributed 3.0% growth and sales from acquired businesses contributed 10.5% growth on a "
                          "year-over-year basis.")
    core16 = need("DH73", "Existing businesses | 3.0% | 3.5%")

    # business, risk factors (the kind), buybacks, the live themes' words
    biz = ("Danaher Corporation designs, manufactures and markets professional, medical, industrial and commercial products and services, "
           "which are typically characterized by strong brand names, innovative technology and major market positions.")
    seg5a = "Our business consists of five segments: Test & Measurement; Environmental; Life Sciences & Diagnostics; Dental and Industrial Technologies."
    seg5b = "Our business consists of five segments: Test & Measurement; Environmental; Life Sciences & Diagnostics; Dental; and Industrial Technologies."
    seg4 = "The Company operates in four business segments: Life Sciences; Diagnostics; Dental; and Environmental & Applied Solutions."
    cyc_h = ("Our growth could suffer if the markets into which we sell our products and services decline, do not grow as anticipated or "
             "experience cyclicality.")
    cyc_b = "Certain of our businesses operate in industries that may experience periodic, cyclical downturns."
    for sid in ("DH49", "DH56", "DH65", "DH73"):
        need(sid, biz)
        need(sid, cyc_h)
        need(sid, cyc_b)
    need("DH49", seg5a)
    for sid in ("DH56", "DH65"):
        need(sid, seg5b)
    need("DH73", seg4)
    buy = {sid: find(sid, r"On July 16, 2013, the Company.s Board of Directors approved a (?:new )?repurchase program \(the “(?:2013 )?Repurchase "
                          r"Program”\) authorizing the repurchase of up to 20 million shares of the Company.s common stock from time to time on "
                          r"the open market or in privately negotiated transactions\.")
           for sid in ("DH49", "DH56", "DH73")}
    buy["DH65"] = need("DH65", "On July 16, 2013, the Company’s Board of Directors approved a new repurchase program (the “Repurchase Program”) "
                               "authorizing the repurchase of up to 20 million shares of the Company’s common stock from time to time on the open "
                               "market or in privately negotiated transactions.")
    # theme words (the CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION readings, each on the vintage's own 10-K)
    words = {sid: {w: len(re.findall(w, text(sid), re.I)) for w in ("cloud", "e-commerce", "ecommerce", "streaming", "climate", "greenhouse")}
             for sid in ("DH49", "DH56", "DH62", "DH65", "DH73")}
    assert words["DH49"] == {"cloud": 0, "e-commerce": 0, "ecommerce": 0, "streaming": 0, "climate": 0, "greenhouse": 0}, words["DH49"]
    assert words["DH56"] == {"cloud": 3, "e-commerce": 0, "ecommerce": 0, "streaming": 0, "climate": 0, "greenhouse": 0}, words["DH56"]
    assert words["DH62"]["cloud"] == 0 and words["DH62"]["e-commerce"] == 0
    assert words["DH65"] == {"cloud": 0, "e-commerce": 0, "ecommerce": 0, "streaming": 0, "climate": 0, "greenhouse": 0}, words["DH65"]
    assert words["DH73"] == {"cloud": 0, "e-commerce": 1, "ecommerce": 0, "streaming": 0, "climate": 0, "greenhouse": 0}, words["DH73"]
    cloud14 = need("DH56", "Our communications business is a leading provider of products and solutions used in the design, deployment, monitoring "
                           "and security of traditional, virtualized, mobile and cloud-based networks operated by communications service providers, "
                           "hosting service providers, enterprises and government agencies worldwide.")
    ecom16 = need("DH73", "Sales are made through the business’ direct sales personnel, e-commerce, independent representatives and independent "
                          "distributors.")
    petro = {sid: need(sid, "We have served the retail/commercial petroleum market since the mid-1980s through our Veeder-Root business")
             for sid in ("DH49", "DH56", "DH65")}
    oilgas16 = need("DH73", "Prices of oil and gas also affect the Company’s costs for freight and utilities.")
    fortive16 = need("DH73", "Industrial Technologies segment (excluding the product identification businesses) and retail/commercial petroleum "
                             "business by distributing to Danaher stockholders on a pro rata basis all of the issued and outstanding common stock of")

    def reads(doc, cloud=None, ecom=None, energy=None):
        no = lambda w: f"the {doc} does not contain the word '{w}'"
        return {"CLOUD": (cloud or f"{no('cloud')}: Danaher is not a provider of on-premise hardware, storage, databases or data-center "
                                   "outsourcing that the cloud displaces"),
                "ECOMMERCE": (ecom or f"{no('e-commerce')}: Danaher sells instruments, consumables and equipment to professional, medical, "
                                      "industrial and commercial customers, not through physical retail"),
                "STREAMING": f"{no('streaming')}: Danaher has no television network or pay-TV business",
                "ENERGY_TRANSITION": (energy or f"Danaher holds no oil, gas or coal reserves and no refinery ({no('climate')})")}

    base = old["history_vintages"][-1]       # the FY2012 10-K vintage: carried years keep their own source and dates
    norm = old["history_vintages"][-1]["normalization"]

    def carry(prev, years):
        return ({y: prev["eps_normalized"][y] for y in years}, {y: prev["eps_published"][y] for y in years},
                {y: prev["eps_sources"][y] for y in years}, {y: prev["revenue_usd_b"][y] for y in years},
                {y: prev["diluted_shares_m"][y] for y in years}, {y: prev["shares_published"][y] for y in years})

    def why(segs, doc, extra=""):
        return (f"'{biz}' '{segs}'{extra} The {doc}'s risk factors say '{cyc_h}' and '{cyc_b}', so the kind is CYCLICAL (label only: the "
                "class, scenarios and tier do not depend on it)")

    def vintage(pub_, sids, line, eps, ep, es, rev, sh, sp, label, rev_last, rev_prev, oi_last, pti, tax, ocf, capex, groups, gbasis,
                div, div_note, core, core_note, why_, recast, cash, theme, extra=None):
        ys = sorted(eps)
        assert len(ys) == 10 and set(ys) == set(rev) == set(sh) == set(ep) == set(es) == set(sp), pub_
        assert all(p <= pub_ for p in list(ep.values()) + list(sp.values())), pub_
        srt = lambda dd: {y: dd[y] for y in sorted(dd)}
        eps, ep, es, rev, sh, sp = srt(eps), srt(ep), srt(es), srt(rev), srt(sh), srt(sp)
        v = {"published": pub_, "sources": sids, "company": "Danaher Corporation", "exchange": "NYSE", "business_line": line,
             "fiscal_year_ends": {y: f"{y}-12-31" for y in ys},
             "eps_normalized": eps, "eps_published": ep, "eps_sources": es, "normalization": norm,
             "revenue_usd_b": rev, "diluted_shares_m": sh, "shares_published": sp, "fy_label": label,
             "prev_fy_op_margin": margin(oi_last, rev_last), "prev_fy_op_margin_note": f"{label} operating profit on sales, as reported",
             "prev_fy_pretax_margin": margin(pti, rev_last),
             "prev_fy_pretax_margin_note": f"{label} earnings from continuing operations before income taxes on sales, as reported",
             "tax_rate": round(tax / pti, 4), "tax_note": f"{label} income taxes on earnings from continuing operations before income taxes",
             "prev_fy_sales_growth": pct(rev_last, rev_prev), "prev_fy_organic_growth": core, "prev_fy_organic_note": core_note,
             "dividend_annual": div, "dividend_note": div_note, "groups": groups, "groups_basis": gbasis, "why": why_,
             "kind": "CYCLICAL", "ocf_b": round(ocf / 1e3, 3), "capex_b": round(capex / 1e3, 3), "fcf_b": round((ocf - capex) / 1e3, 3),
             "fcf_label": label, "cash_return_text": cash.replace("’", "'"), "pe_window_start": None, "recast": recast,
             "theme_reads": theme}
        v.update(extra or {})
        return v

    line5 = ("Test & Measurement, Environmental, Life Sciences & Diagnostics, Dental and Industrial Technologies: professional, medical, "
             "industrial and commercial products and services")
    line4 = ("Life Sciences, Diagnostics, Dental and Environmental & Applied Solutions: professional, medical, industrial and commercial "
             "products and services")
    tail5 = ("Five segments, test, environmental, life-science, diagnostic and dental\n  instruments beside industrial products; the bear "
             "needs all to fall.")
    tail4 = ("Four segments, life-science, diagnostic and dental instruments and\n  consumables beside water quality and product "
             "identification; the bear needs all to fall.")
    div_note = lambda label, d: f"{label} dividends declared per share as Item 6 states them (${d:g}; no release states a rate)"
    adj_note = "adjusted, continuing (the Q4 {q} release, {sid}: '{row}')"
    gaap_rule = ("GAAP from continuing operations: from the 2015 guidance (the Q4 2014 release) the company's adjusted EPS also removes the "
                 "amortization of acquisition-related intangible assets, which recurs (the AVGO, PFE, V, TMO, SYK and AMGN rule), so no "
                 "adjusted figure on this basis excludes only one-offs")

    # V10: the FY2013 10-K (2009-2013 from it; the earlier years carried), the basis of the FY2012 vintage
    e, ep, es, r, s, sp = carry(base, ["2004", "2005", "2006", "2007", "2008", "2009", "2010", "2011", "2012"])
    s, sp = carry(base, ["2004", "2005", "2006", "2007", "2008", "2009", "2010"])[4:6]
    v10 = vintage("2014-02-21", ["DH49", "DH48", "DH42", "DH36", "DH35", "DH25", "DH20", "DH15", "DH14"], line5,
                  {**e, "2013": 3.42}, {**ep, "2013": "2014-01-29"}, {**es, "2013": "DH48"},
                  {**r, "2009": 10.5167, "2010": 12.55, "2011": 16.0905, "2012": 18.2604, "2013": 19.118},
                  {**s, "2011": 701.2, "2012": 713.1, "2013": 711.0},
                  {**sp, "2011": "2014-02-21", "2012": "2014-02-21", "2013": "2014-02-21"},
                  "FY13", 19118.0, 18260.4, 3274.9, 3566.0, 871.0, 3585.3, 551.5, seg(seg13), "2013 sales by segment ($ millions)",
                  0.10, div_note("FY13", 0.10), 2.5, f"the FY2013 10-K: '{core13}'", why(seg5a, "FY2013 10-K"), False, buy["DH49"],
                  reads("FY2013 10-K", energy=("Danaher holds no oil, gas or coal reserves and no refinery; its retail/commercial petroleum "
                                               f"business makes fuel-station equipment ('{petro['DH49']}'), a supplier to fuel retail, not "
                                               "reserves or refining (the FY2013 10-K does not contain the word 'climate')")),
                  {"key_tail": tail5,
                   "eps_adjusted": {"2006": "adjusted, continuing (DH14; with the businesses discontinued since, as first published)",
                                    "2010": "adjusted, continuing (DH35; GAAP $2.53)", "2011": "adjusted, continuing (DH35; GAAP $2.77)",
                                    "2013": adj_note.format(q="2013", sid="DH48", row=adj13) + "; GAAP $3.80 with the Apex and Align gains"},
                   "eps_note_0709": ("2007-2009 and 2012 are GAAP from continuing operations: no filing on this basis public by this "
                                     "vintage's date prints those years' adjusted EPS (the Q4 2012 release prints none for 2012)")})
    # V11: the FY2014 10-K (2010-2014), the same basis
    e, ep, es, r, s, sp = carry(v10, ["2005", "2006", "2007", "2008", "2009", "2010", "2011", "2012", "2013"])
    s, sp = carry(v10, ["2005", "2006", "2007", "2008", "2009", "2010", "2011"])[4:6]
    v11 = vintage("2015-02-26", ["DH56", "DH55", "DH49", "DH48", "DH42", "DH36", "DH35", "DH25", "DH20", "DH15", "DH14"], line5,
                  {**e, "2013": 3.42, "2014": 3.68}, {**ep, "2013": "2015-01-27", "2014": "2015-01-27"}, {**es, "2013": "DH55", "2014": "DH55"},
                  {**r, "2010": 12.55, "2011": 16.0905, "2012": 18.2604, "2013": 19.118, "2014": 19.9138},
                  {**s, "2012": 713.1, "2013": 711.0, "2014": 716.1},
                  {**sp, "2012": "2015-02-26", "2013": "2015-02-26", "2014": "2015-02-26"},
                  "FY14", 19913.8, 19118.0, 3431.3, 3481.8, 883.4, 3758.4, 597.5, seg(seg14), "2014 sales by segment ($ millions)",
                  0.40, div_note("FY14", 0.40), 3.5, f"the FY2014 10-K: '{core14}'", why(seg5b, "FY2014 10-K"), False, buy["DH56"],
                  reads("FY2014 10-K",
                        cloud=("the FY2014 10-K names the cloud only as a market of its communications business, a supplier to network "
                               f"operators ('{cloud14}'): a supplier to cloud networks, not on-premise hardware, storage, databases or "
                               "data-center outsourcing that the cloud displaces"),
                        energy=("Danaher holds no oil, gas or coal reserves and no refinery; its retail/commercial petroleum business makes "
                                f"fuel-station equipment ('{petro['DH56']}'), a supplier to fuel retail, not reserves or refining (the FY2014 "
                                "10-K does not contain the word 'climate')")),
                  {"key_tail": tail5,
                   "eps_adjusted": {"2006": "adjusted, continuing (DH14; with the businesses discontinued since, as first published)",
                                    "2010": "adjusted, continuing (DH35; GAAP $2.53)", "2011": "adjusted, continuing (DH35; GAAP $2.77)",
                                    "2013": f"adjusted, continuing (the Q4 2014 release, DH55: '{adj14}'; GAAP $3.80)",
                                    "2014": ("adjusted (DH55, the same row; GAAP $3.63: the tax items, the securities and product line gains, "
                                             "the restructuring in excess of the December 2013 budget and the Nobel Biocare costs excluded; "
                                             "no amortization removed in the year's figure)")},
                   "eps_note_0709": ("2007-2009 and 2012 are GAAP from continuing operations: no filing on this basis public by this "
                                     "vintage's date prints those years' adjusted EPS")})
    # V12: the 8-K of 2015-11-24 recasting the FY2014 10-K's Items 6, 7 and 8 for the Communications business (discontinued, split off
    # 2015-07-14): 2010-2014 from continuing operations, 2005-2009 carried from the FY2014 vintage with the business in (a seam)
    e, ep, es, r, s, sp = carry(v11, ["2005", "2006", "2007", "2008", "2009"])
    s, sp = carry(v11, ["2005", "2006", "2007", "2008", "2009", "2010", "2011"])[4:6]
    v12 = vintage("2015-11-25", ["DH62", "DH56", "DH49", "DH42", "DH36", "DH25", "DH20", "DH15", "DH14"], line5,
                  {**e, "2010": 2.47, "2011": 2.58, "2012": 3.07, "2013": 3.65, "2014": 3.56},
                  {**ep, **{y: "2015-11-25" for y in ("2010", "2011", "2012", "2013", "2014")}},
                  {**es, **{y: "DH62" for y in ("2010", "2011", "2012", "2013", "2014")}},
                  {**r, "2010": 12.0616, "2011": 15.4188, "2012": 17.4748, "2013": 18.2831, "2014": 19.154},
                  {**s, "2012": 713.1, "2013": 711.0, "2014": 716.1},
                  {**sp, "2012": "2015-11-25", "2013": "2015-11-25", "2014": "2015-11-25"},
                  "FY14", 19154.0, 18283.1, 3346.6, 3400.7, 857.6, 3618.0, 580.6, seg(seg14r),
                  "2014 sales by segment ($ millions), continuing operations", 0.40,
                  "FY14 dividends declared per share as the recast Item 6 states them ($0.40; no release states a rate)",
                  4.0, f"the recast 8-K, continuing operations: '{core14r}'",
                  why(seg5b, "FY2014 10-K", f" (the recast 8-K: '{recast_q}')"), True, buy["DH56"],
                  reads("FY2014 10-K", cloud=("the FY2014 10-K named the cloud only as a market of the communications business, a supplier to "
                                              "network operators, which this 8-K presents as a discontinued operation (the recast exhibit does "
                                              "not contain the word 'cloud')"),
                        energy=("Danaher holds no oil, gas or coal reserves and no refinery; its retail/commercial petroleum business makes "
                                f"fuel-station equipment ('{petro['DH56']}', the FY2014 10-K), a supplier to fuel retail, not reserves or "
                                "refining")),
                  {"key_tail": tail5,
                   "eps_adjusted": {"2006": "adjusted, continuing (DH14; with the businesses discontinued since, as first published)"},
                   "recast_note": ("the 8-K recasts Items 6, 7 and 8 (2010-2014 from continuing operations, the Communications business "
                                   "discontinued); 2005-2009 are carried from the FY2014 vintage with the business in, a seam as published; "
                                   "2010-2014 are GAAP from continuing operations, as no filing on this basis public by this vintage's date "
                                   "prints those years' EPS excluding only one-offs (the Q3 2015 release's adjusted figures also remove "
                                   "amortization); FY2013's $3.65 carries the Apex and Align gains ($0.38 by Item 6's footnote)")})
    # V13: the FY2015 10-K (2011-2015 continuing; the Communications business out)
    e, ep, es, r, s, sp = carry(v12, ["2006", "2007", "2008", "2009", "2010"])
    s, sp = carry(v12, ["2006", "2007", "2008", "2009", "2010", "2011", "2012"])[4:6]
    v13 = vintage("2016-02-25", ["DH65", "DH64", "DH62", "DH56", "DH49", "DH42", "DH36", "DH25", "DH20", "DH14"], line5,
                  {**e, "2011": 2.58, "2012": 3.07, "2013": 3.65, "2014": 3.56, "2015": 3.67},
                  {**ep, **{y: "2016-02-25" for y in ("2011", "2012", "2013", "2014", "2015")}},
                  {**es, **{y: "DH65" for y in ("2011", "2012", "2013", "2014", "2015")}},
                  {**r, "2011": 15.4188, "2012": 17.4748, "2013": 18.2831, "2014": 19.154, "2015": 20.5631},
                  {**s, "2013": 711.0, "2014": 716.1, "2015": 708.5},
                  {**sp, "2013": "2016-02-25", "2014": "2016-02-25", "2015": "2016-02-25"},
                  "FY15", 20563.1, 19154.0, 3469.1, 3324.0, 725.3, 3828.0, 633.0, seg(seg15), "2015 sales by segment ($ millions)",
                  0.54, div_note("FY15", 0.54), 3.0, f"the FY2015 10-K: '{core15}'", why(seg5b, "FY2015 10-K"), False, buy["DH65"],
                  reads("FY2015 10-K", energy=("Danaher holds no oil, gas or coal reserves and no refinery; its retail/commercial petroleum "
                                               f"business makes fuel-station equipment ('{petro['DH65']}'), a supplier to fuel retail, not "
                                               "reserves or refining (the FY2015 10-K does not contain the word 'climate')")),
                  {"key_tail": tail5,
                   "eps_adjusted": {"2006": "adjusted, continuing (DH14; with the businesses discontinued since, as first published)"},
                   "eps_note_0709": f"2011-2015 are {gaap_rule}; 2007-2010 are GAAP from continuing operations as the earlier vintages carry them"})
    # V14: the FY2016 10-K (2012-2016 continuing; Fortive discontinued), 2007-2011 carried with Fortive (a seam)
    e, ep, es, r, s, sp = carry(v13, ["2007", "2008", "2009", "2010", "2011"])
    s, sp = carry(v13, ["2007", "2008", "2009", "2010", "2011", "2012", "2013"])[4:6]
    v14 = vintage("2017-02-23", ["DH73", "DH72", "DH65", "DH62", "DH42", "DH36", "DH25"], line4,
                  {**e, "2012": 1.98, "2013": 2.46, "2014": 2.29, "2015": 2.47, "2016": 3.08},
                  {**ep, **{y: "2017-02-23" for y in ("2012", "2013", "2014", "2015", "2016")}},
                  {**es, **{y: "DH73" for y in ("2012", "2013", "2014", "2015", "2016")}},
                  {**r, "2012": 11.7208, "2013": 12.3609, "2014": 12.8669, "2015": 14.4337, "2016": 16.8824},
                  {**s, "2014": 716.1, "2015": 708.5, "2016": 699.8},
                  {**sp, "2014": "2017-02-23", "2015": "2017-02-23", "2016": "2017-02-23"},
                  "FY16", 16882.4, 14433.7, 2750.9, 2611.3, 457.9, 3087.5, 589.6, seg(seg16), "2016 sales by segment ($ millions)",
                  0.57, (f"FY16 dividends declared per share as Item 6 states them ($0.57; '{div16}'; no release states a rate)"),
                  3.0, f"the FY2016 10-K's components of sales growth (non-GAAP): '{core16}'",
                  why(seg4, "FY2016 10-K", f" (Fortive: '{fortive16} Fortive')"), False, buy["DH73"],
                  reads("FY2016 10-K",
                        ecom=("the FY2016 10-K names e-commerce once, as one of its own sales channels ('" + ecom16 + "'): Danaher's own "
                              "channel, not physical retail that e-commerce displaces"),
                        energy=("Danaher holds no oil, gas or coal reserves and no refinery; the retail/commercial petroleum business left "
                                f"with Fortive, and oil and gas are a cost ('{oilgas16}'; the FY2016 10-K does not contain the word "
                                "'climate')")),
                  {"key_tail": tail4,
                   "eps_note_0709": (f"2012-2016 are {gaap_rule}, from continuing operations without Fortive; 2007-2011 are carried from "
                                     "the FY2015 vintage with Fortive's businesses in, a seam as published (Item 6 restates five years)")})
    need("DH73", fortive16 + " Fortive")
    vintages = [v10, v11, v12, v13, v14]

    # ── prints: GAAP figures from each release's statement of earnings (continuing operations once a business is discontinued), EPS at
    # the company's adjusted figure where the release reconciles both quarters and the adjusted figure removes only one-offs, GAAP
    # otherwise (from Q1 2015 the adjusted figures also remove amortization); core growth as the release states it ──
    asr = "the release reconciles"
    P = [
        ("Q4 2013", "DH48", ["Sales | 5,266.7 | 4,975.2 | 19,118.0 | 18,260.4", "Operating profit | 888.0 | 863.1 | 3,274.9 | 3,165.1",
                             "Net earnings from continuing operations | 789.3 | 630.4 | 2,695.0 | 2,299.3", "Diluted | 1.11 | 0.89 | 3.80 | 3.23",
                             "Diluted | 713.8 | 709.6 | 711.0 | 713.1", "Core (Non-GAAP) | 3.5% | 2.5%"],
         "Revenues for the 2013 fourth quarter increased 6.0% to $5.27 billion with core revenues increasing 3.5%.",
         dict(rev=5266.7, rev0=4975.2, oi=888.0, oi0=863.1, ni=789.3, ni0=630.4, eps=1.11, eps0=0.89, sh=713.8, core=3.5),
         f"GAAP EPS from continuing operations: {asr} the quarter only (adjusted $0.96 without the Align gain and the impairment; the "
         "Q4 2012 release printed no adjusted figure), so GAAP against GAAP ($0.89 with its $0.02 currency swap gain)"),
        ("Q1 2014", "DH50", ["Sales | 4,662.7 | 4,444.7", "Operating profit | 788.9 | 730.9", "Net earnings | 579.7 | 691.9",
                             "Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 0.81 | 0.75 | 8%", "Diluted | 714.8 | 708.4",
                             "Core (Non-GAAP) | 3.5% | 1.0%"],
         "Core revenues increased 3.5% in the first quarter of 2014 compared to the first quarter of 2013.",
         dict(rev=4662.7, rev0=4444.7, oi=788.9, oi0=730.9, ni=579.7, ni0=691.9, eps=0.81, eps0=0.75, sh=714.8, core=3.5),
         "adjusted EPS (no item this quarter; the year-ago quarter excluding the Apex gain and the retroactive tax items; GAAP $0.81 "
         "against $0.98; the net margin as reported, with the year-ago gain)"),
        ("Q2 2014", "DH51", ["Sales | 4,963.6 | 4,737.5 | 9,626.3 | 9,182.2", "Operating profit | 889.3 | 843.6 | 1,678.2 | 1,574.5",
                             "Net earnings | 676.4 | 616.8 | 1,256.1 | 1,308.7", "Diluted | 0.95 | 0.87 | 1.76 | 1.85",
                             "Diluted | 715.6 | 709.8 | 715.2 | 709.1", "Core (Non-GAAP) | 3.0% | 3.0%"],
         "Core revenues increased 3% in the second quarter of 2014 compared to the second quarter of 2013.",
         dict(rev=4963.6, rev0=4737.5, oi=889.3, oi0=843.6, ni=676.4, ni0=616.8, eps=0.95, eps0=0.87, sh=715.6, core=3.0),
         "GAAP EPS: the release names a $0.02 gain on the sale of marketable securities in the quarter but prints no EPS without it"),
        ("Q3 2014", "DH53", ["Sales | 4,870.3 | 4,669.1 | 14,496.6 | 13,851.3", "Operating profit | 865.8 | 812.4 | 2,544.0 | 2,386.9",
                             "Net earnings | 680.6 | 597.0 | 1,936.7 | 1,905.7", "Diluted | 0.95 | 0.84 | 2.71 | 2.69",
                             "Diluted | 716.2 | 711.9 | 715.6 | 710.1", "Core (Non-GAAP) | 3.0% | 3.0%"],
         "Core revenues increased 3% in the third quarter of 2014 compared to the third quarter of 2013.",
         dict(rev=4870.3, rev0=4669.1, oi=865.8, oi0=812.4, ni=680.6, ni0=597.0, eps=0.95, eps0=0.84, sh=716.2, core=3.0),
         "GAAP EPS: the release names a $0.04 product line gain and a $0.01 tax benefit in the quarter but prints no EPS without them"),
        ("Q4 2014", "DH55", ["Sales | 5,417.2 | 5,266.7 | 19,913.8 | 19,118.0", "Operating profit | 887.3 | 888.0 | 3,431.3 | 3,274.9",
                             "Net earnings | 661.7 | 789.3 | 2,598.4 | 2,695.0", adj14, "Diluted | 717.6 | 713.8 | 716.1 | 711.0",
                             "Core (Non-GAAP) | 4.0% | 3.5%"],
         "Revenues for the 2014 fourth quarter increased 3.0% to $5.4 billion with core revenues increasing 4.0%.",
         dict(rev=5417.2, rev0=5266.7, oi=887.3, oi0=888.0, ni=661.7, ni0=789.3, eps=1.04, eps0=0.96, sh=717.6, core=4.0),
         "adjusted EPS (excluding the tax items, the securities gain, the restructuring in excess of the December 2013 budget and the "
         "Nobel Biocare costs; the year-ago quarter the Align gain and the impairment; GAAP $0.92 against $1.11)"),
        ("Q1 2015", "DH57", ["Sales | 4,873.3 | 4,662.7", "Operating profit | 774.2 | 788.9", "Net earnings | 569.8 | 579.7",
                             "Diluted | 0.79 | 0.81", "Diluted | 718.7 | 714.8", "Core (Non-GAAP) | 5.0%"],
         "Revenues for the 2015 first quarter increased 4.5% to $4.9 billion with core revenues increasing 5.0%.",
         dict(rev=4873.3, rev0=4662.7, oi=774.2, oi0=788.9, ni=569.8, ni0=579.7, eps=0.79, eps0=0.81, sh=718.7, core=5.0),
         "GAAP EPS: the release's adjusted figures ($0.93 against $0.91) also remove the amortization of acquisition-related intangible "
         "assets, which recurs"),
        ("Q2 2015", "DH59", ["Sales | 5,127.1 | 4,963.6 | 10,000.4 | 9,626.3", "Operating profit | 931.1 | 889.3 | 1,705.3 | 1,678.2",
                             "Net earnings | 695.6 | 676.4 | 1,265.4 | 1,256.1", "Diluted | 0.97 | 0.95 | 1.76 | 1.76",
                             "Diluted | 719.6 | 715.6 | 719.2 | 715.2", "Core (Non-GAAP) | 3.5% | 4.0%"],
         "Revenue for the second quarter 2015 increased 3.5% to $5.1 billion with core revenues also increasing 3.5%.",
         dict(rev=5127.1, rev0=4963.6, oi=931.1, oi0=889.3, ni=695.6, ni0=676.4, eps=0.97, eps0=0.95, sh=719.6, core=3.5),
         "GAAP EPS as reported, the Communications business still in the statements (the release's table reflecting it as a discontinued "
         "operation is display only; its adjusted figures also remove amortization)"),
        ("Q3 2015", "DH61", ["Sales | 5,023.4 | 4,707.1 | 14,678.3 | 13,929.8", "Operating profit | 800.8 | 866.2 | 2,490.3 | 2,479.8",
                             "Net earnings from continuing operations | 590.0 | 681.3 | 1,863.5 | 1,893.6", "Diluted | 0.85 | 0.95 | 2.62 | 2.65",
                             "Diluted | 698.7 | 716.2 | 712.3 | 715.6", "Core (Non-GAAP) | 3.0% | 4.0%"],
         "Revenue for the third quarter 2015 increased 6.5% to $5.0 billion with core revenues increasing 3.0%.",
         dict(rev=5023.4, rev0=4707.1, oi=800.8, oi0=866.2, ni=590.0, ni0=681.3, eps=0.85, eps0=0.95, sh=698.7, core=3.0),
         "GAAP EPS from continuing operations (the Communications business discontinued, the year-ago quarter restated; Pall from its "
         "2015-08-31 completion, as published; the adjusted figures also remove amortization)"),
        ("Q4 2015", "DH64", ["Sales | 5,884.8 | 5,224.2 | 20,563.1 | 19,154.0", "Operating profit | 978.8 | 866.9 | 3,469.1 | 3,346.6",
                             "Net earnings from continuing operations | 735.2 | 649.6 | 2,598.7 | 2,543.1", "Diluted | 1.06 | 0.91 | 3.67 | 3.56",
                             "Diluted | 697.1 | 717.6 | 708.5 | 716.1", "Core (Non-GAAP) | —% | 3.0%"],
         "Revenues for the 2015 fourth quarter increased 12.5%, on a year-over-year basis, to $5.9 billion with flat core revenues.",
         dict(rev=5884.8, rev0=5224.2, oi=978.8, oi0=866.9, ni=735.2, ni0=649.6, eps=1.06, eps0=0.91, sh=697.1, core=0.0),
         "GAAP EPS from continuing operations ('flat' core revenues are 0; the adjusted figures also remove amortization)"),
        ("Q1 2016", "DH66", ["Sales | 5,387.2 | 4,694.7", "Operating profit | 882.1 | 755.1", "Net earnings from continuing operations | 758.4 | 558.0",
                             "Diluted | 1.09 | 0.78", "Diluted | 697.1 | 718.7", "Core (Non-GAAP) | 0.5%"],
         "For the first quarter 2016, revenues increased 15.0% year-over-year to $5.4 billion, with core revenue growth of 0.5%.",
         dict(rev=5387.2, rev0=4694.7, oi=882.1, oi0=755.1, ni=758.4, ni0=558.0, eps=1.09, eps0=0.78, sh=697.1, core=0.5),
         "GAAP EPS from continuing operations, with the $0.20 gain on the sale of marketable securities (the adjusted figures also remove "
         "amortization)"),
        ("Q2 2016", "DH69", ["Sales | 5,785.0 | 4,960.2 | 11,172.2 | 9,654.9", "Operating profit | 1,034.5 | 934.4 | 1,916.6 | 1,689.5",
                             "Net earnings from continuing operations | 656.7 | 715.5 | 1,415.1 | 1,273.5", "Diluted | 0.94 | 0.99 | 2.03 | 1.77",
                             "Diluted | 698.9 | 719.6 | 698.0 | 719.2", "Core (non-GAAP) 2 | 2.0% | 1.5%"],
         "For the second quarter 2016, revenues increased 16.5% year-over-year to $5.8 billion, with core revenue growth of 2.0% (non-GAAP).",
         dict(rev=5785.0, rev0=4960.2, oi=1034.5, oi0=934.4, ni=656.7, ni0=715.5, eps=0.94, eps0=0.99, sh=698.9, core=2.0),
         "GAAP EPS from continuing operations including Fortive, spun off on 2016-07-02 after the quarter (the release's statements; its "
         "pro forma exhibit 99.2 unused), with $0.14 of separation-related tax costs"),
        ("Q3 2016", "DH70", ["Sales | 4,132.1 | 3,512.2 | 12,298.1 | 10,110.7", "Operating profit | 699.1 | 480.0 | 2,022.3 | 1,510.6",
                             "Net earnings from continuing operations | 402.6 | 379.9 | 1,406.4 | 1,225.7", "Diluted | 0.57 | 0.54 | 2.01 | 1.72",
                             "Diluted | 701.3 | 698.7 | 699.1 | 712.3", "Core (non-GAAP) 2 | 3.0% | 2.5%"],
         "For the third quarter 2016, revenues increased 17.5% year-over-year to $4.1 billion, with core revenue growth of 3.0% (non-GAAP).",
         dict(rev=4132.1, rev0=3512.2, oi=699.1, oi0=480.0, ni=402.6, ni0=379.9, eps=0.57, eps0=0.54, sh=701.3, core=3.0),
         "GAAP EPS from continuing operations (Fortive discontinued, the year-ago quarter restated), with the $179 million charge for the "
         "early extinguishment of borrowings"),
        ("Q4 2016", "DH72", ["Sales | 4,584.3 | 4,323.0 | 16,882.4 | 14,433.7", "Operating profit | 728.6 | 651.6 | 2,750.9 | 2,162.2",
                             "Net earnings from continuing operations | 747.0 | 521.0 | 2,153.4 | 1,746.7", "Diluted | 1.07 | 0.75 | 3.08 | 2.47",
                             "Diluted | 701.9 | 697.1 | 699.8 | 708.5", "Core (non-GAAP) 2 | 3.5% | 3.0%"],
         "For the fourth quarter 2016, revenues increased 6.0% year-over-year to $4.6 billion, with core revenue growth of 3.5% (non-GAAP).",
         dict(rev=4584.3, rev0=4323.0, oi=728.6, oi0=651.6, ni=747.0, ni0=521.0, eps=1.07, eps0=0.75, sh=701.9, core=3.5),
         "GAAP EPS from continuing operations, with the quarter's discrete tax gains; Cepheid from its 2016-11-04 completion, as published"),
        ("Q1 2017", "DH74", ["Sales | 4,205.7 | 3,924.1", "Operating profit | 623.9 | 613.1", "Net earnings from continuing operations | 483.8 | 585.8",
                             "Diluted | 0.69 | 0.84", "Diluted | 705.7 | 697.1", "Core (non-GAAP) 2 | 2.5%"],
         "For the first quarter 2017, revenues increased 7.0% year-over-year to $4.2 billion, with core revenue growth of 2.5% (non-GAAP).",
         dict(rev=4205.7, rev0=3924.1, oi=623.9, oi0=613.1, ni=483.8, ni0=585.8, eps=0.69, eps0=0.84, sh=705.7, core=2.5),
         "GAAP EPS from continuing operations (the year-ago quarter with the $0.20 securities gain)"),
        ("Q2 2017", "DH76", ["Sales | 4,510.1 | 4,241.9 | 8,715.8 | 8,166.0", "Operating profit | 683.7 | 710.1 | 1,307.6 | 1,323.2",
                             "Net earnings from continuing operations | 557.3 | 418.0 | 1,041.1 | 1,003.8", "Diluted | 0.79 | 0.60 | 1.48 | 1.44",
                             "Diluted | 705.4 | 698.9 | 705.5 | 698.0", "Core (non-GAAP) 2 | 2.0% | 2.5%"],
         "For the second quarter 2017, revenues increased 6.5% year-over-year to $4.5 billion, with core revenue growth of 2.0% (non-GAAP).",
         dict(rev=4510.1, rev0=4241.9, oi=683.7, oi0=710.1, ni=557.3, ni0=418.0, eps=0.79, eps0=0.60, sh=705.4, core=2.0),
         "GAAP EPS from continuing operations, with the quarter's restructuring and impairment charges"),
        ("Q3 2017", "DH77", ["Sales | 4,528.2 | 4,132.1 | 13,244.0 | 12,298.1", "Operating profit | 767.5 | 699.1 | 2,075.1 | 2,022.3",
                             "Net earnings from continuing operations | 572.1 | 402.6 | 1,613.2 | 1,406.4", "Diluted | 0.81 | 0.57 | 2.29 | 2.01",
                             "Diluted | 705.6 | 701.3 | 705.5 | 699.1", "Core Revenue Growth from Continuing Operations (Non-GAAP) 2 | 3.0% | 2.5%"],
         "For the third quarter 2017, revenues increased 9.5% year-over-year to $4.5 billion, with non-GAAP core revenue growth of 3.0%.",
         dict(rev=4528.2, rev0=4132.1, oi=767.5, oi0=699.1, ni=572.1, ni0=402.6, eps=0.81, eps0=0.57, sh=705.6, core=3.0),
         "GAAP EPS from continuing operations (the year-ago quarter with the debt extinguishment charge)"),
    ]
    qs = [p[0] for p in P]
    nxt = {q: qs[i + 1] for i, q in enumerate(qs[:-1])}
    nxt["Q3 2017"] = "Q4 2017"
    prints = []
    for q, sid, rows, core_q, r, note in P:
        for row in rows:
            need(sid, row)
        need(sid, core_q)
        fy, qq = int(q[-4:]), int(q[1])
        k = lambda x: int(round(x * 1000))       # $ millions to $ thousands (the fact sheet's raw unit)
        raw = {"rev_k": k(r["rev"]), "rev_prior_k": k(r["rev0"]), "oi_k": k(r["oi"]), "oi_prior_k": k(r["oi0"]), "ni_k": k(r["ni"]),
               "ni_prior_k": k(r["ni0"]), "eps_q": r["eps"], "eps_q_prior": r["eps0"], "dil_sh_k": k(r["sh"]), "core_stated": r["core"]}
        m, m0 = margin(r["oi"], r["rev"]), margin(r["oi0"], r["rev0"])
        n, n0 = margin(r["ni"], r["rev"]), margin(r["ni0"], r["rev0"])
        p = {"quarter": q, "fy": fy, "q": qq, "source": sid, "published": SRC[sid][0], "release_time": SRC[sid][1],
             "release": SRC[sid][0], "raw": raw, "sales_b": round(raw["rev_k"] / 1e6, 4), "sales_pct": pct(r["rev"], r["rev0"]),
             "organic_pct": r["core"], "opm": m, "opm_bp": round((m - m0) * 100, 1), "nm": n, "nm_bp": round((n - n0) * 100, 1),
             "eps_q": r["eps"], "eps_q_prior": r["eps0"], "eps_pct": pct(r["eps"], r["eps0"]), "diluted_shares_m": round(r["sh"], 3),
             "rows": rows, "next_print": f"{nxt[q]} print",
             "organic_note": f"core revenue growth as the release states it ('{core_q}')",
             "note": f"{note}; sales, operating profit and net earnings (from continuing operations once a business is discontinued) from "
                     "the release's statements, the year-ago quarter from its own column"}
        prints.append(p)
    fa = {"Q4 2013": dict(fy=2013, eps=3.42, rev=19118.0, rev0=18260.4, sh=711.0, oi=3274.9, pti=3566.0, tax=871.0, core=2.5,
                          core_note="'Core (Non-GAAP) | 3.5% | 2.5%' (the components of revenue growth, the year's column)", restates={},
                          basis="adjusted", label="adjusted, continuing",
                          rows=["Earnings from continuing operations before income taxes | 1,059.0 | 823.3 | 3,566.0 | 3,010.8",
                                "Income taxes | (269.7) | (192.9) | (871.0) | (711.5)", adj13]),
          "Q4 2014": dict(fy=2014, eps=3.68, rev=19913.8, rev0=19118.0, sh=716.1, oi=3431.3, pti=3481.8, tax=883.4, core=3.5,
                          core_note="'Core (Non-GAAP) | 4.0% | 3.5%' (the components of revenue growth, the year's column)", restates={},
                          basis="adjusted", label="adjusted",
                          rows=["Earnings before income taxes | 964.4 | 1,059.0 | 3,481.8 | 3,566.0",
                                "Income taxes | (302.7) | (269.7) | (883.4) | (871.0)", adj14]),
          "Q4 2015": dict(fy=2015, eps=3.67, rev=20563.1, rev0=19154.0, sh=708.5, oi=3469.1, pti=3324.0, tax=725.3, core=3.0,
                          core_note="'Core (Non-GAAP) | —% | 3.0%' (the components of revenue growth, the year's column)", restates={},
                          basis="GAAP", label="GAAP, continuing",
                          rows=["Earnings from continuing operations before income taxes | 919.7 | 944.8 | 3,324.0 | 3,400.7",
                                "Income taxes | (184.5) | (295.2) | (725.3) | (857.6)",
                                "Diluted Net Earnings Per Share From Continuing Operations (GAAP) | 1.06 | 0.91 | 3.67 | 3.56"]),
          "Q4 2016": dict(fy=2016, eps=3.08, rev=16882.4, rev0=14433.7, sh=699.8, oi=2750.9, pti=2611.3, tax=457.9, core=3.0,
                          core_note="'Core (non-GAAP) 2 | 3.5% | 3.0%' (the components of revenue growth, the year's column)",
                          restates={"2015": 2.47}, restates_label="GAAP, continuing without Fortive, the Q4 2016 release",
                          basis="GAAP", label="GAAP, continuing without Fortive",
                          rows=["Earnings from continuing operations before income taxes | 696.4 | 600.9 | 2,611.3 | 2,039.4",
                                "Income taxes | 50.6 | (79.9) | (457.9) | (292.7)",
                                "Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 1.07 | 0.75 | 3.08 | 2.47"])}
    for p in prints:
        if p["quarter"] in fa:
            x = fa[p["quarter"]]
            for row in x["rows"]:
                need(p["source"], row)
            lbl = f"FY{x['fy'] % 100:02d}"
            p["fy_actual"] = {"fy": x["fy"], "fy_label": lbl, "eps_normalized": x["eps"], "revenue_usd_b": round(x["rev"] / 1e3, 6),
                              "diluted_shares_m": round(x["sh"], 3), "op_margin": margin(x["oi"], x["rev"]),
                              "pretax_margin": margin(x["pti"], x["rev"]),
                              "pretax_margin_note": f"{lbl} earnings (from continuing operations) before income taxes on sales, as reported ({p['source']})",
                              "sales_growth": pct(x["rev"], x["rev0"]), "organic_growth": x["core"], "organic_note": x["core_note"],
                              "tax_rate": round(x["tax"] / x["pti"], 4),
                              "tax_note": f"{lbl} income taxes on earnings (from continuing operations) before income taxes",
                              "normalization_note": (f"{lbl} ${x['eps']:.2f} {x['label']}, from the {p['quarter']} release"
                                                     + ("" if x["basis"] == "adjusted" else
                                                        " (its adjusted figure also removes amortization, which recurs)")),
                              "restates": x["restates"], "basis": x["basis"]}
            if "restates_label" in x:
                p["fy_actual"]["restates_label"] = x["restates_label"]

    # ── guides: the fiscal-year EPS ranges (GAAP; from the 2015 guidance the company's adjusted range, which also removes the amortization
    # of acquisition-related intangible assets, is shown only) and the fiscal-year core revenue growth ranges ──
    G = []
    amort_why = ("the company's adjusted range also removes the amortization of acquisition-related intangible assets, which recurs (the "
                 "AVGO, PFE, V, TMO, SYK and AMGN rule), so the GAAP range in the release's forecast table is the year's guide, one-offs "
                 "in as published")

    def guide(fy, sid, q, eps, quote_, qnote, note, adj=None, adj_row=None, gaap_row=None):
        need(sid, quote_)
        g = {"fy": fy, "published": SRC[sid][0], "source": sid, "doc": f"{q} release", "quote": quote_, "eps_guide": eps, "basis": "GAAP",
             "q_eps_note": need(sid, qnote), "note": note}
        if gaap_row:
            need(sid, gaap_row)
            g["gaap_row"] = gaap_row
        if adj:
            need(sid, adj_row)
            g.update(adj_range=adj, adj_row=adj_row, adj_why=amort_why)
        G.append(g)

    guide(2014, "DH48", "Q4 2013", [3.60, 3.75],
          "The Company reaffirms full year 2014 diluted net earnings per share guidance of $3.60 to $3.75 with core revenue expected to grow between 2% and 4%.",
          "The Company anticipates that GAAP diluted net earnings per share for the quarter ending March 28, 2014 will be in the range of $0.76 to $0.80.",
          "diluted net earnings per share as reported (GAAP, the basis of the release's own statement of earnings); 'reaffirms': the "
          "opening range was given elsewhere, not filed")
    guide(2014, "DH50", "Q1 2014", [3.60, 3.75], "The Company reaffirmed its full year GAAP 2014 diluted net earnings per share guidance of $3.60 to $3.75.",
          "The Company anticipates that GAAP diluted net earnings per share for the quarter ending June 27, 2014 will be in the range of $0.90 to $0.94.",
          "GAAP")
    guide(2014, "DH51", "Q2 2014", [3.67, 3.72],
          "The Company also narrowed its diluted net earnings per share guidance for the full year 2014 to $3.67 to $3.72 on a GAAP basis.",
          "The Company anticipates that GAAP diluted net earnings per share for the quarter ending September 26, 2014 will be in the range of $0.86 to $0.89.",
          "GAAP")
    guide(2015, "DH55", "Q4 2014", [3.81, 3.91],
          "The Company is also updating its full year 2015 adjusted diluted net earnings per share guidance, which is now expected to be in the range of $4.30 to $4.40, reflecting the adjustments identified on the attached reconciliation schedule.",
          "The Company anticipates that non-GAAP, adjusted diluted net earnings per share for the first fiscal quarter of 2015 will be in the range of $0.90 to $0.94.",
          "the forecast table's GAAP range (with the Nobel Biocare inventory adjustment), beside the adjusted $4.30-4.40 that also removes "
          f"amortization: '{amort15}'",
          adj=[4.30, 4.40], adj_row="Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 0.90 | 0.94 | 4.30 | 4.40",
          gaap_row="Diluted Net Earnings Per Share (GAAP) | 0.76 | 0.80 | 3.81 | 3.91")
    guide(2015, "DH57", "Q1 2015", [3.74, 3.84],
          "The Company is also updating its full year 2015 adjusted diluted net earnings per share guidance, which is now expected to be in the range of $4.23 to $4.33, reflecting the adjustments identified on the attached reconciliation schedule.",
          "The Company anticipates that non-GAAP, adjusted diluted net earnings per share for the second fiscal quarter of 2015 will be in the range of $1.01 to $1.05.",
          "the forecast table's GAAP range, beside the adjusted range that also removes amortization",
          adj=[4.23, 4.33], adj_row="Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 1.01 | 1.05 | 4.23 | 4.33",
          gaap_row="Diluted Net Earnings Per Share (GAAP) | 0.89 | 0.93 | 3.74 | 3.84")
    guide(2015, "DH59", "Q2 2015", [3.82, 3.90],
          "The Company is raising its full year 2015 non-GAAP adjusted diluted net earnings per share from continuing operations guidance to $4.25 to $4.33 from $4.23 to $4.33.",
          "The Company anticipates that non-GAAP, adjusted diluted net earnings per share from continuing operations for the third quarter 2015 will be in the range of $1.00 to $1.04.",
          "the forecast table's GAAP range from continuing operations, the Communications business a discontinued operation in all periods "
          "(used as published, ahead of the history's recast; the pending Pall acquisition not mentioned)",
          adj=[4.25, 4.33], adj_row="Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 1.00 | 1.04 | 4.25 | 4.33",
          gaap_row="Diluted Net Earnings Per Share From Continuing Operations (GAAP) | 0.89 | 0.93 | 3.82 | 3.90")
    guide(2016, "DH64", "Q4 2015", [4.01, 4.16],
          "The Company continues to expect its full year 2016 adjusted diluted net earnings per share to be in the range of $4.80 to $4.95, which would represent a 12% to 15% increase from the comparable 2015 amount.",
          "The Company anticipates that non-GAAP, adjusted diluted net earnings per share for the first fiscal quarter of 2016 will be in the range of $1.00 to $1.04.",
          "the forecast table's GAAP range from continuing operations (Fortive's businesses in, with the separation costs)",
          adj=[4.80, 4.95], adj_row="Adjusted Diluted Net Earnings Per Share Per Share From Continuing Operations (Non-GAAP) | 1.00 | 1.04 | 4.80 | 4.95",
          gaap_row="Diluted Net Earnings Per Share From Continuing Operations (GAAP) | 0.80 | 0.84 | 4.01 | 4.16")
    guide(2016, "DH66", "Q1 2016", [4.27, 4.40],
          "The Company is also increasing its full year 2016 adjusted diluted net earnings per share guidance, which is now expected to be in the range of $4.85 to $4.98, reflecting the adjustments identified on the attached reconciliation schedule.",
          "The Company anticipates that non-GAAP, adjusted diluted net earnings per share for the second quarter of 2016 will be in the range of $1.19 to $1.23, reflecting the adjustments identified on the attached reconciliation schedule.",
          "the forecast table's GAAP range (Fortive's businesses in; with the $0.20 securities gain and the separation costs)",
          adj=[4.85, 4.98], adj_row="Adjusted Diluted Net Earnings Per Share Per Share From Continuing Operations (Non-GAAP) | 1.19 | 1.23 | 4.85 | 4.98",
          gaap_row="Diluted Net Earnings Per Share From Continuing Operations (GAAP) | 0.99 | 1.03 | 4.27 | 4.40")
    guide(2016, "DH69", "Q2 2016", [2.79, 2.86],
          "For the full year 2016, the Company anticipates GAAP diluted net earnings per share from continuing operations to be $2.79 to $2.86.",
          "For the third quarter 2016, the Company anticipates that GAAP diluted net earnings per share from continuing operations will be $0.47 to $0.51.",
          "GAAP from continuing operations with Fortive a discontinued operation for the full year 2016 ('Both the third quarter and full "
          "year 2016 guidance treat Fortive as a discontinued operation for the full year 2016.'), used as published (the history keeps "
          "Fortive until a filing restates it); the securities gain, the debt redemption charge and the separation tax costs in",
          adj=[3.53, 3.60], gaap_row=("Forecasted Diluted Net Earnings Per Share from Continuing Operations for Danaher Corporation Reflecting "
                                      "Fortive Corporation (Disposed July 2, 2016) as a Discontinued Operation | 0.47 | 0.51 | 2.79 | 2.86"),
          adj_row="Forecasted Adjusted Diluted Net Earnings Per Share from Continuing Operations for Danaher Corporation Reflecting Fortive Corporation (Disposed July 2, 2016) as a Discontinued Operation (Non-GAAP) 1 | 0.80 | 0.84 | 3.53 | 3.60")
    need("DH69", "Both the third quarter and full year 2016 guidance treat Fortive as a discontinued operation for the full year 2016.")
    guide(2016, "DH70", "Q3 2016", [2.86, 2.90], "For the full year 2016, the Company anticipates diluted net earnings per share to be $2.86 to $2.90.",
          "For the fourth quarter 2016, the Company anticipates that diluted net earnings per share will be $0.85 to $0.89.",
          "GAAP from continuing operations (Fortive discontinued)",
          adj=[3.57, 3.61], adj_row="Forecasted Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) 1 | 1.01 | 1.05 | 3.57 | 3.61",
          gaap_row="Forecasted Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 0.85 | 0.89 | 2.86 | 2.90")
    guide(2017, "DH72", "Q4 2016", [3.13, 3.23], "For the full year 2017, the Company anticipates diluted net earnings per share to be $3.13 to $3.23.",
          "For the first quarter 2017, the Company anticipates that diluted net earnings per share will be in the range of $0.64 to $0.67.",
          "GAAP from continuing operations",
          adj=[3.85, 3.95], adj_row="Forecasted Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) 1 | 0.82 | 0.85 | 3.85 | 3.95",
          gaap_row="Forecasted Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 0.64 | 0.67 | 3.13 | 3.23")
    guide(2017, "DH74", "Q1 2017", [3.13, 3.23],
          "For the full year 2017, the Company anticipates that diluted net earnings per share will be in the range of $3.13 to $3.23, and continues to expect its non-GAAP adjusted diluted net earnings per share to be in the range of $3.85 to $3.95.",
          "For the second quarter of 2017, the Company anticipates that diluted net earnings per share will be in the range of $0.77 to $0.80 and non-GAAP adjusted diluted net earnings per share will be in the range of $0.95 to $0.98.",
          "GAAP from continuing operations", adj=[3.85, 3.95],
          adj_row="Forecasted Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) 1 | 0.95 | 0.98 | 3.85 | 3.95",
          gaap_row="Forecasted Diluted Net Earnings Per Share from Continuing Operations (GAAP) 1 | 0.77 | 0.80 | 3.13 | 3.23")
    guide(2017, "DH76", "Q2 2017", [3.16, 3.23], "For the full year 2017, the Company anticipates that diluted net earnings per share will be in the range of $3.16 to $3.23.",
          "For the third quarter of 2017, the Company anticipates that diluted net earnings per share will be in the range of $0.74 to $0.78 and non-GAAP adjusted diluted net earnings per share will be in the range of $0.92 to $0.96.",
          "GAAP from continuing operations, the quarter's restructuring and impairment charges in", adj=[3.90, 3.97],
          adj_row="Forecasted Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) 1 | 0.92 | 0.96 | 3.90 | 3.97",
          gaap_row="Forecasted Diluted Net Earnings Per Share from Continuing Operations (GAAP) 1 | 0.74 | 0.78 | 3.16 | 3.23")
    guide(2017, "DH77", "Q3 2017", [3.23, 3.27], "For the full year 2017, the Company anticipates that diluted net earnings per share will be in the range of $3.23 to $3.27.",
          "For the fourth quarter of 2017, the Company anticipates that diluted net earnings per share will be in the range of $0.94 to $0.98 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.12 to $1.16.",
          "GAAP from continuing operations", adj=[3.96, 4.00],
          adj_row="Forecasted Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) 1 | 1.12 | 1.16 | 3.96 | 4.00",
          gaap_row="Forecasted Diluted Net Earnings Per Share from Continuing Operations (GAAP) 1 | 0.94 | 0.98 | 3.23 | 3.27")
    RG = []
    for fy, sid, q, rng, quote_ in [
            (2014, "DH48", "Q4 2013", [2.0, 4.0], "The Company reaffirms full year 2014 diluted net earnings per share guidance of $3.60 to $3.75 "
                                                   "with core revenue expected to grow between 2% and 4%."),
            (2015, "DH55", "Q4 2014", [3.0, 4.0], "Core revenue for the full year 2015 is anticipated to grow between 3% and 4%.")]:
        RG.append({"fy": fy, "published": SRC[sid][0], "source": sid, "doc": f"{q} release", "quote": need(sid, quote_), "core_range": rng,
                   "note": ("the fiscal year's core revenue growth range (Danaher's organic measure, the basis of the prints' core growth): "
                            "method r2's fiscal-year revenue guide, ahead of the latest quarter (the MMM and PG organic rule)")})

    # the one-off test (the AAPL FY2002 test and its mirror) on each year's listed items, net after tax ($ millions): 2013-2014 GAAP less
    # adjusted net earnings per share times the diluted shares; 2015-2016 the after-tax amounts the footnotes state, amortization left out
    need("DH64", "Fair value adjustments to inventory ($20 million pre-tax, $15 million after-tax) incurred in the three months ended April 3, 2015")
    need("DH64", "Costs incurred in the three months ($15 million pre-tax, $9 million after-tax) and year ($23 million pre-tax, $16 million after-tax) ended December 31, 2015 related to preparation for Danaher's 2016 separation")
    need("DH64", "in each case related to the acquisition of Pall Corporation and incurred in the year ended December 31, 2015 ($107 million pre-tax, $84 million after-tax)")
    need("DH64", "Discrete income tax gains net of discrete income tax charges incurred in the three months ($29 million) and the year ($45 million) ended December 31, 2015")
    need("DH64", "Gain on sale of marketable securities in the year ended December 31, 2015 ($12 million pre-tax, $8 million after-tax)")
    for x in ("Charge for early extinguishment of borrowings ($179 million pretax as presented in this line item, $112 million after-tax)",
              "Gains on resolution of acquisition-related matters ($18 million pretax is presented in this line item, $14 million after-tax)",
              "Gain on sales of investments in the year ended December 31, 2016 ($223 million pretax as presented in this line item, $140 million after-tax)",
              "Acquisition-related transaction costs deemed significant ($12 million pretax as presented in this line item, $9 million after-tax), change in control payments and restructuring costs ($49 million pretax as presented in this line item, $30 million after-tax), and fair value adjustments to inventory and deferred revenue ($23 million pretax as presented in this line item, $14 million after-tax)",
              "Discrete income tax gains net of discrete income tax charges and Fortive Corporation separation-related tax costs related to repatriation of earnings and legal entity realignments incurred in the year ended December 31, 2016 ($91 million)"):
        need("DH72", x)
    tests = [(2013, "DH48", "; ".join(items13), round((3.42 - 3.80) * 711.0, 1), 2695.0,
              "the Apex and Align gains and tax items against the impairment"),
             (2014, "DH55", "; ".join(items14), round((3.68 - 3.63) * 716.1, 1), 2598.4,
              "the tax items, the restructuring in excess of budget and the Nobel Biocare costs against the securities and product line gains"),
             (2015, "DH64", "Nobel Biocare inventory $15M, Pall costs $84M, separation costs $16M, securities gain $(8)M, discrete tax items $(45)M (after tax)",
              15 + 84 + 16 - 8 - 45, 2598.7, "the acquisition and separation costs against the securities gain and tax items"),
             (2016, "DH72", "debt extinguishment $112M, Cepheid costs $9M + $30M + $14M against the acquisition matters $(14)M, the securities "
                            "gain $(140)M and net discrete tax items $(91)M (after tax)",
              112 + 9 + 30 + 14 - 14 - 140 - 91, 2153.4, "the securities gain and tax items against the debt charge and Cepheid costs")]
    one_off = []
    for fy, sid, items, net, gaap_m, what in tests:
        base_ = gaap_m + net                    # the year without them
        assert abs(net) < base_ / 2, fy         # neither test is met
        one_off.append({"fy": fy, "source": sid, "item": items, "items_m": round(net, 1), "income_m": round(base_, 1),
                        "verdict": f"kept ({what}: net ${abs(net):,.1f}M of {'charges' if net > 0 else 'benefits'} after tax against "
                                   f"${base_:,.1f}M without them; under half)"})

    # the Fortive distribution: Yahoo's 1319:1000 factor of 2016-07-05 (the first trading day without Fortive)
    dist_terms = need("DH67", "In the distribution, each Danaher stockholder as of the Record Date will receive one share of Fortive common stock "
                              "for every two shares of Danaher common stock held as of the")
    dist_date = need("DH67", "which is expected to occur on July 2, 2016 (the “Distribution Date”)")
    dist_done = need("DH68", "The Distribution was completed effective as of 12:01 a.m. on July 2, 2016.")
    distributions = [{"effective": "2016-07-05", "yahoo_factor": 1.319, "source": "DH67", "kind": "spin-off", "completed_source": "DH68",
                      "note": (f"the spin-off of Fortive Corporation: '{dist_terms} Record Date' (the distribution date '{dist_date}'; 8-K "
                               "accepted 2016-06-01 16:16 ET, after the close, DH67); Yahoo books it as a 1319:1000 split on 2016-07-05, the "
                               "first trading day without Fortive; it is not a split, so from that date its factor is undone for the days "
                               "before it and prices stay as traded (the window's days before it with Fortive, the SO Mirant, OKE ONE Gas, "
                               "HON, WMB, IBM and DTE reading); per-share facts are not restated, and the history keeps Fortive until a "
                               "filing restates it"),
                      "completed_note": f"completed: '{dist_done}' (8-K of 2016-07-08, DH68)"}]

    text_only = {
        "DH47_outlook_8k": ("the 8-K of 2014-01-14 (Item 2.02): '" + need("DH47", "Mr. Culp will communicate that the Company’s fourth quarter "
                            "2013 adjusted diluted net earnings per share and core revenue growth is anticipated to be approximately at the high "
                            "end of the previously announced guidance.") + "' (words for a quarter just ended, the range given on a call: no "
                            "field; superseded by the Q4 2013 release)"),
        "DH52_netscout_q3": ("the 8-K of 2014-10-14 (Items 2.02 and 8.01): the Communications business to combine with NetScout in a Reverse "
                             "Morris Trust transaction (pending: text), and '" + need("DH52", "Danaher also anticipates adjusted diluted net "
                             "earnings per share of approximately $0.90 and core revenue growth of approximately 3% for the third quarter 2014.")
                             + "' (an estimate for the quarter just ended; read by the TMO rule as that quarter's revenue guide it gives 3%, "
                             "the same as the FY2014 core revenue range's midpoint that BASE reads on the two dates before the Q3 2014 "
                             "release, so no field differs; the EPS estimate is display only)"),
        "DH54_jpm_2015": ("the 8-K of 2015-01-13 (Item 2.02, conference slides): '" + need("DH54", "Adjusted EPS guidance range of $4.35-$4.45")
                          + "' and '" + need("DH54", "Anticipate core revenue growth of 3-4%") + "' for 2015, a year not yet current on "
                          "2015-01-13 to 2015-01-26 (the FY2014 print came on 2015-01-27); the adjusted range removes amortization (the "
                          "Q4 2014 release's forecast table), so it would give no field in any case"),
        "DH58_pall_separation": ("the 8-K of 2015-05-13: the Pall merger agreement ($127.20 a share in cash; pending until 2015-08-31) and "
                                 "'" + need("DH58", "On May 13, 2015, Danaher issued another press release to announce an intention to "
                                 "separate Danaher into two independent, publicly traded companies.") + "' (an intention: text)"),
        "DH60_pall": "Pall in the figures from its 2015-08-31 completion as published; the 8-K/A of 2015-11-05's pro forma statements unused",
        "netscout_splitoff": ("the Communications business was split off on 2015-07-14 by an exchange offer ('" + need("DH59", "as 26 million "
                              "shares of Danaher common stock were tendered to Danaher in exchange for the Communications Business before it "
                              "was merged with NetScout Systems, Inc.") + "'): an exchange, not a pro rata distribution, so Yahoo records no "
                              "factor (the PG Folgers rule); the shares reach the models through the diluted counts"),
        "DH63_outlook_8k": ("the 8-K of 2016-01-12 (Item 2.02): '" + need("DH63", "Mr. Joyce will communicate that Danaher’s fourth quarter 2015 "
                            "adjusted diluted net earnings per share is expected to be approximately at the mid-point of the Company’s "
                            "previously announced guidance.") + "' (words for a quarter just ended; exhibit 99.2's post-separation "
                            "revenue is pro forma and its 'MSD organic revenue growth anticipated' words: no field)"),
        "DH71_jpm_2016": ("the 8-K of 2017-01-10 (Item 2.02, conference slides): 2016 estimates for the year just ended, '~$17B REVENUE' and, "
                          "in the 8-K's free cash flow reconciliation, '" + need("DH71", "Estimated Net Earnings from Continuing Operations "
                          "(GAAP) | 2.1") + "' ($ billions, one decimal): an approximation stated within a cash conversion ratio, not an EPS "
                          "or earnings guide, so no field (over the Q3 2016 print's 701.3 million diluted shares it would be about $2.99, "
                          "above the Q3 2016 range's $2.86-2.90 that stands on 2017-01-13 to 2017-01-27)"),
        "fortive_pro_forma": ("the 8-K of 2016-07-08's Article 11 pro forma statements (exhibit 99.2) and the Q2 2016 release's exhibit 99.2 "
                              "(pro forma and non-GAAP adjusted pro forma 2013-2016 without Fortive) are pro forma: unused"),
        "cepheid": "Cepheid (completed 2016-11-04) in the figures from Q4 2016 as published",
        "statements_8k_2017": (f"the 8-K of 2017-06-19: {unchanged17} (the rows the models read asserted equal: no vintage)"),
        "outlook_words_10k": ("each 10-K's MD&A expects sales from existing businesses to grow in the coming year in words (the FY2015 10-K: '"
                              + need("DH65", "the Company expects sales from existing businesses to continue to grow on a year-over-year basis "
                                             "during 2016 at a level in line with the growth levels experienced in 2015") + "'): no field"),
        "pending_dividend_words": "no release states a dividend rate; each vintage's Item 6 dividends declared per share",
    }

    # ── assemble, asserting every earlier fact is unchanged ──
    for k, s in sources.items():
        assert START <= s["published"] <= CUT, k
    f["sources"].update(sources)
    f["history_vintages"] += vintages
    f["prints"] += prints
    f["guides"] += G
    f["rev_guides"] = RG
    f["distributions"] = distributions
    f["one_off_tests"] += one_off
    f["text_only"].update(text_only)
    f["no_guide_1417"] = {"note": ("from 2014-01-01 to 2017-12-31 each release states the year's EPS range (GAAP to the Q3 2014 release; from "
                                   "the Q4 2014 release a forecast table with the GAAP range beside the adjusted range, which also removes the "
                                   "amortization of acquisition-related intangible assets) and the next quarter's; the Q4 2013 and Q4 2014 "
                                   "releases state the year's core revenue growth range; no filing of the range guides a margin in numbers"),
                          "amort_quote": amort15}
    f["adjusted_limitation_1417"] = lim
    f["_doc"] = old["_doc"].replace("and gen_dhr_1013.py (2010-2013) from the filings",
                                    "gen_dhr_1013.py (2010-2013) and gen_dhr_1417.py (2014-2017) from the filings")
    assert f["_doc"] != old["_doc"]
    for k in old:
        if k == "_doc":
            continue
        if isinstance(old[k], list):
            assert f[k][:len(old[k])] == old[k], k
        elif isinstance(old[k], dict):
            assert all(f[k][kk] == vv for kk, vv in old[k].items()), k
        else:
            assert f[k] == old[k], k
    out = a.out or OUT
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(f, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(D, "checklist_dhr_1417.json"), "w", encoding="utf-8") as fh:
        cl = {}
        for c in CHECK:
            cl.setdefault(os.path.join(D, c["file"]), []).append(c["text"])
        json.dump(cl, fh, ensure_ascii=False, indent=1)
    print(f"{out}: +{len(sources)} sources, +{len(vintages)} vintages, +{len(prints)} prints, +{len(G)} guides, +{len(RG)} revenue guides; "
          f"{len(CHECK)} quotations")
    for v in vintages:
        print(f"  vintage {v['published']}: EPS {v['eps_normalized']}")
    for p in prints:
        print(f"  {p['quarter']} {p['published']}: sales {p['sales_pct']:+.1f}% core {p['organic_pct']:+g} eps {p['eps_q']} ({p['eps_pct']:+.1f}%) "
              f"opm {p['opm_bp']:+.0f}bp nm {p['nm_bp']:+.0f}bp")


if __name__ == "__main__":
    main()
