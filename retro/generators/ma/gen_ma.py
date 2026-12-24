#!/usr/bin/env python3
"""
Generate retro/facts/MA.json (2008-2009) from MasterCard Incorporated's own SEC filings (CIK 1141391).

    python3 -I retro/generators/ma/gen_ma.py --filings <dir> [--out retro/facts/MA.json]

Download the filings with retro/tools/edgar.py into <dir> (www.sec.gov served a generic client name on 2026-12-14):

    python3 retro/tools/edgar.py index 1141391 <dir>
    python3 retro/tools/edgar.py fetch 1141391 <dir> --from 2007-01-01 --to 2010-02-28 --forms 8-K 10-Q 10-K
    python3 retro/tools/edgar.py fetch 1141391 <dir> --acc 0000950123-03-002592 0000950123-04-002820 0000950123-05-002512 \
        0001193125-06-056300 0001193125-06-158850 0001193125-06-219955

Every figure is read from its own labelled row (the row text is kept in the fact) or from a quoted sentence asserted present in its
filing; every rate, share, margin, gap and rule-T value is computed here and again by retro/build_ma.py; every quotation and row is
written to <dir>/checklist_ma.json for retro/tools/verbatim.py.

Rules (retro/README.md, "MA"): EPS is diluted EPS, at the company's figure excluding the special items it lists where a filing prints
it (FY2005 $2.35, FY2006 $3.37, FY2007 $7.58, FY2008 $9.45: the ACN rule; litigation settlements, the 2006 stock donation to the
MasterCard Foundation, the World Cup and customer-agreement settlements read as one-offs, as the releases list them), GAAP otherwise
(FY2004 $1.76); FY2003 is a loss and takes the years before it, so the history starts with FY2004 (the MU rule); no filing guides
revenue, EPS or a margin in numbers (the outlooks are words, the longer-term performance objectives multi-year), so the last full
year's EPS stands and BASE is the latest quarter's net revenue growth plus the buyback; rule T over 1997-2006 on the 10-Ks.
"""
import argparse
import glob
import json
import os
import re

CIK = 1141391
URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{nodash}/{acc}.txt"
CHECK = {}
norm = lambda x: re.sub(r"\s+", " ", x)


def record(files, text):
    for f in files:
        if norm(text) in norm(open(f, encoding="utf-8", errors="replace").read()):
            CHECK.setdefault(f, [])
            if text not in CHECK[f]:
                CHECK[f].append(text)
            return
    raise AssertionError(("not in any file", text[:120]))


class Filing:
    def __init__(self, root, acc, pattern="*"):
        fs = []
        for sub in ("tenk", "tenq", "eightk", "other"):
            fs += sorted(f for f in glob.glob(os.path.join(root, sub, acc, pattern)) if f.endswith(".rows.txt"))
        assert fs, (acc, pattern, "no file")
        self.files, self.acc = fs, acc
        self.text = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in fs)
        self.lines = self.text.split("\n")
        self.flat = norm(self.text)

    def quote(self, s):
        assert norm(s) in self.flat, (self.acc, "quotation not found", s[:120])
        record(self.files, s)
        return s

    def row(self, regex, nth=0):
        hits = [ln for ln in self.lines if re.match(regex, ln)]
        assert len(hits) > nth, (self.acc, "row not found", regex)
        ln = hits[nth]
        record(self.files, ln)
        return ln, nums(ln)


def nums(ln):
    """The numeric cells of a row: '(1,234)' -> -1234; percent cells and footnote letters skipped."""
    out = []
    cells = [c.strip() for c in ln.split("|")[1:]]
    for i, c in enumerate(cells):
        c = c.replace("$", "").strip()
        if c.startswith("(") and not c.endswith(")") and i + 1 < len(cells) and cells[i + 1].startswith(")"):
            c = c + ")"
        if not c or c.endswith("%") or c in ("*", "—", "-", "--"):
            continue
        m = re.fullmatch(r"\(?\s*([\d,]*\.?\d+)\s*\)?", c)
        if not m:
            continue
        v = float(m.group(1).replace(",", ""))
        out.append(-v if c.startswith("(") else v)
    return out


def r2(x):
    return round(x + 0.0, 2)


def r1(x):
    return round(x + 0.0, 1)


def pct(a, b):
    return (b / a - 1) * 100


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "MA.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*": Filing(R, acc, pat)
    sources, pending = {}, []

    def src(key, acc, published, filed, title, supports):
        pending.append((published, acc, key, {"published": published, "filed": filed, "title": title,
                                              "url": URL.format(cik=CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}))
        return key

    # ── sources (EDGAR acceptance time, UTC converted to ET; after the 16:00 ET close a filing counts from the next trading day) ──
    S = {}
    S["k02"] = src("k02", "0000950123-03-002592", "2003-03-10", "accepted 2003-03-07 17:15 ET (after the 16:00 ET close)",
                   "MasterCard Incorporated Form 10-K for 2002",
                   "selected financial data 1998-2002 (revenue); statements of operations 2000-2002; balance sheets 2002-2001 (rule T)")
    S["k03"] = src("k03", "0000950123-04-002820", "2004-03-04", "accepted 2004-03-04 13:04 ET (during the session)",
                   "MasterCard Incorporated Form 10-K for 2003",
                   "selected financial data 1999-2003 (revenue); statements of operations 2001-2003; balance sheets 2003-2002 (rule T)")
    S["k04"] = src("k04", "0000950123-05-002512", "2005-03-02", "accepted 2005-03-02 08:12 ET (before the open)",
                   "MasterCard Incorporated Form 10-K for 2004",
                   "selected financial data 2000-2004 (revenue); statements of operations 2002-2004; balance sheets 2004-2003 (rule T)")
    S["k05"] = src("k05", "0001193125-06-056300", "2006-03-16", "accepted 2006-03-16 13:25 ET (during the session)",
                   "MasterCard Incorporated Form 10-K for 2005",
                   "selected financial data 2001-2005; statements of operations 2003-2005; gross revenues and rebates 2003-2005; "
                   "balance sheets 2005-2004 (rule T)")
    S["k06"] = src("k06", "0001193125-07-042384", "2007-02-28", "accepted 2007-02-28 14:20 ET (during the session)",
                   "MasterCard Incorporated Form 10-K for 2006",
                   "the 2006 history vintage: selected financial data 2002-2006, statements of operations 2004-2006, gross revenues and "
                   "rebates 2004-2006, special items 2005-2006, cash flows, the listing; rule T")
    S["r4q06"] = src("r4q06", "0001193125-07-024963", "2007-02-09", "accepted 2007-02-09 08:16 ET (before the open)",
                     "MasterCard Incorporated 8-K: fourth-quarter and full-year 2006 results (exhibit 99.1)",
                     "FY2006 and FY2005 net income and EPS excluding special items ($3.37, $2.35); the $0.15 quarterly dividend")
    S["r2q06"] = src("r2q06", "0001193125-06-158850", "2006-08-02", "accepted 2006-08-02 08:14 ET (before the open)",
                     "MasterCard Incorporated 8-K: second-quarter 2006 results (exhibit 99.1)", "accounts receivable at June 30, 2006")
    S["r3q06"] = src("r3q06", "0001193125-06-219955", "2006-11-01", "accepted 2006-11-01 08:14 ET (before the open)",
                     "MasterCard Incorporated 8-K: third-quarter 2006 results (exhibit 99.1)", "accounts receivable at September 30, 2006")
    S["r1q07"] = src("r1q07", "0001193125-07-098711", "2007-05-02", "accepted 2007-05-02 08:13 ET (before the open)",
                     "MasterCard Incorporated 8-K: first-quarter 2007 results (exhibit 99.1)",
                     "Q1 2007 net revenues and accounts receivable at March 31, 2007")
    rel = [  # quarter, release accession, published, filed, 10-Q accession (Q1-Q3), 10-Q published, 10-Q filed
        ("Q2 2007", "0001193125-07-167474", "2007-08-01", "accepted 2007-08-01 08:11 ET (before the open); the call at 9:00 a.m. EDT",
         "0001193125-07-167745", "2007-08-01", "accepted 2007-08-01 12:18 ET (during the session)"),
        ("Q3 2007", "0001193125-07-230474", "2007-10-31", "accepted 2007-10-31 08:16 ET (before the open); the call at 9:00 a.m. EDT",
         "0001193125-07-230733", "2007-10-31", "accepted 2007-10-31 12:04 ET (during the session)"),
        ("Q4 2007", "0001193125-08-016247", "2008-01-31", "accepted 2008-01-31 08:09 ET (before the open); the call at 9:00 a.m. EST",
         None, None, None),
        ("Q1 2008", "0001193125-08-093999", "2008-04-29", "accepted 2008-04-29 08:50 ET (before the open); the call at 9:00 a.m. EDT",
         "0001193125-08-094825", "2008-04-29", "accepted 2008-04-29 14:56 ET (during the session)"),
        ("Q2 2008", "0001193125-08-162067", "2008-07-31", "accepted 2008-07-31 08:09 ET (before the open); the call at 9:00 a.m. EDT",
         "0001193125-08-162893", "2008-08-01", "accepted 2008-07-31 19:38 ET (after the 16:00 ET close)"),
        ("Q3 2008", "0001193125-08-222983", "2008-11-04", "accepted 2008-11-03 16:48 ET (after the 16:00 ET close); the call at 5:00 p.m. EST",
         "0001193125-08-223286", "2008-11-04", "accepted 2008-11-03 20:36 ET (after the 16:00 ET close)"),
        ("Q4 2008", "0001193125-09-019441", "2009-02-05", "accepted 2009-02-05 08:12 ET (before the open); the call at 9:00 a.m. EST",
         None, None, None),
        ("Q1 2009", "0001193125-09-095413", "2009-05-01", "accepted 2009-05-01 08:11 ET (before the open); the call at 9:00 a.m. EDT",
         "0001193125-09-095754", "2009-05-01", "accepted 2009-05-01 12:03 ET (during the session)"),
        ("Q2 2009", "0001193125-09-158907", "2009-07-30", "accepted 2009-07-30 08:12 ET (before the open); the call at 9:00 a.m. EDT",
         "0001193125-09-159733", "2009-07-31", "accepted 2009-07-30 17:59 ET (after the 16:00 ET close)"),
        ("Q3 2009", "0001193125-09-221324", "2009-11-03", "accepted 2009-11-03 08:20 ET (before the open); the call at 9:00 a.m. EST",
         "0001193125-09-222058", "2009-11-03", "accepted 2009-11-03 15:59 ET (during the session)"),
    ]
    S["k07"] = src("k07", "0001193125-08-034694", "2008-02-21", "accepted 2008-02-20 20:44 ET (after the 16:00 ET close)",
                   "MasterCard Incorporated Form 10-K for 2007",
                   "the 2007 history vintage: selected financial data 2003-2007, statements of operations 2005-2007, gross revenues and "
                   "rebates 2005-2007, cash flows, the risk factors")
    S["k08"] = src("k08", "0001193125-09-033062", "2009-02-20", "accepted 2009-02-19 16:06 ET (after the 16:00 ET close)",
                   "MasterCard Incorporated Form 10-K for 2008",
                   "the 2008 history vintage: selected financial data 2004-2008, statements of operations 2006-2008, gross revenues and "
                   "rebates 2006-2008, cash flows, the risk factors")
    for i, (q, acc, pub, filed, qacc, qpub, qfiled) in enumerate(rel):
        S["r" + q] = src("r" + q, acc, pub, filed, f"MasterCard Incorporated 8-K: {q} results (exhibits 99.1 and 99.2)",
                         f"{q} statements of operations, balance sheet, the reconciliation of special items and the presentation")
        if qacc:
            S["q" + q] = src("q" + q, qacc, qpub, qfiled, f"MasterCard Incorporated Form 10-Q for {q}",
                             f"{q} gross revenues and rebates and incentives against the year-ago quarter (the revenue analysis table)")
    # source ids in publication order (MA1, MA2, ...)
    ids = {}
    for j, (pub, acc, key, rec) in enumerate(sorted(pending, key=lambda x: (x[0], x[1])), 1):
        ids[key] = f"MA{j}"
        sources[f"MA{j}"] = rec
    S = {k: ids[v] for k, v in S.items()}

    # ── the filings ──
    k02, k03, k04, k05, k06, k07, k08 = (F(x) for x in ("0000950123-03-002592", "0000950123-04-002820", "0000950123-05-002512",
                                                          "0001193125-06-056300", "0001193125-07-042384", "0001193125-08-034694",
                                                          "0001193125-09-033062"))
    k06 = F("0001193125-07-042384", "10-K*")
    k07 = F("0001193125-08-034694", "10-K*")
    k08 = F("0001193125-09-033062", "10-K*")
    k05 = F("0001193125-06-056300", "10-K*")
    k04 = F("0000950123-05-002512", "10-K*")
    k03 = F("0000950123-04-002820", "10-K*")
    k02 = F("0000950123-03-002592", "10-K*")
    r4q06 = F("0001193125-07-024963", "EX-99.1*")
    r2q06 = F("0001193125-06-158850", "EX-99.1*")
    r3q06 = F("0001193125-06-219955", "EX-99.1*")
    r1q07 = F("0001193125-07-098711", "EX-99.1*")

    # ── rule T over 1997-2006: the latest filing published by 2008-01-04 (the FY2006 10-K vintage) that reports both years ──
    def rev_row(f, label=r"^Revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$"):
        ln, v = f.row(label)
        return ln, [x / 1000 for x in v]
    rt = {k: {"values": {}, "raw": {}} for k in ("revenue", "net_to_gross", "opex_gap", "receivables_gap", "op_margin")}
    # revenue growth from the selected financial data (five years each)
    for f, sid, years in ((k02, S["k02"], [2002, 2001, 2000, 1999, 1998]), (k03, S["k03"], [2003, 2002, 2001, 2000, 1999]),
                          (k04, S["k04"], [2004, 2003, 2002, 2001, 2000]), (k05, S["k05"], [2005, 2004, 2003, 2002, 2001]),
                          (k06, S["k06"], [2006, 2005, 2004, 2003, 2002])):
        ln, v = rev_row(f)
        byy = dict(zip(years, v))
        for y in years[:-1]:
            rt["revenue"]["raw"][str(y)] = {"source": sid, "rows": [ln], "revenue_m": [byy[y - 1], byy[y]]}
    # statements of operations (three years each): operating expenses, the special items in them, operating income
    def stmt(f, sid, years, lit_label, extra):
        ln_r, rv = f.row(r"^Revenues?(, net)? \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ln_x, xv = f.row(r"^Total operating expenses \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ln_o, ov = f.row(r"^Operating income( \(loss\))? \| \(?\d{1,3},\d{3}\)? \| \(?\d{1,3},\d{3}\)? \| \(?\d{1,3},\d{3}\)?$")
        rows = [ln_r, ln_x, ln_o]
        lit = [0.0, 0.0, 0.0]
        if lit_label:
            ln_l, lv = f.row(lit_label)
            rows.append(ln_l)
            lv = lv + [0.0] * (3 - len(lv))
            lit = lv
        d = {}
        for i, y in enumerate(years):
            d[y] = {"rev": rv[i] / 1000, "opex": xv[i] / 1000, "op": ov[i] / 1000, "lit": lit[i] / 1000, "other": extra.get(y, 0.0)}
        return d, rows
    st = {}
    st["k02"] = stmt(k02, S["k02"], [2002, 2001, 2000], None, {})
    st["k03"] = stmt(k03, S["k03"], [2003, 2002, 2001], r"^U\.S\. Merchant lawsuit and other legal settlements \| ", {})
    st["k04"] = stmt(k04, S["k04"], [2004, 2003, 2002], r"^U\.S\. merchant lawsuit and other legal settlements \(Notes 14 and 16\) \| ", {})
    st["k05"] = stmt(k05, S["k05"], [2005, 2004, 2003], r"^U\.S\. merchant lawsuit and other legal settlements \(Notes 16 and 18\) \| ", {})
    # the FY2006 10-K: 2006's stock donation to the Foundation ($394,785K, the cash flow statement) and 2005's incentive-plan catch-up
    # ($19M, the 10-K's special items table) are the other special items in operating expenses
    don_ln, don = k06.row(r"^Charitable contribution of common stock to the MasterCard Foundation \| ")
    eip_ln, eip = k06.row(r"^General and administrative \| 1,505 \| — \| 1,505 \| 1,352 \| 19 \| a \| 1,333 ")
    st["k06"] = stmt(k06, S["k06"], [2006, 2005, 2004], r"^Litigation settlements \| 24,957 \| ", {2006: don[0] / 1000, 2005: eip[3]})
    assert (don[0], eip[3]) == (394785.0, 19.0), (don, eip)
    st["k06"][1].extend([don_ln, eip_ln])
    sid_of = {"k02": S["k02"], "k03": S["k03"], "k04": S["k04"], "k05": S["k05"], "k06": S["k06"]}
    for key, years in (("k02", [2001]), ("k03", [2002]), ("k04", [2003]), ("k05", [2004]), ("k06", [2005, 2006])):
        d, rows = st[key]
        for y in years:
            p, c = d[y - 1], d[y]
            rt["opex_gap"]["raw"][str(y)] = {"source": sid_of[key], "rows": rows, "revenue_m": [p["rev"], c["rev"]],
                                             "opex_m": [p["opex"], c["opex"]], "special_m": [r2(p["lit"] + p["other"]) if True else 0,
                                                                                           r2(c["lit"] + c["other"])]}
            rt["op_margin"]["raw"][str(y)] = {"source": sid_of[key], "rows": rows, "revenue_m": [p["rev"], c["rev"]],
                                              "op_income_m": [p["op"], c["op"]],
                                              "special_m": [r2(p["lit"] + p["other"]), r2(c["lit"] + c["other"])]}
    # receivables (each 10-K's two balance sheets) against that 10-K's revenue growth
    for key, f, y in (("k02", k02, 2002), ("k03", k03, 2003), ("k04", k04, 2004), ("k05", k05, 2005), ("k06", k06, 2006)):
        ln_a, av = f.row(r"^Accounts receivable \| [\d,]+ \| [\d,]+$")
        d, rows = st[key]
        rt["receivables_gap"]["raw"][str(y)] = {"source": sid_of[key], "rows": [ln_a, rows[0]],
                                                "receivables_m": [av[1] / 1000, av[0] / 1000], "revenue_m": [d[y - 1]["rev"], d[y]["rev"]]}
    # gross revenues and rebates (operations fees and assessments, $M)
    def gross(f):
        g1 = f.row(r"^Gross operations fees \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ")
        b1 = f.row(r"^Rebates \| \([\d,]+\) \| ")
        g2 = f.row(r"^Gross assessments \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ")
        b2 = f.row(r"^Rebates and incentives \| \([\d,]+\) \| ")
        return [g1[0], b1[0], g2[0], b2[0]], [(g1[1][i] + g2[1][i], -(b1[1][i] + b2[1][i])) for i in range(3)]
    for key, f, years in (("k05", k05, [2004]), ("k06", k06, [2005, 2006])):
        rows, gv = gross(f)
        byy = dict(zip([int(f is k06) + 2005, int(f is k06) + 2004, int(f is k06) + 2003], gv))
        for y in years:
            rt["net_to_gross"]["raw"][str(y)] = {"source": sid_of[key], "rows": rows, "gross_m": [byy[y - 1][0], byy[y][0]],
                                                 "rebates_m": [byy[y - 1][1], byy[y][1]]}

    def rt_value(k, r):
        if k == "revenue":
            return r2(pct(*r["revenue_m"]))
        if k == "net_to_gross":
            (g0, g1), (b0, b1) = r["gross_m"], r["rebates_m"]
            return r1(((g1 - b1) / g1 - (g0 - b0) / g0) * 10000)
        if k == "op_margin":
            (o0, o1), (s0, s1), (a0, a1) = r["op_income_m"], r["special_m"], r["revenue_m"]
            return r1(((o1 + s1) / a1 - (o0 + s0) / a0) * 10000)
        if k == "opex_gap":
            (x0, x1), (s0, s1), (a0, a1) = r["opex_m"], r["special_m"], r["revenue_m"]
            return r2(pct(x0 - s0, x1 - s1) - pct(a0, a1))
        (i0, i1), (a0, a1) = r["receivables_m"], r["revenue_m"]
        return r2(pct(i0, i1) - pct(a0, a1))
    meta = {"revenue": ("growth of net revenues (revenue, net of rebates and incentives), %", 1, False),
            "net_to_gross": ("change in net revenues as a share of gross revenues (gross operations fees and gross assessments before "
                             "rebates and incentives), bp", 10, False),
            "opex_gap": ("growth of operating expenses excluding the special items the company lists in them (litigation settlements, "
                         "the 2006 stock donation to the MasterCard Foundation, the 2005 incentive-plan catch-up) less revenue growth, pp",
                         1, True),
            "receivables_gap": ("growth of accounts receivable less revenue growth, pp", 1, True),
            "op_margin": ("change in the operating margin excluding the special items in operating expenses, bp", 10, False)}
    import math
    for k, (measure, unit, lower) in meta.items():
        rt[k].update(measure=measure, unit=unit, lower_is_better=lower)
        rt[k]["values"] = {y: rt_value(k, r) for y, r in sorted(rt[k]["raw"].items())}
        v = sorted(rt[k]["values"].values())
        m = len(v)
        med = v[m // 2] if m % 2 else (v[m // 2 - 1] + v[m // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        rr = lambda x: math.floor(x / unit + 0.5) * unit
        rt[k]["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))
        rt[k] = {kk: rt[k][kk] for kk in ("measure", "unit", "lower_is_better", "values", "thresholds", "raw")}

    # ── the history vintages ──
    why_q = []
    for f in (k06,):
        why_q = [f.quote("MasterCard is a leading global payment solutions company that provides a variety of services in support of the "
                         "credit, debit and related payment programs of nearly 25,000 financial institutions who are our customers."),
                 f.quote("The global payments industry depends heavily upon the overall level of consumer, business and government spending."),
                 f.quote("Within the general purpose payment card industry, we face substantial and increasingly intense competition "
                         "worldwide from systems such as Visa (including Plus, Electron and Interlink), American Express and JCB, among others.")]
    listing_quote = k06.quote("Our Class A common stock commenced trading on the New York Stock Exchange under the symbol “MA” on May 25, 2006.")
    why_tail = ("; no 10-K calls the business cyclical (the economy and spending are a 'why', not the company's own label: the LOW, SHW, "
                "JPM and V reading), so the kind is DURABLE; no disruption theme in taxonomy_eras.json is live for a payments network on "
                "these dates (OFFSHORE is scoped to IT services), so the watch list is empty")
    eps_rule = ("diluted EPS (on the shares as reclassified at the 2006 IPO, 1.35 class B shares for each earlier class A share, as the "
                "10-Ks restate them), each year from the latest filing that reports it, at the company's figure excluding the special "
                "items it lists where a filing prints it (the ACN rule: litigation settlements, the 2006 stock donation to the MasterCard "
                "Foundation, the 2005 incentive-plan catch-up and the 2007-2008 World Cup and customer-agreement settlements, which the "
                "releases call special items), GAAP otherwise (FY2004); FY2003, a loss with no figure excluding its U.S. merchant "
                "lawsuit charge, takes the years before it (the MU rule)")
    # FY2006 and FY2005 company figures (the Q4 2006 release)
    e06_ln, e06 = r4q06.row(r"^Diluted Net Income per Share \| 0\.37 \| 3\.00 \| 3\.37 \| 1\.98 \| 0\.37 \| 2\.35 ")
    e06_q = r4q06.quote("For the year-ended December 31, 2006, MasterCard reported net income of $50 million or $0.37 per share. Excluding "
                        "the impact of special items, the company reported net income of $457 million, or $3.37 per share.")
    sel06_ln, sel06 = k06.row(r"^Net Income \(Loss\) Per Share before cumulative effect of accounting change \(Basic and Diluted\)1 \| ")
    rev06_ln, rev06 = k06.row(r"^Revenue \| 3,326,074 \| 2,937,628 \| 2,593,330 \| 2,230,851 \| 1,891,811$")
    sh06_ln, sh06 = k06.row(r"^Diluted Weighted [Aa]verage [Ss]hares [Oo]utstanding[^|]* \| 135,779 \| ")
    assert sel06 == [0.37, 1.98, 1.76, -2.90, 0.86], sel06
    assert (e06[2], e06[5]) == (3.37, 2.35)

    def fy_fields(f, sid, fy, adj_op_m, rev_m, pretax_adj_m, tax_adj, tax_note, ocf_ln, capex_lns, cash_ln, groups, groups_basis, ntg, sg):
        ocf = nums(ocf_ln)[0]
        capex = sum(nums(x)[0] for x in capex_lns)
        return {"prev_fy_op_margin": r2(adj_op_m / rev_m * 100),
                "prev_fy_pretax_margin": r2(pretax_adj_m / rev_m * 100),
                "tax_rate": tax_adj, "tax_note": tax_note,
                "fcf_b": round((ocf + capex) / 1e6, 3), "fcf_label": f"FY{fy % 100:02d}",
                "fcf_note": f"net cash provided by operating activities ${ocf / 1000:,.0f}M less purchases of property, plant and equipment "
                            f"and capitalized software ${-capex / 1000:,.0f}M",
                "cash_b": round(nums(cash_ln)[0] / 1e6, 3), "groups": groups, "groups_basis": groups_basis,
                "prev_fy_net_to_gross": ntg, "prev_fy_sales_growth": sg}

    def cf(f, year_col=0):
        return (f.row(r"^Net cash provided by operating activities \| \d{1,3},\d{3} \| ")[0],
                [f.row(r"^Purchases of property,? plant and equipment \| \(")[0], f.row(r"^Capitalized software \| \(")[0]],
                f.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")[0])

    g06_rows, g06 = gross(k06)
    ocf06, capex06, cash06 = cf(k06)
    v06 = {"published": sources[S["k06"]]["published"], "sources": [S["k06"], S["r4q06"]], "fy_label": "FY06", "kind": "DURABLE",
           "why": " ".join(f"'{q}'" for q in why_q) + why_tail,
           "eps_normalized": {"2004": 1.76, "2005": 2.35, "2006": 3.37},
           "eps_sources": {"2004": S["k06"], "2005": S["r4q06"], "2006": S["r4q06"]},
           "eps_excluded": {},
           "eps_first_excluded": {
               "2002": "a year before FY2003, which takes it with it (the MU rule): $0.86 (FY2006 10-K)",
               "2003": "a loss, $(2.90) a diluted share before the cumulative effect (FY2006 10-K), the year of the U.S. merchant lawsuit "
                       "settlement ($763.5M of legal settlements); no filing publishes a per-share figure without it, so it is excluded, "
                       "and as an early year it takes the years before it: the history starts with FY2004 (the MU FY2003 rule)"},
           "revenue_usd_b": {"2004": round(rev06[2] / 1e6, 6), "2005": round(rev06[1] / 1e6, 6), "2006": round(rev06[0] / 1e6, 6)},
           "revenue_sources": {y: S["k06"] for y in ("2004", "2005", "2006")},
           "diluted_shares_m": {"2004": sh06[2] / 1000, "2005": sh06[1] / 1000, "2006": sh06[0] / 1000},
           "shares_sources": {y: S["k06"] for y in ("2004", "2005", "2006")},
           "normalization": eps_rule + "; FY2005 $2.35 and FY2006 $3.37 are the company's figures (the Q4 2006 release; GAAP $1.98 and $0.37)",
           "margin_signal_name": "Operating margin change (excl. special items)",
           "prev_fy_op_margin_note": "FY06 operating income $229.5M plus the special items in operating expenses (litigation settlements "
                                     "$25.0M, the stock donation $394.8M) over net revenues $3,326.1M (the company's 19.5%)",
           "prev_fy_pretax_margin_note": "FY06 income before income taxes excluding special items $707M / net revenues $3,326M (the Q4 2006 "
                                         "release's reconciliation)",
           "rows": [sel06_ln, rev06_ln, sh06_ln, e06_ln, e06_q] + g06_rows + [ocf06] + capex06 + [cash06],
           "company": "MasterCard Incorporated", "exchange": "NYSE", "listing": "2006-05-25", "listing_quote": listing_quote,
           "pe_window_start": "2006-05-25", "business_line": "payment card network: operations fees and assessments, net of rebates and incentives"}
    d06 = st["k06"][0]
    v06.update(fy_fields(k06, S["k06"], 2006, d06[2006]["op"] + d06[2006]["lit"] + d06[2006]["other"], d06[2006]["rev"], 707.0, 0.354,
                         "FY06 effective tax rate excluding the stock donation 35.4% (the Q4 2006 release)", ocf06, capex06, cash06,
                         [["Gross operations fees", 2.687, 26.9], ["Gross assessments", 1.790, 9.7],
                          ["Rebates and incentives", -1.151, r1(pct(810, 1151))]],
                         "FY06 gross operations fees and gross assessments, less rebates and incentives (FY2006 10-K; growth on FY05)",
                         r2((g06[0][0] - g06[0][1]) / g06[0][0] * 100), r1(pct(d06[2005]["rev"], d06[2006]["rev"]))))
    assert g06[0] == (4477.0, 1151.0) and g06[1] == (3748.0, 810.0), g06

    # FY2007 10-K
    sel07_ln, sel07 = k07.row(r"^Net Income \(Loss\) Per Share before cumulative effect of accounting change \(Diluted\)1 \| ")
    rev07_ln, rev07 = k07.row(r"^Revenue \| 4,067,599 \| ")
    sh07_ln, sh07 = k07.row(r"^Diluted [Ww]eighted [Aa]verage [Ss]hares [Oo]utstanding[^|]* \| 135,695 \| ")
    assert sel07 == [8.00, 0.37, 1.98, 1.76, -2.90], sel07
    g07_rows, g07 = gross(k07)
    ocf07, capex07, cash07 = cf(k07)
    lit07_ln, lit07 = k07.row(r"^Litigation settlements \| 3,400 \| 24,957 \| 75,158$")
    op07_ln, op07 = k07.row(r"^Operating income \| 1,108,112 \| ")
    r4q07 = F(rel[2][1], "EX-99.1*")
    e07_ln, e07 = r4q07.row(r"^Diluted Net Income per Share \| 8\.00 \| \(\$0\.42\) \| 7\.58 \| 0\.37 \| 3\.00 \| 3\.37 ")
    e07_q = r4q07.quote("Excluding the impact of special items mentioned below, the company reported net income of $1.03 billion, or $7.58 "
                        "per share, on a diluted basis.")
    v07 = {**v06, "published": sources[S["k07"]]["published"], "fy_label": "FY07",
           "why": " ".join(f"'{q}'" for q in [
               k07.quote("MasterCard is a leading global payment solutions company that provides a variety of services in support of the "
                         "credit, debit and related payment programs of over 25,000 financial institutions that are our customers."),
               k07.quote("The global payments industry depends heavily upon the overall level of consumer, business and government spending."),
               k07.quote("Within the general purpose payment card industry, we face substantial and increasingly intense competition "
                         "worldwide from systems such as Visa (including Plus, Electron and Interlink), American Express and JCB, among others.")])
           + why_tail,
           "eps_normalized": {"2004": 1.76, "2005": 2.35, "2006": 3.37, "2007": 7.58},
           "eps_sources": {"2004": S["k07"], "2005": S["r4q06"], "2006": S["r4q06"], "2007": S["rQ4 2007"]},
           "eps_first_excluded": {"2003": v06["eps_first_excluded"]["2003"].replace("(FY2006 10-K)", "(FY2007 10-K)")},
           "revenue_usd_b": {"2004": round(rev07[3] / 1e6, 6), "2005": round(rev07[2] / 1e6, 6), "2006": round(rev07[1] / 1e6, 6),
                             "2007": round(rev07[0] / 1e6, 6)},
           "revenue_sources": {y: S["k07"] for y in ("2004", "2005", "2006", "2007")},
           "diluted_shares_m": {"2004": sh06[2] / 1000, "2005": sh07[2] / 1000, "2006": sh07[1] / 1000, "2007": sh07[0] / 1000},
           "shares_sources": {"2004": S["k06"], "2005": S["k07"], "2006": S["k07"], "2007": S["k07"]},
           "normalization": eps_rule + "; FY2005 $2.35, FY2006 $3.37 and FY2007 $7.58 are the company's figures (the Q4 2006 and Q4 2007 "
                                       "releases; GAAP $1.98, $0.37 and $8.00)",
           "prev_fy_op_margin_note": "FY07 operating income $1,108.1M plus the $3.4M litigation settlement over net revenues $4,067.6M "
                                     "(the company's 27.3%)",
           "prev_fy_pretax_margin_note": "FY07 income before income taxes excluding special items $1,584M / net revenues $4,068M (the Q4 "
                                         "2007 release's reconciliation; the Redecard gains in, as the company's figure keeps them)",
           "rows": [sel07_ln, rev07_ln, sh07_ln, lit07_ln, op07_ln, e07_ln, e07_q] + g07_rows + [ocf07] + capex07 + [cash07]}
    v07["sources"] = [S["k07"], S["r4q06"], S["rQ4 2007"], S["k06"]]
    v07.update(fy_fields(k07, S["k07"], 2007, op07[0] / 1000 + lit07[0] / 1000, rev07[0] / 1000, 1584.0, 0.35,
                         "FY07 effective tax rate 35.0% (the Q4 2007 release)", ocf07, capex07, cash07,
                         [["Gross operations fees", 3.335, 24.1], ["Gross assessments", 2.056, 14.9],
                          ["Rebates and incentives", -1.324, r1(pct(1151, 1324))]],
                         "FY07 gross operations fees and gross assessments, less rebates and incentives (FY2007 10-K; growth on FY06)",
                         r2((g07[0][0] - g07[0][1]) / g07[0][0] * 100), r1(pct(rev07[1], rev07[0]))))
    assert g07[0] == (5391.0, 1324.0), g07

    # FY2008 10-K
    sel08_ln, _ = k08.row(r"^Net income \(loss\) per share \(diluted\) \| \(1\.95 \| \)2 \| 8\.00 \| 2 \| 0\.37 \| 1\.98 \| 1 \| 1\.76 \| 1$")
    sel08 = [-1.95, 8.00, 0.37, 1.98, 1.76]   # the row above, read with its footnote markers (2, 1) left out
    rev08_ln, rev08 = k08.row(r"^Revenues, net \| 4,991,600 \| 4,067,599 \| 3,326,074 \| 2,937,628 \| 2,593,330$")
    sh08_ln, sh08 = k08.row(r"^Diluted [Ww]eighted [Aa]verage [Ss]hares [Oo]utstanding[^|]* \| 130,148 \| ")
    assert sel08[:5] == [-1.95, 8.00, 0.37, 1.98, 1.76], sel08
    g08_rows, g08 = gross(k08)
    ocf08, capex08, cash08 = cf(k08)
    lit08_ln, lit08 = k08.row(r"^Litigation settlements \| 2,482,845 \| ")
    op08_ln, op08 = k08.row(r"^Operating income \(loss\) \| \(534,505\) \| ")
    r4q08 = F(rel[6][1], "EX-99.1*")
    e08_ln, e08 = r4q08.row(r"^Diluted Net Income per Share \| \(1\.95\) \| 11\.40 \| 9\.45 \| 8\.00 \| \(0\.42\) \| 7\.58 ")
    e08_q = r4q08.quote("For the year-ended December 31, 2008, MasterCard reported net income of $1.2 billion, or $9.45 per diluted share, "
                        "excluding the impact of special items, and a net loss of $254 million, or $1.95 per diluted share, including special items.")
    v08 = {**v07, "published": sources[S["k08"]]["published"], "fy_label": "FY08",
           "sources": [S["k08"], S["r4q06"], S["rQ4 2007"], S["rQ4 2008"]],
           "why": " ".join(f"'{q}'" for q in [
               k08.quote("MasterCard is a leading global payment solutions company that provides a variety of services in support of the "
                         "credit, debit and related payment programs of over 24,000 financial institutions and other entities that are our customers."),
               k08.quote("The global payments industry depends heavily upon the overall level of consumer, business and government spending."),
               k08.quote("Within the general purpose payment card industry, we face substantial and increasingly intense competition "
                         "worldwide from systems such as Visa (including Plus, Electron and Interlink), American Express, Discover and JCB, "
                         "among others.")]) + why_tail,
           "eps_normalized": {"2004": 1.76, "2005": 2.35, "2006": 3.37, "2007": 7.58, "2008": 9.45},
           "eps_sources": {"2004": S["k08"], "2005": S["r4q06"], "2006": S["r4q06"], "2007": S["rQ4 2007"], "2008": S["rQ4 2008"]},
           "eps_first_excluded": {},
           "revenue_usd_b": {str(2008 - i): round(rev08[i] / 1e6, 6) for i in range(5)},
           "revenue_sources": {str(2008 - i): S["k08"] for i in range(5)},
           "diluted_shares_m": {"2004": sh06[2] / 1000, "2005": sh07[2] / 1000, "2006": sh08[2] / 1000, "2007": sh08[1] / 1000,
                                "2008": sh08[0] / 1000},
           "shares_sources": {"2004": S["k06"], "2005": S["k07"], "2006": S["k08"], "2007": S["k08"], "2008": S["k08"]},
           "normalization": eps_rule + "; FY2005 $2.35, FY2006 $3.37, FY2007 $7.58 and FY2008 $9.45 are the company's figures (the Q4 "
                                       "2006, Q4 2007 and Q4 2008 releases; GAAP $1.98, $0.37, $8.00 and $(1.95)); the FY2008 10-K's five "
                                       "years start with 2004, so no excluded year is reported",
           "prev_fy_op_margin_note": "FY08 operating loss $(534.5)M plus the $2,482.8M of litigation settlements over net revenues $4,991.6M "
                                     "(the company's 39.0%)",
           "prev_fy_pretax_margin_note": "FY08 income before income taxes excluding special items $2,025M / net revenues $4,992M (the Q4 "
                                         "2008 release's reconciliation)",
           "rows": [sel08_ln, rev08_ln, sh08_ln, lit08_ln, op08_ln, e08_ln, e08_q] + g08_rows + [ocf08] + capex08 + [cash08]}
    v08.update(fy_fields(k08, S["k08"], 2008, op08[0] / 1000 + lit08[0] / 1000, rev08[0] / 1000, 2025.0, round(1 - 1239 / 2025, 4),
                         "FY08 tax on income excluding special items: 1 - $1,239M / $2,025M (the Q4 2008 release's reconciliation)",
                         ocf08, capex08, cash08,
                         [["Gross operations fees", 4.116, 23.4], ["Gross assessments", 2.345, 14.1],
                          ["Rebates and incentives", -1.469, r1(pct(1324, 1469))]],
                         "FY08 gross operations fees and gross assessments, less rebates and incentives (FY2008 10-K; growth on FY07)",
                         r2((g08[0][0] - g08[0][1]) / g08[0][0] * 100), r1(pct(rev08[1], rev08[0]))))
    assert g08[0] == (6461.0, 1469.0), g08
    vintages = [v06, v07, v08]

    # ── the quarterly prints ──
    prints = []
    prev_rev = {"Q2 2007": (r1q07, r"^Revenues, net \| 915,103 \| 738,453$")}
    ar_prior = {"Q2 2007": (r2q06, S["r2q06"], r"^Accounts receivable \| 410,321 \| 347,754$", "2006-06-30"),
                "Q3 2007": (r3q06, S["r3q06"], r"^Accounts receivable \| 444,946 \| 347,754$", "2006-09-30"),
                "Q1 2008": (r1q07, S["r1q07"], r"^Accounts receivable \| 450,372 \| 451,261$", "2007-03-31")}
    q4_slides = {
        "Q4 2007": ("Gross operations fees increased 25.2%, or $186 to $925.", "Gross assessments increased 18.5%, or $89 to $569"),
        "Q4 2008": ("Gross operations fees increased 13.2%, or $122, to $1,046.", "Gross assessments increased 6.3%, or $36, to $604")}
    outlook = {
        "Q4 2007": "2008 Outlook • Evaluating existing 3-5 year, long-term performance objectives – Will address at Investment Community "
                   "meeting in Spring 2008 • Thoughts for 2008: – Net revenue growth: slower than 2007, but still double-digit",
        "Q3 2008": "Initial thoughts for 2009: – Net revenue growth will be lower than longer-term objective range – Operating expenses will "
                   "be essentially flat over 2008 levels",
        "Q4 2008": "Thoughts for 2009 – Net revenue growth will likely be lower than longer-term objective range – Operating expenses will "
                   "be essentially flat over 2008 levels",
        "Q1 2009": "Thoughts for 2009 – Net revenue growth expected to be lower than longer-term objective range – Operating expenses "
                   "expected to be flat to slightly down versus 2008 levels, including impact of all severance charges"}
    prior = {}
    for i, (q, acc, pub, filed, qacc, qpub, qfiled) in enumerate(rel):
        r = F(acc, "EX-99.1*")
        sl = F(acc, "EX-99.2*")
        qn, yr = int(q[1]), int(q[3:])
        # statement of operations: the quarter's columns are the first two
        rv_ln, rv = r.row(r"^Revenues, net \| [\d,]+ \| [\d,]+")
        ox_ln, ox = r.row(r"^Total operating expenses \| [\d,]+ \| [\d,]+")
        op_ln, op = r.row(r"^Operating income( \(loss\))? \| \(?[\d,]+\)? \| \(?[\d,]+\)?")
        lit_hits = [ln for ln in r.lines if re.match(r"^Litigation settlements \| (—|[\d,]+) \| (—|[\d,]+)( \| |$)", ln)]
        if lit_hits and re.search(r"\d{3}", lit_hits[0]):
            lit_ln = lit_hits[0]
            record(r.files, lit_ln)
            cells = [c.strip() for c in lit_ln.split("|")[1:3]]
            lit = [0.0 if c == "—" else float(c.replace(",", "")) for c in cells]
        else:
            lit_ln, lit = None, [0.0, 0.0]
        don_prior = 0.0
        don_ln = None
        if q == "Q2 2007":       # the year-ago quarter's stock donation to the Foundation, the six months' cash flow line
            don_ln, dv = r.row(r"^Charitable contribution of common stock to the MasterCard Foundation \| — \| 394,785$")
            don_prior = dv[0] / 1000
        eps_lbl = r"^Diluted (Net Income \(Loss\) per Share|Net Income per Share|Earnings \(Loss\) per Share|Earnings per Share) \| "
        eg_ln, eg = r.row(eps_lbl)
        sh_ln, sh = r.row(r"^Diluted [Ww]eighted [Aa]verage [Ss]hares [Oo]utstanding \| [\d,]+ \| [\d,]+")
        ar_ln, ar = r.row(r"^Accounts receivable \| [\d,]+ \| [\d,]+$")
        cash_ln, cash = r.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")
        ltd = [ln for ln in r.lines if re.match(r"^Long-term debt \| [\d,]+ \| [\d,]+$", ln)]
        ltd_ln = ltd[0]
        record(r.files, ltd_ln)
        # the company's EPS excluding special items for the quarter and the year-ago quarter (the release's reconciliation)
        adj = {"Q2 2007": (r"^Diluted Net Income \(Loss\) per Share \| 1\.85 \| \(\$0\.42\) \| 1\.43 \| \(\$2\.30\) \| 3\.04 \| 0\.74 ", (1.43, 0.74)),
               "Q3 2007": (None, (2.31, 1.42)),
               "Q4 2007": (r"^Diluted Net Income \(Loss\) per Share \| 2\.26 \| — \| 2\.26 \| 0\.30 \| 0\.01 \| 0\.31 ", (2.26, 0.31)),
               "Q1 2008": (r"^Diluted Net Income \(Loss\) per Share \| 3\.38 \| 0\.37 \| 3\.01 \| 1\.57 \| — \| 1\.57 ", (3.01, 1.57)),
               "Q2 2008": (r"^Diluted Net Income \(Loss\) per Share \| \(\$5\.74\) \| 7\.85 \| 2\.11 \| 1\.85 \| \(\$0\.42\) \| 1\.43 ", (2.11, 1.43)),
               "Q3 2008": (r"^Diluted Net Income \(Loss\) per Share \| \(1\.49\) \| 3\.96 \| 2\.47 \| 2\.31 \| — \| 2\.31 ", (2.47, 2.31)),
               "Q4 2008": (r"^Diluted Net Income per Share \| 1\.84 \| 0\.03 \| 1\.87 \| 2\.26 \| — \| 2\.26 ", (1.87, 2.26)),
               "Q1 2009": (r"^Diluted Net Income per Share \| 3\.37 \| \(b\) \| \(0\.37\) \| 3\.00 \| \(b\)", (2.80, 3.00)),
               "Q2 2009": (r"^Diluted Net Income \(Loss\) per Share \| 2\.67 \| — \| 2\.67 \| \(\$ \| 5\.70 \| \)c \| 7\.80c \| 2\.10c", (2.67, 2.10)),
               "Q3 2009": (r"^Diluted Net Income \(Loss\) per Share \| 3\.45 \| 0\.03 \| 3\.48 \| \(1\.48 \| \) c \| 3\.94 \| 2\.46 \| c", (3.48, 2.46))}
        a_rx, (eq, eq0) = adj[q]
        adj_ln = r.row(a_rx)[0] if a_rx else None
        # gross revenues: the 10-Q's revenue table (Q1-Q3), the presentation's sentences (Q4)
        if qacc:
            t = F(qacc, "10-Q*")
            if yr == 2009:
                g_ln, gv = t.row(r"^Gross revenues \| [\d,]+ \| [\d,]+ \| ")
                gross_m, gross_prior_m = gv[0], gv[1]
                g_rows = [g_ln]
                g_txt = f"gross revenues ${gv[0]:,.0f}M vs ${gv[1]:,.0f}M (the 10-Q's revenue table)"
            else:
                go_ln, go = t.row(r"^Gross operations fees \| [\d,]+ \| [\d,]+ \| ")
                ga_ln, ga = t.row(r"^Gross assessments \| [\d,]+ \| [\d,]+ \| ")
                gross_m, gross_prior_m = go[0] + ga[0], go[1] + ga[1]
                g_rows = [go_ln, ga_ln]
                g_txt = (f"gross operations fees ${go[0]:,.0f}M and gross assessments ${ga[0]:,.0f}M vs ${go[1]:,.0f}M and "
                         f"${ga[1]:,.0f}M (the 10-Q's revenue tables)")
            gross_src, gross_pub = S["q" + q], qpub
        else:
            s1, s2 = q4_slides[q]
            sl.quote(s1)
            sl.quote(s2)
            m1 = re.search(r"or \$([\d,]+),? to \$([\d,]+)", s1)
            m2 = re.search(r"or \$([\d,]+),? to \$([\d,]+)", s2)
            c1, c2 = float(m1.group(2).replace(",", "")), float(m2.group(2).replace(",", ""))
            d1, d2 = float(m1.group(1).replace(",", "")), float(m2.group(1).replace(",", ""))
            gross_m, gross_prior_m = c1 + c2, c1 - d1 + c2 - d2
            g_rows = [s1, s2]
            g_txt = (f"gross operations fees ${c1:,.0f}M (up ${d1:,.0f}M) and gross assessments ${c2:,.0f}M (up ${d2:,.0f}M), the "
                     "presentation's sentences")
            gross_src, gross_pub = S["r" + q], pub
        # the year-ago receivables: the year-ago release's balance sheet (Q4: this release's own December 31 column)
        if q in ar_prior:
            fa, fsid, rx, day = ar_prior[q]
            ar0_ln, ar0 = fa.row(rx)
            ar_prior_m, ar_prior_src = ar0[0] / 1000, fsid
        elif qn == 4:
            ar0_ln, ar_prior_m, ar_prior_src, day = ar_ln, ar[1] / 1000, S["r" + q], f"{yr - 1}-12-31"
        else:
            pq = f"Q{qn} {yr - 1}"
            ar0_ln, ar_prior_m, ar_prior_src = prior[pq]["ar_ln"], prior[pq]["ar_m"], S["r" + pq]
            day = prior[pq]["period_end"]
        # the previous quarter's net revenues: the previous release's statement
        if q in prev_rev:
            fpr, rx = prev_rev[q]
            pr_ln, pr = fpr.row(rx)
            prev_q_m = pr[0] / 1000
        else:
            pq = rel[i - 1][0]
            pr_ln, prev_q_m = prior[pq]["rv_ln"], prior[pq]["rv_m"]
        period_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn]
        raw = {"sales_m": rv[0] / 1000, "sales_prior_m": rv[1] / 1000, "sales_prev_q_m": prev_q_m,
               "gross_m": gross_m, "gross_prior_m": gross_prior_m,
               "opex_m": ox[0] / 1000, "opex_prior_m": ox[1] / 1000,
               "special_m": lit[0] / 1000, "special_prior_m": round(lit[1] / 1000 + don_prior, 6),
               "op_income_m": op[0] / 1000, "op_income_prior_m": op[1] / 1000,
               "receivables_m": ar[0] / 1000, "receivables_prior_m": ar_prior_m}
        rows = {"rev": rv_ln, "opex": ox_ln, "op": op_ln, "eps": eg_ln, "sh": sh_ln, "ar": ar_ln, "cash": cash_ln, "ltd": ltd_ln,
                "ar_prior": ar0_ln, "prev_q_revenue": pr_ln}
        if lit_ln:
            rows["lit"] = lit_ln
        if don_ln:
            rows["donation_prior"] = don_ln
        if adj_ln:
            rows["eps_adj"] = adj_ln
        for j, gr in enumerate(g_rows):
            rows[f"gross{j + 1}"] = gr
        der = derived(raw)
        gaap = (eg[0], eg[1])
        sp = raw["special_m"]
        p = {"quarter": q, "fy": yr, "q": qn, "published": pub, "source": S["r" + q], "release": rel_day(pub, filed),
             "release_time": filed, "period_end": f"{yr}-{period_end}", "raw": raw, "rows": rows,
             "extra_sources": [x for x in dict.fromkeys(([gross_src] if gross_src != S["r" + q] else []) + [ar_prior_src])
                               if x != S["r" + q]],
             "gross_published": gross_pub, **der,
             "sales_b": round(raw["sales_m"] / 1000, 3), "eps_q": eq, "eps_q_prior": eq0, "diluted_shares_m": sh[0] / 1000,
             "receivables_b": round(raw["receivables_m"] / 1000, 3), "cash_b": round(cash[0] / 1e6, 3),
             "sales_note": (f"net revenues ${raw['sales_m']:,.1f}M vs ${raw['sales_prior_m']:,.1f}M a year earlier, ${prev_q_m:,.1f}M the "
                            f"quarter before; {g_txt}"),
             "receivables_note": f"accounts receivable ${raw['receivables_m']:,.1f}M ({yr}-{period_end}) vs ${ar_prior_m:,.1f}M a year earlier ({day})",
             "eps_note": (f"diluted EPS excluding special items ${eq:.2f} vs ${eq0:.2f} (the release's reconciliation; GAAP "
                          + (f"${gaap[0]:.2f}" if gaap[0] >= 0 else f"$({-gaap[0]:.2f})") + " vs "
                          + (f"${gaap[1]:.2f}" if gaap[1] >= 0 else f"$({-gaap[1]:.2f})") + ")")
             if (eq, eq0) != gaap else f"diluted EPS ${eq:.2f} vs ${eq0:.2f} (no special item in either quarter)",
             "shares_note": f"diluted weighted average shares {sh[0] / 1000:.3f}M",
             "debt_note": f"long-term debt ${nums(ltd_ln)[0] / 1000:,.1f}M",
             "special_note": (f"special items in operating expenses ${sp:,.1f}M vs ${raw['special_prior_m']:,.1f}M a year earlier "
                              "(litigation settlements" + (", and the year-ago stock donation to the MasterCard Foundation" if don_prior else "")
                              + "), left out of the operating margin and the expense signal as the release's reconciliation does"),
             "next_print": f"Q{qn % 4 + 1} {yr + (1 if qn == 4 else 0)} print",
             "outlook_words": sl.quote(outlook[q]) if q in outlook else None,
             "outlook_fy": (yr + 1 if (qn == 4 or q == "Q3 2008") else yr) if q in outlook else None,
             "note": None}
        prior[q] = {"ar_ln": ar_ln, "ar_m": ar[0] / 1000, "period_end": f"{yr}-{period_end}", "rv_ln": rv_ln, "rv_m": rv[0] / 1000}
        if qn == 4:
            if yr == 2007:
                fe, frev, fsh, fop, fsp, fpre, ftax = 7.58, 4067.599, 135.695, 1108.112, 3.4, 1584.0, 0.35
                fnote = "FY07 $7.58, the company's figure excluding special items (GAAP $8.00)"
            else:
                fe, frev, fsh, fop, fsp, fpre, ftax = 9.45, 4991.6, 130.148, -534.505, 2482.845, 2025.0, round(1 - 1239 / 2025, 4)
                fnote = "FY08 $9.45, the company's figure excluding special items (GAAP $(1.95))"
            ys_ln, ys = r.row(r"^Revenues, net \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
            os_ln, osv = r.row(r"^Operating income( \(loss\))? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)?$")
            ls_ln, ls = r.row(r"^Litigation settlements \| (—|[\d,]+) \| (—|[\d,]+) \| [\d,]+ \| [\d,]+$")
            shy_ln, shy = r.row(r"^Diluted Weighted Average Shares Outstanding \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
            assert abs(ys[2] / 1000 - frev) < 1e-6 and abs(osv[2] / 1000 - fop) < 1e-6 and abs(shy[2] / 1000 - fsh) < 1e-6, q
            t9 = F(rel[i - 1][4], "10-Q*")
            g9o_ln, g9o = t9.row(r"^Gross operations fees \| [\d,]+ \| [\d,]+ \| ")
            g9a_ln, g9a = t9.row(r"^Gross assessments \| [\d,]+ \| [\d,]+ \| ")
            gy_o, gy_a = g9o[3] + c1, g9a[3] + c2       # nine months (the YTD column) + the fourth quarter
            gy0_o, gy0_a = g9o[4] + c1 - d1, g9a[4] + c2 - d2
            reb, reb0 = gy_o + gy_a - frev, gy0_o + gy0_a - ys[3] / 1000
            p["fy_actual"] = {
                "fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": fe, "revenue_usd_b": round(frev / 1000, 6),
                "diluted_shares_m": fsh, "normalization_note": f"{fnote}, from the Q4 {yr} release until the FY{yr} 10-K",
                "op_margin": r2((fop + fsp) / frev * 100),
                "op_margin_note": f"FY{yr % 100:02d} operating income excluding special items ${fop + fsp:,.1f}M over net revenues ${frev:,.1f}M (the Q4 release)",
                "pretax_margin": r2(fpre / frev * 100),
                "pretax_margin_note": f"FY{yr % 100:02d} income before income taxes excluding special items ${fpre:,.0f}M / net revenues ${frev:,.0f}M (the Q4 release's reconciliation)",
                "net_to_gross": r2(frev / (gy_o + gy_a) * 100), "sales_growth": r1(pct(ys[3], ys[2])), "tax_rate": ftax,
                "tax_note": f"FY{yr % 100:02d} tax on income excluding special items",
                "groups": [["Gross operations fees", round(gy_o / 1000, 3), r1(pct(gy0_o, gy_o))],
                           ["Gross assessments", round(gy_a / 1000, 3), r1(pct(gy0_a, gy_a))],
                           ["Rebates and incentives", round(-reb / 1000, 3), r1(pct(reb0, reb))]],
                "groups_basis": (f"FY{yr % 100:02d} gross operations fees and gross assessments (the Q3 10-Q's nine months plus the Q4 "
                                 "presentation's quarter), less rebates and incentives (gross less net revenues); growth on the year before"),
                "rows": [ys_ln, os_ln, ls_ln, shy_ln, g9o_ln, g9a_ln]}
            p["extra_sources"] = p["extra_sources"] + [S["q" + rel[i - 1][0]]]
        prints.append(p)

    dividends = [{"published": "2007-02-09", "quarterly": 0.15, "source": S["r4q06"],
                  "note": "$0.15 a quarter, declared 2007-02-06 (the Q4 2006 release)",
                  "quote": r4q06.quote("A cash dividend of 15 cents per share, which represents a 66.7% increase over the prior dividend "
                                       "level of 9 cents per share, will be paid on May 10, 2007 to holders of record of its Class A common "
                                       "stock and Class B common stock as of April 9, 2007.")}]
    facts = {
        "_doc": ("Point-in-time fact sheet for MA retrospectives (retro/build_ma.py), generated by retro/generators/ma/gen_ma.py from "
                 "MasterCard Incorporated's own filings: every raw figure is the row string it appears in (kept in 'rows'), checked "
                 "against its filing, and every growth rate, share, margin, gap and rule-T value is computed from those figures. Every "
                 "value is tied to a source and becomes visible only on or after that source's 'published' date (EDGAR's acceptance "
                 "time; after the 16:00 ET close, the next trading day). Dollar figures in millions ('_m'; the statements in thousands "
                 "are stored divided by 1,000); per-share figures as published, on the shares as reclassified at the 2006 IPO."),
        "ticker": "MA", "sources": dict(sorted(sources.items(), key=lambda kv: int(kv[0][2:]))),
        "history_vintages": vintages, "prints": prints, "guides": [], "events": [], "company_names": [], "splits": [],
        "listings": [], "dividends": dividends, "rule_t": rt,
        "fiscal_calendar": {"rule": "the fiscal year is the calendar year", "quote": k06.quote("Year Ended December 31,"), "source": S["k06"]},
        "price_basis": ("Yahoo's MA series is the class A common stock, NYSE: MA, from its 2006-05-25 listing (Yahoo's first point); "
                        "Yahoo adjusts it for the ten-for-one split of 2014-01-22, which the builder undoes (retro_tool.split_factor), so "
                        "every price the models use is the close as traded"),
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(R, "checklist_ma.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, indent=1, ensure_ascii=False)
    print(f"wrote {a.out}: {len(prints)} prints, {len(vintages)} vintages, {sum(len(v) for v in CHECK.values())} checked strings")
    for k, v in rt.items():
        print(k, v["values"], v["thresholds"])


def derived(r):
    """A print's growth, net-to-gross share, margins and gaps from its raw figures ($ millions); retro/build_ma.py re-derives them."""
    nt, nt0 = r["sales_m"] / r["gross_m"] * 100, r["sales_prior_m"] / r["gross_prior_m"] * 100
    om = (r["op_income_m"] + r["special_m"]) / r["sales_m"] * 100
    om0 = (r["op_income_prior_m"] + r["special_prior_m"]) / r["sales_prior_m"] * 100
    ox, ox0 = r["opex_m"] - r["special_m"], r["opex_prior_m"] - r["special_prior_m"]
    return dict(sales_pct=r1(pct(r["sales_prior_m"], r["sales_m"])), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])),
                net_to_gross=r2(nt), net_to_gross_bp=r1((nt - nt0) * 100), op_margin=r2(om),
                op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_m"], r["sales_m"])),
                receivables_pct=r1(pct(r["receivables_prior_m"], r["receivables_m"])),
                receivables_gap_pp=r1(pct(r["receivables_prior_m"], r["receivables_m"]) - pct(r["sales_prior_m"], r["sales_m"])))


def rel_day(pub, filed):
    import datetime as dt
    m = re.match(r"accepted (\d{4}-\d{2}-\d{2})", filed)
    d = dt.date.fromisoformat(m.group(1))
    return d.strftime("%b ") + str(d.day)


if __name__ == "__main__":
    main()
