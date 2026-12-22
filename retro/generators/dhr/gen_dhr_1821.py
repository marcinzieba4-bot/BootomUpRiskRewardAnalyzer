#!/usr/bin/env python3
"""
Extend retro/facts/DHR.json (Danaher Corporation, NYSE: DHR, CIK 313616) with 2018-2021: filings accepted 2017-12-20 to 2021-12-31,
asserting every earlier fact unchanged. Same discipline as gen_dhr.py, gen_dhr_1013.py and gen_dhr_1417.py: every figure is typed once
beside the row (or plain-text snippet) that holds it and the script asserts the row is in its filing (whitespace collapsed); every rate,
margin and change is computed here; every quotation is written to the verbatim checklist. Nothing accepted after 2021-12-31 is read.

    python3 retro/tools/edgar.py index 313616 <dir>
    python3 retro/tools/edgar.py fetch 313616 <dir> --from 2017-12-20 --to 2022-02-28 --forms 8-K 8-K/A 10-K 10-K/A
    python3 -I retro/generators/dhr/gen_dhr_1821.py --filings <dir> [--facts-in <2008-2017 sheet>]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dhr_1821.json

--facts-in is the 2008-2017 sheet gen_dhr_1417.py writes (default: retro/facts/DHR.json, which must then hold 2008-2017 only). What
the batch reads and decides is in retro/README.md, "DHR 2018-2021". Later batches append with their own generator (gen_dhr_2226.py).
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
START, CUT = "2018-01-01", "2021-12-31"

R = lambda acc, doc: f"eightk/{acc}/{doc}"
K = lambda acc, doc: f"tenk/{acc}/{doc}"
AC = "after the close), so dated the next trading day"
BO = "before the open)"
# id: (published, filed, title, accession, document, supports)
SRC = {
    "DH78": ("2018-01-09", f"accepted 2018-01-08 20:15 ET ({AC}",
             "Danaher Corporation 8-K of 2018-01-08 (Item 2.02, exhibit 99.1: the chief executive to comment on the fourth quarter)",
             "0000313616-18-000012", R("0000313616-18-000012", "EX-99.1__dhr-201818xex991.rows.txt"),
             "text only: Q4 2017 adjusted EPS and core growth expected above the high end of guidance (words)"),
    "DH79": ("2018-01-30", f"accepted 2018-01-29 17:51 ET ({AC}", "Danaher Corporation Q4 2017 earnings release (8-K, exhibit 99.1)",
             "0000313616-18-000023", R("0000313616-18-000023", "EX-99.1__dhr-2018130xex991.rows.txt"),
             "the Q4 2017 print and FY2017 actuals; the FY2018 EPS forecast table"),
    "DH80": ("2018-02-21", f"accepted 2018-02-20 18:34 ET ({AC}", "Danaher Corporation FY2017 10-K", "0000313616-18-000038",
             K("0000313616-18-000038", "10-K__dhr-20171231x10xk.rows.txt"), "Item 6 (2013-2017), the statements, segments, risk factors"),
    "DH81": ("2018-04-19", f"accepted 2018-04-18 18:08 ET ({AC}", "Danaher Corporation Q1 2018 earnings release (8-K, exhibit 99.1)",
             "0000313616-18-000067", R("0000313616-18-000067", "EX-99.1__dhr-2018419xex991.rows.txt"), "the Q1 2018 print and FY2018 guide"),
    "DH82": ("2018-07-19", f"accepted 2018-07-18 17:59 ET ({AC}", "Danaher Corporation Q2 2018 earnings release (8-K, exhibit 99.1)",
             "0000313616-18-000114", R("0000313616-18-000114", "EX-99.1__dhr-2018719xex991.rows.txt"), "the Q2 2018 print and FY2018 guide"),
    "DH83": ("2018-10-18", f"accepted 2018-10-17 18:54 ET ({AC}", "Danaher Corporation Q3 2018 earnings release (8-K, exhibit 99.1)",
             "0000313616-18-000133", R("0000313616-18-000133", "EX-99.1__dhr-20181018xex991.rows.txt"), "the Q3 2018 print and FY2018 guide"),
    "DH84": ("2019-01-08", f"accepted 2019-01-07 19:51 ET ({AC}",
             "Danaher Corporation 8-K of 2019-01-07 (Item 2.02, exhibit 99.1: the chief executive to comment on the fourth quarter)",
             "0000313616-19-000004", R("0000313616-19-000004", "EX-99.1__exhibit991.rows.txt"),
             "text only: Q4 2018 core growth above and adjusted EPS at or near the high end of guidance (words)"),
    "DH85": ("2019-01-29", f"accepted 2019-01-28 18:02 ET ({AC}", "Danaher Corporation Q4 2018 earnings release (8-K, exhibit 99.1)",
             "0000313616-19-000006", R("0000313616-19-000006", "EX-99.1__dhr-2019129xex991.rows.txt"),
             "the Q4 2018 print and FY2018 actuals; the FY2019 EPS forecast table"),
    "DH86": ("2019-02-21", f"accepted 2019-02-20 19:10 ET ({AC}", "Danaher Corporation FY2018 10-K", "0000313616-19-000035",
             K("0000313616-19-000035", "10-K__dhr-20181231x10xk.rows.txt"), "Item 6 (2014-2018), the statements, segments, risk factors"),
    "DH87": ("2019-02-26", "accepted 2019-02-25 16:31 ET (after the close), so dated the next trading day",
             "Danaher Corporation 8-K of 2019-02-25 (Items 1.01, 7.01: the GE Biopharma purchase agreement)", "0001193125-19-049954",
             R("0001193125-19-049954", "8-K__d702051d8k.rows.txt"), "text only: the pending GE Biopharma acquisition"),
    "DH88": ("2019-03-04", "accepted 2019-03-01 17:07 ET (after the close), so dated the next trading day",
             "Danaher Corporation 8-K of 2019-03-01 (Items 3.03, 5.03, 8.01: the 4.75% Mandatory Convertible Preferred Stock, Series A)",
             "0001193125-19-061189", R("0001193125-19-061189", "8-K__d718238d8k.rows.txt"),
             "text only: the preferred stock and the concurrent common stock offering (in the figures through the prints' EPS and shares)"),
    "DH89": ("2019-04-18", f"accepted 2019-04-17 18:31 ET ({AC}", "Danaher Corporation Q1 2019 earnings release (8-K, exhibit 99.1)",
             "0000313616-19-000070", R("0000313616-19-000070", "EX-99.1__dhr-2019418xex991.rows.txt"), "the Q1 2019 print and FY2019 guide"),
    "DH90": ("2019-07-18", f"accepted 2019-07-17 19:16 ET ({AC}", "Danaher Corporation Q2 2019 earnings release (8-K, exhibit 99.1)",
             "0000313616-19-000129", R("0000313616-19-000129", "EX-99.1__dhr-2019718xex991.rows.txt"), "the Q2 2019 print and FY2019 guide"),
    "DH91": ("2019-09-23", "accepted 2019-09-20 16:39 ET (after the close), so dated the next trading day",
             "Danaher Corporation 8-K of 2019-09-20 (Items 1.01, 2.03, 7.01: the Dental separation and Envista's IPO completed)",
             "0000313616-19-000146", R("0000313616-19-000146", "8-K__danaherclosing8-k92019.rows.txt"),
             "text only: Envista consolidated with a noncontrolling interest, as published"),
    "DH92": ("2019-10-24", f"accepted 2019-10-24 06:19 ET ({BO}", "Danaher Corporation Q3 2019 earnings release (8-K, exhibit 99.1)",
             "0000313616-19-000150", R("0000313616-19-000150", "EX-99.1__dhr-20191024xex991.rows.txt"), "the Q3 2019 print and FY2019 guide"),
    "DH93": ("2019-12-18", f"accepted 2019-12-18 08:29 ET ({BO}",
             "Danaher Corporation 8-K of 2019-12-18 (Item 2.01: the Envista split-off exchange offer completed)", "0000313616-19-000174",
             R("0000313616-19-000174", "8-K__dhr-20191218x8k.rows.txt"),
             "text only: an exchange, not a pro rata distribution (Yahoo records no factor); the pro forma exhibit of 8-K 0000313616-19-000176 unused"),
    "DH94": ("2020-01-14", "accepted 2020-01-13 16:46 ET (after the close), so dated the next trading day",
             "Danaher Corporation 8-K of 2020-01-13 (Item 2.02, exhibit 99.1: the chief executive to comment on the fourth quarter)",
             "0000313616-20-000002", R("0000313616-20-000002", "EX-99.1__dhr-2020113xex991.rows.txt"),
             "text only: Q4 2019 core growth above and adjusted EPS at or above the high end of guidance (words)"),
    "DH95": ("2020-01-30", f"accepted 2020-01-30 06:15 ET ({BO}", "Danaher Corporation Q4 2019 earnings release (8-K, exhibit 99.1)",
             "0000313616-20-000005", R("0000313616-20-000005", "EX-99.1__dhr-2020130xex991.rows.txt"),
             "the Q4 2019 print and FY2019 actuals (Envista discontinued); the FY2020 EPS forecast table and core revenue assumption"),
    "DH96": ("2020-02-21", f"accepted 2020-02-21 07:32 ET ({BO}", "Danaher Corporation FY2019 10-K", "0000313616-20-000041",
             K("0000313616-20-000041", "10-K__dhr-20191231x10xk.rows.txt"),
             "Item 6 (2015-2019 from continuing operations, Envista discontinued), the statements, segments, risk factors"),
    "DH97": ("2020-04-01", f"accepted 2020-04-01 07:18 ET ({BO}",
             "Danaher Corporation 8-K of 2020-04-01 (Item 2.01: the GE Biopharma acquisition completed)", "0000313616-20-000079",
             R("0000313616-20-000079", "8-K__biopharma8-k.rows.txt"),
             "text only: Cytiva in the figures from its 2020-03-31 completion (the 8-K/A of 2020-05-21's pro forma statements unused)"),
    "DH98": ("2020-04-13", f"accepted 2020-04-13 07:10 ET ({BO}",
             "Danaher Corporation 8-K of 2020-04-13 (Item 2.02, exhibit 99.1: first quarter estimates; the 2020 guidance withdrawn)",
             "0000313616-20-000081", R("0000313616-20-000081", "EX-99.1__dhr-2020413xex991.rows.txt"),
             "the withdrawal of the 2020 guidance; Q1 2020 core revenue growth estimated for the quarter just ended"),
    "DH99": ("2020-05-07", "accepted 2020-05-06 16:30 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q1 2020 earnings release (8-K, exhibit 99.1)", "0000313616-20-000091",
             R("0000313616-20-000091", "EX-99.1__dhr-202056xex991.rows.txt"),
             "the Q1 2020 print and the Q2 2020 core revenue growth range"),
    "DH100": ("2020-07-23", f"accepted 2020-07-23 06:24 ET ({BO}", "Danaher Corporation Q2 2020 earnings release (8-K, exhibit 99.1)",
              "0000313616-20-000123", R("0000313616-20-000123", "EX-99.1__dhr-2020723xex991.rows.txt"), "the Q2 2020 print"),
    "DH101": ("2020-10-22", f"accepted 2020-10-21 18:28 ET ({AC}", "Danaher Corporation Q3 2020 earnings release (8-K, exhibit 99.1)",
              "0000313616-20-000144", R("0000313616-20-000144", "EX-99.1__dhr-20201022xex991.rows.txt"), "the Q3 2020 print"),
    "DH102": ("2021-01-13", f"accepted 2021-01-13 07:23 ET ({BO}",
              "Danaher Corporation 8-K of 2021-01-13 (Item 2.02, exhibit 99.1 and conference slides: fourth quarter estimates)",
              "0000313616-21-000004", R("0000313616-21-000004", "EX-99.1__dhr-202113xex991.rows.txt"),
              "Q4 2020 core revenue growth including Cytiva estimated for the quarter just ended"),
    "DH103": ("2021-01-28", f"accepted 2021-01-27 18:19 ET ({AC}", "Danaher Corporation Q4 2020 earnings release (8-K, exhibit 99.1)",
              "0000313616-21-000006", R("0000313616-21-000006", "EX-99.1__dhr-2021128xex991.rows.txt"), "the Q4 2020 print and FY2020 actuals"),
    "DH104": ("2021-02-25", f"accepted 2021-02-24 19:13 ET ({AC}", "Danaher Corporation FY2020 10-K", "0000313616-21-000045",
              K("0000313616-21-000045", "10-K__dhr-20201231.rows.txt"),
              "the statements (2018-2020; Item 6 'Not Applicable'), segments, risk factors"),
    "DH105": ("2021-04-13", f"accepted 2021-04-13 07:12 ET ({BO}",
              "Danaher Corporation 8-K of 2021-04-13 (Item 9.01, exhibit 99.1: first quarter estimates)", "0000313616-21-000057",
              R("0000313616-21-000057", "EX-99.1__dhr-2021413xex991.rows.txt"),
              "Q1 2021 core revenue growth including Cytiva estimated for the quarter just ended"),
    "DH106": ("2021-04-22", f"accepted 2021-04-21 18:20 ET ({AC}", "Danaher Corporation Q1 2021 earnings release (8-K, exhibit 99.1)",
              "0000313616-21-000061", R("0000313616-21-000061", "EX-99.1__dhr-2021422xex991.rows.txt"), "the Q1 2021 print"),
    "DH107": ("2021-07-22", f"accepted 2021-07-21 18:11 ET ({AC}", "Danaher Corporation Q2 2021 earnings release (8-K, exhibit 99.1)",
              "0000313616-21-000102", R("0000313616-21-000102", "EX-99.1__dhr-2021722xex991.rows.txt"),
              "the Q2 2021 print and the FY2021 core revenue growth point"),
    "DH108": ("2021-10-21", f"accepted 2021-10-20 18:00 ET ({AC}", "Danaher Corporation Q3 2021 earnings release (8-K, exhibit 99.1)",
              "0000313616-21-000114", R("0000313616-21-000114", "EX-99.1__dhr-20211021xex991.rows.txt"), "the Q3 2021 print"),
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
    assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
    f = copy.deepcopy(old)
    sources = {k: {"published": v[0], "filed": v[1], "title": v[2], "url": A + v[3].replace("-", "") + "/" + v[3] + ".txt",
                   "supports": v[5]} for k, v in SRC.items()}

    # ── annual EPS, sales, operating profit (each 10-K's Item 6; the FY2020 10-K's statements, Item 6 'Not Applicable') ──
    need("DH80", "Sales | 18,329.7 | 16,882.4 | 14,433.7 | 12,866.9 | 12,360.9")
    need("DH80", "Operating profit | 3,021.2 | 2,750.9 | 2,162.2 | 2,045.0 | 1,929.9")
    need("DH80", "Diluted | 3.50 | (a)(b) | 3.08 | (c)(d) | 2.47 | (f) | 2.29 | (h) | 2.46 | (i)")
    need("DH80", "Dividends declared per share | 0.56 | (j) | 0.57 | (k) | 0.54 | (l) | 0.40 | (m) | 0.10")
    need("DH86", "Sales | 19,893.0 | 18,329.7 | 16,882.4 | 14,433.7 | 12,866.9")
    need("DH86", "Operating profit | 3,403.8 | 2,990.4 | 2,735.2 | 2,157.4 | 2,044.5")
    need("DH86", "Diluted | 3.74 | 3.50 | (a)(b) | 3.08 | (c)(d) | 2.47 | (f) | 2.29 | (h)")
    need("DH86", "Dividends declared per share | 0.64 | (i) | 0.56 | (j) | 0.57 | (k) | 0.54 | (l) | 0.40 | (m)")
    need("DH96", "Sales | 17,911.1 | 17,048.5 | 15,518.8 | 14,097.0 | 11,697.4")
    need("DH96", "Operating profit | 3,269.4 | 3,055.1 | 2,572.3 | 2,300.9 | 1,771.9")
    need("DH96", "Diluted | 3.26 | 3.39 | 3.08 | (a)(b) | 2.67 | (c)(d) | 2.02 | (f)")
    need("DH96", "Dividends declared per common share | 0.68 | (g) | 0.64 | (h) | 0.56 | (i) | 0.57 | (j) | 0.54 | (k)")
    splitoff19 = need("DH96", "In the fourth quarter of 2019, Danaher divested its remaining ownership of Envista’s common stock through a "
                              "split-off exchange offer (the “Split-Off”).")
    item6_na = need("DH104", "ITEM 6. NOT APPLICABLE")
    need("DH104", "Sales | 22,284 | 17,911 | 17,049")
    need("DH104", "Operating profit | 4,231 | 3,269 | 3,055")
    need("DH104", "Diluted | 4.89 | 3.26 | 3.39")
    div20 = need("DH104", "The Company declared a regular quarterly dividend of $0.18 per share of Company common stock that was paid on "
                          "January 29, 2021 to holders of record on December 28, 2020.")

    # ── statements: pre-tax income, income taxes, operating cash flow, capital spending, diluted shares ──
    st = {
        "DH80": ["Earnings from continuing operations before income taxes | 2,938.8 | 2,611.3 | 2,039.4", "Income taxes | (469.0) | (457.9) | (292.7)",
                 "Total operating cash provided by continuing operations | 3,477.8 | 3,087.5 | 2,832.2",
                 "Payments for additions to property, plant and equipment | (619.6) | (589.6) | (512.9)", "Diluted | 706.1 | 699.8 | 708.5"],
        "DH86": ["Earnings from continuing operations before income taxes | 3,292.8 | 2,938.8 | 2,611.3", "Income taxes | (641.9) | (469.0) | (457.9)",
                 "Total operating cash provided by continuing operations | 4,022.0 | 3,477.8 | 3,087.5",
                 "Payments for additions to property, plant and equipment | (655.7) | (619.6) | (589.6)", "Diluted | 710.2 | 706.1 | 699.8"],
        "DH96": ["Earnings from continuing operations before income taxes | 3,305.3 | 2,961.9 | 2,543.2", "Income taxes | (873.0) | (555.6) | (371.0)",
                 "Total operating cash provided by continuing operations | 3,657.4 | 3,644.0 | 3,122.2",
                 "Payments for additions to property, plant and equipment | (635.5) | (583.5) | (570.7)", "Diluted | 725.5 | 710.2 | 706.1"],
        "DH104": ["Earnings from continuing operations before income taxes | 4,495 | 3,305 | 2,962", "Income taxes | (849) | (873) | (556)",
                  "Total operating cash provided by continuing operations | 6,215 | 3,657 | 3,644",
                  "Payments for additions to property, plant and equipment | (791) | (636) | (584)", "Diluted | 718.7 | 725.5 | 710.2"]}
    for sid, rows in st.items():
        for r in rows:
            need(sid, r)

    # segments ($ millions), current year and prior year
    seg17 = [("Life Sciences", need("DH80", "Life Sciences | 5,710.1 | 5,365.9 | 3,314.6"), 5710.1, 5365.9),
             ("Diagnostics", need("DH80", "Diagnostics | 5,839.9 | 5,038.3 | 4,832.5"), 5839.9, 5038.3),
             ("Environmental & Applied Solutions", need("DH80", "Environmental & Applied Solutions | 3,968.8 | 3,692.8 | 3,549.8"), 3968.8, 3692.8),
             ("Dental", need("DH80", "Dental | 2,810.9 | 2,785.4 | 2,736.8"), 2810.9, 2785.4)]
    seg18 = [("Life Sciences", need("DH86", "Life Sciences | 6,471.4 | 5,710.1 | 5,365.9"), 6471.4, 5710.1),
             ("Diagnostics", need("DH86", "Diagnostics | 6,257.6 | 5,839.9 | 5,038.3"), 6257.6, 5839.9),
             ("Environmental & Applied Solutions", need("DH86", "Environmental & Applied Solutions | 4,319.5 | 3,968.8 | 3,692.8"), 4319.5, 3968.8),
             ("Dental", need("DH86", "Dental | 2,844.5 | 2,810.9 | 2,785.4"), 2844.5, 2810.9)]
    seg19 = [("Life Sciences", need("DH96", "Life Sciences | 6,951.1 | 6,471.4 | 5,710.1"), 6951.1, 6471.4),
             ("Diagnostics", need("DH96", "Diagnostics | 6,561.5 | 6,257.6 | 5,839.9"), 6561.5, 6257.6),
             ("Environmental & Applied Solutions", need("DH96", "Environmental & Applied Solutions | 4,398.5 | 4,319.5 | 3,968.8"), 4398.5, 4319.5)]
    seg20 = [("Life Sciences", need("DH104", "Life Sciences | 10,576 | 6,951 | 6,471"), 10576.0, 6951.0),
             ("Diagnostics", need("DH104", "Diagnostics | 7,403 | 6,561 | 6,258"), 7403.0, 6561.0),
             ("Environmental & Applied Solutions", need("DH104", "Environmental & Applied Solutions | 4,305 | 4,399 | 4,320"), 4305.0, 4399.0)]
    seg = lambda rows: [[n, round(c / 1000, 4), pct(c, p)] for n, _, c, p in rows]

    # company-wide core growth as each 10-K's components of sales growth state it (the first such row is the total)
    core17 = need("DH80", "Core revenue growth (non-GAAP) | 3.5% | 3.0%")
    core18 = need("DH86", "Core revenue growth (non-GAAP) | 6.0% | 3.5%")
    core19 = need("DH96", "Core revenue growth (non-GAAP) | 6.0% | 7.0%")
    core20 = need("DH104", "Core sales growth including Cytiva (non-GAAP) | 9.5%")

    # business, risk factors (the kind), buybacks, the live themes' words
    biz = ("Danaher Corporation designs, manufactures and markets professional, medical, industrial and commercial products and services, "
           "which are typically characterized by strong brand names, innovative technology and major market positions.")
    biz20 = ("Danaher is a global science and technology innovator committed to helping its customers solve complex challenges and "
             "improving quality of life around the world.")
    seg4a = "The Company operates in four business segments: Life Sciences; Diagnostics; Dental; and Environmental & Applied Solutions."
    seg4b = "Our business consists of four segments: Life Sciences; Diagnostics; Dental; and Environmental & Applied Solutions."
    seg3 = "Our business consists of three segments: Life Sciences; Diagnostics; and Environmental & Applied Solutions."
    seg3b = ("Danaher is comprised of more than 20 operating companies with leadership positions in the life sciences, diagnostics, "
             "environmental and applied sectors, organized under three segments (Life Sciences; Diagnostics; and Environmental & Applied Solutions).")
    cyc_h = ("Our growth could suffer if the markets into which we sell our products and services decline, do not grow as anticipated or "
             "experience cyclicality.")
    cyc_h20 = ("Our growth can suffer if the markets into which we sell our products and services decline, do not grow as anticipated or "
               "experience cyclicality.")
    cyc_b = "Certain of our businesses operate in industries that may experience periodic, cyclical downturns."
    for sid in ("DH80", "DH86", "DH96"):
        need(sid, biz)
        need(sid, cyc_h)
        need(sid, cyc_b)
    need("DH104", biz20)
    need("DH104", seg3b)
    need("DH104", cyc_h20)
    need("DH104", cyc_b)
    need("DH80", seg4a)
    need("DH86", seg4b)
    need("DH96", seg3)
    buy = {sid: find(sid, r"On July 16, 2013, the Company.s Board of Directors approved a repurchase program \(the “Repurchase Program”\) "
                          r"authorizing the repurchase of up to 20 million shares of the Company.s common stock from time to time on the "
                          r"open market or in privately negotiated transactions\.")
           for sid in ("DH80", "DH86", "DH96", "DH104")}
    # theme words (each live theme read on the vintage's own 10-K)
    W = ("cloud", "e-commerce", "ecommerce", "streaming", "climate", "greenhouse", "electric vehicle", "crypto", "blockchain", "bitcoin")
    words = {sid: {w: len(re.findall(w, text(sid), re.I)) for w in W} for sid in ("DH80", "DH86", "DH96", "DH104")}
    z = {w: 0 for w in W}
    assert words["DH80"] == {**z, "e-commerce": 2, "electric vehicle": 1}, words["DH80"]
    assert words["DH86"] == {**z, "e-commerce": 2, "electric vehicle": 1}, words["DH86"]
    assert words["DH96"] == {**z, "e-commerce": 2}, words["DH96"]
    assert words["DH104"] == {**z, "e-commerce": 2}, words["DH104"]
    ecom = {sid: need(sid, "Sales are made through the business’ direct sales personnel, e-commerce, independent representatives and "
                           "independent distributors.") for sid in ("DH80", "DH86", "DH96", "DH104")}
    ev_old = {sid: need(sid, "gain on sale of the Company’s electric vehicle systems/hybrid product line") for sid in ("DH80", "DH86")}
    petro = {sid: need(sid, "plastics and other petroleum-based products") for sid in ("DH86", "DH96", "DH104")}

    def reads(doc, sid):
        no = lambda w: f"the {doc} does not contain the word '{w}'"
        ev = (f"the {doc} names an electric vehicle only in Item 6's footnote on a product line sold in 2014 ('{ev_old[sid]}'); Danaher "
              "makes no internal-combustion powertrains or auto parts and no longer sells fuel-station equipment (the retail/commercial "
              "petroleum business left with Fortive in 2016)") if sid in ev_old else \
             (f"{no('electric vehicle')}: Danaher makes no internal-combustion powertrains or auto parts and no longer sells fuel-station "
              "equipment (the retail/commercial petroleum business left with Fortive in 2016)")
        energy = ("Danaher holds no oil, gas or coal reserves and no refinery" + (
            f"; petroleum is an input it buys ('{petro[sid]}')" if sid in petro else "") + f" ({no('climate')})")
        return {"CLOUD": f"{no('cloud')}: Danaher is not a provider of on-premise hardware, storage, databases or data-center outsourcing "
                         "that the cloud displaces",
                "ECOMMERCE": (f"the {doc} names e-commerce as one of its own water quality business's sales channels ('{ecom[sid]}'): "
                              "Danaher's own channel, not physical retail that e-commerce displaces"),
                "STREAMING": f"{no('streaming')}: Danaher has no television network or pay-TV business",
                "ENERGY_TRANSITION": energy,
                "EV": ev,
                "CRYPTO": (f"{no('crypto')}: Danaher is not a payments network, bank, exchange or remittance business")}

    base = old["history_vintages"][-1]       # the FY2016 10-K vintage: carried years keep their own source and dates
    norm = base["normalization"]

    def carry(prev, years):
        return ({y: prev["eps_normalized"][y] for y in years}, {y: prev["eps_published"][y] for y in years},
                {y: prev["eps_sources"][y] for y in years}, {y: prev["revenue_usd_b"][y] for y in years},
                {y: prev["diluted_shares_m"][y] for y in years}, {y: prev["shares_published"][y] for y in years})

    def why(lead, segs, doc, h, extra=""):
        return (f"'{lead}' '{segs}'{extra} The {doc}'s risk factors say '{h}' and '{cyc_b}', so the kind is CYCLICAL (label only: the "
                "class, scenarios and tier do not depend on it)")

    def vintage(pub_, sids, line, eps, ep, es, rev, sh, sp, label, rev_last, rev_prev, oi_last, pti, tax, ocf, capex, groups, gbasis,
                div, div_note, core, core_note, why_, cash, theme, extra=None):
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
             "fcf_label": label, "cash_return_text": cash.replace("’", "'"), "pe_window_start": None, "recast": False,
             "theme_reads": theme}
        v.update(extra or {})
        return v

    line4 = ("Life Sciences, Diagnostics, Dental and Environmental & Applied Solutions: professional, medical, industrial and commercial "
             "products and services")
    line3 = ("Life Sciences, Diagnostics and Environmental & Applied Solutions: professional, medical, industrial and commercial "
             "products and services")
    tail4 = ("Four segments, life-science, diagnostic and dental instruments and\n  consumables beside water quality and product "
             "identification; the bear needs all to fall.")
    tail3 = ("Three segments, life-science and diagnostic instruments and consumables\n  beside water quality and product "
             "identification; the bear needs all to fall.")
    div_note = lambda label, d, row: f"{label} dividends declared per common share as Item 6 states them (${d:g}; '{row}'; no release states a rate)"
    gaap_rule = ("GAAP from continuing operations: from the 2015 guidance the company's adjusted EPS also removes the amortization of "
                 "acquisition-related intangible assets, which recurs (the AVGO, PFE, V, TMO, SYK and AMGN rule), so no adjusted figure "
                 "excludes only one-offs")

    # V15: the FY2017 10-K (2013-2017 from it; 2008-2012 carried from the FY2016 vintage, 2008-2011 with Fortive's businesses in)
    e, ep, es, r, s, sp = carry(base, ["2008", "2009", "2010", "2011", "2012"])
    s, sp = carry(base, ["2008", "2009", "2010", "2011", "2012", "2013", "2014"])[4:6]
    y5 = ("2013", "2014", "2015", "2016", "2017")
    v15 = vintage("2018-02-21", ["DH80", "DH79", "DH73", "DH65", "DH62", "DH42", "DH36", "DH25"], line4,
                  {**e, "2013": 2.46, "2014": 2.29, "2015": 2.47, "2016": 3.08, "2017": 3.50},
                  {**ep, **{y: "2018-02-21" for y in y5}}, {**es, **{y: "DH80" for y in y5}},
                  {**r, "2013": 12.3609, "2014": 12.8669, "2015": 14.4337, "2016": 16.8824, "2017": 18.3297},
                  {**s, "2015": 708.5, "2016": 699.8, "2017": 706.1},
                  {**sp, "2015": "2018-02-21", "2016": "2018-02-21", "2017": "2018-02-21"},
                  "FY17", 18329.7, 16882.4, 3021.2, 2938.8, 469.0, 3477.8, 619.6, seg(seg17), "2017 sales by segment ($ millions)",
                  0.56, div_note("FY17", 0.56, "Dividends declared per share | 0.56 | (j) | 0.57 | (k) | 0.54 | (l) | 0.40 | (m) | 0.10"),
                  3.5, f"the FY2017 10-K's components of sales growth: '{core17}'", why(biz, seg4a, "FY2017 10-K", cyc_h), buy["DH80"],
                  reads("FY2017 10-K", "DH80"),
                  {"key_tail": tail4,
                   "eps_note_0709": (f"2013-2017 are {gaap_rule}, from continuing operations without Fortive; 2008-2011 are carried from "
                                     "the FY2015 vintage with Fortive's businesses in, a seam as published (Item 6 restates five years)")})
    # V16: the FY2018 10-K (2014-2018)
    e, ep, es, r, s, sp = carry(v15, ["2009", "2010", "2011", "2012", "2013"])
    s, sp = carry(v15, ["2009", "2010", "2011", "2012", "2013", "2014", "2015"])[4:6]
    y5 = ("2014", "2015", "2016", "2017", "2018")
    v16 = vintage("2019-02-21", ["DH86", "DH85", "DH80", "DH73", "DH65", "DH62", "DH42", "DH36"], line4,
                  {**e, "2014": 2.29, "2015": 2.47, "2016": 3.08, "2017": 3.50, "2018": 3.74},
                  {**ep, **{y: "2019-02-21" for y in y5}}, {**es, **{y: "DH86" for y in y5}},
                  {**r, "2014": 12.8669, "2015": 14.4337, "2016": 16.8824, "2017": 18.3297, "2018": 19.893},
                  {**s, "2016": 699.8, "2017": 706.1, "2018": 710.2},
                  {**sp, "2016": "2019-02-21", "2017": "2019-02-21", "2018": "2019-02-21"},
                  "FY18", 19893.0, 18329.7, 3403.8, 3292.8, 641.9, 4022.0, 655.7, seg(seg18), "2018 sales by segment ($ millions)",
                  0.64, div_note("FY18", 0.64, "Dividends declared per share | 0.64 | (i) | 0.56 | (j) | 0.57 | (k) | 0.54 | (l) | 0.40 | (m)"),
                  6.0, f"the FY2018 10-K's components of sales growth: '{core18}'", why(biz, seg4b, "FY2018 10-K", cyc_h), buy["DH86"],
                  reads("FY2018 10-K", "DH86"),
                  {"key_tail": tail4,
                   "eps_note_0709": (f"2014-2018 are {gaap_rule}; 2012-2013 are GAAP from continuing operations without Fortive and "
                                     "2009-2011 with Fortive's businesses in, as the earlier vintages carry them (a seam as published)")})
    # V17: the FY2019 10-K (2015-2019 from continuing operations, Envista discontinued); 2010-2014 carried with the Dental business in
    e, ep, es, r, s, sp = carry(v16, ["2010", "2011", "2012", "2013", "2014"])
    s, sp = carry(v16, ["2010", "2011", "2012", "2013", "2014", "2015", "2016"])[4:6]
    y5 = ("2015", "2016", "2017", "2018", "2019")
    v17 = vintage("2020-02-21", ["DH96", "DH95", "DH86", "DH80", "DH73", "DH65", "DH62"], line3,
                  {**e, "2015": 2.02, "2016": 2.67, "2017": 3.08, "2018": 3.39, "2019": 3.26},
                  {**ep, **{y: "2020-02-21" for y in y5}}, {**es, **{y: "DH96" for y in y5}},
                  {**r, "2015": 11.6974, "2016": 14.097, "2017": 15.5188, "2018": 17.0485, "2019": 17.9111},
                  {**s, "2017": 706.1, "2018": 710.2, "2019": 725.5},
                  {**sp, "2017": "2020-02-21", "2018": "2020-02-21", "2019": "2020-02-21"},
                  "FY19", 17911.1, 17048.5, 3269.4, 3305.3, 873.0, 3657.4, 635.5, seg(seg19),
                  "2019 sales by segment ($ millions), continuing operations",
                  0.68, div_note("FY19", 0.68, "Dividends declared per common share | 0.68 | (g) | 0.64 | (h) | 0.56 | (i) | 0.57 | (j) | 0.54 | (k)"),
                  6.0, f"the FY2019 10-K's components of sales growth, continuing operations: '{core19}'",
                  why(biz, seg3, "FY2019 10-K", cyc_h, f" (Envista: '{splitoff19}')"), buy["DH96"], reads("FY2019 10-K", "DH96"),
                  {"key_tail": tail3,
                   "eps_note_0709": (f"2015-2019 are {gaap_rule}, from continuing operations without Envista (the Dental business, split "
                                     "off in the fourth quarter of 2019) and per common share after the mandatory convertible preferred "
                                     "dividends from 2019; 2010-2014 are carried from the FY2018 vintage with the Dental business in, a seam "
                                     "as published")})
    # V18: the FY2020 10-K: Item 6 'Not Applicable', so 2018-2020 from its statements (whole millions), 2011-2017 carried
    e, ep, es, r, s, sp = carry(v17, ["2011", "2012", "2013", "2014", "2015", "2016", "2017"])
    s, sp = carry(v17, ["2011", "2012", "2013", "2014", "2015", "2016", "2017"])[4:6]
    y3 = ("2018", "2019", "2020")
    v18 = vintage("2021-02-25", ["DH104", "DH103", "DH96", "DH86", "DH80", "DH73", "DH65"], line3,
                  {**e, "2018": 3.39, "2019": 3.26, "2020": 4.89},
                  {**ep, **{y: "2021-02-25" for y in y3}}, {**es, **{y: "DH104" for y in y3}},
                  {**r, "2018": 17.049, "2019": 17.911, "2020": 22.284},
                  {**s, "2018": 710.2, "2019": 725.5, "2020": 718.7},
                  {**sp, **{y: "2021-02-25" for y in y3}},
                  "FY20", 22284.0, 17911.0, 4231.0, 4495.0, 849.0, 6215.0, 791.0, seg(seg20),
                  "2020 sales by segment ($ millions)",
                  0.72, (f"FY20 dividends: the 10-K has no Item 6 ('{item6_na}'), so the quarterly rate it states times four ($0.72; "
                         f"'{div20}'; the SYK reading; no release states a rate)"),
                  9.5, f"the FY2020 10-K's components of sales growth, Cytiva included: '{core20}'",
                  why(biz20, seg3b, "FY2020 10-K", cyc_h20), buy["DH104"], reads("FY2020 10-K", "DH104"),
                  {"key_tail": tail3,
                   "eps_note_0709": (f"the 10-K has no Item 6 ('{item6_na}'), so 2018-2020 come from its statement of earnings (whole "
                                     f"millions, the rounded figures replacing the exact ones) and 2011-2017 are carried; 2015-2020 are "
                                     f"{gaap_rule}, from continuing operations without Envista, per common share; Cytiva from its "
                                     "2020-03-31 completion as published")})
    vintages = [v15, v16, v17, v18]

    # ── prints: GAAP figures from each release's statement of earnings (continuing operations once a business is discontinued; net
    # earnings before the preferred dividends for the margin), diluted EPS per common share from continuing operations as reported (the
    # adjusted figures remove amortization); core growth as the release states it (including Cytiva from Q2 2020) ──
    amort = "the adjusted figures also remove amortization"
    P = [
        ("Q4 2017", "DH79", ["Sales | 5,085.7 | 4,584.3 | 18,329.7 | 16,882.4", "Operating profit | 946.1 | 728.6 | 3,021.2 | 2,750.9",
                             "Net earnings from continuing operations | 856.6 | 747.0 | 2,469.8 | 2,153.4", "Diluted | 1.21 | 1.07 | 3.50 | 3.08",
                             "Diluted | 707.6 | 701.9 | 706.1 | 699.8", "Core Revenue Growth from Continuing Operations (Non-GAAP) 2 | 5.5% | 3.5%"],
         "For the fourth quarter 2017, revenues increased 11.0% year-over-year to $5.1 billion, with non-GAAP core revenue growth of 5.5%.",
         dict(rev=5085.7, rev0=4584.3, oi=946.1, oi0=728.6, ni=856.6, ni0=747.0, eps=1.21, eps0=1.07, sh=707.6, core=5.5),
         f"GAAP EPS from continuing operations, with the Tax Cuts and Jobs Act's remeasurement gain and transition tax ($1,219M and "
         f"$1,218M) and the quarter's discrete tax gains and investment gain ({amort})"),
        ("Q1 2018", "DH81", ["Sales | 4,695.4 | 4,205.7", "Operating profit | 743.0 | 617.0", "Net earnings from continuing operations | 566.6 | 483.8",
                             "Diluted | 0.80 | 0.69", "Diluted | 709.5 | 705.7", "Core Revenue Growth from Continuing Operations (Non-GAAP) 2 | 5.5% | 9.5%"],
         "For the first quarter 2018, revenues increased 11.5% year-over-year to $4.7 billion, with non-GAAP core revenue growth of 5.5%.",
         dict(rev=4695.4, rev0=4205.7, oi=743.0, oi0=617.0, ni=566.6, ni0=483.8, eps=0.80, eps0=0.69, sh=709.5, core=5.5),
         f"GAAP EPS from continuing operations (the year-ago operating profit as this release shows it; {amort})"),
        ("Q2 2018", "DH82", ["Sales | 4,981.0 | 4,510.1 | 9,676.4 | 8,715.8", "Operating profit | 867.5 | 676.7 | 1,610.5 | 1,293.7",
                             "Net earnings from continuing operations | 673.8 | 557.3 | 1,240.4 | 1,041.1", "Diluted | 0.95 | 0.79 | 1.75 | 1.48",
                             "Diluted | 709.5 | 705.4 | 709.5 | 705.5", "Core Revenue Growth from Continuing Operations (Non-GAAP) 2 | 6.0% | 5.5%"],
         "For the second quarter 2018, revenues increased 10.5% year-over-year to $5.0 billion, with non-GAAP core revenue growth of 6.0%.",
         dict(rev=4981.0, rev0=4510.1, oi=867.5, oi0=676.7, ni=673.8, ni0=557.3, eps=0.95, eps0=0.79, sh=709.5, core=6.0),
         f"GAAP EPS from continuing operations (IDT from its April 2018 completion, as published; {amort})"),
        ("Q3 2018", "DH83", ["Sales | 4,853.1 | 4,528.2 | 14,529.5 | 13,244.0", "Operating profit | 830.7 | 759.2 | 2,441.2 | 2,052.9",
                             "Net earnings from continuing operations | 663.7 | 572.1 | 1,904.1 | 1,613.2", "Diluted | 0.93 | 0.81 | 2.68 | 2.29",
                             "Diluted | 710.6 | 705.6 | 709.9 | 705.5", "Core Revenue Growth from Continuing Operations (Non-GAAP) 2 | 6.5% | 6.0%"],
         "For the third quarter 2018, revenues increased 7.0% year-over-year to $4.9 billion, with non-GAAP core revenue growth of 6.5%.",
         dict(rev=4853.1, rev0=4528.2, oi=830.7, oi0=759.2, ni=663.7, ni0=572.1, eps=0.93, eps0=0.81, sh=710.6, core=6.5),
         f"GAAP EPS from continuing operations ({amort})"),
        ("Q4 2018", "DH85", ["Sales | 5,363.5 | 5,085.7 | 19,893.0 | 18,329.7", "Operating profit | 962.6 | 937.5 | 3,403.8 | 2,990.4",
                             "Net earnings from continuing operations | 746.8 | 856.6 | 2,650.9 | 2,469.8", "Diluted | 1.05 | 1.21 | 3.74 | 3.50",
                             "Diluted | 711.2 | 707.6 | 710.2 | 706.1", "Core Revenue Growth from Continuing Operations (Non-GAAP) 2 | 5.5% | 6.0%"],
         "For the fourth quarter 2018, revenues increased 5.5% year-over-year to $5.4 billion, with non-GAAP core revenue growth of 5.5%.",
         dict(rev=5363.5, rev0=5085.7, oi=962.6, oi0=937.5, ni=746.8, ni0=856.6, eps=1.05, eps0=1.21, sh=711.2, core=5.5),
         f"GAAP EPS from continuing operations (the year-ago quarter with the Tax Cuts and Jobs Act items and discrete tax gains; {amort})"),
        ("Q1 2019", "DH89", ["Sales | 4,879.9 | 4,695.4", "Operating profit | 723.8 | 743.0", "Net earnings | 333.8 | 566.6", "Diluted | 0.46 | 0.80",
                             "Diluted | 718.5 | 709.5", "Core revenue growth (non-GAAP) | 5.5%"],
         "For the first quarter 2019, revenues increased 4.0% year-over-year to $4.9 billion, with non-GAAP core revenue growth of 5.5%.",
         dict(rev=4879.9, rev0=4695.4, oi=723.8, oi0=743.0, ni=333.8, ni0=566.6, eps=0.46, eps0=0.80, sh=718.5, core=5.5),
         "GAAP diluted EPS per common share after the mandatory convertible preferred dividends (from the March 2019 offering), with the "
         f"quarter's discrete tax charges related to the Dental separation ({amort})"),
        ("Q2 2019", "DH90", ["Sales | 5,156.6 | 4,981.0 | 10,036.5 | 9,676.4", "Operating profit | 883.8 | 867.5 | 1,607.6 | 1,610.5",
                             "Net earnings | 731.3 | 673.8 | 1,065.1 | 1,240.4", "Diluted | 0.97 | 0.95 | 1.43 | 1.75",
                             "Diluted | 727.9 | 709.5 | 723.2 | 709.5", "Core revenue growth (Non-GAAP) | 5.5% | 5.5%"],
         "For the second quarter 2019, revenues increased 3.5% year-over-year to $5.2 billion, with non-GAAP core revenue growth of 5.5%.",
         dict(rev=5156.6, rev0=4981.0, oi=883.8, oi0=867.5, ni=731.3, ni0=673.8, eps=0.97, eps0=0.95, sh=727.9, core=5.5),
         f"GAAP diluted EPS per common share after the preferred dividends ({amort})"),
        ("Q3 2019", "DH92", ["Sales | 5,037.3 | 4,853.1 | 15,073.8 | 14,529.5", "Operating profit | 834.8 | 830.7 | 2,442.4 | 2,441.2",
                             "Net earnings | 673.9 | 663.7 | 1,739.0 | 1,904.1", "Diluted | 0.89 | 0.93 | 2.32 | 2.68",
                             "Diluted | 729.3 | 710.6 | 725.2 | 709.9", "Core revenue growth (Non-GAAP) | 5.0% | 5.5%"],
         "For the third quarter 2019, revenues increased 4.0% year-over-year to $5.0 billion, with non-GAAP core revenue growth of 5.0%.",
         dict(rev=5037.3, rev0=4853.1, oi=834.8, oi0=830.7, ni=673.9, ni0=663.7, eps=0.89, eps0=0.93, sh=729.3, core=5.0),
         "GAAP diluted EPS per common share, after the preferred dividends and Envista's noncontrolling interest (Envista listed on "
         f"2019-09-18; the net margin on net earnings before the noncontrolling interest, as the statement shows it; {amort})"),
        ("Q4 2019", "DH95", ["Sales | 4,868.4 | 4,604.5 | 17,911.1 | 17,048.5", "Operating profit | 961.7 | 863.4 | 3,269.4 | 3,055.1",
                             "Net earnings from continuing operations | 792.9 | 683.8 | 2,432.3 | 2,406.3", "Diluted | 1.07 | 0.96 | 3.26 | 3.39",
                             "Diluted | 726.3 | 711.2 | 725.5 | 710.2", "Core revenue growth from continuing operations (Non-GAAP) | 6.0% | 6.0%"],
         "For the fourth quarter 2019, revenues increased 5.5% year-over-year to $4.9 billion, with non-GAAP core revenue growth of 6.0%.",
         dict(rev=4868.4, rev0=4604.5, oi=961.7, oi0=863.4, ni=792.9, ni0=683.8, eps=1.07, eps0=0.96, sh=726.3, core=6.0),
         "GAAP diluted EPS per common share from continuing operations (Envista discontinued, the year-ago quarter restated; the "
         f"GE Biopharma transaction costs in; {amort})"),
        ("Q1 2020", "DH99", ["Sales | 4,343.1 | 4,220.2", "Operating profit | 697.5 | 719.7", "Net earnings from continuing operations | 595.1 | 332.3",
                             "Diluted | 0.81 | 0.45", "Diluted | 707.9 | 718.5", "Core revenue growth (Non-GAAP) | 4.5%"],
         "Revenues increased 3.0% year-over-year to $4.3 billion, with non-GAAP core revenue growth of 4.5%.",
         dict(rev=4343.1, rev0=4220.2, oi=697.5, oi0=719.7, ni=595.1, ni0=332.3, eps=0.81, eps0=0.45, sh=707.9, core=4.5),
         "GAAP diluted EPS per common share from continuing operations (the year-ago quarter with its discrete tax charges; Cytiva from its "
         f"2020-03-31 completion, as published; {amort})"),
        ("Q2 2020", "DH100", ["Sales | 5,297.4 | 4,444.5 | 9,640.5 | 8,664.7", "Operating profit | 844.6 | 811.7 | 1,542.1 | 1,531.4",
                              "Net earnings from continuing operations | 927.3 | 676.4 | 1,522.4 | 1,008.7", "Diluted | 1.24 | 0.90 | 2.06 | (b) | 1.36",
                              "Diluted | 718.2 | 727.9 | 713.1 | 723.2", "Core sales growth including Cytiva (non-GAAP) | 3.5% | 4.0%"],
         "Revenues increased 19.0% year-over-year to $5.3 billion, with 3.5% non-GAAP core revenue growth including Cytiva.",
         dict(rev=5297.4, rev0=4444.5, oi=844.6, oi0=811.7, ni=927.3, ni0=676.4, eps=1.24, eps0=0.90, sh=718.2, core=3.5),
         "GAAP diluted EPS per common share from continuing operations, with the quarter's gain on the sale of product lines and the Cytiva "
         f"acquisition charges; core growth including Cytiva as the release states it ({amort})"),
        ("Q3 2020", "DH101", ["Sales | 5,883.2 | 4,378.0 | 15,523.7 | 13,042.7", "Operating profit | 1,087.6 | 776.3 | 2,629.7 | 2,307.7",
                              "Net earnings from continuing operations | 883.5 | 630.7 | 2,405.9 | 1,639.4", "Diluted | 1.16 | 0.84 | 3.22 | 2.20",
                              "Diluted | 724.3 | 729.3 | 716.8 | 725.2", "Core sales growth including Cytiva (non-GAAP) | 14.0% | 7.5%"],
         "Revenues increased 34.5% year-over-year to $5.9 billion, with 14.0% non-GAAP core revenue growth including Cytiva.",
         dict(rev=5883.2, rev0=4378.0, oi=1087.6, oi0=776.3, ni=883.5, ni0=630.7, eps=1.16, eps0=0.84, sh=724.3, core=14.0),
         f"GAAP diluted EPS per common share from continuing operations ({amort})"),
        ("Q4 2020", "DH103", ["Sales | 6,760 | 4,868 | 22,284 | 17,911", "Operating profit | 1,601 | 961 | 4,231 | 3,269",
                              "Net earnings from continuing operations | 1,241 | 793 | 3,646 | 2,432", "Diluted | 1.66 | 1.07 | 4.89 | 3.26",
                              "Diluted | 724.5 | 726.3 | 718.7 | 725.5", "Core sales growth including Cytiva (non-GAAP) | 15.5% | 9.5%"],
         "For the fourth quarter 2020, revenues increased 39.0% year-over-year to $6.8 billion, with 15.5% non-GAAP core revenue growth including Cytiva.",
         dict(rev=6760.0, rev0=4868.0, oi=1601.0, oi0=961.0, ni=1241.0, ni0=793.0, eps=1.66, eps0=1.07, sh=724.5, core=15.5),
         f"GAAP diluted EPS per common share from continuing operations (whole millions from this release; {amort})"),
        ("Q1 2021", "DH106", ["Sales | 6,858 | 4,343", "Operating profit | 1,997 | 698", "Net earnings | 1,702 | 595", "Diluted | 2.29 | 0.81",
                              "Diluted | 735.1 | 707.9", "Core sales growth including Cytiva (non-GAAP) | 30.0%"],
         "Revenues increased 58.0% year-over-year to $6.9 billion, with 30.0% non-GAAP core revenue growth including Cytiva.",
         dict(rev=6858.0, rev0=4343.0, oi=1997.0, oi0=698.0, ni=1702.0, ni0=595.0, eps=2.29, eps0=0.81, sh=735.1, core=30.0),
         f"GAAP diluted EPS per common share ({amort})"),
        ("Q2 2021", "DH107", ["Sales | 7,218 | 5,297 | 14,076 | 9,640", "Operating profit | 2,005 | 844 | 4,002 | 1,542",
                              "Net earnings from continuing operations | 1,699 | 927 | 3,401 | 1,522", "Diluted | 2.28 | 1.24 | 4.57 | 2.06 | (a)",
                              "Diluted | 736.0 | 718.2 | 735.6 | 713.1", "Revenues increased 36.5% year-over-year to $7.2 billion, with 31.5% non-GAAP core revenue growth."],
         "Revenues increased 36.5% year-over-year to $7.2 billion, with 31.5% non-GAAP core revenue growth.",
         dict(rev=7218.0, rev0=5297.0, oi=2005.0, oi0=844.0, ni=1699.0, ni0=927.0, eps=2.28, eps0=1.24, sh=736.0, core=31.5),
         "GAAP diluted EPS per common share from continuing operations (the quarter's earnings from discontinued operations, $0.12, left "
         f"out; Aldevron pending; {amort})"),
        ("Q3 2021", "DH108", ["Sales | 7,229 | 5,884 | 21,305 | 15,524", "Operating profit | 1,309 | 1,088 | 5,311 | 2,630",
                              "Net earnings from continuing operations | 1,158 | 883 | 4,559 | 2,405", "Diluted | 1.54 | 1.16 | 6.10 | (a) | 3.22 | (a)",
                              "Diluted | 727.0 | 724.3 | 736.4 | 716.8", "Revenues increased 23.0% year-over-year to $7.2 billion, with 20.5% non-GAAP core revenue growth."],
         "Revenues increased 23.0% year-over-year to $7.2 billion, with 20.5% non-GAAP core revenue growth.",
         dict(rev=7229.0, rev0=5884.0, oi=1309.0, oi0=1088.0, ni=1158.0, ni0=883.0, eps=1.54, eps0=1.16, sh=727.0, core=20.5),
         f"GAAP diluted EPS per common share from continuing operations (Aldevron from its August 2021 completion, as published; {amort})"),
    ]
    qs = [p[0] for p in P]
    nxt = {q: qs[i + 1] for i, q in enumerate(qs[:-1])}
    nxt["Q3 2021"] = "Q4 2021"
    prints = []
    for q, sid, rows, core_q, r, note in P:
        for row in rows:
            need(sid, row)
        need(sid, core_q)
        fy, qq = int(q[-4:]), int(q[1])
        k = lambda x: int(round(x * 1000))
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
    fa = {"Q4 2017": dict(fy=2017, eps=3.50, rev=18329.7, rev0=16882.4, sh=706.1, oi=3021.2, pti=2938.8, tax=469.0, core=3.5,
                          core_note="'Core Revenue Growth from Continuing Operations (Non-GAAP) 2 | 5.5% | 3.5%' (the year's column)",
                          restates={}, label="GAAP, continuing",
                          rows=["Earnings from continuing operations before income taxes | 979.0 | 696.4 | 2,938.8 | 2,611.3",
                                "Income taxes | (122.4) | 50.6 | (469.0) | (457.9)",
                                "Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 1.21 | 1.07 | 3.50 | 3.08"]),
          "Q4 2018": dict(fy=2018, eps=3.74, rev=19893.0, rev0=18329.7, sh=710.2, oi=3403.8, pti=3292.8, tax=641.9, core=6.0,
                          core_note="'Core Revenue Growth from Continuing Operations (Non-GAAP) 2 | 5.5% | 6.0%' (the year's column)",
                          restates={}, label="GAAP, continuing",
                          rows=["Earnings from continuing operations before income taxes | 943.3 | 979.0 | 3,292.8 | 2,938.8",
                                "Income taxes | (196.5) | (122.4) | (641.9) | (469.0)",
                                "Diluted Net Earnings Per Share from Continuing Operations (GAAP) | 1.05 | 1.21 | 3.74 | 3.50"]),
          "Q4 2019": dict(fy=2019, eps=3.26, rev=17911.1, rev0=17048.5, sh=725.5, oi=3269.4, pti=3305.3, tax=873.0, core=6.0,
                          core_note="'Core revenue growth from continuing operations (Non-GAAP) | 6.0% | 6.0%' (the year's column)",
                          restates={"2018": 3.39}, restates_label="GAAP, continuing without Envista, the Q4 2019 release",
                          label="GAAP, continuing without Envista, per common share",
                          rows=["Earnings from continuing operations before income taxes | 975.5 | 847.5 | 3,305.3 | 2,961.9",
                                "Income taxes | (182.6) | (163.7) | (873.0) | (555.6)",
                                "Diluted Net Earnings Per Common Share from Continuing Operations (GAAP) | 1.07 | 0.96 | 3.26 | 3.39"]),
          "Q4 2020": dict(fy=2020, eps=4.89, rev=22284.0, rev0=17911.0, sh=718.7, oi=4231.0, pti=4495.0, tax=849.0, core=9.5,
                          core_note="'Core sales growth including Cytiva (non-GAAP) | 15.5% | 9.5%' (the year's column)",
                          restates={}, label="GAAP, continuing, per common share",
                          rows=["Earnings from continuing operations before income taxes | 1,542 | 975 | 4,495 | 3,305",
                                "Income taxes | (301) | (182) | (849) | (873)",
                                "Diluted Net Earnings Per Common Share from Continuing Operations (GAAP) | 1.66 | 1.07 | 4.89 | 3.26"])}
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
                              "normalization_note": (f"{lbl} ${x['eps']:.2f} {x['label']}, from the {p['quarter']} release (its adjusted "
                                                     "figure also removes amortization, which recurs)"),
                              "restates": x["restates"], "basis": "GAAP"}
            if "restates_label" in x:
                p["fy_actual"]["restates_label"] = x["restates_label"]

    # ── guides: the fiscal-year EPS ranges (the forecast table's GAAP range; the company's adjusted range, which also removes the
    # amortization of acquisition-related intangible assets, shown only) ──
    G = []
    amort_why = ("the company's adjusted range also removes the amortization of acquisition-related intangible assets, which recurs (the "
                 "AVGO, PFE, V, TMO, SYK and AMGN rule), so the GAAP range in the release's forecast table is the year's guide, one-offs "
                 "in as published")

    def guide(fy, sid, q, eps, adj, quote_, qnote, note, gaap_row, adj_row):
        need(sid, quote_)
        need(sid, gaap_row)
        need(sid, adj_row)
        G.append({"fy": fy, "published": SRC[sid][0], "source": sid, "doc": f"{q} release", "quote": quote_, "eps_guide": eps,
                  "basis": "GAAP", "q_eps_note": need(sid, qnote), "note": note, "gaap_row": gaap_row, "adj_range": adj,
                  "adj_row": adj_row, "adj_why": amort_why})

    FG = "Forecasted Diluted Net Earnings Per Share from Continuing Operations (GAAP)"
    FA = "Forecasted Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP)"
    guide(2018, "DH79", "Q4 2017", [3.50, 3.60], [4.25, 4.35],
          "For the full year 2018, the Company anticipates that diluted net earnings per share will be in the range of $3.50 to $3.60.",
          "For the first quarter of 2018, the Company anticipates that diluted net earnings per share will be in the range of $0.71 to $0.74 and non-GAAP adjusted diluted net earnings per share will be in the range of $0.90 to $0.93.",
          "GAAP from continuing operations", f"{FG} | 0.71 | 0.74 | 3.50 | 3.60", f"{FA} 1 | 0.90 | 0.93 | 4.25 | 4.35")
    guide(2018, "DH81", "Q1 2018", [3.62, 3.69], [4.38, 4.45],
          "For the full year 2018, the Company now anticipates that diluted net earnings per share will be in the range of $3.62 to $3.69.",
          "For the second quarter 2018, the Company anticipates that diluted net earnings per share will be in the range of $0.88 to $0.91 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.07 to $1.10.",
          "GAAP from continuing operations (with the pending IDT acquisition, closed after the quarter, as published)",
          f"{FG} | 0.88 | 0.91 | 3.62 | 3.69", f"{FA} | 1.07 | 1.10 | 4.38 | 4.45")
    guide(2018, "DH82", "Q2 2018", [3.64, 3.71], [4.43, 4.50],
          "For the full year 2018, the Company now anticipates that diluted net earnings per share will be in the range of $3.64 to $3.71.",
          "For the third quarter 2018, the Company anticipates that diluted net earnings per share will be in the range of $0.85 to $0.88 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.05 to $1.08.",
          "GAAP from continuing operations", f"{FG} | 0.85 | 0.88 | 3.64 | 3.71", f"{FA} | 1.05 | 1.08 | 4.43 | 4.50")
    guide(2018, "DH83", "Q3 2018", [3.72, 3.75], [4.49, 4.52],
          "For the full year 2018, the Company is increasing its diluted net earnings per share guidance to a range of $3.72 to $3.75 versus previous guidance of $3.64 to $3.71.",
          "For the fourth quarter 2018, the Company anticipates that diluted net earnings per share will be in the range of $1.04 to $1.07 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.25 to $1.28.",
          "GAAP from continuing operations", f"{FG} | 1.04 | 1.07 | 3.72 | 3.75", f"{FA} | 1.25 | 1.28 | 4.49 | 4.52")
    guide(2019, "DH85", "Q4 2018", [3.85, 3.95], [4.75, 4.85],
          "For the full year 2019, the Company anticipates that diluted net earnings per share will be in the range of $3.85 to $3.95.",
          "For the first quarter of 2019, the Company anticipates that diluted net earnings per share will be in the range of $0.78 to $0.81 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.00 to $1.03.",
          "GAAP from continuing operations (with the Dental separation's costs)", f"{FG} | 0.78 | 0.81 | 3.85 | 3.95",
          f"{FA} | 1.00 | 1.03 | 4.75 | 4.85")
    FG2, FA2 = "Forecasted Diluted Net Earnings Per Share (GAAP)", "Forecasted Adjusted Diluted Net Earnings Per Share (Non-GAAP)"
    guide(2019, "DH89", "Q1 2019", [3.34, 3.42], [4.72, 4.80],
          "For the full year 2019, the Company now anticipates that diluted net earnings per share will be in the range of $3.34 to $3.42 versus previous guidance of $3.85 to $3.95.",
          "For the second quarter 2019, the Company anticipates that diluted net earnings per share will be in the range of $0.89 to $0.92 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.13 to $1.16.",
          "GAAP per common share: '" + need("DH89", "This updated guidance reflects the dilution related to our recent equity offerings to "
                                                     "fund the GE Biopharma acquisition, partially offset by our first quarter 2019 performance.")
          + "' (the pending acquisition's financing in, its earnings not; used as published)",
          f"{FG2} | 0.89 | 0.92 | 3.34 | 3.42", f"{FA2} | 1.13 | 1.16 | 4.72 | 4.80")
    guide(2019, "DH90", "Q2 2019", [3.38, 3.43], [4.75, 4.80],
          "For the full year 2019, the Company now anticipates that diluted net earnings per share will be in the range of $3.38 to $3.43 versus previous guidance of $3.34 to $3.42.",
          "For the third quarter 2019, the Company anticipates that diluted net earnings per share will be in the range of $0.86 to $0.89 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.12 to $1.15.",
          "GAAP per common share", f"{FG2} | 0.86 | 0.89 | 3.38 | 3.43", f"{FA2} | 1.12 | 1.15 | 4.75 | 4.80")
    guide(2019, "DH92", "Q3 2019", [3.38, 3.41], [4.74, 4.77],
          "For the full year 2019, the Company now anticipates that diluted net earnings per share will be in the range of $3.38 to $3.41 versus previous guidance of $3.38 to $3.43.",
          "For the fourth quarter 2019, the Company anticipates that diluted net earnings per share will be in the range of $1.06 to $1.09 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.32 to $1.35.",
          "GAAP per common share: '" + need("DH92", "Both GAAP and non-GAAP earnings per share figures include the dilution from the 19.4% "
                                                     "non-controlling interest of Envista the Company no longer owns.") + "'",
          f"{FG2} | 1.06 | 1.09 | 3.38 | 3.41", f"{FA2} | 1.32 | 1.35 | 4.74 | 4.77")
    pend20 = need("DH95", "These first quarter and full year 2020 estimated results do not include the impact of earnings from the pending GE "
                          "Biopharma acquisition, which is expected to close in the first quarter of 2020.")
    guide(2020, "DH95", "Q4 2019", [3.96, 4.06], [4.80, 4.90],
          "For the full year 2020, the Company anticipates that diluted net earnings per share will be in the range of $3.96 to $4.06 and non-GAAP adjusted diluted net earnings per share will be $4.80 to $4.90, which assumes non-GAAP core revenue growth of approximately 5.0%.",
          "For the first quarter 2020, the Company anticipates that diluted net earnings per share will be in the range of $0.78 to $0.81 and non-GAAP adjusted diluted net earnings per share will be in the range of $1.06 to $1.09.",
          f"GAAP per common share from continuing operations, without the pending GE Biopharma acquisition ('{pend20}'; used as published, "
          "the pending-deal rule)",
          "Forecasted Diluted Net Earnings Per Common Share from Continuing Operations (GAAP) | 0.78 | 0.81 | 3.96 | 4.06",
          "Forecasted Adjusted Diluted Net Earnings Per Common Share from Continuing Operations (Non-GAAP) | 1.06 | 1.09 | 4.80 | 4.90")

    # the fiscal-year core revenue growth guides (points) and the next-quarter core growth guides (a range for the next quarter, or an
    # estimate for the quarter just ended: the TMO and AMD rule)
    rg_note = ("the fiscal year's core revenue growth (Danaher's organic measure, the basis of the prints' core growth): method r2's "
               "fiscal-year revenue guide, ahead of the latest quarter (the MMM and PG organic rule)")
    RG = [{"fy": 2020, "published": SRC["DH95"][0], "source": "DH95", "doc": "Q4 2019 release",
           "quote": need("DH95", "non-GAAP adjusted diluted net earnings per share will be $4.80 to $4.90, which assumes non-GAAP core revenue "
                                 "growth of approximately 5.0%."), "core_range": [5.0, 5.0],
           "note": rg_note + "; 'approximately 5.0%' a point"},
          {"fy": 2021, "published": SRC["DH107"][0], "source": "DH107", "doc": "Q2 2021 release",
           "quote": need("DH107", "For the full year 2021, the Company now anticipates that the non-GAAP core revenue growth rate including "
                                  "Cytiva will be approximately 20%."), "core_range": [20.0, 20.0],
           "note": rg_note + "; 'approximately 20%' a point (the Q1 2021 release's 'high-teens percent range' is words: no field)"}]
    QG = []
    for quarter, sid, rng, quote_, kind in [
            ("Q1 2020", "DH98", [4.5, 4.5], "announced today that for the quarter ended April 3, 2020 it expects revenue growth of approximately "
                                            "3.0% and non-GAAP core revenue growth of approximately 4.5%.",
             "an estimate for the quarter just ended, read as its guide (the TMO and AMD rule)"),
            ("Q2 2020", "DH99", [-10.0, 0.0], "For the second quarter 2020 the Company anticipates that non-GAAP core revenue growth including "
                                              "Cytiva will be in the range of approximately flat to down 10%.",
             "the next quarter's range ('flat' is 0), including Cytiva as the later prints state it"),
            ("Q4 2020", "DH102", [15.0, 15.0], "For the fourth quarter 2020, estimated revenues increased approximately 38.5% year-over-year, "
                                               "with approximately 15.0% estimated non-GAAP core revenue growth including Cytiva.",
             "an estimate for the quarter just ended, read as its guide (the TMO and AMD rule)"),
            ("Q1 2021", "DH105", [29.0, 29.0], "For the quarter ended April 2, 2021, the Company expects revenue growth to be approximately 57.0% "
                                               "and non-GAAP core revenue growth including Cytiva to be approximately 29.0%.",
             "an estimate for the quarter just ended, read as its guide (the TMO and AMD rule)")]:
        QG.append({"quarter": quarter, "fy": int(quarter[-4:]), "q": int(quarter[1]), "published": SRC[sid][0], "source": sid,
                   "doc": SRC[sid][2].split(" (")[0].replace("Danaher Corporation ", ""), "quote": need(sid, quote_), "core_range": rng,
                   "note": kind})
    need("DH99", "Core revenue growth including Cytiva (Non-GAAP) | Flat to (10.0%)")
    WD = [{"fy": 2020, "published": SRC["DH98"][0], "source": "DH98",
           "quote": need("DH98", "Due to the evolving and uncertain impact of the COVID-19 pandemic, Danaher also announced that it is "
                                 "withdrawing its previously communicated 2020 financial guidance, which was provided on January 30, 2020."),
           "note": ("the 2020 EPS range and core revenue assumption of the Q4 2019 release are void from this date (the SPGI, UNH, MMM and "
                    "ADBE `withdrawn` encoding); no later filing of 2020 gives a 2020 EPS or fiscal-year revenue figure, so FY19's EPS stands "
                    "(the rollover rule)")}]

    # the one-off test (the AAPL FY2002 test and its mirror): each year's items other than amortization, net after tax ($ millions) =
    # (adjusted less GAAP EPS) x diluted shares less the after-tax amortization the release states
    need("DH79", "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 1.19 | 1.05 | 4.03 | 3.61")
    need("DH79", "After-tax | 132.5 | 123.9 | 523.5 | 449.7 | 134.4 | 537.1")
    need("DH85", "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 1.28 | 1.19 | 4.52 | 4.03")
    need("DH85", "After-tax | 143.0 | 132.5 | 563.4 | 523.5 | 144.2 | 573.3")
    need("DH95", "Adjusted Diluted Net Earnings Per Common Share from Continuing Operations (Non-GAAP) | 1.28 | 1.14 | 4.42 | 4.05")
    need("DH95", "After-tax | 125.1 | 125.8 | 504.1 | 494.5 | 125.1 | 499.9")
    need("DH103", "Adjusted Diluted Net Earnings Per Common Share from Continuing Operations (Non-GAAP) | 2.08 | 1.28 | 6.31 | 4.42")
    need("DH103", "After-tax | 270 | 125 | 915 | 504")
    tests = [(2017, "DH79", 4.03, 3.50, 706.1, 523.5, 2469.8,
              "the Tax Act's remeasurement gain and transition tax (net $1M), the discrete tax gains, the investment gain and the "
              "acquisition-matter gains against the 2017 restructuring"),
             (2018, "DH85", 4.52, 3.74, 710.2, 563.4, 2650.9,
              "the IDT transaction costs and Dental separation costs and taxes against the discrete tax gains and acquisition-matter gain"),
             (2019, "DH95", 4.42, 3.26, 725.5, 504.1, 2432.3,
              "the GE Biopharma transaction costs, the debt and pension charges and the $215M of discrete tax charges"),
             (2020, "DH103", 6.31, 4.89, 718.7, 915.0, 3646.0,
              "the Cytiva acquisition charges and impairments against the gains on product line sales and investments and the tax items")]
    one_off = []
    for fy, sid, adj, gaap, sh, am, ni, what in tests:
        net = round((adj - gaap) * sh - am, 1)
        base_ = ni + net
        assert abs(net) < base_ / 2, fy
        one_off.append({"fy": fy, "source": sid,
                        "item": f"(adjusted ${adj:.2f} less GAAP ${gaap:.2f}) x {sh}M diluted shares less ${am:,.1f}M of after-tax amortization: {what}",
                        "items_m": net, "income_m": round(base_, 1),
                        "verdict": f"kept (net ${abs(net):,.1f}M of {'charges' if net > 0 else 'benefits'} after tax against ${base_:,.1f}M "
                                   "without them; under half)"})

    text_only = {
        "DH78_outlook_8k": ("the 8-K of 2018-01-08 (Item 2.02): '" + need("DH78", "Mr. Joyce will communicate that Danaher’s fourth quarter "
                            "2017 adjusted diluted net earnings per share and core revenue growth are both expected to be above the high-end of "
                            "the Company’s previously announced guidance ranges.") + "' (words for a quarter just ended: no field)"),
        "DH84_outlook_8k": ("the 8-K of 2019-01-07 (Item 2.02): '" + need("DH84", "Mr. Joyce will communicate that fourth quarter 2018 core "
                            "revenue growth is expected to be above the Company’s previously announced guidance and adjusted diluted net "
                            "earnings per share is expected to be at or near the high-end of the Company’s previously announced guidance.")
                            + "' (words: no field)"),
        "DH94_outlook_8k": ("the 8-K of 2020-01-13 (Item 2.02): '" + need("DH94", "Mr. Joyce will communicate that fourth quarter 2019 core "
                            "revenue growth is expected to be above the Company’s previously announced guidance, driven by better performance "
                            "in its Life Sciences and Diagnostics segments.") + "' (words: no field)"),
        "DH87_ge_biopharma": ("the 8-K of 2019-02-25: '" + need("DH87", "Danaher will acquire from GE (the “Acquisition”) the Biopharma "
                              "business of the Life Sciences business of GE (the “Biopharma Business”) for an aggregate purchase price of "
                              "approximately $21.4 billion in cash, subject to certain adjustments.") + "' (pending: text until its "
                              "2020-03-31 completion, 8-K of 2020-04-01, then in the figures as published as Cytiva; pro forma unused)"),
        "DH88_mcps": ("the 8-K of 2019-03-01: the 4.75% Mandatory Convertible Preferred Stock, Series A, and a concurrent common stock "
                      "offering to fund the acquisition; the 5.00% Series B of May 2020 (8-K of 2020-05-12, listed): the preferred dividends "
                      "reach the models through EPS per common share and the issuance through the diluted shares, as published"),
        "DH91_envista_ipo": ("the 8-K of 2019-09-20: '" + need("DH91", "In connection with the Separation, Envista completed its previously "
                             "announced initial public offering (the “IPO”) of 30,783,200 shares of its common stock") + "' (Envista "
                             "consolidated with a noncontrolling interest until the split-off, as published)"),
        "DH93_envista_splitoff": ("the 8-K of 2019-12-18: '" + need("DH93", "Pursuant to the exchange offer, Danaher accepted an aggregate of "
                                  "22,921,984 shares of Danaher common stock from its stockholders in exchange for 127,868,000 shares of Envista "
                                  "common stock owned by Danaher.") + "' (an exchange, not a pro rata distribution, so Yahoo records no "
                                  "factor: the PG Folgers and DHR 2015 Communications rule; the shares reach the models through the diluted "
                                  "counts; Envista a discontinued operation from the Q4 2019 release; the pro forma exhibit of the same day's "
                                  "Item 7.01 8-K unused)"),
        "words_guides": ("the next-quarter core growth outlooks in words give no field: the Q2 2020 release's 'mid- to high-single digit', the "
                         "Q3 2020 release's 'low-double digit', the Q4 2020 release's 'mid to high-teens', the Q1 2021 release's 'mid-20 "
                         "percent' (and the year's 'high-teens percent range'), the Q2 2021 release's 'mid- to high-teens' and the Q3 2021 "
                         "release's 'low-to-mid teens' (and the year's 'more than 20%', a bound)"),
        "fy2021_bound": ("the Q3 2021 release's 'more than 20%' for the year's core growth including Cytiva is a one-sided bound: no "
                         "field, and it does not withdraw the Q2 2021 release's 'approximately 20%', which stands to the Q4 2021 print"),
        "no_eps_guide_2021": ("no filing of 2020-04-13 to 2021-12-31 states an EPS range for 2020 or 2021 (the releases from Q1 2020 give "
                              "core revenue growth outlooks only), so FY19's and then FY20's EPS stand (the rollover rule)"),
    }
    need("DH100", "For the third quarter 2020 the Company anticipates that non-GAAP core revenue growth including Cytiva will be in the "
                  "mid- to high-single digit range.")
    need("DH101", "For the fourth quarter 2020 the Company anticipates that non-GAAP core revenue growth including Cytiva will be in the "
                  "low-double digit range.")
    need("DH103", "For the first quarter 2021 the Company anticipates that non-GAAP core revenue growth including Cytiva will be in the "
                  "mid to high-teens range.")
    need("DH106", "For the full year 2021, the Company now anticipates that the non-GAAP core revenue growth rate including Cytiva will be "
                  "in the high-teens percent range.")
    need("DH108", "For the full year 2021, the Company now anticipates that the non-GAAP core revenue growth rate including Cytiva will be "
                  "more than 20%.")
    need("DH97", "Danaher completed the acquisition of the Biopharma business of the Life Sciences business of GE")

    # ── assemble, asserting every earlier fact is unchanged ──
    for kk, s in sources.items():
        assert START <= s["published"] <= CUT, kk
    f["sources"].update(sources)
    f["history_vintages"] += vintages
    f["prints"] += prints
    f["guides"] += G
    f["rev_guides"] = old["rev_guides"] + RG
    f["q_rev_guides"] = QG
    f["withdrawals"] = WD
    f["one_off_tests"] += one_off
    f["text_only"].update(text_only)
    f["no_guide_1821"] = {"note": ("from 2018-01-01 to 2020-04-12 each release states the year's EPS range in a forecast table (GAAP beside "
                                   "the adjusted range, which also removes amortization); the 8-K of 2020-04-13 withdraws the 2020 guidance "
                                   "and no filing to 2021-12-31 states an EPS range again; core revenue growth guides as encoded "
                                   "(rev_guides, q_rev_guides); no filing guides a margin in numbers")}
    f["_doc"] = old["_doc"].replace("and gen_dhr_1417.py (2014-2017) from the filings",
                                    "gen_dhr_1417.py (2014-2017) and gen_dhr_1821.py (2018-2021) from the filings")
    assert f["_doc"] != old["_doc"]
    for kk in old:
        if kk == "_doc":
            continue
        if isinstance(old[kk], list):
            assert f[kk][:len(old[kk])] == old[kk], kk
        elif isinstance(old[kk], dict):
            assert all(f[kk][x] == y for x, y in old[kk].items()), kk
        else:
            assert f[kk] == old[kk], kk
    out = a.out or OUT
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(f, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(D, "checklist_dhr_1821.json"), "w", encoding="utf-8") as fh:
        cl = {}
        for c in CHECK:
            cl.setdefault(os.path.join(D, c["file"]), []).append(c["text"])
        json.dump(cl, fh, ensure_ascii=False, indent=1)
    print(f"{out}: +{len(sources)} sources, +{len(vintages)} vintages, +{len(prints)} prints, +{len(G)} guides, +{len(RG)} revenue guides, "
          f"+{len(QG)} quarter guides; {len(CHECK)} quotations")
    for v in vintages:
        print(f"  vintage {v['published']}: EPS {v['eps_normalized']}")
    for p in prints:
        print(f"  {p['quarter']} {p['published']}: sales {p['sales_pct']:+.1f}% core {p['organic_pct']:+g} eps {p['eps_q']} ({p['eps_pct']:+.1f}%) "
              f"opm {p['opm_bp']:+.0f}bp nm {p['nm_bp']:+.0f}bp")
    for t in one_off:
        print(f"  one-off {t['fy']}: {t['verdict']}")


if __name__ == "__main__":
    main()
