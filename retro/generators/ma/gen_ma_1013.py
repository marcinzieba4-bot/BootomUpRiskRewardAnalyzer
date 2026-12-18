#!/usr/bin/env python3
"""
Extend retro/facts/MA.json from 2008-2009 to 2010-2013 with MasterCard Incorporated's own SEC filings (CIK 1141391).

    python3 -I retro/generators/ma/gen_ma.py --filings <dir>            # the 2008-2009 sheet first (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1013.py --filings <dir>       # then this: appends, every earlier fact asserted unchanged

Download (www.sec.gov served edgar.py's generic client name on 2026-12-14), into the same <dir> as gen_ma.py's:

    python3 retro/tools/edgar.py fetch 1141391 <dir> --from 2009-12-01 --to 2014-02-28 --forms 8-K 10-Q 10-K 8-K/A 10-K/A

Every figure is read from its own labelled row (kept in the fact and checked against its filing) or from a quoted sentence asserted
present in its filing; every rate, share, margin and gap is computed here and again by retro/build_ma.py. The strings go to
<dir>/checklist_ma_1013.json for retro/tools/verbatim.py.

Rules (retro/README.md, "MA 2010-2013"), decided before any 2010-2013 model was built or scored:
  - EPS: diluted EPS at the company's figure excluding the special items it lists where a filing prints it, as decided in 2008 (the ACN
    rule): FY2009 $11.19 (the $7M of litigation settlements; GAAP $11.16), FY2011 $18.70 (the $770M provision for the U.S. merchant
    litigations; GAAP $14.85), FY2012 $22.04 (the incremental $20M provision; GAAP $21.94), each from its Q4 release in every vintage
    that holds the year (the 10-Ks print no per-share figure without them); FY2010 GAAP $14.05 (no special item). The Q4 2009 release
    revises FY2008's company figure to $9.41 for the participating-securities standard adopted 2009-01-01 (`restates` on its full-year
    actuals, then the FY2009 vintage); FY2005-FY2007 keep the company's figures as first published (the FY2009 10-K restates only GAAP:
    2007 $7.96 against $8.00), a seam.
  - No filing guides revenue, EPS or a margin in numbers: each presentation's "Thoughts for" slide lists headings only (the figures were
    given on the call), the investment community meetings' 2011-2013 and 2013-2015 objectives are multi-year CAGRs, 2010's net income
    growth "at least 20%" is a bound and the 2013 meeting's second-half revenue growth "similar to 1st Half of 12%" is a half-year
    figure: none gives a field, so the last full year's EPS stands and BASE is the latest quarter's net revenue growth plus the buyback.
  - Special items leave the operating margin and the expense signal only where the release reconciles them (Q4 2009's year-ago $6M,
    the 2011-2012 provisions); the 2010 releases list no special item, so their litigation lines ($1M, $4M) stay in, as published.
  - Gross revenues: each Q1-Q3 print from its 10-Q's revenue table (the year-ago column as that 10-Q prints it); Q4 2009 from its
    presentation's revenue detail ("Gross revenues"), Q4 2010-Q4 2012 from the presentation's revenue chart (net revenue plus the
    rebates and incentives it prints), each checked against the 10-K's year less the Q3 10-Q's nine months. The 2010-10-01 acquirer
    cross-border pricing change (rebates collapsed into gross revenue, no net revenue impact) is a seam as published: the year-ago
    columns of Q4 2010 to Q3 2011 are as reported (the Q4 2010 presentation's adjusted view is in the note only).
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_ma as G  # noqa: E402

CIK = 1141391
URL = G.URL
r1, r2, pct, nums = G.r1, G.r2, G.pct, G.nums

PRINTS = [  # quarter, release accession, published, filed, 10-Q accession, 10-Q published, 10-Q filed
    ("Q4 2009", "0001193125-10-021630", "2010-02-04", "accepted 2010-02-04 08:28 ET (before the open)", None, None, None),
    ("Q1 2010", "0001193125-10-105493", "2010-05-04", "accepted 2010-05-04 08:20 ET (before the open)",
     "0001193125-10-106305", "2010-05-04", "accepted 2010-05-04 14:50 ET (during the session)"),
    ("Q2 2010", "0001193125-10-174578", "2010-08-03", "accepted 2010-08-03 08:11 ET (before the open)",
     "0001193125-10-174782", "2010-08-03", "accepted 2010-08-03 11:00 ET (during the session)"),
    ("Q3 2010", "0001193125-10-243580", "2010-11-02", "accepted 2010-11-02 08:17 ET (before the open)",
     "0001193125-10-243917", "2010-11-02", "accepted 2010-11-02 12:19 ET (during the session)"),
    ("Q4 2010", "0001193125-11-022578", "2011-02-03", "accepted 2011-02-03 08:15 ET (before the open)", None, None, None),
    ("Q1 2011", "0001193125-11-122894", "2011-05-03", "accepted 2011-05-03 08:09 ET (before the open)",
     "0001193125-11-123143", "2011-05-03", "accepted 2011-05-03 10:45 ET (during the session)"),
    ("Q2 2011", "0001193125-11-207323", "2011-08-03", "accepted 2011-08-03 08:07 ET (before the open)",
     "0001193125-11-207804", "2011-08-03", "accepted 2011-08-03 13:25 ET (during the session)"),
    ("Q3 2011", "0001193125-11-291857", "2011-11-02", "accepted 2011-11-02 08:06 ET (before the open)",
     "0001141391-11-000005", "2011-11-02", "accepted 2011-11-02 11:28 ET (during the session)"),
    ("Q4 2011", "0001193125-12-035616", "2012-02-02", "accepted 2012-02-02 08:08 ET (before the open)", None, None, None),
    ("Q1 2012", "0001193125-12-202774", "2012-05-02", "accepted 2012-05-02 08:03 ET (before the open)",
     "0001141391-12-000006", "2012-05-02", "accepted 2012-05-02 10:45 ET (during the session)"),
    ("Q2 2012", "0001193125-12-327193", "2012-08-01", "accepted 2012-08-01 08:10 ET (before the open)",
     "0001141391-12-000010", "2012-08-01", "accepted 2012-08-01 10:42 ET (during the session)"),
    ("Q3 2012", "0001193125-12-442574", "2012-10-31", "accepted 2012-10-31 08:35 ET (before the open)",
     "0001141391-12-000012", "2012-10-31", "accepted 2012-10-31 11:55 ET (during the session)"),
    ("Q4 2012", "0001193125-13-031107", "2013-01-31", "accepted 2013-01-31 08:04 ET (before the open)", None, None, None),
    ("Q1 2013", "0001193125-13-189840", "2013-05-01", "accepted 2013-05-01 08:04 ET (before the open)",
     "0001141391-13-000007", "2013-05-01", "accepted 2013-05-01 10:43 ET (during the session)"),
    ("Q2 2013", "0001193125-13-311510", "2013-07-31", "accepted 2013-07-31 08:08 ET (before the open)",
     "0001141391-13-000011", "2013-07-31", "accepted 2013-07-31 10:49 ET (during the session)"),
    ("Q3 2013", "0001193125-13-419665", "2013-10-31", "accepted 2013-10-31 08:04 ET (before the open)",
     "0001141391-13-000014", "2013-10-31", "accepted 2013-10-31 10:37 ET (during the session)"),
]
TENK = [  # fiscal year, accession, published, filed
    (2009, "0001193125-10-034065", "2010-02-18", "accepted 2010-02-18 13:20 ET (during the session)"),
    (2010, "0001193125-11-044721", "2011-02-24", "accepted 2011-02-24 11:04 ET (during the session)"),
    (2011, "0001141391-12-000003", "2012-02-16", "accepted 2012-02-16 12:23 ET (during the session)"),
    (2012, "0001141391-13-000003", "2013-02-15", "accepted 2013-02-14 17:02 ET (after the 16:00 ET close)"),
]
# the release's own reconciliation of special items: which quarters it reconciles, and the diluted EPS row that gives the company's
# figures for the quarter and the year-ago quarter (positions in the row's numbers)
RECON = {
    "Q4 2009": (r"^Diluted Net Income per Share \| 2\.24 \| — \| 2\.24 \| 1\.83 \| c \| 0\.02 \| 1\.85 \| c$", (1, 4)),
    "Q4 2011": (r"^Diluted Net Income per Share \| 0\.15 \| 3\.88 \| 4\.03 \| 3\.16$", (2, 3)),
    "Q2 2012": (r"^Diluted Earnings per Share \| 5\.55 \| 0\.10 \| 5\.65 \| 4\.76$", (2, 3)),
    "Q4 2012": (r"^Diluted Earnings per Share \| 4\.86 \| 0\.15 \| 3\.88 \| 4\.03$", (0, 3)),
    "Q2 2013": (r"^Diluted Earnings per Share \| 6\.96 \| 5\.55 \| 0\.10 \| 5\.65$", (0, 3)),
}
# the presentation's "Thoughts for" slide: headings only, the figures given on the call (no field)
HEADINGS = {
    "Q4 2009": "Thoughts for 2010 – Net Revenue – Total Operating Expenses General & Administrative Advertising & Marketing – Tax rate "
               "– Operating margin and net income growth",
    "Q1 2010": "Thoughts for 2010 • Net Revenue • Total Operating Expenses – General & Administrative – Advertising & Marketing • Tax "
               "rate • Operating margin and net income growth",
    "Q2 2010": "Thoughts for 2010 • Net Revenue • Total Operating Expenses – General & Administrative – Advertising & Marketing • Tax "
               "rate • Operating margin and net income growth",
    "Q3 2010": "Thoughts for 2010 • Net Revenue • Total Operating Expenses – General & Administrative – Advertising & Marketing • Tax "
               "rate • Net income growth",
    "Q1 2011": "Thoughts for the full year o Net Revenue o Total Operating Expenses o Tax Rate",
    "Q2 2011": "Thoughts for 2011 Net Revenue Total Operating Expenses Tax Rate",
    "Q3 2011": "Thoughts for 2011 Net Revenue Total Operating Expenses Tax Rate",
    "Q1 2012": "Thoughts for 2012 Net Revenue Total Operating Expenses Tax Rate",
    "Q2 2012": "Thoughts for 2012 Net Revenue Total Operating Expenses Tax Rate",
    "Q3 2012": "Thoughts for 2012 Net Revenue Operating Expenses Tax Rate",
    "Q4 2012": "Thoughts for 2013 Net Revenue Operating Expenses Tax Rate FX sensitivity",
    "Q1 2013": "Thoughts for 2013 Net Revenue Operating Expenses Tax Rate FX sensitivity",
    "Q2 2013": "Thoughts for 2013 Revenue Operating Expenses Tax Rate FX sensitivity",
    "Q3 2013": "Thoughts for 2013 Revenue Operating Expenses Tax Rate FX sensitivity",
}
# Q4 2010 and Q4 2011 list "Thoughts for 2011" and "Thoughts for 2012" on their own lines
HEADINGS_SPLIT = {"Q4 2010": ("Thoughts for 2011", "Long-term objectives: 2011-2013"),
                  "Q4 2011": ("Thoughts for 2012", "Updated 2011-2013 performance objectives")}
# the Q4 presentations' revenue chart: rebates and incentives, year-ago quarter first (net revenue is the statement's)
Q4_REBATES = {"Q4 2010": ("($574) ($594)", "Rebates & Incentives increased 3.5%"),
              "Q4 2011": ("($594) ($646)", "Rebates & Incentives up 8.8%"),
              "Q4 2012": ("($646) ($782)", "+9% +14% +15% +17% +21% +10%")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--sheet", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "MA.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*": G.Filing(R, acc, pat)
    facts = json.load(open(a.sheet, encoding="utf-8"))
    before = json.dumps(facts, sort_keys=True)
    assert len(facts["prints"]) == 10 and len(facts["history_vintages"]) == 3, "start from the 2008-2009 sheet (gen_ma.py)"
    assert facts["prints"][-1]["quarter"] == "Q3 2009"
    old_prints = {p["quarter"]: p for p in facts["prints"]}

    # ── sources, numbered after the 2008-2009 sheet's in publication order ──
    pending = []

    def src(key, acc, published, filed, title, supports):
        pending.append((published, acc, key, {"published": published, "filed": filed, "title": title,
                                              "url": URL.format(cik=CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}))
    for q, acc, pub, filed, qacc, qpub, qfiled in PRINTS:
        r = F(acc, "EX-99.1*")
        call = re.search(r"At (\d+:\d\d [ap]\.m\. ET) today, the company will host a conference call", r.flat)
        assert call, (q, "no call time")
        r.quote(call.group(0))
        src("r" + q, acc, pub, f"{filed}; the call at {call.group(1)}", f"MasterCard Incorporated 8-K: {q} results (exhibits 99.1 and 99.2)",
            f"{q} statements of operations, balance sheet, any reconciliation of special items and the presentation")
        if qacc:
            src("q" + q, qacc, qpub, qfiled, f"MasterCard Incorporated Form 10-Q for {q}",
                f"{q} gross revenues against the year-ago quarter (the revenue analysis table)")
    for fy, acc, pub, filed in TENK:
        src(f"k{fy % 100:02d}", acc, pub, filed, f"MasterCard Incorporated Form 10-K for {fy}",
            f"the {fy} history vintage: selected financial data, statements of operations, the revenue analysis table, cash flows, "
            "the business and risk-factor sentences quoted" + ("; the $0.30 dividend declared 2012-02-07" if fy == 2011 else
                                                             "; the $0.60 dividend declared 2013-02-05" if fy == 2012 else ""))
    src("d1213", "0001193125-13-468488", "2013-12-11", "accepted 2013-12-10 16:32 ET (after the 16:00 ET close)",
        "MasterCard Incorporated 8-K: capital actions (exhibit 99.1)", "the quarterly dividend of $1.10 a share on a pre-split basis")
    n0 = max(int(k[2:]) for k in facts["sources"])
    assert n0 == 29, n0
    last_old = max(s["published"] for s in facts["sources"].values())
    S = {}
    for j, (pub, acc, key, rec) in enumerate(sorted(pending, key=lambda x: (x[0], x[1])), n0 + 1):
        assert pub > last_old
        S[key] = f"MA{j}"
        facts["sources"][f"MA{j}"] = rec

    # ── the 10-K vintages ──
    old08 = facts["history_vintages"][-1]
    why_tail = ("; no 10-K calls the business cyclical (the economy and spending are a 'why', not the company's own label: the LOW, SHW, "
                "JPM and V reading), so the kind is DURABLE; no disruption theme in taxonomy_eras.json is live for a payments network on "
                "these dates (OFFSHORE is scoped to IT services), so the watch list is empty")
    eps_rule = ("diluted EPS (on the shares as reclassified at the 2006 IPO), each year from the latest filing that reports it, at the "
                "company's figure excluding the special items it lists where a filing prints it (the ACN rule: litigation settlements and "
                "provisions, the 2006 stock donation to the MasterCard Foundation, the 2005 incentive-plan catch-up and the 2007-2008 World "
                "Cup and customer-agreement settlements, which the releases call special items), GAAP otherwise (FY2004, FY2010); FY2003, a "
                "loss with no figure excluding its U.S. merchant lawsuit charge, takes the years before it (the MU rule)")
    rq4 = {q: F(acc, "EX-99.1*") for q, acc, *_ in PRINTS if q.startswith("Q4")}
    # the company's full-year figures excluding special items (each Q4 release)
    e09_ln, e09 = rq4["Q4 2009"].row(r"^Diluted Net Income \(Loss\) per Share \| 11\.16 \| 0\.03 \| 11\.19 \| \(1\.94 \| \) c \| 11\.35 \| 9\.41 \| c$")
    e09_q = rq4["Q4 2009"].quote("For the year-ended December 31, 2009, MasterCard reported net income of $1.5 billion, or $11.19 per diluted "
                                 "share, excluding the impact of special items, and net income of $1.5 billion, or $11.16 per diluted "
                                 "share, including special items.")
    e09_c = rq4["Q4 2009"].quote("c - | Amounts have been revised in accordance with the adoption of a new earnings per share accounting "
                                 "standard related to instruments granted in share-based payment transactions on January 1, 2009.")
    assert (e09[2], e09[5]) == (11.19, 9.41), e09
    e11_ln, e11 = rq4["Q4 2011"].row(r"^Diluted Net Income per Share \| 14\.85 \| 3\.85 \| 18\.70 \| 14\.05$")
    e11_q = rq4["Q4 2011"].quote("For the year ended December 31, 2011, MasterCard reported net income of $2.4 billion, or $18.70 per diluted "
                                 "share, excluding a special item, and net income of $1.9 billion, or $14.85 per diluted share, including "
                                 "the special item.")
    e12_ln, e12 = rq4["Q4 2012"].row(r"^Diluted Earnings per Share \| 21\.94 \| 0\.10 \| 22\.04 \| 14\.85 \| 3\.85 \| 18\.70$")
    e12_q = rq4["Q4 2012"].quote("Including this special item, full-year 2012 net income remained $2.8 billion and earnings per diluted share "
                                 "was $21.94.")
    assert (e11[2], e12[2]) == (18.70, 22.04)
    COMPANY = {2005: (2.35, old08["eps_sources"]["2005"]), 2006: (3.37, old08["eps_sources"]["2006"]),
               2007: (7.58, old08["eps_sources"]["2007"]), 2008: (9.41, S["rQ4 2009"]), 2009: (11.19, S["rQ4 2009"]),
               2011: (18.70, S["rQ4 2011"]), 2012: (22.04, S["rQ4 2012"])}
    # each Q4 release's full-year figures excluding special items: pre-tax income, tax, and the operating income it reconciles
    FY_RECON = {
        2009: dict(pre=r"^Income \(loss\) before income taxes \| 2,218 \| 7 \| 2,225 \| \(383\) \| 2,408 \| 2,025$",
                   tax=r"^Income taxes \(benefit\) \| 755 \| 2 \| 758 \| \(129\) \| 914 \| 785$", idx=(2, 2)),
        2010: dict(pre=r"^Income before income taxes \| 582 \| 458 \| 2,757 \| 2,218$", tax=r"^Income tax expense \| 167 \| 164 \| 910 \| 755$",
                   idx=(2, 2)),
        2011: dict(pre=r"^Income before income taxes \| 2,746 \| 770 \| 3,516 \| 2,757$", tax=r"^Income tax expense \| 842 \| 275 \| b \| 1,117 \| 910$",
                   idx=(2, 2)),
        2012: dict(pre=r"^Income before income taxes \| 3,932 \| 20 \| 3,952 \| 2,746 \| 770 \| 3,516$",
                   tax=r"^Income tax expense \| 1,174 \| 7 \| a \| 1,181 \| 842 \| 275 \| a \| 1,117$", idx=(2, 2))}
    fy_recon = {}
    for fy, d in FY_RECON.items():
        f = rq4[f"Q4 {fy}"]
        pl, pv = f.row(d["pre"])
        tl, tv = f.row(d["tax"])
        fy_recon[fy] = (pv[d["idx"][0]], tv[d["idx"][1]], [pl, tl])

    vintages = []
    prev = old08
    for fy, acc, pub, filed in TENK:
        k = F(acc, "10-K*")
        key = f"k{fy % 100:02d}"
        thousands = fy == 2009
        div = 1e6 if thousands else 1e3       # $ billions from the 10-K's unit
        sel = k.row(r"^Revenues, net \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        years = [fy - i for i in range(5)]
        rev = dict(zip(years, sel[1]))
        de_ln, _ = k.row(r"^Diluted earnings \(loss\) per share \| ")
        gaap = {2009: 11.16, 2010: 14.05, 2011: 14.85, 2012: 21.94}[fy]
        assert f"| {gaap:.2f} |" in de_ln, (fy, de_ln)
        sh_ln, shv = k.row(r"^Diluted Weighted[ -]Average Shares Outstanding( \(Note \d\))? \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        shy = dict(zip([fy, fy - 1, fy - 2], [x / (1000 if thousands else 1) for x in shv]))
        # the statement of operations (Item 8): operating income and the special item in operating expenses
        op_ln, opv = k.row(r"^Operating income( \(loss\))? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)?$")
        sp_rx = {2009: r"^Litigation settlements \| 6,745 \| 2,482,845 \| 3,400$", 2010: None,
                 2011: r"^Provision for litigation settlement \| 770 \| — \| —$", 2012: r"^Provision for litigation settlement \| 20 \| 770 \| —$"}[fy]
        sp_ln, spv = k.row(sp_rx) if sp_rx else (None, [0.0])
        if thousands:
            opv, spv = [x / 1000 for x in opv], [x / 1000 for x in spv]
        rev_m = rev[fy] / (1000 if thousands else 1)
        # cash flows and cash
        ocf_ln, ocf = k.row(r"^Net cash provided by operating activities \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ppe_ln, ppe = k.row(r"^Purchases of property,? plant and equipment \| \(")
        sw_ln, sw = k.row(r"^Capitalized software \| \(")
        cash_ln, cash = k.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")
        # the revenue analysis table ($M)
        grp_rows, gv = [], {}
        for lbl in ("Domestic assessments", "Cross-border volume fees", "Transaction processing fees", "Other revenues", "Gross revenues",
                    r"Rebates and incentives \(contra-revenues\)", "Net revenues"):
            ln, v = k.row(rf"^{lbl} \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| ")
            grp_rows.append(ln)
            gv[lbl.split(" \\(")[0]] = v
        g, b, n = gv["Gross revenues"], gv["Rebates and incentives"], gv["Net revenues"]
        assert all(abs(g[i] + b[i] - n[i]) < 1.5 for i in range(3)), (fy, g, b, n)
        assert abs(n[0] - rev_m) < 0.6, (fy, n[0], rev_m)
        groups = [[lbl, round(gv[lbl][0] / 1000, 3), r1(pct(gv[lbl][1], gv[lbl][0]))]
                  for lbl in ("Domestic assessments", "Cross-border volume fees", "Transaction processing fees", "Other revenues")]
        groups.append(["Rebates and incentives", round(b[0] / 1000, 3), r1(pct(-b[1], -b[0]))])
        quotes = [k.quote(re.search(r"MasterCard is a [^.]*\.", k.flat).group(0)),
                  k.quote("The global payments industry depends heavily upon the overall level of consumer, business and government spending."),
                  k.quote(re.search(r"Within the (global )?general purpose payment card industry, we face substantial and increasingly "
                                    r"intense competition worldwide from systems such as [^.]*\.", k.flat).group(0))]
        assert "cyclical" not in k.flat.lower() and "cloud" not in k.flat.lower(), fy
        eps = {y: v for y, v in prev["eps_normalized"].items()}
        eps_src = dict(prev["eps_sources"])
        for y in range(2004, fy + 1):
            if y in COMPANY:
                eps[str(y)], eps_src[str(y)] = COMPANY[y][0], COMPANY[y][1] if y >= 2008 else eps_src[str(y)]
        if fy == 2010:
            eps["2010"], eps_src["2010"] = 14.05, S[key]
        revenue = {**prev["revenue_usd_b"], **{str(y): round(rev[y] / div, 6) for y in years}}
        revenue_src = {**prev["revenue_sources"], **{str(y): S[key] for y in years}}
        shares = {**prev["diluted_shares_m"], **{str(y): v for y, v in shy.items()}}
        shares_src = {**prev["shares_sources"], **{str(y): S[key] for y in shy}}
        carried = {y: s for y, s in revenue_src.items() if s != S[key]}
        pre, tax, recon_rows = fy_recon[fy]
        op_adj = opv[0] + spv[0]
        v = {**prev, "published": pub, "fy_label": f"FY{fy % 100:02d}",
             "sources": [S[key]] + [x for x in dict.fromkeys([eps_src[y] for y in sorted(eps_src)] + list(carried.values())) if x != S[key]],
             "why": " ".join(f"'{q}'" for q in quotes) + why_tail,
             "eps_normalized": {y: eps[y] for y in sorted(eps)}, "eps_sources": {y: eps_src[y] for y in sorted(eps_src)},
             "eps_excluded": {}, "eps_first_excluded": {},
             "revenue_usd_b": {y: revenue[y] for y in sorted(revenue)}, "revenue_sources": {y: revenue_src[y] for y in sorted(revenue_src)},
             "diluted_shares_m": {y: shares[y] for y in sorted(shares)}, "shares_sources": {y: shares_src[y] for y in sorted(shares_src)},
             "carried_from": {"revenue": {y: s for y, s in sorted(carried.items())},
                              "diluted_shares": {y: s for y, s in sorted(shares_src.items()) if s != S[key]}},
             "normalization": eps_rule + "; " + ", ".join(
                 f"FY{y} ${eps[str(y)]:.2f}" for y in range(2005, fy + 1) if y in COMPANY) + " are the company's figures (the Q4 "
                 "releases; GAAP " + ", ".join(f"${x:.2f}" if x >= 0 else f"$({-x:.2f})" for y, x in
                                               ((2005, 1.98), (2006, 0.37), (2007, 8.00), (2008, -1.94), (2009, 11.16), (2011, 14.85),
                                                (2012, 21.94)) if y <= fy) + "); FY2008 is $9.41 as the Q4 2009 release revises it for "
                 "the participating-securities standard adopted 2009-01-01, and FY2005-FY2007 keep the company's figures as first "
                 "published (the 10-Ks restate only GAAP: 2007 $7.96), a seam" + ("; FY2010 is GAAP $14.05 (no special item)" if fy >= 2010 else ""),
             "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${opv[0]:,.1f}M" + (f" plus the ${spv[0]:,.1f}M special item in "
                                        "operating expenses" if spv[0] else "") + f" over net revenues ${rev_m:,.1f}M"),
             "prev_fy_pretax_margin_note": (f"FY{fy % 100:02d} income before income taxes excluding special items ${pre:,.0f}M / net "
                                            f"revenues ${rev_m:,.0f}M (the Q4 {fy} release)"),
             "rows": [sel[0], de_ln, sh_ln, op_ln] + ([sp_ln] if sp_ln else []) + [ocf_ln, ppe_ln, sw_ln, cash_ln] + grp_rows + recon_rows
             + {2009: [e09_ln, e09_q, e09_c], 2010: [], 2011: [e11_ln, e11_q], 2012: [e12_ln, e12_q]}[fy]}
        ocf_v, capex_v = ocf[0], ppe[0] + sw[0]
        v.update({"prev_fy_op_margin": r2(op_adj / rev_m * 100), "prev_fy_pretax_margin": r2(pre / rev_m * 100),
                  "tax_rate": round(tax / pre, 4), "tax_note": f"FY{fy % 100:02d} tax on income excluding special items: ${tax:,.0f}M / ${pre:,.0f}M (the Q4 {fy} release)",
                  "fcf_b": round((ocf_v + capex_v) / (1e6 if thousands else 1e3), 3), "fcf_label": f"FY{fy % 100:02d}",
                  "fcf_note": (f"net cash provided by operating activities ${ocf_v / (1000 if thousands else 1):,.0f}M less purchases of "
                               f"property, plant and equipment and capitalized software ${-capex_v / (1000 if thousands else 1):,.0f}M"),
                  "cash_b": round(cash[0] / (1e6 if thousands else 1e3), 3), "groups": groups,
                  "groups_basis": (f"FY{fy % 100:02d} gross revenues by type (domestic assessments, cross-border volume fees, transaction "
                                   f"processing fees, other revenues), less rebates and incentives (FY{fy} 10-K's revenue analysis; growth on "
                                   f"FY{(fy - 1) % 100:02d})"),
                  "prev_fy_net_to_gross": r2(n[0] / g[0] * 100), "prev_fy_sales_growth": r1(pct(rev[fy - 1], rev[fy]))})
        vintages.append(v)
        prev = v
    assert vintages[0]["eps_normalized"]["2008"] == 9.41 and vintages[-1]["eps_normalized"]["2012"] == 22.04

    # ── the quarterly prints ──
    prints, prior = [], {}
    # the nine months' gross revenues for each Q4 print's full year (Q3 2009's from the 2008-2009 sheet's 10-Q)
    q309 = next(k for k, s in facts["sources"].items() if s["title"] == "MasterCard Incorporated Form 10-Q for Q3 2009")
    g9_ln, g9v = F("0001193125-09-222058", "10-Q*").row(r"^Gross revenues \| 1,727 \| 1,701 \| 26 \| 1\.5% \| 4,844 \| 4,811 \| ")
    gross_check = {2009: (g9v[3], g9v[4])}
    q3_src = {2009: q309}
    for i, (q, acc, pub, filed, qacc, qpub, qfiled) in enumerate(PRINTS):
        r, sl = F(acc, "EX-99.1*"), F(acc, "EX-99.2*")
        qn, yr = int(q[1]), int(q[3:])
        unit = 1000.0 if q == "Q4 2009" else 1.0      # the Q4 2009 release prints thousands, every later one millions
        rv_ln, rv = r.row(r"^(Revenues?, net|Net Revenue) \| [\d,]+ \| [\d,]+")
        ox_ln, ox = r.row(r"^Total operating expenses \| [\d,]+ \| [\d,]+")
        op_ln, op = r.row(r"^Operating income( \(loss\))? \| \(?[\d,]+\)? \| \(?[\d,]+\)?")
        # special items: the provision rows (2011-2013, every one reconciled) and Q4 2009's year-ago litigation settlement (reconciled);
        # the 2010 releases list no special item, so their litigation lines stay in
        sp, sp_ln = [0.0, 0.0], None
        hits = [ln for ln in r.lines if re.match(r"^Provision for litigation settlement \| (—|[\d,]+) \| (—|[\d,]+)( \| |$)", ln)]
        if q == "Q4 2009":
            hits = [ln for ln in r.lines if re.match(r"^Litigation settlements \| — \| 6,000 \| 6,745 \| 2,482,845$", ln)]
        if hits:
            sp_ln = hits[0]
            G.record(r.files, sp_ln)
            cells = [c.strip() for c in sp_ln.split("|")[1:3]]
            sp = [0.0 if c == "—" else float(c.replace(",", "")) / unit for c in cells]
        eg_ln, eg = r.row(r"^Diluted (Earnings|Net Income) \(?(Loss\) )?per Share \| \(?[\d.]+\)? \| \(?[\d.]+\)?")
        sh_ln, sh = r.row(r"^Diluted Weighted[ -]Average Shares Outstanding \| [\d,]+ \| [\d,]+")
        ar_ln, ar = r.row(r"^Accounts receivable \| [\d,]+ \| [\d,]+$")
        cash_ln, cash = r.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")
        ltd = [ln for ln in r.lines if re.match(r"^Long-term debt \| (—|[\d,]+) \| (—|[\d,]+)$", ln)]
        if ltd:
            G.record(r.files, ltd[0])
        ltd_v = [0.0 if c.strip() == "—" else float(c.strip().replace(",", "")) / unit for c in ltd[0].split("|")[1:3]] if ltd else None
        if q in RECON:
            a_rx, (j0, j1) = RECON[q]
            adj_ln, adjv = r.row(a_rx)
            eq, eq0 = adjv[j0], adjv[j1]
        else:
            adj_ln, eq, eq0 = None, eg[0], eg[1]
        # gross revenues
        g_note = None
        if qacc:
            t = F(qacc, "10-Q*")
            g_ln, gv = t.row(r"^Gross revenues? \| [\d,]+ \| [\d,]+ \| ")
            gross_m, gross_prior_m = gv[0], gv[1]
            g_rows = [g_ln]
            g_txt = f"gross revenues ${gv[0]:,.0f}M vs ${gv[1]:,.0f}M (the 10-Q's revenue table, its own year-ago column)"
            gross_src, gross_pub = S["q" + q], qpub
            if qn == 3:     # the nine months, for the next Q4 print's full year
                gross_check[yr] = (gv[3], gv[4]) if len(gv) == 6 else (gv[2], gv[3])
                q3_src[yr] = S["q" + q]
        elif q == "Q4 2009":
            s = sl.quote("(425) (574) Rebates and incentives 13.5 223 1,650 1,873 Gross revenues")
            gross_m, gross_prior_m = 1873.0, 1650.0
            g_rows = [s]
            g_txt = "gross revenues $1,873M vs $1,650M (the presentation's revenue detail)"
            gross_src, gross_pub = S["r" + q], pub
        else:
            s, s2 = Q4_REBATES[q]
            sl.quote(s)
            sl.quote(s2)
            b0, b1 = [float(x.replace(",", "")) for x in re.findall(r"\(\$([\d,]+)\)", s)]
            gross_m, gross_prior_m = rv[0] / unit + b1, rv[1] / unit + b0
            stated = float(re.findall(r"([\d.]+)%", s2)[-2 if q == "Q4 2012" else 0])
            assert round(pct(b0, b1), 0 if q == "Q4 2012" else 1) == stated, (q, b0, b1, stated)
            g_rows = [s, s2]
            g_txt = (f"gross revenues: net revenues ${rv[0] / unit:,.0f}M plus rebates and incentives ${b1:,.0f}M (the presentation's "
                     f"revenue chart), against ${rv[1] / unit:,.0f}M plus ${b0:,.0f}M a year earlier")
            gross_src, gross_pub = S["r" + q], pub
            if q == "Q4 2010":
                adj = sl.quote("Gross Revenue 1,816 n/a 1,873 13.5")
                g_rows.append(adj)
                g_note = ("the acquirer cross-border pricing change of 2010-10-01 collapsed those rebates into gross revenue with no net "
                          "revenue impact; the presentation's adjusted view of the year-ago quarter ('Gross Revenue 1,816 n/a 1,873 13.5', "
                          "as adjusted and as reported) is shown only: the signal reads the year-ago quarter as reported, a seam")
        # the year-ago receivables: the year-ago release's balance sheet (Q4: this release's own December 31 column)
        pq = f"Q{qn} {yr - 1}"
        if qn == 4:
            ar_prior_m, ar0_ln, ar_prior_src, day = ar[1] / unit, ar_ln, S["r" + q], f"{yr - 1}-12-31"
        else:
            src_p = prior.get(pq) or {"ar_ln": old_prints[pq]["rows"]["ar"], "ar_m": old_prints[pq]["raw"]["receivables_m"],
                                       "src": old_prints[pq]["source"], "period_end": old_prints[pq]["period_end"]}
            ar0_ln, ar_prior_m, ar_prior_src, day = src_p["ar_ln"], src_p["ar_m"], src_p["src"], src_p["period_end"]
        # the previous quarter's net revenues: the previous print's statement
        pp = prints[-1] if prints else old_prints["Q3 2009"]
        prev_q_m, pr_ln = pp["raw"]["sales_m"], pp["rows"]["rev"]
        period_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn]
        raw = {"sales_m": rv[0] / unit, "sales_prior_m": rv[1] / unit, "sales_prev_q_m": prev_q_m,
               "gross_m": gross_m, "gross_prior_m": gross_prior_m,
               "opex_m": ox[0] / unit, "opex_prior_m": ox[1] / unit, "special_m": sp[0], "special_prior_m": sp[1],
               "op_income_m": op[0] / unit, "op_income_prior_m": op[1] / unit,
               "receivables_m": ar[0] / unit, "receivables_prior_m": ar_prior_m}
        rows = {"rev": rv_ln, "opex": ox_ln, "op": op_ln, "eps": eg_ln, "sh": sh_ln, "ar": ar_ln, "cash": cash_ln,
                "ar_prior": ar0_ln, "prev_q_revenue": pr_ln}
        if ltd:
            rows["ltd"] = ltd[0]
        if sp_ln:
            rows["special"] = sp_ln
        if adj_ln:
            rows["eps_adj"] = adj_ln
        for j, gr in enumerate(g_rows):
            rows[f"gross{j + 1}"] = gr
        der = G.derived(raw)
        fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
        sh_m = sh[0] / unit
        if q in HEADINGS:
            heads = sl.quote(HEADINGS[q])
        else:
            heads = " ".join(sl.quote(x) for x in HEADINGS_SPLIT[q])
        p = {"quarter": q, "fy": yr, "q": qn, "published": pub, "source": S["r" + q], "release": G.rel_day(pub, filed),
             "release_time": filed, "period_end": f"{yr}-{period_end}", "raw": raw, "rows": rows,
             "extra_sources": [x for x in dict.fromkeys(([gross_src] if gross_src != S["r" + q] else []) + [ar_prior_src]) if x != S["r" + q]],
             "gross_published": gross_pub, **der,
             "sales_b": round(raw["sales_m"] / 1000, 3), "eps_q": eq, "eps_q_prior": eq0, "diluted_shares_m": sh_m,
             "receivables_b": round(raw["receivables_m"] / 1000, 3), "cash_b": round(cash[0] / unit / 1000, 3),
             "sales_note": (f"net revenues ${raw['sales_m']:,.1f}M vs ${raw['sales_prior_m']:,.1f}M a year earlier, ${prev_q_m:,.1f}M the "
                            f"quarter before; {g_txt}"),
             "receivables_note": f"accounts receivable ${raw['receivables_m']:,.1f}M ({yr}-{period_end}) vs ${ar_prior_m:,.1f}M a year earlier ({day})",
             "eps_note": (f"diluted EPS excluding special items ${eq:.2f} vs ${eq0:.2f} (the release's reconciliation; GAAP "
                          f"{fmt(eg[0])} vs {fmt(eg[1])})" if (eq, eq0) != (eg[0], eg[1])
                          else f"diluted EPS ${eq:.2f} vs ${eq0:.2f} (the release reconciles no special item in either quarter)"),
             "shares_note": (f"diluted weighted average shares {sh_m:.3f}M" if unit == 1000.0
                             else f"diluted weighted average shares {sh_m:.0f}M (the release rounds to millions)"),
             "debt_note": (f"long-term debt ${ltd_v[0]:,.1f}M" if ltd_v and ltd_v[0] else "no long-term debt"),
             "special_note": ((f"special items in operating expenses ${sp[0]:,.1f}M vs ${sp[1]:,.1f}M a year earlier (the provision for "
                               "litigation settlement, or the year-ago litigation settlement), left out of the operating margin and the "
                               "expense signal as the release's reconciliation does") if any(sp) else
                              "no special item in either quarter's operating expenses (the release reconciles none"
                              + ("; its litigation settlement lines stay in, as published" if q in ("Q3 2010", "Q4 2010") else "") + ")"),
             "next_print": f"Q{qn % 4 + 1} {yr + (1 if qn == 4 else 0)} print",
             "outlook_words": None, "outlook_fy": yr + 1 if qn == 4 else yr, "outlook_headings": heads,
             "note": g_note}
        prior[q] = {"ar_ln": ar_ln, "ar_m": ar[0] / unit, "src": S["r" + q], "period_end": f"{yr}-{period_end}"}
        if qn == 4:
            pre, tax, recon_rows = fy_recon[yr]
            ys_ln, ys = r.row(r"^(Revenues?, net|Net Revenue) \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
            os_ln, osv = r.row(r"^Operating income( \(loss\))? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)?$")
            shy_ln, shy = r.row(r"^Diluted Weighted Average Shares Outstanding \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
            fsp = {2009: 6.745, 2010: 0.0, 2011: 770.0, 2012: 20.0}[yr]
            if sp_ln and yr != 2009:
                c3 = sp_ln.split("|")[3].strip()
                assert (0.0 if c3 == "—" else float(c3.replace(",", ""))) == fsp, (q, sp_ln)
            fe = {2009: 11.19, 2010: 14.05, 2011: 18.70, 2012: 22.04}[yr]
            frev, fop, fsh = ys[2] / unit, osv[2] / unit, shy[2] / unit
            g9, g90 = gross_check[yr]
            gy, gy0 = g9 + gross_m, g90 + gross_prior_m
            k = F(TENK[yr - 2009][1], "10-K*")       # a check only: the 10-K (published later) prints the same year
            kg = k.row(r"^Gross revenues \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ")[1]
            assert abs(kg[0] - gy) < 1.5, (q, kg, gy)
            a_ = {"fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": fe, "revenue_usd_b": round(frev / 1000, 6),
                  "diluted_shares_m": fsh,
                  "normalization_note": (f"FY{yr % 100:02d} ${fe:.2f}" + (", the company's figure excluding special items (GAAP "
                                         f"{fmt(eg[2])})" if fe != eg[2] else " (GAAP; no special item)") + f", from the Q4 {yr} release until the FY{yr} 10-K"),
                  "op_margin": r2((fop + fsp) / frev * 100),
                  "op_margin_note": (f"FY{yr % 100:02d} operating income ${fop:,.1f}M" + (f" plus the ${fsp:,.1f}M special item" if fsp else "")
                                     + f" over net revenues ${frev:,.1f}M (the Q4 release)"),
                  "pretax_margin": r2(pre / frev * 100),
                  "pretax_margin_note": (f"FY{yr % 100:02d} income before income taxes excluding special items ${pre:,.0f}M over net "
                                         "revenues (the Q4 release's statement or reconciliation)"),
                  "net_to_gross": r2(frev / gy * 100), "sales_growth": r1(pct(ys[3], ys[2])), "tax_rate": round(tax / pre, 4),
                  "tax_note": f"FY{yr % 100:02d} tax on income excluding special items",
                  "groups": [["Gross revenues", round(gy / 1000, 3), r1(pct(gy0, gy))],
                             ["Rebates and incentives", round(-(gy - frev) / 1000, 3), r1(pct(gy0 - ys[3] / unit, gy - frev))]],
                  "groups_basis": (f"FY{yr % 100:02d} gross revenues (the Q3 10-Q's nine months plus the Q4 quarter above), less rebates "
                                   "and incentives (gross less net revenues); growth on the year before"),
                  "rows": [ys_ln, os_ln, shy_ln] + recon_rows}
            if yr == 2009:
                a_["restates"] = {"2008": {"eps_normalized": 9.41, "note": "FY08 $9.41, the company's figure revised in the Q4 2009 release "
                                           "for the participating-securities standard adopted 2009-01-01 (was $9.45)"}}
                a_["rows"] += [e09_ln, e09_c]
            p["fy_actual"] = a_
            p["extra_sources"] = p["extra_sources"] + [q3_src[yr]]
            a_["rows"].append(g9_ln if yr == 2009 else prints[-1]["rows"]["gross1"])
        prints.append(p)
    # the year-ago quarter in each print equals the year-ago print's own quarter, except where a later filing revises it (checked)
    allp = {**old_prints, **{p["quarter"]: p for p in prints}}
    revised = []
    for p in prints:
        pq = f"Q{p['q']} {p['fy'] - 1}"
        y = allp[pq]
        if abs(y["raw"]["sales_m"] - p["raw"]["sales_prior_m"]) > 0.6:
            revised.append((p["quarter"], "sales", y["raw"]["sales_m"], p["raw"]["sales_prior_m"]))
        if abs(y["raw"]["gross_m"] - p["raw"]["gross_prior_m"]) > 0.6:
            revised.append((p["quarter"], "gross", y["raw"]["gross_m"], p["raw"]["gross_prior_m"]))
    print("year-ago columns that differ from the year-ago print (each print uses its own):", revised)

    dividends = list(facts["dividends"])
    k11, k12, d13 = F(TENK[2][1], "10-K*"), F(TENK[3][1], "10-K*"), F("0001193125-13-468488", "EX-99.1*")
    dividends += [
        {"published": "2012-02-16", "quarterly": 0.30, "source": S["k11"], "note": "$0.30 a quarter, declared 2012-02-07 (the FY2011 10-K)",
         "quote": k11.quote("On February 7, 2012, our Board of Directors declared a quarterly cash dividend of $0.30 per share payable on May "
                            "9, 2012 to holders of record on April 9, 2012 of our Class A common stock and Class B common stock.")},
        {"published": "2013-02-15", "quarterly": 0.60, "source": S["k12"], "note": "$0.60 a quarter, declared 2013-02-05 (the FY2012 10-K)",
         "quote": k12.quote("On February 5, 2013, our Board of Directors declared a quarterly cash dividend of $0.60 per share payable on May "
                            "9, 2013 to holders of record on April 9, 2013 of our Class A common stock and Class B common stock.")},
        {"published": "2013-12-11", "quarterly": 1.10, "source": S["d1213"],
         "note": ("$1.10 a quarter on a pre-split basis, declared 2013-12-10 (the 8-K of that day, after the close); the 10-for-1 split "
                  "declared with it takes effect after the range and is undone in the prices (retro_tool.split_factor)"),
         "quote": d13.quote("The higher quarterly dividend of $1.10 per share on a pre-split basis, up from $0.60 per share, is to be paid "
                            "February 10, 2014 to shareholders of record as of January 9, 2014.")}]
    # the $0.15 rate is repeated by every declaration of 2010-2011 (the 10-Qs' and 10-Ks' sentences): no new rate
    for f, s in ((F(TENK[0][1], "10-K*"), "On December 8, 2009, our Board of Directors declared a quarterly cash dividend of $0.15 per share"),
                 (F(TENK[2][1], "10-K*"), "On December 6, 2011, our Board of Directors declared a quarterly cash dividend of $0.15 per share")):
        f.quote(s)

    facts["history_vintages"] = facts["history_vintages"] + vintages
    facts["prints"] = facts["prints"] + prints
    facts["dividends"] = dividends
    facts["sources"] = dict(sorted(facts["sources"].items(), key=lambda kv: int(kv[0][2:])))
    # every 2008-2009 fact unchanged
    old = json.loads(before)
    assert facts["prints"][:10] == old["prints"] and facts["history_vintages"][:3] == old["history_vintages"]
    assert all(facts["sources"][k] == v for k, v in old["sources"].items()) and facts["dividends"][:1] == old["dividends"]
    assert facts["rule_t"] == old["rule_t"]
    with open(a.sheet, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(R, "checklist_ma_1013.json"), "w", encoding="utf-8") as fh:
        json.dump(G.CHECK, fh, indent=1, ensure_ascii=False)
    print(f"wrote {a.sheet}: {len(facts['prints'])} prints, {len(facts['history_vintages'])} vintages, "
          f"{sum(len(v) for v in G.CHECK.values())} new checked strings")
    for p in prints:
        print(p["quarter"], p["published"], p["sales_pct"], p["net_to_gross_bp"], p["opex_gap_pp"], p["receivables_gap_pp"],
              p["op_margin_bp"], p["eps_q"], p["eps_q_prior"])


if __name__ == "__main__":
    main()
