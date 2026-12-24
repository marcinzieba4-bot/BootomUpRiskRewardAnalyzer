#!/usr/bin/env python3
"""
Extend retro/facts/KMB.json with 2014-2017 from Kimberly-Clark Corporation's own SEC filings (CIK 55785).

    python3 -I retro/generators/kmb/gen_kmb_2014.py --filings <dir> [--sheet retro/facts/KMB.json] [--check]

<dir> is the edgar.py download folder with the 8-Ks and 10-Ks of 2014-01-01 to 2017-12-31 (retro/README.md, "KMB 2014-2017", lists the
commands). The sibling of gen_kmb_2010.py: every fact published before 2014-01-01 is asserted unchanged (BASE_SHA), the facts of 2014-2017
are appended in date order. Every figure is read from its own labelled row (kept in the fact), every rate and margin is computed here and
again by the builder, every quotation is asserted verbatim and written to <dir>/checklist_kmb_2014.json for retro/tools/verbatim.py.
--check compares with the sheet on disk and writes nothing.

New in these years (retro/README.md, "KMB 2014-2017"): the health care business, spun off on 2014-10-31 ('spin_off_updates', each public
statement of it; 'distributions', the record that undoes Yahoo's factor), is out of the figures from the 8-K of 2014-11-05, a history
vintage of its own; a year keeps the company's adjusted earnings per share as first published until a filing prints it without that
business; each vintage reads the themes live from 2015 on its own 10-K ('theme_reads').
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

START = "2014-01-01"
BASE_SHA = "5f5c4572ada56e1a34d912dc6faacfc8545980e1cab9bc3f52e4a390477c92e5"      # the 2008-2013 facts (everything but _doc)
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "listings", "distributions", "spin_off_updates")


def base_of(facts):
    """The sheet's facts published before START, and their hash (the key added in this range left out)."""
    f = json.loads(json.dumps(facts))
    f["sources"] = {k: v for k, v in f["sources"].items() if v["published"] < START}
    for k in LISTS:
        f[k] = [x for x in f.get(k, []) if x["published"] < START]
    h = {k: v for k, v in f.items() if k not in ("_doc", "spin_off_updates")}
    assert not f["spin_off_updates"]
    return f, hashlib.sha256(json.dumps(h, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


A_ = "0000055785-"
REL = {"Q4 2013": (A_ + "14-000006", "2014-01-24", "09:22"), "Q1 2014": (A_ + "14-000032", "2014-04-21", "08:52"),
       "Q2 2014": (A_ + "14-000063", "2014-07-22", "09:19"), "Q3 2014": (A_ + "14-000086", "2014-10-21", "08:49"),
       "Q4 2014": (A_ + "15-000005", "2015-01-23", "08:41"), "Q1 2015": (A_ + "15-000041", "2015-04-21", "08:07"),
       "Q2 2015": (A_ + "15-000092", "2015-07-23", "08:24"), "Q3 2015": (A_ + "15-000116", "2015-10-21", "08:35"),
       "Q4 2015": (A_ + "16-000126", "2016-01-25", "08:50"), "Q1 2016": (A_ + "16-000150", "2016-04-22", "08:41"),
       "Q2 2016": (A_ + "16-000180", "2016-07-25", "08:49"), "Q3 2016": (A_ + "16-000193", "2016-10-24", "08:57"),
       "Q4 2016": (A_ + "17-000007", "2017-01-24", "08:40"), "Q1 2017": (A_ + "17-000030", "2017-04-24", "08:56"),
       "Q2 2017": (A_ + "17-000055", "2017-07-25", "08:43"), "Q3 2017": (A_ + "17-000065", "2017-10-23", "08:21")}
KS = {"2013": (A_ + "14-000015", "2014-02-14", "10:34"), "2014": (A_ + "15-000014", "2015-02-18", "09:11"),
      "2015": (A_ + "16-000138", "2016-02-11", "11:19"), "2016": (A_ + "17-000017", "2017-02-08", "12:05")}
# the other 8-Ks read: (accession, date, time, file, title, supports)
EK = {"terms": (A_ + "14-000077", "2014-10-07", "08:41", "8-K__*rows.txt", "Kimberly-Clark 8-K of 2014-10-07 (Item 8.01)",
                "the record date, distribution date and ratio of the health care spin-off"),
      "done": ("0001193125-14-397382", "2014-11-05", "08:01", "8-K__*rows.txt", "Kimberly-Clark 8-K of 2014-11-05 (Items 1.01, 2.01)",
               "the completion of the health care spin-off"),
      "recast": (A_ + "14-000095", "2014-11-05", "08:48", "EX-99*rows.txt", "Kimberly-Clark 8-K of 2014-11-05 (Item 7.01)",
                 "2010-2013 income statements and segments recast, the health care business discontinued")}
ORG = {"Q4 2013": "Organic sales rose 5 percent", "Q1 2014": "Organic sales rose 4 percent", "Q2 2014": "Organic sales rose 5 percent",
       "Q3 2014": "Organic sales rose 4 percent", "Q4 2014": "Organic sales rose 3 percent", "Q1 2015": "Organic sales rose 5 percent",
       "Q2 2015": "Organic sales rose 4 percent", "Q3 2015": "Organic sales rose 5 percent", "Q4 2015": "Organic sales rose 5 percent",
       "Q1 2016": "Organic sales rose 2 percent", "Q2 2016": "Organic sales rose 3 percent",
       "Q3 2016": "Organic sales were essentially even with the prior year", "Q4 2016": "Organic sales increased 1 percent",
       "Q1 2017": "organic sales decreased 1 percent", "Q2 2017": "organic sales were down 1 percent", "Q3 2017": "organic sales rose slightly"}
MONTHS = {1: "January - March", 2: "April - June", 3: "July - September", 4: "October - December"}
END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
NS, GP, OP = r"Net [Ss]ales \|", r"Gross [Pp]rofit \|", r"Operating [Pp]rofit( \([Ll]oss\))? \|"
EPSCONT = r"Diluted earnings (\(loss\) )?per share from continuing operations(\(a\))? \|"
EPSALL = r"Diluted earnings (\(loss\) )?per share(\(a\))? \|"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--sheet", default=os.path.join(HERE, "..", "..", "facts", "KMB.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    disk = open(a.sheet, encoding="utf-8").read()
    facts, sha = base_of(json.loads(disk))
    assert sha == BASE_SHA, ("a fact of 2008-2013 changed", sha)
    assert len(facts["sources"]) == 44
    v12 = facts["history_vintages"][-1]
    src_no = [len(facts["sources"])]

    def src(published, filed, title, acc, supports):
        src_no[0] += 1
        n = f"KC{src_no[0]}"
        facts["sources"][n] = {"published": published, "filed": filed, "title": title, "url": URL.format(nodash=acc.replace("-", ""), acc=acc),
                               "supports": supports}
        return n

    P, PS, K, S, E, ES, when = {}, {}, {}, {}, {}, {}, {}
    for kind, key, x in sorted([("rel", q, x) for q, x in REL.items()] + [("10-K", y, x) for y, x in KS.items()]
                               + [("8-K", k, x) for k, x in EK.items()], key=lambda z: (z[2][1], z[2][2])):
        acc, pub, t = x[:3]
        pre = t < "09:30"
        acc_txt = f"accepted {pub} {t} ET, " + ("before the open" if pre else "during the session")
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
            E[key] = Filing(a.filings, acc, x[3])
            ES[key] = src(pub, acc_txt, x[4], acc, x[5])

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
        if fy == "2013":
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

    # ── the recast 8-K: 2010-2013 without the health care business ──
    rc, RC = E["recast"], {}
    i13, i12, isg = rc.at(r"^2013$"), rc.at(r"^Year Ended December 31$"), rc.at(r"^SELECTED BUSINESS SEGMENT DATA")
    for key, rx in (("sales", NS), ("ebt", r"Income From Continuing Operations Before Income Taxes and Equity Interests \|"),
                    ("tax", r"Provision for income taxes \|")):
        (r1, v1), (r2, v2) = rc.row(rx, i13, i12), rc.row(rx, i12, isg)
        assert len(v2) == 3
        RC[key] = {2013: (v1[0], r1), 2012: (v2[0], r2), 2011: (v2[1], r2), 2010: (v2[2], r2)}
    (r1, v1), (r2, v2) = (rc.row(r"Continuing operations(\(a\))? \|", rc.at(r"^Diluted$", k), e) for k, e in ((i13, i12), (i12, isg)))
    RC["eps"] = {2013: (v1[0], r1), 2012: (v2[0], r2), 2011: (v2[1], r2), 2010: (v2[2], r2)}
    for y in range(2010, 2014):                                # the FY2014 10-K prints the same recast years
        assert RC["sales"][y][0] == SEL["2014"]["sales"][y] and RC["eps"][y][0] == SEL["2014"]["eps"][y], y
    s13 = rc.at(r"^2013$", isg)
    s12 = rc.at(r"^Year Ended December 31$", s13)
    RCG = {nm: (rc.row(re.escape(nm).replace(r"K\-C", "K[-‑]C") + r" \|", s13, s12), rc.row(re.escape(nm).replace(r"K\-C", "K[-‑]C") + r" \|", s12))
           for nm in ("Personal Care", "Consumer Tissue", "K-C Professional", "Corporate & Other")}

    # ── adjusted figures of a release's table for one period, None where it has none (nothing was adjusted) ──
    def table(q, head):
        f = P[q]
        i0 = f.at(r"^NON-GAAP RECONCILIATIONS")
        hit = [i for i, ln in enumerate(f.lines[i0:], i0) if ln.strip() == head]
        hit = [i for i in hit if re.search(r"As ?Adjusted", f.lines[i + 1])]
        if not hit:
            return None
        i = hit[0]
        e = next(j for j in range(i + 1, i + 40) if re.match(r"(\w+ Months Ended|Non-GAAP financial|Unaudited)", f.lines[j]))
        (r1, v1), (r2, v2) = f.row(GP, i, e), f.row(OP, i, e)
        cont = any(re.match(EPSCONT, ln) for ln in f.lines[i:e])
        r3, v3 = f.row(EPSCONT if cont else EPSALL, i, e)
        return {"gross": v1[-1], "op": v2[-1], "eps": v3[-1], "gross_r": v1[0], "op_r": v2[0], "eps_r": v3[0], "rows": [r1, r2, r3]}

    # ── the years' adjusted figures, each from its own Q4 release; 2013 again from the Q3 and Q4 2014 releases, without health care ──
    A = {y: table(f"Q4 {y}", f"Twelve Months Ended December 31, {y}") for y in range(2013, 2017)}
    assert {y: x["eps"] for y, x in A.items()} == {2013: 5.77, 2014: 5.51, 2015: 5.76, 2016: 6.03}
    A13 = table("Q4 2014", "Twelve Months Ended December 31, 2013")
    assert (A13["eps"], A13["eps_r"], A13["op_r"]) == (5.24, 5.01, 2903.0)
    r524, v524 = P["Q3 2014"].row(r"Adjusted earnings from continuing operations\(b\) \|")
    assert v524[-1] == 5.24
    for fy, want in (("2015", [5.76, 5.51, 5.24]), ("2016", [6.03, 5.76, 5.51])):
        assert K[fy].row(r"Adjusted Diluted Earnings Per Share from Continuing Operations \|")[1] == want
    P["Q3 2014"].quote("The restructuring is expected to be completed by the end of 2016, with total costs anticipated to be $130 to $160 million after tax")

    # ── history vintages ──
    OLD = "2004 as reported from continuing operations, the Neenah Paper businesses discontinued; "
    PLAN = ("the company's adjusted earnings per share, excluding the strategic cost reduction plan (one plan, authorized in July 2005 and "
            "completed at December 31, 2008) and the other items it lists")
    T09 = ("2009 as reported, severance costs included, as no filing to date prints a figure without them ($4.52); 2010 the company's adjusted "
           "earnings per share, excluding the first quarter's charge for adopting highly inflationary accounting in Venezuela ($4.68); 2011 the "
           "same measure, excluding the pulp and tissue restructuring and a tax charge from a law change in Colombia ($4.80); 2012 the same "
           "measure, excluding that restructuring and the strategic changes in Western and Central Europe ($5.25)")
    HC = ("every year to 2012 with the health care business, as no filing to date prints one of them adjusted and without that business (as "
          "reported from continuing operations: 2010 $4.11, 2011 $3.52, 2012 $3.91)")
    C13 = ("2013 the company's adjusted earnings per share from continuing operations, the health care business out, excluding the European "
           "strategic changes and a charge for the devaluation of the Venezuelan bolivar ($5.24; as reported $5.01)")
    C14 = ("2014 the same measure, excluding also the 2014 Organization Restructuring (a plan with a stated cost and a stated end, the end of "
           "2016), a remeasurement charge in Venezuela and a regulatory dispute in the Middle East ($5.51; as reported $3.91)")
    C15 = ("2015 the same measure, excluding pension settlement charges, charges related to the Venezuelan operations, the 2014 Organization "
           "Restructuring, a restructuring in Turkey and an adjustment of uncertain tax positions ($5.76; as reported $2.77)")
    C16 = ("2016 the same measure, excluding the 2014 Organization Restructuring and an adjustment related to the Venezuelan operations ($6.03; "
           "as reported $5.99)")
    P0508 = "($3.78, $3.90, $4.25, $4.13; 2005-2007 as first published, before the 2009 two-class method recast)"
    NORM = {"2013": f"{OLD}2005-2008 {PLAN} {P0508}; {T09}; 2013 the same measure, excluding the European strategic changes (a plan with a stated "
                    "cost and a stated end, December 31, 2014) and a charge for the devaluation of the Venezuelan bolivar ($5.77; as reported $5.53)",
            "recast": f"{OLD}2005-2008 {PLAN} {P0508}; {T09}; {HC}; {C13}",
            "2014": f"2005-2008 {PLAN} {P0508}; {T09}; {HC}; {C13}; {C14}",
            "2015": f"2006-2008 {PLAN} ($3.90, $4.25, $4.13; 2006 and 2007 as first published, before the 2009 two-class method recast); {T09}; {HC}; "
                    f"{C13}; {C14}; {C15}",
            "2016": f"2007 and 2008 {PLAN} ($4.25, $4.13; 2007 as first published, before the 2009 two-class method recast); {T09}; {HC}; {C13}; {C14}; "
                    f"{C15}; {C16}"}
    OWN = "a global company focused on leading the world in essentials for a better life"
    RISK = {"2013": "We compete in highly competitive markets against well-known, branded products and low-cost or private label products both domestically and internationally."}
    RISK["2014"] = RISK["2015"] = RISK["2016"] = ("We operate in highly competitive domestic and international markets against well-known, branded "
                                                  "products and low-cost or private label products.")
    COST = ("Significant increases in prices for raw materials, energy, transportation and other necessary supplies and services, without "
            "corresponding increases in our selling prices, could adversely affect our financial results.")
    CH1, CH2 = "as well as through other distributors and e-commerce", "These new channels include sales of consumer and other products via e-commerce"
    EN = "Our manufacturing operations utilize electricity, natural gas and petroleum-based fuels."

    def reads(fy):
        """The reading of the themes live from 2015 on the 10-K's own words (THEMES_READ in the builder)."""
        f = K[fy]
        for t in (CH1, CH2, EN):
            f.quote(t)
        assert not re.search(r"\bstreaming\b|\bcloud\b", f.text, re.I), (fy, "a theme word")
        return {"ECOMMERCE": f"out of scope, a sales channel for goods Kimberly-Clark makes, not a shop, mall or distributor it runs: household products "
                             f"are sold to retailers '{CH1}', and '{CH2}' among the emerging channels that 'could adversely impact our financial "
                             f"results' (the FY{fy} 10-K)",
                "STREAMING": f"out of scope: the FY{fy} 10-K does not use the word",
                "ENERGY_TRANSITION": f"out of scope, a buyer of energy with no oil, gas or coal reserves: '{EN}' (the FY{fy} 10-K)"}
    for fy in K:
        K[fy].quote("could adversely impact our financial results")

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
        v.update(pe_window_start=f"{n - 9}-01-01", shares_note=v12["shares_note"], margin_signal_name=v12["margin_signal_name"], kind="DURABLE",
                 kind_text=v12["kind_text"])
        facts["history_vintages"].append(v)

    def groups_of(rows, sales, oth):
        gs = [[nm, round(c / 1000, 4), g1(p, c)] for nm, c, p in rows]
        assert abs(sum(g[1] for g in gs) + (oth - sales) / 1000) < 0.0011, (gs, oth, sales)
        return gs
    for key in ("2013", "recast", "2014", "2015", "2016"):
        fy = "2013" if key == "recast" else key
        f, n, yy, pub = K[fy], int(fy), fy[2:], KS[fy][1] if key != "recast" else EK["recast"][1]
        for t in (OWN, RISK[fy], COST):
            f.quote(t)
        assert not re.search("cyclical", f.text, re.I), (fy, "cyclical")
        lnc, cfo = f.row(r"Cash Provided by Operations \|")
        lnx, cap = f.row(r"Capital spending \| \(")
        lnb, bb = f.row(r"Acquisitions? of common stock for the treasury \| \(")
        q4, doc = PS[f"Q4 {fy}"], f"the FY{fy} 10-K"
        assert facts["sources"][q4]["published"] < pub
        common = dict(
            fy_label=f"FY{yy}", op_margins={fy: mg(A[n]["op"], SEL[fy]["sales"][n])}, normalization=f"diluted EPS, FY{n - 9}-FY{n}: {NORM[key]}",
            why=f"'{OWN}' '{RISK[fy]}' '{COST}' (the FY{fy} 10-K, which does not use 'cyclical', so DURABLE, label only)", theme_reads=reads(fy),
            fcf_b=round((cfo[0] + cap[0]) / 1000, 3), fcf_label=f"FY{yy}",
            fcf_note=f"cash provided by operations {M(cfo[0])} less capital spending {M(-cap[0])} (the FY{fy} 10-K)",
            cash_return_text=f"acquisitions of common stock for the treasury {M(-bb[0])} in FY{yy}",
            prev_fy_op_margin_note=f"FY{yy} adjusted operating profit {M(A[n]['op'])} / net sales {M(SEL[fy]['sales'][n])} (the Q4 {fy} release"
                                   + ("; with the health care business, as no filing to date prints the adjusted figure without it)" if key == "recast" else ")"))
        rows = {"op": A[n]["rows"][1], "cfo": lnc, "capex": lnx, "buyback": lnb}
        if key == "recast":
            ys, doc = range(2010, 2014), "the 8-K of 2014-11-05"
            (se, lse), (st, lst), sales = RC["ebt"][2013], RC["tax"][2013], RC["sales"][2013][0]
            vintage(pub, "2013", [ES["recast"], S["2013"], PS["Q3 2014"]],
                    business_line="health and hygiene products: Personal Care, Consumer Tissue, K-C Professional",
                    eps_normalized={2013: v524[-1]}, eps_gaap={y: RC["eps"][y][0] for y in ys}, eps_sources={2013: PS["Q3 2014"]},
                    revenue_usd_b={y: round(RC["sales"][y][0] / 1000, 4) for y in ys}, revenue_sources={y: ES["recast"] for y in ys},
                    diluted_shares_m={}, shares_sources={},
                    check_pretax_margin=mg(se, sales), tax_rate=round(-st / se, 4),
                    check_pretax_note=f"FY{yy} income from continuing operations before income taxes and equity interests {M(se)} / net sales {M(sales)} ({doc})",
                    tax_note=f"FY{yy} provision for income taxes {M(-st)} / income from continuing operations before income taxes {M(se)} ({doc})",
                    prev_fy_sales_growth=g1(RC["sales"][2012][0], sales),
                    groups=groups_of([(nm, RCG[nm][0][1][0], RCG[nm][1][1][0]) for nm in RCG if nm != "Corporate & Other"], sales, RCG["Corporate & Other"][0][1][0]),
                    group_rows=[x[0] for nm in RCG for x in RCG[nm]], groups_basis=f"FY{yy} segment net sales without the health care business ({doc})",
                    rows={**rows, "ebt": lse, "tax": lst, "eps": {2013: r524}, "sales": {y: RC["sales"][y][1] for y in ys}, "shares": {}}, **common)
            continue
        ex = r"Income (From Continuing Operations )?Before Income Taxes and Equity Interests \| [\d,]+ \| [\d,]+ \| [\d,]+$"
        lnp, ebt = f.row(ex)
        lnt, tax = f.row(r"Provision for income taxes \|", f.at("^" + ex))
        names = ["Personal Care", "Consumer Tissue", "K-C Professional"] + (["Health Care"] if fy == "2013" else [])
        # the segment note's three-year table (FY2013: the discussion's, whose percentage cells are skipped)
        i = f.at(r"^Personal Care \| [\d,]+ \| [\d,]+ \| ([+-][\d.]+% \| )?[\d,]+")
        gr, grows = [], []
        for nm in names:
            ln, v = f.row(re.escape(nm).replace(r"K\-C", "K[-‑]C") + r" \|", i, i + 6)
            assert len(v) == 3, (fy, ln)
            gr.append((nm, v[0], v[1]))
            grows.append(ln)
        lno, oth = f.row(r"Corporate & Other \|", i, i + 6)
        ys = [y for y in range(n - 4, n + 1)]
        own = [y for y in ys if y >= (2009 if fy == "2013" else 2010)]
        epsn = {n: A[n]["eps"]}
        epss, epsr = {n: q4}, {n: A[n]["rows"][2]}
        if fy == "2014":
            epsn[2013], epss[2013], epsr[2013] = A13["eps"], q4, A13["rows"][2]
        sales = SEL[fy]["sales"][n]
        what = "income before income taxes" if fy == "2013" else "income from continuing operations before income taxes"
        vintage(pub, fy, [S[fy], q4],
                business_line="health and hygiene products: " + ", ".join(names),
                eps_normalized=epsn, eps_gaap={y: SEL[fy]["eps"][y] for y in own}, eps_sources=epss,
                revenue_usd_b={y: round(SEL[fy]["sales"][y] / 1000, 4) for y in own}, revenue_sources={y: S[fy] for y in own},
                diluted_shares_m={y: SH[y, fy][0] for y in range(n - 2, n + 1)}, shares_sources={y: S[fy] for y in range(n - 2, n + 1)},
                check_pretax_margin=mg(ebt[0], sales), tax_rate=round(-tax[0] / ebt[0], 4),
                check_pretax_note=f"FY{yy} {what} and equity interests {M(ebt[0])} / net sales {M(sales)} ({doc})",
                tax_note=f"FY{yy} provision for income taxes {M(-tax[0])} / {what} {M(ebt[0])} ({doc})",
                prev_fy_sales_growth=g1(SEL[fy]["sales"][n - 1], sales), groups=groups_of(gr, sales, oth[0]), group_rows=grows + [lno],
                groups_basis=f"FY{yy} segment net sales ({doc})",
                rows={**rows, "ebt": lnp, "tax": lnt, "eps": epsr, "sales": {y: ROWS[fy, "sales"] for y in own},
                      "shares": {y: SH[y, fy][1] for y in range(n - 2, n + 1)}}, **common)

    # ── quarterly prints ──
    for q, (acc, pub, t) in REL.items():
        f, qn, y = P[q], int(q[1]), int(q[3:])
        i0 = f.at(r"^CONSOLIDATED INCOME STATEMENT")
        (rs, s), (rg, g), (ro, o) = f.row(NS, i0), f.row(GP, i0), f.row(OP, i0)
        j = f.at(r"^PERCENTAGE CHANGE IN NET SALES VERSUS PRIOR YEAR")
        assert f.lines[j + 1].strip() == f"Three Months Ended {END[qn]}, {y}", (q, f.lines[j + 1])
        head = f.lines[j + 2]
        ccol, c = f.row(r"(Consolidated|TOTAL CONSOLIDATED) \|", j)
        ex, orgvol, rounded, sp = 0.0, False, False, g1(s[1], s[0]) + 0.0
        if "Restructuring" in head:                            # organic and restructuring volume apart
            assert "OrganicVolume" in head
            orgvol, ex = True, c[2]
            if "TotalVolume" in head:
                assert len(c) == 7 and abs(c[1] + c[2] - c[3]) <= 1
                c = [c[0], c[1], c[4], c[5], c[6]]
            else:
                assert len(c) == 6 and re.search(r"RestructuringImpact\(a\) \| NetPrice \| Mix/Other\(b\) \| Currency$", head), (q, head)
                c = [c[0], c[1], c[3], c[4], c[5]]
        else:
            assert re.match(r"Total(\(a\))? \| Volume \| NetPrice \| Mix/Other(\(a\))? \| Currency( \| Organic\(b\))?$", head), (q, head)
            if "Organic" in head:
                assert len(c) == 6 and abs(c[5] - (sp - c[4])) < 1.01, (q, ccol)
            rounded = head.startswith("Total(a)")              # from Q1 2017 the table's total is a whole percentage
            c = c[:5]
        assert len(c) == 5 and (abs(c[0] - sp) <= 0.5 if rounded else c[0] == sp), (q, ccol, sp)
        assert abs(sum(c[1:]) + ex - c[0]) <= 1, (q, ccol)
        tab, vol, price, mix, cur = sp, *c[1:]
        ca, pa = table(q, f"Three Months Ended {END[qn]}, {y}"), table(q, f"Three Months Ended {END[qn]}, {y - 1}")
        assert pa and (ca is not None) == (y < 2017), (q, "adjusted tables")
        assert (pa["gross_r"], pa["op_r"]) == (g[1], o[1]) and (ca is None or (ca["gross_r"], ca["op_r"]) == (g[0], o[0])), q
        if ca is None:
            rh, h = f.row(r"Diluted \| \d\.\d\d \|", i0, i0 + 32)
            assert h[1] == pa["eps_r"]
            ca = {"gross": None, "op": None, "eps": None, "rows": []}
            h = h[0]
        else:
            rh, h = ca["rows"][2], ca["eps_r"]
        eps = ca["eps"] if ca["eps"] is not None else h
        op, gr = ca["op"] if ca["op"] is not None else o[0], ca["gross"] if ca["gross"] is not None else g[0]
        epsp, opp, grp = pa["eps"], pa["op"], pa["gross"]
        adjd = ca["eps"] is not None
        m = f.at(r"^Average [Dd]iluted")
        rd, d = f.row(r"Average diluted shares for three months ended \|", m, m + 3)
        raw = {"sales_m": s[0], "sales_prior_m": s[1], "gross_m": gr, "gross_prior_m": grp, "op_m": op, "op_prior_m": opp, "op_reported_m": o[0],
               "table_total": tab, "volume": vol, "price": price, "mix": mix, "currency": cur, "eps_q": eps, "eps_q_prior": epsp, "dil_sh_m": d[0],
               "acq_exit": ex}
        if adjd:
            raw["gross_reported_m"] = g[0]
        org = round(tab - cur - ex + 0.0, 1)
        gm, gmp, opm, opmp = mg(gr, s[0]), mg(grp, s[1]), mg(op, s[0]), mg(opp, s[1])
        less = f"{cur:+g} points of currency" + (f" and {ex:+g} of restructuring volume" if ex else "")
        cont = " from continuing operations" if q == "Q4 2014" else ""
        contp = " from continuing operations" if q == "Q4 2014" or y == 2015 else ""
        w = "adjusted " if adjd else ""
        if adjd:
            sign = f"${h:.2f}" if h >= 0 else f"$({-h:.2f})"
            enote = f"adjusted{cont} ${eps:.2f} ({sign} as reported) vs adjusted{contp} ${epsp:.2f}"
        else:
            enote = f"${eps:.2f} as reported (the release does not adjust the quarter) vs adjusted ${epsp:.2f}"
        pr = {"quarter": q, "fy": y, "q": qn, "published": pub, "source": PS[q], "release": pub, "period": f"{MONTHS[qn]} {y}",
              "release_time": f"8-K {when[q][0]}: {when[q][1]}", "raw": raw,
              "rows": {"sales": rs, "gross": " // ".join([rg] + ca["rows"][:1] + pa["rows"][:1]), "op": ro,
                       "adjusted_op": " // ".join(ca["rows"][1:] + pa["rows"][1:]), "eps": rh, "change": ccol, "shares": rd},
              "sales_b": round(s[0] / 1000, 4), "sales_pct": tab, "org_pct": org, "vol_pct": vol, "price_pct": price,
              "gm": gm, "gm_bp": round((gm - gmp) * 100, 1), "opm": opm, "opm_bp": round((opm - opmp) * 100, 1),
              "eps_q": eps, "eps_q_prior": epsp, "diluted_shares_m": d[0], "next_print": f"Q{qn % 4 + 1} {y + (qn == 4)} print",
              "sales_note": f"net sales {M(s[0])} vs {M(s[1])} a year earlier ({tab:+.1f}%)" + ("; health care out of both quarters" if q == "Q4 2014" else ""),
              "org_note": f"organic sales {org:+.1f}% (net sales growth less {less}, the release's table: {'organic ' if orgvol else ''}volume {vol:+g}, "
                          f"price {price:+g}, mix and other {mix:+g} points; in the release's words '{f.quote(ORG[q])}')",
              "margin_note": f"{w}gross margin {gm:.2f}% ({round((gm - gmp) * 100):+d}bp"
                             + (f"; as reported {M(g[0])}" if adjd else " on the adjusted year-ago quarter") + f"), {w}operating profit {M(op)}, a "
                             f"{opm:.2f}% margin ({round((opm - opmp) * 100):+d}bp on the adjusted year-ago quarter"
                             + (f"; as reported {'a loss of ' if o[0] < 0 else ''}{M(abs(o[0]))})" if adjd else ")"),
              "eps_note": enote}
        if qn == 4:
            i1 = f.at(r"^Twelve Months( Ended ?December 31)?$", f.at(r"^CONSOLIDATED INCOME STATEMENT", i0 + 1))
            (r1, s1), (r2, g2), (r3, o3) = f.row(NS, i1), f.row(GP, i1), f.row(OP, i1)
            r4, e4 = f.row(r"Income ([Ff]rom Continuing Operations )?[Bb]efore [Ii]ncome [Tt]axes", i1)
            r5, t5 = f.row(r"Provision for income taxes", i1)
            r6, d6 = f.row(r"Average diluted shares for twelve months ended \|", m)
            ys_, ad, yy = str(y), A[y], str(y)[2:]
            assert s1[0] == SEL[ys_]["sales"][y] and d6[0] == SH[y, ys_][0] and g2[0] == SEL[ys_]["gross"][y] and o3[0] == SEL[ys_]["op"][y]
            assert ad["eps_r"] == SEL[ys_]["eps"][y] and ad["op_r"] == o3[0]
            fc = " from continuing operations" if y == 2014 else ""
            pr["fy_actual"] = {
                "fy": y, "fy_label": f"FY{yy}", "eps": ad["eps"], "eps_gaap": ad["eps_r"], "revenue_usd_b": round(s1[0] / 1000, 4),
                "diluted_shares_m": d6[0], "margin": mg(ad["op"], s1[0]),
                "margin_note": f"FY{yy} adjusted operating profit {M(ad['op'])} / net sales {M(s1[0])} (the {q} release)",
                "pretax_margin": mg(e4[0], s1[0]),
                "pretax_note": f"FY{yy} income{fc} before income taxes and equity interests {M(e4[0])} / net sales {M(s1[0])} (the {q} release)",
                "tax_rate": round(-t5[0] / e4[0], 4),
                "tax_note": f"FY{yy} provision for income taxes {M(-t5[0])} / income{fc} before income taxes {M(e4[0])} (the {q} release)",
                "sales_growth": g1(s1[1], s1[0]),
                "note": f"the company's adjusted ${ad['eps']:.2f}{fc} (${ad['eps_r']:.2f} as reported), net sales {M(s1[0])}, {d6[0]}M diluted shares, until the 10-K",
                "rows": [r1, r2, r3, r4, r5, r6, ad["rows"][2], ad["rows"][1]]}
        facts["prints"].append(pr)

    # ── guides ──
    def G(kind, q, fy, quote, **kw):
        if kw.get("note"):
            P[q].quote(kw["note"])
        g = {"kind": kind, "fy": fy, "published": REL[q][1], "source": PS[q], "doc": f"{q} release", "quote": P[q].quote(quote), **kw}
        facts["guides"].append(g)
        for v in kw.get("eps_guide", []):
            assert f"{v:.2f}" in quote, (q, quote)
        for v in kw.get("org_pct", []) + kw.get("sales_pct", []):
            assert re.search(rf"\b{abs(v)}\b" if v else "even", quote), (q, quote)
    eps_ = lambda q, fy, quote, lo, hi, basis="adjusted", **kw: G("eps", q, fy, quote, eps_guide=[lo, hi], basis=basis, **kw)
    org_ = lambda q, fy, quote, lo, hi: G("fy_org", q, fy, quote, org_pct=[lo, hi])
    wor_ = lambda q, fy, quote: G("fy_org_words", q, fy, quote, why="words, so the last range in numbers stands")
    sal_ = lambda q, fy, quote, lo, hi: G("fy_sales", q, fy, quote, sales_pct=[lo, hi])
    opw_ = lambda q, fy, quote: G("op_words", q, fy, quote, why="growth in dollars, no margin stated: shown only")
    org_("Q4 2013", 2014, "Organic sales growth of 3 to 5 percent, with volumes up 2 to 3 percent", 3, 5)
    sal_("Q4 2013", 2014, "Net sales decrease of 1 percent to an increase of 2 percent.", -1, 2)
    opw_("Q4 2013", 2014, "Adjusted operating profit growth of 3 to 7 percent.")
    eps_("Q4 2013", 2014, "Adjusted earnings per share of $6.00 to $6.20, up 4 to 7 percent compared to $5.77 in 2013.", 6.00, 6.20)
    eps_("Q1 2014", 2014, "The company continues to expect that adjusted earnings per share in 2014 will be between $6.00 and $6.20.", 6.00, 6.20)
    eps_("Q2 2014", 2014, "Adjusted earnings per share in 2014 are anticipated to be $6.00 to $6.15 versus the company’s previous target of $6.00 to $6.20.", 6.00, 6.15)
    eps_("Q3 2014", 2014, "Adjusted earnings per share in 2014 are expected to be $5.93 to $6.03 and assume the health care spin-off occurs at the end of October 2014.", 5.93, 6.03)
    # the same release's range without the health care business, in use from the day the history is recast without it
    eps_("Q3 2014", 2014, "The company’s outlook for 2014 adjusted earnings per share of $5.93 to $6.03 includes $5.46 to $5.56 in adjusted earnings from continuing operations",
         5.46, 5.56, basis="continuing", note="After the spin-off, historical results for health care will be reported as earnings from discontinued operations.")
    facts["guides"][-1]["published"] = EK["recast"][1]
    sal_("Q4 2014", 2015, "Net sales decrease of 3 to 6 percent.", -6, -3)
    org_("Q4 2014", 2015, "Organic sales growth of 3 to 5 percent, with volumes up 2 to 3 percent", 3, 5)
    opw_("Q4 2014", 2015, "Adjusted operating profit growth of 1 to 4 percent.")
    eps_("Q4 2014", 2015, "Adjusted earnings per share of $5.60 to $5.80, up 2 to 5 percent compared to adjusted earnings per share from continuing operations of $5.51 in 2014.", 5.60, 5.80)
    eps_("Q1 2015", 2015, "The company continues to expect that adjusted earnings per share in 2015 will be between $5.60 and $5.80.", 5.60, 5.80)
    eps_("Q2 2015", 2015, "Adjusted earnings per share are anticipated to be $5.65 to $5.80 versus the company’s previous guidance of $5.60 to $5.80.", 5.65, 5.80)
    org_("Q3 2015", 2015, "Organic sales, which exclude the impact of changes in foreign currency rates, are anticipated to grow 4 to 5 percent versus the prior assumption of 3 to 5 percent.", 4, 5)
    eps_("Q3 2015", 2015, "Adjusted earnings per share are expected to be $5.70 to $5.80 versus the company’s previous guidance of $5.65 to $5.80.", 5.70, 5.80)
    sal_("Q4 2015", 2016, "Net sales in a range of down 3 percent to even with the prior year.", -3, 0)
    org_("Q4 2015", 2016, "Organic sales growth of 3 to 5 percent, with volumes up 2 to 3 percent", 3, 5)
    opw_("Q4 2015", 2016, "Adjusted operating profit growth of 2 to 5 percent.")
    eps_("Q4 2015", 2016, "Adjusted earnings per share of $5.95 to $6.15, up 3 to 7 percent versus $5.76 in 2015.", 5.95, 6.15)
    org_("Q1 2016", 2016, "For the full-year, we continue to expect our organic sales to grow 3 to 5 percent.", 3, 5)
    eps_("Q1 2016", 2016, "On the bottom-line, we continue to expect adjusted earnings per share to be in a range of $5.95 to $6.15.", 5.95, 6.15)
    wor_("Q2 2016", 2016, "Organic sales growth is anticipated to be at the low end of the previously assumed range of 3 to 5 percent.")
    eps_("Q2 2016", 2016, "continues to expect 2016 adjusted earnings per share of $5.95 to $6.15", 5.95, 6.15)
    org_("Q3 2016", 2016, "Organic sales growth is expected to be 2 percent compared to the company’s prior expectation for growth at the low end of the 3 to 5 percent range.", 2, 2)
    eps_("Q3 2016", 2016, "Adjusted earnings per share are expected to be $5.95 to $6.05 compared to the previous guidance range of $5.95 to $6.15.", 5.95, 6.05)
    org_("Q4 2016", 2017, "Organic sales growth of approximately 2 percent, driven by higher volumes.", 2, 2)
    opw_("Q4 2016", 2017, "Operating profit up 2 to 4 percent compared to adjusted operating profit in 2016.")
    eps_("Q4 2016", 2017, "Diluted net income per share of $6.20 to $6.35 compared to $5.99 in 2016, and up 3 to 5 percent versus adjusted earnings per share of $6.03 in 2016.",
         6.20, 6.35, basis="reported")
    sal_("Q1 2017", 2017, "Net sales increase 1 to 2 percent (prior assumption similar to the prior year).", 1, 2)
    org_("Q1 2017", 2017, "Organic sales growth 1 to 2 percent (prior assumption approximately 2 percent), driven by higher volumes.", 1, 2)
    eps_("Q1 2017", 2017, "The company continues to target full-year 2017 earnings per share of $6.20 to $6.35.", 6.20, 6.35, basis="reported")
    wor_("Q2 2017", 2017, "Net sales and organic sales expected to be similar, or up slightly, year-on-year (prior assumption up 1 to 2 percent).")
    eps_("Q2 2017", 2017, "The company anticipates full-year 2017 earnings per share will be at the low end of its target range of $6.20 to $6.35.", 6.20, 6.35,
         basis="reported", note="at the low end of its target range")
    wor_("Q3 2017", 2017, "The company continues to expect that full-year 2017 net sales and organic sales will be similar, or up slightly, year-on-year.")
    eps_("Q3 2017", 2017, "The company also continues to anticipate that full-year 2017 earnings per share will be at the low end of its target range of $6.20 to $6.35.",
         6.20, 6.35, basis="reported", note="at the low end of its target range")

    # ── dividends: the quarterly rate from the first filing read that states it ──
    for q, r in (("Q1 2014", 0.84), ("Q1 2015", 0.88), ("Q1 2016", 0.92)):
        ln, v = P[q].row(rf"Cash Dividends Declared \| {r:.2f}")
        assert v[0] == r
        facts["dividends"].append({"published": REL[q][1], "quarterly": r, "source": PS[q], "note": f"${r:.2f} a quarter, ${r * 4:.2f} a year: three months '{ln}'"})
    t = P["Q4 2016"].quote("The company’s Board of Directors has approved a 5.4 percent increase in the quarterly dividend, taking the dividend to 97 cents per share, up from 92 cents per share in 2016.")
    facts["dividends"].append({"published": REL["Q4 2016"][1], "quarterly": 0.97, "source": PS["Q4 2016"], "note": f"$0.97 a quarter, $3.88 a year: '{t}'"})

    # ── the health care spin-off: each filing's own statement of it, and the record that undoes Yahoo's factor ──
    U, PEND = facts["spin_off_updates"], "a tax-free spin-off of the health care business is pending, and no figure used here leaves it out"
    for q, t in (("Q4 2013", "Company management continues to analyze the potential spin-off and expects to seek approval from the Board of Directors in the second quarter of 2014 to execute the spin-off."),
                 ("Q1 2014", "Company management continues to analyze the potential spin-off and expects to seek approval from the Board of Directors to file a Form 10 registration statement with the SEC in early May."),
                 ("Q2 2014", "Kimberly-Clark expects that the spin-off will be completed at the end of October 2014, assuming Board approval and subject to market, regulatory and other conditions."),
                 ("Q3 2014", "Kimberly-Clark expects that the spin-off will be effective at the end of the day on October 31, 2014, the distribution date for the spin-off, subject to market, regulatory and other conditions.")):
        U.append({"published": REL[q][1], "source": PS[q], "status": "pending", "doc": f"{q} release", "text": f"{PEND}: '{P[q].quote(t)}'"})
    t = E["terms"].quote("At the close of business on October 31, 2014, shareholders of record, as of October 23, 2014, will receive one share of Halyard Health common stock for every eight shares of Kimberly-Clark stock.")
    U.append({"published": EK["terms"][1], "source": ES["terms"], "status": "pending", "doc": "8-K of 2014-10-07",
              "text": f"{PEND}: '{t}'"})
    t2 = E["done"].quote("On October 31, 2014, Kimberly-Clark completed the previously announced spin-off of its health care business into a stand-alone, publicly traded company named Halyard Health, Inc.")
    U.append({"published": EK["done"][1], "source": ES["done"], "status": "completed", "doc": "8-K of 2014-11-05",
              "text": f"the health care business has left: '{t2}'"})
    U.sort(key=lambda x: x["published"])
    facts["distributions"].append({
        "effective": "2014-11-03", "yahoo_factor": 1.043, "published": EK["terms"][1], "source": ES["terms"], "kind": "spin-off",
        "note": f"the spin-off of Halyard Health, Inc., the former health care business: '{t}' (8-K of 2014-10-07); Yahoo books it as a 1043:1000 split on "
                "2014-11-03, the first trading day without it; it is not a split, so from that day its factor is undone for the days before it and "
                "every price stays as traded; per-share facts are not restated"})

    facts["_doc"] = ("Point-in-time fact sheet for KMB retrospectives (retro/build_kmb.py): Kimberly-Clark Corporation (NYSE: KMB). Generated by "
                     "retro/generators/kmb/gen_kmb.py (2008-2009), gen_kmb_2010.py (2010-2013) and gen_kmb_2014.py (2014-2017) from the company's SEC "
                     "filings; do not edit by hand.")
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
    with open(os.path.join(a.filings, "checklist_kmb_2014.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print({k: len(facts[k]) for k in ("prints", "history_vintages", "guides", "sources", "dividends", "spin_off_updates")}, sum(map(len, CHECK.values())), "strings")
    for p in facts["prints"][-16:]:
        print(p["quarter"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm"], p["gm_bp"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
    for v in facts["history_vintages"][-5:]:
        print(v["published"], v["fy_label"], v["eps_normalized"], v["eps_gaap"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"],
              v["check_pretax_margin"], v["op_margins"], v["prev_fy_sales_growth"], v["cash_return_text"])


if __name__ == "__main__":
    main()
