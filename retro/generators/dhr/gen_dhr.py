#!/usr/bin/env python3
"""
Generate retro/facts/DHR.json (Danaher Corporation, NYSE: DHR, CIK 313616) for 2008-2009 from the filings, and the verbatim checklist.

    python3 -I retro/generators/dhr/gen_dhr.py --filings <dir>        # -> retro/facts/DHR.json, <dir>/checklist_dhr.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_dhr.json

<dir> is edgar.py's download folder (python3 retro/tools/edgar.py index 313616 <dir>; fetch 313616 <dir> --from 2006-10-01
--to 2010-02-20 --forms 8-K 10-K 10-Q 8-K/A; fetch 313616 <dir> --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A).
Every figure is typed once beside the row (or plain-text snippet) that holds it, and the script asserts that row is in the filing
(whitespace collapsed); every rate, margin and rule-T value is computed here. Read retro/README.md, "DHR", for the encodings.
A later batch appends with its own generator (gen_dhr_1013.py and on), asserting every fact here unchanged.
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "DHR.json")
A = "https://www.sec.gov/Archives/edgar/data/313616/"

# id: (published, filed, title, accession, document, supports)
SRC = {
    "DH1": ("2000-03-21", "filed 2000-03-21 (EDGAR gives the filing date only; counted as before the open)",
            "Danaher Corporation FY1999 10-K405 (exhibit 13, the annual report)", "0000928385-00-000790", "tenk/0000928385-00-000790/EX-13__2.rows.txt",
            "1997-1998 diluted shares (the statement of earnings)"),
    "DH2": ("2001-03-29", "filed 2001-03-29 (EDGAR gives the filing date only; counted as before the open)",
            "Danaher Corporation FY2000 10-K405 (exhibit 13, the annual report)", "0000928385-01-500160", "tenk/0000928385-01-500160/EX-13__dex13.txt",
            "rule T: the 1996-1997 changes (Selected Financial Data)"),
    "DH3": ("2002-03-28", "filed 2002-03-28 (EDGAR gives the filing date only; counted as before the open)",
            "Danaher Corporation FY2001 10-K405", "0000928385-02-001161", "tenk/0000928385-02-001161/10-K405__d10k405.txt",
            "1997 diluted EPS, 1999 diluted shares (Item 6, the EPS note); rule T: the 1997-1998 changes"),
    "DH4": ("2003-03-31", "accepted 2003-03-28 16:17 ET (after the close), so dated the next trading day",
            "Danaher Corporation FY2002 10-K", "0000928385-03-000928", "tenk/0000928385-03-000928/10-K__d10k.rows.txt",
            "1998 diluted EPS, 2000 diluted shares (Item 6, the statement of earnings); rule T: the 1998-1999 changes"),
    "DH5": ("2004-03-10", "accepted 2004-03-09 18:34 ET (after the close), so dated the next trading day",
            "Danaher Corporation FY2003 10-K", "0001104659-04-006799", "tenk/0001104659-04-006799/10-K__a04-3138_110k.rows.txt",
            "1999 diluted EPS, 2001 diluted shares; rule T: the 1999-2000 changes, 2003 core growth"),
    "DH6": ("2005-03-08", "accepted 2005-03-07 16:40 ET (after the close), so dated the next trading day",
            "Danaher Corporation FY2004 10-K", "0001193125-05-043666", "tenk/0001193125-05-043666/10-K__d10k.rows.txt",
            "2000 diluted EPS, 2002 diluted shares; rule T: the 2000-2001 changes, 2004 core growth"),
    "DH7": ("2006-03-16", "accepted 2006-03-15 17:09 ET (after the close), so dated the next trading day",
            "Danaher Corporation FY2005 10-K", "0001193125-06-055148", "tenk/0001193125-06-055148/10-K__d10k.rows.txt",
            "2001 diluted EPS, 2003 diluted shares; rule T: the 2001-2002 changes, 2005 core growth"),
    "DH8": ("2007-03-01", "accepted 2007-03-01 08:27 ET (before the open)",
            "Danaher Corporation FY2006 10-K", "0001193125-07-043522", "tenk/0001193125-07-043522/10-K__d10k.rows.txt",
            "Item 6 (2002-2006), the statements, segments, risk factors; rule T: the 2002-2004 changes, 2006 core growth"),
    "DH9": ("2007-01-25", "accepted 2007-01-24 19:02 ET (after the close), so dated the next trading day",
            "Danaher Corporation Q4 2006 earnings release (8-K, exhibit 99.1)", "0001193125-07-012069", "eightk/0001193125-07-012069/EX-99.1__dex991.rows.txt",
            "the Q4 2006 print; FY2006 adjusted EPS $3.24"),
    "DH10": ("2007-04-19", "accepted 2007-04-18 19:46 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q1 2007 earnings release (8-K, exhibit 99.1)", "0001193125-07-084206", "eightk/0001193125-07-084206/EX-99.1__dex991.rows.txt",
             "the Q1 2007 print"),
    "DH11": ("2007-07-19", "accepted 2007-07-18 17:54 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q2 2007 earnings release (8-K, exhibit 99.1)", "0001193125-07-157381", "eightk/0001193125-07-157381/EX-99.1__dex991.rows.txt",
             "the Q2 2007 print"),
    "DH12": ("2007-10-18", "accepted 2007-10-17 18:07 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q3 2007 earnings release (8-K, exhibit 99.1)", "0001193125-07-220459", "eightk/0001193125-07-220459/EX-99.1__dex991.rows.txt",
             "the Q3 2007 print"),
    "DH13": ("2007-11-01", "accepted 2007-10-31 16:31 ET (after the close), so dated the next trading day",
             "Danaher Corporation 8-K updating the FY2006 10-K's financial statements for the power quality business (discontinued)",
             "0001193125-07-231148", "eightk/0001193125-07-231148/EX-99.1__dex991.rows.txt",
             "the recast vintage: 2004-2006 from continuing operations (statements of earnings, cash flows, segments); rule T: the 2005-2006 changes"),
    "DH14": ("2008-01-24", "accepted 2008-01-23 17:53 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q4 2007 earnings release (8-K, exhibit 99.1)", "0001193125-08-010663", "eightk/0001193125-08-010663/EX-99.1__dex991.rows.txt",
             "the Q4 2007 print and FY2007 actuals; FY2007 and FY2006 adjusted EPS from continuing operations ($3.83, $3.20)"),
    "DH15": ("2008-02-21", "accepted 2008-02-20 18:51 ET (after the close), so dated the next trading day",
             "Danaher Corporation FY2007 10-K", "0001193125-08-034637", "tenk/0001193125-08-034637/10-K__d10k.rows.txt",
             "Item 6 (2003-2007), the statements, segments, risk factors"),
    "DH16": ("2008-04-17", "accepted 2008-04-16 17:50 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q1 2008 earnings release (8-K, exhibit 99.1)", "0001193125-08-082866", "eightk/0001193125-08-082866/EX-99.1__dex991.rows.txt",
             "the Q1 2008 print"),
    "DH17": ("2008-07-17", "accepted 2008-07-16 17:55 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q2 2008 earnings release (8-K, exhibit 99.1)", "0001193125-08-152129", "eightk/0001193125-08-152129/EX-99.1__dex991.rows.txt",
             "the Q2 2008 print"),
    "DH18": ("2008-10-16", "accepted 2008-10-15 17:47 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q3 2008 earnings release (8-K, exhibit 99.1)", "0001193125-08-211097", "eightk/0001193125-08-211097/EX-99.1__dex991.rows.txt",
             "the Q3 2008 print"),
    "DH19": ("2009-01-26", "accepted 2009-01-26 07:29 ET (before the open)",
             "Danaher Corporation Q4 2008 earnings release (8-K, exhibit 99.1)", "0001193125-09-010757", "eightk/0001193125-09-010757/EX-99.1__dex991.rows.txt",
             "the Q4 2008 print and FY2008 actuals; FY2008 adjusted EPS $4.23"),
    "DH20": ("2009-02-26", "accepted 2009-02-25 16:49 ET (after the close), so dated the next trading day",
             "Danaher Corporation FY2008 10-K", "0001193125-09-037468", "tenk/0001193125-09-037468/10-K__d10k.rows.txt",
             "Item 6 (2004-2008), the statements, segments, risk factors"),
    "DH21": ("2009-04-23", "accepted 2009-04-22 17:58 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q1 2009 earnings release (8-K, exhibit 99.1)", "0001193125-09-084776", "eightk/0001193125-09-084776/EX-99.1__dex991.rows.txt",
             "the Q1 2009 print"),
    "DH22": ("2009-07-23", "accepted 2009-07-22 17:45 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q2 2009 earnings release (8-K, exhibit 99.1)", "0001193125-09-153250", "eightk/0001193125-09-153250/EX-99.1__dex991.rows.txt",
             "the Q2 2009 print"),
    "DH23": ("2009-10-22", "accepted 2009-10-21 20:09 ET (after the close), so dated the next trading day",
             "Danaher Corporation Q3 2009 earnings release (8-K, exhibit 99.1)", "0001193125-09-211283", "eightk/0001193125-09-211283/EX-99.1__dex991.rows.txt",
             "the Q3 2009 print"),
}
SPLIT_SRC = {
    "DHS1": ("1998-06-01", "Yahoo Finance's DHR split record (2:1 on 1998-06-01), as the FY1999 and later 10-Ks state per-share figures after it",
             "https://finance.yahoo.com/quote/DHR/history", "the 1998 two-for-one split (per-share figures published before it halved)"),
    "DHS2": ("2004-05-21", "Yahoo Finance's DHR split record (2:1 on 2004-05-21); the FY2004 and later 10-Ks state per-share figures after it",
             "https://finance.yahoo.com/quote/DHR/history", "the 2004 two-for-one split (per-share figures published before it halved)"),
}

CHECK = []
_TEXT = {}


def text(d, sid):
    p = os.path.join(d, SRC[sid][4])
    if p not in _TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TEXT[p] = re.sub(r"\s+", " ", fh.read().replace("&nbsp;", " "))
    return _TEXT[p]


def need(d, sid, snippet):
    """Assert a row or snippet is in the filing (whitespace collapsed) and record it for verbatim.py."""
    s = re.sub(r"\s+", " ", snippet)
    assert s in text(d, sid), (sid, snippet)
    CHECK.append({"source": sid, "file": SRC[sid][4], "text": snippet})
    return snippet


def pct(a, b, n=1):
    return round((a / b - 1) * 100 + 0.0, n)


def margin(x, s):
    return round(x / s * 100, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    d = ap.parse_args().filings

    sources = {k: {"published": v[0], "filed": v[1], "title": v[2], "url": A + v[3].replace("-", "") + "/" + v[3] + ".txt",
                   "supports": v[5]} for k, v in SRC.items()}
    sources.update({k: {"published": v[0], "filed": "price data", "title": v[1], "url": v[2], "supports": v[3]}
                    for k, v in SPLIT_SRC.items()})

    # ── annual EPS (diluted; continuing operations or before the 2002 accounting change, as each latest filing reports it) ──
    # each year from the latest filing that reports it; the per-share figures of 1997-1999 predate the 2004 split (on_basis halves them)
    need(d, "DH3", "Diluted 2.01*** 2.23 1.79** 1.33* 1.31")                      # FY2001 10-K Item 6: 1997 $1.31
    need(d, "DH4", "Diluted | 2.79 | (c) | 2.01 | (c) | 2.23 | 1.79 | (b) | 1.33 | (a)")  # FY2002 10-K: 1998 $1.33
    need(d, "DH5", "Diluted | 3.37 | (a) | 2.79 | (b) | 2.01 | (b) | 2.23 | 1.79 | (c)")  # FY2003 10-K: 1999 $1.79
    need(d, "DH6", "Diluted | 2.30 | 1.69 | (a) | 1.39 | (b) | 1.00 | (b) | 1.11")        # FY2004 10-K: 2000 $1.11
    need(d, "DH7", "Diluted | 2.76 | 2.30 | 1.69 | (a) | 1.39 | (b) | 1.00 | (b)")        # FY2005 10-K: 2001 $1.00
    need(d, "DH8", "Diluted | 3.48 | 2.76 | 2.30 | 1.69 | (a) | 1.39 | (b)(c)")          # FY2006 10-K: 2002-2006
    need(d, "DH13", "Diluted | 3.44 | 2.72 | 2.27")                                     # recast: 2004-2006 continuing
    need(d, "DH15", "Diluted | 3.72 | 3.44 | 2.72 | 2.27 | 1.67 | (a)")                  # FY2007 10-K: 2003-2007 continuing
    need(d, "DH20", "Diluted | 3.95 | 3.72 | 3.44 | 2.72 | 2.27")                       # FY2008 10-K: 2004-2008
    adj06 = need(d, "DH9", "Adjusted net earnings per diluted share | 0.95 | 0.78 | 22.0% | 3.24 | 2.66 | 22.0%")
    adj07 = need(d, "DH14", "Adjusted Diluted Earnings Per Share from Continuing Operations (Non-GAAP) | 1.12 | 0.94 | 19.0% | 3.83 | 3.20 | 19.0%")
    adj08 = need(d, "DH19", "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 1.11 | 1.12 | -0.9% | 4.23 | 3.83 | 10.4%")
    pq05 = need(d, "DH9", "the fact that the 2005 results do not include stock option expense of approximately $0.09 per share that would have been recorded had Danaher expensed stock options in 2005")

    # ── revenues (sales), $ thousands ──
    need(d, "DH2", "Sales $3,777,777 $3,197,238 $3,047,061 $2,619,100 $2,352,249")
    need(d, "DH3", "Sales $3,782,444 $3,777,777 $3,197,238 $3,047,061 $2,619,100")
    need(d, "DH4", "Sales | 4,577,232 | 3,782,444 | 3,777,777 | 3,197,238 | 3,047,061")
    need(d, "DH5", "Sales | 5,293,876 | 4,577,232 | 3,782,444 | 3,777,777 | 3,197,238")
    need(d, "DH6", "Sales | 6,889,301 | 5,293,876 | 4,577,232 | 3,782,444 | 3,777,777")
    need(d, "DH7", "Sales | 7,984,704 | 6,889,301 | 5,293,876 | 4,577,232 | 3,782,444")
    need(d, "DH8", "Sales | 9,596,404 | 7,984,704 | 6,889,301 | 5,293,876 | 4,577,232")
    need(d, "DH13", "Sales | 9,466,056 | 7,871,498 | 6,776,505")
    need(d, "DH15", "Sales | 11,025,917 | 9,466,056 | 7,871,498 | 6,776,505 | 5,184,135")
    need(d, "DH20", "Sales | 12,697,456 | 11,025,917 | 9,466,056 | 7,871,498 | 6,776,505")
    # operating profit and earnings (continuing / before the accounting change), $ thousands
    need(d, "DH2", "Operating profit 552,149 458,007 384,112 319,346 284,411")
    need(d, "DH2", "Earnings from continuing operations 324,213 261,624** 192,186* 188,576 166,511")
    need(d, "DH3", "Operating profit 502,011*** 552,149 458,007 384,112 319,346")
    need(d, "DH3", "Net earnings 297,665*** 324,213 261,624** 192,186* 188,576")
    need(d, "DH4", "Operating profit | 701,122 | (c) | 502,011 | (c) | 552,149 | 458,007 | 384,112")
    need(d, "DH4", "Net earnings before effect of accounting change and reduction of income tax reserves related to previously discontinued operation | 434,141 | (c) | 297,665 | (c) | 324,213 | 261,624 | (b) | 192,186 | (a)")
    need(d, "DH5", "Operating profit | 845,995 | (a) | 701,122 | (b) | 502,011 | (b) | 552,149 | 458,007")
    need(d, "DH5", "Net earnings before effect of accounting change and reduction of income tax reserves related to previously discontinued operation | 536,834 | (a) | 434,141 | (b) | 297,665 | (b) | 324,213 | 261,624 | (c)")
    need(d, "DH6", "Operating Profit | 1,105,133 | 845,995 | (a) | 701,122 | (b) | 502,011 | (b) | 552,149")
    need(d, "DH6", "Net earnings before effect of accounting change and reduction of income tax reserves related to previously discontinued operation | 746,000 | 536,834 | (a) | 434,141 | (b) | 297,665 | (b) | 324,213")
    need(d, "DH7", "Operating Profit | 1,264,668 | 1,105,133 | 845,995 | (a) | 701,122 | (b) | 502,011 | (b)")
    need(d, "DH7", "Net earnings before effect of accounting change and reduction of income tax reserves related to previously discontinued operation (c) | 897,800 | 746,000 | 536,834 | (a) | 434,141 | (b) | 297,665 | (b)")
    need(d, "DH8", "Operating Profit | 1,517,993 | 1,264,668 | 1,105,133 | 845,995 | (a) | 701,122 | (b)")
    need(d, "DH8", "Net earnings before effect of accounting change and reduction of income tax reserves related to previously discontinued operation | 1,122,029 | 897,800 | 746,000 | 536,834 | (a) | 434,141 | (b)(c)")
    need(d, "DH13", "Operating profit | 1,500,210 | 1,247,575 | 1,089,573")
    need(d, "DH13", "Earnings from continuing operations before income taxes | 1,428,843 | 1,217,742 | 1,042,667")
    need(d, "DH13", "Income taxes | (319,637) | (332,133) | (307,654)")

    # ── diluted shares (thousands), each year from the latest statement of earnings that reports it ──
    need(d, "DH1", "Average common stock and common equivalent shares outstanding 146,089 143,987 143,479")
    need(d, "DH3", "Diluted EPS: $ 304,911 151,848 $ 2.01")
    need(d, "DH3", "Diluted EPS: $324,213 145,499 $2.23")
    need(d, "DH3", "Diluted EPS: $261,624 146,089 $1.79")
    need(d, "DH4", "Diluted | 158,482 | 151,848 | 145,499")
    need(d, "DH5", "Diluted | 161,570 | 158,482 | 151,848")
    need(d, "DH6", "Diluted | 327,701 | 323,140 | 316,964")
    need(d, "DH7", "Diluted | 327,983 | 327,701 | 323,140")
    need(d, "DH8", "Diluted | 325,251 | 327,983 | 327,701")
    need(d, "DH13", "Diluted | 325,251 | 327,983 | 327,701")
    need(d, "DH15", "Diluted | 329,459 | 325,251 | 327,983")
    need(d, "DH20", "Diluted | 335,863 | 329,459 | 325,251")

    eps_1997_2003 = {"1997": (1.31, "DH3"), "1998": (1.33, "DH4"), "1999": (1.79, "DH5"), "2000": (1.11, "DH6"),
                     "2001": (1.00, "DH7"), "2002": (1.39, "DH8"), "2003": (1.69, "DH8")}
    sh_old = {"1997": (143.479, "DH1"), "1998": (143.987, "DH1"), "1999": (146.089, "DH3"), "2000": (145.499, "DH4"),
              "2001": (151.848, "DH5"), "2002": (316.964, "DH6"), "2003": (323.140, "DH7")}
    rev_old = {"1997": 2.6191, "1998": 3.047061, "1999": 3.197238, "2000": 3.777777, "2001": 3.782444, "2002": 4.577232,
               "2003": 5.293876}
    pub = lambda sid: SRC[sid][0]

    fy_ends = lambda ys: {y: f"{y}-12-31" for y in ys}
    biz = ("We derive our sales from the design, manufacture and marketing of professional, medical, industrial and consumer products, "
           "which are typically characterized by strong brand names, proprietary technology and major market positions. Our business "
           "consists of four segments: Professional Instrumentation, Medical Technologies, Industrial Technologies, and Tools & Components.")
    biz08 = biz.replace("industrial and consumer", "industrial, commercial and consumer")
    cyc = "Cyclical economic conditions have affected and may continue to adversely affect our financial condition and results of operations."
    down06 = ("Certain of our businesses operate in industries that have historically experienced periodic downturns, which have adversely "
              "impacted demand for the equipment and services that we manufacture and market.")
    for sid in ("DH8", "DH15", "DH20"):
        need(d, sid, cyc)
        need(d, sid, down06)
    need(d, "DH8", biz)
    need(d, "DH15", biz)
    need(d, "DH20", biz08)
    recast_biz = ("Danaher Corporation designs, manufactures and markets professional, medical, industrial and consumer products which "
                  "are typically characterized by strong brand names, proprietary technology and major market positions in four business "
                  "segments: Professional Instrumentation, Medical Technologies, Industrial Technologies and Tools & Components.")
    need(d, "DH13", recast_biz)
    buyback_q = ("On April 21, 2005, the Company’s Board of Directors authorized the repurchase of up to 10 million shares of the "
                 "Company’s common stock from time to time on the open market or in privately negotiated transactions.")
    for sid in ("DH8", "DH13", "DH15", "DH20"):
        need(d, sid, buyback_q)
    why = lambda sid, b: (f"'{b}' Each 10-K's risk factors open with '{cyc}' and add '{down06}' (the {SRC[sid][2].split('Corporation ')[1]}), "
                          "so the kind is CYCLICAL (label only: the class, scenarios and tier do not depend on it)")

    # segments ($ thousands): current year, prior year
    need(d, "DH8", "Professional Instrumentation | 2,906,464 | 2,600,575 | 2,290,623")
    need(d, "DH8", "Medical Technologies | 2,219,976 | 1,181,534 | 672,926")
    need(d, "DH8", "Industrial Technologies | 3,119,168 | 2,908,141 | 2,619,495")
    need(d, "DH8", "Tools & Components | 1,350,796 | 1,294,454 | 1,306,257")
    need(d, "DH13", "Industrial Technologies | 2,988,820 | 2,794,935 | 2,506,699")
    need(d, "DH15", "Professional Instrumentation | 3,537,912 | 2,906,464 | 2,600,575")
    need(d, "DH15", "Medical Technologies | 2,997,986 | 2,219,976 | 1,181,534")
    need(d, "DH15", "Industrial Technologies | 3,153,377 | 2,988,820 | 2,794,935")
    need(d, "DH15", "Tools & Components | 1,336,642 | 1,350,796 | 1,294,454")
    need(d, "DH20", "Professional Instrumentation | 4,860,764 | 3,537,912 | 2,906,464")
    need(d, "DH20", "Medical Technologies | 3,277,026 | 2,997,986 | 2,219,976")
    need(d, "DH20", "Industrial Technologies | 3,265,451 | 3,153,377 | 2,988,820")
    need(d, "DH20", "Tools & Components | 1,294,215 | 1,336,642 | 1,350,796")
    seg = lambda rows: [[n, round(a / 1e6, 4), pct(a, b)] for n, a, b in rows]

    # statements: pre-tax income, income taxes, operating cash flow, capital spending ($ thousands)
    need(d, "DH8", "Earnings before income taxes | 1,446,172 | 1,234,442 | 1,057,717")
    need(d, "DH8", "Income taxes | 324,143 | 336,642 | 311,717")
    need(d, "DH8", "Payments for additions to property, plant and equipment | (137,706) | (121,206) | (115,906)")
    need(d, "DH8", "Total operating cash flows | 1,547.3 | 1,203.8 | 1,033.2")
    need(d, "DH13", "Total operating cash flows from continuing operations | 1,530,729 | 1,189,267 | 1,019,474")
    need(d, "DH13", "Payments for additions to property, plant and equipment | (136,411) | (119,733) | (114,580)")
    need(d, "DH15", "Earnings from continuing operations before income taxes | 1,637,099 | 1,428,843 | 1,217,742")
    need(d, "DH15", "Income taxes | (423,101) | (319,637) | (332,133)")
    need(d, "DH15", "Total operating cash flows from continuing operations | 1,699,308 | 1,530,729 | 1,189,267")
    need(d, "DH15", "Payments for additions to property, plant and equipment | (162,071) | (136,411) | (119,733)")
    need(d, "DH20", "Earnings from continuing operations before income taxes | 1,749,307 | 1,637,099 | 1,428,843")
    need(d, "DH20", "Income taxes | (431,676) | (423,101) | (319,637)")
    need(d, "DH20", "Total operating cash flows from continuing operations | 1,859,029 | 1,699,308 | 1,530,729")
    need(d, "DH20", "Payments for additions to property, plant and equipment | (193,783) | (162,071) | (136,411)")
    need(d, "DH8", "Dividends per share | 0.08 | 0.07 | 0.058 | 0.05 | 0.045")
    need(d, "DH15", "Dividends per share | 0.11 | 0.08 | 0.07 | 0.058 | 0.05")
    need(d, "DH20", "Dividends per share | 0.12 | 0.11 | 0.08 | 0.07 | 0.058")
    # company-wide core growth (sales from existing businesses) as each 10-K states it
    core06 = need(d, "DH8", "Sales from existing businesses (references to “sales from existing businesses” in this report include sales from acquired businesses starting from and after the first anniversary of the acquisition, but exclude currency effect) contributed 6.5% growth.")
    core07 = need(d, "DH15", "Consolidated sales from continuing operations for the year ended December 31, 2007 increased approximately 16.5% over the comparable period of 2006. Sales from existing businesses contributed 4.5% growth.")
    core08 = need(d, "DH20", "Consolidated sales from continuing operations for the year ended December 31, 2008 increased 15.0% over the comparable period of 2007. Sales from existing businesses contributed 2.5% growth")

    norm = ("diluted EPS (from continuing operations once a business is discontinued; 2002 before the effect of the accounting change and "
            "the reduction of income tax reserves related to a previously discontinued operation, the company's own Item 6 line), each "
            "year from the latest filing that reports it; at the company's adjusted diluted EPS where a filing on the vintage's basis "
            "prints the year excluding only the items it lists as one-offs (the ACN rule: tax reserve reductions and discrete tax "
            "benefits, the indemnity and securities gains, the Tektronix purchase-accounting charges, the 2008 restructuring), GAAP "
            "otherwise (2005's adjusted $2.66 also deducts pro forma stock option expense, so 2005 stays GAAP); no year meets the AAPL "
            "FY2002 test or its mirror (one_off_tests), so the history runs the ten fiscal years to the latest one")

    def vintage(pub_, sids, company_src, years_eps, years_rev, years_sh, eps_pub, eps_src, sh_pub, label, rev_last, oi_last, pti, tax,
                ocf, capex, groups, basis, div, core, core_note, why_, recast, sales_growth, extra=None):
        v = {"published": pub_, "sources": sids, "company": "Danaher Corporation", "exchange": "NYSE",
             "business_line": "Professional Instrumentation, Medical Technologies, Industrial Technologies and Tools & Components: "
                              "professional, medical, industrial and consumer products",
             "fiscal_year_ends": fy_ends(sorted(years_eps)),
             "eps_normalized": years_eps, "eps_published": eps_pub, "eps_sources": eps_src, "normalization": norm,
             "revenue_usd_b": years_rev, "diluted_shares_m": years_sh, "shares_published": sh_pub, "fy_label": label,
             "prev_fy_op_margin": margin(oi_last, rev_last), "prev_fy_op_margin_note": f"{label} operating profit on sales, as reported",
             "prev_fy_pretax_margin": margin(pti, rev_last),
             "prev_fy_pretax_margin_note": f"{label} earnings before income taxes on sales, as reported",
             "tax_rate": round(tax / pti, 4), "tax_note": f"{label} income taxes on earnings before income taxes",
             "prev_fy_sales_growth": sales_growth, "prev_fy_organic_growth": core, "prev_fy_organic_note": core_note,
             "dividend_annual": div, "dividend_note": f"{label} dividends per share as Item 6 states them (${div:g}; no release states a rate)",
             "groups": groups, "groups_basis": basis, "why": why_, "kind": "CYCLICAL",
             "ocf_b": round(ocf / 1e6, 3), "capex_b": round(capex / 1e6, 3), "fcf_b": round((ocf - capex) / 1e6, 3), "fcf_label": label,
             "cash_return_text": buyback_q.replace("’", "'"), "pe_window_start": None, "recast": recast}
        v.update(extra or {})
        return v

    def old(years, upto_pub):
        e = {y: eps_1997_2003[y][0] for y in years}
        ep = {y: pub(eps_1997_2003[y][1]) for y in years}
        es = {y: eps_1997_2003[y][1] for y in years}
        s = {y: sh_old[y][0] for y in years}
        sp = {y: pub(sh_old[y][1]) for y in years}
        r = {y: rev_old[y] for y in years}
        return e, ep, es, s, sp, r

    # V1: the FY2006 10-K (2002-2006 from it, the years before from the latest filing that reports each)
    e, ep, es, s, sp, r = old(["1997", "1998", "1999", "2000", "2001", "2002", "2003"], None)
    v1 = vintage("2007-03-01", ["DH8", "DH9", "DH7", "DH6", "DH5", "DH4", "DH3", "DH1"], "DH8",
                 {**e, "2002": 1.39, "2003": 1.69, "2004": 2.30, "2005": 2.76, "2006": 3.24},
                 {**r, "2004": 6.889301, "2005": 7.984704, "2006": 9.596404},
                 {**s, "2004": 327.701, "2005": 327.983, "2006": 325.251},
                 {**ep, "2002": "2007-03-01", "2003": "2007-03-01", "2004": "2007-03-01", "2005": "2007-03-01", "2006": "2007-01-25"},
                 {**es, "2002": "DH8", "2003": "DH8", "2004": "DH8", "2005": "DH8", "2006": "DH9"},
                 {**sp, "2004": "2007-03-01", "2005": "2007-03-01", "2006": "2007-03-01"},
                 "FY06", 9596404, 1517993, 1446172, 324143, 1547300, 137706,
                 seg([("Industrial Technologies", 3119168, 2908141), ("Professional Instrumentation", 2906464, 2600575),
                      ("Medical Technologies", 2219976, 1181534), ("Tools & Components", 1350796, 1294454)]),
                 "2006 sales by segment", 0.08, 6.5, f"the FY2006 10-K: '{core06}'", why("DH8", biz), False, pct(9596404, 7984704),
                 {"eps_adjusted": {"2006": f"adjusted (the Q4 2006 release, DH9: '{adj06}'; GAAP $3.48)"},
                  "eps_note_2005": f"2005 stays GAAP $2.76: the Q4 2006 release's adjusted $2.66 deducts pro forma stock option expense ('{pq05}')"})
    # V2: the 8-K of 2007-10-31 (dated 2007-11-01) recasting the FY2006 10-K's statements for the power quality business
    e, ep, es, s, sp, r = old(["1997", "1998", "1999", "2000", "2001", "2002", "2003"], None)
    v2 = vintage("2007-11-01", ["DH13", "DH8", "DH7", "DH6", "DH5", "DH4", "DH3", "DH1"], "DH13",
                 {**e, "2002": 1.39, "2003": 1.69, "2004": 2.27, "2005": 2.72, "2006": 3.44},
                 {**r, "2004": 6.776505, "2005": 7.871498, "2006": 9.466056},
                 {**s, "2004": 327.701, "2005": 327.983, "2006": 325.251},
                 {**ep, "2002": "2007-03-01", "2003": "2007-03-01", "2004": "2007-11-01", "2005": "2007-11-01", "2006": "2007-11-01"},
                 {**es, "2002": "DH8", "2003": "DH8", "2004": "DH13", "2005": "DH13", "2006": "DH13"},
                 {**sp, "2004": "2007-11-01", "2005": "2007-11-01", "2006": "2007-11-01"},
                 "FY06", 9466056, 1500210, 1428843, 319637, 1530729, 136411,
                 seg([("Industrial Technologies", 2988820, 2794935), ("Professional Instrumentation", 2906464, 2600575),
                      ("Medical Technologies", 2219976, 1181534), ("Tools & Components", 1350796, 1294454)]),
                 "2006 sales by segment, continuing operations", 0.08, 6.5,
                 f"the FY2006 10-K, with the power quality business (the recast 8-K has no MD&A): '{core06}'", why("DH8", recast_biz), True,
                 pct(9466056, 7871498),
                 {"recast_note": ("the 8-K recasts Item 8 only (2004-2006 from continuing operations, the power quality business "
                                  "discontinued); 1997-2003 are carried from the FY2006 vintage with the business in, a seam as published; "
                                  "2006 is GAAP $3.44 from continuing operations, as no filing on this basis prints FY2006's adjusted EPS "
                                  "until the Q4 2007 release (DH14, $3.20, which restates it from 2008-01-24)")})
    # V3: the FY2007 10-K (2003-2007 continuing)
    e, ep, es, s, sp, r = old(["1998", "1999", "2000", "2001", "2002"], None)
    v3 = vintage("2008-02-21", ["DH15", "DH14", "DH13", "DH8", "DH7", "DH6", "DH5", "DH4", "DH3", "DH1"], "DH15",
                 {**e, "2003": 1.67, "2004": 2.27, "2005": 2.72, "2006": 3.20, "2007": 3.83},
                 {**r, "2003": 5.184135, "2004": 6.776505, "2005": 7.871498, "2006": 9.466056, "2007": 11.025917},
                 {**{y: s[y] for y in s if y != "2003"}, "2003": 323.140, "2004": 327.701, "2005": 327.983, "2006": 325.251,
                  "2007": 329.459},
                 {**ep, "2003": "2008-02-21", "2004": "2008-02-21", "2005": "2008-02-21", "2006": "2008-01-24", "2007": "2008-01-24"},
                 {**es, "2003": "DH15", "2004": "DH15", "2005": "DH15", "2006": "DH14", "2007": "DH14"},
                 {**{y: sp[y] for y in sp if y != "2003"}, "2003": "2006-03-16", "2004": "2007-11-01", "2005": "2008-02-21",
                  "2006": "2008-02-21", "2007": "2008-02-21"},
                 "FY07", 11025917, 1740709, 1637099, 423101, 1699308, 162071,
                 seg([("Professional Instrumentation", 3537912, 2906464), ("Industrial Technologies", 3153377, 2988820),
                      ("Medical Technologies", 2997986, 2219976), ("Tools & Components", 1336642, 1350796)]),
                 "2007 sales by segment", 0.11, 4.5, f"the FY2007 10-K: '{core07}'", why("DH15", biz), False, pct(11025917, 9466056),
                 {"eps_adjusted": {"2006": f"adjusted, continuing (the Q4 2007 release, DH14: '{adj07}'; GAAP $3.44)",
                                   "2007": "adjusted, continuing (DH14, the same row; GAAP $3.72)"}})
    # V4: the FY2008 10-K (2004-2008)
    e, ep, es, s, sp, r = old(["1999", "2000", "2001", "2002"], None)
    v4 = vintage("2009-02-26", ["DH20", "DH19", "DH15", "DH14", "DH13", "DH8", "DH7", "DH6", "DH5", "DH4", "DH3"], "DH20",
                 {**e, "2003": 1.67, "2004": 2.27, "2005": 2.72, "2006": 3.20, "2007": 3.83, "2008": 4.23},
                 {**r, "2003": 5.184135, "2004": 6.776505, "2005": 7.871498, "2006": 9.466056, "2007": 11.025917, "2008": 12.697456},
                 {**s, "2003": 323.140, "2004": 327.701, "2005": 327.983, "2006": 325.251, "2007": 329.459, "2008": 335.863},
                 {**ep, "2003": "2008-02-21", "2004": "2009-02-26", "2005": "2009-02-26", "2006": "2008-01-24", "2007": "2009-01-26",
                  "2008": "2009-01-26"},
                 {**es, "2003": "DH15", "2004": "DH20", "2005": "DH20", "2006": "DH14", "2007": "DH19", "2008": "DH19"},
                 {**sp, "2003": "2006-03-16", "2004": "2007-11-01", "2005": "2008-02-21", "2006": "2009-02-26", "2007": "2009-02-26",
                  "2008": "2009-02-26"},
                 "FY08", 12697456, 1869477, 1749307, 431676, 1859029, 193783,
                 seg([("Professional Instrumentation", 4860764, 3537912), ("Medical Technologies", 3277026, 2997986),
                      ("Industrial Technologies", 3265451, 3153377), ("Tools & Components", 1294215, 1336642)]),
                 "2008 sales by segment", 0.12, 2.5, f"the FY2008 10-K: '{core08}'", why("DH20", biz08), False, pct(12697456, 11025917),
                 {"eps_adjusted": {"2006": "adjusted, continuing (DH14; GAAP $3.44)",
                                   "2007": f"adjusted, continuing (the Q4 2008 release, DH19: '{adj08}'; GAAP $3.72)",
                                   "2008": "adjusted, continuing (DH19, the same row; GAAP $3.95)"}})
    need(d, "DH20", "Operating Profit | 1,869,477 | 1,740,709 | 1,500,210 | 1,247,575 | 1,089,573")
    need(d, "DH15", "Operating Profit | 1,740,709 | 1,500,210 | 1,247,575 | 1,042,667 | 834,999 | (a)")
    vintages = [v1, v2, v3, v4]
    for v in vintages:
        assert len(v["eps_normalized"]) == 10 and set(v["eps_normalized"]) == set(v["revenue_usd_b"]) == set(v["diluted_shares_m"]), v["published"]
        assert set(v["eps_published"]) == set(v["eps_normalized"]) == set(v["shares_published"]) == set(v["eps_sources"])
        assert all(p <= v["published"] for p in list(v["eps_published"].values()) + list(v["shares_published"].values()))

    # ── prints: GAAP figures from each release's statement of earnings, EPS at the company's adjusted figure where the release
    # reconciles both quarters (the ACN rule), core growth as the release states it ──
    P = [  # quarter, src, release_time, rows..., raw
        ("Q4 2006", "DH9", ["Sales | 2,660,256 | 2,263,754 | 9,596,404 | 7,984,704", "Operating profit | 447,316 | 352,128 | 1,517,993 | 1,264,668",
                            "Net earnings | 323,717 | 251,703 | 1,122,029 | 897,800", "Adjusted net earnings per diluted share | 0.95 | 0.78 | 22.0% | 3.24 | 2.66 | 22.0%",
                            "Diluted | 327,219 | 325,197 | 325,251 | 327,983"],
         "For the quarter, growth from existing businesses, also known as core revenues, increased 5.5%.",
         dict(rev=2660256, rev0=2263754, oi=447316, oi0=352128, ni=323717, ni0=251703, eps=0.95, eps0=0.78, sh=327219, core=5.5),
         "adjusted EPS (excluding the net tax benefits; the year-ago quarter's $0.78 equals GAAP: its litigation charge and pro forma stock option expense are named in the text only)"),
        ("Q1 2007", "DH10", ["Sales | 2,556,040 | 2,143,661", "Operating profit | 374,634 | 297,071", "Net earnings per GAAP | 254,804 | 215,719 | 18.0%",
                             "Adjusted diluted net earnings per share | 0.78 | 0.66 | 18.0%", "Diluted | 327,950 | 324,045"],
         "Growth from existing businesses, also known as core revenues, was 3.5%",
         dict(rev=2556040, rev0=2143661, oi=374634, oi0=297071, ni=254804, ni0=215719, eps=0.78, eps0=0.66, sh=327950, core=3.5),
         "adjusted EPS (the year-ago quarter excluding its tax reserve reduction)"),
        ("Q2 2007", "DH11", ["Sales | 2,671,212 | 2,349,764 | 5,227,252 | 4,493,425", "Operating profit | 447,806 | 381,282 | 822,440 | 678,353",
                             "Net earnings | 311,154 | 314,522 | 565,958 | 530,241", "Adjusted Diluted net earnings per share | 0.94 | 0.80 | 17.5% | 1.72 | 1.46 | 18.0%",
                             "Diluted | 327,736 | 324,003 | 327,843 | 324,024"],
         "Growth from existing businesses, also known as core revenues, was 4.5%",
         dict(rev=2671212, rev0=2349764, oi=447806, oi0=381282, ni=311154, ni0=314522, eps=0.94, eps0=0.80, sh=327736, core=4.5),
         "adjusted EPS (excluding the indemnity gain; the year-ago quarter excluding the First Technology gain and tax reserve reductions)"),
        ("Q3 2007", "DH12", ["Sales | 2,731,151 | 2,408,495 | 7,884,740 | 6,840,662", "Operating profit | 462,934 | 386,625 | 1,275,939 | 1,058,003",
                             "Earnings from Continuing Operations per GAAP | 334,501 | 263,976 | 26.5% | 893,773 | 789,197 | 13.5%",
                             "Adjusted Diluted Earnings Per Share from Continuing Operations | 1.01 | 0.82 | 23.0% | 2.71 | 2.26 | 20.0%",
                             "Diluted | 328,136 | 325,738 | 327,941 | 324,595"],
         "We are making significant progress in both our core businesses, which grew 5% in the quarter",
         dict(rev=2731151, rev0=2408495, oi=462934, oi0=386625, ni=334501, ni0=263976, eps=1.01, eps0=0.82, sh=328136, core=5.0),
         "adjusted EPS from continuing operations (excluding the discrete tax benefits; the power quality business discontinued)"),
        ("Q4 2007", "DH14", ["Sales | 3,141,177 | 2,625,394 | 11,025,917 | 9,466,056", "Operating profit | 464,770 | 442,207 | 1,740,709 | 1,500,210",
                             "Earnings from Continuing Operations per GAAP | 320,225 | 320,009 | 0.0% | 1,213,998 | 1,109,206 | 9.5%",
                             "Adjusted Diluted Earnings Per Share from Continuing Operations (Non-GAAP) | 1.12 | 0.94 | 19.0% | 3.83 | 3.20 | 19.0%",
                             "Diluted | 334,013 | 327,219 | 329,459 | 325,251"],
         "For the quarter, growth from existing businesses, also known as core revenues, increased 4.5%.",
         dict(rev=3141177, rev0=2625394, oi=464770, oi0=442207, ni=320225, ni0=320009, eps=1.12, eps0=0.94, sh=334013, core=4.5),
         "adjusted EPS from continuing operations (excluding the Tektronix purchase-accounting charges and the tax reserve reductions; "
         "GAAP $0.97 against $0.99)"),
        ("Q1 2008", "DH16", ["Sales | 3,028,874 | 2,521,704", "Adjusted Operating Profit from Continuing Operations (Non-GAAP) | 439,291 | 370,117",
                             "Earnings from Continuing Operations per GAAP | 276,505 | 251,616 | 10.0%",
                             "Adjusted Diluted Earnings Per Share from Continuing Operations (Non-GAAP) | 0.89 | 0.77 | 15.5%",
                             "Diluted | 335,974 | 327,950", "Operating Profit from Continuing Operations per GAAP | 413,222 | 370,117"],
         "Growth from existing businesses, also known as core revenues, was 2%",
         dict(rev=3028874, rev0=2521704, oi=439291, oi0=370117, ni=276505, ni0=251616, eps=0.89, eps0=0.77, sh=335974, core=2.0,
              oi_gaap=413222),
         "adjusted EPS and operating profit from continuing operations (excluding the Tektronix inventory and deferred revenue charges; "
         "GAAP $0.83 and 13.6%)"),
        ("Q2 2008", "DH17", ["Sales | 3,283,895 | 2,631,885 | 6,312,769 | 5,153,589", "Operating profit | 510,464 | 442,888 | 923,686 | 813,005",
                             "Net Earnings from Continuing Operations per GAAP | 363,448 | 307,656 | 18.0% | 639,953 | 559,272 | 14.5%",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 1.09 | 0.93 | 17.0% | 1.98 | 1.70 | 16.5%",
                             "Diluted | 336,551 | 327,736 | 336,263 | 327,843", "Existing Businesses | 5.5%"],
         "Revenue growth from existing businesses was 5.5% and was broad-based.",
         dict(rev=3283895, rev0=2631885, oi=510464, oi0=442888, ni=363448, ni0=307656, eps=1.09, eps0=0.93, sh=336551, core=5.5),
         "adjusted EPS from continuing operations (excluding the Tektronix charges and tax reserve reductions; the year-ago quarter the indemnity gain)"),
        ("Q3 2008", "DH18", ["Sales | 3,208,181 | 2,731,151 | 9,520,950 | 7,884,740", "Operating profit | 522,140 | 462,934 | 1,445,826 | 1,275,939",
                             "Net Earnings from Continuing Operations per GAAP | 371,992 | 334,501 | 11.2% | 1,011,945 | 893,773 | 13.2%",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 1.14 | 1.01 | 12.9% | 3.12 | 2.71 | 15.1%",
                             "Diluted | 337,334 | 328,136 | 336,619 | 327,941", "Existing Businesses | 4.0%"],
         "including 4% revenue growth from existing businesses",
         dict(rev=3208181, rev0=2731151, oi=522140, oi0=462934, ni=371992, ni0=334501, eps=1.14, eps0=1.01, sh=337334, core=4.0),
         "adjusted EPS from continuing operations (excluding the Tektronix charges; the year-ago quarter its discrete tax benefits)"),
        ("Q4 2008", "DH19", ["Sales | 3,176,506 | 3,141,177 | 12,697,456 | 11,025,917", "Operating profit | 423,651 | 464,770 | 1,869,477 | 1,740,709",
                             "Net Earnings from Continuing Operations per GAAP | 305,686 | 320,225 | -4.5% | 1,317,631 | 1,213,998 | 8.5%",
                             "Adjusted Diluted Net Earnings Per Share from Continuing Operations (Non-GAAP) | 1.11 | 1.12 | -0.9% | 4.23 | 3.83 | 10.4%",
                             "Diluted | 333,593 | 334,013 | 335,863 | 329,459", "Existing Businesses | -1.0% | 2.5%",
                             "Earnings from continuing operations before income taxes | 402,218 | 434,712 | 1,749,307 | 1,637,099"],
         "Core revenues decreased 1% in the quarter and increased 2.5% for the full year.",
         dict(rev=3176506, rev0=3141177, oi=423651, oi0=464770, ni=305686, ni0=320225, eps=1.11, eps0=1.12, sh=333593, core=-1.0),
         "adjusted EPS from continuing operations (excluding the fourth quarter 2008 restructuring charge, the Tektronix charges and tax "
         "items; GAAP $0.92 against $0.97)"),
        ("Q1 2009", "DH21", ["Sales | 2,627,744 | 3,028,874", "Operating profit | 340,219 | 413,222", "Net Earnings per GAAP | 237,712 | 276,505 | -14.0%",
                             "Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 0.72 | 0.89 | -19.1%", "Diluted | 333,481 | 335,974",
                             "Existing Businesses | -10.0%"],
         "Core revenues declined 10% in the quarter, compared to the first quarter of 2008.",
         dict(rev=2627744, rev0=3028874, oi=340219, oi0=413222, ni=237712, ni0=276505, eps=0.72, eps0=0.89, sh=333481, core=-10.0),
         "adjusted EPS (equal to GAAP this quarter; the year-ago quarter excluding the Tektronix charges)"),
        ("Q2 2009", "DH22", ["Sales | 2,673,609 | 3,283,895 | 5,301,353 | 6,312,769", "Operating profit | 343,946 | 510,464 | 684,165 | 923,686",
                             "Net Earnings per GAAP | 295,694 | 363,448 | -18.6% | 533,406 | 639,953 | -16.6%",
                             "Diluted Net Earnings Per Share per GAAP | 0.89 | 1.09 | -18.3% | 1.61 | 1.92 | -16.1%",
                             "Diluted | 334,540 | 336,551 | 334,010 | 336,263", "Core | -15.0% | -13.0%"],
         "Core revenues declined 15% in the quarter, compared to the second quarter of 2008.",
         dict(rev=2673609, rev0=3283895, oi=343946, oi0=510464, ni=295694, ni0=363448, eps=0.89, eps0=1.09, sh=334540, core=-15.0),
         "GAAP EPS: the release lists the quarter's restructuring, acquisition and tax items but prints no EPS without them "
         "('The following items are included in Diluted Net Earnings per Share per GAAP noted above.')"),
        ("Q3 2009", "DH23", ["Sales | 2,750,693 | 3,208,181 | 8,052,046 | 9,520,950", "Operating profit | 464,597 | 522,140 | 1,148,762 | 1,445,826",
                             "Diluted Net Earnings Per Share (GAAP) | 1.05 | 1.11 | -5.4% | 2.66 | 3.03 | -12.2%",
                             "Adjusted Diluted Net Earnings Per Share (Non-GAAP) | 0.89 | 1.14 | -21.9% | 2.41 | 3.12 | -22.8%",
                             "Diluted | 336,268 | 337,334 | 334,763 | 336,619", "Core (non-GAAP) | -14.0% | -13.0%"],
         "Core revenues declined 14% in the quarter, compared to the third quarter of 2008.",
         dict(rev=2750693, rev0=3208181, oi=464597, oi0=522140, ni=351363, ni0=371992, eps=0.89, eps0=1.14, sh=336268, core=-14.0),
         "adjusted EPS (excluding the 2009 additional restructurings, acquisition-related costs, the Align settlement gain and discrete "
         "income tax items; GAAP $1.05 against $1.11)"),
    ]
    need(d, "DH23", "Net Income (GAAP) | 351,363")
    need(d, "DH23", "WASHINGTON, D.C., October 22, 2009 — Danaher Corporation (NYSE:DHR) announced today that GAAP net earnings for the quarter ended October 2, 2009 were $351 million, or $1.05 per diluted share, a 5.5% decrease as compared to the Company’s 2008 third quarter GAAP net earnings of $372 million, or $1.11 per diluted share.")
    need(d, "DH18", "Net Earnings from Continuing Operations per GAAP | 371,992 | 334,501")
    nxt = {"Q4 2006": "Q1 2007", "Q1 2007": "Q2 2007", "Q2 2007": "Q3 2007", "Q3 2007": "Q4 2007", "Q4 2007": "Q1 2008",
           "Q1 2008": "Q2 2008", "Q2 2008": "Q3 2008", "Q3 2008": "Q4 2008", "Q4 2008": "Q1 2009", "Q1 2009": "Q2 2009",
           "Q2 2009": "Q3 2009", "Q3 2009": "Q4 2009"}
    prints = []
    for q, sid, rows, core_q, r, note in P:
        for row in rows:
            need(d, sid, row)
        need(d, sid, core_q)
        fy, qq = int(q[-4:]), int(q[1])
        raw = {"rev_k": r["rev"], "rev_prior_k": r["rev0"], "oi_k": r["oi"], "oi_prior_k": r["oi0"], "ni_k": r["ni"],
               "ni_prior_k": r["ni0"], "eps_q": r["eps"], "eps_q_prior": r["eps0"], "dil_sh_k": r["sh"], "core_stated": r["core"]}
        if "oi_gaap" in r:
            raw["oi_gaap_k"] = r["oi_gaap"]
        m, m0 = margin(r["oi"], r["rev"]), margin(r["oi0"], r["rev0"])
        n, n0 = margin(r["ni"], r["rev"]), margin(r["ni0"], r["rev0"])
        p = {"quarter": q, "fy": fy, "q": qq, "source": sid, "published": SRC[sid][0], "release_time": SRC[sid][1],
             "release": SRC[sid][0], "raw": raw, "sales_b": round(r["rev"] / 1e6, 4), "sales_pct": pct(r["rev"], r["rev0"]),
             "organic_pct": r["core"], "opm": m, "opm_bp": round((m - m0) * 100, 1), "nm": n, "nm_bp": round((n - n0) * 100, 1),
             "eps_q": r["eps"], "eps_q_prior": r["eps0"], "eps_pct": pct(r["eps"], r["eps0"]), "diluted_shares_m": round(r["sh"] / 1000, 3),
             "rows": rows, "next_print": f"{nxt[q]} print",
             "organic_note": f"core revenue growth as the release states it ('{core_q}')",
             "note": f"{note}; sales, operating profit and net earnings from the release's statements, the year-ago quarter from its own column"}
        prints.append(p)
    # Q4 prints' full years (the rollover rule): FY2007 and FY2008 extend the history from the release until the 10-K
    fa = {"Q4 2007": dict(fy=2007, eps=3.83, rev=11025917, rev0=9466056, sh=329459, oi=1740709, pti=1637099, tax=423101, core=None,
                          core_note="the release states no full-year core growth (n/r until the FY2007 10-K)",
                          restates={"2006": 3.20}, rows=["Income taxes | (114,487) | (97,623) | (423,101) | (319,637)",
                                                         "Earnings from continuing operations before income taxes | 434,712 | 417,632 | 1,637,099 | 1,428,843"]),
          "Q4 2008": dict(fy=2008, eps=4.23, rev=12697456, rev0=11025917, sh=335863, oi=1869477, pti=1749307, tax=431676, core=2.5,
                          core_note="'Core revenues decreased 1% in the quarter and increased 2.5% for the full year.'", restates={},
                          rows=["Income taxes | (96,532) | (114,487) | (431,676) | (423,101)"])}
    for p in prints:
        if p["quarter"] in fa:
            a = fa[p["quarter"]]
            for row in a["rows"]:
                need(d, p["source"], row)
            p["fy_actual"] = {"fy": a["fy"], "fy_label": f"FY{a['fy'] % 100:02d}", "eps_normalized": a["eps"],
                              "revenue_usd_b": round(a["rev"] / 1e6, 6), "diluted_shares_m": round(a["sh"] / 1000, 3),
                              "op_margin": margin(a["oi"], a["rev"]), "pretax_margin": margin(a["pti"], a["rev"]),
                              "pretax_margin_note": f"FY{a['fy'] % 100:02d} earnings from continuing operations before income taxes on sales, as reported ({p['source']})",
                              "sales_growth": pct(a["rev"], a["rev0"]), "organic_growth": a["core"], "organic_note": a["core_note"],
                              "tax_rate": round(a["tax"] / a["pti"], 4),
                              "tax_note": f"FY{a['fy'] % 100:02d} income taxes on earnings from continuing operations before income taxes",
                              "normalization_note": f"FY{a['fy'] % 100:02d} ${a['eps']:.2f} adjusted, continuing, from the {p['quarter']} release",
                              "restates": a["restates"]}

    # ── rule T over 1997-2006: the latest filing public on 2008-01-04 that tabulates both years ──
    yrs = {"1996": (2352249, 284411, 166511), "1997": (2619100, 319346, 188576), "1998": (3047061, 384112, 192186),
           "1999": (3197238, 458007, 261624), "2000": (3777777, 552149, 324213), "2001": (3782444, 502011, 297665),
           "2002": (4577232, 701122, 434141), "2003": (5293876, 845995, 536834)}
    old04 = (6889301, 1105133, 746000)
    rec = {"2004": (6776505, 1089573, 735013), "2005": (7871498, 1247575, 885609), "2006": (9466056, 1500210, 1109206)}
    need(d, "DH13", "Earnings from continuing operations | 1,109,206 | 885,609 | 735,013")
    pairs = {"1997": ("DH2", yrs["1996"], yrs["1997"]), "1998": ("DH3", yrs["1997"], yrs["1998"]), "1999": ("DH4", yrs["1998"], yrs["1999"]),
             "2000": ("DH5", yrs["1999"], yrs["2000"]), "2001": ("DH6", yrs["2000"], yrs["2001"]), "2002": ("DH7", yrs["2001"], yrs["2002"]),
             "2003": ("DH8", yrs["2002"], yrs["2003"]), "2004": ("DH8", yrs["2003"], old04), "2005": ("DH13", rec["2004"], rec["2005"]),
             "2006": ("DH13", rec["2005"], rec["2006"])}
    rt = {}
    rt["sales"] = {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}
    rt["op_margin"] = {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}
    rt["net_margin"] = {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}
    for y, (sid, a, b) in pairs.items():
        rt["sales"]["raw"][y] = {"source": sid, "revenues_k": [a[0], b[0]]}
        rt["sales"]["values"][y] = pct(b[0], a[0], 2)
        for k, i in (("op_margin", 1), ("net_margin", 2)):
            mm = [margin(a[i], a[0]), margin(b[i], b[0])]
            rt[k]["raw"][y] = {"source": sid, "num_k": [a[i], b[i]], "revenues_k": [a[0], b[0]], "margin_pct": mm}
            rt[k]["values"][y] = round((mm[1] - mm[0]) * 100 + 0.0, 1)
    core_y = {"2003": ("DH5", 1.5, "revenues from existing businesses for the year (defined as businesses that have been part of the Company for each comparable period reported excluding currency effect) contributed 1.5% growth"),
              "2004": ("DH6", 9.0, "revenues from existing businesses for the year (defined as businesses that have been part of the Company for each comparable period reported excluding currency effect) contributed 9% growth"),
              "2005": ("DH7", 4.5, "Sales from existing businesses for the year (references to “sales from existing businesses” in this report include sales from acquired businesses starting from and after the first anniversary of the acquisition, but exclude currency effect) contributed approximately 4.5% growth"),
              "2006": ("DH8", 6.5, "contributed 6.5% growth")}
    rt["organic"] = {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}
    for y, (sid, v, q) in core_y.items():
        need(d, sid, q)
        rt["organic"]["values"][y] = v
        rt["organic"]["raw"][y] = {"source": sid, "organic_pct": v, "quote": q}
    eh = v2["eps_normalized"]       # EPS growth between the years of the vintage public on 2008-01-04 (on the 2008 share basis)
    adj = lambda y: eh[y] / (2 if v2["eps_published"][y] < "2004-05-21" else 1)
    rt["eps"] = {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}
    for y in range(1998, 2007):
        a0, a1 = adj(str(y - 1)), adj(str(y))
        rt["eps"]["raw"][str(y)] = {"source": v2["eps_sources"][str(y)], "eps": [a0, a1]}
        rt["eps"]["values"][str(y)] = round((a1 / a0 - 1) * 100 + 0.0, 2)
    import math
    for k, t in rt.items():
        v = sorted(t["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        r_ = lambda x: math.floor(x / t["unit"] + 0.5) * t["unit"]
        t["thresholds"] = {"BEAR": r_(worst + (worst - med)), "BASE": r_(worst), "BULL": r_(med), "XBULL": r_(best)}

    one_off = [
        {"fy": 1998, "source": "DH4", "item": need(d, "DH4", "Includes $28.6 million in after-tax costs ($0.20 per share) from the merger with the Fluke Corporation."),
         "items_m": 28.6, "income_m": 192.186, "verdict": "kept (under half the year's earnings)"},
        {"fy": 1999, "source": "DH4", "item": need(d, "DH4", "Includes $9.8 million in after-tax costs ($0.07 per share) from the merger with the Hach Company."),
         "items_m": 9.8, "income_m": 261.624, "verdict": "kept"},
        {"fy": 2001, "source": "DH4", "item": need(d, "DH4", "Includes $69.7 million ($43.5 million after-tax or $0.29 per share) in costs from restructuring charges taken in the fourth quarter of 2001"),
         "items_m": 43.5, "income_m": 297.665, "verdict": "kept"},
        {"fy": 2002, "source": "DH8", "item": need(d, "DH8", "Includes a benefit of $6.3 million ($4.1 million after-tax or $0.01 per diluted share) from the reversal of unutilized restructuring accruals recorded in the fourth quarter of 2002."),
         "items_m": -4.1, "income_m": 434.141, "verdict": "kept (the accounting change and the tax reserve benefit are outside the company's own line)"},
        {"fy": 2003, "source": "DH8", "item": need(d, "DH8", "Includes a benefit of $22.5 million ($14.6 million after-tax or $0.05 per diluted share) from a gain on curtailment of the Company’s Cash Balance Pension Plan recorded in the fourth quarter of 2003."),
         "items_m": -14.6, "income_m": 536.834, "verdict": "kept"},
    ]
    need(d, "DH12", "adjusted diluted net earnings per share for the first nine months of 2007 increased 21%")

    facts = {
        "_doc": ("Danaher Corporation (NYSE: DHR, CIK 313616): dated facts for retro/build_dhr.py, generated by "
                 "retro/generators/dhr/gen_dhr.py from the filings (retro/README.md, 'DHR'). Every value cites a source and its "
                 "publication date; a release accepted after 16:00 ET counts from the next trading day."),
        "ticker": "DHR", "sources": sources,
        "splits": [{"effective": "1998-06-01", "ratio": 2.0, "source": "DHS1"}, {"effective": "2004-05-21", "ratio": 2.0, "source": "DHS2"}],
        "listings": [{"exchange": "NYSE", "symbol": "DHR", "source": "DH8", "published": "2007-03-01",
                      "quote": need(d, "DH9", "Danaher Corporation (NYSE:DHR)")}],
        "company_names": [], "distributions": [], "history_vintages": vintages, "prints": prints, "guides": [], "dividends": [],
        "events": [], "one_off_tests": one_off, "rule_t": rt,
        "no_guide": {"quote": need(d, "DH14", "Statements in this release that are not strictly historical, including the statements regarding expectations for 2008"),
                     "note": ("no release, 10-K or other 8-K of October 2006 to December 2009 states an EPS, revenue or margin figure for a "
                              "year or a quarter ahead; the outlook is given on the calls and in the full earnings report on the website "
                              "('To download a copy of the full earnings report, please go to www.danaher.com.'), neither filed")},
        "text_only": {"DH12_tektronix_8k": ("the 8-K of 2007-10-15 (Item 2.02, accepted 08:09 ET) announcing the Tektronix tender offer says "
                                            "Q3 2007 adjusted EPS is 'anticipated to be at, or slightly above, the high end of the previously "
                                            "communicated range' (an estimate of a quarter's EPS against a range never filed): no field, "
                                            "superseded by the Q3 2007 release three days later"),
                      "restructuring_8k": ("the 8-K of 2009-09-02 (Item 2.05): about $80 million of pre-tax restructuring charges in the "
                                           "third and fourth quarters of 2009; a cost item, no field")},
    }
    need(d, "DH14", "To download a copy of the full earnings report, please go to www.danaher.com.")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(d, "checklist_dhr.json"), "w", encoding="utf-8") as fh:
        json.dump([{**c, "file": os.path.join(d, c["file"])} for c in CHECK], fh, ensure_ascii=False, indent=1)
    print(f"{OUT}: {len(vintages)} vintages, {len(prints)} prints; {len(CHECK)} quotations asserted")
    for k, t in rt.items():
        print(k, t["values"], t["thresholds"])


if __name__ == "__main__":
    main()
