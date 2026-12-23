#!/usr/bin/env python3
"""Extend retro/facts/PSX.json (Phillips 66) to 2022-2026: the Q4 2021 to Q3 2026 earnings releases with their supplemental data, the
FY2021 to FY2025 10-Ks, the 10-Qs that print CPChem's volumes, dividends and repurchase authorizations, and the announced deals.

It first runs gen_psx_1821.py (unchanged, which runs the two earlier generators) on the same folder, checks that sheet against the committed
2012-2021 one by its hash, and only appends to it: every earlier fact stays as it was. The discipline is the same: each figure from its own
labelled row, each quoted sentence asserted present in its own filing, every derived figure computed here, and a verbatim checklist. Method
and calls: retro/README.md, "PSX 2022-2026". Run:

    python3 retro/tools/edgar.py index 1534701 <dir>
    python3 retro/tools/edgar.py fetch 1534701 <dir> --from 2011-11-01 --to 2026-12-22 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-4 S-4/A 424B3 424B2 S-3ASR
    python3 -I retro/generators/psx/gen_psx_2226.py --filings <dir> [--out retro/facts/PSX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_psx_2226.json

A later range appends with its own generator in the same way, asserting this sheet unchanged.
"""
import argparse
import contextlib
import copy
import hashlib
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote; outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PSX.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_psx_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
BASE_SHA = "fbb3b660c76a4abd328d38fde3f1ecf40a5dbcb51278d4fa83f68e9cd6b8bb38"   # the 2012-2021 sheet as committed

with tempfile.TemporaryDirectory() as tmp:      # the 2018-2021 generator, run as it is; its helpers are reused below
    base_out = os.path.join(tmp, "base.json")
    argv, sys.argv = sys.argv, ["gen_psx_1821.py", "--filings", SP, "--out", base_out, "--checklist", os.path.join(tmp, "ck.json")]
    J = {"__name__": "gen_psx_1821", "__file__": os.path.join(HERE, "gen_psx_1821.py"), "__doc__": ""}
    with open(J["__file__"], encoding="utf-8") as fh, contextlib.redirect_stdout(io.StringIO()):
        exec(compile(fh.read(), J["__file__"], "exec"), J)
    sys.argv = argv
    with open(base_out, "rb") as fh:
        raw = fh.read()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2012-2021 facts differ from the committed sheet"
base = json.loads(raw)
G, first, derived, ADJ_ROW, GAAP_ROW = (J[k] for k in ("G", "first", "derived", "ADJ_ROW", "GAAP_ROW"))
G["CUT"] = "2026-12-18"
path, lines, quote, cells, num, row = (G[k] for k in ("path", "lines", "quote", "cells", "num", "row"))
anchor, pct, ser, total_row, one_off, per, CHECK = (G[k] for k in ("anchor", "pct", "ser", "total_row", "one_off", "per", "CHECK"))
SOURCES, KEEP = G["SOURCES"], G["KEEP"]
for p in CHECK:                                   # this batch's checklist holds its own strings only
    CHECK[p] = []
assert len(SOURCES) == 66

# ── the filings ──────────────────────────────────────────────────────────────
# (quarter, fiscal year, quarter number, the release's accession, the 10-Q's accession)
K = "0001534701-"
RELS = [("Q4 2021", 2021, 4, K + "22-000037", None), ("Q1 2022", 2022, 1, K + "22-000100", K + "22-000103"),
        ("Q2 2022", 2022, 2, K + "22-000139", K + "22-000143"), ("Q3 2022", 2022, 3, K + "22-000176", K + "22-000185"),
        ("Q4 2022", 2022, 4, K + "23-000030", None), ("Q1 2023", 2023, 1, K + "23-000076", K + "23-000080"),
        ("Q2 2023", 2023, 2, K + "23-000115", K + "23-000123"), ("Q3 2023", 2023, 3, K + "23-000145", K + "23-000148"),
        ("Q4 2023", 2023, 4, K + "24-000030", None), ("Q1 2024", 2024, 1, K + "24-000101", K + "24-000104"),
        ("Q2 2024", 2024, 2, K + "24-000129", K + "24-000132"), ("Q3 2024", 2024, 3, K + "24-000163", K + "24-000166"),
        ("Q4 2024", 2024, 4, K + "25-000035", None), ("Q1 2025", 2025, 1, K + "25-000092", K + "25-000094"),
        ("Q2 2025", 2025, 2, K + "25-000134", K + "25-000137"), ("Q3 2025", 2025, 3, K + "25-000153", K + "25-000155"),
        ("Q4 2025", 2025, 4, K + "26-000003", None), ("Q1 2026", 2026, 1, K + "26-000020", K + "26-000022"),
        ("Q2 2026", 2026, 2, K + "26-000030", K + "26-000032"), ("Q3 2026", 2026, 3, K + "26-000035", K + "26-000037")]
KS = {2021: K + "22-000078", 2022: K + "23-000053", 2023: K + "24-000078", 2024: K + "25-000074", 2025: K + "26-000006"}
# the 8-Ks that announce or close a purchase or a sale, each added after the quarter it follows
DEALS_8K = {"Q2 2022": [("dcp_jv", "0001193125-22-223707", "EX-99.2__*", "Phillips 66 8-K of 2022-08-18, exhibit 99.2: realignment of its interests in "
                                                                       "DCP Midstream and Gray Oak Pipeline")],
            "Q3 2022": [("supp", K + "22-000189", "EX-99.1__*", "Phillips 66 8-K of 2022-11-09, exhibit 99.1: Q3 2022 supplemental data with the "
                                                              "consolidated statement of operations"),
                        ("dcp_agreed", "0001193125-23-003066", "8-K__*", "Phillips 66 8-K of 2023-01-06: merger agreement with DCP Midstream, LP")],
            "Q1 2023": [("dcp_closed", "0001193125-23-167467", "8-K__*", "Phillips 66 8-K of 2023-06-15: completion of the DCP Midstream, LP merger")],
            "Q2 2024": [("coop", K + "24-000157", "8-K__*", "Phillips 66 8-K of 2024-10-15: agreement to sell its interest in Coop Mineraloel AG")],
            "Q3 2024": [("epic", "0001193125-25-002491", "8-K__*", "Phillips 66 8-K of 2025-01-07: agreement to buy EPIC Y-Grade")],
            "Q4 2024": [("epic_closed", "0001193125-25-070544", "8-K__*", "Phillips 66 8-K of 2025-04-01: completion of the EPIC Y-Grade purchase")],
            "Q1 2025": [("jet", "0001193125-25-120396", "8-K__*", "Phillips 66 8-K of 2025-05-15: agreement to sell 65 percent of its Germany and "
                                                                "Austria retail marketing business")],
            "Q2 2025": [("wrb", "0001193125-25-198846", "8-K__*", "Phillips 66 8-K of 2025-09-09: agreement to buy the rest of WRB Refining LP")]}
sid_no = len(SOURCES)


def add(acc, pattern, title):
    global sid_no
    sid_no += 1
    p, day = G["source"](f"PSX{sid_no}", acc, pattern, title)
    return dict(sid=f"PSX{sid_no}", p=p, day=day)


rel, ten, tenq, ev = {}, {}, {}, {}
for q, fy, qn, acc, acc_q in RELS:
    x = add(acc, "EX-99.2__*", f"Phillips 66 {q} earnings release and supplemental data (8-K, exhibits 99.1 and 99.2)")
    rel[q] = dict(sid=x["sid"], p1=path(acc, "EX-99.1__*.rows.txt"), p2=x["p"], day=x["day"])
    if acc_q:
        tenq[q] = add(acc_q, "10-Q__*", f"Phillips 66 {q} 10-Q")
    if qn == 4:
        ten[fy] = add(KS[fy], "10-K__*", f"Phillips 66 FY{fy} 10-K")
    for name, a8, pat, title in DEALS_8K.get(q, []):
        ev[name] = add(a8, pat, title)

# ── the releases ─────────────────────────────────────────────────────────────
WORDS = {   # company-wide figures about the period ahead that are not a guide of revenue, EPS or a margin: shown only
    "Q4 2021": "Approved 2022 capital program of $1.9 billion",
    "Q1 2022": "The company added a 2050 greenhouse gas emissions intensity reduction target to reduce Scope 1 and Scope 2 emissions by 50% from "
               "its operations, below 2019 levels.",
    "Q2 2022": "Additionally, we are transforming our business to achieve sustained annual cost savings of at least $700 million to ensure we "
               "remain competitive in any market environment.",
    "Q4 2022": "Approved $2 billion 2023 capital program",
    "Q1 2023": "Phillips 66 is on track to deliver $1 billion in run-rate savings by the end of 2023 under its business transformation initiative.",
    "Q2 2023": "Phillips 66’s business transformation is on track to deliver $1 billion in run-rate savings by the end of 2023.",
    "Q3 2023": "Raise mid-cycle adjusted EBITDA growth target to $4 billion by 2025",
    "Q4 2023": "Phillips 66 is executing its strategic priorities to increase mid-cycle adjusted EBITDA by $4 billion to $14 billion by 2025 and "
               "grow shareholder distributions.",
    "Q1 2024": "Phillips 66 is executing its strategic priorities to increase mid-cycle adjusted EBITDA to $14 billion by 2025 and return over 50% "
               "of operating cash flow to shareholders.",
    "Q2 2024": "Distributed $11.2 billion through share repurchases and dividends since July 2022 and on pace to achieve the company’s $13 billion "
               "to $15 billion target by year end.",
    "Q3 2024": "Distributed $12.5 billion through share repurchases and dividends since July 2022 and on pace to achieve the company’s $13 billion "
               "to $15 billion target by year-end.",
    "Q4 2024": "growing Midstream and Chemicals mid-cycle adjusted EBITDA $1 billion in total by 2027",
    "Q4 2025": "Announced 2026 capital budget of $2.4 billion, including $1.1 billion for sustaining capital and $1.3 billion for organic growth "
               "capital.",
    "Q3 2026": "We target returning more than 50% of net operating cash flow to shareholders and delivering attractive, sustainable dividend growth "
               "across commodity cycles."}


DCP, WRB = ("sales_note", "sales consolidate DCP Midstream from August 18, 2022, "), ("production_note", "production counts all of WRB Refining from "
                                                                                   "October 1, 2025, and half of it in the year-ago quarter")
BASIS = {   # a growth rate across a consolidation, as reported: the print says so
    **{q: (DCP[0], DCP[1] + "while the year-ago quarter's do not") for q in ("Q3 2022", "Q4 2022", "Q1 2023", "Q2 2023")},
    "Q3 2023": (DCP[0], DCP[1] + "so only part of the year-ago quarter's do"), **{q: WRB for q in ("Q4 2025", "Q1 2026", "Q2 2026", "Q3 2026")}}


def layout(p2, fy, qn):
    """Columns of the quarter, its year-ago quarter, this year's and last year's totals; this year first, quarters not yet ended left out."""
    ls = lines(p2)
    i = ls.index("Phillips 66 Earnings Release Supplemental Data") + 1
    assert re.sub(r"[ *¹]+$", "", ls[i]) == ("CONSOLIDATED STATEMENT OF OPERATIONS" if fy < 2023 else "CONSOLIDATED INCOME STATEMENT"), ls[i]
    assert [x.strip() for x in ls[i + 3].split("|")] == ["1st Qtr", "2nd Qtr", "3rd Qtr", "4th Qtr", "YTD"] * 2, ls[i + 3]
    want = {f"{fy} | {fy - 1}"}
    head = {ls[i + 2]} | {x for x in ls if re.fullmatch(r"20\d\d \| 20\d\d", x)}
    if (fy, qn) == (2026, 1):                     # this exhibit heads its first table '2025 | 2025'; its other tables read '2026 | 2025'
        assert ls[i + 2] == "2025 | 2025" and head == want | {"2025 | 2025"}, head
    else:
        assert head == want, (fy, qn, head)
    return qn - 1, qn + 1 + qn - 1, qn, qn + 1 + 4, qn + 1 + 5


HEADS = {"Refined Petroleum Products Sales (MB/D)": "refined petroleum products sales", "Refined Products Sales (MB/D)": "refined products sales"}


def operating(p2):
    """Worldwide refinery production and marketing's product sales, every column, and the heading of the latter."""
    ls = lines(p2)
    k = [i for i, x in enumerate(ls) if x.startswith("Worldwide") and "Equity Affiliates" in x][-1]
    head = next(x for x in ls if x in HEADS)
    m = ls.index(head)
    m = next(i for i in range(m, m + 20) if ls[i] == "Worldwide Marketing")
    assert not any(x.startswith("Externally Marketed Sales Volumes") for x in ls), p2   # CPChem's volumes left the releases in 2018
    return {"prod": row(p2, "Total", start=k), "products": row(p2, "Total", start=m)}, head


def table(p2):
    """The rows a print reads from the supplemental data, every column."""
    ls = lines(p2)
    e = anchor(ls, "Per Share of Common Stock")
    s = next(i for i, x in enumerate(ls) if "Average Common Shares Outstanding" in x)
    op, head = operating(p2)
    return {"ns": row(p2, "Sales and other operating revenues"), "pti": first(p2, r"Income( \(loss\))? before income taxes \|"),
            "tax": first(p2, r"Income tax expense( \(benefit\))? \|"),
            "ni": first(p2, r"Net (Income|Income \(Loss\)) Attributable to Phillips 66 \|"),
            "eps": first(p2, r"Diluted \|", e), "sh": first(p2, r"Diluted \|", s), **op}, head


seen = {f"Q{p['q']} {p['fy']}": p["raw"] for p in base["prints"]}
prints, recasts, year = [], [], {}
for q, fy, qn, _, _ in RELS:
    x = rel[q]
    p2 = ev["supp"]["p"] if q == "Q3 2022" else x["p2"]   # Q3 2022's exhibit has no consolidated statement; the 8-K of 2022-11-09 adds it
    c, y, yc, yp, width = layout(p2, fy, qn)
    t, head = table(p2)
    assert all(len(v) == width for v in t.values()), (q, width, {k: len(v) for k, v in t.items()})
    if q == "Q3 2022":
        assert not [l for l in lines(x["p2"]) + lines(x["p1"]) if l.startswith("Sales and other operating revenues")]
        assert operating(x["p2"]) == ({k: t[k] for k in ("prod", "products")}, head)      # the rest is in the release itself
        assert first(x["p1"], r"Pre-Tax Income \| 7,158")[0] == t["pti"][c] and first(x["p1"], r"Phillips 66 \| 5,391")[0] == t["ni"][c]
        quote(x["p1"], "Reported third-quarter earnings of $5.4 billion or $11.16 per share; adjusted earnings of $3.1 billion or $6.46 per share")
        assert t["eps"][c] == 11.16
    chem, chem_src = (None, None), None
    if qn < 4:                                    # the 10-Q prints CPChem's volumes, by line and total in 2022, the total alone from 2023
        lab = "CPChem Externally Marketed Sales Volumes*"
        v = total_row(tenq[q]["p"], lab, "Specialties") if fy == 2022 else row(tenq[q]["p"], lab)
        assert len(v) == (2 if qn == 1 else 4), (q, v)
        chem, chem_src = (v[0], v[1]), tenq[q]["sid"]
    r = {"ns_m": t["ns"][c], "ns_prior_m": t["ns"][y], "pti_m": t["pti"][c], "pti_prior_m": t["pti"][y], "ni_m": t["ni"][c],
         "eps_q": t["eps"][c], "eps_q_prior": t["eps"][y], "dil_sh_m": round(t["sh"][c] / 1000, 3), "prod": t["prod"][c],
         "prod_prior": t["prod"][y], "products": t["products"][c], "products_prior": t["products"][y], "chem": chem[0], "chem_prior": chem[1]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.02, (q, r)
    year[(fy, qn)] = ({k: v[yc] for k, v in t.items()}, {k: v[yp] for k, v in t.items()})
    old = seen[f"Q{qn} {fy - 1}"]
    for k in ("ns_m", "pti_m", "eps_q", "prod", "products", "chem"):   # the year-ago quarter as this filing shows it, against its first print
        now = r[k.replace("_m", "_prior_m") if k.endswith("_m") else k + "_prior"]
        if old[k] != now and now is not None:
            assert k in ("prod", "products", "chem"), (q, k, old[k], now)      # no consolidated figure restated
            recasts.append(f"{q}: year-ago {k} {old[k]} -> {now}")
    seen[q] = r
    if q == "Q3 2022":                            # this release prints per-share figures in its text only (quoted above)
        adj = [6.46]
    else:
        adj, gaap = first(x["p1"], ADJ_ROW), first(x["p1"], GAAP_ROW)
        assert gaap[0] == r["eps_q"], (q, gaap, r["eps_q"])
    guide = {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}
    if q in WORDS:
        guide["shown_only"] = quote(x["p1"], WORDS[q])
    p = {"quarter": q, "fy": fy, "q": qn, "published": x["day"], "source": x["sid"], "release": x["day"],
         "release_time": SOURCES[x["sid"]]["filed"] + "; the webcast later that day", "raw": r,
         "products_label": HEADS[head], "eps_adjusted": adj[0], **derived(r),
         "shares_note": "the quarter's average diluted shares, as the release prints them",
         "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (the release date was not yet public)", "guide": guide}
    if chem_src:
        p["chem_source"] = chem_src
    if q == "Q3 2022":
        p["sales_source"] = ev["supp"]["sid"]
        p["shares_note"] = "the quarter's average diluted shares, as the 8-K of 2022-11-09 prints them"
    if q in BASIS:
        p[BASIS[q][0]] = BASIS[q][1] + " (growth as reported)"
    prints.append(p)
    assert re.search(r"webcast at (noon|1 p\.m)", " ".join(lines(x["p1"]))), q

quote(rel["Q3 2022"]["p1"], "starting on August 18, 2022, the company’s financial results reflect the consolidation of DCP Midstream, LP and its general "
                            "partner entities")
for q in ("Q4 2025", "Q1 2026", "Q2 2026", "Q3 2026"):
    quote(rel[q]["p1"], "beginning October 1, 2025, includes 100% of Borger Refinery and Wood River Refinery consolidated due to the acquisition of "
                        "the remaining 50% of WRB")

# ── the full years in the Q4 releases ────────────────────────────────────────
last_k = base["history_vintages"][-1]
ADJ, GAAP, TESTS = dict(last_k["eps_normalized"]), dict(last_k["eps_gaap"]), dict(last_k["one_off_tests"])
EXCLUDED = dict(last_k["eps_excluded"])
assert list(EXCLUDED) == ["2020"]
ITEMS = {   # the special items each Q4 release's own table removes, by its line names
    2021: ("impairments ($1,496M before tax), the Alliance Refinery's shutdown costs, pension settlements, storm costs, regulatory compliance "
           "costs and certain tax impacts",
           ("Impairments", "Alliance shutdown-related costs††", "Pension settlement expense", "Regulatory compliance costs")),
    2022: ("the gain on consolidating DCP Midstream ($3,013M before tax), restructuring costs, regulatory compliance costs, the Alliance "
           "Refinery's shutdown costs, merger costs and hurricane costs",
           ("Gain on consolidation", "Restructuring costs2", "Regulatory compliance costs", "Merger transaction costs")),
    2023: ("restructuring costs, gains on asset dispositions, a loss on redeeming DCP debt, a legal accrual, a change in the inventory method of "
           "an acquired business ($46M before tax) and certain tax impacts",
           ("Business transformation restructuring costs2", "Net gain on asset disposition", "Loss on early redemption of DCP debt",
            "Change in inventory method for acquired business", "Legal accrual")),
    2024: ("legal accruals ($627M before tax), impairments ($450M), gains on asset dispositions ($305M), the Los Angeles Refinery's cessation "
           "costs, a legal settlement, storm costs and certain tax impacts",
           ("Legal accrual4", "Impairments1", "Net gain on asset dispositions2", "Los Angeles Refinery cessation costs3")),
    2025: ("gains on asset dispositions ($2,989M before tax), impairments ($1,048M), legal accruals and settlements, the Los Angeles Refinery's "
           "cessation costs, professional advisory fees, certain tax impacts, and $31M before tax of lower-of-cost-or-market inventory adjustments",
           ("Net gain on asset dispositions2", "Impairments1", "Legal accrual3", "Legal settlement", "Professional advisory fees",
            "Lower-of-cost-or-market inventory adjustments"))}
OWN = {2021: ("; 2012 is the first year with a share count of the company's own (the years before carry the shares distributed)")}
EXCISE = ("sales and other operating revenues, net of excise taxes from 2018 (the new revenue standard, adopted without restating earlier years) "
          "and with them in before, a seam as published")
FY = {}
for p in prints:
    if p["q"] != 4:
        continue
    fy, x = p["fy"], rel[p["quarter"]]
    y, y0 = str(fy), str(fy - 1)
    now, prior = year[(fy, 4)]
    ls = lines(x["p1"])
    at = next(i for i, l in enumerate(ls) if l.startswith("Reconciliation of Consolidated Earnings"))
    q4 = "Q4 | Q3 | Year | Q4 | Year" if fy < 2024 else "4Q | 3Q | Year | 4Q | Year"
    assert ls[at - 2:at] == [f"{fy} | {fy - 1}", q4], (fy, ls[at - 3:at])
    ae, ge = first(x["p1"], ADJ_ROW, at), first(x["p1"], GAAP_ROW, at)
    en = first(x["p1"], r"Consolidated Earnings( \(Loss\))? \|", at)
    an = first(x["p1"], r"Adjusted earnings( \(loss\))? \|", at)
    for lab in ITEMS[fy][1]:
        first(x["p1"], re.escape(lab) + r" \|", at)
    assert (en[2], en[4], ge[2], ge[4]) == (now["ni"], prior["ni"], now["eps"], prior["eps"]), (fy, en, ge)
    assert ge[4] == GAAP[y0] and ae[4] == (ADJ[y0] if y0 != "2020" else -0.89), (fy, "the year before restated")
    GAAP[y] = ge[2]
    d = round(an[2] - en[2], 1)
    test = one_off(y, now["ni"], max(d, 0), max(-d, 0), ge[2], x["sid"], "the release's special items, net after tax")
    assert ae[2] > 0 and test["kept"] and not test["distorted"], test
    ADJ[y], TESTS[y] = ae[2], test
    actual = {"fy": fy, "eps": ae[2], "eps_gaap": ge[2], "revenue_m": now["ns"], "revenue_prior_m": prior["ns"], "net_income_m": now["ni"],
              "diluted_shares_m": round(now["sh"] / 1000, 3), "pretax_margin": round(now["pti"] / now["ns"] * 100, 2),
              "tax_rate": round(now["tax"] / now["pti"], 4), "sales_growth": pct(prior["ns"], now["ns"]), "excluded": False, "restates_eps": {},
              "one_off_test": test,
              "note": (f"the company's full-year adjusted EPS, ${ae[2]:.2f} for {fy} (GAAP ${ge[2]:.2f}); the release's table removes by name "
                       f"{ITEMS[fy][0]}"),
              "shares_note": f"average diluted shares{OWN.get(fy, '')}; {fy} from the Q4 {fy} release", "revenue_note": EXCISE}
    p["fy_actual"] = actual
    FY[fy] = now

# ── the 10-Ks ────────────────────────────────────────────────────────────────
rev, shares = dict(last_k["revenue_usd_b"]), dict(last_k["diluted_shares_m"])
Q_FIN = "Our financial results are affected by changing commodity prices and margins for refined petroleum, petrochemical and plastics products."
Q_REL = ("our financial results are largely affected by the relationship, or margin, between the prices at which we sell refined petroleum, "
         "petrochemical and plastics products and the prices for crude oil and other feedstocks used in manufacturing these products.")
Q_REN = ("our financial results are largely affected by the relationship, or margin, between the prices at which we sell refined petroleum, "
         "petrochemical, plastics and renewable fuels products and the prices for crude oil, natural gas, NGL, renewable feedstocks and other "
         "feedstocks used in manufacturing these products.")
Q_COMP = " highly competitive with respect to both feedstock supply and refined petroleum product markets."
Q_CHEM = ("The chemicals and plastics industry is mainly a commodity-based industry where the margins for key products are based on supply and "
          "demand, as well as cost factors.")
Q_VOL = "Historically, margins have been volatile, and we expect they will continue to be volatile in the future."
Q_CYC = ("Historically, margins have been volatile and the industry in which we operate is cyclical in nature, and we expect such volatility and "
         "cyclicality to continue.")
WHY = {2021: (Q_FIN, Q_VOL), 2022: (Q_FIN, Q_VOL), 2023: (Q_REL, Q_VOL), 2024: (Q_REN, Q_CYC), 2025: (Q_REN, Q_CYC)}
Q_ENERGY = ("Additionally, renewable fuels, alternative energy mandates and energy conservation efforts could reduce demand for refined petroleum "
            "products.")
Q_GHG = ("The adoption of climate change legislation or regulation could result in increased operating costs and reduced demand for the refined "
         "petroleum products we produce.")
GHG = {2021: Q_GHG, 2022: Q_GHG, 2023: Q_GHG,
       2024: ("Factors associated with climate change legislation or regulation could result in increased operating costs, reduce demand for the "
              "refined petroleum products we produce and could otherwise have a material impact on our business."),
       2025: ("Factors associated with climate change legislation or regulation could result in increased operating costs, reduced demand for the "
              "refined petroleum products we produce and could otherwise have a material impact on our business.")}
Q_EV = ("Advanced technology and increased use of vehicles that do not use petroleum-based transportation fuels or that are powered by hybrid "
        "engines would reduce demand for {}motor fuel{}.")
REFINING = {2021: "Our Refining segment refines crude oil and other feedstocks into petroleum products, such as gasoline, distillates and aviation "
                  "fuels, as well as renewable fuels, at 12 refineries in the United States and Europe."}
REFINING[2022] = REFINING[2021]
REFINING[2023] = ("Our Refining segment refines crude oil and other feedstocks into petroleum products, such as gasoline, distillates and aviation "
                  "fuels, as well as renewable fuels.")
REFINING[2024] = ("The Refining segment refines crude oil and other feedstocks into petroleum products, such as gasoline and distillates, including "
                  "aviation fuels, at 11 refineries in the United States and Europe.")
REFINING[2025] = ("The Refining segment refines crude oil and other feedstocks into petroleum products, such as gasoline and distillates, including "
                  "aviation fuels, as of December 31, 2025, at 10 refineries in the United States and Europe.")
OUTLETS = {fy: f"At December 31, {fy}, we had approximately {n} branded outlets in 48 states{'' if fy == 2025 else ' and Puerto Rico'}."
           for fy, n in ((2021, "7,110"), (2022, "7,200"), (2023, "7,260"), (2024, "7,450"), (2025, "7,620"))}
GEN = ("out of scope: its scope names software seats, IT services, professional information, search and education content, and the {} ")
GLP1 = ("out of scope: its scope names snacks, beverages and sleep-apnea, diabetes and cardio devices, and the {} contains no word 'GLP-1' or "
        "'obesity'")
Q_TECH = "the pace of changes in technology (including with respect to generative artificial intelligence)"
CLOUD, ECOM, STREAM, CRYPTO = (J[k] for k in ("CLOUD", "ECOM", "STREAM", "CRYPTO"))
SEGS = ("Midstream", "Chemicals", "Refining", "Marketing and Specialties", "Corporate and Other")
MATRIX = "Midstream | Chemicals | Refining | M&S | Renewable Fuels | Corporate and Other | Consolidating Adjustments | Total Consolidated"
vint, theme_reads = [], []
for fy, t in ten.items():
    p, sid, x, doc = t["p"], t["sid"], rel[f"Q4 {fy}"], f"FY{fy} 10-K"
    ls = lines(p)
    ys = [str(fy - i) for i in range(3)]
    i_s = anchor(ls, ("Consolidated Statement of Operations" if fy < 2023 else "Consolidated Statement of Income") + " | Phillips 66")
    assert ls[i_s + 2] == "Years Ended December 31 | " + " | ".join(ys), (fy, ls[i_s + 2])
    s_rev, s_pti = row(p, "Sales and other operating revenues", start=i_s), first(p, r"Income( \(loss\))? before income taxes \|", i_s)
    s_tax = first(p, r"Income tax expense( \(benefit\))? \|", i_s)
    i_w = next(i for i in range(i_s, i_s + 60) if ls[i].startswith("Weighted-Average Common Shares Outstanding"))
    s_eps, s_sh = first(p, r"Diluted \|", i_s), first(p, r"Diluted \|", i_w)
    k_rev, k_eps = ser(s_rev, ys), ser(s_eps, ys)
    k_ni = ser(first(p, r"Net income( \(loss\))? attributable to Phillips 66 \|"), ys)
    for y in ys:                                  # the 10-K repeats the releases' and earlier 10-Ks' figures: no year restated
        assert GAAP[y] == k_eps[y] and TESTS[y]["net_income_m"] == k_ni[y], (fy, y)
        assert rev.get(y, round(k_rev[y] / 1000, 4)) == round(k_rev[y] / 1000, 4), (fy, y, "sales restated")
    assert (k_rev[str(fy)], s_pti[0], s_tax[0], s_sh[0]) == (FY[fy]["ns"], FY[fy]["pti"], FY[fy]["tax"], FY[fy]["sh"]), fy
    rev.update({y: round(k_rev[y] / 1000, 4) for y in ys})
    for y, v in zip(ys, s_sh):
        assert shares.get(y, round(v / 1000, 3)) == round(v / 1000, 3), (fy, y, "a share count restated")
        shares[y] = round(v / 1000, 3)
    i_cf = anchor(ls, "Consolidated Statement of Cash Flows | Phillips 66")
    ocf, capex = row(p, "Net Cash Provided by Operating Activities", start=i_cf)[0], row(p, "Capital expenditures and investments", start=i_cf)[0]
    assert ocf > 0 > capex
    groups, note = [], "the {}'s segment note"
    if fy < 2024:
        i_c = [i for i, l in enumerate(ls) if l.startswith("Consolidated sales and other operating revenues |")
               and any(z.startswith("Total Refining |") for z in ls[i - 10:i])][0]
        i0 = [i for i in range(i_c - 40, i_c) if ls[i].replace("*", "") == " | ".join(ys)][-1]
        got = [(lab, first(p, ("Total " if lab in ("Midstream", "Refining", "Marketing and Specialties") else "") + re.escape(lab) + r" \|", i0))
               for lab in SEGS]
        got = [(lab, v[0], v[1]) for lab, v in got]
    else:                                         # the new layout: one table a year, the segments across (Renewable Fuels among them)
        heads = [i for i, l in enumerate(ls) if l.replace("†", "") == MATRIX]
        assert [ls[i - 2] for i in heads] == [f"Year Ended December 31, {fy - k}" for k in range(3)], (fy, heads)
        tb = [first(p, r"Third-party sales and other operating revenues \|", i) for i in heads[:2]]
        names = (*SEGS[:4], "Renewable Fuels", "Corporate and Other")
        assert all(len(v) == 8 and v[6] == 0 for v in tb) and [v[7] for v in tb] == [k_rev[ys[0]], k_rev[ys[1]]], (fy, tb)
        got = [(n, tb[0][k], tb[1][k]) for k, n in enumerate(names)]
    for lab, v, v0 in got:
        if v == v0 == 0:                          # Chemicals has had no sales since 2022 (CPChem is an equity affiliate): no line to bridge
            assert lab == "Chemicals"
            continue
        groups.append([lab, v, pct(v0, v)])
    assert sum(g[1] for g in groups) == k_rev[str(fy)], (fy, groups)
    yy = [str(y) for y in range(fy - 9, fy + 1)]
    gone = {y: v for y, v in EXCLUDED.items() if y in yy}
    tests = {y: TESTS[y] for y in yy}
    assert [y for y in yy if not tests[y]["kept"]] == sorted(gone) == ["2020"]
    normal, gaap = {y: ADJ[y] for y in yy if y not in gone}, {y: GAAP[y] for y in yy}
    adj_txt = ", ".join(f"{y} ${ADJ[y]:.2f} (GAAP ${GAAP[y]:.2f})" for y in normal)
    all_text = " ".join(ls)
    assert not re.search(r"\bstreaming\b|e-commerce|electronic commerce|online retail|cryptocurrenc|blockchain|glp-1|obesity", all_text, re.I), fy
    toks = all_text.split(" ")                    # token by token: the inline XBRL header holds very long ones
    clouds = {f"{z} {toks[k + 1]}".lower() for k, z in enumerate(toks) if len(z) < 60 and re.search(r"\bcloud\b", z, re.I)}
    assert clouds == {"cloud-based service"} | ({"cloud-based systems."} if fy >= 2023 else set()), (fy, clouds)
    assert bool(re.search("artificial intelligence", all_text, re.I)) == (fy >= 2024), fy
    assert ("cyclical" in all_text) == (fy >= 2024), fy
    lead, tail = WHY[fy]
    comm = [quote(p, lead), quote(p, ("The refining and marketing industry is" if fy < 2025 else "Our industry is") + Q_COMP), quote(p, Q_CHEM),
            quote(p, tail)]
    k_srcs = [ten[y]["sid"] for y in range(2021, fy) if y >= fy - 2]
    old_k = ["PSX30", "PSX36", "PSX50", "PSX59"] if fy < 2024 else ["PSX36", "PSX50", "PSX59"]
    vint.append(
        {"published": t["day"], "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100}", "also_sources": [x["sid"], *k_srcs, *old_k],
         "periods": {y: per(y, k_rev[y], k_ni[y], k_eps[y], None, "Phillips 66") for y in sorted(ys)},
         "eps_normalized": normal, "eps_gaap": gaap, "eps_excluded": gone, "one_off_tests": tests, "revenue_usd_b": dict(sorted(rev.items())),
         "prev_fy_pretax_margin": round(s_pti[0] / k_rev[str(fy)] * 100, 2), "check_year": fy, "tax_rate": round(s_tax[0] / s_pti[0], 4),
         "prev_fy_sales_growth": pct(k_rev[str(fy - 1)], k_rev[str(fy)]), "fcf_b": round((ocf + capex) / 1000, 3), "fcf_label": f"FY{fy % 100}",
         "groups": groups, "groups_basis": f"{fy} sales and other operating revenues by segment (the {doc}'s segment note)",
         "diluted_shares_m": dict(sorted(shares.items())), "revenue_note": EXCISE,
         "shares_note": f"average diluted shares from the 10-Ks{OWN.get(fy, '')}",
         "normalization": f"diluted EPS: the company's adjusted figures, {adj_txt}, which leave out named special items (the Q4 releases"
                          + ("; to 2014 also PSPI's earnings, discontinued" if fy - 9 <= 2014 else "") + ")",
         "words_from": f"{doc} ({sid})", "why_quotes": comm, "energy_quote": quote(p, Q_ENERGY)})
    if fy >= 2024:
        quote(p, Q_TECH)
    gen = GEN.format(doc) + ("contains no word 'artificial intelligence'" if fy < 2024 else
                             f"names it only among general factors ('{Q_TECH}') and in cyberattacks")
    for th, txt in (("CLOUD", CLOUD), ("ECOMMERCE", ECOM), ("STREAMING", STREAM), ("CRYPTO", CRYPTO), ("GENAI", gen), ("GLP1", GLP1)):
        if th != "GLP1" or fy >= 2022:            # GLP1 is live from 2023-08-08: the FY2022 10-K is the first it reads
            theme_reads.append({"theme": th, "published": t["day"], "source": sid, "reading": txt.format(doc) if th != "GENAI" else txt})
    theme_reads.append({"theme": "ENERGY_TRANSITION", "published": t["day"], "source": sid, "doc": doc, "refining_quote": quote(p, REFINING[fy]),
                        "transition_quote": quote(p, GHG[fy]),
                        "reading": f"in scope, on the watch list: its scope names refining, and the {doc}'s own words tie climate rules to demand"})
    theme_reads.append({"theme": "EV", "published": t["day"], "source": sid, "doc": doc, "outlets_quote": quote(p, OUTLETS[fy]),
                        "ev_quote": quote(p, Q_EV.format(*(("", "") if fy < 2023 else ("the ", " we produce")))),
                        "reading": f"in scope, on the watch list: its scope names fuel retail ('{OUTLETS[fy]}'), and the {doc}'s own words tie "
                                   "vehicles that use no petroleum-based fuel to demand"})

# FY2020 stays out while the company's own adjusted figure is a loss (method r2) and would return from a filing that restates it to a profit. The
# Q4 2021 release prints it again as a loss; no later Q4 release has a 2020 column, and no 10-K prints an adjusted figure for any year
assert first(rel["Q4 2021"]["p1"], ADJ_ROW)[4] == -0.89
for q in ("Q4 2022", "Q4 2023", "Q4 2024", "Q4 2025"):
    assert not [l for k in ("p1", "p2") for l in lines(rel[q][k]) if re.search(r"(^|\| )2020( \||$)", l)], q
for fy, t in ten.items():
    assert not [l for l in lines(t["p"]) if re.search(r"adjusted (earnings|net income|loss|\(loss\))", l, re.I)], fy

# ── dividends, repurchase programs, deals ────────────────────────────────────
rq = lambda q, s: (rel[q]["day"], rel[q]["sid"], quote(rel[q]["p1"], s))
qq = lambda q, s: (tenq[q]["day"], tenq[q]["sid"], quote(tenq[q]["p"], s))
kq = lambda fy, s: (ten[fy]["day"], ten[fy]["sid"], quote(ten[fy]["p"], s))
eq = lambda k, s: (ev[k]["day"], ev[k]["sid"], quote(ev[k]["p"], s))
assert not re.search(r"\$0?\.97|97 cents", " ".join(lines(rel["Q2 2022"]["p1"]))), "the Q2 2022 release states the rate after all"
assert not re.search(r"\$1\.2\d|\$1\.3\d", " ".join(l for q in ("Q1 2025", "Q4 2025", "Q3 2026") for l in lines(rel[q]["p1"]) if "ividend" in l))
dividends = []
for (day, sid, qt), rate, nt in (
        (qq("Q2 2022", "On May 11, 2022, our board of directors declared a quarterly cash dividend of $0.97 per common share."), 0.97, "up from $0.92"),
        (kq(2022, "In the first quarter of 2023, we increased our quarterly dividend by 8% to $1.05 per common share."), 1.05, "up 8 percent"),
        (rq("Q1 2024", "Recently announced 10% increase to the quarterly dividend to $1.15 per common share"), 1.15, "up 10 percent"),
        (qq("Q1 2025", "In April 2025, our Board of Directors declared a quarterly cash dividend of $1.20 per common share, representing a $0.05 "
                       "increase"), 1.20, "up from $1.15"),
        (kq(2025, "In February 2026, our Board of Directors declared a quarterly cash dividend of $1.27 per common share, representing a $0.07 "
                  "increase"), 1.27, "up from $1.20"),
        (qq("Q3 2026", "In October 2026, our Board of Directors declared a quarterly cash dividend of $1.33 per common share, representing a $0.06 "
                       "increase"), 1.33, "up from $1.27")):
    dividends.append({"published": day, "source": sid, "quarterly": rate, "annual": round(rate * 4, 2), "note": nt, "quote": qt})
programs = []
for (day, sid, qt), text in (
        (rq("Q1 2022", "Announced plan to restart share repurchases"),
         "a plan to restart the share repurchases suspended in March 2020, with $2.5 billion left of the authorizations"),
        (rq("Q2 2022", "“During the second quarter, we paid down $1.5 billion of debt, increased our dividend and resumed share repurchases."),
         "share repurchases resumed in the second quarter of 2022"),
        (qq("Q3 2022", "On November 7, 2022, our Board of Directors approved a $5 billion increase to our share repurchase program."),
         "repurchase authorizations of $20 billion since 2012, the latest $5 billion approved in November 2022"),
        (rq("Q3 2023", "Since 2012, the Board has authorized share repurchases totaling $25 billion."),
         "repurchase authorizations of $25 billion since 2012, the latest $5 billion approved in October 2023"),
        (qq("Q2 2026", "In July 2026, our Board of Directors approved a $10 billion increase to our share repurchase authorization."),
         "repurchase authorizations of $35 billion since 2012, the latest $10 billion approved in July 2026")):
    programs.append({"published": day, "source": sid, "text": text, "quote": qt})
quote(rel["Q1 2022"]["p1"], "As of March 31, 2022, the company had $2.5 billion remaining on its existing share repurchase authorization, with no "
                            "expiration date.")
quote(tenq["Q3 2022"]["p"], "Since July 2012, our board of directors has authorized an aggregate of $20 billion of repurchases of our outstanding "
                            "common stock.")
quote(tenq["Q2 2026"]["p"], "Since July 2012, our Board of Directors has authorized an aggregate of $35 billion of repurchases of our outstanding "
                            "common stock")
deals = []
for (day, sid, qt), deal, status in (
        (rq("Q1 2022", "Phillips 66 acquired all of the limited partner interests in Phillips 66 Partners not already owned by Phillips 66 and its "
                       "affiliates on March 9, 2022."), "Phillips 66 Partners LP merger", "closed"),
        (eq("dcp_jv", "Phillips 66 increased its economic interest in DCP Midstream from 28.26% to 43.31%"),
         "DCP Midstream and Gray Oak joint venture merger", "closed"),
        (eq("dcp_agreed", "will be converted into the right to receive $41.75 per Public Common Unit in cash, without any interest thereon."),
         "DCP Midstream, LP merger", "agreed"),
        (eq("dcp_closed", "announced the completion of its previously disclosed acquisition of all of the publicly held Common Units (as defined "
                          "below) of DCP Midstream, LP"), "DCP Midstream, LP merger", "closed"),
        (eq("coop", "has entered into a definitive agreement to sell its 49 percent non-operated equity interest in Coop Mineraloel AG to its Swiss "
                    "joint venture partner."), "Coop Mineraloel AG sale", "agreed"),
        (eq("epic", "for a base purchase price of $2.2 billion in cash"), "EPIC NGL purchase", "agreed"),
        (kq(2024, "On January 31, 2025, we sold our 49% ownership interest in Coop Mineraloel AG (Coop)."), "Coop Mineraloel AG sale", "closed"),
        (eq("epic_closed", "On April 1, 2025, the Company completed the purchase of all of the issued and outstanding equity interests in each of "
                           "EPIC Y-Grade GP, LLC"), "EPIC NGL purchase", "closed"),
        (eq("jet", "has entered into a definitive agreement (the “Purchase Agreement”) to sell 65 percent of its equity interests"),
         "Germany and Austria retail marketing sale", "agreed"),
        (eq("wrb", "have entered into a definitive agreement to acquire the remaining 50% equity interest in WRB Refining LP"),
         "WRB Refining LP purchase", "agreed"),
        (rq("Q3 2025", "Completed the acquisition of the remaining 50% ownership in WRB Refining LP on Oct. 1."), "WRB Refining LP purchase", "closed"),
        (rq("Q4 2025", "Sold a 65% interest in our Germany and Austria retail marketing business."), "Germany and Austria retail marketing sale",
         "closed")):
    deals.append({"published": day, "source": sid, "deal": deal, "status": status, "quote": qt})
adds = [
    "8-K 2022-05-13, 2023-05-12, 2024-05-17, 2025-05-21, 2025-05-28 and 2026-05-14 (votes); 2022-04-12 (the chief executive's succession), 2022-07-12, "
    "2023-10-26, 2024-02-14, 2024-03-12, 2024-04-04, 2024-04-30, 2024-10-11, 2025-02-18, 2026-03-09 and 2026-10-05 (directors and officers); "
    "2022-12-09 (bylaws); 2025-02-19 (a shareholder's nominations); 2022-09-08 (CPChem's sustainability report)",
    "8-K 2022-05-05, 424B3, 424B2 and 8-K of March 2023, February-March and September 2024 and September 2025 (senior and subordinated notes); "
    "8-K 2022-06-24, 2024-10-01, 2025-09-30, 2026-03-18 and 2026-08-21 (credit agreements); S-3ASR 2022-07-29 and 2025-07-28",
    "S-4/A of 2022-01-21 and 424B3 of 2022-02-02 (the Phillips 66 Partners merger); S-4 of 2023-02-22, its amendment and prospectus (notes "
    "exchanged)",
    "8-K 2022-08-18 beyond the joint ventures' merger: a non-binding proposal for DCP Midstream's public units is no agreement",
    "8-K 2024-10-16 (the Los Angeles Refinery to cease operations in the fourth quarter of 2025) and the conversion at Rodeo: plans for refineries, "
    "no guided number, no deal; their costs enter inside the published quarters",
    "8-K 2024-10-17 and 2025-08-06 (the Propel Fuels verdict and damages): the accruals enter with the quarters' special items",
    "8-K 2026-04-06 (ranges of the first quarter's segment results, a quarter already ended, in dollars): no revenue, EPS or margin guide",
    "purchases and sales first named in a release or a 10-Q, with no 8-K of their own (South Texas Gateway Terminal 2023, Rockies Express Pipeline "
    "and Pinnacle Midland 2024, Gulf Coast Express Pipeline 2025, the Lindsey refinery assets 2026): inside the published figures",
    "the Q2 2024 release's segment realignment (Renewable Fuels): pre-tax income by segment only, no sales by segment before the FY2024 10-K",
    "the 10-Ks' yearly CPChem volumes: no filing prints a fourth quarter's",
    "the 10-Qs of 2022-2026 beyond CPChem's volumes, the dividend and the authorizations: the same figures; read for guides"]

# ── the sheet: the 2012-2021 facts, then the new ones ────────────────────────
sheet = copy.deepcopy(base)
sheet["_doc"] = base["_doc"].replace("gen_psx_1417.py (2014-2017) and gen_psx_1821.py (2018-2021)",
                                     "gen_psx_1417.py (2014-2017), gen_psx_1821.py (2018-2021) and gen_psx_2226.py (2022-2026)")
assert sheet["_doc"] != base["_doc"]
sheet["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][3:])))
for k, new in (("history_vintages", vint), ("prints", prints), ("dividends", dividends), ("buyback_programs", programs), ("deals", deals),
               ("theme_reads", theme_reads), ("adds_nothing", adds)):
    sheet[k] = base[k] + new
    if k != "adds_nothing":
        assert [e["published"] for e in sheet[k]] == sorted(e["published"] for e in sheet[k]), (k, "out of date order")
for k, v in base.items():                             # every earlier fact unchanged
    if k == "_doc":
        continue
    assert (sheet[k][:len(v)] == v if isinstance(v, list) else {s: sheet[k][s] for s in v} == v if isinstance(v, dict) else sheet[k] == v), k
assert set(sheet) == set(base)
out = A.out or os.path.join(REPO, "retro", "facts", "PSX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_psx_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print("year-ago quarters a filing shows differently from their first print:\n  " + "\n  ".join(recasts))
print(f"{out}: {len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints; {ck}: "
      f"{sum(len(set(v)) for v in CHECK.values())} strings")
