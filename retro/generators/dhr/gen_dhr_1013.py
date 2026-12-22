#!/usr/bin/env python3
"""
Extend retro/facts/DHR.json (Danaher Corporation, NYSE: DHR, CIK 313616) with 2010-2013: filings accepted 2009-12-20 to 2013-12-31,
asserting every earlier fact unchanged. Same discipline as gen_dhr.py: every figure is typed once beside the row (or plain-text snippet)
that holds it and the script asserts the row is in its filing (whitespace collapsed); every rate, margin and change is computed here;
every quotation is written to the verbatim checklist. Nothing accepted after 2013-12-31 is read.

    python3 retro/tools/edgar.py index 313616 <dir>
    python3 retro/tools/edgar.py fetch 313616 <dir> --from 2009-12-20 --to 2014-01-31 --forms 8-K 8-K/A 10-K 10-K/A
    python3 -I retro/generators/dhr/gen_dhr_1013.py --filings <dir> [--facts-in <2008-2009 sheet>]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dhr_1013.json

--facts-in is the 2008-2009 sheet gen_dhr.py writes (default: retro/facts/DHR.json, which must then hold 2008-2009 only). What the batch
reads and decides is in retro/README.md, "DHR 2010-2013". Later batches append with their own generator (gen_dhr_1417.py and on).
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
START, CUT, SPLIT = "2010-01-01", "2013-12-31", "2010-06-14"

R = lambda acc, doc: f"eightk/{acc}/{doc}"
K = lambda acc, doc: f"tenk/{acc}/{doc}"
# id: (published, filed, title, accession, document, supports)
SRC = {
    "DH24": ("2010-01-28", "accepted 2010-01-27 17:38 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q4 2009 earnings release (8-K, exhibit 99.1)", "0001193125-10-014423",
             R("0001193125-10-014423", "EX-99.1__dex991.rows.txt"), "the Q4 2009 print and FY2009 actuals; FY2009 adjusted EPS $3.53"),
    "DH25": ("2010-02-25", "accepted 2010-02-24 16:48 ET (after the close), so dated the next trading day",
             "Danaher Corporation FY2009 10-K", "0001193125-10-038977", K("0001193125-10-038977", "10-K__d10k.rows.txt"),
             "Item 6 (2005-2009), the statements, segments, risk factors"),
    "DH26": ("2010-04-22", "accepted 2010-04-21 17:40 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q1 2010 earnings release (8-K, exhibit 99.1)", "0001193125-10-089051",
             R("0001193125-10-089051", "EX-99.1__dex991.rows.txt"), "the Q1 2010 print"),
    "DH27": ("2010-07-22", "accepted 2010-07-21 17:49 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q2 2010 earnings release (8-K, exhibit 99.1)", "0001193125-10-162943",
             R("0001193125-10-162943", "EX-99.1__dex991.rows.txt"), "the Q2 2010 print (per share after the 2010 split)"),
    "DH28": ("2010-10-21", "accepted 2010-10-20 17:41 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q3 2010 earnings release (8-K, exhibit 99.1)", "0001193125-10-232793",
             R("0001193125-10-232793", "EX-99.1__dex991.rows.txt"), "the Q3 2010 print"),
    "DH29": ("2011-01-27", "accepted 2011-01-26 17:38 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q4 2010 earnings release (8-K, exhibit 99.1)", "0001193125-11-014957",
             R("0001193125-11-014957", "EX-99.1__dex991.rows.txt"),
             "the Q4 2010 print and FY2010 actuals; FY2010 and FY2009 adjusted EPS ($2.31, $1.77)"),
    "DH30": ("2011-02-24", "accepted 2011-02-24 07:23 ET (before the open)", "Danaher Corporation FY2010 10-K", "0001193125-11-044412",
             K("0001193125-11-044412", "10-K__d10k.rows.txt"), "Item 6 (2006-2010), the statements, segments, risk factors"),
    "DH31": ("2011-04-21", "accepted 2011-04-20 18:25 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q1 2011 earnings release (8-K, exhibit 99.1)", "0001193125-11-103981",
             R("0001193125-11-103981", "EX-99.1__dex991.rows.txt"), "the Q1 2011 print (Pacific Scientific Aerospace discontinued)"),
    "DH32": ("2011-04-21", "accepted 2011-04-21 08:59 ET (before the open)",
             "Danaher Corporation 8-K updating the FY2010 10-K's Item 8 for the Pacific Scientific Aerospace business (discontinued)",
             "0001193125-11-104590", R("0001193125-11-104590", "EX-99.1__dex991.rows.txt"),
             "the recast vintage: 2008-2010 from continuing operations (statements of earnings, cash flows, segments)"),
    "DH33": ("2011-07-21", "accepted 2011-07-20 17:59 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q2 2011 earnings release (8-K, exhibit 99.1)", "0001193125-11-192626",
             R("0001193125-11-192626", "EX-99.1__dex991.rows.txt"), "the Q2 2011 print"),
    "DH34": ("2011-10-20", "accepted 2011-10-19 17:41 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q3 2011 earnings release (8-K, exhibit 99.1)", "0001193125-11-275040",
             R("0001193125-11-275040", "EX-99.1__d245491dex991.rows.txt"), "the Q3 2011 print"),
    "DH35": ("2012-01-31", "accepted 2012-01-30 19:19 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q4 2011 earnings release (8-K, exhibit 99.1)", "0001193125-12-030121",
             R("0001193125-12-030121", "EX-99.1__d292062dex991.rows.txt"),
             "the Q4 2011 print and FY2011 actuals; FY2011 and FY2010 adjusted EPS from continuing operations ($2.83, $2.20); the FY2012 guide"),
    "DH36": ("2012-02-24", "accepted 2012-02-24 07:39 ET (before the open)", "Danaher Corporation FY2011 10-K", "0001193125-12-076756",
             K("0001193125-12-076756", "10-K__d257309d10k.rows.txt"), "Item 6 (2007-2011), the statements, segments, risk factors"),
    "DH37": ("2012-04-19", "accepted 2012-04-18 17:39 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q1 2012 earnings release (8-K, exhibit 99.1)", "0001193125-12-168642",
             R("0001193125-12-168642", "EX-99.1__d336946dex991.rows.txt"), "the Q1 2012 print and FY2012 guide"),
    "DH38": ("2012-07-19", "accepted 2012-07-18 17:37 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q2 2012 earnings release (8-K, exhibit 99.1)", "0001193125-12-306311",
             R("0001193125-12-306311", "EX-99.1__d384687dex991.rows.txt"), "the Q2 2012 print and FY2012 guide"),
    "DH39": ("2012-10-18", "accepted 2012-10-17 17:49 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q3 2012 earnings release (8-K, exhibit 99.1)", "0001193125-12-426216",
             R("0001193125-12-426216", "EX-99.1__d423130dex991.rows.txt"), "the Q3 2012 print and FY2012 guide"),
    "DH40": ("2013-01-09", "accepted 2013-01-08 20:05 ET (after the close), so dated the next trading day",
             "Danaher Corporation 8-K of 2013-01-09 (Item 2.02, exhibit 99.1: the chief executive to comment on the outlook)",
             "0001193125-13-007238", R("0001193125-13-007238", "EX-99.1__d464701dex991.rows.txt"),
             "text only: Q4 2012 EPS anticipated above the high end of a range"),
    "DH41": ("2013-01-29", "accepted 2013-01-28 18:24 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q4 2012 earnings release (8-K, exhibit 99.1)", "0001193125-13-026534",
             R("0001193125-13-026534", "EX-99.1__d475310dex991.rows.txt"), "the Q4 2012 print and FY2012 actuals; the FY2013 guide"),
    "DH42": ("2013-02-22", "accepted 2013-02-22 08:11 ET (before the open)", "Danaher Corporation FY2012 10-K", "0000313616-13-000026",
             K("0000313616-13-000026", "10-K__dhr-20121231x10xk.rows.txt"), "Item 6 (2008-2012), the statements, segments, risk factors"),
    "DH43": ("2013-04-18", "accepted 2013-04-17 17:58 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q1 2013 earnings release (8-K, exhibit 99.1)", "0001193125-13-159064",
             R("0001193125-13-159064", "EX-99.1__d523339dex991.rows.txt"), "the Q1 2013 print and FY2013 guide"),
    "DH44": ("2013-07-11", "accepted 2013-07-10 16:35 ET (after the close), so dated the next trading day",
             "Danaher Corporation 8-K of 2013-07-10 (Item 2.02, exhibits 99.1 and 99.2: comments on the second quarter of 2013)",
             "0001193125-13-287303", R("0001193125-13-287303", "EX-99.1__d565997dex991.rows.txt"),
             "text only: Q2 2013 EPS and core growth anticipated slightly above the high end of ranges"),
    "DH45": ("2013-07-18", "accepted 2013-07-17 18:00 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q2 2013 earnings release (8-K, exhibit 99.1)", "0000313616-13-000086",
             R("0000313616-13-000086", "EX-99.1__dhr-2013628xex991.rows.txt"), "the Q2 2013 print and FY2013 guide"),
    "DH46": ("2013-10-17", "accepted 2013-10-16 18:10 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q3 2013 earnings release (8-K, exhibit 99.1)", "0000313616-13-000124",
             R("0000313616-13-000124", "EX-99.1__dhr-2013927xex991.rows.txt"), "the Q3 2013 print and FY2013 guide"),
}
SPLIT_SRC = {"DHS3": ("2010-06-14", "Yahoo Finance's DHR split record (2:1 on 2010-06-14); the Q2 2010 and later releases and 10-Ks state "
                      "per-share figures after it", "https://finance.yahoo.com/quote/DHR/history",
                      "the 2010 two-for-one split (per-share figures published before it halved, share counts doubled)")}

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
    assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
    f = copy.deepcopy(old)
    sources = {k: {"published": v[0], "filed": v[1], "title": v[2], "url": A + v[3].replace("-", "") + "/" + v[3] + ".txt",
                   "supports": v[5]} for k, v in SRC.items()}
    sources.update({k: {"published": v[0], "filed": "price data", "title": v[1], "url": v[2], "supports": v[3]}
                    for k, v in SPLIT_SRC.items()})
    pub = lambda sid: (old["sources"].get(sid) or sources[sid])["published"]

    # ── annual EPS, sales, operating profit (each 10-K's Item 6; the recast 8-K's statements) ──
    need("DH25", "Sales | 11,184,938 | 12,697,456 | 11,025,917 | 9,466,056 | 7,871,498")
    need("DH25", "Operating Profit | 1,542,476 | 1,869,477 | 1,740,709 | 1,500,210 | 1,247,575")
    need("DH25", "Diluted | 3.46 | 3.95 | 3.72 | 3.44 | 2.72")
    need("DH25", "Dividends per share | 0.13 | 0.12 | 0.11 | 0.08 | 0.07")
    need("DH30", "Sales | 13,202,602 | 11,184,938 | 12,697,456 | 11,025,917 | 9,466,056")
    need("DH30", "Operating Profit | 2,166,374 | 1,542,476 | 1,869,477 | 1,740,709 | 1,500,210")
    need("DH30", "Diluted | 2.64 | (a) | 1.73 | 1.98 | 1.86 | 1.72")
    need("DH30", "Dividends per share | 0.08 | 0.06 | 0.06 | 0.05 | 0.04")
    need("DH32", "Sales | 12,825,843 | 10,795,468 | 12,262,604")
    need("DH32", "Operating profit | 2,096,695 | 1,481,584 | 1,787,457")
    need("DH32", "Diluted | 2.58 | 1.67 | 1.90")
    need("DH36", "Sales | 16,090,540 | 12,550,033 | 10,516,681 | 11,980,633 | 10,358,275")
    need("DH36", "Operating profit | 2,617,226 | 2,049,620 | 1,439,682 | 1,758,058 | 1,635,786")
    need("DH36", "Diluted | 2.77 | 2.53 | (b) | 1.63 | 1.87 | 1.75")
    need("DH36", "Dividends per share | 0.09 | 0.08 | 0.06 | 0.06 | 0.05")
    need("DH42", "Sales | 18,260.4 | 16,090.5 | 12,550.0 | 10,516.7 | 11,980.6")
    need("DH42", "Operating profit | 3,165.1 | 2,617.2 | 2,049.6 | 1,439.7 | 1,758.1")
    need("DH42", "Diluted | 3.23 | 2.77 | 2.53 | (c) | 1.63 | 1.87")
    need("DH42", "Dividends per share | 0.13 | 0.09 | 0.08 | 0.06 | 0.06")
    # adjusted EPS as each release reconciles the year (the ACN rule)
    adj09 = need("DH24", "Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 1.12 | 1.11 | 0.9% | 3.53 | 4.23 | -16.5%")
    adj10 = need("DH29", "Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 0.67 | 0.56 | 19.6% | 2.31 | 1.77 | 30.5%")
    adj11 = need("DH35", "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 0.81 | 0.64 | 26.6% | 2.83 | 2.20 | 28.6%")
    gaap10 = need("DH29", "Net Earnings Per Diluted Share (GAAP) | 0.69 | 0.40 | 72.5% | 2.64 | 1.73 | 52.6%")
    gaap11 = need("DH35", "Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 0.79 | 0.66 | 19.7% | 2.77 | 2.53 | 9.5%")
    items09 = [need("DH24", x) for x in ("Additional Restructurings | 0.28 | 0.18 | 0.43 | 0.18", "Acquisition Related Costs | 0.04 | 0.01 | 0.09 | 0.13",
                                         "Align Settlement Gain | — | — | (0.16) | —", "Discrete Income Tax Items | — | — | (0.29) | (0.03)")]
    items10 = [need("DH29", x) for x in ("Acquisition Related Costs | 0.01 | 0.02 | 0.07 | 0.05", "Joint Venture Gain | — | — | (0.34) | —",
                                         "Income Tax Items | (0.03) | — | (0.06) | (0.15)", "Additional Restructurings | — | 0.14 | — | 0.22")]
    items11 = [need("DH35", x) for x in ("Acquisition Related Costs | 0.02 | 0.01 | 0.18 | 0.07", "Loss on Early Extinguishment of Debt | — | — | 0.03 | —",
                                         "Joint Venture Gain | — | — | — | (0.34)", "Income Tax Items | — | (0.03) | (0.14) | (0.06)")]
    lim = need("DH24", "These items have been excluded from the non-GAAP measures because items of this nature and/or size occur with "
                       "inconsistent frequency, for reasons that may be unrelated to Danaher’s commercial performance during the period "
                       "and/or we believe are not indicative of Danaher’s ongoing operating costs or gains in a given period.")
    need("DH41", "Net earnings for the full year 2012 were $2.3 billion, or $3.23 per share on a diluted basis, compared with net earnings "
                 "of $1.9 billion, or $2.77 per share on a diluted basis for the full year 2011.")

    # ── statements: pre-tax income, income taxes, operating cash flow, capital spending ──
    for sid, rows in {
        "DH25": ["Earnings from continuing operations before income taxes | 1,424,854 | 1,749,307 | 1,637,099",
                 "Income taxes | (273,150) | (431,676) | (423,101)",
                 "Total operating cash flows from continuing operations | 1,800,834 | 1,859,029 | 1,699,308",
                 "Payments for additions to property, plant and equipment | (188,547) | (193,783) | (162,071)",
                 "Diluted | 335,742 | 335,863 | 329,459"],
        "DH30": ["Earnings before income taxes | 2,342,705 | 1,424,854 | 1,749,307", "Income taxes | (549,705) | (273,150) | (431,676)",
                 "Net cash flows from operating activities | 2,084,351 | 1,800,834 | 1,859,029",
                 "Payments for additions to property, plant and equipment | (217,328) | (188,547) | (193,783)",
                 "Diluted | 683,275 | 671,484 | 671,726"],
        "DH32": ["Earnings from continuing operations before income taxes | 2,275,507 | 1,366,842 | 1,670,991",
                 "Income taxes | (527,460) | (253,291) | (404,496)",
                 "Total operating cash flows from continuing operations | 2,026,753 | 1,743,419 | 1,797,895",
                 "Payments for additions to property, plant and equipment | (210,199) | (180,891) | (187,116)",
                 "Diluted | 683,275 | 671,484 | 671,726"],
        "DH36": ["Earnings from continuing operations before income taxes | 2,447,849 | 2,229,559 | 1,326,062",
                 "Income taxes | (512,562) | (511,376) | (239,018)",
                 "Total operating cash provided by continuing operations | 2,732,036 | 2,018,698 | 1,722,838",
                 "Payments for additions to property, plant and equipment | (334,471) | (191,110) | (175,438)",
                 "Diluted | 701,191 | 683,275 | 671,484"],
        "DH42": ["Earnings from continuing operations before income taxes | 3,010.8 | 2,447.8 | 2,229.6",
                 "Income taxes | (711.5) | (512.5) | (511.4)",
                 "Total operating cash provided by continuing operations | 3,502.1 | 2,732.1 | 2,018.7",
                 "Payments for additions to property, plant and equipment | (458.3) | (334.5) | (191.1)",
                 "Diluted | 713.1 | 701.2 | 683.3"]}.items():
        for r in rows:
            need(sid, r)

    # segments ($ thousands to FY2009, then $ millions), current year and prior year
    seg09 = [("Professional Instrumentation", need("DH25", "Professional Instrumentation | 4,330,695 | 4,860,764 | 3,537,912"), 4330.695, 4860.764),
             ("Medical Technologies", need("DH25", "Medical Technologies | 3,141,916 | 3,277,026 | 2,997,986"), 3141.916, 3277.026),
             ("Industrial Technologies", need("DH25", "Industrial Technologies | 2,658,041 | 3,265,451 | 3,153,377"), 2658.041, 3265.451),
             ("Tools & Components", need("DH25", "Tools & Components | 1,054,286 | 1,294,215 | 1,336,642"), 1054.286, 1294.215)]
    apex = "Businesses contributed to Apex joint venture"
    seg10 = [("Industrial Technologies", need("DH30", "Industrial Technologies | 3,193.2 | 2,795.1 | 3,471.0"), 3193.2, 2795.1),
             ("Test & Measurement", need("DH30", "Test & Measurement | 2,832.9 | 2,221.3 | 2,805.0"), 2832.9, 2221.3),
             ("Environmental", need("DH30", "Environmental | 2,738.0 | 2,418.7 | 2,413.2"), 2738.0, 2418.7),
             ("Life Sciences & Diagnostics", need("DH30", "Life Sciences & Diagnostics | 2,298.3 | 1,484.9 | 1,481.5"), 2298.3, 1484.9),
             ("Dental", need("DH30", "Dental | 1,824.6 | 1,657.0 | 1,795.5"), 1824.6, 1657.0),
             (apex, need("DH30", f"{apex} | 315.6 | 607.9 | 731.3"), 315.6, 607.9)]
    seg10r = [("Test & Measurement", need("DH32", "Test & Measurement | 2,832.9 | 2,221.3 | 2,805.0"), 2832.9, 2221.3),
              ("Industrial Technologies", need("DH32", "Industrial Technologies | 2,816.4 | 2,405.7 | 3,036.1"), 2816.4, 2405.7),
              ("Environmental", need("DH32", "Environmental | 2,738.0 | 2,418.7 | 2,413.2"), 2738.0, 2418.7),
              ("Life Sciences & Diagnostics", need("DH32", "Life Sciences & Diagnostics | 2,298.3 | 1,484.9 | 1,481.5"), 2298.3, 1484.9),
              ("Dental", need("DH32", "Dental | 1,824.6 | 1,657.0 | 1,795.5"), 1824.6, 1657.0),
              (apex, need("DH32", "Businesses contributed to Apex joint venture attributable to periods prior to contribution | 315.6 | 607.9 | 731.3"),
               315.6, 607.9)]
    seg11 = [("Life Sciences & Diagnostics", need("DH36", "Life Sciences & Diagnostics | 4,627.4 | 2,298.3 | 1,484.9"), 4627.4, 2298.3),
             ("Test & Measurement", need("DH36", "Test & Measurement | 3,390.9 | 2,832.9 | 2,221.3"), 3390.9, 2832.9),
             ("Industrial Technologies", need("DH36", "Industrial Technologies | 3,121.4 | 2,540.6 | 2,126.9"), 3121.4, 2540.6),
             ("Environmental", need("DH36", "Environmental | 2,939.6 | 2,738.0 | 2,418.7"), 2939.6, 2738.0),
             ("Dental", need("DH36", "Dental | 2,011.2 | 1,824.6 | 1,657.0"), 2011.2, 1824.6)]
    need("DH36", f"{apex} | — | 315.6 | 607.9")
    seg12 = [("Life Sciences & Diagnostics", need("DH42", "Life Sciences & Diagnostics | 6,485.1 | 4,627.4 | 2,298.3"), 6485.1, 4627.4),
             ("Test & Measurement", need("DH42", "Test & Measurement | 3,381.0 | 3,390.9 | 2,832.9"), 3381.0, 3390.9),
             ("Industrial Technologies", need("DH42", "Industrial Technologies | 3,307.9 | 3,121.4 | 2,540.6"), 3307.9, 3121.4),
             ("Environmental", need("DH42", "Environmental | 3,063.5 | 2,939.6 | 2,738.0"), 3063.5, 2939.6),
             ("Dental", need("DH42", "Dental | 2,022.9 | 2,011.2 | 1,824.6"), 2022.9, 2011.2)]
    seg = lambda rows: [[n, round(c / 1000, 4), pct(c, p)] for n, _, c, p in rows]

    # company-wide core growth (sales from existing businesses) as each 10-K states it
    core09 = need("DH25", "Sales from existing businesses declined 12% on a year-over-year basis.")
    core10 = need("DH30", "Sales from existing businesses increased 11.5% on a year-over-year basis.")
    core11 = need("DH36", "Sales from existing businesses increased 7.0% on a year-over-year basis.")
    core12 = need("DH42", "Sales from existing businesses contributed 2.5% growth and sales from acquired businesses contributed 13.0% growth "
                          "on a year-over-year basis.")

    # business, risk factors (the kind), buybacks, cloud
    biz09 = need("DH25", "Danaher Corporation (“Danaher,” “Company,” “we,” “us,” “our”) derives its sales from the design, manufacture and "
                         "marketing of professional, medical, industrial, commercial and consumer products, which are typically characterized "
                         "by strong brand names, proprietary technology and major market positions.")
    seg4 = need("DH25", "Our business consists of four segments: Professional Instrumentation, Medical Technologies, Industrial Technologies, and Tools &")
    biz10 = ("Danaher Corporation (“Danaher,” “Company,” “we,” “us,” “our”) designs, manufactures and markets professional, medical, industrial "
             "and commercial products and services, which are typically characterized by strong brand names, innovative technology and major "
             "market positions.")
    seg5 = "Our business consists of five segments: Test & Measurement; Environmental; Life Sciences & Diagnostics; Dental; and Industrial Technologies."
    for sid in ("DH30", "DH36", "DH42"):
        need(sid, "designs, manufactures and markets professional, medical, industrial and commercial products and services, which are "
                  "typically characterized by strong brand names, innovative technology and major market positions.")
    need("DH30", biz10)
    need("DH30", seg5)
    need("DH36", biz10)
    need("DH36", seg5)
    biz12 = need("DH42", "Danaher Corporation designs, manufactures and markets professional, medical, industrial and commercial products and "
                         "services, which are typically characterized by strong brand names, innovative technology and major market positions.")
    seg5_12 = need("DH42", "Our business consists of five segments: Test & Measurement; Environmental; Life Sciences & Diagnostics; Dental and "
                           "Industrial Technologies.")
    cyc09 = need("DH25", "certain of our businesses operate in industries that may experience periodic, cyclical downturns that")
    cyc_h = "Our growth could suffer if the markets into which we sell our products decline, do not grow as anticipated or experience cyclicality."
    cyc_b = "Certain of our businesses operate in industries that may experience periodic, cyclical downturns."
    for sid in ("DH30", "DH36", "DH42"):
        need(sid, cyc_h)
        need(sid, cyc_b)
    buy05 = need("DH25", "On April 21, 2005, the Company’s Board of Directors authorized the repurchase of up to 10 million shares of the Company’s "
                         "common stock from time to time on the open market or in privately negotiated transactions.")
    buy10 = ("On May 11, 2010, the Company’s Board of Directors authorized the repurchase of up to 20 million shares of the Company’s common "
             "stock from time to time on the open market or in privately negotiated transactions")
    for sid in ("DH30", "DH32", "DH36"):
        need(sid, buy10)
    need("DH42", buy10.replace("’", "'"))
    for sid in ("DH25", "DH30", "DH36", "DH42"):
        assert "cloud" not in text(sid).lower(), sid
    jv_q = need("DH30", "Includes $291 million ($232 million after-tax or $0.34 per diluted share) gain on contribution of certain of the "
                        "Company’s hand tool manufacturing and distribution businesses to the Apex Tool Group, LLC joint venture.")

    base = old["history_vintages"][-1]       # the FY2008 10-K vintage: carried years keep their own source and dates
    norm = ("diluted EPS (from continuing operations once a business is discontinued), each year from the latest filing that reports it, "
            "on each year's own publication basis (the 2004 and 2010 splits restated by on_basis); at the company's adjusted diluted EPS "
            "where a filing on the vintage's basis prints the year excluding only the items it lists as one-offs (the ACN rule), GAAP "
            "otherwise; no year meets the AAPL FY2002 test or its mirror (one_off_tests), so the history runs the ten fiscal years to "
            "the latest one")

    def carry(prev, years):
        return ({y: prev["eps_normalized"][y] for y in years}, {y: prev["eps_published"][y] for y in years},
                {y: prev["eps_sources"][y] for y in years}, {y: prev["revenue_usd_b"][y] for y in years},
                {y: prev["diluted_shares_m"][y] for y in years}, {y: prev["shares_published"][y] for y in years})

    def why(biz, segs, doc, cyc):
        return (f"'{biz}' '{segs}' The {doc}'s risk factors say {cyc}, so the kind is CYCLICAL (label only: the class, scenarios and tier "
                "do not depend on it)")

    def vintage(pub_, sids, line, eps, ep, es, rev, sh, sp, label, rev_last, rev_prev, oi_last, pti, tax, ocf, capex, groups, gbasis,
                div, div_note, core, core_note, why_, recast, cash, cloud, extra=None):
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
             "kind": "CYCLICAL", "ocf_b": round(ocf / 1e6, 3), "capex_b": round(capex / 1e6, 3), "fcf_b": round((ocf - capex) / 1e6, 3),
             "fcf_label": label, "cash_return_text": cash.replace("’", "'"), "pe_window_start": None, "recast": recast,
             "cloud_note": cloud}
        v.update(extra or {})
        return v

    line4 = ("Professional Instrumentation, Medical Technologies, Industrial Technologies and Tools & Components: professional, medical, "
             "industrial, commercial and consumer products")
    line5 = ("Test & Measurement, Environmental, Life Sciences & Diagnostics, Dental and Industrial Technologies: professional, medical, "
             "industrial and commercial products and services")
    nocloud = lambda doc: f"the {doc} does not name cloud computing (the word 'cloud' does not occur in it)"
    tail4 = ("Four segments, instruments and medical equipment beside industrial\n  products and hand tools; the bear needs all to fall.")
    tail5 = ("Five segments, test, environmental, life-science, diagnostic and dental\n  instruments beside industrial products; the bear "
             "needs all to fall.")
    div_note = lambda label, d, sid: f"{label} dividends per share as Item 6 states them (${d:g}; no release states a rate)"

    # V5: the FY2009 10-K (2005-2009 from it, the years before from the latest filing that reports each), per share before the 2010 split
    e, ep, es, r, s, sp = carry(base, ["2000", "2001", "2002", "2003", "2004", "2006", "2007"])
    s, sp = carry(base, ["2000", "2001", "2002", "2003", "2004", "2005", "2006"])[4:6]
    v5 = vintage("2010-02-25", ["DH25", "DH24", "DH20", "DH19", "DH15", "DH14", "DH8", "DH7", "DH6", "DH5"], line4,
                 {**e, "2005": 2.72, "2008": 4.23, "2009": 3.53},
                 {**ep, "2005": "2010-02-25", "2008": "2009-01-26", "2009": "2010-01-28"},
                 {**es, "2005": "DH25", "2008": "DH19", "2009": "DH24"},
                 {**r, "2005": 7.871498, "2006": 9.466056, "2007": 11.025917, "2008": 12.697456, "2009": 11.184938},
                 {**s, "2007": 329.459, "2008": 335.863, "2009": 335.742},
                 {**sp, "2007": "2010-02-25", "2008": "2010-02-25", "2009": "2010-02-25"},
                 "FY09", 11184938, 12697456, 1542476, 1424854, 273150, 1800834, 188547, seg(seg09), "2009 sales by segment",
                 0.13, "FY09 dividends per share as Item 6 states them ($0.13 before the 2010 split; no release states a rate)", -12.0, f"the FY2009 10-K: '{core09}'",
                 why(biz09, seg4 + " Components.", "FY2009 10-K", f"'{cyc09} adversely impact demand for the equipment and services that we sell'"),
                 False, buy05, nocloud("FY2009 10-K"),
                 {"key_tail": tail4,
                  "eps_adjusted": {"2006": "adjusted, continuing (DH14; GAAP $3.44)", "2007": "adjusted, continuing (DH19; GAAP $3.72)",
                                   "2008": "adjusted, continuing (DH19; GAAP $3.95)",
                                   "2009": f"adjusted (the Q4 2009 release, DH24: '{adj09}'; GAAP $3.46)"}})
    need("DH25", "adversely impact demand for the equipment and services that we sell.")
    # V6: the FY2010 10-K (2006-2010 from it), per share after the 2010 split
    e, ep, es, r, s, sp = carry(v5, ["2001", "2002", "2003", "2004", "2005", "2006", "2007", "2008"])
    v6 = vintage("2011-02-24", ["DH30", "DH29", "DH25", "DH20", "DH19", "DH15", "DH14", "DH8", "DH7"], line5,
                 {**e, "2009": 1.77, "2010": 2.31},
                 {**ep, "2009": "2011-01-27", "2010": "2011-01-27"},
                 {**es, "2009": "DH29", "2010": "DH29"},
                 {**r, "2006": 9.466056, "2007": 11.025917, "2008": 12.697456, "2009": 11.184938, "2010": 13.202602},
                 {**{y: s[y] for y in s if y != "2008"}, "2008": 671.726, "2009": 671.484, "2010": 683.275},
                 {**{y: sp[y] for y in sp if y != "2008"}, "2008": "2011-02-24", "2009": "2011-02-24", "2010": "2011-02-24"},
                 "FY10", 13202602, 11184938, 2166374, 2342705, 549705, 2084351, 217328, seg(seg10), "2010 sales by segment ($ millions)",
                 0.08, div_note("FY10", 0.08, "DH30"), 11.5, f"the FY2010 10-K: '{core10}'",
                 why(biz10, seg5, "FY2010 10-K", f"'{cyc_h}' and '{cyc_b}'"), False, buy10 + ".", nocloud("FY2010 10-K"),
                 {"key_tail": tail5,
                  "eps_adjusted": {"2006": "adjusted, continuing (DH14; GAAP $3.44 before the 2010 split)",
                                   "2007": "adjusted, continuing (DH19; GAAP $3.72 before the 2010 split)",
                                   "2008": "adjusted, continuing (DH19; GAAP $3.95 before the 2010 split)",
                                   "2009": f"adjusted (the Q4 2010 release, DH29, after the split: '{adj10}'; GAAP $1.73)",
                                   "2010": f"adjusted (DH29, the same row; GAAP $2.64: '{gaap10}', with the Apex joint venture gain: '{jv_q}')"}})
    # V7: the 8-K of 2011-04-21 recasting the FY2010 10-K's Item 8 for the Pacific Scientific Aerospace business (discontinued)
    e, ep, es, r, s, sp = carry(v6, ["2001", "2002", "2003", "2004", "2005", "2006", "2007"])
    v7 = vintage("2011-04-21", ["DH32", "DH30", "DH29", "DH25", "DH20", "DH19", "DH15", "DH14", "DH8", "DH7"], line5,
                 {**e, "2008": 1.90, "2009": 1.67, "2010": 2.58},
                 {**ep, "2008": "2011-04-21", "2009": "2011-04-21", "2010": "2011-04-21"},
                 {**es, "2008": "DH32", "2009": "DH32", "2010": "DH32"},
                 {**r, "2008": 12.262604, "2009": 10.795468, "2010": 12.825843},
                 {**s, "2008": 671.726, "2009": 671.484, "2010": 683.275},
                 {**sp, "2008": "2011-04-21", "2009": "2011-04-21", "2010": "2011-04-21"},
                 "FY10", 12825843, 10795468, 2096695, 2275507, 527460, 2026753, 210199, seg(seg10r),
                 "2010 sales by segment ($ millions), continuing operations", 0.08,
                 "FY10 dividends per share as the FY2010 10-K's Item 6 states them ($0.08; the recast 8-K has no Item 6; no release states a rate)",
                 11.5, f"the FY2010 10-K, with the Pacific Scientific Aerospace business (the recast 8-K has no MD&A): '{core10}'",
                 why(biz10, seg5, "FY2010 10-K", f"'{cyc_h}' and '{cyc_b}'"), True, buy10 + ".", nocloud("FY2010 10-K"),
                 {"key_tail": tail5,
                  "eps_adjusted": {"2006": "adjusted, continuing (DH14; GAAP $3.44 before the 2010 split)",
                                   "2007": "adjusted, continuing (DH19; GAAP $3.72 before the 2010 split)"},
                  "recast_note": ("the 8-K recasts Item 8 only (2008-2010 from continuing operations, the Pacific Scientific Aerospace "
                                  "business discontinued); 2001-2007 are carried from the FY2010 vintage with the business in, a seam as "
                                  "published; 2008-2010 are GAAP from continuing operations, as no filing on this basis public by this "
                                  "vintage's date prints those years' adjusted EPS (FY2010's $2.58 carries the Apex joint venture gain, "
                                  "$0.34 by the FY2010 10-K's footnote)")})
    # V8: the FY2011 10-K (2007-2011 continuing: Pacific Scientific Aerospace, Accu-Sort and Kollmorgen Electro-Optical out)
    e, ep, es, r, s, sp = carry(v7, ["2002", "2003", "2004", "2005", "2006"])
    s8, sp8 = carry(v7, ["2002", "2003", "2004", "2005", "2006", "2007", "2008"])[4:6]
    v8 = vintage("2012-02-24", ["DH36", "DH35", "DH25", "DH20", "DH15", "DH14", "DH8"], line5,
                 {**e, "2007": 1.75, "2008": 1.87, "2009": 1.63, "2010": 2.20, "2011": 2.83},
                 {**ep, "2007": "2012-02-24", "2008": "2012-02-24", "2009": "2012-02-24", "2010": "2012-01-31", "2011": "2012-01-31"},
                 {**es, "2007": "DH36", "2008": "DH36", "2009": "DH36", "2010": "DH35", "2011": "DH35"},
                 {**r, "2007": 10.358275, "2008": 11.980633, "2009": 10.516681, "2010": 12.550033, "2011": 16.090540},
                 {**s8, "2009": 671.484, "2010": 683.275, "2011": 701.191},
                 {**sp8, "2009": "2012-02-24", "2010": "2012-02-24", "2011": "2012-02-24"},
                 "FY11", 16090540, 12550033, 2617226, 2447849, 512562, 2732036, 334471, seg(seg11), "2011 sales by segment ($ millions)",
                 0.09, div_note("FY11", 0.09, "DH36"), 7.0, f"the FY2011 10-K: '{core11}'",
                 why(biz10, seg5, "FY2011 10-K", f"'{cyc_h}' and '{cyc_b}'"), False, buy10 + ".", nocloud("FY2011 10-K"),
                 {"key_tail": tail5,
                  "eps_adjusted": {"2006": "adjusted, continuing (DH14; with the businesses discontinued since, as first published)",
                                   "2010": f"adjusted, continuing (the Q4 2011 release, DH35: '{adj11}'; GAAP $2.53: '{gaap11}')",
                                   "2011": "adjusted, continuing (DH35, the same row; GAAP $2.77)"},
                  "eps_note_0709": ("2007-2009 are GAAP from continuing operations: no filing on this basis public by this vintage's date "
                                    "prints those years' adjusted EPS")})
    # V9: the FY2012 10-K (2008-2012; $ millions)
    e, ep, es, r, s, sp = carry(v8, ["2003", "2004", "2005", "2006", "2007"])
    s9, sp9 = carry(v8, ["2003", "2004", "2005", "2006", "2007", "2008", "2009"])[4:6]
    v9 = vintage("2013-02-22", ["DH42", "DH41", "DH36", "DH35", "DH25", "DH20", "DH15", "DH14"], line5,
                 {**e, "2008": 1.87, "2009": 1.63, "2010": 2.20, "2011": 2.83, "2012": 3.23},
                 {**ep, "2008": "2013-02-22", "2009": "2013-02-22", "2010": "2012-01-31", "2011": "2012-01-31", "2012": "2013-02-22"},
                 {**es, "2008": "DH42", "2009": "DH42", "2010": "DH35", "2011": "DH35", "2012": "DH42"},
                 {**r, "2008": 11.9806, "2009": 10.5167, "2010": 12.55, "2011": 16.0905, "2012": 18.2604},
                 {**s9, "2010": 683.3, "2011": 701.2, "2012": 713.1},
                 {**sp9, "2010": "2013-02-22", "2011": "2013-02-22", "2012": "2013-02-22"},
                 "FY12", 18260400, 16090500, 3165100, 3010800, 711500, 3502100, 458300, seg(seg12), "2012 sales by segment ($ millions)",
                 0.13, div_note("FY12", 0.13, "DH42"), 2.5, f"the FY2012 10-K: '{core12}'",
                 why(biz12, seg5_12, "FY2012 10-K", f"'{cyc_h}' and '{cyc_b}'"), False, buy10 + ".", nocloud("FY2012 10-K"),
                 {"key_tail": tail5,
                  "eps_adjusted": {"2006": "adjusted, continuing (DH14; with the businesses discontinued since, as first published)",
                                   "2010": "adjusted, continuing (DH35; GAAP $2.53)", "2011": "adjusted, continuing (DH35; GAAP $2.77)"},
                  "eps_note_0709": ("2007-2009 and 2012 are GAAP from continuing operations: no filing on this basis public by this "
                                    "vintage's date prints those years' adjusted EPS (the Q4 2012 release prints none for 2012); the "
                                    "10-K's rounded millions replace the earlier exact figures for 2008-2012")})
    vintages = [v5, v6, v7, v8, v9]

    # ── prints: GAAP figures from each release's statement of earnings (continuing operations once a business is discontinued), EPS at
    # the company's adjusted figure where the release reconciles both quarters, core growth as the release states it ──
    P = [
        ("Q4 2009", "DH24", ["Sales | 3,132,892 | 3,176,506 | 11,184,938 | 12,697,456", "Operating profit | 393,714 | 423,651 | 1,542,476 | 1,869,477",
                             "Net earnings | 266,935 | 305,686 | 1,151,704 | 1,317,631", adj09, "Diluted | 338,680 | 333,593 | 335,742 | 335,863",
                             "Core (non-GAAP) | -9.0% | -12.0%"],
         "Core revenues declined 9% in the quarter, compared to the fourth quarter of 2008.",
         dict(rev=3132892, rev0=3176506, oi=393714, oi0=423651, ni=266935, ni0=305686, eps=1.12, eps0=1.11, sh=338680, core=-9.0),
         "adjusted EPS (excluding the additional restructurings and acquisition-related costs; GAAP $0.80 against $0.92)"),
        ("Q1 2010", "DH26", ["Sales | 3,092,220 | 2,627,744", "Operating profit | 433,366 | 340,219", "Net earnings | 300,233 | 237,712",
                             "Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 0.96 | 0.72 | 33.3%", "Diluted | 340,061 | 333,481",
                             "Core (non-GAAP) | 5.5%"],
         "Core revenues increased 5.5% in the quarter compared to the first quarter of 2009.",
         dict(rev=3092220, rev0=2627744, oi=433366, oi0=340219, ni=300233, ni0=237712, eps=0.96, eps0=0.72, sh=340061, core=5.5),
         "adjusted EPS (excluding the acquisition-related costs and discrete income tax items; GAAP $0.89 against $0.72)"),
        ("Q2 2010", "DH27", ["Sales | 3,310,921 | 2,673,609 | 6,403,141 | 5,301,353", "Operating profit | 533,850 | 343,946 | 967,216 | 684,165",
                             "Net earnings | 372,476 | 295,694 | 672,709 | 533,406",
                             "Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 0.56 | 0.40 | 40.0% | 1.04 | 0.76 | 36.8%",
                             "Diluted | 682,338 | 669,080 | 681,230 | 668,020", "Core (non-GAAP) | 14.0%"],
         "Core revenues increased 14% in the quarter compared to the second quarter of 2009.",
         dict(rev=3310921, rev0=2673609, oi=533850, oi0=343946, ni=372476, ni0=295694, eps=0.56, eps0=0.40, sh=682338, core=14.0),
         "adjusted EPS after the 2010 split (excluding the acquisition-related costs; the year-ago quarter its tax items and additional "
         "restructurings; GAAP $0.55 against $0.44)"),
        ("Q3 2010", "DH28", ["Sales | 3,190,193 | 2,750,693 | 9,593,334 | 8,052,046", "Operating profit | 572,650 | 464,597 | 1,539,866 | 1,148,762",
                             "Net earnings | 646,435 | 351,363 | 1,319,144 | 884,769",
                             "Adjusted Net Earnings Per Diluted Share (Non-GAAP) | 0.60 | 0.45 | 33.3% | 1.64 | 1.21 | 35.5%",
                             "Diluted | 683,431 | 672,536 | 681,964 | 669,526", "Core (non-GAAP) | 12.5%"],
         "Core revenues increased 12.5% in the quarter compared to the third quarter of 2009.",
         dict(rev=3190193, rev0=2750693, oi=572650, oi0=464597, ni=646435, ni0=351363, eps=0.60, eps0=0.45, sh=683431, core=12.5),
         "adjusted EPS (excluding the Apex joint venture gain, income tax items and acquisition-related costs; GAAP $0.95 against $0.53; "
         "the net margin as reported, with the gain)"),
        ("Q4 2010", "DH29", ["Sales | 3,609,268 | 3,132,892 | 13,202,602 | 11,184,938", "Operating profit | 626,508 | 393,714 | 2,166,374 | 1,542,476",
                             "Net earnings | 473,856 | 266,935 | 1,793,000 | 1,151,704", adj10,
                             "Diluted | 687,207 | 677,360 | 683,275 | 671,484", "Core (non-GAAP) | 13.0% | 11.5%"],
         "Core revenues increased 13% in the quarter compared to the fourth quarter of 2009.",
         dict(rev=3609268, rev0=3132892, oi=626508, oi0=393714, ni=473856, ni0=266935, eps=0.67, eps0=0.56, sh=687207, core=13.0),
         "adjusted EPS (excluding income tax items and acquisition-related costs; the year-ago quarter its additional restructurings; "
         "GAAP $0.69 against $0.40)"),
        ("Q1 2011", "DH31", ["Sales | 3,345,702 | 3,007,829", "Operating profit | 590,588 | 421,545",
                             "Earnings from continuing operations | 420,246 | 292,747",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 0.61 | 0.46 | 32.6%",
                             "Diluted | 688,328 | 680,122", "Core (non-GAAP) | 10.0%"],
         "Core revenues increased 10% in the quarter compared to the first quarter of 2010.",
         dict(rev=3345702, rev0=3007829, oi=590588, oi0=421545, ni=420246, ni0=292747, eps=0.61, eps0=0.46, sh=688328, core=10.0),
         "adjusted EPS from continuing operations (Pacific Scientific Aerospace discontinued; the year-ago quarter excluding its "
         "acquisition-related costs and tax items; GAAP $0.61 against $0.43)"),
        ("Q2 2011", "DH33", ["Sales | 3,711,674 | 3,217,428 | 7,057,376 | 6,225,257", "Operating profit | 626,103 | 517,766 | 1,216,691 | 939,311",
                             "Earnings from continuing operations | 449,646 | 362,123 | 869,892 | 654,869",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 0.70 | 0.54 | 29.6% | 1.31 | 1.01 | 29.7%",
                             "Diluted | 694,599 | 682,338 | 691,464 | 681,230", "Core (non-GAAP) | 7.5% | 8.5%"],
         "Core revenues increased 7.5% in the quarter compared to the second quarter of 2010.",
         dict(rev=3711674, rev0=3217428, oi=626103, oi0=517766, ni=449646, ni0=362123, eps=0.70, eps0=0.54, sh=694599, core=7.5),
         "adjusted EPS from continuing operations (excluding the Beckman Coulter acquisition-related costs and tax items; the release's "
         "further figure 'excluding Beckman Coulter' ($0.69) also leaves out the acquired business's own week of results, so it is not "
         "used; GAAP $0.65 against $0.53)"),
        ("Q3 2011", "DH34", ["Sales | 4,518,089 | 3,092,836 | 11,575,465 | 9,318,093", "Operating profit | 656,144 | 553,113 | 1,872,835 | 1,492,424",
                             "Earnings from continuing operations | 523,428 | 633,804 | 1,393,320 | 1,288,673",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 0.73 | 0.58 | 25.9% | 2.04 | 1.59 | 28.3%",
                             "Diluted | 710,403 | 683,431 | 697,777 | 681,964", "Core (non-GAAP) | 7.5% | 8.5%"],
         "Core revenues increased 7.5% in the quarter compared to the third quarter of 2010.",
         dict(rev=4518089, rev0=3092836, oi=656144, oi0=553113, ni=523428, ni0=633804, eps=0.73, eps0=0.58, sh=710403, core=7.5),
         "adjusted EPS from continuing operations (excluding the Beckman Coulter acquisition-related costs, the loss on early "
         "extinguishment of debt and tax items; the year-ago quarter the Apex joint venture gain; GAAP $0.74 against $0.93)"),
        ("Q4 2011", "DH35", ["Sales | 4,716,684 | 3,432,990 | 16,090,540 | 12,550,033", "Operating profit | 779,261 | 592,358 | 2,617,226 | 2,049,620",
                             "Net earnings from continuing operations | 563,554 | 451,805 | 1,935,287 | 1,718,183", adj11,
                             "Diluted | 711,435 | 687,207 | 701,191 | 683,275", "Core (non-GAAP) | 4.0% | 7.0%"],
         "Core revenues increased 4% in the quarter compared to the fourth quarter of 2010.",
         dict(rev=4716684, rev0=3432990, oi=779261, oi0=592358, ni=563554, ni0=451805, eps=0.81, eps0=0.64, sh=711435, core=4.0),
         "adjusted EPS from continuing operations (the release's continuing operations restate the year-ago quarter ("
         "$0.66 against the Q4 2010 release's $0.69); excluding acquisition-related costs; GAAP $0.79 against $0.66)"),
        ("Q1 2012", "DH37", ["Sales | 4,316,220 | 3,292,198", "Operating profit | 734,868 | 584,853",
                             "Net earnings from continuing operations | 520,054 | 416,775", "Diluted | 0.73 | 0.61", "Diluted | 714,023 | 688,328",
                             "Core (non-GAAP) | 1.5%"],
         "Core revenues increased 1.5% in the first quarter of 2012 compared to the first quarter of 2011.",
         dict(rev=4316220, rev0=3292198, oi=734868, oi0=584853, ni=520054, ni0=416775, eps=0.73, eps0=0.61, sh=714023, core=1.5),
         "GAAP EPS from continuing operations: the release prints no adjusted figure (the year-ago quarter's adjusted equals its GAAP)"),
        ("Q2 2012", "DH38", ["Sales | 4,553,459 | 3,635,871 | 8,869,679 | 6,928,069", "Operating profit | 811,274 | 609,957 | 1,546,142 | 1,194,810",
                             "Net earnings from continuing operations | 600,149 | 439,550 | 1,120,203 | 856,325",
                             "Diluted | 0.84 | 0.64 | 1.57 | 1.24", "Diluted | 714,910 | 694,599 | 714,467 | 691,464", "Core (non-GAAP) | 3.5%"],
         "Core revenues increased 3.5% in the second quarter of 2012 compared to the second quarter of 2011.",
         dict(rev=4553459, rev0=3635871, oi=811274, oi0=609957, ni=600149, ni0=439550, eps=0.84, eps0=0.64, sh=714910, core=3.5),
         "GAAP EPS from continuing operations: the release names a $0.03 tax benefit and a contingency gain in the quarter but prints no "
         "EPS without them"),
        ("Q3 2012", "DH39", ["Sales | 4,415,543 | 4,445,787 | 13,285,222 | 11,373,856", "Operating profit | 755,809 | 643,155 | 2,301,951 | 1,837,965",
                             "Net earnings from continuing operations | 548,735 | 515,408 | 1,668,938 | 1,371,733",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 0.77 | 0.72 | 7.0% | 3.14 | 3.17 | 3.19 | 2.83 | 12.0%",
                             "Diluted | 713,947 | 710,403 | 714,293 | 697,777", "Core (non-GAAP) | 1.0% | 2.0%"],
         "Core revenues increased 1% in the third quarter of 2012 compared to the third quarter of 2011.",
         dict(rev=4415543, rev0=4445787, oi=755809, oi0=643155, ni=548735, ni0=515408, eps=0.77, eps0=0.72, sh=713947, core=1.0),
         "adjusted EPS from continuing operations (no item this quarter; the year-ago quarter excluding the Beckman Coulter costs, the debt "
         "extinguishment loss and tax items; GAAP $0.77 against $0.73)"),
        ("Q4 2012", "DH41", ["Sales | 4,975.2 | 4,716.6 | 18,260.4 | 16,090.5", "Operating profit | 863.1 | 779.2 | 3,165.1 | 2,617.2",
                             "Net earnings from continuing operations | 630.4 | 563.5 | 2,299.3 | 1,935.3", "Diluted | 0.89 | 0.79 | 3.23 | 2.77",
                             "Diluted | 709.6 | 711.4 | 713.1 | 701.2", "Core (non-GAAP) | 3.5% | 2.5%"],
         "Core revenues increased 3.5% in the quarter compared to the fourth quarter of 2011.",
         dict(rev=4975200, rev0=4716600, oi=863100, oi0=779200, ni=630400, ni0=563500, eps=0.89, eps0=0.79, sh=709600, core=3.5),
         "GAAP EPS from continuing operations ($ millions from this release): the release names a $0.02 currency swap mark-to-market gain "
         "in the quarter but prints no EPS without it"),
        ("Q1 2013", "DH43", ["Sales | 4,444.7 | 4,316.2", "Operating profit | 730.9 | 734.9", "Net earnings from continuing operations | 691.9 | 520.0",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 0.75 | 0.73 | 2.5%",
                             "Diluted | 708.4 | 714.0", "Core (non-GAAP) | 1.0%"],
         "Core revenues increased 1.0% in the first quarter of 2013 compared to the first quarter of 2012.",
         dict(rev=4444700, rev0=4316200, oi=730900, oi0=734900, ni=691900, ni0=520000, eps=0.75, eps0=0.73, sh=708400, core=1.0),
         "adjusted EPS from continuing operations (excluding the gain on the sale of the Apex Tool Group interest and the retroactive tax "
         "items; GAAP $0.98 against $0.73; the net margin as reported, with the gain)"),
        ("Q2 2013", "DH45", ["Sales | 4,737.5 | 4,553.5 | 9,182.2 | 8,869.7", "Operating profit | 843.6 | 811.3 | 1,574.5 | 1,546.2",
                             "Net earnings from continuing operations | 616.8 | 600.2 | 1,308.7 | 1,120.2",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 0.87 | 0.81 | 7.5%",
                             "Diluted | 709.8 | 714.9 | 709.1 | 714.5", "Core (Non-GAAP) | 2.5%"],
         "Core revenues increased 2.5% in the second quarter of 2013 compared to the second quarter of 2012.",
         dict(rev=4737500, rev0=4553500, oi=843600, oi0=811300, ni=616800, ni0=600200, eps=0.87, eps0=0.81, sh=709800, core=2.5),
         "adjusted EPS from continuing operations (no item this quarter; the year-ago quarter excluding its discrete tax items; GAAP $0.87 "
         "against $0.84)"),
        ("Q3 2013", "DH46", ["Sales | 4,669.1 | 4,415.5 | 13,851.3 | 13,285.2", "Operating profit | 812.4 | 755.8 | 2,386.9 | 2,302.0",
                             "Net earnings from continuing operations | 597.0 | 548.7 | 1,905.7 | 1,668.9", "Diluted | 0.84 | 0.77 | 2.69 | 2.34",
                             "Diluted | 711.9 | 713.9 | 710.1 | 714.3", "Core (Non-GAAP) | 3.0%"],
         "Revenues increased 5.5% to $4.7 billion with core revenues increasing 3.0%.",
         dict(rev=4669100, rev0=4415500, oi=812400, oi0=755800, ni=597000, ni0=548700, eps=0.84, eps0=0.77, sh=711900, core=3.0),
         "GAAP EPS from continuing operations: the release reconciles no quarter"),
    ]
    nxt = {"Q4 2009": "Q1 2010", "Q1 2010": "Q2 2010", "Q2 2010": "Q3 2010", "Q3 2010": "Q4 2010", "Q4 2010": "Q1 2011",
           "Q1 2011": "Q2 2011", "Q2 2011": "Q3 2011", "Q3 2011": "Q4 2011", "Q4 2011": "Q1 2012", "Q1 2012": "Q2 2012",
           "Q2 2012": "Q3 2012", "Q3 2012": "Q4 2012", "Q4 2012": "Q1 2013", "Q1 2013": "Q2 2013", "Q2 2013": "Q3 2013",
           "Q3 2013": "Q4 2013"}
    prints = []
    for q, sid, rows, core_q, r, note in P:
        for row in rows:
            need(sid, row)
        need(sid, core_q)
        fy, qq = int(q[-4:]), int(q[1])
        raw = {"rev_k": r["rev"], "rev_prior_k": r["rev0"], "oi_k": r["oi"], "oi_prior_k": r["oi0"], "ni_k": r["ni"],
               "ni_prior_k": r["ni0"], "eps_q": r["eps"], "eps_q_prior": r["eps0"], "dil_sh_k": r["sh"], "core_stated": r["core"]}
        m, m0 = margin(r["oi"], r["rev"]), margin(r["oi0"], r["rev0"])
        n, n0 = margin(r["ni"], r["rev"]), margin(r["ni0"], r["rev0"])
        p = {"quarter": q, "fy": fy, "q": qq, "source": sid, "published": SRC[sid][0], "release_time": SRC[sid][1],
             "release": SRC[sid][0], "raw": raw, "sales_b": round(r["rev"] / 1e6, 4), "sales_pct": pct(r["rev"], r["rev0"]),
             "organic_pct": r["core"], "opm": m, "opm_bp": round((m - m0) * 100, 1), "nm": n, "nm_bp": round((n - n0) * 100, 1),
             "eps_q": r["eps"], "eps_q_prior": r["eps0"], "eps_pct": pct(r["eps"], r["eps0"]), "diluted_shares_m": round(r["sh"] / 1000, 3),
             "rows": rows, "next_print": f"{nxt[q]} print",
             "organic_note": f"core revenue growth as the release states it ('{core_q}')",
             "note": f"{note}; sales, operating profit and net earnings (from continuing operations once a business is discontinued) from "
                     "the release's statements, the year-ago quarter from its own column"}
        prints.append(p)
    fa = {"Q4 2009": dict(fy=2009, eps=3.53, rev=11184938, rev0=12697456, sh=335742, oi=1542476, pti=1424854, tax=273150, core=-12.0,
                          core_note="'Core (non-GAAP) | -9.0% | -12.0%' (the components of sales growth, the year's column)", restates={},
                          basis="adjusted", rows=["Earnings before income taxes | 359,935 | 402,218 | 1,424,854 | 1,749,307",
                                                  "Income taxes | (93,000) | (96,532) | (273,150) | (431,676)"]),
          "Q4 2010": dict(fy=2010, eps=2.31, rev=13202602, rev0=11184938, sh=683275, oi=2166374, pti=2342705, tax=549705, core=11.5,
                          core_note="'Core revenues increased 11.5% for the full year 2010 compared to the full year 2009.'",
                          restates={"2009": 1.77}, restates_label="adjusted, the Q4 2010 release, after the split", basis="adjusted",
                          rows=["Earnings before income taxes | 599,561 | 359,935 | 2,342,705 | 1,424,854",
                                "Income taxes | (125,705) | (93,000) | (549,705) | (273,150)",
                                "Core revenues increased 11.5% for the full year 2010 compared to the full year 2009."]),
          "Q4 2011": dict(fy=2011, eps=2.83, rev=16090540, rev0=12550033, sh=701191, oi=2617226, pti=2447849, tax=512562, core=7.0,
                          core_note="'Core revenues increased 7% for the full year 2011 compared to the full year 2010.'",
                          restates={"2010": 2.20}, restates_label="adjusted, continuing, the Q4 2011 release", basis="adjusted",
                          rows=["Earnings from continuing operations before income taxes | 742,197 | 566,267 | 2,447,849 | 2,229,559",
                                "Income taxes | (178,643) | (114,462) | (512,562) | (511,376)",
                                "Core revenues increased 7% for the full year 2011 compared to the full year 2010."]),
          "Q4 2012": dict(fy=2012, eps=3.23, rev=18260400, rev0=16090500, sh=713100, oi=3165100, pti=3010800, tax=711500, core=2.5,
                          core_note="'Core revenues increased 2.5% for the full year 2012 compared to the full year 2011.'", restates={},
                          basis="GAAP", rows=["Earnings from continuing operations before income taxes | 823.3 | 742.1 | 3,010.8 | 2,447.8",
                                              "Income taxes | (192.9) | (178.6) | (711.5) | (512.5)",
                                              "Core revenues increased 2.5% for the full year 2012 compared to the full year 2011."])}
    for p in prints:
        if p["quarter"] in fa:
            x = fa[p["quarter"]]
            for row in x["rows"]:
                need(p["source"], row)
            lbl = f"FY{x['fy'] % 100:02d}"
            p["fy_actual"] = {"fy": x["fy"], "fy_label": lbl, "eps_normalized": x["eps"], "revenue_usd_b": round(x["rev"] / 1e6, 6),
                              "diluted_shares_m": round(x["sh"] / 1000, 3), "op_margin": margin(x["oi"], x["rev"]),
                              "pretax_margin": margin(x["pti"], x["rev"]),
                              "pretax_margin_note": f"{lbl} earnings (from continuing operations) before income taxes on sales, as reported ({p['source']})",
                              "sales_growth": pct(x["rev"], x["rev0"]), "organic_growth": x["core"], "organic_note": x["core_note"],
                              "tax_rate": round(x["tax"] / x["pti"], 4),
                              "tax_note": f"{lbl} income taxes on earnings (from continuing operations) before income taxes",
                              "normalization_note": (f"{lbl} ${x['eps']:.2f} {'adjusted' if x['basis'] == 'adjusted' else 'GAAP'}"
                                                     f"{', continuing' if x['fy'] >= 2011 else ''}, from the {p['quarter']} release"
                                                     + ("" if x["basis"] == "adjusted" else " (it prints no adjusted figure for the year)")),
                              "restates": x["restates"], "basis": x["basis"]}
            if "restates_label" in x:
                p["fy_actual"]["restates_label"] = x["restates_label"]

    # ── guides: the fiscal-year EPS ranges the releases state (the first filed is the Q4 2011 release's FY2012 range) ──
    G = []

    def guide(fy, sid, q, eps, basis, quote_, gaap=None, gaap_row=None, extra=None):
        need(sid, quote_)
        g = {"fy": fy, "published": SRC[sid][0], "source": sid, "doc": f"{q} release", "quote": quote_, "eps_guide": eps, "basis": basis}
        if gaap:
            need(sid, gaap_row)
            g["gaap_range"] = gaap
            g["gaap_row"] = gaap_row
        g.update(extra or {})
        G.append(g)

    guide(2012, "DH35", "Q4 2011", [3.20, 3.35], "GAAP", "The company reaffirms full year 2012 diluted net earnings per share guidance of $3.20 to $3.35.",
          extra={"q_eps_note": need("DH35", "The company anticipates that 2012 diluted net earnings per share for the quarter ending March 31, 2012 will be in the range of $0.66 to $0.71."),
                 "note": "the range is first filed here ('reaffirms': the opening range was given elsewhere, not filed); diluted net earnings per "
                         "share from continuing operations as reported, the basis of the release's own statement of earnings (GAAP)"})
    guide(2012, "DH37", "Q1 2012", [3.25, 3.35], "GAAP",
          "The Company narrowed its full year 2012 diluted net earnings per share guidance to $3.25 to $3.35 from a previous range of $3.20 to $3.35.",
          extra={"q_eps_note": need("DH37", "The Company anticipates that diluted net earnings per share for the quarter ending June 30, 2012 will be in the range of $0.76 to $0.81."),
                 "note": need("DH37", "The second quarter and full year 2012 EPS guidance includes $0.01 and $0.03 of anticipated dilution, "
                                      "respectively, related to the pending acquisition of X-Rite, Incorporated.") + " (used as published)"})
    guide(2012, "DH38", "Q2 2012", [3.19, 3.26], "GAAP",
          "The Company updated its full year 2012 diluted net earnings per share guidance to $3.19 to $3.26 from a previous range of $3.25 to $3.35",
          extra={"q_eps_note": need("DH38", "The Company anticipates that diluted net earnings per share for the quarter ending September 30, 2012 will be in the range of $0.74 to $0.79."),
                 "note": "reflecting the stronger dollar and accelerated restructuring, as the release states (one-offs in: no range without them)"})
    guide(2012, "DH39", "Q3 2012", [3.14, 3.19], "GAAP",
          "The Company revised its full year 2012 GAAP diluted net earnings per share guidance of $3.19 to $3.26 to a new range of $3.14 to $3.19.",
          extra={"q_eps_note": need("DH39", "The Company anticipates that GAAP diluted net earnings per share for the quarter ending December 31, 2012 will be in the range of $0.80 to $0.85."),
                 "note": "the restructuring now about $120 million, in the range (no range without it)"})
    adjq = "The adjusted guidance excludes the anticipated gain on the disposition of Apex as well as any benefit related to the retroactive reinstatement of certain federal tax provisions contained in the American Tax Relief Act of 2012."
    guide(2013, "DH41", "Q4 2012", [3.32, 3.47], "adjusted",
          "The Company expects to close on the pending divestiture of its interest in Apex Tool Group within the next two weeks and as a result "
          "it is updating its full year 2013 non-GAAP adjusted diluted net earnings per share guidance range to $3.32 to $3.47 from a previous "
          "GAAP diluted net earnings per share range of $3.40 to $3.55.",
          gaap=[3.54, 3.69], gaap_row="Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 0.94 | 0.99 | 3.54 | 3.69",
          extra={"q_eps_note": need("DH41", "The Company anticipates that non-GAAP adjusted diluted net earnings per share for the quarter ending March 29, 2013 will be in the range of $0.72 to $0.77."),
                 "note": need("DH41", adjq) + " (both listed one-offs: the adjusted range is the year's guide, the ACN rule; the 'previous' "
                                                 "GAAP range was never filed)"})
    guide(2013, "DH43", "Q1 2013", [3.32, 3.47], "adjusted",
          "The Company reaffirmed its full year 2013 adjusted diluted net earnings per share guidance of $3.32 to $3.47.",
          gaap=[3.55, 3.70], gaap_row="Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 0.80 | 0.85 | 3.55 | 3.70",
          extra={"q_eps_note": need("DH43", "The Company anticipates that GAAP diluted net earnings per share for the quarter ending June 28, 2013 will be in the range of $0.80 to $0.85."),
                 "note": "the Apex gain and the retroactive tax items excluded (the forecast table)"})
    guide(2013, "DH45", "Q2 2013", [3.37, 3.42], "adjusted",
          "The Company narrowed its full year 2013 adjusted diluted net earnings per share guidance to $3.37 to $3.42 from a previous range of $3.32 to $3.47.",
          gaap=[3.60, 3.65], gaap_row="Diluted Net Earnings Per Share from Continuing Operations | 0.78 | 0.83 | 3.60 | 3.65",
          extra={"q_eps_note": need("DH45", "The Company anticipates that GAAP diluted net earnings per share for the quarter ending September 27, 2013 will be in the range of $0.78 to $0.83."),
                 "note": "the Apex gain and the retroactive tax items excluded (the forecast table)"})
    guide(2013, "DH46", "Q3 2013", [3.37, 3.42], "adjusted",
          "The Company reaffirmed its full year 2013 adjusted diluted net earnings per share guidance of $3.37 to $3.42.",
          gaap=[3.60, 3.65], gaap_row="Diluted Net Earnings Per Share from Continuing Operations | 0.91 | 0.96 | 3.60 | 3.65",
          extra={"q_eps_note": need("DH46", "The Company anticipates that GAAP diluted net earnings per share for the quarter ending December 31, 2013 will be in the range of $0.91 to $0.96."),
                 "note": "the Apex gain and the retroactive tax items excluded (the forecast table)"})

    # the one-off test (the AAPL FY2002 test and its mirror) on each year's listed items, net after tax, as the release's adjusted net
    # earnings reconcile them ($ thousands): GAAP less adjusted net earnings
    need("DH24", "Adjusted Net Earnings (Non-GAAP) | 374,935 | 371,176 | 1.0% | 1,177,195 | 1,414,072 | -16.8%")
    need("DH29", "Adjusted Net Earnings (Non-GAAP) | 455,445 | 374,935 | 21.5% | 1,564,447 | 1,177,195 | 32.9%")
    need("DH35", "Adjusted Net Earnings from Continuing Operations (Non-GAAP) | 576,991 | 433,394 | 33.1% | 1,979,136 | 1,489,630 | 32.9%")
    need("DH29", "Gain on contribution of assets to Apex joint venture ($291 million pre-tax for year ended December 31, 2010) (“Joint Venture Gain”) | — | — | (232,200) | —")
    tests = [(2009, "DH24", items09, 1151704, 1177195, "the additional restructurings and acquisition-related costs against the Align "
                                                        "settlement gain and discrete tax items"),
             (2010, "DH29", items10, 1793000, 1564447, "the Apex joint venture gain and income tax items against the acquisition-related costs"),
             (2011, "DH35", items11, 1935287, 1979136, "the Beckman Coulter acquisition-related costs and the debt extinguishment loss "
                                                        "against income tax items")]
    one_off = []
    for fy, sid, items, gaap_k, adj_k, what in tests:
        net = (adj_k - gaap_k) / 1000          # + charges, - benefits
        base_ = adj_k / 1000                   # the year without them
        assert abs(net) < base_ / 2, fy        # neither test is met
        one_off.append({"fy": fy, "source": sid, "item": "; ".join(items), "items_m": round(net, 3), "income_m": round(base_, 3),
                        "verdict": f"kept ({what}: net ${abs(net):,.1f}M of {'charges' if net > 0 else 'benefits'} after tax against "
                                   f"${base_:,.1f}M without them; under half)"})
    one_off.append({"fy": 2012, "source": "DH41", "item": "no item listed for the year (the release names a $0.02 currency swap gain in Q4; "
                                                          "the Q2 2012 release a $0.03 tax benefit and a contingency gain)",
                    "items_m": 0.0, "income_m": 2299.3, "verdict": "kept (GAAP; no year figure without one-offs is printed)"})

    text_only = {
        "DH40_outlook_8k": ("the 8-K of 2013-01-09 (Item 2.02): '" + need("DH40", "Mr. Culp will communicate that the Company’s fourth quarter 2012 "
                            "diluted net earnings per share is anticipated to be above the high end of the previously announced range of $0.80-0.85, "
                            "with higher than expected core revenue growth in the quarter.") + "' (a one-sided bound for a quarter: no field, "
                            "superseded by the Q4 2012 release)"),
        "DH44_comments_8k": ("the 8-K of 2013-07-10 (Item 2.02): '" + need("DH44", "The Company will communicate that its second quarter 2013 "
                             "diluted net earnings per share and core revenue growth are anticipated to be slightly above the high end of the "
                             "previously announced forecasted ranges of $0.80-0.85 and 1-2%, respectively.") + "' (one-sided bounds for a "
                             "quarter just ended, the core growth range itself given only on a call: no field; exhibit 99.2, a transcript "
                             "excerpt, adds no figure); superseded by the Q2 2013 release"),
        "beckman": ("the Beckman Coulter acquisition (agreed 2011-02-07, completed 2011-06-30) is text while pending and in the figures from "
                    "Q2 2011 as published; the 8-K/A of 2011-08-10's pro forma statements unused"),
        "apex": ("the Apex Tool Group joint venture (Tools & Components' hand tools contributed 2010-07-04, the gain in the year's GAAP "
                 "figures) and the sale of the interest (completed in Q1 2013, the gain outside the adjusted figures) as published"),
        "restructuring_words": ("the Q3 2011 release's '~$100 million' fourth-quarter restructuring and the Q2-Q3 2012 releases' "
                                "'approximately $100 million' and '$120 million' are cost items, no field"),
    }
    need("DH34", "we anticipate increasing our previously announced fourth quarter restructuring efforts from approximately $50 million to approximately $100 million.")

    # ── assemble, asserting every earlier fact is unchanged ──
    for k, s in sources.items():
        assert START <= s["published"] <= CUT, k
    f["sources"].update(sources)
    f["splits"].append({"effective": SPLIT, "ratio": 2.0, "source": "DHS3"})
    f["history_vintages"] += vintages
    f["prints"] += prints
    f["guides"] += G
    f["one_off_tests"] += one_off
    f["text_only"].update(text_only)
    f["no_guide_1013"] = {"note": ("no release, 10-K or other 8-K of 2010-01-01 to 2012-01-30 states an EPS, revenue or margin figure for a "
                                   "year or a quarter ahead (the Q4 2009 release: 'statements regarding ... expectations for 2010'); from "
                                   "the Q4 2011 release each release states the year's EPS range and the next quarter's; no filing of the "
                                   "range guides revenue or a margin in numbers (the quarter's core growth ranges were given on the calls)"),
                          "quote": need("DH24", "Statements in this release that are not strictly historical, including the statements "
                                                "regarding execution of cost reduction activities, growth investments, new product "
                                                "introductions, acquisitions and expectations for 2010 and future periods")}
    f["adjusted_limitation"] = lim
    f["_doc"] = old["_doc"].replace("generated by retro/generators/dhr/gen_dhr.py from the filings",
                                    "generated by retro/generators/dhr/gen_dhr.py (2008-2009) and gen_dhr_1013.py (2010-2013) from the filings")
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
    with open(os.path.join(D, "checklist_dhr_1013.json"), "w", encoding="utf-8") as fh:
        cl = {}
        for c in CHECK:
            cl.setdefault(os.path.join(D, c["file"]), []).append(c["text"])
        json.dump(cl, fh, ensure_ascii=False, indent=1)
    print(f"{out}: +{len(sources)} sources, +{len(vintages)} vintages, +{len(prints)} prints, +{len(G)} guides; {len(CHECK)} quotations")
    for v in vintages:
        print(f"  vintage {v['published']}: EPS {v['eps_normalized']}")
    for p in prints:
        print(f"  {p['quarter']} {p['published']}: sales {p['sales_pct']:+.1f}% core {p['organic_pct']:+g} eps {p['eps_q']} ({p['eps_pct']:+.1f}%) "
              f"opm {p['opm_bp']:+.0f}bp nm {p['nm_bp']:+.0f}bp")


if __name__ == "__main__":
    main()
