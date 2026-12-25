#!/usr/bin/env python3
"""
Generate retro/facts/PRU.json (2008-2009) from Prudential Financial, Inc.'s own SEC filings (CIK 1137774).

    python3 -I retro/generators/pru/gen_pru.py --filings <dir> [--out retro/facts/PRU.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 1137774 <dir>
    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2001-04-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A

Every figure is read from its own labelled row (kept in the fact), every rate, margin, ratio change and rule-T value is computed here and
again by the builder, and every quotation and row is asserted in its own filing and written to <dir>/checklist_pru.json for
retro/tools/verbatim.py. No filing accepted after 2009-12-31 is opened.

Rules (retro/README.md, "PRU"; decided before any PRU model was built or scored):
  - the company has two classes of common stock; the priced one, the Common Stock, reflects the Financial Services Businesses. EPS, shares,
    book value and every line of the statement of income are theirs: the "Financial Services Businesses" columns of the supplemental
    combining statements in the 10-Qs and 10-Ks. The Closed Block Business (Class B Stock, not traded) is left out;
  - EPS: diluted income from continuing operations per share of Common Stock, before extraordinary gains and accounting changes, GAAP, each
    year from the latest filing that reports it. 'Adjusted operating income' also leaves out realized investment gains and losses, which
    recur, so it and every guide on it are display only (the CB rule);
  - the results releases print the statement on that adjusted basis only, so a quarter counts from its 10-Q or 10-K (the AIG rule);
  - FY2001 has earnings per share for the fourteen days after the demutualization only, so the history and the P/E window start with FY2002;
    FY2008 is a loss and out;
  - a fourth quarter is the 10-K's year less the third quarter 10-Q's nine months, in both columns;
  - rule T over 2002-2006, the years with both columns of the combining statements, each change from the latest filing published by
    2008-01-04 that reports both years.
"""
import argparse
import glob
import json
import math
import os
import re

URL = "https://www.sec.gov/Archives/edgar/data/1137774/{nodash}/{acc}.txt"
CHECK = {}          # file -> the strings verbatim.py must find in it
norm = lambda x: re.sub(r"\s+", " ", x)
AFTER = "accepted {} ET, after the close: the next trading day"
BEFORE = "accepted {} ET, before the open"
DURING = "accepted {} ET, during market hours: public before that day's close"
REL = "Prudential Financial {} results release (8-K, exhibit 99.0)"
TENQ = "Prudential Financial {} 10-Q"
STMT = "the {} print: the statement of the Financial Services Businesses"
EPSB = "{} earnings and book value per share of Common Stock"

# id: (accession, folder, main-document glob, published, filed, title, what it supports)
SRC = {
    "PR1": ("0000950130-03-002060", "tenk", "10-K__*", "2003-03-14", DURING.format("2003-03-14 15:49"), "Prudential Financial FY2002 10-K", "rule T: 2001-2002"),
    "PR2": ("0001193125-04-038160", "tenk", "10-K__*", "2004-03-10", DURING.format("2004-03-10 15:30"), "Prudential Financial FY2003 10-K", "2002 revenue; rule T: 2002-2003"),
    "PR3": ("0001193125-06-032776", "tenk", "10-K_A__*", "2006-02-16", AFTER.format("2006-02-15 17:27"), "Prudential Financial FY2004 10-K/A", "2003 revenue, the 2002 diluted share count; rule T: 2003-2004"),
    "PR4": ("0001193125-06-041378", "tenk", "10-K__*", "2006-03-01", AFTER.format("2006-02-28 16:46"), "Prudential Financial FY2005 10-K", "2004 revenue, the 2003 diluted share count; rule T: 2004-2005"),
    "PR5": ("0001193125-07-168116", "eightk", "EX-99.0__*", "2007-08-02", AFTER.format("2007-08-01 16:26"), REL.format("Q2 2007"), EPSB.format("Q2 2007")),
    "PR6": ("0001193125-07-169496", "tenq", "10-Q__*", "2007-08-03", AFTER.format("2007-08-02 16:33"), TENQ.format("Q2 2007"), STMT.format("Q2 2007")),
    "PR7": ("0001193125-07-213375", "eightk", "EX-99.2__*", "2007-10-05", AFTER.format("2007-10-04 16:16"), "Prudential Financial 8-K of 2007-10-04 (Item 8.01, exhibits 99.1, 99.2 and 99.4: the FY2006 10-K updated)", "2002-2006 EPS, 2005-2006 revenue, the 2004-2006 diluted share counts, the business; rule T: 2005-2006"),
    "PR8": ("0001193125-07-231126", "eightk", "EX-99.0__*", "2007-11-01", AFTER.format("2007-10-31 16:23"), REL.format("Q3 2007"), EPSB.format("Q3 2007") + "; the 2007 outlook (display only)"),
    "PR9": ("0001193125-07-232611", "tenq", "10-Q__*", "2007-11-02", AFTER.format("2007-11-01 16:55"), TENQ.format("Q3 2007"), STMT.format("Q3 2007")),
    "PR10": ("0001193125-07-245197", "eightk", "EX-99.0__*", "2007-11-14", AFTER.format("2007-11-13 16:07"), "Prudential Financial release of 2007-11-13 (8-K, exhibit 99.0)", "the 2007 annual dividend; the 2008 repurchase authorization"),
    "PR11": ("0001193125-07-258532", "eightk", "EX-99.1__*", "2007-12-04", DURING.format("2007-12-04 11:56"), "Prudential Financial investor day release of 2007-12-04 (8-K, exhibit 99.1)", "the 2007 and 2008 outlook (display only)"),
    "PR12": ("0001193125-07-263928", "eightk", "8-K__*", "2007-12-13", AFTER.format("2007-12-12 16:24"), "Prudential Financial 8-K of 2007-12-12 (Item 8.01)", "the convertible senior notes"),
    "PR13": ("0001193125-08-021690", "eightk", "EX-99.0__*", "2008-02-07", AFTER.format("2008-02-06 16:14"), REL.format("Q4 2007"), EPSB.format("Q4 2007") + "; the 2008 outlook (display only)"),
    "PR14": ("0001193125-08-040213", "tenk", "10-K__*", "2008-02-28", AFTER.format("2008-02-27 17:08"), "Prudential Financial FY2007 10-K", "2003-2007 EPS, 2006-2007 revenue, the 2005-2007 diluted share counts, the business; the Q4 2007 print"),
    "PR15": ("0001193125-08-097219", "eightk", "EX-99.0__*", "2008-05-01", AFTER.format("2008-04-30 16:11"), REL.format("Q1 2008"), EPSB.format("Q1 2008") + "; the 2008 outlook (display only)"),
    "PR16": ("0001193125-08-099249", "tenq", "10-Q__*", "2008-05-02", AFTER.format("2008-05-01 16:35"), TENQ.format("Q1 2008"), STMT.format("Q1 2008")),
    "PR17": ("0001193125-08-161379", "eightk", "EX-99.0__*", "2008-07-31", AFTER.format("2008-07-30 16:16"), REL.format("Q2 2008"), EPSB.format("Q2 2008") + "; the 2008 outlook (display only)"),
    "PR18": ("0001193125-08-162674", "tenq", "10-Q__*", "2008-08-01", AFTER.format("2008-07-31 16:40"), TENQ.format("Q2 2008"), STMT.format("Q2 2008")),
    "PR19": ("0001193125-08-208573", "eightk", "EX-99.0__*", "2008-10-10", AFTER.format("2008-10-09 16:54"), "Prudential Financial release of 2008-10-09 on expected third quarter results (8-K, exhibit 99.0)", "the expected Q3 2008 range (display only); share repurchases suspended"),
    "PR20": ("0001193125-08-219045", "eightk", "EX-99.0__*", "2008-10-30", AFTER.format("2008-10-29 16:18"), REL.format("Q3 2008"), EPSB.format("Q3 2008") + "; the 2008 outlook withdrawn"),
    "PR21": ("0001193125-08-220428", "tenq", "10-Q__*", "2008-10-31", AFTER.format("2008-10-30 17:13"), TENQ.format("Q3 2008"), STMT.format("Q3 2008")),
    "PR22": ("0001193125-08-232872", "eightk", "EX-99.0__*", "2008-11-12", BEFORE.format("2008-11-12 06:36"), "Prudential Financial release of 2008-11-11 (8-K, exhibit 99.0)", "the 2008 annual dividend"),
    "PR23": ("0001193125-08-247581", "eightk", "8-K__*", "2008-12-04", BEFORE.format("2008-12-04 07:42"), "Prudential Financial 8-K of 2008-12-04 (Item 8.01)", "the Capital Purchase Program application"),
    "PR24": ("0001193125-08-247723", "eightk", "EX-99.1__*", "2008-12-04", DURING.format("2008-12-04 12:14"), "Prudential Financial investor day release of 2008-12-04 (8-K, exhibit 99.1)", "the 2008 and 2009 outlook (display only)"),
    "PR25": ("0001193125-09-018858", "eightk", "EX-99.0__*", "2009-02-05", AFTER.format("2009-02-04 16:39"), REL.format("Q4 2008"), EPSB.format("Q4 2008") + "; the 2009 outlook (display only)"),
    "PR26": ("0001193125-09-039316", "tenk", "10-K__*", "2009-02-27", AFTER.format("2009-02-26 18:19"), "Prudential Financial FY2008 10-K", "2004-2008 EPS, 2007-2008 revenue, the 2006-2008 diluted share counts, the business; the Q4 2008 print"),
    "PR27": ("0001193125-09-101655", "eightk", "EX-99.0__*", "2009-05-07", AFTER.format("2009-05-06 16:55"), REL.format("Q1 2009"), EPSB.format("Q1 2009") + "; the 2009 outlook (display only)"),
    "PR28": ("0001193125-09-105388", "tenq", "10-Q__*", "2009-05-11", AFTER.format("2009-05-08 16:14"), TENQ.format("Q1 2009"), STMT.format("Q1 2009")),
    "PR29": ("0001193125-09-121931", "eightk", "EX-99.2__*", "2009-06-01", BEFORE.format("2009-06-01 06:14"), "Prudential Financial statement of 2009-06-01 (8-K, exhibit 99.2)", "the Capital Purchase Program declined"),
    "PR30": ("0001193125-09-123940", "eightk", "8-K__*", "2009-06-03", DURING.format("2009-06-03 10:56"), "Prudential Financial 8-K of 2009-06-02 (Item 8.01)", "the common stock offering priced"),
    "PR31": ("0001193125-09-127046", "eightk", "8-K__*", "2009-06-09", AFTER.format("2009-06-08 16:39"), "Prudential Financial 8-K of 2009-06-08 (Item 8.01)", "the common stock offering completed"),
    "PR32": ("0001193125-09-132550", "eightk", "8-K__*", "2009-06-18", AFTER.format("2009-06-17 17:08"), "Prudential Financial 8-K of 2009-06-17 (Item 8.01)", "the put of the brokerage joint venture interest"),
    "PR33": ("0001193125-09-165414", "eightk", "EX-99.0__*", "2009-08-06", AFTER.format("2009-08-05 16:15"), REL.format("Q2 2009"), EPSB.format("Q2 2009") + "; the 2009 outlook (display only)"),
    "PR34": ("0001193125-09-169081", "tenq", "10-Q__*", "2009-08-10", AFTER.format("2009-08-07 16:10"), TENQ.format("Q2 2009"), STMT.format("Q2 2009")),
    "PR35": ("0001193125-09-223795", "eightk", "EX-99.0__*", "2009-11-05", AFTER.format("2009-11-04 16:22"), REL.format("Q3 2009"), EPSB.format("Q3 2009") + "; the 2009 outlook (display only)"),
    "PR36": ("0001193125-09-227557", "tenq", "10-Q__*", "2009-11-09", AFTER.format("2009-11-06 16:18"), TENQ.format("Q3 2009"), STMT.format("Q3 2009")),
    "PR37": ("0001193125-09-250500", "eightk", "8-K__*", "2009-12-10", DURING.format("2009-12-10 12:11"), "Prudential Financial 8-K of 2009-12-10 (Item 7.01)", "the 2009 and 2010 outlook (display only)"),
    "PR38": ("0001193125-09-253433", "eightk", "8-K__*", "2009-12-16", AFTER.format("2009-12-15 20:06"), "Prudential Financial 8-K of 2009-12-15 (Item 8.01)", "the price agreed for the brokerage joint venture interest"),
    "PR39": ("0001193125-09-262281", "eightk", "8-K__*", "2009-12-31", DURING.format("2009-12-31 10:22"), "Prudential Financial 8-K of 2009-12-31 (Item 8.01)", "the sale of the brokerage joint venture interest completed"),
}
# the recast 8-K has its business text and its financial statements in exhibits of their own
EXTRA = {"PR7b": ("PR7", "EX-99.1__*"), "PR7f": ("PR7", "EX-99.4__*")}


def num(c):
    """A cell's number: '(1,234.5)' -> -1234.5; a dash -> 0; a percent or a label -> None."""
    c = c.replace("$", "").strip()
    if c == "—":
        return 0.0
    m = re.fullmatch(r"(\()?\s*([\d,]*\.?\d+)\s*(\))?", c)
    if not m:
        return None
    v = float(m.group(2).replace(",", ""))
    return -v if m.group(1) else v


class Filing:
    """A filing's document as its converted rows."""

    def __init__(self, root, sid, pat=None):
        acc, sub, p = SRC[sid][:3]
        fs = sorted(glob.glob(os.path.join(root, sub, acc, (pat or p) + ".rows.txt")))
        assert len(fs) == 1, (sid, fs)
        self.sid, self.file = sid, fs[0]
        self.lines = open(fs[0], encoding="utf-8", errors="replace").read().split("\n")
        self.flat = norm(" ".join(self.lines))

    def quote(self, s):
        assert norm(s) in self.flat, (self.sid, "not in its filing", s[:140])
        if s not in CHECK.setdefault(self.file, []):
            CHECK[self.file].append(s)
        return s

    def row(self, label, n, start=0, end=None):
        """The first converted row in [start, end) whose label matches, with at least n numbers: (row, the first n)."""
        for ln in self.lines[start:end]:
            if re.match(label + r"[^|]*\|", ln):
                v = [x for x in (num(c) for c in ln.split("|")[1:]) if x is not None]
                if len(v) >= n:
                    return self.quote(ln), v[:n]
        raise AssertionError((self.sid, "row not found", label))


LINES = (("prem", "Premiums"), ("fees", "Policy charges and fee income"), ("nii", "Net investment income"),
         ("gains", r"(Total realized|Realized) investment (gains|losses)(?!.*:)"), ("other", "(Asset management fees|Commissions) and other income"), ("rev", "Total revenues"),
         ("ben", "Policyholders’ benefits"), ("exp", "Total benefits and expenses"), ("pre", r"INCOME (\(LOSS\) )?FROM CONTINUING OPERATIONS BEFORE INCOME TAXES"),
         ("tax", "(Total income tax|Income tax)"))


def combining(f, title, years):
    """The supplemental combining statement of operations with this period line: {line: [Financial Services Businesses now, a year before]}, the
    rows, and the consolidated revenues. Columns: Financial Services Businesses, Closed Block Business, Consolidated, for each period."""
    i = next(k for k, x in enumerate(f.lines) if re.match("(For the )?" + re.escape(title), x, re.I) and re.match(r"(Unaudited Interim )?Supplemental Combining Statements of Operations", f.lines[k - 1]))
    head = " ".join(f.lines[i + 1:i + 5])
    assert re.search(rf"\b{years[0]} \| {years[1]}\b", head) and re.search(r"Financial ?Services ?Businesses \| Closed ?Block ?Business \| Consolidated", head), (f.sid, title, head)
    f.quote(f.lines[i])
    v, rows, cons, cb = {}, [f.lines[i]], None, None
    for k, lab in LINES:
        r, x = f.row(lab, 6, i, i + 40)
        for a in (0, 3):
            assert abs(x[a] + x[a + 1] - x[a + 2]) <= 1, (f.sid, title, k, "the two businesses do not add up")
        v[k] = [x[0], x[3]]
        rows.append(r)
        if k == "rev":
            cons, cb = [x[2], x[5]], [x[1], x[4]]
    for a in (0, 1):
        assert abs(sum(v[k][a] for k in ("prem", "fees", "nii", "gains", "other")) - v["rev"][a]) <= 1, (f.sid, title, "revenue components")
        assert abs(v["rev"][a] - v["exp"][a] - v["pre"][a]) <= 1, (f.sid, title, "revenues less expenses")
    return {"v": v, "rows": rows, "cons": cons, "cb": cb}


pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x, 1) + 0.0
M = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
US = lambda x: f"${x:,.2f}" if x >= 0 else f"$({-x:,.2f})"


def derived(r):
    """A print's growth rates, ratios and margins from its raw published figures ($ millions). A ratio needs a positive base."""
    g = lambda a, b: r1(pct(a, b)) if a is not None and a > 0 else None
    m, m0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    pf, pf0 = r["premiums_m"] + r["fees_m"], r["premiums_prior_m"] + r["fees_prior_m"]
    b, b0 = r["benefits_m"] / pf * 100, r["benefits_prior_m"] / pf0 * 100
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=g(r["revenue_prior_m"], r["revenue_m"]),
                seq_pct=g(r["revenue_prev_q_m"], r["revenue_m"]), pf_pct=g(pf0, pf), prem_pct=g(r["premiums_prior_m"], r["premiums_m"]),
                ben=round(b + 0.0, 2), ben_bp=r1((b - b0) * 100), nii_pct=g(r["nii_prior_m"], r["nii_m"]),
                bvps_pct=g(r["bvps_prior"], r["bvps"]), pretax_margin=round(m + 0.0, 2), pretax_margin_bp=r1((m - m0) * 100))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "PRU.json"))
    a = ap.parse_args()
    F = {sid: Filing(a.filings, sid) for sid in SRC}
    F.update({k: Filing(a.filings, sid, pat) for k, (sid, pat) in EXTRA.items()})
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5], "url": URL.format(nodash=s[0].replace("-", ""), acc=s[0]),
                     "supports": s[6]} for sid, s in SRC.items()}

    # ── the annual combining statements: Y[sid] = the Financial Services Businesses in the year and the year before ──
    ANN = {"PR1": ("PR1", 2002), "PR2": ("PR2", 2003), "PR3": ("PR3", 2004), "PR4": ("PR4", 2005), "PR7": ("PR7f", 2006), "PR14": ("PR14", 2007), "PR26": ("PR26", 2008)}
    Y = {sid: {**combining(F[f], f"Years Ended December 31, {y} and {y - 1}", (y, y - 1)), "fy": y} for sid, (f, y) in ANN.items()}
    val = lambda sid, k, y: Y[sid]["v"][k][Y[sid]["fy"] - y]

    # ── EPS of the Common Stock: the selected data, five years each ──
    EPS = {}
    for sid, y in {"PR7": 2006, "PR14": 2007, "PR26": 2008}.items():
        f = F[sid]
        i = next(k for k, x in enumerate(f.lines) if x.startswith("Income Statement Data"))
        assert any(x.startswith(f"{y} | {y - 1} | {y - 2} | {y - 3} | {y - 4}") for x in f.lines[i - 4:i]), (sid, "years of the table")
        row, v = f.row(r"Diluted income (\(loss\) )?from continuing operations before extraordinary gain on acquisition and cumulative effect of accounting change per share—Common Stock", 5, i)
        EPS[sid] = {"v": dict(zip(range(y, y - 5, -1), v)), "row": row}

    # ── diluted shares, each year from the latest filing that reports it (the note on earnings per share) ──
    SH = {}
    for f, sid, y in (("PR3", "PR3", 2004), ("PR4", "PR4", 2005), ("PR7f", "PR7", 2006), ("PR14", "PR14", 2007), ("PR26", "PR26", 2008)):
        g = F[f]
        i = next(k for k, x in enumerate(g.lines) if re.match(r"Diluted earnings per share(\(1\))?$", x.strip()))
        row, v = g.row("Income (\\(loss\\) )?from continuing operations", 9, i, i + 4)
        assert sid not in EPS or [v[2], v[5], v[8]] == [EPS[sid]["v"][y - k] for k in range(3)], (sid, "the note's EPS against the selected data")
        for k in range(3):
            SH.setdefault(y - k, []).append((v[1 + 3 * k], sid, row))

    # ── rule T: 2002-2006, each change from the latest filing published by 2008-01-04 that reports both years ──
    BY = {2002: "PR1", 2003: "PR2", 2004: "PR3", 2005: "PR4", 2006: "PR7"}
    BS = {}
    for y, sid in BY.items():              # attributed equity of the Financial Services Businesses over the Common Stock outstanding
        f = F[ANN[sid][0]]
        i = next(k for k, x in enumerate(f.lines) if x.startswith("Supplemental Combining Statements of Financial Position") and any(re.match(rf"{y} \| {y - 1}\b", z) for z in f.lines[k + 1:k + 4]))
        er, e = f.row("Total attributed equity", 6, i, i + 60)
        ir = f.quote(next(x for x in f.lines if x.startswith("Common Stock ($.01 par value")))
        tr = f.quote(next(x for x in f.lines if re.match("Common stock held in treasury, at cost", x, re.I)))
        big = lambda s: [int(x.replace(",", "")) / 1e6 for x in re.findall(r"\d{2,3},\d{3},\d{3}(?!,)", s.split("authorized;")[-1])]
        iss, tre = big(ir), big(tr)
        tre = tre if len(tre) == 2 else tre + [0.0]        # none held at the end of 2001
        assert len(iss) == 2, (sid, ir)
        n1, n0 = iss[0] - tre[0], iss[1] - tre[1]
        BS[y] = {"source": sid, "equity_m": [e[3], e[0]], "shares_m": [round(n0, 6), round(n1, 6)], "rows": [er, ir, tr]}
        BS[y]["bvps"] = [round(q / n, 4) for q, n in zip(BS[y]["equity_m"], BS[y]["shares_m"])]
    rt = {k: {"raw": {}, "values": {}, "sources": {}} for k in ("pf", "ben", "nii", "bvps", "pretax_margin")}
    for y, sid in BY.items():
        two = lambda *k: [round(sum(val(sid, x, yy) for x in k), 3) for yy in (y - 1, y)]
        raw = {"pf": {"pf_m": two("prem", "fees")}, "nii": {"nii_m": two("nii")}, "ben": {"ben_m": two("ben"), "pf_m": two("prem", "fees")},
               "pretax_margin": {"pre_m": two("pre"), "rev_m": two("rev")}, "bvps": {"bvps": BS[y]["bvps"]}}
        f_ = {"pf": lambda r: round(pct(*r["pf_m"]) + 0.0, 2), "nii": lambda r: round(pct(*r["nii_m"]) + 0.0, 2), "bvps": lambda r: round(pct(*r["bvps"]) + 0.0, 2),
              "ben": lambda r: round((r["ben_m"][1] / r["pf_m"][1] - r["ben_m"][0] / r["pf_m"][0]) * 10000 + 0.0, 1),
              "pretax_margin": lambda r: round((r["pre_m"][1] / r["rev_m"][1] - r["pre_m"][0] / r["rev_m"][0]) * 10000 + 0.0, 1)}
        for k, r in raw.items():
            rt[k]["raw"][str(y)], rt[k]["values"][str(y)], rt[k]["sources"][str(y)] = r, f_[k](r), sid
    for k, (unit, lower) in {"pf": (1, False), "ben": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}.items():
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        rt[k].update(unit=unit, lower_is_better=lower, thresholds={"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)})
    rt["pf"]["note"] = "premiums plus policy charges and fee income of the Financial Services Businesses; the line of asset management fees and other income is left out, because it holds the marks on trading account assets"
    rt["ben"]["note"] = "policyholders' benefits over premiums plus policy charges and fee income, change in basis points"
    rt["bvps"]["note"] = "attributed equity of the Financial Services Businesses over the Common Stock outstanding (issued less treasury), both years from the year's own filing"
    rt["bvps"]["balance_sheets"] = {str(y): b for y, b in BS.items()}

    # ── the years left out ──
    e01 = F["PR1"].row("Basic and diluted income from continuing operations per share—Common Stock", 2)
    assert e01[1] == [1.36, 0.07]
    F["PR1"].quote("On December 18, 2001, Prudential Insurance converted from a mutual life insurance company owned by its policyholders to a stock life insurance company")
    ex01 = "earnings per share only from December 18, 2001, the date of demutualization ($0.07 for the rest of that year): a part-year"
    ex08 = f"a loss, $({-EPS['PR26']['v'][2008]:.2f}) a share from continuing operations (FY2008 10-K)"
    assert EPS["PR26"]["v"][2008] == -2.49

    FILED = {"PR7": "8-K of 2007-10-04", "PR14": "FY2007 10-K", "PR26": "FY2008 10-K"}
    ORDER = list(ANN)

    def vintage(sid, y, extra):
        """FY2002 (the first usable year) to y: each year from the latest filing published by the vintage that reports it."""
        years, seen = range(2002, y + 1), ORDER[:ORDER.index(sid) + 1]
        es = {yy: next(s for s in reversed(seen) if s in EPS and yy in EPS[s]["v"]) for yy in years}
        rs = {yy: next(s for s in reversed(seen) if yy in (Y[s]["fy"], Y[s]["fy"] - 1)) for yy in years}
        shares = {yy: [x for x in SH[yy] if pub(x[1]) <= pub(sid)][-1] for yy in years}
        t, lbl, doc = Y[sid]["v"], f"FY{y % 100:02d}", FILED[sid]
        eps = {str(yy): EPS[s]["v"][yy] for yy, s in es.items()}
        out = {k: ex08 for k, x in eps.items() if x <= 0}
        assert list(out) in ([], ["2008"])
        pf = [t["prem"][k] + t["fees"][k] for k in (0, 1)]
        note = f"{lbl} income (loss) from continuing operations before income taxes and equity in earnings of operating joint ventures {M(t['pre'][0])} / total revenues {M(t['rev'][0])}, Financial Services Businesses ({doc})"
        v = {"published": pub(sid), "sources": [sid], "company": "Prudential Financial, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": {k: x for k, x in eps.items() if k not in out}, "eps_sources": {str(yy): s for yy, s in es.items()},
             "eps_excluded": out, "eps_first_excluded": {"2001": ex01},
             "revenue_usd_b": {str(yy): round(val(s, "rev", yy) / 1000, 3) for yy, s in rs.items()}, "revenue_sources": {str(yy): s for yy, s in rs.items()},
             "diluted_shares_m": {str(yy): x[0] for yy, x in shares.items()}, "shares_sources": {str(yy): x[1] for yy, x in shares.items()},
             "shares_rows": {str(yy): x[2] for yy, x in shares.items()}, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][0] / t["rev"][0] * 100, 2), "prev_fy_op_margin_note": note,
             "prev_fy_pretax_margin": round(t["pre"][0] / t["rev"][0] * 100, 2), "prev_fy_pretax_margin_note": note,
             "prev_fy_benefit_ratio": round(t["ben"][0] / pf[0] * 100, 1), "prev_fy_sales_growth": r1(pct(t["rev"][1], t["rev"][0])), "prev_fy_pf_growth": r1(pct(pf[1], pf[0])),
             "tax_rate": round(t["tax"][0] / t["pre"][0], 4), "tax_note": f"{lbl} income tax {M(t['tax'][0])} on pre-tax {M(t['pre'][0])} ({doc})",
             "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": [EPS[sid]["row"]] + Y[sid]["rows"]}
        v["groups"] = [[n, round(t[k][0] / 1000, 3), r1(pct(t[k][1], t[k][0])) if min(t[k]) > 0 else None] for k, n in
                       (("prem", "Premiums"), ("fees", "Policy charges and fees"), ("nii", "Net investment income"), ("other", "Asset mgmt fees and other"), ("gains", "Realized investment gains"))]
        assert abs(sum(g[1] for g in v["groups"]) - t["rev"][0] / 1000) < 0.002
        v.update(groups_basis=f"{lbl} total revenues by line ({lbl} growth)", **extra)
        return v

    # ── the filings' words on the business ──
    BL = "life insurance, annuities, retirement services, asset management and international insurance"
    lead = "Prudential Financial, Inc., a financial services leader with approximately ${} billion of assets under management as of December 31, {}, has operations in the United States, Asia, Europe and Latin America."
    comp = "In each of our businesses we face intense competition"
    why = {}
    for sid, f, aum, y, doc in (("PR7", "PR7b", 616, 2006, "8-K of 2007-10-04"), ("PR14", "PR14", 648, 2007, "FY2007 10-K"), ("PR26", "PR26", 558, 2008, "FY2008 10-K")):
        q = F[f].quote(lead.format(aum, y))
        F[f].quote(comp)
        for g in {f, sid}:
            assert not re.search("cyclical", F[g].flat, re.I), (g, "the filing calls something cyclical: read it")
        why[sid] = f"'{q}' ({doc}); '{comp}' (Item 1); the filing calls neither the company nor its business cyclical, so DURABLE (label only)"
    recur = F["PR8"].quote("A significant element of realized investment gains and losses are impairments and credit-related and interest rate-related gains and losses.")
    base = ("diluted income from continuing operations per share of Common Stock, before extraordinary gains and accounting changes, GAAP; the Common Stock reflects the Financial Services "
            f"Businesses. The company's 'adjusted operating income' also leaves out realized investment gains and losses ('{recur}'), which recur, so it is not used")
    F["PR7b"].quote("The Common Stock, which is publicly traded (NYSE:PRU), reflects the performance of the Financial Services Businesses")
    bv = lambda q, y: next(p["bvps_now"] for p in prints if (p["q"], p["fy"]) == (q, y))

    # ── the prints: the statement from the 10-Q or 10-K, per-share figures from the results release before it ──
    prints, releases = [], []
    WORDS = {1: ("Three Months Ended March 31, {} and {}", None), 2: ("Three Months Ended June 30, {} and {}", "Six Months Ended June 30, {} and {}"),
             3: ("Three Months Ended September 30, {} and {}", "Nine Months Ended September 30, {} and {}")}
    KEYS = ("prem", "fees", "nii", "gains", "other", "rev", "ben", "pre")
    NINE = {}

    def add(q, y, rel, doc, next_print, note=""):
        g = F[doc]
        if q < 4:
            c = combining(g, WORDS[q][0].format(y, y - 1), (y, y - 1))
            v, rows, how = c["v"], c["rows"], "the 10-Q's combining statement"
            if q == 3:
                NINE[y] = combining(g, WORDS[3][1].format(y, y - 1), (y, y - 1))
        else:                                              # the year less the nine months, both columns; the consolidated quarter is the check
            n, t = NINE[y], Y[doc]
            v = {k: [t["v"][k][i] - n["v"][k][i] for i in (0, 1)] for k in KEYS}
            rows, how = t["rows"] + n["rows"], "the 10-K's year less the third quarter 10-Q's nine months"
            i = next(k for k, x in enumerate(g.lines) if x.startswith("March 31 | June 30 | September 30 | December 31") or x.startswith("First Quarter | Second"))
            for col, yy in ((0, y), (1, y - 1)):
                j = next(k for k in range(i, i + 30) if g.lines[k].strip() == str(yy))
                qr = g.row("Total revenues", 4, j)
                assert abs(t["cons"][col] - n["cons"][col] - qr[1][3]) <= 1, (y, yy, "the fourth quarter against the 10-K's quarterly table")
                rows.append(qr[0])
        f = F[rel]
        i = next(k for k, x in enumerate(f.lines) if x.startswith("Earnings per share of Common Stock (diluted)"))
        new = y == 2009
        eps = f.row(r"Income (\(loss\) )?from continuing operations \(after-tax\) of Financial Services Businesses" + (" attributable to Prudential Financial, Inc" if new else r"(?! before| attrib)"), 4 if q == 4 else 2, i)
        ni = f.row(r"Net income (\(loss\) )?of Financial Services Businesses" + (" attributable to Prudential Financial, Inc" if new else ""), 2, i)
        op = f.row(r"Financial Services Businesses after-tax adjusted operating income", 2, i)
        sh = f.row(r"Weighted average number of outstanding Common shares \(diluted", 2, i)
        k = next(k for k in range(i, len(f.lines)) if f.lines[k].startswith("Total attributed equity"))
        eq, bv1 = f.row("Total attributed equity", 2, k), f.row(r"Per share of Common Stock ?[-—] ?diluted", 2, k)
        ex = next(k for k in range(i, len(f.lines)) if f.lines[k].startswith("Attributed equity excluding"))
        bx = f.row(r"Per share of Common Stock ?[-—] ?diluted", 2, ex)
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": prints[-1]["raw"]["revenue_m"] if prints else combining(g, WORDS[2][1].format(y, y - 1), (y, y - 1))["v"]["rev"][0] - v["rev"][0],
               "premiums_m": v["prem"][0], "premiums_prior_m": v["prem"][1], "fees_m": v["fees"][0], "fees_prior_m": v["fees"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1],
               "other_m": v["other"][0], "other_prior_m": v["other"][1], "benefits_m": v["ben"][0], "benefits_prior_m": v["ben"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "bvps": bv1[1][0], "bvps_prior": bv1[1][1]}
        d = derived(raw)
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(doc), "source": doc, "extra_sources": [rel], "release": pub(doc), "release_time": SRC[doc][4], "raw": raw, **d,
             "bvps_now": raw["bvps"], "eps_q": eps[1][0], "eps_q_prior": eps[1][1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": sh[1][0],
             "next_print": next_print,
             "sales_note": f"total revenues of the Financial Services Businesses {M(raw['revenue_m'])} vs {M(raw['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%; {how}), realized investment gains (losses) of {M(v['gains'][0])} vs {M(v['gains'][1])} in",
             "pf_note": f"premiums and policy charges {M(raw['premiums_m'] + raw['fees_m'])} ({d['pf_pct']:+.1f}%), premiums alone {M(raw['premiums_m'])} ({d['prem_pct']:+.1f}%); net investment income {M(raw['nii_m'])} ({d['nii_pct']:+.1f}%); "
                        f"asset management fees and other income {M(raw['other_m'])} vs {M(raw['other_prior_m'])}; policyholders' benefits {M(raw['benefits_m'])}, {d['ben']:.1f}% of premiums and policy charges",
             "eps_note": f"quarter income (loss) from continuing operations per diluted share of Common Stock {US(eps[1][0])} vs {US(eps[1][1])}, net income (loss) {US(ni[1][0])} vs {US(ni[1][1])}; on the company's adjusted operating basis {US(op[1][0])} vs {US(op[1][1])}; "
                         f"pre-tax income (loss) from continuing operations {M(raw['pretax_m'])} vs {M(raw['pretax_prior_m'])}",
             "shares_note": f"{sh[1][0]:,.1f}M average diluted shares in the quarter; attributed equity per diluted share {US(bv1[1][0])} vs {US(bv1[1][1])} a year earlier ({US(bx[1][0])} vs {US(bx[1][1])} without unrealized gains and losses)",
             "rows": list(dict.fromkeys(rows)) + [eps[0], ni[0], op[0], sh[0], eq[0], bv1[0], bx[0]]}
        if note:
            p["note"] = note
        prints.append(p)
        year = f" and {US(eps[1][2])} for {y}" if q == 4 and len(eps[1]) > 2 else ""
        what = "10-K" if q == 4 else "10-Q"
        releases.append({"published": pub(rel), "source": rel, "quarter": p["quarter"], "tag": f"({p['quarter']} release public, its {what} not yet)",
                         "text": f"the release of {SRC[rel][4].split()[1]} gives {p['quarter']} at {US(eps[1][0])} a share from continuing operations{year}; it prints revenues on the adjusted basis only, so the "
                                 f"quarter{' and the year' if q == 4 else ''} count{'' if q == 4 else 's'} from the {what}",
                         "next": f"the {what} for {p['quarter']}, whose results release is public"})

    add(2, 2007, "PR5", "PR6", "Q3 2007 earnings (end of October)")
    add(3, 2007, "PR8", "PR9", "Q4 2007 earnings (early February)")
    add(4, 2007, "PR13", "PR14", "Q1 2008 earnings (end of April)")
    add(1, 2008, "PR15", "PR16", "Q2 2008 earnings (end of July)")
    add(2, 2008, "PR17", "PR18", "Q3 2008 earnings (end of October)")
    add(3, 2008, "PR20", "PR21", "Q4 2008 earnings (early February)")
    add(4, 2008, "PR25", "PR26", "Q1 2009 earnings (early May)")
    add(1, 2009, "PR27", "PR28", "Q2 2009 earnings (early August)")
    add(2, 2009, "PR33", "PR34", "Q3 2009 earnings (early November)")
    add(3, 2009, "PR35", "PR36", "Q4 2009 earnings (early February)")

    from_ = lambda sid, rest: f"; {rest} from the {FILED[sid]}"
    rel06 = F["PR13"].row(r"Per share of Common Stock ?[-—] ?diluted", 2)     # the end of 2006, printed beside the end of 2007
    assert rel06[1] == [48.73, 45.18]
    b06 = round(BS[2006]["bvps"][1], 2)      # the release of February 2008 is later than this vintage: its balance sheet gives the figure
    vs = [vintage("PR7", 2006, {"business_line": BL, "kind": "DURABLE", "why": why["PR7"], "normalization": base + from_("PR7", "2002-2006"), "book_value_ps": b06}),
          vintage("PR14", 2007, {"business_line": BL, "kind": "DURABLE", "why": why["PR14"], "normalization": base + from_("PR14", "2003-2007") + ", 2002 from the 8-K of 2007-10-04", "book_value_ps": bv(4, 2007)}),
          vintage("PR26", 2008, {"business_line": BL, "kind": "DURABLE", "why": why["PR26"], "normalization": base + from_("PR26", "2004-2008") + ", 2003 from the FY2007 10-K, 2002 from the 8-K of 2007-10-04", "book_value_ps": bv(4, 2008)})]

    # ── guides: every one is on after-tax adjusted operating income, so all are text ──
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"
    AOI = "based on after-tax adjusted operating income of the Financial Services Businesses"
    G = lambda sid, fy, text: {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": None, "eps_hi": None, "text": text}
    only = "a figure without realized investment gains and losses: display only"
    F["PR8"].quote("we cannot provide a measure of our Common Stock earnings per share expectation based on income from continuing operations of the Financial Services Businesses, which is the GAAP measure most comparable to adjusted operating income")
    believe = "Prudential Financial will achieve Common Stock earnings per share for {} in the range of {} " + AOI
    std = lambda sid, fy, rng: G(sid, fy, f"the release of {SRC[sid][4].split()[1]} guides adjusted operating income only ({Q(sid, believe.format(fy, rng))}), {only}")
    guides = [
        std("PR8", 2007, "$7.45 to $7.60"),
        G("PR11", 2007, "the investor day release of 2007-12-04 guides adjusted operating income only (" + Q("PR11", "Prudential Financial expects that it will achieve Common Stock earnings per share in the range of $7.45 to $7.60 for the year 2007, " + AOI) + f"), {only}"),
        G("PR11", 2008, "the investor day release of 2007-12-04 guides adjusted operating income only (" + Q("PR11", "Prudential Financial would achieve Common Stock earnings per share in the range of $8.00 to $8.20 for 2008, " + AOI) + f"), {only}"),
        std("PR13", 2008, "$7.50 to $7.80"),
        std("PR15", 2008, "$7.50 to $7.80"),
        std("PR17", 2008, "$7.50 to $7.80"),
        G("PR19", 2008, "the 2008 outlook in a filing is on adjusted operating income only (display only); the release of 2008-10-09 gives a third quarter range on that basis, which is no fiscal-year guide (" +
          Q("PR19", "The company expects after-tax adjusted operating income for its Financial Services Businesses to be between $275 million (67 cents per Common share) and $375 million (90 cents per Common share) for the third quarter of 2008.") + ")"),
        G("PR20", 2008, "the release of 2008-10-29 gives no outlook: " + Q("PR20", "the Company has determined to withdraw its earnings guidance for 2008.")),
        G("PR24", 2008, "the investor day release of 2008-12-04 guides adjusted operating income only (" + Q("PR24", "in the range of $3.35 to $3.55 for the year 2008, " + AOI) + f", before possible impairments), {only}"),
        G("PR24", 2009, "the investor day release of 2008-12-04 guides adjusted operating income only (" + Q("PR24", "Prudential Financial would achieve Common Stock earnings per share in the range of $5.25 to $5.65 for 2009, " + AOI) + f"), {only}"),
        std("PR25", 2009, "$5.25 to $5.65"),
        std("PR27", 2009, "$4.80 to $5.20"),
        std("PR33", 2009, "$5.00 to $5.20"),
        std("PR35", 2009, "$5.40 to $5.60"),
        G("PR37", 2009, "the 8-K of 2009-12-10 guides adjusted operating income only (" + Q("PR37", "it will achieve Common Stock earnings per share in the range of $5.40 to $5.60 for the year 2009, " + AOI) + " and " +
          Q("PR37", "Common Stock earnings per share in the range of $5.40 to $5.70 for 2010, " + AOI) + f"), {only}"),
    ]

    dividends = [
        {"published": pub("PR10"), "annual": 1.15, "source": "PR10", "note": "$1.15 a year, paid once a year (" + Q("PR10", "its Board of Directors has declared an annual dividend for 2007 of $1.15 per share of Common Stock") + ")"},
        {"published": pub("PR22"), "annual": 0.58, "source": "PR22", "note": "$0.58 a year, paid once a year (" + Q("PR22", "its Board of Directors has declared an annual dividend for 2008 of 58 cents per share of Common Stock") + ")"},
    ]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(sid, q) for q in qs])}
    capital = [
        C("PR10", "the Board {0}", "has authorized repurchases of up to $3.5 billion of its outstanding Common Stock in calendar year 2008"),
        C("PR12", "convertible notes sold in December 2007: {0}", "$3.0 billion aggregate principal amount of convertible senior notes due December 15, 2037"),
        C("PR19", "repurchases stopped: {0}", "the company has determined to suspend all purchases of its Common Stock under its existing share repurchase program effective October 10, 2008."),
        C("PR23", "the company reports that {0}", "it has applied to participate in the U.S. Treasury’s Capital Purchase Program, although no determination has been made with regard to its participation."),
        C("PR29", "{0}", "management has determined the company will not participate in the U.S. Department of the Treasury’s Capital Purchase Program (CPP)."),
        C("PR30", "common stock offered in June 2009: {0}", "it has priced a public offering of 32,051,283 shares of its common stock at $39 per share."),
        C("PR31", "common stock sold in June 2009: {0}, {1}", "it completed the issuance and sale of 36,858,975 shares of its common stock", "in a public offering at a price of $39.00 per share"),
        C("PR32", "the company {0}", "provided notice to Wells Fargo & Company (“Wells Fargo”) of its exercise of its “lookback” put rights under the agreements relating to the Company’s minority joint venture interest in Wachovia Securities Financial Holdings, LLC"),
        C("PR38", "the brokerage joint venture: {0} {1}", "Wells Fargo will pay $4.5 billion in cash to purchase the Company’s interest in the joint venture at a closing to occur or on before December 31, 2009.",
          "The Company estimates that such proceeds will produce a gain upon settlement in accordance with generally accepted accounting principles of approximately $2.3 billion or about $1.5 billion on an after-tax basis."),
        C("PR39", "the brokerage joint venture interest is sold: {0}", "At the closing, the Company received $4.5 billion in cash as the purchase price for its joint venture interest."),
    ]
    facts = {
        "_doc": "Prudential Financial, Inc. (PRU), CIK 1137774: dated facts for retro/build_pru.py, generated by retro/generators/pru/gen_pru.py from the filings; every fact carries the date it became public. See retro/README.md, \"PRU\".",
        "ticker": "PRU", "sources": sources, "history_vintages": vs, "prints": prints, "releases": releases[2:], "guides": guides, "dividends": dividends, "events": [],
        "company_names": [], "listings": [], "splits": [], "distributions": [], "capital": capital, "rule_t": rt,
        "adjusted_operating_income": {"quote": F["PR8"].quote("Adjusted operating income excludes “Realized investment gains (losses), net,” as adjusted, and related charges and adjustments."),
                                      "source": "PR8", "use": "display only (the CB rule: realized investment gains and losses recur)"},
        "price_basis": "Yahoo PRU, the Common Stock from its first trading day, 2001-12-13; Yahoo books no factor",
    }
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(CHECK, open(os.path.join(a.filings, "checklist_pru.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(vs)} vintages, {len(prints)} prints, {len(releases) - 2} releases, {len(guides)} guides, {len(dividends)} dividends, {len(sources)} sources; {sum(map(len, CHECK.values()))} strings to verify")
    for k_, v in rt.items():
        print(k_, v["values"], v["thresholds"])


if __name__ == "__main__":
    main()
