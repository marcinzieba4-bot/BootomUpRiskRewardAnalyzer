#!/usr/bin/env python3
"""
Generate retro/facts/KMB.json (2008-2009) from Kimberly-Clark Corporation's own SEC filings (CIK 55785).

    python3 -I retro/generators/kmb/gen_kmb.py --filings <dir> [--out retro/facts/KMB.json] [--check]

<dir> is the edgar.py download folder (python3 retro/tools/edgar.py fetch 55785 <dir> ...): the 8-Ks of 2007-01-01 to 2010-02-28 and the
10-Ks filed from 1997 (retro/README.md, "KMB", lists the commands). Every figure is read from its own labelled row (the row text is kept
in the fact); in the plain-text filings before 2004 from a labelled line or a sentence asserted present in that filing. Every rate,
margin and rule-T value is computed here and again by the builder; every quotation is asserted verbatim and written to
<dir>/checklist_kmb.json for retro/tools/verbatim.py. --check compares with the sheet on disk and writes nothing.

Rules (retro/README.md, "KMB"): calendar fiscal year; diluted EPS at the company's figure excluding listed one-offs where a filing on the
same basis prints it, else as reported from continuing operations; current-FY EPS the midpoint of the latest range for the year; BASE the
fiscal year's organic sales growth range, else a sales range that states no currency effect, else the latest quarter's organic sales
growth (net sales growth less the currency points of the release's own table); rule T over 1997-2006 (organic measures 2002-2006).
A later range extends this sheet by a sibling generator that reads it and appends.
"""
import argparse
import glob
import json
import math
import os
import re

URL = "https://www.sec.gov/Archives/edgar/data/55785/{nodash}/{acc}.txt"
CHECK = {}
norm = lambda x: re.sub(r"\s+", " ", x)
D = "—"


class Filing:
    def __init__(self, root, acc, pattern):
        fs = []
        for sub in ("tenk", "tenq", "eightk"):
            fs += sorted(glob.glob(os.path.join(root, sub, acc, pattern)))
        assert len(fs) == 1, (acc, pattern, fs)
        self.file, self.acc = fs[0], acc
        self.text = open(fs[0], encoding="utf-8", errors="replace").read()
        self.lines, self.ntext = self.text.split("\n"), norm(self.text)

    def quote(self, s):
        assert norm(s) in self.ntext, (self.acc, "not found", s[:160])
        c = CHECK.setdefault(self.file, [])
        if s not in c:
            c.append(s)
        return s

    def at(self, s, start=0):
        for i, ln in enumerate(self.lines[start:], start):
            if re.search(s, ln):
                return i
        raise AssertionError((self.acc, "marker not found", s))

    def row(self, regex, start=0, end=None, nth=0):
        """The nth line from start on that matches regex: (line, its numbers)."""
        hits = [ln for ln in self.lines[start:end] if re.match(regex, ln)]
        assert len(hits) > nth, (self.acc, "row not found", regex)
        ln = hits[nth].strip()
        self.quote(ln)
        return ln, nums(ln)


def nums(ln):
    """Numbers of a row, its label left out: '(1,234)' and '(.05)' are negative, a dash cell is 0, percent cells are skipped."""
    out = []
    if "|" in ln:
        cells = [c.strip() for c in ln.split("|")[1:]]
    else:                                                      # plain text: figures follow the dot leaders or a wide gap
        cells = re.split(r"\s{2,}|\s(?=\$)", re.sub(r"^.*?(?:(?:\s?\.){3,}|\s{4,})", "  ", ln).strip())
    for c in cells:
        c = c.replace("$", "").strip()
        if c in (D, "-"):
            out.append(0.0)
            continue
        m = re.fullmatch(r"(\()?\s*([\d,]*\.?\d+)\s*\)?", c)
        if m:
            v = float(m.group(2).replace(",", ""))
            out.append(-v if m.group(1) else v)
    return out


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, s: round(x / s * 100 + 0.0, 2)
M = lambda x: f"${x:,.1f}M" if x != int(x) else f"${x:,.0f}M"
sgn = lambda x: f"{x:+g}"


def rule_t_thresholds(values, unit):
    v = sorted(values)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(v[0] + (v[0] - med)), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "KMB.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    F = lambda acc, pat: Filing(a.filings, acc, pat)
    sources = {}

    def src(published, filed, title, acc, supports):
        n = f"KC{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title, "url": URL.format(nodash=acc.replace("-", ""), acc=acc),
                      "supports": supports}
        return n

    # ── the 10-Ks (and the 8-K recasting the FY2006 one) ──
    K, S = {}, {}
    for fy, acc, pat, pub, filed, sup in [
            ("1998A", "0000055785-99-000023", "10-K_A__1", "1999-08-06", "filed 1999-08-06 (EDGAR gives the date only)",
             "1996 and 1997 net sales, gross profit and operating profit with and without unusual items, as restated"),
            ("1999", "0000055785-00-000003", "EX-13__6", "2000-03-24", "filed 2000-03-24 (EDGAR gives the date only)",
             "1997 and 1998 earnings per share excluding unusual items, 1997 diluted shares, operating profit excluding unusual items"),
            ("2000", "0000055785-01-000003", "EX-13__0009.txt", "2001-03-23", "filed 2001-03-23 (EDGAR gives the date only)",
             "1999 earnings per share excluding unusual items, 1998 and 1999 diluted shares, operating profit excluding unusual items"),
            ("2001", "0000055785-02-000017", "10-K__k10k2001.txt", "2002-03-18", "filed 2002-03-18 (EDGAR gives the date only)",
             "selected financial data 1997-2001; operating profit before unusual items 1999-2001 (Exhibit 13)"),
            ("2002", "0000055785-03-000001", "10-K__form10k.txt", "2003-03-14", "accepted 2003-03-14 14:56 ET, during the session",
             "selected financial data 1998-2002; 2000 diluted shares (Exhibit 13)"),
            ("2003", "0001193125-04-029924", "10-K__d10k.rows.txt", "2004-02-26", "accepted 2004-02-26 11:37 ET, during the session",
             "selected financial data 1999-2003; the 2002 change in sales by cause"),
            ("2004", "0001193125-05-036237", "10-K__d10k.rows.txt", "2005-02-25",
             "accepted 2005-02-24 17:07 ET, after the close: counts from 2005-02-25",
             "selected financial data 2000-2004 with the Neenah Paper businesses discontinued; the 2003 and 2004 changes in sales by cause"),
            ("2005", "0001193125-06-037643", "10-K__d10k.rows.txt", "2006-02-23", "accepted 2006-02-23 15:19 ET, during the session",
             "selected financial data 2001-2005"),
            ("2006", "0001193125-07-037015", "10-K__d10k.rows.txt", "2007-02-22", "accepted 2007-02-22 15:08 ET, during the session",
             "selected financial data 2002-2006, the statements, the changes in sales by cause, the risk factors, the quarterly dividends"),
            ("2007", "0001193125-08-036335", "10-K__d10k.rows.txt", "2008-02-25",
             "accepted 2008-02-22 16:17 ET, after the close: counts from 2008-02-25",
             "selected financial data 2003-2007, the statements, the segments, the risk factors"),
            ("2008", "0001193125-09-040737", "10-K__d10k.rows.txt", "2009-02-27", "accepted 2009-02-27 14:27 ET, during the session",
             "selected financial data 2004-2008, the statements, the segments, the risk factors")]:
        K[fy] = F(acc, pat)
        S[fy] = src(pub, filed, f"Kimberly-Clark FY{fy[:4]} 10-K{'/A (as restated)' if fy.endswith('A') else ''}", acc, sup)
    X01, X02 = F("0000055785-02-000017", "EX-13__ex13.txt"), F("0000055785-03-000001", "EX-13__ex13.txt")
    R06 = F("0001193125-07-135624", "EX-99.2__dex992.rows.txt")
    R06s = src("2007-06-14", "accepted 2007-06-14 15:40 ET, during the session", "Kimberly-Clark 8-K recasting the FY2006 10-K's segments",
               "0001193125-07-135624", "the FY2006 management discussion and statements on the 2007 segments; no consolidated figure changes")
    F("0001193125-07-135624", "8-K__d8k.rows.txt").quote("These changes do not affect the Corporation’s consolidated net sales, operating "
                                                         "profit, net income, earnings per share, Consolidated Balance Sheet or Consolidated Cash Flow Statement.")

    # ── selected financial data: {10-K: {year: (value, row)}} for net sales, gross profit, operating profit, diluted EPS ──
    ITEM6 = {"2001": range(1997, 2002), "2002": range(1998, 2003), "2003": range(2003, 1998, -1), "2004": range(2004, 1999, -1),
             "2005": range(2005, 2000, -1), "2006": range(2006, 2001, -1), "2007": range(2007, 2002, -1), "2008": range(2008, 2003, -1)}
    SEL, ROWS = {}, {}
    for fy, years in ITEM6.items():
        f = K[fy]
        i = f.at(r"^\s*ITEM\s+6\.\s*\|?\s*SELECTED\s+FINANCIAL\s+DATA")
        got = {}
        for key, rx in (("sales", r"\s*Net Sales"), ("gross", r"\s*Gross Profit"), ("op", r"\s*Operating Profit")):
            ln, v = f.row(rx, i, i + 60)
            assert len(v) == 5, (fy, key, ln)
            got[key], ROWS[fy, key] = dict(zip(years, v)), ln
        if int(fy) >= 2004:
            j = f.at(r"^Diluted", i)
            ln, v = f.row(r"Continuing operations", j, j + 4)
        else:
            ln, v = f.row(r"\s*Diluted", i, i + 60)            # before the accounting changes and extraordinary items
        assert len(v) == 5, (fy, "eps", ln)
        got["eps"], ROWS[fy, "eps"] = dict(zip(years, v)), ln
        SEL[fy] = got
    both = lambda y, last="2006": max(k for k in SEL if k <= last and y in SEL[k]["sales"] and y - 1 in SEL[k]["sales"])
    latest = lambda y, last: max(k for k in SEL if k <= last and y in SEL[k]["sales"])

    # ── diluted shares: each year from the latest earnings-per-share note that reports it ──
    SH = {}
    for y, fy, f, rx, pos in [(1997, "1999", K["1999"], r"Diluted( \.)+\s+540", 2), (1998, "2000", K["2000"], r"Diluted( \.)+\s+543", 2),
                              (1999, "2000", K["2000"], r"Diluted( \.)+\s+543", 1), (2000, "2002", X02, r"Diluted \.+\s+520", 2),
                              (2001, "2003", K["2003"], r"Diluted \| 508\.6", 2), (2002, "2004", K["2004"], r"Diluted \| 499\.2", 2),
                              (2003, "2005", K["2005"], r"Diluted \| 477\.4", 2), (2004, "2006", K["2006"], r"Diluted \| 461\.6", 2),
                              (2005, "2006", K["2006"], r"Diluted \| 461\.6", 1), (2006, "2006", K["2006"], r"Diluted \| 461\.6", 0),
                              (2005, "2007", K["2007"], r"Diluted \| 445\.6", 2), (2006, "2007", K["2007"], r"Diluted \| 445\.6", 1),
                              (2007, "2007", K["2007"], r"Diluted \| 445\.6", 0), (2006, "2008", K["2008"], r"Diluted \| 418\.6", 2),
                              (2007, "2008", K["2008"], r"Diluted \| 418\.6", 1), (2008, "2008", K["2008"], r"Diluted \| 418\.6", 0)]:
        ln, v = f.row(rx)
        assert len(v) == 3, ln
        SH[y, fy] = (v[pos], ln)

    # ── the releases ──
    REL = {"Q4 2006": ("0000055785-07-000054", "2007-01-25", "09:02"), "Q2 2007": ("0000055785-07-000139", "2007-07-24", "09:01"),
           "Q3 2007": ("0000055785-07-000153", "2007-10-22", "09:18"), "Q4 2007": ("0000055785-08-000003", "2008-01-24", "09:13"),
           "Q1 2008": ("0000055785-08-000014", "2008-04-22", "09:00"), "pre": ("0000055785-08-000025", "2008-07-15", "17:16"),
           "Q2 2008": ("0000055785-08-000028", "2008-07-24", "09:05"), "Q3 2008": ("0000055785-08-000036", "2008-10-22", "09:02"),
           "Q4 2008": ("0000055785-09-000004", "2009-01-26", "09:07"), "Q1 2009": ("0000055785-09-000013", "2009-04-22", "09:03"),
           "Q2 2009": ("0000055785-09-000022", "2009-07-23", "09:10"), "Q3 2009": ("0000055785-09-000031", "2009-10-22", "09:01")}
    P, PS = {}, {}
    for q, (acc, pub, t) in REL.items():
        P[q] = F(acc, "EX-99*rows.txt")
        if q == "pre":
            PS[q] = src(pub, "accepted 2008-07-14 17:16 ET, after the close: counts from 2008-07-15",
                        "Kimberly-Clark 8-K: preliminary second quarter 2008 results and updated 2008 assumptions", acc,
                        "the updated 2008 organic sales, net sales and adjusted earnings per share ranges")
        else:
            PS[q] = src(pub, f"accepted {pub} {t} ET, before the open", f"Kimberly-Clark {q} earnings release (8-K)", acc,
                        "the income statement, the changes in sales by cause, adjusted earnings and operating profit, the outlook")

    # ── EPS: the company's figure excluding listed one-offs where a filing on the same basis prints it ──
    q06, q07, q08 = P["Q4 2006"], P["Q4 2007"], P["Q4 2008"]

    def annual_adj(f, y):
        i = f.at(r"^Twelve Months Ended December 31$", f.at(r"^EARNINGS SUMMARY"))
        ln, v = f.row(r"Adjusted Earnings \|", i, i + 8)
        j = f.at(r"^OPERATING PROFIT SUMMARY")
        lo, vo = f.row(r"Adjusted Operating Profit \|", f.at(r"^Twelve Months$", j))
        return {"eps": v[1], "eps_prior": v[3], "row": ln, "op": vo[0], "op_prior": vo[1], "op_row": lo}
    A = {2006: annual_adj(q06, 2006), 2007: annual_adj(q07, 2007), 2008: annual_adj(q08, 2008)}
    assert A[2007]["eps_prior"] == A[2006]["eps"] == 3.90 and A[2008]["eps_prior"] == A[2007]["eps"] == 4.25
    t98 = K["1999"].quote("earnings  per  share from operations increased to $2.44 from\n    $2.36 in 1997")
    t99 = K["2000"].quote("earnings from operations were $2.98 per share in 1999 compared\n     with $2.44 per share in 1998")
    CO = {1997: (2.36, S["1999"], norm(t98)), 1998: (2.44, S["2000"], norm(t99)), 1999: (2.98, S["2000"], norm(t99)),
          2005: (A[2006]["eps_prior"], PS["Q4 2006"], A[2006]["row"]), 2006: (A[2006]["eps"], PS["Q4 2006"], A[2006]["row"]),
          2007: (A[2007]["eps"], PS["Q4 2007"], A[2007]["row"]), 2008: (A[2008]["eps"], PS["Q4 2008"], A[2008]["row"])}
    assert CO[2005][0] == 3.78 and CO[2008][0] == 4.14
    q06.quote("Adjusted earnings exclude the company’s share of an equity affiliate’s gain on the sale of a business in 2006, incremental tax "
              "expense for repatriating earnings of certain foreign subsidiaries and the cumulative effect of an accounting change in 2005, "
              "as well as charges for strategic cost reductions to streamline the company’s operations in both years.")
    P["Q3 2007"].quote("is expected to be substantially completed by December 31, 2008")
    q08.quote("commenced in the third quarter of 2005 and was completed as of December 31, 2008")
    X01.quote("Earnings before\n     the Unusual Items were $3.27 per  share  in  2001  compared  with  $3.32\n     per  share  in  2000")

    # ── history vintages ──
    def seg_groups(f, fy):
        i = f.at(r"^(By Business Segment|Net Sales$|By business segment)")
        out, rows = [], []
        for name, rx in (("Personal Care", r"Personal Care \| [\d,]+(\.\d)? \| [\d,]+(\.\d)? \| [\d,]"), ("Consumer Tissue", r"Consumer Tissue \| [\d,]+(\.\d)? \| [\d,]+(\.\d)? \| [\d,]"),
                         ("K-C Professional & Other", r"K-C Professional & Other \| [\d,]+(\.\d)? \| [\d,]+(\.\d)? \| [\d,]"), ("Health Care", r"Health Care \| [\d,]+(\.\d)? \| [\d,]+(\.\d)? \| [\d,]")):
            ln, v = f.row(rx, i)
            out.append([name, round(v[0] / 1000, 4), g1(v[1], v[0])])
            rows.append(ln)
        tot = sum(g[1] for g in out)
        assert abs(tot - SEL[fy]["sales"][int(fy)] / 1000) < 0.04, (fy, tot)
        return out, rows

    WHY_PLAN = ("the strategic cost reduction plan (one plan, authorized in July 2005, with a stated cost and a stated end, "
                "December 31, 2008) and the other items it lists")
    NORM = {
        "2006": "1997-1999 the company's earnings per share excluding unusual items ($2.36, $2.44, $2.98; as reported $1.76, $2.01, $3.09); "
                "2000-2004 as reported from continuing operations, the Neenah Paper businesses discontinued (the company's 2000 and 2001 "
                "figures without unusual items include those businesses, another basis); 2005 and 2006 the company's adjusted earnings per "
                f"share, excluding {WHY_PLAN} ($3.78, $3.90; as reported $3.31, $3.25)",
        "2007": "1998 and 1999 the company's earnings per share excluding unusual items ($2.44, $2.98; as reported $2.01, $3.09); 2000-2004 "
                "as reported from continuing operations, the Neenah Paper businesses discontinued; 2005-2007 the company's adjusted "
                f"earnings per share, excluding {WHY_PLAN} ($3.78, $3.90, $4.25; as reported $3.31, $3.25, $4.09)",
        "2008": "1999 the company's earnings per share excluding unusual items ($2.98; as reported $3.09); 2000-2004 as reported from "
                "continuing operations, the Neenah Paper businesses discontinued; 2005-2008 the company's adjusted earnings per share, "
                "excluding the strategic cost reduction plan (one plan, authorized in July 2005 and completed at December 31, 2008) and the "
                "other items it lists ($3.78, $3.90, $4.25, $4.14; as reported $3.31, $3.25, $4.09 and, before the extraordinary loss, $4.06)"}
    vintages = []
    for fy, pub, sids in (("2006", "2007-06-14", [S["2006"], R06s]), ("2007", "2008-02-25", [S["2007"]]), ("2008", "2009-02-27", [S["2008"]])):
        f, n = K[fy], int(fy)
        ys = range(n - 9, n + 1)
        own = "a global health and hygiene company focused on product innovation and building its personal care, consumer tissue, K-C " \
              "Professional & Other and health care " + ("brands" if fy == "2008" else "operations")
        risk = "The Corporation competes in intensely competitive markets against well-known, branded products and private label products both " \
               "domestically and internationally."
        cost = "Significant increases in prices for raw materials, energy, transportation and other necessary supplies and services could " \
               "adversely affect the Corporation’s financial results."
        for t in (own, risk, cost):
            f.quote(t)
        assert not re.search(r"(our|corporation.s) (business|industry|products?|sales) (is|are) (highly )?cyclical", f.text, re.I)
        assert all("fiber markets" in ln for ln in f.lines if re.search("cyclical", ln, re.I)), (fy, "cyclical used of more than fiber")
        lnp, ebt = f.row(r"Income Before Income Taxes, Equity Interests.*\|")
        lnt, tax = f.row(r"Provision for income taxes \|", f.at(r"^Income Before Income Taxes, Equity Interests.*\|"))
        lnc, cfo = f.row(r"Cash Provided by Operations \|")
        lnx, cap = f.row(r"Capital spending \| \(")
        lnb, bb = f.row(r"Acquisitions of common stock for the treasury \|")
        groups, grows = seg_groups(R06 if fy == "2006" else f, fy)
        sales, yy = SEL[fy]["sales"][n], fy[2:]
        op, oprow = A[n]["op"], A[n]["op_row"]
        ek = lambda y: latest(y, fy)
        sh = {y: max((k for (yy_, k) in SH if yy_ == y and k <= fy)) for y in ys}
        qk = f"Q4 {fy}"
        vintages.append({
            "published": pub, "sources": sids + [PS[qk]] + [s for s in dict.fromkeys([S[ek(y)] for y in ys] + [S[sh[y]] for y in ys]
                                                                                  + [CO[y][1] for y in ys if y in CO]) if s not in sids + [PS[qk]]],
            "company": "Kimberly-Clark Corporation", "exchange": "NYSE", "symbol": "KMB",
            "business_line": "health and hygiene products: Personal Care, Consumer Tissue, K-C Professional & Other, Health Care",
            "fy_label": f"FY{yy}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in ys},
            "eps_normalized": {str(y): CO[y][0] if y in CO else SEL[ek(y)]["eps"][y] for y in ys},
            "eps_gaap": {str(y): SEL[ek(y)]["eps"][y] for y in ys},
            "eps_sources": {str(y): CO[y][1] if y in CO else S[ek(y)] for y in ys},
            "revenue_usd_b": {str(y): round(SEL[ek(y)]["sales"][y] / 1000, 4) for y in ys},
            "revenue_sources": {str(y): S[ek(y)] for y in ys},
            "diluted_shares_m": {str(y): SH[y, sh[y]][0] for y in ys}, "shares_sources": {str(y): S[sh[y]] for y in ys},
            "pe_window_start": f"{n - 9}-01-01", "op_margins": {fy: mg(op, sales)},
            "prev_fy_op_margin_note": f"FY{yy} adjusted operating profit {M(op)} / net sales {M(sales)} (the Q4 {fy} release)",
            "check_pretax_margin": mg(ebt[0], sales),
            "check_pretax_note": f"FY{yy} income before income taxes and equity interests {M(ebt[0])} / net sales {M(sales)} (the FY{fy} 10-K)",
            "tax_rate": round(-tax[0] / ebt[0], 4),
            "tax_note": f"FY{yy} provision for income taxes {M(-tax[0])} / income before income taxes {M(ebt[0])} (the FY{fy} 10-K)",
            "prev_fy_sales_growth": g1(SEL[fy]["sales"][n - 1], sales),
            "normalization": f"diluted EPS, FY{ys[0]}-FY{n}: {NORM[fy]}",
            "shares_note": "average diluted common shares, millions (each year from the latest earnings-per-share note that reports it)",
            "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded health and hygiene products company",
            "why": f"'{own}' '{risk}' '{cost}' (the FY{fy} 10-K, which uses 'cyclical' only of its fiber markets, so DURABLE, label only)",
            "groups": groups, "group_rows": grows,
            "groups_basis": f"FY{yy} segment net sales" + (" (the 8-K of 2007-06-14, on the 2007 segments)" if fy == "2006" else f" (the FY{fy} 10-K)"),
            "fcf_b": round((cfo[0] + cap[0]) / 1000, 3), "fcf_label": f"FY{yy}",
            "fcf_note": f"cash provided by operations {M(cfo[0])} less capital spending {M(-cap[0])} (the FY{fy} 10-K)",
            "cash_return_text": f"acquisitions of common stock for the treasury {M(-bb[0])} in FY{yy}",
            "rows": {"eps": {str(y): (CO[y][2] if y in CO else ROWS[ek(y), "eps"]) for y in ys},
                     "sales": {str(y): ROWS[ek(y), "sales"] for y in ys}, "shares": {str(y): SH[y, sh[y]][1] for y in ys},
                     "op": oprow, "ebt": lnp, "tax": lnt, "cfo": lnc, "capex": lnx, "buyback": lnb}})

    # ── quarterly prints ──
    MONTHS = {1: "January - March", 2: "April - June", 3: "July - September", 4: "October - December"}
    ORG = {"Q2 2007": None, "Q3 2007": "Overall, organic sales growth totaled 7 percent",
           "Q4 2007": "organic sales growth totaled approximately 6 percent", "Q1 2008": "organic sales growth exceeded 5 percent",
           "Q2 2008": "Organic sales growth exceeded 7 percent", "Q3 2008": "Organic sales growth totaled almost 6 percent",
           "Q4 2008": "organic sales growth of approximately 5 percent", "Q1 2009": "organic sales growth of 3-plus percent",
           "Q2 2009": "organic sales growth of nearly 3 percent", "Q3 2009": "organic sales growth of about 3 percent"}
    prints = []
    order = ["Q2 2007", "Q3 2007", "Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009"]
    for q in order:
        f, qn, y = P[q], int(q[1]), int(q[3:])
        i0 = f.at(r"^CONSOLIDATED INCOME STATEMENT")
        rs, s = f.row(r"Net Sales \|", i0)
        rg, g = f.row(r"Gross Profit \|", i0)
        ro, o = f.row(r"Operating Profit \|", i0)
        j = f.at(r"^PERCENTAGE CHANGE IN NET SALES VERSUS PRIOR YEAR")
        head = " ".join(f.lines[j + 1:j + 6])
        assert f"Three Months Ended {'March 31' if qn == 1 else 'June 30' if qn == 2 else 'September 30' if qn == 3 else 'December 31'}, {y}" in head, (q, head)
        assert re.search(r"Volume \| Price \| Other\(1\) \| Currency", head), (q, head)
        rc, c = f.row(r"Consolidated \|", j)
        assert len(c) == 5 and c[0] == g1(s[1], s[0]), (q, rc)
        k = f.at(r"^EARNINGS SUMMARY")
        re_, e = f.row(r"Adjusted Earnings \|", k, k + 14)
        j2 = f.at(r"^OPERATING PROFIT SUMMARY", k)
        ra, ao = f.row(r"Adjusted Operating Profit \|", j2)
        m = f.at(r"^Average Diluted for:")
        rd, d = f.row(r"Three Months Ended \|", m, m + 3)
        if y < 2009:
            eps, epsp, op, opp = e[1], e[3], ao[0], ao[1]
            enote = f"adjusted ${eps:.2f} vs ${epsp:.2f}"
        else:                                                   # 2009 carries no adjustment: as reported against the adjusted year-ago quarter
            hx = {"Q1 2009": r"Per Share Basis – Diluted Net Income Attributable", "Q2 2009": r"Net Income Attributable to Kimberly-Clark.*\| \.97",
                  "Q3 2009": r"Net Income Attributable to Kimberly-Clark.*\| 1\.40"}[q]
            rh, h = f.row(hx, i0)
            re_ = re_ + " // " + rh
            eps, epsp, op, opp = h[0], e[1], o[0], ao[0]
            enote = f"${eps:.2f} as reported (the release adjusts nothing in 2009) vs adjusted ${epsp:.2f}"
        raw = {"sales_m": s[0], "sales_prior_m": s[1], "gross_m": g[0], "gross_prior_m": g[1], "op_m": op, "op_prior_m": opp,
               "op_reported_m": o[0], "table_total": c[0], "volume": c[1], "price": c[2], "mix": c[3], "currency": c[4],
               "eps_q": eps, "eps_q_prior": epsp, "dil_sh_m": d[0]}
        cur = f"{raw['currency']:+g} points of currency"
        org = round(c[0] - c[4], 1)
        words = f"; in the release's words '{f.quote(ORG[q])}'" if ORG[q] else ""
        gm, gmp, opm, opmp = mg(g[0], s[0]), mg(g[1], s[1]), mg(op, s[0]), mg(opp, s[1])
        nx = f"Q{qn % 4 + 1} {y + (qn == 4)} print"
        pr = {"quarter": q, "fy": y, "q": qn, "published": REL[q][1], "source": PS[q], "release": REL[q][1], "period": f"{MONTHS[qn]} {y}",
              "release_time": f"8-K accepted {REL[q][1]} {REL[q][2]} ET, before the open: public before that day's open",
              "raw": raw, "rows": {"sales": rs, "gross": rg, "op": ro, "adjusted_op": ra, "eps": re_, "change": rc, "shares": rd},
              "sales_b": round(s[0] / 1000, 4), "sales_pct": c[0], "org_pct": org, "vol_pct": c[1], "price_pct": c[2],
              "gm": gm, "gm_bp": round((gm - gmp) * 100, 1), "opm": opm, "opm_bp": round((opm - opmp) * 100, 1),
              "eps_q": eps, "eps_q_prior": epsp, "diluted_shares_m": d[0], "next_print": nx,
              "sales_note": f"net sales {M(s[0])} vs {M(s[1])} a year earlier ({c[0]:+.1f}%)",
              "org_note": f"organic sales {org:+.1f}% (net sales growth less {cur}, the release's table: volume {c[1]:+g}, price {c[2]:+g}, "
                          f"mix and other {c[3]:+g} points{words})",
              "margin_note": f"gross margin {gm:.2f}% ({round((gm - gmp) * 100):+d}bp), " + ("adjusted " if y < 2009 else "")
                             + f"operating profit {M(op)}, a {opm:.2f}% margin ({round((opm - opmp) * 100):+d}bp"
                             + (" on the adjusted year-ago quarter)" if y == 2009 else f"; as reported {M(o[0])})"),
              "eps_note": enote}
        if qn == 4:
            i1 = f.at(r"^Twelve Months$", i0)
            (r1, s1), (r2, g2), (r3, o3) = f.row(r"Net Sales \|", i1), f.row(r"Gross Profit \|", i1), f.row(r"Operating Profit \|", i1)
            r4, e4 = f.row(r"Income Before Income Taxes", i1)
            r5, t5 = f.row(r"Provision for income taxes", i1)
            r6, d6 = f.row(r"Twelve Months Ended \|", m, m + 5)
            ys_, ad, yy = str(y), A[y], str(y)[2:]
            assert s1[0] == SEL[ys_]["sales"][y] and d6[0] == SH[y, ys_][0] and g2[0] == SEL[ys_]["gross"][y] and o3[0] == SEL[ys_]["op"][y]
            if y == 2007:
                r7, h7 = f.row(r"Net Income Per Share Basis - Diluted", i1)
                gaap = h7[0]
            else:
                r7, h7 = f.row(r"Before extraordinary loss \| 4", i1)
                gaap = h7[0]
            assert gaap == SEL[ys_]["eps"][y]
            pr["fy_actual"] = {
                "fy": y, "fy_label": f"FY{yy}", "eps": ad["eps"], "eps_gaap": gaap, "revenue_usd_b": round(s1[0] / 1000, 4),
                "diluted_shares_m": d6[0], "margin": mg(ad["op"], s1[0]),
                "margin_note": f"FY{yy} adjusted operating profit {M(ad['op'])} / net sales {M(s1[0])} (the {q} release)",
                "pretax_margin": mg(e4[0], s1[0]), "pretax_note": f"FY{yy} income before income taxes and equity interests {M(e4[0])} / net sales {M(s1[0])} (the {q} release)",
                "tax_rate": round(-t5[0] / e4[0], 4), "tax_note": f"FY{yy} provision for income taxes {M(-t5[0])} / income before income taxes {M(e4[0])} (the {q} release)",
                "sales_growth": g1(s1[1], s1[0]),
                "note": f"the company's adjusted ${ad['eps']:.2f} (${gaap:.2f} as reported"
                        + (" before the extraordinary loss" if y == 2008 else "") + f"), net sales {M(s1[0])}, {d6[0]}M diluted shares, until the 10-K",
                "rows": [r1, r2, r3, r4, r5, r6, r7, ad["row"], ad["op_row"]]}
        prints.append(pr)

    # ── guides ──
    guides = []

    def G(kind, q, fy, quote, **kw):
        doc = "8-K of 2008-07-14" if q == "pre" else f"{q} release"
        guides.append({"kind": kind, "fy": fy, "published": REL[q][1], "source": PS[q], "doc": doc, "quote": P[q].quote(quote), **kw})
        for v in kw.get("eps_guide", []):
            assert f"{v:.2f}" in quote, (doc, quote)
        for v in kw.get("org_pct", []) + kw.get("sales_pct", []):
            assert str(abs(v)) in quote, (doc, quote)
    G("fy_sales", "Q4 2006", 2007, "Anticipated revenue growth of 3 to 5 percent, in line with its long-term objective, driven primarily by increased sales volumes.",
      sales_pct=[3, 5], for_base="the year's only numeric sales range, which names no currency effect")
    G("eps", "Q4 2006", 2007, "we expect adjusted earnings per share in 2007 will be in a range of $4.10 to $4.20 per share", eps_guide=[4.10, 4.20], basis="adjusted")
    G("eps", "Q2 2007", 2007, "we expect adjusted earnings per share for the year will be in a range of $4.20 to $4.25", eps_guide=[4.20, 4.25], basis="adjusted")
    G("eps", "Q3 2007", 2007, "we now expect adjusted earnings per share for the full year of 2007 will be in a range of $4.23 to $4.25", eps_guide=[4.23, 4.25], basis="adjusted")
    G("fy_org", "Q4 2007", 2008, "Organic sales growth of 4 to 6 percent, in line with or slightly above its long-term objective.", org_pct=[4, 6])
    G("fy_sales", "Q4 2007", 2008, "Net sales growth of 5 to 7 percent, as foreign currency effects, at current rates, should benefit sales comparisons by at least 1 percent.", sales_pct=[5, 7])
    G("op_words", "Q4 2007", 2008, "Adjusted operating profit growth of 5 to 8 percent, in line with its long-term objective",
      why="growth in dollars, no margin stated: shown only")
    G("eps", "Q4 2007", 2008, "we expect adjusted earnings per share in 2008 will be in a range of $4.45 to $4.60 per share", eps_guide=[4.45, 4.60], basis="adjusted")
    G("eps", "Q1 2008", 2008, "Company Reaffirms Adjusted EPS Guidance of $4.45 to $4.60 for the Full Year of 2008", eps_guide=[4.45, 4.60], basis="adjusted")
    G("fy_org", "pre", 2008, "Organic sales growth of 5 to 7 percent. This assumes implementation of recently announced price increases in the U.S.", org_pct=[5, 7])
    G("fy_sales", "pre", 2008, "Net sales growth of 8 to 10 percent. Given current rates of exchange, currency should benefit sales for the full year by approximately 3 percent.", sales_pct=[8, 10])
    G("eps", "pre", 2008, "Adjusted earnings per share for the full year are expected to be in a range of $4.20 to $4.30.", eps_guide=[4.20, 4.30], basis="adjusted")
    G("eps", "Q2 2008", 2008, "the company expects that adjusted earnings per share in 2008 will be in a range of $0.98 to $1.03 for the third quarter and in a range of $4.20 to $4.30 for the full year", eps_guide=[4.20, 4.30], basis="adjusted")
    G("fy_org_words", "Q3 2008", 2008, "we are targeting continued solid organic sales growth over the balance of the year", why="words: the last numeric range stands")
    G("eps", "Q3 2008", 2008, "we expect adjusted earnings per share for the full year of 2008 will be in a range of $4.15 to $4.20", eps_guide=[4.15, 4.20], basis="adjusted")
    G("fy_org_words", "Q4 2008", 2009, "Organic sales growth in the low single digits.", why="words, no number")
    G("fy_sales", "Q4 2008", 2009, "Net sales decline of 4 to 5 percent. Currency is expected to reduce sales for the full year by approximately 7 percent.", sales_pct=[-5, -4])
    G("op_words", "Q4 2008", 2009, "Adjusted operating profit similar to 2008, in a range of plus or minus low single digits", why="words, no margin stated: shown only")
    G("eps", "Q4 2008", 2009, "adjusted earnings per share in 2009 are expected to be similar to 2008, in a range of $4.00 to $4.20", eps_guide=[4.00, 4.20], basis="adjusted")
    G("fy_org", "Q1 2009", 2009, "Organic sales growth of 1 to 2 percent, somewhat below previous expectations", org_pct=[1, 2])
    G("fy_sales", "Q1 2009", 2009, "Net sales decline of 6 to 8 percent.", sales_pct=[-8, -6])
    G("eps", "Q1 2009", 2009, "continue to expect earnings per share in 2009 will be in a range of $4.00 to $4.20", eps_guide=[4.00, 4.20], basis="reported")
    G("fy_org", "Q2 2009", 2009, "organic sales are expected to grow 1 to 2 percent, in line with previous expectations", org_pct=[1, 2])
    G("fy_sales", "Q2 2009", 2009, "Net sales decline of 4 to 6 percent versus previous guidance for a decline of 6 to 8 percent.", sales_pct=[-6, -4])
    G("eps", "Q2 2009", 2009, "We now expect earnings per share in 2009 will be in a range of $4.10 to $4.25 per share.", eps_guide=[4.10, 4.25], basis="reported",
      note=P["Q2 2009"].quote("includes the net drag of 15 cents per share from our organization optimization initiative"))
    G("fy_org", "Q3 2009", 2009, "organic sales are expected to grow about 3 percent, up from previous expectations of 1 to 2 percent", org_pct=[3, 3])
    G("fy_sales", "Q3 2009", 2009, "Net sales decline of about 2 percent versus previous guidance for a decline of 4 to 6 percent.", sales_pct=[-2, -2])
    G("eps", "Q3 2009", 2009, "We now expect earnings per share in 2009 will be in a range of $4.50 to $4.60 per share", eps_guide=[4.50, 4.60], basis="reported")

    # ── dividends: the quarterly rate from the first filing read that states it ──
    d06, _ = K["2006"].row(r"Cash dividends declared per share \| \.49")
    d07, _ = K["2007"].row(r"Cash dividends declared per share \| \.53")
    d2q, v2q = P["Q3 2007"].row(r"Cash Dividends Declared Per Share \| 1\.59")
    assert round(v2q[0] / 3, 4) == 0.53
    dividends = [{"published": "2007-02-22", "quarterly": 0.49, "source": S["2006"], "note": f"$0.49 a quarter, $1.96 a year: '{d06}'"},
                 {"published": "2007-10-22", "quarterly": 0.53, "source": PS["Q3 2007"], "note": f"$0.53 a quarter, $2.12 a year: nine months '{d2q}'"}]
    for q, r in (("Q1 2008", 0.58), ("Q1 2009", 0.60)):
        ln, v = P[q].row(r"Cash Dividends Declared Per Share \|")
        assert v[0] == r
        dividends.append({"published": REL[q][1], "quarterly": r, "source": PS[q], "note": f"${r:.2f} a quarter, ${r * 4:.2f} a year: three months '{ln}'"})

    # ── rule T: annual changes, each from the latest filing published by 2008-01-04 that reports both years ──
    rt = {"sales": {}, "gross_margin": {}, "op_margin": {}, "org": {}, "vol": {}}
    AK = K["1998A"]
    a_s, vs = AK.row(r"NET SALES.*13,149\.1")
    a_g, vg = AK.row(r"GROSS PROFIT.*4,688\.5")
    ln, vo = AK.row(r"Consolidated.*1,993\.4.*1,988\.7")
    rt["sales"]["1997"] = {"sales_m": [vs[2], vs[1]], "source": S["1998A"], "row": a_s}
    rt["gross_margin"]["1997"] = {"gross_m": [vg[2], vg[1]], "sales_m": [vs[2], vs[1]], "source": S["1998A"], "row": a_g}
    rt["op_margin"]["1997"] = {"op_m": [vo[5], vo[3]], "sales_m": [vs[2], vs[1]], "basis": "excluding unusual items", "source": S["1998A"], "row": ln}
    for y in range(1998, 2007):
        k = both(y)
        z = SEL[k]
        rt["sales"][str(y)] = {"sales_m": [z["sales"][y - 1], z["sales"][y]], "source": S[k], "row": ROWS[k, "sales"]}
        rt["gross_margin"][str(y)] = {"gross_m": [z["gross"][y - 1], z["gross"][y]], "sales_m": [z["sales"][y - 1], z["sales"][y]], "source": S[k], "row": ROWS[k, "gross"]}
        rt["op_margin"][str(y)] = {"op_m": [z["op"][y - 1], z["op"][y]], "sales_m": [z["sales"][y - 1], z["sales"][y]], "basis": "as reported", "source": S[k], "row": ROWS[k, "op"]}
    # the company's operating profit without unusual items where one filing prints both years so (1998-2001, 2006)
    e99, o99 = K["1999"].row(r"Operating profit excluding unusual items.*2,338\.1")
    e00, o00 = K["2000"].row(r"Operating profit excluding unusual items.*2,632\.7")
    e01, o01 = X01.row(r"Operating profit before unusual items.*2,551\.1")
    assert o99 == [2338.1, 1977.8, 1937.9] and o00 == [2632.7, 2338.1, 1977.8] and o01 == [2551.1, 2632.7, 2338.1]
    n99, s99 = K["1999"].row(r"NET SALES.*13,006\.8")
    n00, s00 = K["2000"].row(r"NET SALES.*13,982\.0")
    s01 = SEL["2001"]["sales"]
    for y, op_, sl, sid, r_ in ((1998, [o99[2], o99[1]], [s99[2], s99[1]], S["1999"], e99), (1999, [o00[2], o00[1]], [s00[2], s00[1]], S["2000"], e00),
                                (2000, [o01[2], o01[1]], [s01[1999], s01[2000]], S["2001"], e01), (2001, [o01[1], o01[0]], [s01[2000], s01[2001]], S["2001"], e01),
                                (2006, [A[2006]["op_prior"], A[2006]["op"]], [SEL["2006"]["sales"][2005], SEL["2006"]["sales"][2006]], PS["Q4 2006"], A[2006]["op_row"])):
        rt["op_margin"][str(y)] = {"op_m": op_, "sales_m": sl, "basis": "excluding unusual items", "source": sid, "row": r_}
    # organic sales and organic volume: the 10-Ks' tables of the change in sales by cause (2002 is the first year that has one)
    for y, k, rx, cols in ((2002, "2003", r"Consolidated \| 2 \| 5 \| 4 \| 1 \| \(2\) \| \(1\) \| " + D, "total vol org acq price cur other"),
                           (2003, "2004", r"Consolidated \| 6 \| 2 \| 1 \| 1 \| \(1\) \| 4 \| 1", "total vol org acq price cur other"),
                           (2004, "2004", r"Consolidated \| 8 \| 5 \| 4 \| 1 \| \(1\) \| 3 \| 1", "total vol org acq price cur other"),
                           (2005, "2006", r"Consolidated \| 5\.4 \| 3 \| 1 \| 2 \| " + D + r" \| \(1\)", "total org price cur other pulp"),
                           (2006, "2006", r"Consolidated \| 5\.3 \| 2 \| 1 \| 1 \| 1", "total org price cur other")):
        ln, v = K[k].row(rx)
        c = dict(zip(cols.split(), v))
        assert len(v) == len(cols.split()) and round(rt_g := pct(*rt["sales"][str(y)]["sales_m"])) == round(c["total"]), (y, ln, rt_g)
        out = [c["cur"], c.get("acq", 0.0), c.get("pulp", 0.0)]
        rt["org"][str(y)] = {"sales_m": rt["sales"][str(y)]["sales_m"], "points_out": out, "source": S[k], "row": ln}
        rt["vol"][str(y)] = {"pct": c["org"], "source": S[k], "row": ln}
    META = {"org": ("Organic sales growth", 1, "2002-2006, the years for which a 10-K published by 2008-01-04 tabulates the change in sales by "
                    "cause: net sales growth less the table's currency, acquisition and pulp sales points"),
            "vol": ("Volume growth", 1, "2002-2006, the same tables' volume points without acquisitions"),
            "sales": ("Net sales growth", 1, "1997-2006, each change from the latest 10-K published by 2008-01-04 that reports both years"),
            "gross_margin": ("Gross margin change", 10, "1997-2006, each change from the latest 10-K published by 2008-01-04 that reports both years"),
            "op_margin": ("Operating margin change", 10, "1997-2006, the company's figures excluding unusual items where one filing prints both years so "
                          "(1997-2001, 2006), as reported otherwise")}
    rule_t = {}
    for k, (name, unit, yrs) in META.items():
        vals = {}
        for y, r in rt[k].items():
            if k == "vol":
                vals[y] = r["pct"]
            elif k == "org":
                vals[y] = round((r["sales_m"][1] / r["sales_m"][0] - 1) * 100 - sum(r["points_out"]) + 0.0, 1)
            elif k == "sales":
                vals[y] = pct(*r["sales_m"])
            else:
                x = r["gross_m"] if k == "gross_margin" else r["op_m"]
                vals[y] = round((x[1] / r["sales_m"][1] - x[0] / r["sales_m"][0]) * 10000 + 0.0, 1)
        rule_t[k] = {"name": name, "unit": unit, "lower_is_better": False, "values": vals, "raw": rt[k],
                     "thresholds": rule_t_thresholds(vals.values(), unit), "years": yrs}

    P["Q2 2007"].quote("Kimberly-Clark Corporation (NYSE: KMB)")
    n04 = K["2004"].quote("On November 30, 2004, the Corporation distributed to its stockholders all of the outstanding shares of common stock of Neenah Paper, Inc.")
    facts = {
        "_doc": "Point-in-time fact sheet for KMB retrospectives (retro/build_kmb.py): Kimberly-Clark Corporation (NYSE: KMB). Generated by "
                "retro/generators/kmb/gen_kmb.py (2008-2009) from the company's SEC filings; do not edit by hand.",
        "ticker": "KMB", "fiscal_year_end": "December 31", "sources": sources, "history_vintages": vintages, "prints": prints, "guides": guides,
        "dividends": dividends, "events": [], "company_names": [],
        "listings": [{"symbol": "KMB", "exchange": "NYSE", "published": "2007-07-24", "effective": "2007-07-24", "source": PS["Q2 2007"],
                      "note": "Kimberly-Clark Corporation (NYSE: KMB), each release"}],
        "splits": [{"effective": "1992-01-03", "ratio": 2.0, "label": "two-for-one", "note": "before every fact and the P/E window"},
                   {"effective": "1997-04-03", "ratio": 2.0, "label": "two-for-one", "note": "before every per-share fact and the P/E window"}],
        "distributions": [],
        "spin_offs": [{"effective": "2004-11-30", "note": n04, "source": S["2004"]}],
        "rule_t": rule_t,
        "price_basis": "Yahoo KMB; the builder multiplies its prices by every factor Yahoo dates after AS_OF, so the close is the close as "
                       "traded (checked against the quarterly highs, lows and closes in the FY2004, FY2006, FY2007 and FY2008 10-Ks)",
    }
    txt = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
    if a.check:
        same = open(a.out, encoding="utf-8").read() == txt
        print("sheet on disk identical:", same)
        raise SystemExit(0 if same else 1)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(txt)
    with open(os.path.join(a.filings, "checklist_kmb.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{len(prints)} prints, {len(vintages)} vintages, {len(guides)} guides, {len(sources)} sources; {sum(map(len, CHECK.values()))} strings")
    for k, v in rule_t.items():
        print(k, v["values"], tuple(v["thresholds"].values()))
    for p in prints:
        print(p["quarter"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm"], p["gm_bp"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
    for v in vintages:
        print(v["fy_label"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"], v["op_margins"])


if __name__ == "__main__":
    main()
