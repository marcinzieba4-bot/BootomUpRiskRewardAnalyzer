#!/usr/bin/env python3
"""
Generate retro/facts/AIG.json (2008-2009) from American International Group's own SEC filings (CIK 5272).

    python3 -I retro/generators/aig/gen_aig.py --filings <dir> [--out retro/facts/AIG.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 5272 <dir>
    python3 retro/tools/edgar.py fetch 5272 <dir> --from 1998-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 5272 <dir> --from 2007-01-01 --to 2009-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 5272 <dir> --from 2009-06-05 --to 2009-06-05 --forms "DEF 14A"

Every figure is read from its own labelled row or statement line (kept in the fact), every rate, margin, ratio change and rule-T value
is computed here and again by the builder, and every quotation and row is asserted in its own filing and written to
<dir>/checklist_aig.json for retro/tools/verbatim.py. No filing accepted after 2009-12-31 is opened.

Rules (retro/README.md, "AIG"; decided before any AIG model was built or scored):
  - a print is the earnings release (8-K Item 2.02) with the 10-Q or 10-K accepted the same evening or morning: the release gives the
    General Insurance premiums and combined ratio, EPS, shares and book value per share; the 10-Q or 10-K the consolidated statement
    of income (the releases print no consolidated revenues); a fourth quarter's premiums and investment income are the year less the
    nine months, its revenues and pre-tax income the 10-K's quarterly table;
  - EPS: diluted, before the cumulative effect of accounting changes, GAAP, each year from the latest filing that reports it. The
    company's 'adjusted net income' also removes realized capital gains and losses and the FAS 133 effect, which recur, so it is
    display only; FY2007 is kept (the credit default swap marks recur and are inside the company's own adjusted figure); FY2008, a loss
    on both figures, is excluded as the latest year;
  - no guide in any filing: the last full year's EPS stands and BASE is the latest quarter's total revenue growth;
  - rule T over 1997-2006 on the CB signal set, each change from the latest filing published by 2008-01-04 that reports both years.
"""
import argparse
import glob
import json
import math
import os
import re

URL = "https://www.sec.gov/Archives/edgar/data/5272/{nodash}/{acc}.txt"
CHECK = {}          # file -> the strings verbatim.py must find in it
norm = lambda x: re.sub(r"\s+", " ", x)

# id: (accession, folder, main-document glob, published, filed, title, what it supports)
EDGAR0 = "filed {} (EDGAR gives the date only)"
SRC = {
    "AG1": ("0000950123-98-003099", "tenk", "10-K__*", "1998-03-30", EDGAR0.format("1998-03-30"), "AIG FY1997 10-K", "rule T: book value per share 1996-1997"),
    "AG2": ("0000950123-99-002819", "tenk", "10-K__*", "1999-03-31", EDGAR0.format("1999-03-31"), "AIG FY1998 10-K", "rule T: book value per share 1997-1998"),
    "AG3": ("0000950123-00-002999", "tenk", "10-K__*", "2000-03-30", EDGAR0.format("2000-03-30"), "AIG FY1999 10-K", "the 1997 diluted share count; rule T: book value per share 1998-1999"),
    "AG4": ("0000950123-01-002952", "tenk", "10-K__*", "2001-04-02", EDGAR0.format("2001-04-02"), "AIG FY2000 10-K", "the 1998 diluted share count; rule T 1996-1997 and book value per share 1999-2000"),
    "AG5": ("0000950123-02-003222", "tenk", "10-K__*", "2002-04-01", EDGAR0.format("2002-04-01"), "AIG FY2001 10-K", "1997 EPS and revenue; the 1999 diluted share count; rule T 1997-1998 and book value per share 2000-2001"),
    "AG6": ("0000950123-03-003570", "tenk", "10-K__*", "2003-03-31", "accepted 2003-03-31 08:50 ET, before the open", "AIG FY2002 10-K", "1998 EPS and revenue; rule T 1998-1999 and book value per share 2001-2002"),
    "AG7": ("0000950123-04-003302", "tenk", "10-K__*", "2004-03-15", "accepted 2004-03-15 11:31 ET, during the session", "AIG FY2003 10-K", "1999 EPS and revenue; rule T 1999-2000 and book value per share 2002-2003"),
    "AG8": ("0000950123-06-003272", "tenk", "10-K_A__*", "2006-03-17", "accepted 2006-03-16 16:10 ET, after the close: the next trading day", "AIG FY2004 10-K/A (2000-2004 restated)", "2000 EPS and revenue and the 2000-2002 diluted share counts, restated; rule T 2000-2001 and book value per share 2003-2004"),
    "AG9": ("0000950123-06-003276", "tenk", "10-K__*", "2006-03-17", "accepted 2006-03-16 16:29 ET, after the close: the next trading day", "AIG FY2005 10-K", "2001 EPS and revenue, restated; the 2003 diluted share count; rule T 2001-2002 and book value per share 2004-2005"),
    "AG10": ("0000950123-07-003026", "tenk", "10-K__*", "2007-03-02", "accepted 2007-03-01 16:02 ET, after the close: the next trading day", "AIG FY2006 10-K", "2002-2006 EPS and revenue, the 2004-2006 diluted share counts, the business; rule T 2002-2006"),
    "AG11": ("0000950123-07-011092", "eightk", "EX-99.1__*", "2007-08-09", "accepted 2007-08-08 after the close: the next trading day", "AIG Q2 2007 earnings release (8-K, exhibit 99.1)", "the Q2 2007 print"),
    "AG12": ("0000950123-07-011082", "tenq", "10-Q__*", "2007-08-09", "accepted 2007-08-08 16:52 ET, after the close: the next trading day", "AIG Q2 2007 10-Q", "the Q2 2007 statement of income; the $0.20 dividend"),
    "AG13": ("0000950123-07-015064", "eightk", "EX-99.1__*", "2007-11-08", "accepted 2007-11-07 17:09 ET, after the close: the next trading day", "AIG Q3 2007 earnings release (8-K, exhibit 99.1)", "the Q3 2007 print"),
    "AG14": ("0000950123-07-015058", "tenq", "10-Q__*", "2007-11-08", "accepted 2007-11-07 16:56 ET, after the close: the next trading day", "AIG Q3 2007 10-Q", "the Q3 2007 statement of income"),
    "AG15": ("0000950123-08-002282", "eightk", "EX-99.1__*", "2008-02-29", "accepted 2008-02-28 17:45 ET, after the close: the next trading day", "AIG Q4 2007 earnings release (8-K, exhibit 99.1)", "the Q4 2007 print"),
    "AG16": ("0000950123-08-002280", "tenk", "10-K__*", "2008-02-29", "accepted 2008-02-28 17:29 ET, after the close: the next trading day", "AIG FY2007 10-K", "2003-2007 EPS and revenue, the 2005-2007 diluted share counts, the business and the quarterly table"),
    "AG17": ("0000950123-08-005341", "eightk", "EX-99.1__*", "2008-05-09", "accepted 2008-05-08 16:17 ET, after the close: the next trading day", "AIG Q1 2008 earnings release (8-K, exhibit 99.1)", "the Q1 2008 print"),
    "AG18": ("0000950123-08-005336", "tenq", "10-Q__*", "2008-05-09", "accepted 2008-05-08 16:10 ET, after the close: the next trading day", "AIG Q1 2008 10-Q", "the Q1 2008 statement of income; the $0.22 dividend"),
    "AG19": ("0000950123-08-005811", "eightk", "8-K__*", "2008-05-19", "accepted 2008-05-16 17:29 ET, after the close: the next trading day", "AIG 8-K of 2008-05-16 (Item 8.01)", "the May 2008 common stock and equity unit offerings"),
    "AG20": ("0000950123-08-008953", "eightk", "EX-99.1__*", "2008-08-07", "accepted 2008-08-06 17:31 ET, after the close: the next trading day", "AIG Q2 2008 earnings release (8-K, exhibit 99.1)", "the Q2 2008 print"),
    "AG21": ("0000950123-08-008949", "tenq", "10-Q__*", "2008-08-07", "accepted 2008-08-06 17:21 ET, after the close: the next trading day", "AIG Q2 2008 10-Q", "the Q2 2008 statement of income"),
    "AG22": ("0000950123-08-011147", "eightk", "8-K__*", "2008-09-18", "accepted 2008-09-18 08:41 ET, before the open", "AIG 8-K of 2008-09-18 (Item 1.01)", "the Federal Reserve Bank of New York credit facility"),
    "AG23": ("0000950123-08-011207", "eightk", "8-K_A__*", "2008-09-22", "accepted 2008-09-19 16:16 ET, after the close: the next trading day", "AIG 8-K/A of 2008-09-19 (Item 1.01)", "the facility's summary of terms"),
    "AG24": ("0000950123-08-011312", "eightk", "8-K__*", "2008-09-24", "accepted 2008-09-23 17:00 ET, after the close: the next trading day", "AIG 8-K of 2008-09-23 (Item 8.01)", "the dividend suspension"),
    "AG25": ("0000950123-08-011496", "eightk", "8-K__*", "2008-09-29", "accepted 2008-09-26 16:42 ET, after the close: the next trading day", "AIG 8-K of 2008-09-26 (Item 1.01)", "the credit agreement of 2008-09-22"),
    "AG26": ("0000950123-08-014825", "eightk", "EX-99.1__*", "2008-11-10", "accepted 2008-11-10 06:22 ET, before the open", "AIG Q3 2008 earnings release (8-K, exhibit 99.1)", "the Q3 2008 print"),
    "AG27": ("0000950123-08-014905", "eightk", "EX-99.1__*", "2008-11-10", "accepted 2008-11-10 14:40 ET, during the session", "AIG Q3 2008 earnings release as amended (8-K/A, exhibit 99.1)", "the Q3 2008 financial highlights the first exhibit left out"),
    "AG28": ("0000950123-08-014821", "tenq", "10-Q__*", "2008-11-10", "accepted 2008-11-10 06:10 ET, before the open", "AIG Q3 2008 10-Q", "the Q3 2008 statement of income"),
    "AG29": ("0000950123-08-016447", "eightk", "8-K__*", "2008-11-26", "accepted 2008-11-26 06:17 ET, before the open", "AIG 8-K of 2008-11-26 (Items 1.01, 3.02)", "the Treasury Department's Series D preferred"),
    "AG30": ("0000950123-09-003740", "eightk", "EX-99.1__*", "2009-03-02", "accepted 2009-03-02 06:29 ET, before the open", "AIG Q4 2008 earnings release (8-K, exhibit 99.1)", "the Q4 2008 print"),
    "AG31": ("0000950123-09-003734", "tenk", "10-K__*", "2009-03-02", "accepted 2009-03-02 06:17 ET, before the open", "AIG FY2008 10-K", "2004-2008 EPS and revenue, the 2006-2008 diluted share counts, the business and the quarterly table"),
    "AG32": ("0000950123-09-004097", "eightk", "8-K__*", "2009-03-06", "accepted 2009-03-05 16:32 ET, after the close: the next trading day", "AIG 8-K of 2009-03-05 (Items 3.02, 5.01)", "the Series C preferred issued to the AIG Credit Facility Trust"),
    "AG33": ("0000950123-09-006778", "eightk", "8-K__*", "2009-04-20", "accepted 2009-04-17 19:50 ET, after the close: the next trading day", "AIG 8-K of 2009-04-17 (Items 1.01, 3.02)", "the Series F preferred and the Treasury commitment"),
    "AG34": ("0000950123-09-008290", "eightk", "EX-99.1__*", "2009-05-08", "accepted 2009-05-07 17:30 ET, after the close: the next trading day", "AIG Q1 2009 earnings release (8-K, exhibit 99.1)", "the Q1 2009 print"),
    "AG35": ("0000950123-09-008272", "tenq", "10-Q__*", "2009-05-08", "accepted 2009-05-07 16:45 ET, after the close: the next trading day", "AIG Q1 2009 10-Q", "the Q1 2009 statement of operations"),
    "AG36": ("0000930413-09-003116", "other", "DEF 14A__*", "2009-06-08", "accepted 2009-06-05 16:42 ET, after the close: the next trading day", "AIG 2009 proxy statement (DEF 14A)", "the one-for-twenty reverse stock split"),
    "AG37": ("0000950123-09-017102", "eightk", "8-K__*", "2009-06-25", "accepted 2009-06-25 11:35 ET, during the session", "AIG 8-K of 2009-06-25 (Item 1.01)", "the AIA and ALICO preferred interests agreements"),
    "AG38": ("0000950123-09-031640", "eightk", "EX-99.1__*", "2009-08-07", "accepted 2009-08-07 07:27 ET, before the open", "AIG Q2 2009 earnings release (8-K, exhibit 99.1)", "the Q2 2009 print"),
    "AG39": ("0000950123-09-031618", "tenq", "10-Q__*", "2009-08-07", "accepted 2009-08-07 07:04 ET, before the open", "AIG Q2 2009 10-Q", "the Q2 2009 statement of income"),
    "AG40": ("0000950123-09-058817", "eightk", "EX-99.1__*", "2009-11-06", "accepted 2009-11-06 07:15 ET, before the open", "AIG Q3 2009 earnings release (8-K, exhibit 99.1)", "the Q3 2009 print"),
    "AG41": ("0001047469-09-009659", "tenq", "10-Q__*", "2009-11-06", "accepted 2009-11-06 07:02 ET, before the open", "AIG Q3 2009 10-Q", "the Q3 2009 statement of income"),
    "AG42": ("0000950123-09-067031", "eightk", "8-K__*", "2009-12-01", "accepted 2009-12-01 06:02 ET, before the open", "AIG 8-K of 2009-12-01 (Item 1.01)", "the closing of the AIA and ALICO transactions"),
}
NUM = r"\(?\$?\s?\(?(?<![\d,.])[\d,]*\.?\d+(?![\d,.]*\d)\)?"


def num(c):
    """A cell's number: '(1,234.5)' -> -1234.5; a percent, a dash or a label -> None."""
    c = c.replace("$", "").strip()
    m = re.fullmatch(r"(\()?\s*([\d,]*\.?\d+)\s*(\))?", c)
    if not m:
        return None
    v = float(m.group(2).replace(",", ""))
    return -v if m.group(1) else v


class Filing:
    """A filing's main document: its converted rows (HTML) or its raw text (the plain-text 10-Ks to FY2002)."""

    def __init__(self, root, sid):
        acc, sub, pat = SRC[sid][:3]
        fs = [f for f in sorted(glob.glob(os.path.join(root, sub, acc, pat))) if not re.search(r"\.(htm|gif|jpg|pdf|xml)$", f)]
        html = [f for f in fs if f.endswith(".rows.txt") and os.path.exists(re.sub(r"\.rows\.txt$", ".htm", f))]
        fs = html or [f for f in fs if not f.endswith(".rows.txt")]
        assert len(fs) == 1, (sid, fs)
        self.sid, self.file = sid, fs[0]
        self.lines = open(fs[0], encoding="utf-8", errors="replace").read().split("\n")
        self.flat = norm(" ".join(self.lines))

    def quote(self, s):
        assert norm(s) in self.flat, (self.sid, "not in its filing", s[:140])
        if s not in CHECK.setdefault(self.file, []):
            CHECK[self.file].append(s)
        return s

    def index(self, s, start=0):
        for i, ln in enumerate(self.lines[start:], start):
            if s in ln:
                return i
        raise AssertionError((self.sid, "marker not found", s))

    def row(self, label, n=None, start=0):
        """The first converted row at or after `start` whose label matches, with at least n numbers: (row, numbers)."""
        for ln in self.lines[start:]:
            if re.match(label + r"[^|]*\|", ln):
                c = [num(x) for x in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
                v = [x for x in c if x is not None]
                if n is None or len(v) >= n:
                    return self.quote(ln), (v if n is None else v[:n])
        raise AssertionError((self.sid, "row not found", label))

    def text(self, label, n, after=""):
        """A plain-text statement line (its label may wrap): the label, then n numbers, first match after the marker."""
        i = self.flat.index(norm(after)) if after else 0
        m = re.compile(rf"{label}(?: \(\w\))*[ .$]*((?:{NUM}[ ]*){{{n}}})(?![\d,.])").search(self.flat, i)
        assert m, (self.sid, "text line not found", label)
        v = [num(x) for x in re.findall(r"\(?[\d,]*\.?\d+\)?", m.group(1).replace("$", " ").replace("( ", "("))]
        assert len(v) == n and None not in v, (self.sid, label, m.group(0))
        return self.quote(m.group(0).strip()), v


def pct(a, b):
    return (b / a - 1) * 100


r1 = lambda x: round(x + 0.0, 1)


def derived(r):
    """A print's growth rates, ratios and margins from its raw published figures ($ millions; ratios in %). A ratio needs a positive
    base (the RCL and MS rule): over negative revenues a margin, and against a negative figure a growth rate, has no value."""
    g = lambda a, b: r1(pct(a, b)) if a > 0 else None
    pm = lambda i, v: i / v * 100 if v > 0 else None
    m, m0 = pm(r["pretax_m"], r["revenue_m"]), pm(r["pretax_prior_m"], r["revenue_prior_m"])
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=g(r["revenue_prior_m"], r["revenue_m"]),
                seq_pct=g(r["revenue_prev_q_m"], r["revenue_m"]), npe_pct=g(r["npe_prior_m"], r["npe_m"]), cr=r["cr"],
                cr_bp=r1((r["cr"] - r["cr_prior"]) * 100), nii_pct=g(r["nii_prior_m"], r["nii_m"]), bvps_pct=g(r["bvps_prior"], r["bvps"]),
                pretax_margin=None if m is None else round(m + 0.0, 2),
                pretax_margin_bp=None if None in (m, m0) else r1((m - m0) * 100), npw_pct=g(r["gi_npw_prior_m"], r["gi_npw_m"]),
                gi_npe_pct=g(r["gi_npe_prior_m"], r["gi_npe_m"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "AIG.json"))
    a = ap.parse_args()
    F = {sid: Filing(a.filings, sid) for sid in SRC}
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5], "url": URL.format(nodash=s[0].replace("-", ""), acc=s[0]),
                     "supports": s[6]} for sid, s in SRC.items()}

    # ── the five-year tables: year -> value, by filing ──
    T = {}      # T[sid][key] = {year: value}; ROWS[sid] = the rows read
    ROWS = {sid: [] for sid in SRC}

    def put(sid, key, years, got):
        row, vals = got
        T.setdefault(sid, {})[key] = dict(zip(years, vals))
        ROWS[sid].append(row)

    span = lambda y: list(range(y, y - 5, -1))
    BEFORE = "Income before cumulative effect of accounting changes"
    f = F["AG4"]                                                       # FY2000 10-K: text, 1996-2000
    put("AG4", "cr", span(2000), f.text("Combined ratio", 5))
    put("AG4", "gi_npe", span(2000), f.text("Net premiums earned", 5))
    put("AG4", "life_prem", span(2000), f.text("Premium income", 5))
    put("AG4", "gi_nii", span(2000), f.text("Net investment income", 5, "Net premiums earned"))
    put("AG4", "life_nii", span(2000), f.text("Net investment income", 5, "Premium income"))
    put("AG4", "rev", span(2000), f.text(r"Revenues \(a\)", 5))
    put("AG4", "pre", span(2000), f.text("Income before income taxes and minority interest", 5))
    f = F["AG5"]                                                       # FY2001 10-K: text, 1997-2001
    put("AG5", "cr", span(2001), f.text(r"Combined ratio\(b\)", 5))
    put("AG5", "gi_npe", span(2001), f.text("Net premiums earned", 5))
    put("AG5", "life_prem", span(2001), f.text("Premium income", 5))
    put("AG5", "gi_nii", span(2001), f.text("Net investment income", 5, "Net premiums earned"))
    put("AG5", "life_nii", span(2001), f.text("Net investment income", 5, "Premium income"))
    i6 = "The following Selected Consolidated Financial Data, which has been restated to"
    put("AG5", "rev", span(2001), f.text(r"Revenues \(a\)", 5, i6))
    put("AG5", "pre", span(2001), f.text("Income before income taxes, minority interest and cumulative effect of accounting changes", 5, i6))
    put("AG5", "eps", span(2001), f.text("Diluted " + BEFORE, 5))
    f = F["AG6"]                                                       # FY2002 10-K: text, 1998-2002
    i6 = "THE FOLLOWING SELECTED CONSOLIDATED FINANCIAL DATA, WHICH HAS BEEN RESTATED TO"
    got = f.text(r"Combined ratio", 1)
    ln = next(x for x in f.lines if re.match(r"\s*Combined ratio\s+106\.0\(b\)\s+100\.7\(c\)", x))
    vals = [float(x) for x in re.findall(r"\d+\.\d", ln)]
    assert len(vals) == 5
    T.setdefault("AG6", {})["cr"] = dict(zip(span(2002), vals))
    ROWS["AG6"].append(f.quote(norm(ln).strip()))
    CHECK[f.file] = [x for x in CHECK[f.file] if x != got[0]]
    put("AG6", "prem", span(2002), f.text("Premiums and other considerations", 5, i6))
    put("AG6", "nii", span(2002), f.text("Net investment income", 5, i6))
    put("AG6", "rev", span(2002), f.text("Total revenues", 5, i6))
    put("AG6", "pre", span(2002), f.text("Income before income taxes, minority interest and cumulative effect of accounting changes", 5, i6))
    put("AG6", "eps", span(2002), f.text("Diluted " + BEFORE, 5, i6))
    # the converted 10-Ks: the selected data, from its own heading on
    HEAD = {"AG7": ("ITEM 6. | Selected Financial Data", 2003), "AG8": ("SELECTED CONSOLIDATED FINANCIAL DATA", 2004),
            "AG9": ("SELECTED CONSOLIDATED FINANCIAL DATA", 2005), "AG10": ("Selected Consolidated Financial Data", 2006),
            "AG16": ("Selected Consolidated Financial Data", 2007), "AG31": ("The Selected Consolidated Financial Data should be read", 2008)}
    EQ = {}
    for sid, (h, y) in HEAD.items():
        f = F[sid]
        s0 = f.index(h, 100)
        s0 = f.index("Premiums and other considerations |", s0) - 1
        for key, label in (("prem", "Premiums and other considerations"), ("nii", "Net investment income"), ("rev", "Total revenues"),
                           ("pre", r"Income (\(loss\) )?before income tax")):
            put(sid, key, span(y), f.row(label, 5, s0))
        put(sid, "tax", span(y), f.row(r"Income tax", 5, s0))
        put(sid, "ni", span(y), f.row(r"Net income", 5, s0))
        d0 = next(i for i in range(s0, s0 + 60) if re.match(r"Diluted(\(\w\))?\s*$", f.lines[i]))
        put(sid, "eps", span(y), f.row(r"Income (\(loss\) )?before cumulative effect", 5, d0))
        put(sid, "eq", span(y), f.row("Shareholders’ equity", 5, s0))
        EQ[sid] = T[sid]["eq"]
        # the components add up to the total: every number row between 'Revenues' and the total
        tot = [0.0] * 5
        i = s0 + 1
        while not f.lines[i].startswith("Total revenues"):
            c = [num(x) for x in re.sub(r"\s*\|\s*\)", ")", f.lines[i]).split("|")[1:]]
            c = [0.0 if v is None else v for v in c]
            assert len(c) == 5, (sid, f.lines[i])
            tot = [p + q for p, q in zip(tot, c)]
            i += 1
        assert all(abs(p - T[sid]["rev"][yy]) <= 2 for p, yy in zip(tot, span(y))), (sid, "revenue components")
    for sid, y in (("AG7", 2003), ("AG8", 2004), ("AG9", 2005), ("AG10", 2006), ("AG16", 2007)):
        f = F[sid]
        ln = next(x for x in f.lines if re.match(r"Combined ratio(\(\w\))? \|", x) and len(re.findall(r"\d+\.\d", x)) == 5)
        T[sid]["cr"] = dict(zip(span(y), [float(x) for x in re.findall(r"\d+\.\d", ln)]))
        ROWS[sid].append(f.quote(ln))
    f = F["AG31"]
    row, v = f.row("Combined ratio", 3, next(i for i, x in enumerate(f.lines) if x.startswith("Combined ratio | 109.1")))
    T["AG31"]["cr"] = dict(zip((2008, 2007, 2006), v))
    ROWS["AG31"].append(row)
    assert T["AG31"]["cr"][2008] == 109.1 and T["AG31"]["cr"][2007] == 90.1

    # ── year-end book value per share: shareholders' equity over shares outstanding (issued less treasury), both years from the balance
    # sheet of the year's own 10-K (the only filing that prints both counts; 2003-2004 from the FY2004 10-K/A) ──
    BS = {}
    sh = lambda f, rx: [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3}){2,3}", f.quote(re.search(rx, f.flat).group(0)))]
    TEXT_BS = {1997: "AG1", 1998: "AG2", 1999: "AG3", 2000: "AG4", 2001: "AG5", 2002: "AG6"}
    # the balance sheets of 1997-2000 print the prior year's count as issued then, before the year's stock split (paid as a stock
    # dividend), so that count is multiplied by the split: 3:2 in 1997 and 1998, 5:4 in 1999, 3:2 in 2000 (Yahoo's factors)
    SPLIT = {1997: 1.5, 1998: 1.5, 1999: 1.25, 2000: 1.5}
    for y, sid in TEXT_BS.items():
        f = F[sid]
        yy, py = str(y), str(y - 1)
        iss = sh(f, rf"[Ss]hares issued {yy}\s?-\s?[\d,]+; {py}\s?-\s?[\d,]+")
        tre = sh(f, rf"Treasury stock(?:, at cost)?; {yy}\s?-\s?[\d,]+; {py}\s?-\s?[\d,]+")
        row, eq = f.text(r"(?:Total capital funds|TOTAL CAPITAL FUNDS)", 2, re.search(rf"Treasury stock(?:, at cost)?; {yy}", f.flat).group(0))
        k = 1000.0 if y == 1997 else 1.0                               # the FY1997 10-K prints thousands
        BS[y] = {"source": sid, "equity_m": [eq[1] / k, eq[0] / k], "split": SPLIT.get(y, 1.0),
                 "shares_m": [round((iss[1] - tre[1]) / 1e6 * SPLIT.get(y, 1.0), 6), round((iss[0] - tre[0]) / 1e6, 6)], "rows": [row]}
    for y, sid in {2003: "AG7", 2004: "AG8", 2005: "AG9", 2006: "AG10"}.items():
        f = F[sid]
        ln = next(x for x in f.lines if x.startswith("Common stock, $2.50 par value; 5,000,000,000 shares authorized; shares issued"))
        iss = [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3}){3}", ln)][1:]
        iss = iss * 2 if len(iss) == 1 else iss
        tl = next(x for x in f.lines if re.match(rf"Treasury stock, at cost; {y}", x))
        tre = [int(x.replace(",", "")) for x in re.findall(r"\d{3},\d{3},\d{3}", tl)][:2]
        row, eq = f.row("Total shareholders’ equity", 2, f.lines.index(tl))
        f.quote(ln), f.quote(tl)
        BS[y] = {"source": sid, "equity_m": [eq[1], eq[0]], "shares_m": [round((iss[1] - tre[1]) / 1e6, 6), round((iss[0] - tre[0]) / 1e6, 6)],
                 "rows": [ln, tl, row]}
    for y, b in BS.items():
        b["bvps"] = [round(e / n, 4) for e, n in zip(b["equity_m"], b["shares_m"])]
    assert round(BS[2006]["bvps"][1], 2) == 39.09, "the Q4 2007 release prints $39.09 at the end of 2006"

    # ── rule T: 1997-2006, each change from the latest filing published by 2008-01-04 that reports both years ──
    BY = {1997: "AG4", 1998: "AG5", 1999: "AG6", 2000: "AG7", 2001: "AG8", 2002: "AG9", 2003: "AG10", 2004: "AG10", 2005: "AG10", 2006: "AG10"}
    rt = {k: {"raw": {}, "values": {}, "sources": {}} for k in ("npe", "cr", "nii", "bvps", "pretax_margin")}
    for y, sid in BY.items():
        t, p = T[sid], y - 1
        two = lambda k: [t[k][p], t[k][y]]
        prem = two("prem") if "prem" in t else [t["gi_npe"][v] + t["life_prem"][v] for v in (p, y)]
        nii = two("nii") if "nii" in t else [t["gi_nii"][v] + t["life_nii"][v] for v in (p, y)]
        rt["npe"]["raw"][str(y)] = {"npe_m": prem}
        rt["nii"]["raw"][str(y)] = {"nii_m": nii}
        rt["cr"]["raw"][str(y)] = {"cr": two("cr")}
        rt["bvps"]["raw"][str(y)] = {"bvps": BS[y]["bvps"]}
        rt["pretax_margin"]["raw"][str(y)] = {"pre_m": two("pre"), "rev_m": two("rev")}
        for k in rt:
            rt[k]["sources"][str(y)] = BS[y]["source"] if k == "bvps" else sid
        rt["npe"]["values"][str(y)] = round(pct(*prem) + 0.0, 2)
        rt["nii"]["values"][str(y)] = round(pct(*nii) + 0.0, 2)
        rt["cr"]["values"][str(y)] = round((t["cr"][y] - t["cr"][p]) * 100 + 0.0, 1)
        rt["bvps"]["values"][str(y)] = round(pct(*BS[y]["bvps"]) + 0.0, 2)
        rt["pretax_margin"]["values"][str(y)] = round((t["pre"][y] / t["rev"][y] - t["pre"][p] / t["rev"][p]) * 10000 + 0.0, 1)
    for k, (unit, lower) in {"npe": (1, False), "cr": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}.items():
        v = sorted(rt[k]["values"].values())
        med = (v[4] + v[5]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        rt[k].update(unit=unit, lower_is_better=lower, thresholds={"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)})
    rt["npe"]["note"] = ("consolidated premiums and other considerations; 1996-1998 the sum of General Insurance net premiums earned and life premium "
                         "income of the five-year tables, which print no consolidated line (1998: $27,823M against the later $27,817M)")
    rt["nii"]["note"] = "consolidated net investment income; 1996-1998 the sum of the General Insurance and life lines"
    rt["bvps"]["note"] = "shareholders' equity over shares outstanding, both years from the balance sheet of the year's own 10-K (2004: the 10-K/A); the prior year's count of 1997-2000 is restated for the year's split (3:2, 3:2, 5:4, 3:2)"
    rt["bvps"]["balance_sheets"] = {str(y): b for y, b in BS.items()}

    # ── diluted shares, each year from the latest filing that reports it ──
    SH = {}
    put_s = lambda y, v, sid, row: SH.setdefault(y, []).append((v, sid, row))
    row, v = F["AG3"].text("Diluted", 3, "Average shares outstanding: Basic")
    put_s(1997, v[2], "AG3", row)
    row, v = F["AG4"].text("Diluted", 3, "Average shares outstanding: Basic")
    put_s(1998, v[2], "AG4", row)
    row, v = F["AG5"].text("Diluted", 3, "AVERAGE SHARES OUTSTANDING: Basic")
    put_s(1999, v[2], "AG5", row)
    f = F["AG8"]
    want = {2002: "2,643", 2001: "2,659", 2000: "2,638"}
    for y, s in want.items():
        ln = f"Diluted | {s} | {s} | {s}"
        i = f.lines.index(ln)
        assert any(re.search(rf"Year Ended December 31, {y}", x) for x in f.lines[i - 45:i]), (y, "the restated share count's year")
        put_s(y, num(s), "AG8", f.quote(ln))
    row, v = F["AG9"].row("Diluted", 3, F["AG9"].index("Average shares outstanding:"))
    put_s(2003, v[2], "AG9", row)
    f = F["AG10"]
    row, v = f.row("Diluted", 3, f.index("Average shares outstanding:"))
    for y, x in zip((2006, 2005, 2004), v):
        put_s(y, x, "AG10", row)
    f = F["AG16"]
    row, v = f.row("Diluted", 3, f.index("Average shares outstanding:"))
    for y, x in zip((2007, 2006, 2005), v):
        put_s(y, x, "AG16", row)
    f = F["AG31"]
    i = next(i for i, x in enumerate(f.lines) if x == "Diluted | 2,634 | 2,598 | 2,623")
    row, v = f.row("Diluted", 3, i)
    for y, x in zip((2008, 2007, 2006), v):
        put_s(y, x, "AG31", row)

    HISTORY = {1997: "AG5", 1998: "AG6", 1999: "AG7", 2000: "AG8", 2001: "AG9"}      # the years before each vintage's own five

    def vintage(sid, y, years, extra):
        """The ten fiscal years to y: each from the latest filing published by the vintage that reports it."""
        order = ["AG5", "AG6", "AG7", "AG8", "AG9", "AG10", "AG16", "AG31"]
        order = order[:order.index(sid) + 1]
        src = {yy: next(s for s in reversed(order) if yy in T[s]["eps"]) for yy in years}
        for yy, s in HISTORY.items():
            assert yy not in src or src[yy] == s, (yy, s, src[yy])
        shares = {yy: [x for x in SH[yy] if x[1] in ["AG3", "AG4"] + order][-1] for yy in years}
        eps = {str(yy): T[src[yy]]["eps"][yy] for yy in years}
        t = T[sid]
        tx = t["tax"][y] / t["pre"][y]
        lbl = f"FY{y % 100:02d}"
        v = {"published": pub(sid), "sources": [sid], "company": "American International Group, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": {k: e for k, e in eps.items() if e > 0}, "eps_sources": {str(yy): s for yy, s in src.items()},
             "eps_published": {str(yy): pub(s) for yy, s in src.items()},
             "eps_excluded": {}, "eps_first_excluded": {},
             "revenue_usd_b": {str(yy): round(T[s]["rev"][yy] / 1000, 3) for yy, s in src.items()},
             "revenue_sources": {str(yy): s for yy, s in src.items()},
             "diluted_shares_m": {str(yy): x[0] for yy, x in shares.items()}, "shares_sources": {str(yy): x[1] for yy, x in shares.items()},
             "shares_published": {str(yy): pub(x[1]) for yy, x in shares.items()}, "shares_rows": {str(yy): x[2] for yy, x in shares.items()},
             "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income (loss) before income taxes and minority interest ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M (FY{y} 10-K)",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])),
             "prev_fy_npe_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "tax_rate": round(tx, 4), "tax_note": f"{lbl} income taxes ${t['tax'][y]:,.0f}M on pre-tax ${t['pre'][y]:,.0f}M",
             "pe_window_start": None, "fiscal_year": "years ended December 31", "dividend_annual": 0.0,
             "rows": list(dict.fromkeys(r for s in order for r in ROWS[s]))}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        v.update(extra)
        return v

    # ── the 10-Ks' words ──
    BL = ("insurance and financial services: General Insurance, Life Insurance & Retirement Services, Financial Services and Asset Management")
    act = "AIG’s primary activities include both General Insurance and Life Insurance & Retirement Services operations."
    cyc = "The commercial property and casualty insurance industry has historically experienced cycles of price erosion followed by rate strengthening"
    air = "The airline industry is sensitive to changes in economic conditions and is cyclical and highly competitive."
    q6, q7, q8 = F["AG10"], F["AG16"], F["AG31"]
    for q in (q6, q7, q8):
        q.quote(act), q.quote(air)
    q6.quote(cyc), q7.quote(cyc)
    lead = "The commercial property and casualty insurance industry has historically experienced cycles"
    assert lead not in q8.flat
    notself = ("the 10-K calls the airline industry of its aircraft lessor cyclical ('" + air + "'), never AIG or its insurance business, so DURABLE "
               "(the JPM and C reading: a cycle in the why, not the company's own label; label only)")
    why6 = f"'{act}' (FY2006 10-K, Item 1); '{cyc}' as a result of catastrophe or other significant losses (Item 7): one line of one of four segments; {notself}"
    mw7 = q7.quote("AIG’s management has concluded that a material weakness relating to the internal control over financial reporting and oversight relating to the fair value valuation of the AIGFP super senior credit default swap portfolio existed as of December 31, 2007.")
    why7 = f"'{act}' (FY2007 10-K, Item 1); '{cyc}' (Item 7): one line of one of four segments; '{mw7}' (Item 1A); {notself}"
    g8 = q8.quote("After consideration, management believes that it will have adequate liquidity to finance and operate AIG’s businesses and continue as a going concern for at least the next twelve months.")
    ad8 = q8.quote("AIG has been significantly and adversely affected by recent events in the marketplace as well as in its businesses, and is subject to significant risks, as discussed below.")
    rs8 = q8.quote("On October 3, 2008, AIG announced a restructuring plan under which AIG’s Life Insurance & Retirement Services operations and certain other businesses would be divested in whole or in part.")
    why8 = f"'{act}' (FY2008 10-K, Item 1); '{ad8}' (Item 1A); '{rs8}' and '{g8}' (Item 7); {notself}"

    def groups(sid, y):
        """Total revenues by line of the selected data (the C encoding): (line, $B, growth % where both years are positive)."""
        f = F[sid]
        s0 = f.index("Premiums and other considerations |", f.index(HEAD[sid][0], 100))
        out, rows = [], []
        for ln in f.lines[s0:]:
            if ln.startswith("Total revenues"):
                break
            c = [num(x) for x in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:3]]
            c = [0.0 if v is None else v for v in c]
            name = re.sub(r"\s*\((losses|loss)\)", "", ln.split("|")[0].strip()).replace("Unrealized market valuation losses on AIGFP super senior credit default swap portfolio", "AIGFP super senior CDS marks")
            name = name.replace("Realized capital gains", "Net realized capital gains") if name.startswith("Realized") else name
            out.append([name.replace("Premiums and other considerations", "Premiums"), round(c[0] / 1000, 3), r1(pct(c[1], c[0])) if min(c) > 0 else None])
            rows.append(f.quote(ln))
        assert abs(sum(g[1] for g in out) - T[sid]["rev"][y] / 1000) < 0.003
        return {"groups": out, "group_rows": rows, "groups_basis": f"FY{y % 100:02d} total revenues by line (FY{y % 100:02d} growth)"}

    base = ("diluted EPS before the cumulative effect of accounting changes, GAAP, each year from the latest filing that reports it (2000 and 2001 as "
            "restated by the FY2004 10-K/A and in the FY2005 10-K; 1997-1999 were not restated: the FY2001, FY2002 and FY2003 10-Ks); the company's 'adjusted "
            "net income' also removes realized capital gains and losses and the FAS 133 effect, which recur, so it is not used")
    keep7 = ("FY07 is kept at $2.39: the $11.5 billion unrealized market valuation loss on the AIGFP super senior credit default swap portfolio is a mark on "
             "positions held, reported in both the third and the fourth quarter and inside the company's own adjusted net income ($3.58 a share)")
    ex8 = "a loss, $(37.84) a share before cumulative effects; $(19.91) on the company's adjusted figure too"
    F["AG30"].quote("Adjusted net income (loss) | (52,053) | 9,308 | (19.91) | 3.58")
    F["AG15"].quote("Adjusted net income (d) | 9,308 | 15,405 | (39.6 | )% | 3.58 | 5.88 | (39.1 | )%")
    # book value per share at each year end, as the releases print it (2006 from the Q4 2007 release's year-ago column)
    vs = [vintage("AG10", 2006, range(1997, 2007), {"business_line": BL, "kind": "DURABLE", "why": why6, "normalization": base,
                  "book_value_ps": BS[2006]["bvps"][1] and round(BS[2006]["bvps"][1], 2), "book_value_note": "shareholders' equity over shares outstanding", **groups("AG10", 2006)}),
          vintage("AG16", 2007, range(1998, 2008), {"business_line": BL, "kind": "DURABLE", "why": why7, "normalization": base + "; " + keep7,
                  "book_value_ps": 37.87, **groups("AG16", 2007)}),
          vintage("AG31", 2008, range(1999, 2009), {"business_line": BL, "kind": "DURABLE", "why": why8, "normalization": base + "; " + keep7,
                  "book_value_ps": 19.60, "eps_excluded": {"2008": ex8}, **groups("AG31", 2008)})]
    assert T["AG31"]["eps"][2008] == -37.84 and "2008" not in vs[2]["eps_normalized"]
    # the 10-K/A of June 2006 (FY2005) omits Item 6 and repeats the Item 1 table and the statement: nothing it reports differs
    g = Filing(a.filings, "AG9")
    ka = open(glob.glob(os.path.join(a.filings, "tenk", "0000950123-06-007835", "10-K_A__*.rows.txt"))[0], encoding="utf-8").read()
    for r in ("Diluted | 2,627 | 2,637 | 2,637", "Total shareholders’ equity | 86,317 | 79,673", "Total revenues | 108,905 | 97,666 | 79,421"):
        assert r in ka and r in "\n".join(g.lines), r
    assert re.search(r"Combined ratio\(a\) \| 104\.7 \| 100\.3 \| 92\.7 \| 104\.9 \| \(c\) \| 103\.6", ka)
    # the 8-K of 2009-06-29 (FAS 160) revises presentation only: revenues, pre-tax income and EPS are the 10-K's, so it is no vintage
    k8 = open(glob.glob(os.path.join(a.filings, "eightk", "0000950123-09-018776", "EX-99.1__*.rows.txt"))[0], encoding="utf-8").read()
    for r in ("Total revenues | 11,104 | 110,064 | 113,387 | 108,781 | 97,823",):
        assert r in k8, r
    assert re.search(r"\(108,761\) \| 8,943 \| 21,687 \| 15,213 \| 14,845", k8) and re.search(r"\(37\.84\) \| 2\.39 \| 5\.36 \| 3\.99 \| 3\.73", k8)

    # ── the prints ──
    ST = {}         # the quarter's statement: (quarter, prior) and the year to date, from the 10-Q

    def statement(sid, n):
        f = F[sid]
        i = next(i for i, x in enumerate(f.lines) if re.match(r"Total revenues \|", x) and len([c for c in x.split("|")[1:] if num(c) is not None]) == n)
        s0 = max(j for j in range(i) if f.lines[j].startswith("Premiums and other considerations |"))
        out = {}
        for key, lab in (("npe", "Premiums and other considerations"), ("nii", "Net investment income"), ("rev", "Total revenues"),
                         ("pre", r"(Income|Loss)( \(loss\))? before income tax")):
            out[key] = f.row(lab, n, s0)
        for j in range(s0, i):                      # the credit default swap marks, where the statement prints them
            if "super senior credit default swap" in f.lines[j]:
                out["cds"] = f.row(re.escape(f.lines[j].split("|")[0].strip()), None, j)
        return out

    def highlights(sid):
        """The release's financial highlights: General Insurance premiums and combined ratio, EPS, shares, book value per share."""
        f = F[sid]
        h0 = f.index("General Insurance Operations")
        g = lambda lab, n=2: f.row(lab, n, h0)
        return {"npw": g("Net Premiums Written"), "npe": g("Net Premiums Earned"), "cr": g("Combined Ratio"), "bvps": g("Book Value Per Share")}

    prints = []

    def add(q, y, rel, fil, eps, adj, shares, marks, hl=None, next_print="", extra_note="", prev=None, proforma=None):
        h = highlights(hl or rel)
        fr = F[rel]
        eps_row = fr.quote(eps[2])
        adj_row = fr.quote(adj[2])
        rows = {"release": [h[k][0] for k in ("npw", "npe", "cr", "bvps")] + [eps_row, adj_row]}
        if q < 4:
            n = 2 if q == 1 else 4
            st = statement(fil, n)
            ST[(y, q)] = st
            v = {k: st[k][1][:2] for k in ("npe", "nii", "rev", "pre")}
            rows["statement"] = [st[k][0] for k in ("npe", "nii", "rev", "pre")]
            basis = "the 10-Q's statement of income"
        else:                                        # the year less the nine months; revenues and pre-tax income also in the quarterly table
            st = ST[(y, 3)]
            t = T[fil]
            v = {}
            for k, tk in (("npe", "prem"), ("nii", "nii"), ("rev", "rev"), ("pre", "pre")):
                v[k] = [t[tk][y] - st[k][1][2], t[tk][y - 1] - (st[k][1][3])]
            f = F[fil]
            q1 = {2007: "30,645", 2008: "14,031"}[y]        # the quarterly table's row starts with the first quarter
            j = next(i for i, x in enumerate(f.lines) if re.match(rf"Total revenues(\(\w\))* \| {q1} \|", x))
            rr, rv = f.row(r"Total revenues", 8, j)
            pr, pv = f.row(r"Income \(loss\) before income taxes", 8, j)
            assert rv[6:] == v["rev"] and pv[6:] == v["pre"], (y, "the year less nine months against the quarterly table", rv, v)
            rows["statement"] = [rr, pr] + [st[k][0] for k in ("npe", "nii")]
            basis = "the 10-K: revenues and pre-tax income from its quarterly table, premiums and investment income the year less the nine months"
        pq = prev if prev is not None else prints[-1]["raw"]["revenue_m"]
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": pq, "npe_m": v["npe"][0], "npe_prior_m": v["npe"][1],
               "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "gi_npw_m": h["npw"][1][0], "gi_npw_prior_m": h["npw"][1][1], "gi_npe_m": h["npe"][1][0], "gi_npe_prior_m": h["npe"][1][1],
               "cr": h["cr"][1][0], "cr_prior": h["cr"][1][1], "bvps": h["bvps"][1][0], "bvps_prior": h["bvps"][1][1]}
        d = derived(raw)
        sg = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
        us = lambda x: f"${x:,.2f}" if x >= 0 else f"$({-x:,.2f})"
        pc = lambda x: "no value over a negative base" if x is None else f"{x:+.1f}%"
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(rel), "source": rel, "extra_sources": ([hl] if hl else []) + [fil],
             "release": SRC[rel][3], "release_time": SRC[rel][4], "raw": raw, **d, "bvps_now": raw["bvps"],
             "eps_q": eps[0], "eps_q_prior": eps[1], "op_eps_q": adj[0], "op_eps_q_prior": adj[1], "diluted_shares_m": shares,
             "next_print": next_print,
             "sales_note": f"total revenues {sg(raw['revenue_m'])} vs {sg(raw['revenue_prior_m'])} a year earlier ({pc(d['sales_pct'])}; {basis}), realized capital gains and losses and {marks} in",
             "npe_note": f"premiums and other considerations {sg(raw['npe_m'])} ({pc(d['npe_pct'])}), net investment income {sg(raw['nii_m'])} ({pc(d['nii_pct'])}); General Insurance net premiums written {sg(raw['gi_npw_m'])} ({pc(d['npw_pct'])}), combined ratio {raw['cr']:.2f} vs {raw['cr_prior']:.2f}",
             "eps_note": f"quarter EPS {us(eps[0])} vs {us(eps[1])} (diluted); the company's adjusted figure {us(adj[0])} vs {us(adj[1])}; pre-tax income (loss) {sg(raw['pretax_m'])} vs {sg(raw['pretax_prior_m'])}",
             "shares_note": f"{shares:,.1f}M average diluted shares in the quarter; book value per share {us(raw['bvps'])} vs {us(raw['bvps_prior'])} a year earlier" + (f" ({proforma})" if proforma else ""),
             "rows": rows}
        if extra_note:
            p["note"] = extra_note
        prints.append(p)

    MARK = "the unrealized market valuation losses on the AIGFP super senior credit default swap portfolio"
    r7 = F["AG11"]
    Q2 = [x for x in r7.lines if re.match(r"Net income \| 4,277", x)][0]
    A2 = [x for x in r7.lines if re.match(r"Adjusted net income.*\| 4,626", x)][0]
    add(2, 2007, "AG11", "AG12", (1.64, 1.21, Q2), (1.77, 1.58, A2), 2613.0, "the FAS 133 effect", prev=30645.0, next_print="Q3 2007 earnings (November)")
    st = ST[(2007, 2)]
    assert st["rev"][1][2] - st["rev"][1][0] == 30645.0 and " 1.77 | 1.58" in A2 and " 1.64 | 1.21" in Q2, "Q1 2007 revenues: six months less the quarter"
    find = lambda sid, rx: next(x for x in F[sid].lines if re.match(rx, x))
    add(3, 2007, "AG13", "AG14", (1.19, 1.61, find("AG13", r"Net income \| 3,085")), (1.35, 1.53, find("AG13", r"Adjusted net income.*3,489")), 2589.0, MARK,
        next_print="Q4 2007 earnings (late February)")
    add(4, 2007, "AG15", "AG16", (-2.08, 1.31, find("AG15", r"Net income \(loss\) \| \(5,292\)")), (-1.25, 1.47, find("AG15", r"Adjusted net income \(loss\).*\(3,198\)")), 2550.0, MARK,
        next_print="Q1 2008 earnings (May)")
    add(1, 2008, "AG17", "AG18", (-3.09, 1.58, find("AG17", r"Net income \(loss\) \| \(7,805\)")), (-1.41, 1.68, find("AG17", r"Adjusted net income \(loss\).*\(3,561\)")), 2528.0, MARK,
        next_print="Q2 2008 earnings (August)")
    add(2, 2008, "AG20", "AG21", (-2.06, 1.64, find("AG20", r"Net income \(loss\) \| \(5,357\)")), (-0.51, 1.77, find("AG20", r"Adjusted net income \(loss\).*\(1,321\)")), 2605.0, MARK,
        next_print="Q3 2008 earnings (November)")
    add(3, 2008, "AG26", "AG28", (-9.05, 1.19, find("AG26", r"Net income \(loss\) \| \(24,468\)")), (-3.42, 1.35, find("AG26", r"Adjusted net income \(loss\).*\(9,240\)")), 2703.0, MARK, hl="AG27",
        next_print="Q4 2008 earnings (around the start of March)")
    pf = lambda sid, start: f"pro forma for the government's equity investments ${F[sid].row('Pro ?forma Book Value Per Share', 1)[1][0]:.2f}"
    add(4, 2008, "AG30", "AG31", (-22.95, -2.08, find("AG30", r"Net income \(loss\) \| \(61,659\)")), (-14.17, -1.25, find("AG30", r"Adjusted net income \(loss\).*\(37,931\)")), 2704.0, MARK,
        next_print="Q1 2009 earnings (May)", proforma=pf("AG30", 0),
        extra_note="the quarter's total revenues are negative (realized capital losses and valuation losses exceed premiums and investment income), so its pre-tax margin has no value and scores BASE (a ratio needs a positive base)")
    add(1, 2009, "AG34", "AG35", (-1.98, -3.09, find("AG34", r"Net loss attributable to AIG \| \(4,353\)")), (-0.97, -1.41, find("AG34", r"Adjusted net loss.*\(1,604\)")), 2705.0, MARK,
        next_print="Q2 2009 earnings (August)", proforma=pf("AG34", 0))
    split_note = "the release restates every per-share figure for the one-for-twenty reverse stock split"
    F["AG38"].quote("Share and per share amounts prior to the second quarter of 2009 have been restated to reflect the 1-for-20 reverse stock split effective June 30, 2009.")
    add(2, 2009, "AG38", "AG39", (2.30, -41.13, find("AG38", r"Net income \(loss\) attributable to AIG \| 1,822 \| \(5,357\) \| 2\.30")), (2.57, -10.15, find("AG38", r"Adjusted net income \(loss\) attributable to AIG \| 2,005")), 135.336, MARK,
        next_print="Q3 2009 earnings (November)", proforma=pf("AG38", 0), extra_note=split_note)
    add(3, 2009, "AG40", "AG41", (0.68, -181.02, find("AG40", r"Net income \(loss\) attributable to AIG \| 455 \| \(24,468\) \| 0\.68")), (2.85, -68.36, find("AG40", r"Adjusted net income \(loss\).*\| 1,909 \| \(9,240\) \| 2\.85")), 135.456, MARK,
        next_print="Q4 2009 earnings (late February)", proforma=pf("AG40", 0),
        extra_note=split_note + "; the year-ago quarter's $898M of total revenues, after its realized and valuation losses, is the base of the growth rate")
    assert (vs[1]["book_value_ps"], vs[2]["book_value_ps"]) == (prints[2]["bvps_now"], prints[6]["bvps_now"])
    for p in prints:                                 # each year-ago column against the print of a year before, where the sheet has it
        o = next((x for x in prints if (x["fy"], x["q"]) == (p["fy"] - 1, p["q"])), None)
        if o:
            assert o["raw"]["revenue_m"] == p["raw"]["revenue_prior_m"] and o["raw"]["npe_m"] == p["raw"]["npe_prior_m"], (p["quarter"], "year-ago column")

    # ── dividends, the split, capital ──
    dividends = [
        {"published": pub("AG12"), "quarterly": 0.20, "source": "AG12",
         "note": "$0.80 a year, $0.20 a quarter ('" + F["AG12"].quote("The quarterly dividend per common share, commencing with the dividend declared in May 2007 and payable on September 21, 2007, was $0.20.") + "')"},
        {"published": pub("AG18"), "quarterly": 0.22, "source": "AG18",
         "note": "$0.88 a year, $0.22 a quarter ('" + F["AG18"].quote("AIG’s Board of Directors declared a quarterly cash dividend on the common stock of $0.22 per share, payable on September 19, 2008 to shareholders of record on September 5, 2008") + "')"},
        {"published": pub("AG24"), "quarterly": 0.0, "source": "AG24",
         "note": "none: '" + F["AG24"].quote("its Board of Directors has determined that it will suspend the declaration of dividends on AIG’s common stock.") + "'"},
    ]
    splits = [
        {"effective": "2000-07-31", "ratio": 1.5, "source": "AG4", "published": pub("AG4"),
         "note": "the three-for-two split of 2000; Yahoo's split date 2000-07-31; the FY1999 10-K's 1997 diluted share count, published before it, is multiplied by 1.5"},
        {"effective": "2009-07-01", "ratio": 0.05, "source": "AG36", "published": pub("AG36"),
         "note": "the one-for-twenty reverse split ('" + F["AG36"].quote("to effect a reverse stock split of the outstanding AIG Common Stock at a ratio of one-for-twenty") +
                 "', 2009 proxy statement; effective June 30, 2009 in the Q2 2009 release); Yahoo's split date 2009-07-01, the first split-adjusted trading day; per-share facts published before it are multiplied by 20 and share counts divided by 20"},
    ]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*["'" + F[sid].quote(q) + "'" for q in qs])}
    capital = [
        C("AG19", "common stock and equity units sold in May 2008: {0} and {1}", "196,710,525 shares of its common stock, par value $2.50 per share, at a public offering price of $38.00 per share", "78,400,000 equity units"),
        C("AG22", "the revolving credit facility with the Federal Reserve Bank of New York: {0}; a warrant {1}", "AIG may borrow up to $85 billion from the NY Reserve Bank.", "to obtain up to 79.9% of the outstanding common stock of AIG (after taking into account the exercise of the warrant)"),
        C("AG23", "the revolving credit facility with the Federal Reserve Bank of New York: {0}; {1}", "AIG may borrow up to $85 billion from the NY Fed.", "The summary of terms also provides for a 79.9% equity interest in AIG."),
        C("AG25", "AIG {0} with the Federal Reserve Bank of New York on September 22, 2008", "entered into an $85 billion revolving credit facility"),
        C("AG29", "the Treasury Department's purchase {0} of {1}", "for an aggregate purchase price of $40,000,000,000", "4,000,000 shares of Series D Fixed Rate Cumulative Perpetual Preferred Stock"),
        C("AG32", "Series C preferred stock issued to the AIG Credit Facility Trust on March 4, 2009: its holders {0}", "have approximately 77.9 percent of the aggregate voting power of AIG’s common stock"),
        C("AG33", "the Treasury Department's five-year commitment under the Series F preferred stock {0}, beside the Series C preferred stock's voting interest", "in an amount up to $29.84 billion"),
        C("AG37", "agreements of June 25, 2009 to transfer preferred interests in AIA and ALICO to the Federal Reserve Bank of New York: {0} under the credit facility", "there will be a $25 billion reduction in the outstanding balance and maximum amount available to be borrowed"),
        C("AG42", "the AIA and ALICO transactions closed: {0}", "as of December 1, 2009, there was a $25 billion reduction in the outstanding balance of the FRBNY Facility"),
    ]
    adj_words = F["AG13"].quote("Excludes net realized capital gains (losses), cumulative effect of an accounting change and FAS 133, net of tax.")
    facts = {
        "_doc": "American International Group, Inc. (AIG), CIK 5272: dated facts for retro/build_aig.py, generated by retro/generators/aig/gen_aig.py from the filings; every fact carries the date it became public. See retro/README.md, \"AIG\".",
        "ticker": "AIG", "sources": sources, "history_vintages": vs, "prints": prints, "guides": [], "dividends": dividends, "events": [],
        "company_names": [], "listings": [], "splits": splits, "distributions": [], "capital": capital, "rule_t": rt,
        "adjusted_net_income": {"quote": adj_words, "source": "AG13", "use": "display only (the CB rule: realized gains and losses recur)"},
        "price_basis": "Yahoo AIG, split-adjusted; the builder multiplies by the splits after AS_OF, so each close is the price as traded on its date",
    }
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = [{"file": f, "strings": s} for f, s in CHECK.items()]
    json.dump({x["file"]: x["strings"] for x in n}, open(os.path.join(a.filings, "checklist_aig.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(vs)} vintages, {len(prints)} prints, {len(dividends)} dividends, {len(sources)} sources; {sum(len(x['strings']) for x in n)} strings to verify")


if __name__ == "__main__":
    main()
