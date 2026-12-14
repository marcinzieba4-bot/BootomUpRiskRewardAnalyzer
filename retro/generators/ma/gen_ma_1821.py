#!/usr/bin/env python3
"""
Extend retro/facts/MA.json from 2014-2017 to 2018-2021 with Mastercard Incorporated's own SEC filings (CIK 1141391).

    python3 -I retro/generators/ma/gen_ma.py --filings <dir>            # the 2008-2009 sheet first (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1013.py --filings <dir>       # 2010-2013 (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1417.py --filings <dir>       # 2014-2017 (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1821.py --filings <dir>       # then this: appends, every earlier fact asserted unchanged

Download (www.sec.gov served edgar.py's generic client name on 2026-12-14), into the same <dir> as gen_ma.py's:

    python3 retro/tools/edgar.py fetch 1141391 <dir> --from 2009-12-01 --to 2022-03-31 --forms 8-K 10-Q 10-K 8-K/A 10-K/A

Every figure is read from its own labelled row (kept in the fact and checked against its filing) or from a quoted sentence asserted
present in its filing; every rate, share, margin and gap is computed here and again by retro/build_ma.py. The strings go to
<dir>/checklist_ma_1821.json for retro/tools/verbatim.py.

Rules (retro/README.md, "MA 2018-2021"), decided before any 2018-2021 model was built or scored:
  - EPS: the company's figure excluding the special items it lists, as decided in 2008 (the ACN rule), while the company's non-GAAP
    figure removes only listed one-offs: FY2017 $4.58 (the Tax Act, the Venezuela deconsolidation charge and the Canadian merchant
    litigation provision; GAAP $3.65), FY2018 $6.49 (the litigation provisions, the $654M European Commission fine among them, and the
    Tax Act items; GAAP $5.60), each from its Q4 release in every vintage that holds the year. From the Q2 2019 release the company's
    non-GAAP methodology also excludes gains and losses on its equity investments ("For the three months ended June 30, 2019,
    Mastercard updated its non-GAAP methodology to exclude the impact of gains and losses on the company's equity investments."), mostly
    unrealized fair-value marks reported every quarter, which recur: so from that release the prints' EPS and the years from FY2019 are
    GAAP (FY2019 $7.94, FY2020 $6.37; the AVGO, PFE and V rule), FY2017-FY2018 keeping the company's figures (prior periods "were not
    restated", the FY2019 and FY2020 10-Ks printing FY2018 at $6.49): a seam, as published.
  - The operating-expense special items (litigation provisions, the European Commission fine, the Venezuela charge, the 2021 indirect
    tax matter) leave the operating margin and the expense signal wherever the release reconciles them (the ACN rule, as before): the
    equity-investment change touches only other income, so the operating rows are unchanged by it.
  - The revenue standard (ASC 606) from 2018-01-01 without restating 2017 (the Q1 2018 release: "The new revenue recognition rules and
    acquisitions contributed 4 and 2.5 percentage points to this growth"): the 2018 prints' year-ago columns are as published (a seam).
  - Gross revenues: each Q1-Q3 print from its 10-Q's revenue table; no Q4 release prints gross revenue and none files a presentation,
    so each Q4 print's net-to-gross signal is n/r (BASE) until its 10-K, whose year less the Q3 10-Q's nine months gives the quarter from
    the 10-K's date ('gross_later', the 2016 encoding).
  - The next-quarter net revenue guide of the 8-K of 2020-02-24 (after the close; 2020-02-25): "year-over-year net revenue growth of
    9-10% in the first quarter on a currency-neutral basis, excluding acquisitions" is BASE's next-quarter input for Q1 2020 ('guides',
    new for MA; the organic-range reading of MMM, PG and SYK); its GAAP words ("High end of high single-digits") and the fiscal-year
    words give no field. The 8-K of 2020-03-24 revises Q1 2020 to "low-single-digits" (words) and suspends the 2020 outlook: the later
    guide for the same quarter replaces the earlier one, so from its date the 9-10% no longer stands and BASE is the latest quarter's
    growth again. Every other outlook was given on the calls (the releases: slides "available on the website", 'outlook_elsewhere').
  - Dividends from the first filing that states each declared rate: $0.25 (FY2017 10-K), $0.33 (FY2018), $0.40 (FY2019), $0.44 (FY2020).
  - Live themes read on each vintage's 10-K words: CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION and EV out of scope ('theme_words');
    CRYPTO, whose scope names payments networks, on the watch list from its 2020-10-21 live date on the 10-K's own words ('crypto_quote',
    the V encoding), no factor pair as no FY2017-FY2020 10-K names a crypto offering of Mastercard's own.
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
    ("Q4 2017", "0001141391-18-000005", "2018-02-01", "accepted 2018-02-01 08:02 ET (before the open)", None, None, None),
    ("Q1 2018", "0001141391-18-000054", "2018-05-02", "accepted 2018-05-02 08:05 ET (before the open)",
     "0001141391-18-000056", "2018-05-02", "accepted 2018-05-02 10:38 ET (during the session)"),
    ("Q2 2018", "0001141391-18-000109", "2018-07-26", "accepted 2018-07-26 08:02 ET (before the open)",
     "0001141391-18-000111", "2018-07-26", "accepted 2018-07-26 10:13 ET (during the session)"),
    ("Q3 2018", "0001141391-18-000125", "2018-10-30", "accepted 2018-10-30 08:01 ET (before the open)",
     "0001141391-18-000127", "2018-10-30", "accepted 2018-10-30 10:20 ET (during the session)"),
    ("Q4 2018", "0001141391-19-000005", "2019-01-31", "accepted 2019-01-31 08:01 ET (before the open)", None, None, None),
    ("Q1 2019", "0001141391-19-000074", "2019-04-30", "accepted 2019-04-30 08:02 ET (before the open)",
     "0001141391-19-000076", "2019-04-30", "accepted 2019-04-30 10:11 ET (during the session)"),
    ("Q2 2019", "0001141391-19-000126", "2019-07-30", "accepted 2019-07-30 07:47 ET (before the open)",
     "0001141391-19-000128", "2019-07-30", "accepted 2019-07-30 10:26 ET (during the session)"),
    ("Q3 2019", "0001141391-19-000148", "2019-10-29", "accepted 2019-10-29 08:02 ET (before the open)",
     "0001141391-19-000150", "2019-10-29", "accepted 2019-10-29 10:17 ET (during the session)"),
    ("Q4 2019", "0001141391-20-000022", "2020-01-29", "accepted 2020-01-29 08:01 ET (before the open)", None, None, None),
    ("Q1 2020", "0001141391-20-000089", "2020-04-29", "accepted 2020-04-29 08:01 ET (before the open)",
     "0001141391-20-000091", "2020-04-29", "accepted 2020-04-29 11:13 ET (during the session)"),
    ("Q2 2020", "0001141391-20-000163", "2020-07-30", "accepted 2020-07-30 08:01 ET (before the open)",
     "0001141391-20-000165", "2020-07-31", "accepted 2020-07-30 18:21 ET (after the 16:00 ET close)"),
    ("Q3 2020", "0001141391-20-000201", "2020-10-28", "accepted 2020-10-28 08:01 ET (before the open)",
     "0001141391-20-000203", "2020-10-28", "accepted 2020-10-28 10:14 ET (during the session)"),
    ("Q4 2020", "0001141391-21-000012", "2021-01-28", "accepted 2021-01-28 08:02 ET (before the open)", None, None, None),
    ("Q1 2021", "0001141391-21-000088", "2021-04-29", "accepted 2021-04-29 08:05 ET (before the open)",
     "0001141391-21-000091", "2021-04-29", "accepted 2021-04-29 10:12 ET (during the session)"),
    ("Q2 2021", "0001141391-21-000154", "2021-07-29", "accepted 2021-07-29 08:03 ET (before the open)",
     "0001141391-21-000156", "2021-07-29", "accepted 2021-07-29 10:27 ET (during the session)"),
    ("Q3 2021", "0001141391-21-000180", "2021-10-28", "accepted 2021-10-28 08:02 ET (before the open)",
     "0001141391-21-000182", "2021-10-28", "accepted 2021-10-28 10:12 ET (during the session)"),
]
TENK = [  # fiscal year, accession, published, filed
    (2017, "0001141391-18-000009", "2018-02-14", "accepted 2018-02-14 12:37 ET (during the session)"),
    (2018, "0001141391-19-000013", "2019-02-13", "accepted 2019-02-13 10:03 ET (during the session)"),
    (2019, "0001141391-20-000032", "2020-02-14", "accepted 2020-02-14 09:29 ET (before the open)"),
    (2020, "0001141391-21-000018", "2021-02-12", "accepted 2021-02-12 10:44 ET (during the session)"),
]
GUIDE8K = [  # key, accession, published, filed, title
    ("g20a", "0001141391-20-000036", "2020-02-25", "accepted 2020-02-24 17:30 ET (after the 16:00 ET close)",
     "Mastercard Incorporated 8-K: first-quarter and full-year 2020 net revenue outlook update (Item 7.01, exhibit 99.1)"),
    ("g20b", "0001141391-20-000073", "2020-03-24", "accepted 2020-03-24 08:55 ET (before the open)",
     "Mastercard Incorporated 8-K: first-quarter 2020 net revenue and operating expense outlook update (Items 7.01 and 8.01, exhibit 99.1)"),
]
# the release from which the company's non-GAAP EPS also excludes gains and losses on equity investments (recurring): GAAP from it
GAAP_FROM = "Q2 2019"
COMPANY_EPS = {2017: 4.58, 2018: 6.49}            # the company's figure excluding only listed one-offs (each Q4 release)
GAAP_EPS = {2017: 3.65, 2018: 5.60, 2019: 7.94, 2020: 6.37}
NG_EPS = {2019: 7.77, 2020: 6.43}                 # the company's non-GAAP figure that also removes equity-investment marks (display only)
MONTH_END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
ELSEWHERE = re.compile(r"(Presentation slides used on this call will also be available on the website\.|A live audio webcast of this "
                       r"call, along with presentation slides, can also be accessed through the Investor Relations section of the "
                       r"company[’']s website at investor\.mastercard\.com\.)")


def recon(f, heading):
    """The release's reconciliation table under `heading` (the first after 'Non-GAAP Reconciliations'): the 'Reported - GAAP' and
    'Non-GAAP' rows and the special-item rows between them. Returns (gaap_ln, gaap_cells, ng_ln, ng_cells, item labels)."""
    start = next(i for i, ln in enumerate(f.lines) if ln.startswith("Non-GAAP Reconciliations"))
    i = next((j for j in range(start, len(f.lines)) if f.lines[j].strip() == heading), None)
    if i is None:          # no table for a period with no special item (asserted against the statement by the caller)
        return None
    g = next(j for j in range(i, i + 6) if f.lines[j].startswith("Reported - GAAP |"))
    n = next(j for j in range(g, g + 8) if f.lines[j].startswith("Non-GAAP |"))
    items = [f.lines[j].split(" |")[0].strip() for j in range(g + 1, n)]
    G.record(f.files, f.lines[g])
    G.record(f.files, f.lines[n])
    return f.lines[g], cells(f.lines[g]), f.lines[n], cells(f.lines[n]), items


def cells(ln):
    """The reconciliation row's cells: operating expenses first, the effective tax rate as the last percent cell, EPS last."""
    cs = [c.strip() for c in ln.split("|")[1:]]
    pcts = [float(c.replace("%", "").replace("(", "-").replace(")", "").strip()) for c in cs if c.endswith("%")]
    v = nums(ln)
    return {"opex": v[0], "eps": v[-1], "tax_pct": pcts[-1] if pcts else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--sheet", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "MA.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*": G.Filing(R, acc, pat)
    facts = json.load(open(a.sheet, encoding="utf-8"))
    before = json.dumps(facts, sort_keys=True)
    assert len(facts["prints"]) == 42 and len(facts["history_vintages"]) == 11, "start from the 2008-2017 sheet (gen_ma_1417.py)"
    assert facts["prints"][-1]["quarter"] == "Q3 2017" and not facts["guides"]
    old_prints = {p["quarter"]: p for p in facts["prints"]}

    # ── sources, numbered after the 2008-2017 sheet's in publication order ──
    pending = []

    def src(key, acc, published, filed, title, supports):
        pending.append((published, acc, key, {"published": published, "filed": filed, "title": title,
                                              "url": URL.format(cik=CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}))
    for q, acc, pub, filed, qacc, qpub, qfiled in PRINTS:
        r = F(acc, "EX-99.1*")
        call = re.search(r"At (\d+:\d\d [ap]\.m\. ET) today, the company will host a conference call", r.flat)
        assert call, (q, "no call time")
        r.quote(call.group(0))
        assert not G.glob.glob(os.path.join(R, "eightk", acc, "EX-99.2*")), (q, "a presentation is filed")
        src("r" + q, acc, pub, f"{filed}; the call at {call.group(1)}",
            f"Mastercard Incorporated 8-K: {q} results (exhibit 99.1; no presentation filed)",
            f"{q} statements of operations, balance sheet and the reconciliation of special items")
        if qacc:
            src("q" + q, qacc, qpub, qfiled, f"Mastercard Incorporated Form 10-Q for {q}",
                f"{q} gross revenues against the year-ago quarter (the revenue analysis table)")
    for fy, acc, pub, filed in TENK:
        src(f"k{fy % 100:02d}", acc, pub, filed, f"Mastercard Incorporated Form 10-K for {fy}",
            f"the {fy} history vintage: selected financial data or the statements of operations, the revenue analysis table, cash "
            f"flows, the business and risk-factor sentences quoted; the dividend declared after the year")
    for key, acc, pub, filed, title in GUIDE8K:
        src(key, acc, pub, filed, title, "the first-quarter 2020 net revenue outlook and the 2020 outlook's words")
    n0 = max(int(k[2:]) for k in facts["sources"])
    assert n0 == 95, n0
    last_old = max(s["published"] for s in facts["sources"].values())
    S = {}
    for j, (pub, acc, key, rec) in enumerate(sorted(pending, key=lambda x: (x[0], x[1])), n0 + 1):
        assert pub > last_old
        S[key] = f"MA{j}"
        facts["sources"][f"MA{j}"] = rec

    rel = {q: F(acc, "EX-99.1*") for q, acc, *_ in PRINTS}
    # the methodology change, quoted from the release that makes it
    meth_q = rel[GAAP_FROM].quote("For the three months ended June 30, 2019, Mastercard updated its non-GAAP methodology to exclude the "
                                  "impact of gains and losses on the company’s equity investments.")
    meth_r = rel[GAAP_FROM].quote("Prior year periods were not restated, as the impact of the change was de minimis.")
    gaap_idx = [q for q, *_ in PRINTS].index(GAAP_FROM)

    # ── the full years from each Q4 release: the twelve-month reconciliation and statement ──
    fy_data = {}
    for q in ("Q4 2017", "Q4 2018", "Q4 2019", "Q4 2020"):
        yr = int(q[3:])
        r = rel[q]
        g_ln, gc, n_ln, nc, items = recon(r, f"Twelve Months Ended December 31, {yr}")
        ys_ln, ys = r.row(r"^Net Revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ox_ln, oxs = r.row(r"^Total operating expenses \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        os_ln, osv = r.row(r"^Operating income \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        pt_ln, ptv = r.row(r"^Income before income taxes \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        tx_ln, txv = r.row(r"^Income tax expense \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        sh_ln, shv = r.row(r"(?i)^Diluted Weighted-Average Shares Outstanding \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        eps_ln, epsv = r.row(r"^Diluted Earnings per Share \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+$")
        assert gc["opex"] == oxs[2] and gc["eps"] == epsv[2] == GAAP_EPS[yr], (q, gc, oxs, epsv)
        sp = gc["opex"] - nc["opex"]
        company = yr in COMPANY_EPS
        assert (nc["eps"] == COMPANY_EPS[yr]) if company else (nc["eps"] == NG_EPS[yr]), (q, nc)
        fy_data[yr] = dict(rev=ys[2], rev0=ys[3], op=osv[2], pre=ptv[2], tax=txv[2], sh=shv[2], sp=sp, opex=gc["opex"],
                           opex_ng=nc["opex"], ng_tax=nc["tax_pct"], items=items, rows=[ys_ln, ox_ln, os_ln, pt_ln, tx_ln, sh_ln, eps_ln,
                                                                                         g_ln, n_ln], src=S["r" + q])

    def fy_eps(yr):
        return COMPANY_EPS.get(yr, GAAP_EPS[yr])

    def fy_pre_tax(yr):
        """(pre-tax income on the EPS basis, tax rate on it, how the pre-tax figure is stated in notes)"""
        d = fy_data[yr]
        if yr in COMPANY_EPS:     # excluding special items: the statement's pre-tax income plus the operating-expense special items
            return (d["pre"] + d["sp"], round(d["ng_tax"] / 100, 4),
                    f"${d['pre']:,.0f}M plus the special items in operating expenses (${d['opex']:,.0f}M of operating expenses as "
                    f"reported, ${d['opex_ng']:,.0f}M excluding them)")
        return d["pre"], round(d["tax"] / d["pre"], 4), f"${d['pre']:,.0f}M (GAAP)"

    def fmt(x):
        return f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

    # ── the 10-K vintages ──
    old16 = facts["history_vintages"][-1]
    eps_rule = ("diluted EPS (on the shares as reclassified at the 2006 IPO, and from 2014-01-22 on the ten-for-one split's basis), each "
                "year from the latest filing that reports it, at the company's figure excluding the special items it lists where a filing "
                "prints it and the company's figure removes only one-offs (the ACN rule: litigation settlements and provisions, the 2006 "
                "stock donation to the MasterCard Foundation, the 2005 incentive-plan catch-up, the 2007-2008 World Cup and "
                "customer-agreement settlements, the termination of the U.S. employee pension plan")
    vintages = []
    prev = old16
    for fy, acc, pub, filed in TENK:
        k = F(acc, "10-K*")
        key = f"k{fy % 100:02d}"
        rows = []
        if fy <= 2019:            # Item 6: five years
            years = [fy - i for i in range(5)]
            sel_ln, sel = k.row(r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
            de_ln, dev = k.row(r"^Diluted earnings per share1? \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+$")
        else:                     # the FY2020 10-K's Item 6 points to the statements: three years
            years = [fy - i for i in range(3)]
            k.quote("The statement of operations data and the cash dividends declared per share for the years ended December 31, 2020, "
                    "2019 and 2018, and the balance sheet data as of December 31, 2020 and 2019, are presented in the audited "
                    "consolidated financial statements of Mastercard Incorporated included in Part II, Item 8.")
            sel_ln, sel = k.row(r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| \(?\d+\)?% \| \d+%$")
            de_ln, dev = k.row(r"^Diluted earnings per share \| [\d.]+ \| [\d.]+ \| [\d.]+ \| \(?\d+\)?% \| \d+%$")
        rev = dict(zip(years, sel))
        gaap5 = dict(zip(years, dev))
        for y in years:
            if y in GAAP_EPS:
                assert gaap5[y] == GAAP_EPS[y], (fy, y, de_ln)
        sh_ln, shv = k.row(r"(?i)^Diluted Weighted-Average Shares Outstanding \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        shy = dict(zip([fy, fy - 1, fy - 2], shv))
        op_ln, opv = k.row(r"^Operating income \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        d = fy_data[fy]
        assert opv[0] == d["op"] and abs(rev[fy] - d["rev"]) < 0.6 and shy[fy] == d["sh"], (fy, opv, rev[fy], shy[fy], d)
        ocf_ln, ocf = k.row(r"^Net cash provided by operating activities \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ppe_ln, ppe = k.row(r"^Purchases of property(,? plant)? and equipment \| \(")
        sw_ln, sw = k.row(r"^Capitalized software \| \(")
        cash_ln, cash = k.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")
        grp_rows, gv, labels = [], {}, []
        for lbl in ("Domestic assessments", "Cross-border volume( fees)?", "Transaction processing( fees)?", "Other revenues",
                    "Gross revenue", r"Rebates and incentives \(contra-revenue\)", "Net revenue"):
            ln, v = k.row(rf"^{lbl} \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| ")
            grp_rows.append(ln)
            name = ln.split(" |")[0]
            gv[name.split(" (")[0]] = v
            labels.append(name.split(" (")[0])
        g, b, n = gv["Gross revenue"], gv["Rebates and incentives"], gv["Net revenue"]
        assert all(abs(g[i] + b[i] - n[i]) < 1.5 for i in range(3)), (fy, g, b, n)
        assert abs(n[0] - rev[fy]) < 0.6, (fy, n[0], rev[fy])
        groups = [[lbl, round(gv[lbl][0] / 1000, 3), r1(pct(gv[lbl][1], gv[lbl][0]))] for lbl in labels[:4]]
        groups.append(["Rebates and incentives", round(b[0] / 1000, 3), r1(pct(-b[1], -b[0]))])
        # the 'why': the 10-K's own words (the spending sentence of FY2017, the economic-trends risk factor from FY2018)
        quotes = [k.quote(re.search(r"Mastercard is a technology company[^.]*\.", k.flat).group(0)),
                  k.quote("The global payments industry depends heavily upon the overall level of consumer, business and government spending."
                          if fy == 2017 else "Adverse economic trends in key countries in which we operate may adversely affect our "
                          "financial performance."),
                  k.quote("We compete worldwide with payment networks such as Visa, American Express, JCB, China UnionPay and Discover, "
                          "among others.")]
        low = k.flat.lower()
        assert "cyclical" not in low and "cloud" not in low and "streaming" not in low and "electric vehicle" not in low, fy
        assert "greenhouse" not in low and "oil and gas" not in low, fy
        ecom = k.quote(re.search(r"(?:We also|Beyond our traditional competitors, we also) compete against new entrants that have "
                                 r"developed alternative payments systems, e-commerce payments systems and payments systems for mobile "
                                 r"devices, as well as physical store locations\.", k.flat).group(0))
        if "climate" in low:
            clim = k.quote(re.search(r"These include [^.]*major environmental events \(including those related to climate change\)\.",
                                     k.flat).group(0))
            et = (f"the FY{fy} 10-K names climate change only among the events that could disrupt its business ('{clim}'); Mastercard "
                  "holds no reserves or refinery")
        else:
            et = f"the FY{fy} 10-K names no climate change, greenhouse gas, oil or gas"
        crypto = k.quote("Technological changes, including continuing developments of technologies in the areas of smart cards and "
                         "devices, contactless and mobile payments, e-commerce, cryptocurrency and block chain technology, machine "
                         "learning and AI, could result in new technologies that may be superior to, or render obsolete, the "
                         "technologies we currently use in our programs and services.")
        theme_words = {
            "CLOUD": f"the FY{fy} 10-K names no cloud",
            "ECOMMERCE": (f"the FY{fy} 10-K's e-commerce is a payments field in which Mastercard's own payment programs compete ('{ecom}'), "
                          "not a retailer's"),
            "STREAMING": f"the FY{fy} 10-K names no streaming",
            "ENERGY_TRANSITION": et,
            "EV": f"the FY{fy} 10-K names no electric vehicle"}
        # EPS: the ten fiscal years to the latest one
        eps = dict(prev["eps_normalized"])
        eps_src = dict(prev["eps_sources"])
        for y in years:
            if y in COMPANY_EPS:
                eps[str(y)], eps_src[str(y)] = COMPANY_EPS[y], fy_data[y]["src"]
            elif y in GAAP_EPS or y == 2014:          # GAAP years: the latest 10-K that reports them (2014 GAAP $3.10, no special item)
                eps[str(y)], eps_src[str(y)] = gaap5[y], S[key]
        revenue = {**prev["revenue_usd_b"], **{str(y): round(rev[y] / 1000, 6) for y in years}}
        revenue_src = {**prev["revenue_sources"], **{str(y): S[key] for y in years}}
        shares = {**prev["diluted_shares_m"], **{str(y): v for y, v in shy.items()}}
        shares_src = {**prev["shares_sources"], **{str(y): S[key] for y in shy}}
        keep = lambda dd: {y: dd[y] for y in sorted(dd) if int(y) > fy - 10}
        eps, eps_src, revenue, revenue_src, shares, shares_src = map(keep, (eps, eps_src, revenue, revenue_src, shares, shares_src))
        assert sorted(eps) == sorted(revenue) == sorted(shares) == [str(y) for y in range(fy - 9, fy + 1)], fy
        carried = {y: s for y, s in revenue_src.items() if s != S[key]}
        pre, tax_rate, pre_txt = fy_pre_tax(fy)
        op_adj = opv[0] + d["sp"]
        comp = {y: v for y, v in COMPANY_EPS.items() if y <= fy}
        gaapy = [y for y in (2019, 2020) if y <= fy]
        # only the items listed by the vintage's own date (the European Commission fine from the FY2018 10-K, the methodology change
        # from the FY2019 10-K)
        norm = (eps_rule + ", the Venezuela deconsolidation charge" + (", the European Commission fine" if fy >= 2018 else "")
                + " and the Tax Act items, which the releases call special items), GAAP otherwise; "
                + ("from the Q2 2019 release the company's non-GAAP figures also exclude gains and losses on equity investments, which "
                   "recur ('" + meth_q + "'), so the years from FY2019 are GAAP while FY2017-FY2018 keep the company's figures ('" + meth_r
                   + "'): a seam; " if fy >= 2019 else "")
                + "the ten fiscal years to the latest one; "
                + ", ".join(f"FY{y} ${x:.2f}" for y, x in sorted(comp.items())) + " are the company's figures (the Q4 releases; GAAP "
                + ", ".join(f"${GAAP_EPS[y]:.2f}" for y in sorted(comp)) + ")"
                + "".join(f"; FY{y} is GAAP ${GAAP_EPS[y]:.2f} (the company's non-GAAP ${NG_EPS[y]:.2f} also removes the equity-investment "
                          "marks)" for y in gaapy)
                + "; the earlier years' company figures are as first published (FY2013 $2.61, FY2015 $3.43, FY2016 $3.77; FY2012 $2.20 on "
                "the split basis), each on its own filing's share basis; FY2014 is GAAP $3.10 (no special item)")
        v = {**prev, "published": pub, "fy_label": f"FY{fy % 100:02d}",
             "sources": [S[key]] + [x for x in dict.fromkeys([eps_src[y] for y in sorted(eps_src)] + list(carried.values())
                                                              + [shares_src[y] for y in sorted(shares_src)]) if x != S[key]],
             "why": " ".join(f"'{q}'" for q in quotes) + ("; no 10-K calls the business cyclical (the economy and spending are a 'why', "
                                                          "not the company's own label: the LOW, SHW, JPM and V reading), so the kind is "
                                                          "DURABLE"),
             "why_tail_builder": True,
             "eps_normalized": eps, "eps_sources": eps_src, "eps_excluded": {}, "eps_first_excluded": {},
             "revenue_usd_b": revenue, "revenue_sources": revenue_src, "diluted_shares_m": shares, "shares_sources": shares_src,
             "carried_from": {"revenue": {y: s for y, s in sorted(carried.items())},
                              "diluted_shares": {y: s for y, s in sorted(shares_src.items()) if s != S[key]}},
             "normalization": norm, "theme_words": theme_words, "crypto_quote": crypto, "crypto_own_quote": None,
             "crypto_note": (f"the FY{fy} 10-K names cryptocurrency among the forms of payment Mastercard competes against and among the "
                             "technological changes; it names no crypto offering of Mastercard's own"),
             "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${opv[0]:,.1f}M" + (
                 f" plus the special items in operating expenses (${d['opex']:,.0f}M as reported, ${d['opex_ng']:,.0f}M excluding them, "
                 f"the Q4 {fy} release)" if d["sp"] else "") + f" over net revenue ${rev[fy]:,.1f}M"),
             "prev_fy_pretax_margin_note": (f"FY{fy % 100:02d} income before income taxes on the EPS basis: {pre_txt}, over net revenue "
                                            f"${rev[fy]:,.0f}M (the Q4 {fy} release)"),
             "rows": [sel_ln, de_ln, sh_ln, op_ln, ocf_ln, ppe_ln, sw_ln, cash_ln] + grp_rows + d["rows"]}
        v.pop("split_note", None)
        ocf_v, capex_v = ocf[0], ppe[0] + sw[0]
        v.update({"prev_fy_op_margin": r2(op_adj / rev[fy] * 100), "prev_fy_pretax_margin": r2(pre / rev[fy] * 100),
                  "tax_rate": tax_rate,
                  "tax_note": (f"FY{fy % 100:02d} tax rate on the EPS basis: " + (f"the release's adjusted effective income tax rate "
                               f"{d['ng_tax']:.1f}%" if fy in COMPANY_EPS else f"${d['tax']:,.0f}M over ${d['pre']:,.0f}M (GAAP)")
                               + f" (the Q4 {fy} release)"),
                  "fcf_b": round((ocf_v + capex_v) / 1e3, 3), "fcf_label": f"FY{fy % 100:02d}",
                  "fcf_note": (f"net cash provided by operating activities ${ocf_v:,.0f}M less purchases of property and equipment and "
                               f"capitalized software ${-capex_v:,.0f}M"),
                  "cash_b": round(cash[0] / 1e3, 3), "groups": groups,
                  "groups_basis": (f"FY{fy % 100:02d} gross revenue by type ({', '.join(x.lower() for x in labels[:4])}), less rebates and "
                                   f"incentives (FY{fy} 10-K's revenue analysis; growth on FY{(fy - 1) % 100:02d})"),
                  "prev_fy_net_to_gross": r2(n[0] / g[0] * 100), "prev_fy_sales_growth": r1(pct(rev[fy - 1], rev[fy]))})
        vintages.append(v)
        prev = v
    assert vintages[-1]["eps_normalized"] == {"2011": 18.7, "2012": 2.2, "2013": 2.61, "2014": 3.1, "2015": 3.43, "2016": 3.77,
                                              "2017": 4.58, "2018": 6.49, "2019": 7.94, "2020": 6.37}, vintages[-1]["eps_normalized"]

    # ── the quarterly prints ──
    prints, prior = [], {}
    q317 = F("0001141391-17-000152", "10-Q*")
    g9_ln, g9v = q317.row(r"^Gross revenue \| 4,868 \| 4,105 \| 19% \| 13,315 \| 11,427 \| 17%$")
    gross_check = {2017: (g9v[2], g9v[3], g9_ln)}
    q3_src = {2017: next(k for k, s in facts["sources"].items() if s["title"] == "MasterCard Incorporated Form 10-Q for Q3 2017")}
    for idx, (q, acc, pub, filed, qacc, qpub, qfiled) in enumerate(PRINTS):
        r = rel[q]
        qn, yr = int(q[1]), int(q[3:])
        rv_ln, rv = r.row(r"^Net Revenue \| [\d,]+ \| [\d,]+")
        ox_ln, ox = r.row(r"^Total operating expenses \| [\d,]+ \| [\d,]+")
        op_ln, op = r.row(r"^Operating income \| [\d,]+ \| [\d,]+")
        eg_ln, eg = r.row(r"^Diluted Earnings per Share \| [\d.]+ \| [\d.]+")
        sh_ln, sh = r.row(r"(?i)^Diluted Weighted-Average Shares Outstanding \| [\d,]+ \| [\d,]+")
        ar_ln, ar = r.row(r"^Accounts receivable \| [\d,]+ \| [\d,]+$")
        cash_ln, cash = r.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")
        ltd_ln, ltd_v = r.row(r"^Long-term debt \| [\d,]+ \| [\d,]+$")
        # the reconciliation of the quarter and the year-ago quarter
        # (a release prints no table for a quarter with no special item and no equity-investment line: its figures are the statement's)
        t1 = recon(r, f"Three Months Ended {MONTH_END[qn]}, {yr}")
        t0 = recon(r, f"Three Months Ended {MONTH_END[qn]}, {yr - 1}")
        none = lambda c: (None, {"opex": ox[c], "eps": eg[c], "tax_pct": None}, None, {"opex": ox[c], "eps": eg[c], "tax_pct": None}, [])
        g_ln, gc, n_ln, nc, items = t1 or none(0)
        g0_ln, gc0, n0_ln, nc0, items0 = t0 or none(1)
        assert (gc["opex"], gc0["opex"]) == (ox[0], ox[1]) and (gc["eps"], gc0["eps"]) == (eg[0], eg[1]), (q, gc, gc0, ox, eg)
        sp = [gc["opex"] - nc["opex"], gc0["opex"] - nc0["opex"]]
        gaap_basis = idx >= gaap_idx
        eq, eq0 = (eg[0], eg[1]) if gaap_basis else (nc["eps"], nc0["eps"])
        # gross revenues
        gross_later = None
        if qacc:
            t = F(qacc, "10-Q*")
            g_rl, gv = t.row(r"^Gross revenue \| [\d,]+ \| [\d,]+ \| ")
            gross_m, gross_prior_m = gv[0], gv[1]
            g_rows = [g_rl]
            g_txt = f"gross revenue ${gv[0]:,.0f}M vs ${gv[1]:,.0f}M (the 10-Q's revenue table, its own year-ago column)"
            gross_src, gross_pub = S["q" + q], qpub
            if qn == 3:
                gross_check[yr] = (gv[3], gv[4], g_rl) if len(gv) >= 6 else (gv[2], gv[3], g_rl)
                q3_src[yr] = S["q" + q]
        else:                   # a Q4 release prints no gross revenue and files no presentation: n/r until the 10-K
            assert "gross revenue" not in r.flat.lower(), q
            gross_m = gross_prior_m = None
            g_rows = []
            g_txt = "gross revenue not reported (the release prints none and no presentation is filed: the net-to-gross signal is n/r)"
            gross_src, gross_pub = None, pub
            kk = F(TENK[yr - 2017][1], "10-K*")
            ky_ln, ky = kk.row(r"^Gross revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ")
            g9, g90, g9row = gross_check[yr]
            gross_later = {"published": TENK[yr - 2017][2], "source": S[f"k{yr % 100:02d}"], "gross_m": ky[0] - g9,
                           "gross_prior_m": ky[1] - g90, "rows": [ky_ln, g9row],
                           "note": (f"gross revenue ${ky[0] - g9:,.0f}M vs ${ky[1] - g90:,.0f}M: the FY{yr} 10-K's year (${ky[0]:,.0f}M vs "
                                    f"${ky[1]:,.0f}M) less the Q3 {yr} 10-Q's nine months (${g9:,.0f}M vs ${g90:,.0f}M), from the 10-K's "
                                    "date (the 2016 gross_later encoding)")}
            prev_q4 = next((p for p in prints if p["quarter"] == f"Q4 {yr - 1}"), old_prints.get(f"Q4 {yr - 1}"))
            prev_g = prev_q4.get("gross_later", {}).get("gross_m", prev_q4["raw"]["gross_m"])
            assert abs(gross_later["gross_prior_m"] - prev_g) < 0.6, (q, "year-ago gross", gross_later["gross_prior_m"], prev_g)
        # the year-ago receivables: the year-ago release's balance sheet (Q4: this release's own December 31 column)
        pq = f"Q{qn} {yr - 1}"
        if qn == 4:
            ar_prior_m, ar0_ln, ar_prior_src, day = ar[1], ar_ln, S["r" + q], f"{yr - 1}-12-31"
        else:
            src_p = prior.get(pq) or {"ar_ln": old_prints[pq]["rows"]["ar"], "ar_m": old_prints[pq]["raw"]["receivables_m"],
                                       "src": old_prints[pq]["source"], "period_end": old_prints[pq]["period_end"]}
            ar0_ln, ar_prior_m, ar_prior_src, day = src_p["ar_ln"], src_p["ar_m"], src_p["src"], src_p["period_end"]
        pp = prints[-1] if prints else old_prints["Q3 2017"]
        prev_q_m, pr_ln = pp["raw"]["sales_m"], pp["rows"]["rev"]
        period_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn]
        raw = {"sales_m": rv[0], "sales_prior_m": rv[1], "sales_prev_q_m": prev_q_m,
               "gross_m": gross_m, "gross_prior_m": gross_prior_m,
               "opex_m": ox[0], "opex_prior_m": ox[1], "special_m": sp[0], "special_prior_m": sp[1],
               "op_income_m": op[0], "op_income_prior_m": op[1], "receivables_m": ar[0], "receivables_prior_m": ar_prior_m}
        rows = {"rev": rv_ln, "opex": ox_ln, "op": op_ln, "eps": eg_ln, "sh": sh_ln, "ar": ar_ln, "cash": cash_ln, "ltd": ltd_ln,
                "ar_prior": ar0_ln, "prev_q_revenue": pr_ln}
        for kk_, ln_ in (("recon", g_ln), ("recon_ng", n_ln), ("recon_prior", g0_ln), ("recon_ng_prior", n0_ln)):
            if ln_:
                rows[kk_] = ln_
        for j, gr in enumerate(g_rows):
            rows[f"gross{j + 1}"] = gr
        der = derived_nr(raw)
        el = ELSEWHERE.search(r.flat)
        assert el, q
        elsewhere = r.quote(el.group(0))
        if gaap_basis:
            eps_note = (f"diluted EPS {fmt(eg[0])} vs {fmt(eg[1])} as reported (GAAP: from the Q2 2019 release the company's non-GAAP "
                        f"EPS also excludes gains and losses on equity investments, which recur; its figures {fmt(nc['eps'])} vs "
                        f"{fmt(nc0['eps'])})")
        elif (eq, eq0) != (eg[0], eg[1]):
            eps_note = (f"diluted EPS excluding special items {fmt(eq)} vs {fmt(eq0)} (the release's reconciliation; GAAP {fmt(eg[0])} "
                        f"vs {fmt(eg[1])})")
        else:
            eps_note = f"diluted EPS {fmt(eq)} vs {fmt(eq0)} (the release reconciles no special item in either quarter)"
        lab = lambda its: ", ".join(re.sub(r"\s*\d+(,\d+)*$", "", x) for x in its if not x.startswith("(Gains)")) or "none"
        if any(sp):
            special_note = (f"operating expenses ${ox[0]:,.0f}M as reported and ${nc['opex']:,.0f}M excluding special items, against "
                            f"${ox[1]:,.0f}M and ${nc0['opex']:,.0f}M a year earlier (the release's reconciliation; the quarter's items: "
                            f"{lab(items)}; the year-ago quarter's: {lab(items0)}): the special items in operating expenses leave the "
                            "operating margin and the expense signal, as the reconciliation does")
        else:
            special_note = "no special item in either quarter's operating expenses (the release's reconciliation)"
        p = {"quarter": q, "fy": yr, "q": qn, "published": pub, "source": S["r" + q], "release": G.rel_day(pub, filed),
             "release_time": filed, "period_end": f"{yr}-{period_end}", "raw": raw, "rows": rows,
             "extra_sources": [x for x in dict.fromkeys(([gross_src] if gross_src and gross_src != S["r" + q] else []) + [ar_prior_src])
                               if x != S["r" + q]],
             "gross_published": gross_pub, **der,
             "sales_b": round(raw["sales_m"] / 1000, 3), "eps_q": eq, "eps_q_prior": eq0, "diluted_shares_m": sh[0],
             "receivables_b": round(raw["receivables_m"] / 1000, 3), "cash_b": round(cash[0] / 1000, 3),
             "sales_note": (f"net revenue ${raw['sales_m']:,.1f}M vs ${raw['sales_prior_m']:,.1f}M a year earlier, ${prev_q_m:,.1f}M the "
                            f"quarter before; {g_txt}"),
             "receivables_note": f"accounts receivable ${raw['receivables_m']:,.1f}M ({yr}-{period_end}) vs ${ar_prior_m:,.1f}M a year earlier ({day})",
             "eps_note": eps_note, "eps_basis": "GAAP" if gaap_basis else "company",
             "shares_note": f"diluted weighted average shares {sh[0]:.0f}M (the release rounds to millions)",
             "debt_note": f"long-term debt ${ltd_v[0]:,.1f}M",
             "special_note": special_note,
             "next_print": f"Q{qn % 4 + 1} {yr + (1 if qn == 4 else 0)} print",
             "outlook_words": None, "outlook_fy": yr + 1 if qn == 4 else yr, "outlook_headings": None,
             "outlook_elsewhere": elsewhere,
             "note": ("ASC 606 from 2018-01-01 without restating 2017: the year-ago column is as published under the earlier standard ('"
                      + r.quote("The new revenue recognition rules and acquisitions contributed 4 and 2.5 percentage points to this growth, "
                                "respectively.") + "')" if q == "Q1 2018" else
                      "ASC 606 from 2018-01-01 without restating 2017: the year-ago column is as published under the earlier standard"
                      if yr == 2018 else None)}
        if gross_later:
            p["gross_later"] = gross_later
        prior[q] = {"ar_ln": ar_ln, "ar_m": ar[0], "src": S["r" + q], "period_end": f"{yr}-{period_end}"}
        if qn == 4:
            d = fy_data[yr]
            pre, tax_rate, pre_txt = fy_pre_tax(yr)
            fe = fy_eps(yr)
            a_ = {"fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": fe, "revenue_usd_b": round(d["rev"] / 1000, 6),
                  "diluted_shares_m": d["sh"],
                  "normalization_note": (f"FY{yr % 100:02d} ${fe:.2f}" + (f", the company's figure excluding special items (GAAP "
                                         f"{fmt(GAAP_EPS[yr])})" if yr in COMPANY_EPS else f" (GAAP; the company's non-GAAP "
                                         f"{fmt(NG_EPS[yr])} also removes the equity-investment marks)")
                                         + f", from the Q4 {yr} release until the FY{yr} 10-K"),
                  "op_margin": r2((d["op"] + d["sp"]) / d["rev"] * 100),
                  "op_margin_note": (f"FY{yr % 100:02d} operating income ${d['op']:,.1f}M" + (
                      f" plus the special items in operating expenses (${d['opex']:,.0f}M as reported, ${d['opex_ng']:,.0f}M excluding "
                      "them)" if d["sp"] else "") + f" over net revenue ${d['rev']:,.1f}M (the Q4 release)"),
                  "pretax_margin": r2(pre / d["rev"] * 100),
                  "pretax_margin_note": (f"FY{yr % 100:02d} income before income taxes on the EPS basis, {pre_txt}, over net revenue (the "
                                         "Q4 release's statement and reconciliation)"),
                  "sales_growth": r1(pct(d["rev0"], d["rev"])), "tax_rate": tax_rate,
                  "tax_note": f"FY{yr % 100:02d} tax rate on the EPS basis",
                  "rows": list(d["rows"]),
                  "net_to_gross": None,
                  "groups": [["Net revenue", round(d["rev"] / 1000, 3), r1(pct(d["rev0"], d["rev"]))]],
                  "groups_basis": (f"FY{yr % 100:02d} net revenue (the Q4 release prints no gross revenue, so no split into gross revenue "
                                   "and rebates); growth on the year before")}
            p["fy_actual"] = a_
            if q3_src.get(yr):
                p["extra_sources"] = p["extra_sources"] + [q3_src[yr]]
        prints.append(p)
    # the year-ago quarter in each print against the year-ago print's own quarter (each print uses its own column)
    allp = {**old_prints, **{p["quarter"]: p for p in prints}}
    revised = []
    for p in prints:
        y = allp[f"Q{p['q']} {p['fy'] - 1}"]
        if abs(y["raw"]["sales_m"] - p["raw"]["sales_prior_m"]) > 0.6:
            revised.append((p["quarter"], "sales", y["raw"]["sales_m"], p["raw"]["sales_prior_m"]))
        yg = y.get("gross_later", {}).get("gross_m", y["raw"]["gross_m"])
        if p["raw"]["gross_m"] is not None and yg is not None and abs(yg - p["raw"]["gross_prior_m"]) > 0.6:
            revised.append((p["quarter"], "gross", yg, p["raw"]["gross_prior_m"]))
    print("year-ago columns that differ from the year-ago print (each print uses its own):", revised)

    # ── the 2020 outlook 8-Ks ──
    ga, gb = F(GUIDE8K[0][1], "EX-99.1*"), F(GUIDE8K[1][1], "EX-99.1*")
    ga_q = ga.quote("Under these circumstances, we would expect year-over-year net revenue growth of 9-10% in the first quarter on a "
                    "currency-neutral basis, excluding acquisitions.")
    ga_fy = ga.quote("If the impact is limited to the first quarter only, we expect that our 2020 annual year-over-year net revenue growth "
                     "rate would be at the low end of the low-teens range, on a currency-neutral basis, excluding acquisitions.")
    ga_row, _ = ga.row(r"^Non-GAAP Growth, currency neutral, excluding acquisitions \| Low double-digits \| 9-10% \| Low-teens \| "
                       r"Low end of low-teens$")
    ga_gaap, _ = ga.row(r"^Forecasted Growth - GAAP 1 \| Low double-digits \| High end of high single-digits \| Mid-teens \| Mid-teens$")
    gb_q = gb.quote("First quarter growth in net revenue in the low-single-digits range.")
    gb_w = gb.quote("However, due to the speed with which the COVID-19 situation is developing and the unknown duration and severity of "
                    "the event, we are suspending our annual 2020 outlook for both net revenue and operating expense growth at this time.")
    gb_row, _ = gb.row(r"^Non-GAAP Growth, currency neutral, excluding acquisitions \| 9-10% \| Low-single-digits \| ")
    guides = [
        {"published": GUIDE8K[0][2], "source": S["g20a"], "doc": "the 8-K of 2020-02-24", "quarter": "Q1 2020", "fy": 2020,
         "q_rev_growth": [9.0, 10.0], "basis": "non-GAAP, currency-neutral, excluding acquisitions", "quote": ga_q,
         "gaap_words": "High end of high single-digits", "fy_words": ga_fy, "rows": [ga_row, ga_gaap],
         "note": ("the Q1 2020 net revenue growth guide on a currency-neutral basis excluding acquisitions, BASE's next-quarter input (the "
                  "organic-range reading); its GAAP growth is words ('High end of high single-digits') and the fiscal year's words "
                  "give no field")},
        {"published": GUIDE8K[1][2], "source": S["g20b"], "doc": "the 8-K of 2020-03-24", "quarter": "Q1 2020", "fy": 2020,
         "q_rev_growth": None, "basis": "non-GAAP, currency-neutral, excluding acquisitions", "quote": gb_q, "words": "low-single-digits",
         "withdrawn_fy": gb_w, "rows": [gb_row],
         "note": ("the Q1 2020 guide revised in words ('low-single-digits') and the 2020 outlook suspended: the later guide for the same "
                  "quarter replaces the 9-10%, and words give no field")}]

    dividends = list(facts["dividends"])
    for fy, rate in ((2017, 0.25), (2018, 0.33), (2019, 0.40), (2020, 0.44)):
        k = F(TENK[fy - 2017][1], "10-K*")
        rx = re.search(r"On (December \d+, " + str(fy) + r"), our Board of Directors declared a quarterly cash dividend of \$"
                       + f"{rate:.2f}" + r" per share paid on [^.]*\.", k.flat)
        assert rx, (fy, rate)
        dividends.append({"published": TENK[fy - 2017][2], "quarterly": rate, "source": S[f"k{fy % 100:02d}"],
                          "note": f"${rate:.2f} a quarter, declared {rx.group(1)} (the FY{fy} 10-K, the first filing that states it)",
                          "quote": k.quote(rx.group(0))})

    facts["history_vintages"] = facts["history_vintages"] + vintages
    facts["prints"] = facts["prints"] + prints
    facts["guides"] = guides
    facts["dividends"] = dividends
    facts["sources"] = dict(sorted(facts["sources"].items(), key=lambda kv: int(kv[0][2:])))
    # every 2008-2017 fact unchanged
    old = json.loads(before)
    assert facts["prints"][:42] == old["prints"] and facts["history_vintages"][:11] == old["history_vintages"]
    assert all(facts["sources"][k] == v for k, v in old["sources"].items()) and facts["dividends"][:7] == old["dividends"]
    assert facts["rule_t"] == old["rule_t"]
    with open(a.sheet, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(R, "checklist_ma_1821.json"), "w", encoding="utf-8") as fh:
        json.dump(G.CHECK, fh, indent=1, ensure_ascii=False)
    print(f"wrote {a.sheet}: {len(facts['prints'])} prints, {len(facts['history_vintages'])} vintages, "
          f"{sum(len(v) for v in G.CHECK.values())} new checked strings")
    for p in prints:
        print(p["quarter"], p["published"], p["sales_pct"], p["net_to_gross_bp"], p["opex_gap_pp"], p["receivables_gap_pp"],
              p["op_margin_bp"], p["eps_q"], p["eps_q_prior"], p["raw"]["special_m"], p["raw"]["special_prior_m"])


def derived_nr(raw):
    """gen_ma.derived, with the net-to-gross share None where a print reports no gross revenue (each Q4 until its 10-K)."""
    if raw["gross_m"] is not None:
        return G.derived(raw)
    d = G.derived({**raw, "gross_m": 1.0, "gross_prior_m": 1.0})
    d.update(net_to_gross=None, net_to_gross_bp=None)
    return d


if __name__ == "__main__":
    main()
