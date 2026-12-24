#!/usr/bin/env python3
"""
Extend retro/facts/KMB.json with 2010-2013 from Kimberly-Clark Corporation's own SEC filings (CIK 55785).

    python3 -I retro/generators/kmb/gen_kmb_2010.py --filings <dir> [--sheet retro/facts/KMB.json] [--check]

<dir> is the edgar.py download folder with the 8-Ks and 10-Ks of 2010-01-01 to 2013-12-31 (retro/README.md, "KMB 2010-2013", lists the
commands). The sibling of gen_kmb.py, whose sheet it reads: every fact published before 2010-01-01 is asserted unchanged (BASE_SHA), the
facts of 2010-2013 are appended in date order. Every figure is read from its own labelled row (kept in the fact), every rate and margin is
computed here and again by the builder, every quotation is asserted verbatim and written to <dir>/checklist_kmb_2010.json for
retro/tools/verbatim.py. --check compares with the sheet on disk and writes nothing.

Rules added for these years (retro/README.md, "KMB 2010-2013"): organic growth is net sales growth less the table's currency points and its
points of acquired or restructuring volume (rule T's definition), volume is the organic volume; the gross margin uses the company's adjusted
gross profit from the first release that states an adjusted gross margin (Q1 2012), as reported before it; the operating margin and earnings
per share use the adjusted figures a release prints for either quarter, else the reported ones.
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_kmb import CHECK, M, URL, Filing, g1, mg  # noqa: E402

START = "2010-01-01"
BASE_SHA = "46c0182e9d18bc6da9e0d833ecad7ed3ec838d0e2d18ae6baab9732054c81dae"      # the 2008-2009 facts (everything but _doc)
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "listings")


def base_of(facts):
    """The sheet's facts published before START, and their hash."""
    f = json.loads(json.dumps(facts))
    f["sources"] = {k: v for k, v in f["sources"].items() if v["published"] < START}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] < START]
    return f, hashlib.sha256(json.dumps({k: v for k, v in f.items() if k != "_doc"}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


REL = {"Q4 2009": ("0000055785-10-000005", "2010-01-22", "09:05"), "Q1 2010": ("0000055785-10-000008", "2010-04-22", "09:04"),
       "Q2 2010": ("0000055785-10-000034", "2010-07-23", "09:14"), "Q3 2010": ("0000055785-10-000038", "2010-10-26", "09:22"),
       "Q4 2010": ("0000055785-11-000005", "2011-01-25", "09:01"), "Q1 2011": ("0000055785-11-000010", "2011-04-25", "09:26"),
       "Q2 2011": ("0000055785-11-000023", "2011-07-25", "09:25"), "Q3 2011": ("0000055785-11-000032", "2011-10-24", "09:48"),
       "Q4 2011": ("0000055785-12-000011", "2012-01-24", "09:34"), "Q1 2012": ("0000055785-12-000036", "2012-04-20", "09:48"),
       "Q2 2012": ("0000055785-12-000068", "2012-07-26", "09:46"), "Q3 2012": ("0000055785-12-000085", "2012-10-24", "09:30"),
       "Q4 2012": ("0000055785-13-000005", "2013-01-25", "09:20"), "Q1 2013": ("0000055785-13-000028", "2013-04-19", "09:10"),
       "Q2 2013": ("0000055785-13-000064", "2013-07-22", "08:58"), "Q3 2013": ("0000055785-13-000077", "2013-10-22", "08:54")}
KS = {"2009": ("0001193125-10-038621", "2010-02-24", "13:38"), "2010": ("0001193125-11-043300", "2011-02-23", "13:08"),
      "2011": ("0000055785-12-000021", "2012-02-29", "11:39"), "2012": ("0000055785-13-000011", "2013-02-22", "11:35")}
ORG = {"Q4 2009": "Organic sales rose nearly 3 percent", "Q1 2010": "Organic sales rose 2 percent", "Q2 2010": "Organic sales rose 2 percent",
       "Q3 2010": "Organic sales rose 1 percent",
       "Q4 2010": "Organic sales, which exclude the impacts of changes in foreign currency rates and the I-Flow acquisition, rose 3 percent",
       "Q1 2011": "Organic sales, which exclude the impact of changes in foreign currency rates, rose more than 2 percent",
       "Q2 2011": "Organic sales, which exclude the impact of changes in foreign currency rates, rose 3 percent",
       "Q3 2011": "Organic sales, which exclude the impact of changes in foreign currency rates, rose 4 percent",
       "Q4 2011": "Organic sales rose 3 percent", "Q1 2012": "Organic sales rose 6 percent", "Q2 2012": "Organic sales rose 5 percent",
       "Q3 2012": "Organic sales rose 3 percent", "Q4 2012": "Organic sales rose 5 percent", "Q1 2013": "Organic sales rose 3 percent",
       "Q2 2013": "Organic sales rose 3 percent", "Q3 2013": "Organic sales rose 5 percent"}
MONTHS = {1: "January - March", 2: "April - June", 3: "July - September", 4: "October - December"}
END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
NS, GP, OP = r"Net [Ss]ales \|", r"Gross [Pp]rofit \|", r"Operating [Pp]rofit \|"
EPSROW = r"(Per [Ss]hare [Bb]asis [–-] [Dd]iluted [Nn]et [Ii]ncome [Aa]ttributable to Kimberly-Clark Corporation|Net Income Attributable to Kimberly-Clark Corporation|Diluted)(\(a\))? \| \d?\.\d"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--sheet", default=os.path.join(HERE, "..", "..", "facts", "KMB.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    disk = open(a.sheet, encoding="utf-8").read()
    facts, sha = base_of(json.loads(disk))
    assert sha == BASE_SHA, ("a fact of 2008-2009 changed", sha)
    assert len(facts["sources"]) == 24
    v08 = facts["history_vintages"][-1]
    src_no = [len(facts["sources"])]

    def src(published, filed, title, acc, supports):
        src_no[0] += 1
        n = f"KC{src_no[0]}"
        facts["sources"][n] = {"published": published, "filed": filed, "title": title, "url": URL.format(nodash=acc.replace("-", ""), acc=acc),
                               "supports": supports}
        return n

    P, PS, K, S, when = {}, {}, {}, {}, {}
    for kind, key, (acc, pub, t) in sorted([("rel", q, x) for q, x in REL.items()] + [("10-K", y, x) for y, x in KS.items()], key=lambda x: x[2][1]):
        if kind == "rel":
            P[key] = Filing(a.filings, acc, "EX-99*rows.txt")
            pre = t < "09:30"
            when[key] = (f"accepted {pub} {t} ET, " + ("before the open" if pre else "during the session"),
                         "public before that day's open" if pre else "public before that day's close")
            PS[key] = src(pub, when[key][0], f"Kimberly-Clark {key} earnings release (8-K)", acc,
                          "the income statement, the changes in sales by cause, the adjusted figures, the outlook")
        else:
            K[key] = Filing(a.filings, acc, "10-K__*rows.txt")
            S[key] = src(pub, f"accepted {pub} {t} ET, during the session", f"Kimberly-Clark FY{key} 10-K", acc,
                         "five years of selected financial data, the statements, the segments, the risk factors")

    # ── the 10-Ks' selected data: {10-K: {year: value}} ──
    SEL, ROWS, SH = {}, {}, {}
    for fy, f in K.items():
        n, i = int(fy), f.at(r"^ITEM 6\.")
        ys = range(n, n - 5, -1)
        SEL[fy] = {}
        for key, rx in (("sales", NS), ("gross", GP), ("op", OP)):
            ln, v = f.row(rx, i, i + 40)
            assert len(v) == 5, (fy, key, ln)
            SEL[fy][key], ROWS[fy, key] = dict(zip(ys, v)), ln
        if fy == "2009":                                       # the last 10-K that shows 2008 before its extraordinary loss
            j = f.at(r"^Diluted\(e\)", i)
            ln, v = f.row(r"Income before extraordinary loss", j, j + 3)
        else:
            ln, v = f.row(r"Diluted \|", i, i + 40)
        assert len(v) == 5, (fy, "eps", ln)
        SEL[fy]["eps"], ROWS[fy, "eps"] = dict(zip(ys, v)), ln
        ln, v = f.row(r"Diluted \| [34]\d\d\.\d")
        assert len(v) == 3
        for k, x in enumerate(v):
            SH[n - k, fy] = (x, ln)

    # ── adjusted figures of a release: the quarter's (EPS, operating profit, gross profit) and the year-ago quarter's, None where not adjusted ──
    def tables(f, q):
        """The Q2 2012 format: one As Reported / As Adjusted table per period."""
        qn, y, out = int(q[1]), int(q[3:]), []
        for yy in (y, y - 1):
            i = f.at(rf"^Three Months Ended {END[qn]}, {yy}$", f.at(r"^NON-GAAP RECONCILIATIONS"))
            assert "AsAdjustedNon-GAAP" in f.lines[i + 1], (q, f.lines[i + 1])
            (r1, v1), (r2, v2), (r3, v3) = f.row(GP, i, i + 6), f.row(OP, i, i + 8), f.row(r"Diluted earnings per share(\(a\))? \|", i, i + 18)
            out.append({"gross": v1[-1], "op": v2[-1], "eps": v3[-1], "rows": [r1, r2, r3]})
        return out

    def old_tables(f, q):
        """The older format: lists of the adjusted periods; a quarter it does not list was not adjusted."""
        qn, y = int(q[1]), int(q[3:])
        none = {"gross": None, "op": None, "eps": None, "rows": []}
        if q in ("Q2 2010", "Q3 2010", "Q4 2010"):             # only the year to date is adjusted (the first quarter's charge)
            return dict(none), dict(none)
        i = f.at(r"^EARNINGS SUMMARY")
        e, ev = f.row(r"Adjusted Earnings \|", i, i + 12)
        o, ov = f.row(r"Adjusted Operating Profit \|", f.at(r"^OPERATING PROFIT SUMMARY", i))
        cur, pri = dict(none), dict(none)
        if q == "Q4 2009":                                     # adjusts the year-ago quarter only
            pri.update(eps=ev[1], op=ov[0], rows=[e, o])
        else:
            cur.update(eps=ev[1], op=ov[0], rows=[e, o])
            if qn == 1 and y > 2010:
                pri.update(eps=ev[3], op=ov[1], rows=[e, o])
        return cur, pri

    # ── the years' adjusted figures, each from its own Q4 release ──
    def annual(q):
        f, y = P[q], int(q[3:])
        if y == 2009:                                          # the release adjusts 2008 only
            i = f.at(r"^EARNINGS SUMMARY")
            r, v = f.row(r"Adjusted Earnings \|", i, i + 12)
            i1 = f.at(r"^Twelve Months$", f.at(r"^CONSOLIDATED INCOME STATEMENT"))
            r2, v2 = f.row(r"Net Income Attributable to Kimberly-Clark Corporation\(a\) \| \d\.\d", i1)
            r3, v3 = f.row(OP, i1)
            assert v[3] == 4.13
            return {"eps": v2[0], "row": r2, "op": v3[0], "op_row": r3, "eps_2008": v[3], "row_2008": r}
        if y == 2012:
            i = f.at(rf"^Twelve Months Ended December 31, {y}$", f.at(r"^NON-GAAP RECONCILIATIONS"))
            (r, v), (r2, v2) = f.row(r"Diluted earnings per share \|", i, i + 18), f.row(OP, i, i + 8)
            return {"eps": v[-1], "row": r, "op": v2[-1], "op_row": r2}
        i = f.at(r"^EARNINGS SUMMARY")
        r, v = f.row(r"Adjusted Earnings \|", i, i + 12)
        r2, v2 = f.row(r"Adjusted Operating Profit \|", f.at(r"^OPERATING PROFIT SUMMARY", i))
        return {"eps": v[-1], "row": r, "op": v2[-1], "op_row": r2}
    A = {y: annual(f"Q4 {y}") for y in range(2009, 2013)}
    assert {y: x["eps"] for y, x in A.items()} == {2009: 4.52, 2010: 4.68, 2011: 4.80, 2012: 5.25}
    P["Q4 2009"].quote("Adjusted earnings per share in 2008 exclude charges for strategic cost reductions and an extraordinary loss.")
    P["Q4 2010"].quote("The company has initiated a two-year pulp and tissue restructuring that is expected to cost $280 to $420 million after tax.")
    P["Q3 2012"].quote("Restructuring costs for these actions will be incurred through 2014 and are expected to total $250 to $350 million after tax")
    K["2009"].quote("2007 | 4.13 | 4.09 | 4.11 | 4.08")

    # ── history vintages ──
    OLD = "2000-2004 as reported from continuing operations, the Neenah Paper businesses discontinued"
    PLAN = ("the company's adjusted earnings per share, excluding the strategic cost reduction plan (one plan, authorized in July 2005 and "
            "completed at December 31, 2008) and the other items it lists")
    TWO = "2005-2007 as first published, before the 2009 two-class method recast that takes up to $0.01 a share from the reported figures"
    V10 = "2010 the company's adjusted earnings per share, excluding the first quarter's charge for adopting highly inflationary accounting in Venezuela"
    P11 = "2011 the company's adjusted earnings per share, excluding the pulp and tissue restructuring (one plan with a stated cost and a stated end, December 31, 2012) and a tax charge from a law change in Colombia"
    Y09 = "2009 as reported, severance costs included, as no filing to date prints a figure without them ($4.52)"
    NORM = {
        "2009": f"{OLD}; 2005-2008 {PLAN} ($3.78, $3.90, $4.25, $4.13; as reported $3.31, $3.24, $4.08 and, before the extraordinary loss, $4.05; {TWO}); {Y09}",
        "2010": f"{OLD.replace('2000', '2001')}; 2005-2008 {PLAN} ($3.78, $3.90, $4.25, $4.13; {TWO}); {Y09}; {V10} ($4.68; as reported $4.45)",
        "2011": f"{OLD.replace('2000', '2002')}; 2005-2008 {PLAN} ($3.78, $3.90, $4.25, $4.13; {TWO}); {Y09}; {V10} ($4.68; as reported $4.45); "
                f"{P11} ($4.80; as reported $3.99)",
        "2012": f"{OLD.replace('2000-2004', '2003 and 2004')}; 2005-2008 {PLAN} ($3.78, $3.90, $4.25, $4.13; {TWO}); {Y09}; {V10} ($4.68; as reported $4.45); "
                f"{P11} ($4.80; as reported $3.99); 2012 the same measure, excluding that restructuring and the strategic changes in Western and "
                f"Central Europe (a plan with a stated cost and a stated end, December 31, 2014) ($5.25; as reported $4.42)"}
    OWN = "a global company focused on leading the world in essentials for a better life"
    RISK = {"2009": "The Corporation competes in intensely competitive markets against well-known, branded products and private label products both domestically and internationally.",
            "2010": "We compete in intensely competitive markets against well-known, branded products and low-cost or private label products both domestically and internationally.",
            "2011": "We compete in highly competitive markets against well-known, branded products and low-cost or private label products both domestically and internationally."}
    RISK["2012"] = RISK["2011"]
    COST = {"2009": "Significant increases in prices for raw materials, energy, transportation and other necessary supplies and services could adversely affect the Corporation’s financial results.",
            "2010": "Significant increases in prices for raw materials, energy, transportation and other necessary supplies and services, without corresponding increases in our selling prices, could adversely affect our financial results."}
    COST["2011"] = COST["2012"] = COST["2010"]
    for fy, f in K.items():
        n, yy, pub = int(fy), fy[2:], KS[fy][1]
        ys = range(n - 9, n + 1)
        for t in (OWN, RISK[fy], COST[fy]):
            f.quote(t)
        cyc = [ln for ln in f.lines if re.search("cyclical", ln, re.I)]
        assert all("cyclical nature of these fiber markets" in ln for ln in cyc) and bool(cyc) == (n < 2011), (fy, "cyclical")
        assert not re.search(r"\bcloud\b", f.text, re.I), (fy, "cloud")      # the reading of the CLOUD theme (THEMES_READ)
        lnp, ebt = f.row(r"Income Before Income Taxes.*Equity Interests.*\| 2,")
        lnt, tax = f.row(r"Provision for income taxes \|", f.at(r"^Income Before Income Taxes.*Equity Interests.*\| 2,"))
        lnc, cfo = f.row(r"Cash Provided by Operations \|")
        lnx, cap = f.row(r"Capital spending \| \(")
        lnb, bb = f.row(r"Acquisitions? of common stock for the treasury \| \(")
        i = f.at(r"^By Business Segment")
        pro = "K-C Professional" if fy == "2012" else "K-C Professional & Other"
        groups, grows = [], []
        for name in ("Personal Care", "Consumer Tissue", pro, "Health Care"):
            ln, v = f.row(re.escape(name).replace(r"K\-C", "K[-‑]C") + r" \|", i, i + 12)
            groups.append([name, round(v[0] / 1000, 4), g1(v[1], v[0])])
            grows.append(ln)
        lno, oth = f.row(r"Corporate & Other \|", i, i + 12)
        sales, op = SEL[fy]["sales"][n], A[n]["op"]
        elim = f.row(r"Intersegment sales \|", i, i + 12)[1] if fy == "2009" else [0.0]      # one 10-K shows the eliminations apart
        assert abs(sum(g[1] for g in groups) + (oth[0] + elim[0] - sales) / 1000) < 0.0011, (fy, groups, oth)
        q4 = PS[f"Q4 {fy}"]
        assert facts["sources"][q4]["published"] < pub
        ek = lambda y: max((k for k in SEL if k <= fy and y in SEL[k]["sales"]), default=None)
        eg = lambda y: "2009" if y == 2008 else ek(y)          # 2008 before its extraordinary loss: the FY2009 10-K is the last to show it
        sk = lambda y: max((k for (z, k) in SH if z == y and k <= fy), default=None)
        old = lambda k, y: v08[k][str(y)]
        eps = {y: old("eps_normalized", y) if y < 2008 else A[2009]["eps_2008"] if y == 2008 else A[y]["eps"] for y in ys}
        epsS = {y: old("eps_sources", y) if y < 2008 else PS["Q4 2009"] if y == 2008 else PS[f"Q4 {y}"] for y in ys}
        epsR = {y: v08["rows"]["eps"][str(y)] if y < 2008 else A[2009]["row_2008"] if y == 2008 else A[y]["row"] for y in ys}
        revS = {y: S[ek(y)] if ek(y) else old("revenue_sources", y) for y in ys}
        shS = {y: S[sk(y)] if sk(y) else old("shares_sources", y) for y in ys}
        used = dict.fromkeys([S[fy], q4] + list(revS.values()) + list(shS.values()) + list(epsS.values()))
        tail = "uses 'cyclical' only of its fiber markets" if cyc else "does not use 'cyclical'"
        facts["history_vintages"].append({
            "published": pub, "sources": list(used), "company": "Kimberly-Clark Corporation", "exchange": "NYSE", "symbol": "KMB",
            "business_line": f"health and hygiene products: Personal Care, Consumer Tissue, {pro}, Health Care",
            "fy_label": f"FY{yy}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in ys},
            "eps_normalized": {str(y): eps[y] for y in ys},
            "eps_gaap": {str(y): SEL[eg(y)]["eps"][y] if ek(y) else old("eps_gaap", y) for y in ys},
            "eps_sources": {str(y): epsS[y] for y in ys},
            "revenue_usd_b": {str(y): round(SEL[ek(y)]["sales"][y] / 1000, 4) if ek(y) else old("revenue_usd_b", y) for y in ys},
            "revenue_sources": {str(y): revS[y] for y in ys},
            "diluted_shares_m": {str(y): SH[y, sk(y)][0] if sk(y) else old("diluted_shares_m", y) for y in ys},
            "shares_sources": {str(y): shS[y] for y in ys},
            "pe_window_start": f"{n - 9}-01-01", "op_margins": {fy: mg(op, sales)},
            "prev_fy_op_margin_note": f"FY{yy} {'' if n == 2009 else 'adjusted '}operating profit {M(op)} / net sales {M(sales)} (the Q4 {fy} release)",
            "check_pretax_margin": mg(ebt[0], sales),
            "check_pretax_note": f"FY{yy} income before income taxes and equity interests {M(ebt[0])} / net sales {M(sales)} (the FY{fy} 10-K)",
            "tax_rate": round(-tax[0] / ebt[0], 4),
            "tax_note": f"FY{yy} provision for income taxes {M(-tax[0])} / income before income taxes {M(ebt[0])} (the FY{fy} 10-K)",
            "prev_fy_sales_growth": g1(SEL[fy]["sales"][n - 1], sales),
            "normalization": f"diluted EPS, FY{ys[0]}-FY{n}: {NORM[fy]}", "shares_note": v08["shares_note"],
            "margin_signal_name": v08["margin_signal_name"], "kind": "DURABLE", "kind_text": v08["kind_text"],
            "why": f"'{OWN}' '{RISK[fy]}' '{COST[fy]}' (the FY{fy} 10-K, which {tail}, so DURABLE, label only)",
            "groups": groups, "group_rows": grows + [lno], "groups_basis": f"FY{yy} segment net sales (the FY{fy} 10-K)",
            "fcf_b": round((cfo[0] + cap[0]) / 1000, 3), "fcf_label": f"FY{yy}",
            "fcf_note": f"cash provided by operations {M(cfo[0])} less capital spending {M(-cap[0])} (the FY{fy} 10-K)",
            "cash_return_text": f"acquisitions of common stock for the treasury {M(-bb[0])} in FY{yy}",
            "rows": {"eps": {str(y): epsR[y] for y in ys},
                     "sales": {str(y): ROWS[ek(y), "sales"] if ek(y) else v08["rows"]["sales"][str(y)] for y in ys},
                     "shares": {str(y): SH[y, sk(y)][1] if sk(y) else v08["rows"]["shares"][str(y)] for y in ys},
                     "op": A[n]["op_row"], "ebt": lnp, "tax": lnt, "cfo": lnc, "capex": lnx, "buyback": lnb}})

    # ── quarterly prints ──
    for q, (acc, pub, t) in REL.items():
        f, qn, y = P[q], int(q[1]), int(q[3:])
        i0 = f.at(r"^CONSOLIDATED INCOME STATEMENT")
        rs, s = f.row(NS, i0)
        rg, g = f.row(GP, i0)
        ro, o = f.row(OP, i0)
        rh, h = f.row(EPSROW, i0, i0 + 32)
        j = f.at(r"^PERCENTAGE CHANGE IN NET SALES VERSUS PRIOR YEAR")
        assert f.lines[j + 1].strip() == f"Three Months Ended {END[qn]}, {y}", (q, f.lines[j + 1])
        head = " ".join(f.lines[j + 2:j + 4])
        rc, c = f.row(r"Consolidated \|", j)
        assert c[0] == g1(s[1], s[0]) and round(sum(c[k] for k in ((1, 2, 4, 5, 6) if len(c) == 7 else (1, 2, 3, 4)))) in (round(c[0]) - 1, round(c[0]), round(c[0]) + 1), (q, rc)
        ex, why = 0.0, ""
        if len(c) == 7:                                        # total, organic volume, acquired or restructuring volume, total volume, price, mix, currency
            assert re.search("Organic", head) and (("Acquisition" in head) != ("Restructuring" in head)), (q, head)
            assert abs(c[1] + c[2] - c[3]) <= 1, (q, rc)
            ex = c[2]
            why = "acquired volume" if "Acquisition" in head else "restructuring and divested volume" if "Divestiture" in head else "restructuring volume"
            tab, vol, price, mix, cur = c[0], c[1], c[4], c[5], c[6]
        else:
            assert len(c) == 5 and re.search(r"Volume \| (Net)?Price \| (Mix/)?Other\(\w\) \| Currency", head), (q, head)
            tab, vol, price, mix, cur = c
        new = q >= "Q2 2012" and y == 2012 or y > 2012
        ca, pa = tables(f, q) if new else old_tables(f, q)
        eps, epsp = ca["eps"] if ca["eps"] is not None else h[0], pa["eps"] if pa["eps"] is not None else h[1]
        op, opp = ca["op"] if ca["op"] is not None else o[0], pa["op"] if pa["op"] is not None else o[1]
        gr, grp, gbasis, grow = g[0], g[1], "reported", [rg]
        if new:
            gr, grp, gbasis, grow = ca["gross"], pa["gross"], "adjusted", [rg, ca["rows"][0], pa["rows"][0]]
        elif q == "Q1 2012":                                   # the first release that states an adjusted gross margin, by line item
            f.quote("We also generated a 250 basis point improvement in adjusted gross margin")
            r1, v1 = f.row(r"Cost of products sold \| 35$", i0)
            r2, v2 = f.row(r"Cost of products sold \| 82 \| — \| 82", i0)
            gr, grp, gbasis, grow = g[0] + v1[0], g[1] + v2[2], "adjusted", [rg, r1, r2]
            assert round((gr / s[0] - grp / s[1]) * 1000) == 25
        m = f.at(r"^Average [Dd]iluted")
        rd, d = f.row(r"(Three Months Ended|Average [Dd]iluted( shares)? for [Tt]hree [Mm]onths [Ee]nded) \|", m, m + 3)
        raw = {"sales_m": s[0], "sales_prior_m": s[1], "gross_m": gr, "gross_prior_m": grp, "op_m": op, "op_prior_m": opp, "op_reported_m": o[0],
               "table_total": tab, "volume": vol, "price": price, "mix": mix, "currency": cur, "eps_q": eps, "eps_q_prior": epsp, "dil_sh_m": d[0],
               "acq_exit": ex}
        if gbasis == "adjusted":
            raw["gross_reported_m"] = g[0]
        org = round(tab - cur - ex + 0.0, 1)
        gm, gmp, opm, opmp = mg(gr, s[0]), mg(grp, s[1]), mg(op, s[0]), mg(opp, s[1])
        less = f"{cur:+g} points of currency" + (f" and {ex:+g} of {why}" if ex else "")
        adj = lambda x: "adjusted " if x is not None else ""
        year_ago = "adjusted" if pa["op"] is not None else "reported"
        if ca["eps"] is not None:
            enote = f"adjusted ${eps:.2f} (${h[0]:.2f} as reported) vs {adj(pa['eps'])}${epsp:.2f}" + ("" if pa["eps"] is not None else " as reported")
        else:
            enote = f"${eps:.2f} as reported (the release does not adjust the quarter) vs " + (f"adjusted ${epsp:.2f}" if pa["eps"] is not None else f"${epsp:.2f}")
        pr = {"quarter": q, "fy": y, "q": qn, "published": pub, "source": PS[q], "release": pub, "period": f"{MONTHS[qn]} {y}",
              "release_time": f"8-K {when[q][0]}: {when[q][1]}", "raw": raw,
              "rows": {"sales": rs, "gross": " // ".join(grow), "op": ro, "adjusted_op": " // ".join(ca["rows"][-2:] + pa["rows"][-2:]), "eps": rh,
                       "change": rc, "shares": rd},
              "sales_b": round(s[0] / 1000, 4), "sales_pct": tab, "org_pct": org, "vol_pct": vol, "price_pct": price,
              "gm": gm, "gm_bp": round((gm - gmp) * 100, 1), "opm": opm, "opm_bp": round((opm - opmp) * 100, 1),
              "eps_q": eps, "eps_q_prior": epsp, "diluted_shares_m": d[0], "next_print": f"Q{qn % 4 + 1} {y + (qn == 4)} print",
              "sales_note": f"net sales {M(s[0])} vs {M(s[1])} a year earlier ({tab:+.1f}%)",
              "org_note": f"organic sales {org:+.1f}% (net sales growth less {less}, the release's table: {'organic ' if len(c) == 7 else ''}volume {vol:+g}, "
                          f"price {price:+g}, mix and other {mix:+g} points; in the release's words '{f.quote(ORG[q])}')",
              "margin_note": f"{'adjusted ' if gbasis == 'adjusted' else ''}gross margin {gm:.2f}% ({round((gm - gmp) * 100):+d}bp"
                             + (f"; as reported {M(g[0])}" if gbasis == "adjusted" else "") + f"), {adj(ca['op'])}operating profit {M(op)}, a {opm:.2f}% margin "
                             f"({round((opm - opmp) * 100):+d}bp on the {year_ago} year-ago quarter" + (f"; as reported {M(o[0])})" if ca["op"] is not None else ")"),
              "eps_note": enote}
        if qn == 4:
            i1 = f.at(r"^Twelve Months( Ended ?December 31)?$", f.at(r"^CONSOLIDATED INCOME STATEMENT", i0 + 1))
            (r1, s1), (r2, g2), (r3, o3) = f.row(NS, i1), f.row(GP, i1), f.row(OP, i1)
            r4, e4 = f.row(r"Income [Bb]efore [Ii]ncome [Tt]axes", i1)
            r5, t5 = f.row(r"Provision for income taxes", i1)
            r7, h7 = f.row(EPSROW, i1)
            r6, d6 = f.row(r"(Twelve Months Ended|Average diluted shares for twelve months ended) \|", m)
            ys_, ad, yy = str(y), A[y], str(y)[2:]
            assert s1[0] == SEL[ys_]["sales"][y] and d6[0] == SH[y, ys_][0] and g2[0] == SEL[ys_]["gross"][y] and o3[0] == SEL[ys_]["op"][y]
            assert h7[0] == SEL[ys_]["eps"][y]
            lab = "" if y == 2009 else "adjusted "
            pr["fy_actual"] = {
                "fy": y, "fy_label": f"FY{yy}", "eps": ad["eps"], "eps_gaap": h7[0], "revenue_usd_b": round(s1[0] / 1000, 4), "diluted_shares_m": d6[0],
                "margin": mg(ad["op"], s1[0]), "margin_note": f"FY{yy} {lab}operating profit {M(ad['op'])} / net sales {M(s1[0])} (the {q} release)",
                "pretax_margin": mg(e4[0], s1[0]),
                "pretax_note": f"FY{yy} income before income taxes and equity interests {M(e4[0])} / net sales {M(s1[0])} (the {q} release)",
                "tax_rate": round(-t5[0] / e4[0], 4),
                "tax_note": f"FY{yy} provision for income taxes {M(-t5[0])} / income before income taxes {M(e4[0])} (the {q} release)",
                "sales_growth": g1(s1[1], s1[0]),
                "note": (f"${h7[0]:.2f} as reported (the release prints no figure without the year's severance costs)" if y == 2009 else
                         f"the company's adjusted ${ad['eps']:.2f} (${h7[0]:.2f} as reported)") + f", net sales {M(s1[0])}, {d6[0]}M diluted shares, until the 10-K",
                "rows": [r1, r2, r3, r4, r5, r6, r7, ad["row"], ad["op_row"]]}
        facts["prints"].append(pr)

    # ── guides ──
    def G(kind, q, fy, quote, **kw):
        note = kw.get("note")
        if note:
            P[q].quote(note)
        facts["guides"].append({"kind": kind, "fy": fy, "published": REL[q][1], "source": PS[q], "doc": f"{q} release", "quote": P[q].quote(quote), **kw})
        for v in kw.get("eps_guide", []):
            assert f"{v:.2f}" in quote, (q, quote)
        for v in kw.get("org_pct", []) + kw.get("sales_pct", []):
            assert re.search(rf"\b{v}\b", quote), (q, quote)
    eps_ = lambda q, fy, quote, lo, hi, **kw: G("eps", q, fy, quote, eps_guide=[lo, hi], basis="adjusted", **kw)
    org_ = lambda q, fy, quote, lo, hi: G("fy_org", q, fy, quote, org_pct=[lo, hi])
    sal_ = lambda q, fy, quote, lo, hi: G("fy_sales", q, fy, quote, sales_pct=[lo, hi])
    opw_ = lambda q, fy, quote: G("op_words", q, fy, quote, why="growth in dollars, no margin stated: shown only")
    org_("Q4 2009", 2010, "Organic sales are expected to grow 2 to 3 percent, driven by volume growth of 2 to 3 percent.", 2, 3)
    sal_("Q4 2009", 2010, "Net sales increase of 5 to 6 percent.", 5, 6)
    opw_("Q4 2009", 2010, "Adjusted operating profit growth of 7 to 11 percent.")
    eps_("Q4 2009", 2010, "we expect adjusted earnings per share in 2010 will be in a range of $4.80 to $5.00 per share", 4.80, 5.00)
    org_("Q1 2010", 2010, "Organic sales are expected to grow 3 to 4 percent, up from the previous assumption for growth of 2 to 3 percent.", 3, 4)
    sal_("Q1 2010", 2010, "Net sales increase of 4 to 6 percent versus previous guidance for an increase of 5 to 6 percent.", 4, 6)
    eps_("Q1 2010", 2010, "we are continuing to target adjusted earnings per share in 2010 in a range of $4.80 to $5.00 per share", 4.80, 5.00,
         note="it’s more likely that adjusted EPS will be toward the low end of that range")
    org_("Q2 2010", 2010, "Organic sales are expected to grow 2 to 4 percent compared to the previous assumption for growth of 3 to 4 percent.", 2, 4)
    sal_("Q2 2010", 2010, "Net sales increase of 3 to 5 percent versus previous guidance for an increase of 4 to 6 percent.", 3, 5)
    eps_("Q2 2010", 2010, "we are continuing to target adjusted earnings per share in 2010 in a range of $4.80 to $5.00 per share", 4.80, 5.00,
         note="that adjusted EPS will be toward the low end of that range")
    org_("Q3 2010", 2010, "Organic sales are expected to grow 2 percent versus the previous target range of 2 to 4 percent.", 2, 2)
    sal_("Q3 2010", 2010, "Net sales increase of approximately 3 percent versus previous guidance for an increase of 3 to 5 percent.", 3, 3)
    eps_("Q3 2010", 2010, "Adjusted earnings per share in a range of $4.60 to $4.70, up 2 to 4 percent compared to earnings of $4.52 per share in 2009.", 4.60, 4.70)
    org_("Q4 2010", 2011, "Organic sales are expected to grow 2 to 3 percent.", 2, 3)
    sal_("Q4 2010", 2011, "Net sales increase of approximately 3 to 4 percent.", 3, 4)
    opw_("Q4 2010", 2011, "Adjusted operating profit growth of 3 to 5 percent, while adjusted gross profit is expected to grow at a faster rate.")
    eps_("Q4 2010", 2011, "Adjusted earnings per share in 2011 are expected to be $4.90 to $5.05, up 5 to 8 percent compared to 2010.", 4.90, 5.05)
    org_("Q1 2011", 2011, "Organic sales are expected to grow 2 to 4 percent versus the previous target range of 2 to 3 percent.", 2, 4)
    sal_("Q1 2011", 2011, "Net sales increase of approximately 4 to 6 percent versus previous guidance for an increase of 3 to 4 percent.", 4, 6)
    eps_("Q1 2011", 2011, "Adjusted earnings per share in 2011 are now expected to be $4.80 to $5.05", 4.80, 5.05)
    org_("Q2 2011", 2011, "The company continues to expect that organic sales will grow 2 to 4 percent.", 2, 4)
    sal_("Q2 2011", 2011, "Net sales increase of approximately 5 to 7 percent versus previous guidance for an increase of 4 to 6 percent.", 5, 7)
    eps_("Q2 2011", 2011, "earnings per share in a range of $4.80 to $5.05 for 2011", 4.80, 5.05,
         note="it’s more likely that 2011 adjusted earnings per share will be in the lower half of our guidance range")
    org_("Q3 2011", 2011, "The company expects that organic sales will grow 2 to 3 percent (previous assumption 2 to 4 percent).", 2, 3)
    sal_("Q3 2011", 2011, "Net sales increase of approximately 4 to 6 percent versus previous guidance of an increase of 5 to 7 percent.", 4, 6)
    eps_("Q3 2011", 2011, "The company is now targeting 2011 adjusted earnings per share in a range of $4.80 to $4.90.", 4.80, 4.90)
    org_("Q4 2011", 2012, "Organic sales are expected to grow 3 to 4 percent.", 3, 4)
    sal_("Q4 2011", 2012, "Net sales increase of 0 to 1 percent.", 0, 1)
    opw_("Q4 2011", 2012, "Adjusted operating profit growth of 3 to 6 percent, while adjusted gross profit is expected to grow at a faster rate.")
    eps_("Q4 2011", 2012, "Adjusted earnings per share in 2012 are expected to be $5.00 to $5.15, up 4 to 7 percent compared to 2011.", 5.00, 5.15)
    P["Q1 2012"].quote("The company reconfirmed its key planning and guidance assumptions for full-year 2012")
    eps_("Q1 2012", 2012, "Adjusted earnings per share in 2012 are anticipated to be $5.00 to $5.15, consistent with the company's previous expectations.", 5.00, 5.15)
    org_("Q2 2012", 2012, "Organic net sales are expected to grow 4 to 5 percent compared to the prior assumption of 3 to 4 percent.", 4, 5)
    sal_("Q2 2012", 2012, "Net sales increase of 0 to 1 percent, consistent with previous expectations.", 0, 1)
    eps_("Q2 2012", 2012, "Adjusted earnings per share in 2012 are anticipated to be $5.05 to $5.20 versus the company's previous target of $5.00 to $5.15.", 5.05, 5.20)
    eps_("Q3 2012", 2012, "Adjusted earnings per share in 2012 are anticipated to be $5.15 to $5.25 versus the company's previous target of $5.05 to $5.20.", 5.15, 5.25)
    org_("Q4 2012", 2013, "Organic sales are expected to grow 3 to 5 percent.", 3, 5)
    sal_("Q4 2012", 2013, "Net sales increase of 0 to 3 percent.", 0, 3)
    opw_("Q4 2012", 2013, "Adjusted operating profit growth of 3 to 6 percent.")
    eps_("Q4 2012", 2013, "Adjusted earnings per share in 2013 are expected to be $5.50 to $5.65, up 5 to 8 percent compared to 2012.", 5.50, 5.65)
    eps_("Q1 2013", 2013, "Adjusted earnings per share in 2013 are anticipated to be $5.60 to $5.75 versus the company's previous target of $5.50 to $5.65.", 5.60, 5.75)
    eps_("Q2 2013", 2013, "The company continues to target adjusted earnings per share in a range of $5.60 to $5.75.", 5.60, 5.75,
         note="it is less likely that adjusted earnings per share will be in the upper half of the range")
    eps_("Q3 2013", 2013, "Adjusted earnings per share are expected to be $5.65 to $5.75 in 2013, up 8 to 10 percent compared to adjusted earnings per share of $5.25 in 2012.", 5.65, 5.75)

    # ── dividends: the quarterly rate from the first filing read that states it ──
    for q, r, rx in (("Q1 2010", 0.66, r"Cash Dividends Declared Per Share \| \.66"), ("Q4 2010", 0.70, None),
                     ("Q1 2012", 0.74, r"Cash Dividends Declared Per Share \| 0\.74"), ("Q1 2013", 0.81, r"Cash Dividends Declared \| 0\.81")):
        if rx:
            ln, v = P[q].row(rx)
            assert v[0] == r
            note = f"${r:.2f} a quarter, ${r * 4:.2f} a year: three months '{ln}'"
        else:
            note = f"${r:.2f} a quarter, ${r * 4:.2f} a year: '" + P[q].quote(
                "The company’s Board of Directors has approved a 6 percent increase in the quarterly dividend, taking the dividend to 70 cents per share, up from 66 cents per share in 2010.") + "'"
        facts["dividends"].append({"published": REL[q][1], "quarterly": r, "source": PS[q], "note": note})

    facts["_doc"] = ("Point-in-time fact sheet for KMB retrospectives (retro/build_kmb.py): Kimberly-Clark Corporation (NYSE: KMB). Generated by "
                     "retro/generators/kmb/gen_kmb.py (2008-2009) and gen_kmb_2010.py (2010-2013) from the company's SEC filings; do not edit by hand.")
    for k in LISTS:
        ds = [x["published"] for x in facts[k]]
        assert ds == sorted(ds), (k, "out of date order")
    assert base_of(facts)[1] == BASE_SHA
    txt = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
    if a.check:
        print("sheet on disk identical:", disk == txt)
        raise SystemExit(0 if disk == txt else 1)
    with open(a.sheet, "w", encoding="utf-8") as fh:
        fh.write(txt)
    with open(os.path.join(a.filings, "checklist_kmb_2010.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print({k: len(facts[k]) for k in ("prints", "history_vintages", "guides", "sources", "dividends")}, sum(map(len, CHECK.values())), "strings")
    for p in facts["prints"][10:]:
        print(p["quarter"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm"], p["gm_bp"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
    for v in facts["history_vintages"][3:]:
        print(v["fy_label"], v["eps_normalized"], v["eps_gaap"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"], v["op_margins"], v["cash_return_text"])


if __name__ == "__main__":
    main()
