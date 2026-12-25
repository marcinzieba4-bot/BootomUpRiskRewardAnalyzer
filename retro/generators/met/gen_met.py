#!/usr/bin/env python3
"""
Generate retro/facts/MET.json (2008-2009) from MetLife, Inc.'s own SEC filings (CIK 1099219).

    python3 -I retro/generators/met/gen_met.py --filings <dir> [--out retro/facts/MET.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 1099219 <dir>
    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2000-04-01 --to 2009-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2007-04-01 --to 2009-12-31 --forms 10-Q       # read, not cited

Every figure is read from its own labelled row or statement line (kept in the fact), every rate, margin, ratio change and rule-T value
is computed here and again by the builder, and every quotation and row is asserted in its own filing and written to
<dir>/checklist_met.json for retro/tools/verbatim.py. No filing accepted after 2009-12-31 is opened.

Rules (retro/README.md, "MET"; decided before any MET model was built or scored):
  - a print is the results release (8-K Item 2.02, exhibit 99.1): it carries the whole GAAP statement of income, shares and book value;
  - EPS: diluted, from continuing operations available to common shareholders, before the cumulative effect of accounting changes, GAAP,
    each year from the latest filing that reports it. The company's 'operating earnings' also remove net investment gains and losses,
    which recur, so they and every guide on them are display only (the CB rule);
  - FY2001 is excluded (listed charges above its net income) and FY2000 has earnings per share for its months as a stock company only,
    so the history and the P/E window start with FY2002;
  - a guide of net income per share in numbers is the current year's EPS as published (the PFE and SRE reading: discontinued operations
    in); a guided loss has no P/E, so the last full year stands (the LLY 2008 and CRM rule);
  - a Q4 release's EPS from continuing operations is its income from continuing operations less preferred dividends over its shares;
  - rule T over 1997-2006, each change from the latest filing published by 2008-01-04 that reports both years.
"""
import argparse
import glob
import json
import math
import os
import re

URL = "https://www.sec.gov/Archives/edgar/data/1099219/{nodash}/{acc}.txt"
CHECK = {}          # file -> the strings verbatim.py must find in it
norm = lambda x: re.sub(r"\s+", " ", x)
AFTER = "accepted {} ET, after the close: the next trading day"
BEFORE = "accepted {} ET, before the open"
REL = "MetLife {} results release (8-K, exhibit 99.1)"

# id: (accession, folder, main-document glob, published, filed, title, what it supports)
SRC = {
    "ME1": ("0000950123-01-500230", "tenk", "10-K405__*", "2001-03-14", "filed 2001-03-14 (EDGAR gives the date only)", "MetLife FY2000 10-K405", "rule T: 1996-1997"),
    "ME2": ("0000950123-02-002601", "tenk", "10-K405__*", "2002-03-18", "filed 2002-03-18 (EDGAR gives the date only)", "MetLife FY2001 10-K405", "the 2001 charges; rule T: 1997-1998 and book value per share 2000-2001"),
    "ME3": ("0000950123-03-002997", "tenk", "10-K__*", "2003-03-20", AFTER.format("2003-03-19 17:15"), "MetLife FY2002 10-K", "rule T: 1998-1999 and book value per share 2001-2002"),
    "ME4": ("0000950123-04-002912", "tenk", "10-K__*", "2004-03-08", AFTER.format("2004-03-05 17:24"), "MetLife FY2003 10-K", "rule T: 1999-2000 and book value per share 2002-2003"),
    "ME5": ("0000950123-05-002679", "tenk", "10-K__*", "2005-03-07", BEFORE.format("2005-03-07 08:34"), "MetLife FY2004 10-K", "the 2002 diluted share count; rule T: 2000-2001 and book value per share 2003-2004"),
    "ME6": ("0000950123-06-002375", "tenk", "10-K__*", "2006-03-01", AFTER.format("2006-02-28 17:16"), "MetLife FY2005 10-K", "the 2003 diluted share count; rule T: 2001-2002 and book value per share 2004-2005"),
    "ME7": ("0000950123-07-003039", "tenk", "10-K__*", "2007-03-02", AFTER.format("2007-03-01 16:58"), "MetLife FY2006 10-K", "2002-2006 EPS and revenue, the 2004-2006 diluted share counts, the business; rule T: 2002-2006"),
    "ME8": ("0000950123-07-010544", "eightk", "EX-99.1__*", "2007-08-01", AFTER.format("2007-07-31 16:38"), REL.format("Q2 2007"), "the Q2 2007 print"),
    "ME9": ("0000950123-07-014206", "eightk", "8-K__*", "2007-10-25", AFTER.format("2007-10-24 16:44"), "MetLife 8-K of 2007-10-24 (Item 8.01)", "the 2007 annual dividend"),
    "ME10": ("0000950123-07-014619", "eightk", "EX-99.1__*", "2007-11-01", AFTER.format("2007-10-31 17:23"), REL.format("Q3 2007"), "the Q3 2007 print"),
    "ME11": ("0000950123-07-016197", "eightk", "EX-99.2__*", "2007-12-03", BEFORE.format("2007-12-03 06:50"), "MetLife investor day release of 2007-12-03 (8-K, exhibit 99.2)", "the 2007 and 2008 operating earnings outlook (display only)"),
    "ME12": ("0000950123-08-000452", "eightk", "8-K__*", "2008-01-17", AFTER.format("2008-01-16 16:16"), "MetLife 8-K of 2008-01-16 (Item 8.01)", "the $1 billion repurchase authorization"),
    "ME13": ("0000950123-08-001202", "eightk", "EX-99.1__*", "2008-02-07", AFTER.format("2008-02-06 19:25"), REL.format("Q4 2007"), "the Q4 2007 print and the 2007 year"),
    "ME14": ("0000950123-08-002274", "tenk", "10-K__*", "2008-02-29", AFTER.format("2008-02-28 17:01"), "MetLife FY2007 10-K", "2003-2007 EPS and revenue, the 2005-2007 diluted share counts, the business"),
    "ME15": ("0000950123-08-005007", "eightk", "EX-99.1__*", "2008-05-02", AFTER.format("2008-05-01 17:29"), REL.format("Q1 2008"), "the Q1 2008 print"),
    "ME16": ("0000950123-08-008466", "eightk", "EX-99.1__*", "2008-07-30", AFTER.format("2008-07-29 16:23"), REL.format("Q2 2008"), "the Q2 2008 print"),
    "ME17": ("0000950123-08-011125", "eightk", "8-K__*", "2008-09-18", AFTER.format("2008-09-17 17:08"), "MetLife 8-K of 2008-09-17 (Item 8.01)", "the split-off of Reinsurance Group of America"),
    "ME18": ("0000950123-08-012313", "eightk", "EX-99.1__*", "2008-10-08", AFTER.format("2008-10-07 21:55"), "MetLife release of 2008-10-07 on expected third quarter results (8-K, exhibit 99.1)", "the expected Q3 2008 ranges (display only)"),
    "ME19": ("0000950123-08-012424", "eightk", "8-K__*", "2008-10-09", AFTER.format("2008-10-08 19:20"), "MetLife 8-K of 2008-10-08 (Item 7.01)", "the October 2008 common stock offering"),
    "ME20": ("0000950123-08-012937", "eightk", "EX-99.1__*", "2008-10-17", AFTER.format("2008-10-16 16:20"), "MetLife release of 2008-10-15 on the stock offering (8-K, exhibit 99.1)", "the offering's completion"),
    "ME21": ("0000950123-08-013809", "eightk", "EX-99.1__*", "2008-10-30", AFTER.format("2008-10-29 16:30"), REL.format("Q3 2008"), "the Q3 2008 print; the 2008 annual dividend"),
    "ME22": ("0000950123-08-015263", "eightk", "EX-99.1__*", "2008-11-14", AFTER.format("2008-11-13 17:43"), "MetLife 8-K of 2008-11-13 (Item 8.01, exhibit 99.1: selected financial data updated)", "2003-2007 EPS and revenue without Reinsurance Group of America"),
    "ME23": ("0000950123-08-017090", "eightk", "EX-99.2__*", "2008-12-08", BEFORE.format("2008-12-08 07:18"), "MetLife investor day release of 2008-12-08 (8-K, exhibit 99.2)", "the 2008 net income per share range; the 2009 operating earnings outlook (display only)"),
    "ME24": ("0000950123-09-001851", "eightk", "EX-99.1__*", "2009-02-04", AFTER.format("2009-02-03 17:19"), REL.format("Q4 2008"), "the Q4 2008 print and the 2008 year"),
    "ME25": ("0000950123-09-003725", "tenk", "10-K__*", "2009-03-02", AFTER.format("2009-02-27 20:20"), "MetLife FY2008 10-K", "2004-2008 EPS and revenue, the 2006-2008 diluted share counts, the business"),
    "ME26": ("0000950123-09-006670", "eightk", "8-K__*", "2009-04-17", AFTER.format("2009-04-16 16:05"), "MetLife 8-K of 2009-04-16 (Item 7.01)", "the Capital Purchase Program declined"),
    "ME27": ("0000950123-09-007657", "eightk", "EX-99.1__*", "2009-05-01", AFTER.format("2009-04-30 20:19"), REL.format("Q1 2009"), "the Q1 2009 print"),
    "ME28": ("0000950123-09-008536", "eightk", "EX-99.1__*", "2009-05-12", AFTER.format("2009-05-11 16:16"), "MetLife release of 2009-05-07 on the Supervisory Capital Assessment Program (8-K, exhibit 99.1)", "the capital assessment's result"),
    "ME29": ("0000950123-09-027781", "eightk", "EX-99.1__*", "2009-07-31", AFTER.format("2009-07-30 17:07"), REL.format("Q2 2009"), "the Q2 2009 print"),
    "ME30": ("0000950123-09-054969", "eightk", "EX-99.1__*", "2009-10-30", AFTER.format("2009-10-29 17:28"), REL.format("Q3 2009"), "the Q3 2009 print; the 2009 annual dividend"),
    "ME31": ("0000950123-09-068667", "eightk", "EX-99.2__*", "2009-12-07", BEFORE.format("2009-12-07 07:15"), "MetLife investor day release of 2009-12-07 (8-K, exhibit 99.2)", "the 2009 net loss range (no P/E) and the 2010 operating earnings outlook (display only)"),
}
NUM = r"\(?\$?\s?\(?(?<![\d,.])[\d,]*\.?\d+(?![\d,.]*\d)\)?"


def num(c):
    """A cell's number: '(1,234.5)' -> -1234.5; a percent, a dash or a label -> None."""
    m = re.fullmatch(r"(\()?\s*([\d,]*\.?\d+)\s*(\))?", c.replace("$", "").strip())
    if not m:
        return None
    v = float(m.group(2).replace(",", ""))
    return -v if m.group(1) else v


class Filing:
    """A filing's document: its converted rows (HTML) or its raw text (the plain-text 10-Ks to FY2005)."""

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

    def row(self, label, n, start=0):
        """The first converted row at or after `start` whose label matches, with at least n numbers: (row, the first n)."""
        for ln in self.lines[start:]:
            if re.match(label + r"[^|]*\|", ln):
                v = [x for x in (num(c) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]) if x is not None]
                if len(v) >= n:
                    return self.quote(ln), v[:n]
        raise AssertionError((self.sid, "row not found", label))

    def text(self, label, n, after):
        """A plain-text statement line (its label may wrap): the label, footnote marks, dot leaders, then n numbers, after the marker."""
        i = self.flat.index(norm(after))
        m = re.compile(rf"{label}(?:\s?\(\w+\))*[ .]*((?:{NUM}[ ]*){{{n}}})(?![\d,.])").search(self.flat, i)
        assert m, (self.sid, "text line not found", label)
        v = [num(x) for x in re.findall(r"\(?[\d,]*\.?\d+\)?", re.sub(r"\(\s*", "(", m.group(1).replace("$", " ")))]
        assert len(v) == n and None not in v, (self.sid, label, m.group(0))
        return self.quote(m.group(0).strip()), v


pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
M = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
US = lambda x: f"${x:,.2f}" if x >= 0 else f"$({-x:,.2f})"


def derived(r):
    """A print's growth rates, ratios and margins from its raw published figures ($ millions). A ratio needs a positive base."""
    g = lambda a, b: r1(pct(a, b)) if a is not None and a > 0 else None
    m, m0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    b, b0 = r["benefits_m"] / (r["premiums_m"] + r["fees_m"]) * 100, r["benefits_prior_m"] / (r["premiums_prior_m"] + r["fees_prior_m"]) * 100
    pfo, pfo0 = r["premiums_m"] + r["fees_m"] + r["other_m"], r["premiums_prior_m"] + r["fees_prior_m"] + r["other_prior_m"]
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=g(r["revenue_prior_m"], r["revenue_m"]),
                seq_pct=g(r["revenue_prev_q_m"], r["revenue_m"]), pfo_pct=g(pfo0, pfo), prem_pct=g(r["premiums_prior_m"], r["premiums_m"]),
                ben=round(b + 0.0, 2), ben_bp=r1((b - b0) * 100), nii_pct=g(r["nii_prior_m"], r["nii_m"]),
                bvps_pct=g(r["bvps_prior"], r["bvps"]), pretax_margin=round(m + 0.0, 2), pretax_margin_bp=r1((m - m0) * 100))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "MET.json"))
    a = ap.parse_args()
    F = {sid: Filing(a.filings, sid) for sid in SRC}
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5], "url": URL.format(nodash=s[0].replace("-", ""), acc=s[0]),
                     "supports": s[6]} for sid, s in SRC.items()}

    # ── the five-year tables of the selected data: T[sid][key] = {year: value}; ROWS[sid] = the rows read ──
    T, ROWS = {}, {sid: [] for sid in SRC}

    def put(sid, key, y, got):
        T.setdefault(sid, {})[key] = dict(zip(range(y, y - 5, -1), got[1]))
        ROWS[sid].append(got[0])

    LINES = (("prem", "Premiums"), ("fees", "Universal life and investment-type product policy fees"), ("nii", "Net investment income"),
             ("other", "Other revenues"), ("rev", "Total revenues"), ("ben", "Policyholder benefits and claims"))
    for sid, y in {"ME1": 2000, "ME2": 2001, "ME3": 2002, "ME4": 2003, "ME5": 2004, "ME6": 2005}.items():
        mark = "STATEMENTS OF INCOME DATA"
        for key, lab in LINES:
            put(sid, key, y, F[sid].text(lab, 5, mark))
        pre = r"Income (?:from continuing operations )?before provision for income tax(?:es)?(?: and discontinued operations)?"
        put(sid, "pre", y, F[sid].text(pre, 5, mark))
    for sid, y in {"ME7": 2006, "ME14": 2007, "ME22": 2007, "ME25": 2008}.items():
        f = F[sid]
        s0 = next(i for i, x in enumerate(f.lines) if re.match(rf"Premiums \| [\d,]+( \| [\d,]+){{4}}$", x))
        assert any(f.lines[s0 - k].startswith(f"{y} | {y - 1} | {y - 2} | {y - 3} | {y - 4}") for k in range(2, 6)), (sid, "years of the table")
        for key, lab in LINES + (("gains", r"Net investment gains \(losses\)"), ("pre", "Income from continuing operations before provision for income tax"),
                                 ("tax", "Provision for income tax"), ("cont", r"Income from continuing operations(?= \|)"), ("ni", "Net income")):
            put(sid, key, y, f.row(lab, 5, s0))
        d0 = next(i for i in range(s0, s0 + 90) if f.lines[i].startswith("Income from Continuing Operations Available to Common Shareholders Per Common Share"))
        put(sid, "eps", y, f.row("Diluted", 5, d0))
        for yy in range(y, y - 5, -1):                 # the components add up to the total
            t = T[sid]
            assert abs(sum(t[k][yy] for k in ("prem", "fees", "nii", "other", "gains")) - t["rev"][yy]) <= 1, (sid, yy, "revenue components")
            assert abs(t["pre"][yy] - t["tax"][yy] - t["cont"][yy]) <= 1, (sid, yy, "pre-tax income less tax")

    # ── rule T: 1997-2006, each change from the latest filing published by 2008-01-04 that reports both years ──
    # book value per share: total equity less the preferred stock's liquidation preference over the common shares outstanding, both years
    # from the balance sheet of the year's own 10-K; none before 2000, when the company had no shares
    SHO = {2000: ("ME1", ["760,681,913 shares outstanding."]), 2001: ("ME2", ["715,506,525 shares outstanding at December 31, 2001 and 760,681,913 shares outstanding at December 31, 2000."]),
           2002: ("ME3", ["700,278,412 shares outstanding at December 31, 2002 and 715,506,525 shares outstanding at December 31, 2001."]),
           2003: ("ME4", ["757,186,137 shares outstanding at December 31, 2003 and 700,278,412 shares outstanding at December 31, 2002."]),
           2004: ("ME5", ["732,487,999 shares outstanding at December 31, 2004 and 757,186,137 shares outstanding at December 31, 2003."]),
           2005: ("ME6", ["757,537,064 shares and 732,487,999 shares outstanding at December 31, 2005 and 2004"]),
           2006: ("ME7", ["751,984,799 and 757,537,064 shares outstanding at December 31, 2006 and 2005"])}
    PREF = {2005: 2100.0, 2006: 2100.0}
    F["ME7"].quote("84,000,000 shares issued and outstanding")
    F["ME7"].quote("$2,100 aggregate liquidation preference")
    F["ME6"].quote("84,000,000 shares issued and outstanding")
    BS = {}
    for y in range(2001, 2007):
        sid, qs = SHO[y]
        f = F[sid]
        n1, n0 = [int(x.replace(",", "")) / 1e6 for x in re.findall(r"\d{3},\d{3},\d{3}", f.quote(qs[0]))]
        if sid == "ME7":
            row, eq = f.row("Total stockholders’ equity", 2, f.index("Balance Sheet Data"))
        else:
            row, eq = f.text(r"Total (?:stockholders' )?equity", 2, "BALANCE SHEET DATA")
        BS[y] = {"source": sid, "equity_m": [eq[1], eq[0]], "preferred_m": [PREF.get(y - 1, 0.0), PREF.get(y, 0.0)], "shares_m": [round(n0, 6), round(n1, 6)], "rows": [qs[0], row]}
        BS[y]["bvps"] = [round((e - p) / n, 4) for e, p, n in zip(BS[y]["equity_m"], BS[y]["preferred_m"], BS[y]["shares_m"])]
    BY = {1997: "ME1", 1998: "ME2", 1999: "ME3", 2000: "ME4", 2001: "ME5", 2002: "ME6", 2003: "ME7", 2004: "ME7", 2005: "ME7", 2006: "ME7"}
    rt = {k: {"raw": {}, "values": {}, "sources": {}} for k in ("pfo", "ben", "nii", "bvps", "pretax_margin")}
    for y, sid in BY.items():
        t, p = T[sid], y - 1
        two = lambda *k: [round(sum(t[x][yy] for x in k), 3) for yy in (p, y)]
        raw = {"pfo": {"pfo_m": two("prem", "fees", "other")}, "nii": {"nii_m": two("nii")}, "ben": {"ben_m": two("ben"), "premfee_m": two("prem", "fees")},
               "pretax_margin": {"pre_m": two("pre"), "rev_m": two("rev")}}
        if y in BS:
            raw["bvps"] = {"bvps": BS[y]["bvps"]}
        val = {"pfo": lambda r: round(pct(*r["pfo_m"]) + 0.0, 2), "nii": lambda r: round(pct(*r["nii_m"]) + 0.0, 2), "bvps": lambda r: round(pct(*r["bvps"]) + 0.0, 2),
               "ben": lambda r: round((r["ben_m"][1] / r["premfee_m"][1] - r["ben_m"][0] / r["premfee_m"][0]) * 10000 + 0.0, 1),
               "pretax_margin": lambda r: round((r["pre_m"][1] / r["rev_m"][1] - r["pre_m"][0] / r["rev_m"][0]) * 10000 + 0.0, 1)}
        for k, r in raw.items():
            rt[k]["raw"][str(y)], rt[k]["values"][str(y)] = r, val[k](r)
            rt[k]["sources"][str(y)] = BS[y]["source"] if k == "bvps" else sid
    for k, (unit, lower) in {"pfo": (1, False), "ben": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}.items():
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        rt[k].update(unit=unit, lower_is_better=lower, thresholds={"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)})
    rt["pfo"]["note"] = "premiums, universal life and investment-type product policy fees, and other revenues, the sum of three lines of the statement of income"
    rt["ben"]["note"] = "policyholder benefits and claims over premiums and policy fees, change in basis points"
    rt["bvps"]["note"] = "2001-2006 only: the company had no shares before April 2000; equity less the preferred stock's liquidation preference over common shares outstanding, both years from the year's own 10-K"
    rt["bvps"]["balance_sheets"] = {str(y): b for y, b in BS.items()}

    # ── diluted shares, each year from the latest filing that reports it ──
    SH = {}
    put_s = lambda y, v, sid, row: SH.setdefault(y, []).append((round(v / 1e6, 3), sid, row))
    for sid, y in (("ME5", 2004), ("ME6", 2005)):
        row, v = F[sid].text("for diluted earnings per (?:common )?share", 3, "Weighted average common stock outstanding for basic")
        for yy, x in zip((y, y - 1, y - 2), v):
            put_s(yy, x, sid, row)
    for sid, y in (("ME7", 2006), ("ME14", 2007), ("ME25", 2008)):
        row, v = F[sid].row("Weighted average common stock outstanding for diluted earnings per common share", 3)
        for yy, x in zip((y, y - 1, y - 2), v):
            put_s(yy, x, sid, row)

    # ── FY2001: the listed charges against the year ──
    f = F["ME2"]
    sept = f.text("September 11, 2001 tragedies, net of income tax", 1, "Adjustments to reconcile operating")[1][0]
    f.quote("As of December 31, 2001, the Company's estimate of the total expected insurance losses related to the tragedies is $208 million, net of income tax of $117 million.")
    f.quote("The charges, net of income tax, reduced earnings per share for the year ended December 31, 2001 by $0.43, on a diluted basis.")
    assert re.search(r"Total\.+ \$499 \$330", f.flat), "the realignment charges after tax"
    legal = re.search(r"exposure to asbestos or asbestos-containing products\(b\)\.+ 250 .{0,80}?Income tax on such charges\.+ \(91\)", f.flat)
    assert legal and sept == 208.0, "the legal charges: $250M before and $159M after tax"
    ni01 = f.text(r"Net income", 5, "STATEMENTS OF INCOME DATA")[1][0]
    assert ni01 == 473.0 and 330 + sept + (250 - 91) == 697 > ni01
    ex01 = ("a distorted year: the FY2001 10-K lists $697M of charges after tax (business realignment $330M, the September 11 claims $208M, "
            "race-conscious underwriting, sales practices and asbestos proceedings $159M) against net income of $473M, and its own adjusted figure also leaves "
            "out realized investment gains and losses")
    ex00 = "earnings per share only from April 7, 2000, the date of demutualization: a part-year"
    f.quote("Based on earnings subsequent to the date of demutualization.")

    TABLES = ["ME7", "ME14", "ME22", "ME25"]
    FILED = {"ME7": "FY2006 10-K", "ME14": "FY2007 10-K", "ME22": "8-K of 2008-11-13", "ME25": "FY2008 10-K"}

    def vintage(sid, y, extra):
        """FY2002 (the first usable year) to y: each year from the latest filing published by the vintage that reports it."""
        order = TABLES[:TABLES.index(sid) + 1]
        years = range(2002, y + 1)
        src = {yy: next(s for s in reversed(order) if yy in T[s]["eps"]) for yy in years}
        shares = {yy: [x for x in SH[yy] if pub(x[1]) <= pub(sid)][-1] for yy in years}
        t, lbl, doc = T[sid], f"FY{y % 100:02d}", FILED[sid]
        ben = t["ben"][y] / (t["prem"][y] + t["fees"][y]) * 100
        pfo = lambda yy: t["prem"][yy] + t["fees"][yy] + t["other"][yy]
        v = {"published": pub(sid), "sources": [sid], "company": "MetLife, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": {str(yy): T[s]["eps"][yy] for yy, s in src.items()}, "eps_sources": {str(yy): s for yy, s in src.items()},
             "eps_excluded": {}, "eps_first_excluded": {"2000": ex00, "2001": ex01},
             "revenue_usd_b": {str(yy): round(T[s]["rev"][yy] / 1000, 3) for yy, s in src.items()},
             "diluted_shares_m": {str(yy): x[0] for yy, x in shares.items()}, "shares_sources": {str(yy): x[1] for yy, x in shares.items()},
             "shares_rows": {str(yy): x[2] for yy, x in shares.items()},
             "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income from continuing operations before income tax {M(t['pre'][y])} / total revenues {M(t['rev'][y])} ({doc})",
             "prev_fy_benefit_ratio": round(ben, 1), "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_pfo_growth": r1(pct(pfo(y - 1), pfo(y))),
             "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax {M(t['tax'][y])} on pre-tax {M(t['pre'][y])} ({doc})",
             "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": ROWS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        groups = [[n, round(t[k][y] / 1000, 3), r1(pct(t[k][y - 1], t[k][y])) if min(t[k][y], t[k][y - 1]) > 0 else None] for k, n in
                  (("prem", "Premiums"), ("fees", "Policy fees"), ("nii", "Net investment income"), ("other", "Other revenues"), ("gains", "Net investment gains (losses)"))]
        assert abs(sum(g[1] for g in groups) - t["rev"][y] / 1000) < 0.002
        v.update(groups=groups, groups_basis=f"{lbl} total revenues by line ({lbl} growth)", **extra)
        return v

    # ── the 10-Ks' words ──
    BL = "life insurance, annuities, group benefits, retirement and savings products, and auto and home insurance"
    lead = lambda sid, s: F[sid].quote(s)
    a6 = lead("ME7", "MetLife, Inc. is a leading provider of insurance and other financial services with operations throughout the United States and the regions of Latin America, Europe, and Asia Pacific.")
    a7 = lead("ME14", "MetLife, Inc. is a leading provider of insurance and other financial services with operations throughout the United States and the regions of Latin America, Europe, and Asia Pacific.")
    a8 = lead("ME25", "MetLife is a leading provider of individual insurance, employee benefits and financial services with operations throughout the United States and the Latin America, Europe, and Asia Pacific regions.")
    comp = "The life insurance industry remains highly competitive."
    for s in ("ME7", "ME14", "ME25"):
        F[s].quote(comp)
        assert not re.search(r"\b(is|are|historically|highly) cyclical", F[s].flat), (s, "the 10-K calls something cyclical: read it")
    notself = "the 10-K calls neither the company nor its business cyclical, so DURABLE (label only)"
    o8 = lead("ME25", "the resulting impact of the financial markets on net investment gains (losses) and unrealized investment gains (losses) can and will vary greatly and therefore, it is difficult to predict.")
    why6 = f"'{a6}' (FY2006 10-K); '{comp}' (Item 7); {notself}"
    why7 = f"'{a7}' (FY2007 10-K); '{comp}' (Item 7); {notself}"
    why8 = f"'{a8}' (FY2008 10-K); '{comp}' and '{o8}' (Item 7); {notself}"
    op_words = F["ME10"].quote("both of which can fluctuate significantly from period to period")
    base = ("diluted EPS from continuing operations available to common shareholders, before the cumulative effect of accounting changes, GAAP; the company's operating "
            f"earnings also leave out net investment gains and losses, net of tax ('{op_words}'), which recur, so they are not used")
    from_ = lambda sid, first, rest="": f"; {first} from the {FILED[sid]}{rest}"
    vs = [vintage("ME7", 2006, {"business_line": BL, "kind": "DURABLE", "why": why6, "normalization": base + from_("ME7", "2002-2006"), "book_value_ps": round(BS[2006]["bvps"][1], 2)}),
          vintage("ME14", 2007, {"business_line": BL, "kind": "DURABLE", "why": why7, "normalization": base + from_("ME14", "2003-2007", ", 2002 from the FY2006 10-K"), "book_value_ps": 43.94}),
          vintage("ME22", 2007, {"business_line": BL, "kind": "DURABLE", "why": why7, "book_value_ps": 43.94,
                  "normalization": base + from_("ME22", "2003-2007", ", with Reinsurance Group of America in discontinued operations; 2002 from the FY2006 10-K, on the basis before that change")}),
          vintage("ME25", 2008, {"business_line": BL, "kind": "DURABLE", "why": why8, "book_value_ps": 27.33,
                  "normalization": base + from_("ME25", "2004-2008", "; 2003 from the 8-K of 2008-11-13 and 2002 from the FY2006 10-K, both with businesses since reclassified still in continuing operations")})]
    assert [v["eps_normalized"]["2002"] for v in vs] == [1.35] * 4
    # the 8-K of 2009-06-12 (noncontrolling interests) repeats every EPS figure of the FY2008 10-K, so it is no vintage
    k = open(glob.glob(os.path.join(a.filings, "eightk", "0000950123-09-013688", "EX-99.1__*.rows.txt"))[0], encoding="utf-8").read()
    assert "Diluted | 4.54 | 5.20 | 3.60 | 3.82 | 3.24" in k and "Total revenues | 50,990 | 47,158 | 42,929 | 39,927 | 34,554" in k
    assert list(T["ME25"]["eps"].values()) == [4.54, 5.20, 3.60, 3.82, 3.24] and list(T["ME25"]["rev"].values()) == [50989, 47158, 42929, 39927, 34554]

    # ── the prints ──
    prints = []

    def add(q, y, sid, next_print, prev=False, note="", year=None):
        f = F[sid]
        t0 = next(i for i, x in enumerate(f.lines) if x.startswith("Premiums |"))
        n = 2 if q == 1 else 4
        g = lambda lab, k=n, s=t0: f.row(lab, k, s)
        st = {k_: g(lab) for k_, lab in LINES}
        st["pre"] = g(r"Income (\(loss\) )?from continuing operations before provision for income tax")
        st["tax"] = g("Provision for income tax")
        st["cont"] = next((f.quote(x), [num(c) for c in x.split("|")[1:n + 1]]) for x in f.lines[t0:] if re.match(r"Income (\(loss\) )?from continuing operations(, net of income tax)? \|", x))
        gain = next((x for x in f.lines[t0:t0 + 14] if re.match(r"(Total net|Net) investment gains \(losses\) \|", x)), None)
        assert gain, (sid, "net investment gains row")
        st["gains"] = (f.quote(gain), [num(c) for c in gain.split("|")[1:n + 1]])
        for i in range(n):
            assert abs(sum(st[k_][1][i] for k_ in ("prem", "fees", "nii", "other", "gains")) - st["rev"][1][i]) <= 1, (sid, i, "revenue components")
            assert abs(st["pre"][1][i] - st["tax"][1][i] - st["cont"][1][i]) <= 1, (sid, i, "pre-tax income less tax")
        bv, bx = f.row(r"Book value per diluted common share(?!,)", 2), f.row(r"Book value per diluted common share, excluding", 2)
        eps = f.row(r"Net income( \(loss\))? available to (MetLife, Inc\.’s )?common shareholders per common share", 2, t0)
        op = f.row(r"Operating earnings available to common shareholders per common share", 2, t0)
        shr = f.row(r"Weighted average common shares outstanding", 2, t0)
        v = {k_: st[k_][1] for k_ in st}
        pq = None if prev is None else prev if prev is not False else prints[-1]["raw"]["revenue_m"]
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": pq, "premiums_m": v["prem"][0], "premiums_prior_m": v["prem"][1],
               "fees_m": v["fees"][0], "fees_prior_m": v["fees"][1], "other_m": v["other"][0], "other_prior_m": v["other"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1],
               "benefits_m": v["ben"][0], "benefits_prior_m": v["ben"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1], "bvps": bv[1][0], "bvps_prior": bv[1][1]}
        d = derived(raw)
        pfo = raw["premiums_m"] + raw["fees_m"] + raw["other_m"]
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(sid), "source": sid, "release": SRC[sid][3], "release_time": SRC[sid][4], "raw": raw, **d,
             "bvps_now": raw["bvps"], "eps_q": eps[1][0], "eps_q_prior": eps[1][1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": shr[1][0],
             "next_print": next_print,
             "sales_note": f"total revenues {M(raw['revenue_m'])} vs {M(raw['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%; the release's statement of income), net investment gains (losses) of {M(v['gains'][0])} vs {M(v['gains'][1])} in",
             "pfo_note": f"premiums, fees and other revenues {M(pfo)} ({d['pfo_pct']:+.1f}%), premiums alone {M(raw['premiums_m'])} ({d['prem_pct']:+.1f}%); net investment income {M(raw['nii_m'])} ({d['nii_pct']:+.1f}%); "
                         f"policyholder benefits and claims {M(raw['benefits_m'])}, {d['ben']:.1f}% of premiums and policy fees",
             "eps_note": f"quarter net income per diluted share {US(eps[1][0])} vs {US(eps[1][1])}; the company's operating figure {US(op[1][0])} vs {US(op[1][1])}; pre-tax income (loss) from continuing operations {M(raw['pretax_m'])} vs {M(raw['pretax_prior_m'])}",
             "shares_note": f"{shr[1][0]:,.1f}M average diluted shares in the quarter; book value per diluted share {US(bv[1][0])} vs {US(bv[1][1])} a year earlier ({US(bx[1][0])} vs {US(bx[1][1])} without accumulated other comprehensive income)",
             "rows": [x[0] for x in st.values()] + [bv[0], bx[0], eps[0], op[0], shr[0]]}
        if note:
            p["note"] = note
        if year:                                      # the full year of a Q4 release: EPS from continuing operations over its own shares
            pref = f.row("Preferred stock dividends", 4, t0)
            sy = f.row(r"Weighted average common shares outstanding", 4, t0)[1]
            e = round((v["cont"][2] - pref[1][2]) / sy[2] + 1e-9, 2)
            ann = lambda k_: v[k_][2]
            lbl = f"FY{y % 100:02d}"
            p["fy_actual"] = {"fy": y, "fy_label": lbl, "eps_normalized": e, "revenue_usd_b": round(ann("rev") / 1000, 3), "diluted_shares_m": sy[2],
                              "normalization_note": f"{lbl} from the Q4 release: income from continuing operations {M(ann('cont'))} less preferred dividends {M(pref[1][2])} over {sy[2]:,.1f}M diluted shares, {US(e)} (net income per share {US(f.row(r'Net income available to common shareholders per common share', 4, t0)[1][2])})",
                              "op_margin": round(ann("pre") / ann("rev") * 100, 2), "op_margin_note": f"{lbl} income from continuing operations before income tax {M(ann('pre'))} / total revenues {M(ann('rev'))} (Q4 release)",
                              "benefit_ratio": round(ann("ben") / (ann("prem") + ann("fees")) * 100, 1), "sales_growth": r1(pct(v["rev"][3], v["rev"][2])),
                              "pfo_growth": r1(pct(sum(v[k_][3] for k_ in ("prem", "fees", "other")), sum(v[k_][2] for k_ in ("prem", "fees", "other")))),
                              "book_value_ps": bv[1][0], "tax_rate": round(ann("tax") / ann("pre"), 4), "tax_note": f"{lbl} income tax {M(ann('tax'))} on pre-tax {M(ann('pre'))}"}
            p["fy_actual"]["pretax_margin"], p["fy_actual"]["pretax_margin_note"] = p["fy_actual"]["op_margin"], p["fy_actual"]["op_margin_note"]
            p["rows"].append(pref[0])
            t = T[year]
            assert (ann("rev"), ann("pre"), ann("cont")) == (t["rev"][y], t["pre"][y], t["cont"][y]), (y, "the release's year against the 10-K")
            assert abs(e - t["eps"][y]) <= 0.011, (y, e, t["eps"][y])
        prints.append(p)

    r7 = F["ME8"].row("Total revenues", 4)[1]
    add(2, 2007, "ME8", "Q3 2007 earnings (late October)", prev=r7[2] - r7[0])
    add(3, 2007, "ME10", "Q4 2007 earnings (early February)")
    add(4, 2007, "ME13", "Q1 2008 earnings (start of May)", year="ME14")
    add(1, 2008, "ME15", "Q2 2008 earnings (end of July)")
    add(2, 2008, "ME16", "Q3 2008 earnings (end of October)")
    add(3, 2008, "ME21", "Q4 2008 earnings (early February)", prev=None,
        note="Reinsurance Group of America, split off in September 2008, is in discontinued operations in both columns; the release prints no second quarter on that basis, so the change on the quarter before has no value")
    add(4, 2008, "ME24", "Q1 2009 earnings (start of May)", year="ME25")
    add(1, 2009, "ME27", "Q2 2009 earnings (end of July)")
    add(2, 2009, "ME29", "Q3 2009 earnings (end of October)")
    add(3, 2009, "ME30", "Q4 2009 earnings (early February)")
    assert (vs[1]["book_value_ps"], vs[3]["book_value_ps"]) == (prints[2]["bvps_now"], prints[6]["bvps_now"])

    # ── guides: a range of net income per share in numbers gives the year's EPS; every other outlook is text ──
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"
    guides = [
        {"published": pub("ME11"), "source": "ME11", "fy": 2007, "eps_lo": None, "eps_hi": None,
         "text": "the investor day release of 2007-12-03 guides operating earnings only (" + Q("ME11", "MetLife projects full year 2007 operating earnings to be between $6.04 and $6.09 per diluted common share") +
                 "), a figure without net investment gains and losses: display only"},
        {"published": pub("ME11"), "source": "ME11", "fy": 2008, "eps_lo": None, "eps_hi": None,
         "text": "the investor day release of 2007-12-03 guides operating earnings only (" + Q("ME11", "MetLife expects to generate between $5.90 and $6.20 per share in operating earnings for the year") +
                 "), a figure without net investment gains and losses: display only"},
        {"published": pub("ME18"), "source": "ME18", "fy": 2008, "eps_lo": None, "eps_hi": None,
         "text": "the 2008 outlook in a filing is on operating earnings only (December 2007, display only); the release of 2008-10-07 gives third quarter ranges, which are no fiscal-year guide (" +
                 Q("ME18", "Income from continuing operations available to common shareholders for the third quarter of 2008 is expected to be between $1,005 and $1,150 million, or $1.38 to $1.58 per diluted common share.") + ")"},
        {"published": pub("ME23"), "source": "ME23", "fy": 2008, "eps_lo": 4.52, "eps_hi": 5.60,
         "text": Q("ME23", "MetLife expects full year 2008 net income to be between $3.3 billion, or $4.52 per share, and $4.1 billion, or $5.60 per share") +
                 " (net income available to common shareholders per diluted share, discontinued operations in, as published; the investor day release of 2008-12-08)"},
        {"published": pub("ME23"), "source": "ME23", "fy": 2009, "eps_lo": None, "eps_hi": None,
         "text": "the investor day release of 2008-12-08 guides 2009 on operating earnings only (" + Q("ME23", "MetLife expects to generate between $3.0 billion, or $3.60 per share, and $3.3 billion, or $4.00 per share, in operating earnings for the year.") +
                 " and " + Q("ME23", "The company’s plan for 2009 includes revenue growth of 4% to 5%") + ", which is premiums, fees and other revenues): display only"},
        {"published": pub("ME31"), "source": "ME31", "fy": 2009, "eps_lo": None, "eps_hi": None, "loss": True,
         "text": "the investor day release of 2009-12-07 guides a 2009 loss (" + Q("ME31", "MetLife expects a full year 2009 net loss between $2.2 billion and $2.3 billion ($2.64 to $2.82 per share).") +
                 "), which has no P/E, and 2010 on operating earnings only (" + Q("ME31", "or $4.00 to $4.40 per share") + "), display only"},
    ]
    F["ME23"].quote("All references in this press release to net income, net income per share, operating earnings and operating earnings per share should be read as net income available to common shareholders, net income available to common shareholders per diluted common share")
    F["ME23"].quote("Premiums, fees and other revenues for the fourth quarter of 2008 are expected to be between $7.9 and $8.5 billion")

    dividends = [
        {"published": pub("ME7"), "annual": 0.59, "source": "ME7", "note": "$0.59 a year, paid once a year (" + Q("ME7", "October 24, 2006 | November 6, 2006 | December 15, 2006 | 0.59 | 450") + ")"},
        {"published": pub("ME9"), "annual": 0.74, "source": "ME9", "note": "$0.74 a year, paid once a year (" + Q("ME9", "its Board of Directors had declared an annual dividend for 2007 of $0.74 per common share.") + ")"},
        {"published": pub("ME21"), "annual": 0.74, "source": "ME21", "note": "$0.74 a year, paid once a year (" + Q("ME21", "our board of directors has declared an annual common stock dividend of $0.74 per share, which is unchanged from the dividend we paid in 2007") + ")"},
        {"published": pub("ME30"), "annual": 0.74, "source": "ME30", "note": "$0.74 a year, paid once a year (" + Q("ME30", "our board of directors has declared an annual common stock dividend of $0.74 per share") + ", the release of 2009-10-29)"},
    ]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(sid, q) for q in qs])}
    capital = [
        C("ME12", "the Board {0}", "has authorized an additional $1 billion common stock repurchase program"),
        C("ME17", "Reinsurance Group of America split off through an exchange offer for MetLife shares: {0}", "Effective with the closing of the exchange offer on September 12, 2008, the results of RGA became discontinued operations and the Company’s reinsurance segment was eliminated."),
        C("ME19", "common stock sold in October 2008: {0}", "it priced the public offering of 75,000,000 shares of common stock at a price of $26.50 per share."),
        C("ME20", "common stock sold in October 2008 at $26.50 a share: {0}", "The total offering of 86.25 million shares produced gross proceeds of approximately $2.3 billion."),
        C("ME26", "MetLife said {0}", "it would not participate in the U.S. Department of the Treasury’s Capital Purchase Program and that it had approximately $5 billion of excess capital at December 31, 2008."),
        C("ME28", "the U.S. Treasury's capital assessment: {0}", "MetLife has adequate capital to sustain a further deterioration in the economy"),
    ]
    facts = {
        "_doc": "MetLife, Inc. (MET), CIK 1099219: dated facts for retro/build_met.py, generated by retro/generators/met/gen_met.py from the filings; every fact carries the date it became public. See retro/README.md, \"MET\".",
        "ticker": "MET", "sources": sources, "history_vintages": vs, "prints": prints, "guides": guides, "dividends": dividends, "events": [],
        "company_names": [], "listings": [], "splits": [], "distributions": [], "capital": capital, "rule_t": rt,
        "operating_earnings": {"quote": F["ME10"].quote("Operating earnings available to common shareholders is defined as GAAP net income, excluding net investment gains and losses, net of income tax"),
                               "source": "ME10", "use": "display only (the CB rule: net investment gains and losses recur)"},
        "price_basis": "Yahoo MET; the builder undoes any factor after AS_OF, so each close is the price as traded on its date",
    }
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(CHECK, open(os.path.join(a.filings, "checklist_met.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(vs)} vintages, {len(prints)} prints, {len(guides)} guides, {len(dividends)} dividends, {len(sources)} sources; {sum(map(len, CHECK.values()))} strings to verify")
    for k_, v in rt.items():
        print(k_, v["values"], v["thresholds"])


if __name__ == "__main__":
    main()
