#!/usr/bin/env python3
"""
Extend retro/facts/KMB.json with 2018-2021 from Kimberly-Clark Corporation's own SEC filings (CIK 55785).

    python3 -I retro/generators/kmb/gen_kmb_2018.py --filings <dir> [--sheet retro/facts/KMB.json] [--check]

<dir> is the edgar.py download folder with the 8-Ks and 10-Ks of 2018-01-01 to 2021-12-31 (retro/README.md, "KMB 2018-2021", lists the
commands). The sibling of gen_kmb_2014.py: every fact published before 2018-01-01 is asserted unchanged (BASE_SHA), the facts of 2018-2021
are appended in date order. Every figure is read from its own labelled row (kept in the fact), every rate and margin is computed here and
again by the builder, every quotation is asserted verbatim and written to <dir>/checklist_kmb_2018.json for retro/tools/verbatim.py.
--check compares with the sheet on disk and writes nothing.

New in these years (retro/README.md, "KMB 2018-2021"): the 8-K of 2018-02-22 recasting 2014-2017 (pension costs, dispenser costs) is a
history vintage of its own; the 2018 quarters are set against the recast year-ago quarters, which their releases show as reported; the
outlook for 2020 withdrawn on 2020-04-22 ('withdrawn'); EV and CRYPTO read on the 10-Ks in force when they go live.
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

START = "2018-01-01"
BASE_SHA = "e862e7b3fe0aff4c78ddf58815afdf414b3139c6407df93d315e878dc08ecebe"      # the 2008-2017 facts (everything but _doc)
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "listings", "distributions", "spin_off_updates")


def base_of(facts):
    """The sheet's facts published before START, and their hash."""
    f = json.loads(json.dumps(facts))
    f["sources"] = {k: v for k, v in f["sources"].items() if v["published"] < START}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] < START]
    h = {k: v for k, v in f.items() if k != "_doc"}
    return f, hashlib.sha256(json.dumps(h, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


A_ = "0000055785-"
REL = {"Q4 2017": (A_ + "18-000005", "2018-01-23", "08:25"), "Q1 2018": (A_ + "18-000027", "2018-04-23", "08:53"),
       "Q2 2018": (A_ + "18-000049", "2018-07-24", "08:31"), "Q3 2018": (A_ + "18-000066", "2018-10-22", "08:30"),
       "Q4 2018": (A_ + "19-000004", "2019-01-23", "08:29"), "Q1 2019": (A_ + "19-000030", "2019-04-22", "09:05"),
       "Q2 2019": (A_ + "19-000062", "2019-07-23", "08:56"), "Q3 2019": (A_ + "19-000083", "2019-10-22", "08:53"),
       "Q4 2019": (A_ + "20-000007", "2020-01-23", "08:51"), "Q1 2020": (A_ + "20-000032", "2020-04-22", "08:35"),
       "Q2 2020": (A_ + "20-000052", "2020-07-23", "08:29"), "Q3 2020": (A_ + "20-000071", "2020-10-22", "08:29"),
       "Q4 2020": (A_ + "21-000007", "2021-01-25", "08:36"), "Q1 2021": (A_ + "21-000034", "2021-04-23", "08:09"),
       "Q2 2021": (A_ + "21-000072", "2021-07-23", "08:34"), "Q3 2021": (A_ + "21-000088", "2021-10-25", "08:06")}
# (accession, date it counts from, time, and the filing day where that is earlier)
KS = {"2017": (A_ + "18-000014", "2018-02-08", "10:52"), "2018": (A_ + "19-000013", "2019-02-07", "10:35"),
      "2019": (A_ + "20-000016", "2020-02-14", "16:28", "2020-02-13"), "2020": (A_ + "21-000016", "2021-02-11", "13:31")}
EK = {"recast": (A_ + "18-000018", "2018-02-22", "15:24")}
ORG = {"Q4 2017": "Organic sales fell about 1 percent", "Q1 2018": "Organic sales rose 2 percent", "Q2 2018": "organic sales were even year-on-year",
       "Q3 2018": "organic sales increased 1 percent", "Q4 2018": "organic sales increased 3 percent", "Q1 2019": "organic sales increased 3 percent",
       "Q2 2019": "Organic sales increased 5 percent", "Q3 2019": "Organic sales increased 4 percent", "Q4 2019": "organic sales increased 3 percent",
       "Q1 2020": "organic sales growth of 11 percent", "Q2 2020": "organic sales growth of 4 percent", "Q3 2020": "organic sales growth of 3 percent",
       "Q4 2020": "organic sales growth of 5 percent", "Q1 2021": "an organic sales decline of 8 percent",
       "Q2 2021": "an organic sales decline of 3 percent", "Q3 2021": "an organic sales increase of 4 percent"}
MONTHS = {1: "January - March", 2: "April - June", 3: "July - September", 4: "October - December"}
END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
NS, GP, OP = r"Net [Ss]ales \|", r"Gross [Pp]rofit \|", r"Operating [Pp]rofit \|"
EPSALL = r"Diluted [Ee]arnings [Pp]er [Ss]hare(\(a\))? \|"
SEG = ("Personal Care", "Consumer Tissue", "K-C Professional")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--sheet", default=os.path.join(HERE, "..", "..", "facts", "KMB.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    disk = open(a.sheet, encoding="utf-8").read()
    facts, sha = base_of(json.loads(disk))
    assert sha == BASE_SHA, ("a fact of 2008-2017 changed", sha)
    assert len(facts["sources"]) == 67
    v0 = facts["history_vintages"][-1]
    src_no = [len(facts["sources"])]

    def src(published, filed, title, acc, supports):
        src_no[0] += 1
        n = f"KC{src_no[0]}"
        facts["sources"][n] = {"published": published, "filed": filed, "title": title, "url": URL.format(nodash=acc.replace("-", ""), acc=acc),
                               "supports": supports}
        return n

    P, PS, K, S, when = {}, {}, {}, {}, {}
    for kind, key, x in sorted([("rel", q, x) for q, x in REL.items()] + [("10-K", y, x) for y, x in KS.items()]
                               + [("8-K", k, x) for k, x in EK.items()], key=lambda z: (z[2][1], z[2][2])):
        acc, pub, t = x[:3]
        pre = t < "09:30"
        acc_txt = (f"accepted {x[3]} {t} ET, after the close: counts from {pub}" if len(x) > 3 else
                   f"accepted {pub} {t} ET, " + ("before the open" if pre else "during the session"))
        assert (len(x) > 3) == (t >= "16:00")
        if kind == "rel":
            assert pre
            P[key] = Filing(a.filings, acc, "EX-99*rows.txt")
            when[key] = (acc_txt, "public before that day's open")
            PS[key] = src(pub, acc_txt, f"Kimberly-Clark {key} earnings release (8-K)", acc,
                          "the income statement, the changes in sales by cause, the adjusted figures, the outlook")
        elif kind == "10-K":
            K[key] = Filing(a.filings, acc, "10-K__*rows.txt")
            S[key] = src(pub, acc_txt, f"Kimberly-Clark FY{key} 10-K", acc,
                         "five years of selected financial data, the statements, the segments, the risk factors")
        else:
            RT, RI, RS = (Filing(a.filings, acc, p) for p in ("8-K__*rows.txt", "EX-99.1__*rows.txt", "EX-99.2__*rows.txt"))
            RSRC = src(pub, acc_txt, "Kimberly-Clark 8-K of 2018-02-22 (Item 8.01)", acc,
                       "2014-2017 income statements and segments recast for pension costs and the classification of dispenser costs")

    # ── the 10-Ks' selected data: {10-K: {year: value}}; EPS as reported, from continuing operations where the 10-K shows them ──
    SEL, ROWS, SH = {}, {}, {}
    for fy, f in K.items():
        n, i = int(fy), f.at(r"^ITEM 6\.")
        ys = range(n, n - 5, -1)
        SEL[fy] = {}
        for key, rx in (("sales", NS), ("gross", GP), ("op", OP)):
            ln, v = f.row(rx, i, i + 40)
            assert len(v) == 5, (fy, key, ln)
            SEL[fy][key], ROWS[fy, key] = dict(zip(ys, v)), ln
        if n >= 2019:
            ln, v = f.row(r"Diluted \|", i, i + 40)
        else:
            j = f.at(r"^Diluted$", i)
            ln, v = f.row(r"Continuing operations \|", j, j + 2)
        assert len(v) == 5, (fy, "eps", ln)
        SEL[fy]["eps"], ROWS[fy, "eps"] = dict(zip(ys, v)), ln
        ln, v = f.row(r"Diluted \| [34]\d\d\.\d")
        assert len(v) == 3
        for k, x in enumerate(v):
            SH[n - k, fy] = (x, ln)

    # ── the recast 8-K: 2014-2017 with pension costs out of operating profit and dispenser costs in cost of products sold ──
    RC = {}
    for y in range(2014, 2018):
        i = RI.at(rf"^FOR THE YEAR ENDED DECEMBER 31, {y}")
        (r1, s), (r2, o) = RI.row(NS, i, i + 14), RI.row(OP, i, i + 14)
        assert s[0] + s[1] == s[2] == SEL["2018"]["sales"][y] and s[0] == SEL["2017"]["sales"][y] and o[0] == SEL["2017"]["op"][y] and o[2] == SEL["2018"]["op"][y]
        assert SEL["2017"]["eps"][y] == SEL["2018"]["eps"][y]                       # no earnings per share figure moves
        RC[y] = (s[2], r1)
    RT.quote("The recast has no impact on Kimberly-Clark's earnings or earnings per share in any period.")
    r0, q17 = RS.row(r"TOTAL NET SALES \|")
    i = RS.at(r"^2017 \| 2016 \| 2015 \| 2014")
    RG = {nm: RS.row(re.escape(nm).replace(r"K\-C", "K[-‑]C") + r" \|", i) for nm in (*SEG, "Corporate & Other")}
    i17 = RI.at(r"^FOR THE YEAR ENDED DECEMBER 31, 2017")
    (rse, rce), (rst, rct) = RI.row(r"Income Before Income Taxes and Equity Interests \|", i17), RI.row(r"Provision for income taxes \|", i17)

    # ── adjusted figures of a release's table for one period, None where it has none (nothing was adjusted) ──
    def table(q, head):
        f = P[q]
        i0 = f.at(r"^NON-GAAP RECONCILIATIONS")
        hit = [i for i, ln in enumerate(f.lines[i0:], i0) if ln.strip() == head and re.search(r"As ?Adjusted", f.lines[i + 1])]
        if not hit:
            return None
        i = hit[0]
        e = next(j for j in range(i + 2, i + 40) if re.match(r"(\w+ Months Ended|Non-GAAP financial|Unaudited|\(a\))", f.lines[j]))
        r2, v2 = f.row(OP, i, e)
        r3, v3 = f.row(EPSALL, i, e)
        if any(re.match(GP, ln) for ln in f.lines[i:e]):
            r1, v1 = f.row(GP, i, e)
        else:                                                  # the items adjusted leave gross profit alone
            r1, v1 = None, [None]
        return {"gross": v1[-1], "op": v2[-1], "eps": v3[-1], "gross_r": v1[0], "op_r": v2[0], "eps_r": v3[0], "rows": [r for r in (r1, r2, r3) if r],
                "eps_row": r3, "op_row": r2}

    # ── the years' adjusted figures, each from its own Q4 release; the next release or 10-K prints the same ──
    A = {y: table(f"Q4 {y}", f"Twelve Months Ended December 31, {y}") for y in range(2017, 2021)}
    assert {y: x["eps"] for y, x in A.items()} == {2017: 6.23, 2018: 6.61, 2019: 6.89, 2020: 7.74}
    for y in range(2018, 2021):
        assert table(f"Q4 {y}", f"Twelve Months Ended December 31, {y - 1}")["eps"] == A[y - 1]["eps"]
    for y in range(2017, 2021):
        vals = [K[str(y)].row(EPSALL, 0, None, k)[1] for k in (0, 1)]
        assert vals[0][:2] == [A[y]["eps_r"], SEL[str(y)]["eps"][y - 1]] and vals[1][-1] == A[y]["eps"], (y, vals)
    P["Q4 2017"].quote("making the total expected restructuring charges $1,700 to $1,900 million pre-tax ($1,350 to $1,500 million after-tax)")
    P["Q4 2017"].quote("The company will exclude the restructuring charges when it reports adjusted results in future periods.")
    for q in ("Q4 2018", "Q4 2019"):
        P[q].quote("by the end of 2020")
    P["Q4 2020"].quote("The restructuring is expected to be completed in 2021. Total restructuring charges are anticipated to be $2,000 to $2,100 million pre-tax")

    # ── history vintages ──
    P08 = ("2008 the company's adjusted earnings per share, excluding the strategic cost reduction plan (one plan, authorized in July 2005 and "
           "completed at December 31, 2008) and the other items it lists ($4.13)")
    T09 = "2009 as reported, severance costs included, as no filing to date prints a figure without them ($4.52)"
    T10 = ("2010 the company's adjusted earnings per share, excluding the first quarter's charge for adopting highly inflationary accounting in "
           "Venezuela ($4.68)")
    T11 = ("2011 {}, excluding the pulp and tissue restructuring and a tax charge from a law change in Colombia ($4.80); 2012 the same "
           "measure, excluding that restructuring and the strategic changes in Western and Central Europe ($5.25)")
    SAME, ADJ = "the same measure", "the company's adjusted earnings per share"
    HC = ("every year to 2012 with the health care business, as no filing to date prints one of them adjusted and without that business (as "
          "reported from continuing operations: {}2011 $3.52, 2012 $3.91)")
    C13 = ("2013 the company's adjusted earnings per share from continuing operations, the health care business out, excluding the European "
           "strategic changes and a charge for the devaluation of the Venezuelan bolivar ($5.24; as reported $5.01)")
    C14 = ("2014 the same measure, excluding also the 2014 Organization Restructuring (a plan with a stated cost and a stated end, the end of "
           "2016), a remeasurement charge in Venezuela and a regulatory dispute in the Middle East ($5.51; as reported $3.91)")
    C15 = ("2015 the same measure, excluding pension settlement charges, charges related to the Venezuelan operations, the 2014 Organization "
           "Restructuring, a restructuring in Turkey and an adjustment of uncertain tax positions ($5.76; as reported $2.77)")
    C16 = ("2016 the same measure, excluding the 2014 Organization Restructuring and an adjustment related to the Venezuelan operations ($6.03; "
           "as reported $5.99)")
    C17 = "2017 the same measure, excluding the net benefit of U.S. tax reform and related matters ($6.23; as reported $6.40)"
    C18 = ("2018 the same measure, excluding the 2018 Global Restructuring Program (a plan with a stated cost and a stated end, {}) and the "
           "net charge of U.S. tax reform related matters ($6.61; as reported $4.03)")
    C19 = "2019 the same measure, excluding that program and a gain on the sale of a former plant's property ($6.89; as reported $6.24)"
    C20 = ("2020 the same measure, excluding that program, costs of the acquisition of Softex Indonesia and business tax credits in Brazil ($7.74; "
           "as reported $6.87)")
    G10, E20, E21 = "2010 $4.11, ", "the end of 2020", "in 2021, first the end of 2020"
    NORM = {"2017": [P08, T09, T10, T11.format(SAME), HC.format(G10), C13, C14, C15, C16, C17],
            "2018": [T09, T10, T11.format(SAME), HC.format(G10), C13, C14, C15, C16, C17, C18.format(E20)],
            "2019": [T10, T11.format(SAME), HC.format(G10), C13, C14, C15, C16, C17, C18.format(E20), C19],
            "2020": [T11.format(ADJ), HC.format(""), C13, C14, C15, C16, C17, C18.format(E21), C19, C20]}
    NORM["recast"] = NORM["2017"]
    OWN = "a global company focused on leading the world in essentials for a better life"
    RISK = ("We operate in highly competitive domestic and international markets against well-known, branded products and low-cost or private "
            "label products.")
    COST = ("Significant increases in prices for raw materials, energy, transportation or other necessary supplies or services, without "
            "corresponding increases in our selling prices, could adversely affect our financial results.")
    CH1, CH2 = "as well as through other distributors and e-commerce", "a growing e-commerce marketplace"
    CH3 = "E-commerce potentially intensifies competition by simplifying distribution and lowering barriers to entry."
    EN = "Our manufacturing operations utilize electricity, natural gas and petroleum-based fuels."

    def reads(fy):
        """The reading of the themes live from 2015 on the 10-K's own words (THEMES_READ in the builder)."""
        f = K[fy]
        for t in (CH1, CH2, EN) + ((CH3,) if fy != "2017" else ()):
            f.quote(t)
        assert not re.search(r"\bstreaming\b|electric vehicle|electric car|crypto|bitcoin|blockchain", f.text, re.I), (fy, "a theme word")
        cl = [len(re.findall(rx, f.text, re.I)) for rx in (r"\bcloud\b", r"costs of implementing a cloud computing service arrangement")]
        assert cl == ([0, 0] if fy == "2017" else [1, 1]), (fy, cl, "cloud: an accounting standard's name only")
        r = {"ECOMMERCE": f"out of scope, a sales channel for goods Kimberly-Clark makes, not a shop, mall or distributor it runs: household products "
                          f"are sold to retailers '{CH1}', and '{CH2}' is named among the uncertainties of its competitive strategy"
                          + (f" ('{CH3}')" if fy != "2017" else "") + f" (the FY{fy} 10-K)",
             "STREAMING": f"out of scope: the FY{fy} 10-K does not use the word",
             "ENERGY_TRANSITION": f"out of scope, a buyer of energy with no oil, gas or coal reserves: '{EN}' (the FY{fy} 10-K)"}
        if fy != "2017":                                       # the vintages in force from the day each theme goes live
            r["EV"] = f"out of scope, no maker of vehicles, car parts or fuel: the FY{fy} 10-K does not mention electric vehicles"
        if fy in ("2019", "2020"):
            r["CRYPTO"] = f"out of scope, no payments, banking or exchange business: the FY{fy} 10-K does not mention cryptocurrency or blockchain"
        return r

    def vintage(pub, fy, sources, **kw):
        n = int(fy)
        ys = range(n - 9, n + 1)
        prev = facts["history_vintages"][-1]
        v = {"published": pub, "sources": sources, "company": "Kimberly-Clark Corporation", "exchange": "NYSE", "symbol": "KMB", **kw}
        for k in ("eps_normalized", "eps_gaap", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"):
            v[k] = {str(y): v[k][y] if y in v[k] else prev[k][str(y)] for y in ys}
        v["rows"] = dict(v["rows"], **{k: {str(y): v["rows"][k][y] if y in v["rows"][k] else prev["rows"][k][str(y)] for y in ys}
                                       for k in ("eps", "sales", "shares")})
        v["fiscal_year_ends"] = {str(y): f"{y}-12-31" for y in ys}
        v["sources"] = list(dict.fromkeys(sources + list(v["revenue_sources"].values()) + list(v["shares_sources"].values())
                                          + list(v["eps_sources"].values())))
        v.update(pe_window_start=f"{n - 9}-01-01", shares_note=v0["shares_note"], margin_signal_name=v0["margin_signal_name"], kind="DURABLE",
                 kind_text=v0["kind_text"])
        facts["history_vintages"].append(v)

    def groups_of(rows, sales, oth):
        gs = [[nm, round(c / 1000, 4), g1(p, c)] for nm, c, p in rows]
        assert abs(sum(g[1] for g in gs) + (oth - sales) / 1000) < 0.0011, (gs, oth, sales)
        return gs
    for key in ("2017", "recast", "2018", "2019", "2020"):
        fy = "2017" if key == "recast" else key
        f, n, yy, pub = K[fy], int(fy), fy[2:], KS[fy][1] if key != "recast" else EK["recast"][1]
        for t in (OWN, RISK, COST):
            f.quote(t)
        assert not re.search("cyclical", f.text, re.I), (fy, "cyclical")
        lnc, cfo = f.row(r"Cash Provided by Operations \|")
        lnx, cap = f.row(r"Capital spending \| \(")
        lnb, bb = f.row(r"Acquisitions? of common stock for the treasury \| \(")
        q4, doc = PS[f"Q4 {fy}"], f"the FY{fy} 10-K"
        assert facts["sources"][q4]["published"] < pub
        common = dict(
            fy_label=f"FY{yy}", op_margins={fy: mg(A[n]["op"], SEL[fy]["sales"][n])},
            normalization=f"diluted EPS, FY{n - 9}-FY{n}: {'; '.join(NORM[key])}",
            why=f"'{OWN}' '{RISK}' '{COST}' (the FY{fy} 10-K, which does not use 'cyclical', so DURABLE, label only)", theme_reads=reads(fy),
            fcf_b=round((cfo[0] + cap[0]) / 1000, 3), fcf_label=f"FY{yy}",
            fcf_note=f"cash provided by operations {M(cfo[0])} less capital spending {M(-cap[0])} (the FY{fy} 10-K)",
            cash_return_text=f"acquisitions of common stock for the treasury {M(-bb[0])} in FY{yy}",
            business_line="health and hygiene products: " + ", ".join(SEG),
            prev_fy_op_margin_note=f"FY{yy} adjusted operating profit {M(A[n]['op'])} / net sales {M(SEL[fy]['sales'][n])} (the Q4 {fy} release"
                                   + ("; before the recast of 2018-02-22, as no filing to date prints the adjusted figure on the new basis)" if key == "recast" else ")"))
        rows = {"op": A[n]["op_row"], "cfo": lnc, "capex": lnx, "buyback": lnb}
        if key == "recast":
            ys, doc, sales = range(2014, 2018), "the 8-K of 2018-02-22", RC[2017][0]
            vintage(pub, fy, [RSRC, S[fy], q4], eps_normalized={}, eps_gaap={}, eps_sources={},
                    revenue_usd_b={y: round(RC[y][0] / 1000, 4) for y in ys}, revenue_sources={y: RSRC for y in ys}, diluted_shares_m={}, shares_sources={},
                    check_pretax_margin=mg(rce[2], sales), tax_rate=round(-rct[2] / rce[2], 4),
                    check_pretax_note=f"FY{yy} income before income taxes and equity interests {M(rce[2])} / net sales {M(sales)} ({doc})",
                    tax_note=f"FY{yy} provision for income taxes {M(-rct[2])} / income before income taxes {M(rce[2])} ({doc})",
                    prev_fy_sales_growth=g1(RC[2016][0], sales),
                    groups=groups_of([(nm, RG[nm][1][0], RG[nm][1][1]) for nm in SEG], sales, RG["Corporate & Other"][1][0]),
                    group_rows=[RG[nm][0] for nm in RG], groups_basis=f"FY{yy} segment net sales as recast ({doc})",
                    rows={**rows, "ebt": rse, "tax": rst, "eps": {}, "sales": {y: RC[y][1] for y in ys}, "shares": {}}, **common)
            continue
        ex = r"Income Before Income Taxes and Equity Interests \| [\d,]+ \| [\d,]+ \| [\d,]+$"
        lnp, ebt = f.row(ex)
        lnt, tax = f.row(r"Provision for income taxes \|", f.at("^" + ex))
        i = f.at(r"^Personal Care \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        gr, grows = [], []
        for nm in SEG:
            ln, v = f.row(re.escape(nm).replace(r"K\-C", "K[-‑]C") + r" \|", i, i + 6)
            assert len(v) == 3, (fy, ln)
            gr.append((nm, v[0], v[1]))
            grows.append(ln)
        lno, oth = f.row(r"Corporate & Other \|", i, i + 6)
        own, sales = range(n - 4, n + 1), SEL[fy]["sales"][n]
        what = "income before income taxes"
        vintage(pub, fy, [S[fy], q4],
                eps_normalized={n: A[n]["eps"]}, eps_gaap={y: SEL[fy]["eps"][y] for y in own}, eps_sources={n: q4},
                revenue_usd_b={y: round(SEL[fy]["sales"][y] / 1000, 4) for y in own}, revenue_sources={y: S[fy] for y in own},
                diluted_shares_m={y: SH[y, fy][0] for y in range(n - 2, n + 1)}, shares_sources={y: S[fy] for y in range(n - 2, n + 1)},
                check_pretax_margin=mg(ebt[0], sales), tax_rate=round(-tax[0] / ebt[0], 4),
                check_pretax_note=f"FY{yy} {what} and equity interests {M(ebt[0])} / net sales {M(sales)} ({doc})",
                tax_note=f"FY{yy} provision for income taxes {M(-tax[0])} / {what} {M(ebt[0])} ({doc})",
                prev_fy_sales_growth=g1(SEL[fy]["sales"][n - 1], sales), groups=groups_of(gr, sales, oth[0]), group_rows=grows + [lno],
                groups_basis=f"FY{yy} segment net sales ({doc})",
                rows={**rows, "ebt": lnp, "tax": lnt, "eps": {n: A[n]["eps_row"]}, "sales": {y: ROWS[fy, "sales"] for y in own},
                      "shares": {y: SH[y, fy][1] for y in range(n - 2, n + 1)}}, **common)

    # ── quarterly prints ──
    for q, (acc, pub, t) in REL.items():
        f, qn, y = P[q], int(q[1]), int(q[3:])
        i0 = f.at(r"^CONSOLIDATED INCOME STATEMENT")
        (rs, s), (rg, g), (ro, o) = f.row(NS, i0), f.row(GP, i0), f.row(OP, i0)
        if y == 2018:
            assert s[1] == q17[4 - qn], (q, "the year-ago quarter as the 8-K of 2018-02-22 recasts it")
        j = f.at(r"^PERCENTAGE CHANGE IN NET SALES VERSUS PRIOR YEAR")
        assert f.lines[j + 1].strip() == f"Three Months Ended {END[qn]}, {y}", (q, f.lines[j + 1])
        head = f.lines[j + 2]
        ccol, c = f.row(r"TOTAL CONSOLIDATED \|", j)
        m = re.match(r"Total\(a\) \| Volume \| NetPrice \| Mix/Other \| (?:(Acquisition|Exited ?Businesses|Acquisition/Exited Businesses)(?:\(b\))? \| )?Currency \| Organic\([bc]\)$", head)
        assert m and len(c) == (7 if m.group(1) else 6), (q, head)
        sp = g1(s[1], s[0]) + 0.0                              # the table prints whole points; its total is only asserted
        tot, vol, price, mix = c[:4]
        ex, cur, orgcol = (c[4] if m.group(1) else 0.0), c[-2], c[-1]
        assert abs(tot - sp) <= 0.5 + 1e-9 and abs(vol + price + mix + ex + cur - tot) <= 1, (q, ccol, sp)
        org = round(sp - cur - ex + 0.0, 1)
        assert abs(orgcol - org) < 1.01, (q, ccol, org)
        ca, pa = table(q, f"Three Months Ended {END[qn]}, {y}"), table(q, f"Three Months Ended {END[qn]}, {y - 1}")
        assert ca and (pa is None) == (y == 2018 and qn < 4), (q, "adjusted tables")
        rh, h = f.row(r"Diluted \| \d\.\d\d \|", i0, i0 + 32)
        for tb, k in ((ca, 0), (pa, 1)):
            assert tb is None or (tb["gross_r"] in (None, g[k]) and (tb["op_r"], tb["eps_r"]) == (o[k], h[k])), (q, k)
        pick = lambda tb, key, rep: rep if tb is None or tb[key] is None else tb[key]
        gr, grp, op, opp = pick(ca, "gross", g[0]), pick(pa, "gross", g[1]), ca["op"], pick(pa, "op", o[1])
        eps, epsp = ca["eps"], pick(pa, "eps", h[1])
        mi = f.at(r"^Average [Dd]iluted")
        rd, d = f.row(r"Average diluted shares for three months ended \|", mi, mi + 3)
        raw = {"sales_m": s[0], "sales_prior_m": s[1], "gross_m": gr, "gross_prior_m": grp, "op_m": op, "op_prior_m": opp, "op_reported_m": o[0],
               "table_total": sp, "volume": vol, "price": price, "mix": mix, "currency": cur, "eps_q": eps, "eps_q_prior": epsp, "dil_sh_m": d[0],
               "acq_exit": ex, "gross_reported_m": g[0]}
        gm, gmp, opm, opmp = mg(gr, s[0]), mg(grp, s[1]), mg(op, s[0]), mg(opp, s[1])
        exn = {"Q4 2020": "the acquisition of Softex Indonesia", "Q1 2021": "the acquisition of Softex Indonesia"}.get(
            q, "the acquisition of Softex Indonesia and the businesses exited")
        assert not ex or q in ("Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021"), (q, ex)
        less = f"{cur:+g} points of currency" + (f" and {ex:+g} of {exn}" if ex else "")
        base = "the adjusted year-ago quarter" if pa else "the year-ago quarter, which the release does not adjust"
        pr = {"quarter": q, "fy": y, "q": qn, "published": pub, "source": PS[q], "release": pub, "period": f"{MONTHS[qn]} {y}",
              "release_time": f"8-K {when[q][0]}: {when[q][1]}", "raw": raw,
              "rows": {"sales": rs, "gross": " // ".join([rg] + [tb["rows"][0] for tb in (ca, pa) if tb and tb["gross"] is not None]), "op": ro,
                       "adjusted_op": " // ".join(r for tb in (ca, pa) if tb for r in (tb["op_row"], tb["eps_row"])), "eps": rh, "change": ccol, "shares": rd},
              "sales_b": round(s[0] / 1000, 4), "sales_pct": sp, "org_pct": org, "vol_pct": vol, "price_pct": price,
              "gm": gm, "gm_bp": round((gm - gmp) * 100, 1), "opm": opm, "opm_bp": round((opm - opmp) * 100, 1),
              "eps_q": eps, "eps_q_prior": epsp, "diluted_shares_m": d[0], "next_print": f"Q{qn % 4 + 1} {y + (qn == 4)} print",
              "sales_note": f"net sales {M(s[0])} vs {M(s[1])} a year earlier ({sp:+.1f}%)"
                            + ("; the year-ago quarter as recast on 2018-02-22 (pension and dispenser costs)" if y == 2018 else ""),
              "org_note": f"organic sales {org:+.1f}% (net sales growth less {less}, the release's table in whole points: volume {vol:+g}, "
                          f"price {price:+g}, mix and other {mix:+g} points; in the release's words '{f.quote(ORG[q])}')",
              "margin_note": f"adjusted gross margin {gm:.2f}% ({round((gm - gmp) * 100):+d}bp; as reported {M(g[0])}), adjusted operating profit {M(op)}, "
                             f"a {opm:.2f}% margin ({round((opm - opmp) * 100):+d}bp on {base}; as reported {M(o[0])})",
              "eps_note": f"adjusted ${eps:.2f} (${h[0]:.2f} as reported) vs " + (f"adjusted ${epsp:.2f}" if pa else f"${epsp:.2f} as reported")}
        if qn == 4:
            i1 = f.at(r"^Twelve Months( Ended ?December 31)?$", f.at(r"^CONSOLIDATED INCOME STATEMENT", i0 + 1))
            (r1, s1), (r2, g2), (r3, o3) = f.row(NS, i1), f.row(GP, i1), f.row(OP, i1)
            r4, e4 = f.row(r"Income Before Income Taxes", i1)
            r5, t5 = f.row(r"Provision for income taxes", i1)
            r6, d6 = f.row(r"Average diluted shares for twelve months ended \|", mi)
            ys_, ad, yy = str(y), A[y], str(y)[2:]
            assert s1[0] == SEL[ys_]["sales"][y] and d6[0] == SH[y, ys_][0] and g2[0] == SEL[ys_]["gross"][y] and o3[0] == SEL[ys_]["op"][y]
            assert ad["eps_r"] == SEL[ys_]["eps"][y] and ad["op_r"] == o3[0]
            pr["fy_actual"] = {
                "fy": y, "fy_label": f"FY{yy}", "eps": ad["eps"], "eps_gaap": ad["eps_r"], "revenue_usd_b": round(s1[0] / 1000, 4),
                "diluted_shares_m": d6[0], "margin": mg(ad["op"], s1[0]),
                "margin_note": f"FY{yy} adjusted operating profit {M(ad['op'])} / net sales {M(s1[0])} (the {q} release)",
                "pretax_margin": mg(e4[0], s1[0]),
                "pretax_note": f"FY{yy} income before income taxes and equity interests {M(e4[0])} / net sales {M(s1[0])} (the {q} release)",
                "tax_rate": round(-t5[0] / e4[0], 4),
                "tax_note": f"FY{yy} provision for income taxes {M(-t5[0])} / income before income taxes {M(e4[0])} (the {q} release)",
                "sales_growth": g1(s1[1], s1[0]),
                "note": f"the company's adjusted ${ad['eps']:.2f} (${ad['eps_r']:.2f} as reported), net sales {M(s1[0])}, {d6[0]}M diluted shares, until the 10-K",
                "rows": [r1, r2, r3, r4, r5, r6, ad["eps_row"], ad["op_row"]]}
        facts["prints"].append(pr)

    # ── guides ──
    def G(kind, q, fy, quote, **kw):
        g = {"kind": kind, "fy": fy, "published": REL[q][1], "source": PS[q], "doc": f"{q} release", "quote": P[q].quote(quote), **kw}
        facts["guides"].append(g)
        for v in kw.get("eps_guide", []):
            assert f"{v:.2f}" in quote, (q, quote)
        for v in kw.get("org_pct", []) + kw.get("sales_pct", []):
            assert re.search(rf"\b{abs(v)}\b" if v else r"even|similar|\b0\b", quote), (q, quote)
            assert v >= 0 or re.search("decrease|decline|down", quote), (q, quote)
    eps_ = lambda q, fy, quote, lo, hi: G("eps", q, fy, quote, eps_guide=[lo, hi], basis="adjusted")
    org_ = lambda q, fy, quote, lo, hi: G("fy_org", q, fy, quote, org_pct=[lo, hi])
    sal_ = lambda q, fy, quote, lo, hi: G("fy_sales", q, fy, quote, sales_pct=[lo, hi])
    opw_ = lambda q, fy, quote: G("op_words", q, fy, quote, why="growth in dollars, no margin stated: shown only")
    sal_("Q4 2017", 2018, "Net sales increase of 1 to 2 percent.", 1, 2)
    org_("Q4 2017", 2018, "Organic sales are expected to increase approximately 1 percent, driven by higher volumes.", 1, 1)
    opw_("Q4 2017", 2018, "Adjusted operating profit growth of 2 to 5 percent.")
    eps_("Q4 2017", 2018, "Adjusted earnings per share of $6.90 to $7.20, up approximately 11 to 16 percent compared to $6.23 in 2017.", 6.90, 7.20)
    t = ("The company continues to target full-year 2018 organic sales growth of approximately 1 percent and adjusted earnings per share of $6.90 to $7.20, "
         "a year-on-year increase of 11 to 16 percent.")
    sal_("Q1 2018", 2018, "Net sales increase of 2 to 3 percent (prior assumption was for an increase of 1 to 2 percent).", 2, 3)
    org_("Q1 2018", 2018, t, 1, 1)
    eps_("Q1 2018", 2018, t, 6.90, 7.20)
    sal_("Q2 2018", 2018, "Net sales similar, to up 1 percent, year-on-year (prior assumption increase of 2 to 3 percent).", 0, 1)
    org_("Q2 2018", 2018, "Organic sales expected to increase approximately 1 percent (no change).", 1, 1)
    opw_("Q2 2018", 2018, "Adjusted operating profit decline of 2 to 5 percent (prior estimate growth of 2 to 5 percent).")
    eps_("Q2 2018", 2018, "Adjusted earnings per share of $6.60 to $6.80. The prior estimate was $6.90 to $7.20.", 6.60, 6.80)
    org_("Q3 2018", 2018, "Organic sales expected to increase approximately 1 percent (no change).", 1, 1)
    opw_("Q3 2018", 2018, "Adjusted operating profit decline at the high end of, or slightly more than, the prior estimate for a 2 to 5 percent decline.")
    eps_("Q3 2018", 2018, "The company continues to target full-year 2018 organic sales growth of approximately 1 percent and adjusted earnings per share of $6.60 to "
         "$6.80, a year-on-year increase of 6 to 9 percent.", 6.60, 6.80)
    sal_("Q4 2018", 2019, "Net sales in 2019 are expected to decrease between 1 and 2 percent, including a 3 to 4 percent negative impact from changes in foreign "
         "currency exchange rates.", -2, -1)
    org_("Q4 2018", 2019, "Organic sales increase of 2 percent, driven by higher net selling prices of at least 3 percent.", 2, 2)
    opw_("Q4 2018", 2019, "Adjusted operating profit growth of 1 to 4 percent.")
    eps_("Q4 2018", 2019, "Adjusted earnings per share of $6.50 to $6.70 compared to $6.61 in 2018.", 6.50, 6.70)
    t = "The company continues to target full-year 2019 organic sales growth of 2 percent and adjusted earnings per share of $6.50 to $6.70."
    org_("Q1 2019", 2019, t, 2, 2)
    eps_("Q1 2019", 2019, t, 6.50, 6.70)
    sal_("Q2 2019", 2019, "Net sales even to down 1 percent year-on-year (prior assumption down 1 to 2 percent).", -1, 0)
    org_("Q2 2019", 2019, "Organic sales growth 3 percent (previous estimate 2 percent).", 3, 3)
    opw_("Q2 2019", 2019, "Adjusted operating profit growth of 3 to 5 percent versus prior target of 1 to 4 percent.")
    eps_("Q2 2019", 2019, "Adjusted earnings per share $6.65 to $6.80 compared to the prior outlook of $6.50 to $6.70.", 6.65, 6.80)
    org_("Q3 2019", 2019, "Organic sales growth 3 to 4 percent (previous estimate 3 percent).", 3, 4)
    opw_("Q3 2019", 2019, "Adjusted operating profit growth 4 to 5 percent (prior target 3 to 5 percent).")
    eps_("Q3 2019", 2019, "Adjusted earnings per share $6.75 to $6.90 compared to the prior outlook of $6.65 to $6.80.", 6.75, 6.90)
    sal_("Q4 2019", 2020, "Net sales increase of 1 percent.", 1, 1)
    org_("Q4 2019", 2020, "Organic sales increase of 2 percent, with improvements in net selling prices, volumes and product mix.", 2, 2)
    opw_("Q4 2019", 2020, "Adjusted operating profit growth of 3 to 5 percent.")
    eps_("Q4 2019", 2020, "Adjusted earnings per share of $7.10 to $7.35 compared to $6.89 in 2019.", 7.10, 7.35)
    G("withdrawn", "Q1 2020", 2020, "the company is withdrawing its previous 2020 guidance and not providing any additional outlook at this time")
    sal_("Q2 2020", 2020, "Net sales increase of 1 to 2 percent.", 1, 2)
    org_("Q2 2020", 2020, "Organic sales increase of 4 to 5 percent.", 4, 5)
    opw_("Q2 2020", 2020, "Adjusted operating profit growth of 6 to 9 percent.")
    eps_("Q2 2020", 2020, "Adjusted earnings per share of $7.40 to $7.60 compared to $6.89 in 2019.", 7.40, 7.60)
    sal_("Q3 2020", 2020, "Net sales increase of 2 to 3 percent (prior assumption 1 to 2 percent).", 2, 3)
    org_("Q3 2020", 2020, "Organic sales increase of 5 percent compared to the previous target of 4 to 5 percent.", 5, 5)
    opw_("Q3 2020", 2020, "Adjusted operating profit growth of 8 to 10 percent (prior estimate 6 to 9 percent).")
    eps_("Q3 2020", 2020, "Adjusted earnings per share of $7.50 to $7.65 compared to the prior outlook of $7.40 to $7.60 and $6.89 in 2019.", 7.50, 7.65)
    sal_("Q4 2020", 2021, "Net sales increase 4 to 6 percent.", 4, 6)
    org_("Q4 2020", 2021, "Organic sales increase 1 to 2 percent.", 1, 2)
    opw_("Q4 2020", 2021, "Adjusted operating profit similar, to up 2 percent, year-on-year.")
    eps_("Q4 2020", 2021, "Adjusted earnings per share in 2021 are expected to be $7.75 to $8.00.", 7.75, 8.00)
    sal_("Q1 2021", 2021, "Net sales increase 3 to 5 percent (prior assumption 4 to 6 percent).", 3, 5)
    org_("Q1 2021", 2021, "Organic sales increase 0 to 1 percent (prior target 1 to 2 percent).", 0, 1)
    opw_("Q1 2021", 2021, "Adjusted operating profit expected to decline 3 to 6 percent year-on-year (prior assumption similar, to up 2 percent).")
    EPS21 = "The company is now targeting full-year 2021 organic sales {} and adjusted earnings per share of ${} to ${}."
    eps_("Q1 2021", 2021, EPS21.format("growth of 0 to 1 percent", "7.30", "7.55"), 7.30, 7.55)
    sal_("Q2 2021", 2021, "Net sales increase 1 to 4 percent (prior assumption 3 to 5 percent).", 1, 4)
    org_("Q2 2021", 2021, "Organic sales decline 0 to 2 percent (prior target 0 to 1 percent increase).", -2, 0)
    opw_("Q2 2021", 2021, "Adjusted operating profit expected to decline 11 to 14 percent year-on-year (prior assumption decline of 3 to 6 percent).")
    eps_("Q2 2021", 2021, EPS21.format("decline of 0 to 2 percent", "6.65", "6.90"), 6.65, 6.90)
    sal_("Q3 2021", 2021, "Net sales increase 1 to 2 percent (prior assumption 1 to 4 percent).", 1, 2)
    org_("Q3 2021", 2021, "Organic sales decline 1 to 2 percent (prior outlook decline 0 to 2 percent).", -2, -1)
    opw_("Q3 2021", 2021, "Adjusted operating profit expected to decline 20 to 22 percent year-on-year (prior assumption decline of 11 to 14 percent).")
    eps_("Q3 2021", 2021, EPS21.format("decline of 1 to 2 percent", "6.05", "6.25"), 6.05, 6.25)

    # ── dividends: each year's rate, declared with the Q4 release ──
    for q, r in (("Q4 2017", 1.00), ("Q4 2018", 1.03), ("Q4 2019", 1.07), ("Q4 2020", 1.14)):
        t = P[q].quote(f"The quarterly dividend will increase to ${r:.2f} per share, up from ${facts['dividends'][-1]['quarterly']:.2f} per share in {q[3:]}.")
        facts["dividends"].append({"published": REL[q][1], "quarterly": r, "source": PS[q], "note": f"${r:.2f} a quarter, ${r * 4:.2f} a year: '{t}'"})

    facts["_doc"] = ("Point-in-time fact sheet for KMB retrospectives (retro/build_kmb.py): Kimberly-Clark Corporation (NYSE: KMB). Generated by "
                     "retro/generators/kmb/gen_kmb.py (2008-2009), gen_kmb_2010.py (2010-2013), gen_kmb_2014.py (2014-2017) and gen_kmb_2018.py "
                     "(2018-2021) from the company's SEC filings; do not edit by hand.")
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
    with open(os.path.join(a.filings, "checklist_kmb_2018.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print({k: len(facts[k]) for k in ("prints", "history_vintages", "guides", "sources", "dividends")}, sum(map(len, CHECK.values())), "strings")
    for p in facts["prints"][-16:]:
        print(p["quarter"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm"], p["gm_bp"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
    for v in facts["history_vintages"][-5:]:
        print(v["published"], v["fy_label"], v["eps_normalized"], v["eps_gaap"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"],
              v["check_pretax_margin"], v["op_margins"], v["prev_fy_sales_growth"], v["cash_return_text"])


if __name__ == "__main__":
    main()
