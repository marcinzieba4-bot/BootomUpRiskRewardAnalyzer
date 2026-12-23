#!/usr/bin/env python3
"""Extend retro/facts/PSX.json (Phillips 66) to 2014-2017: the Q4 2013 to Q3 2017 earnings releases with their supplemental data, the
FY2013 to FY2016 10-Ks, the closing of the PSPI exchange, the dividends and repurchase programs.

It first runs gen_psx.py (unchanged) on the same folder, checks that sheet against the committed 2012-2013 one by its hash, and only
appends to it: every earlier fact stays as it was. The discipline is the same: each figure from its own labelled row, each quoted
sentence asserted present in its own filing, every derived figure computed here, and a verbatim checklist. Method and calls:
retro/README.md, "PSX 2014-2017". Run:

    python3 retro/tools/edgar.py index 1534701 <dir>
    python3 retro/tools/edgar.py fetch 1534701 <dir> --from 2011-11-01 --to 2017-12-31 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-4 424B3 424B2 S-3ASR
    python3 -I retro/generators/psx/gen_psx_1417.py --filings <dir> [--out retro/facts/PSX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_psx_1417.json

A later range appends with its own generator in the same way, asserting this sheet unchanged.
"""
import argparse
import copy
import hashlib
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
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_psx_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
BASE_SHA = "da2a475febe277631794c1984001d807bb2b941f58c9883c28098904561950ed"   # the 2012-2013 sheet as committed

with tempfile.TemporaryDirectory() as tmp:      # the 2012-2013 generator, run as it is; its helpers are reused below
    base_out = os.path.join(tmp, "base.json")
    argv, sys.argv = sys.argv, ["gen_psx.py", "--filings", SP, "--out", base_out, "--checklist", os.path.join(tmp, "ck.json")]
    G = {"__name__": "gen_psx", "__file__": os.path.join(HERE, "gen_psx.py"), "__doc__": ""}
    with open(G["__file__"], encoding="utf-8") as fh:
        exec(compile(fh.read(), G["__file__"], "exec"), G)
    sys.argv = argv
    with open(base_out, "rb") as fh:
        raw = fh.read()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2012-2013 facts differ from the committed sheet"
base = json.loads(raw)
G["CUT"] = "2017-12-31"
path, lines, quote, cells, num, row, rowline = (G[k] for k in ("path", "lines", "quote", "cells", "num", "row", "rowline"))
anchor, pct, ser, total_row, one_off, per, derived, CHECK = (G[k] for k in ("anchor", "pct", "ser", "total_row", "one_off", "per", "derived", "CHECK"))
SOURCES = G["SOURCES"]
n_src = len(SOURCES)

# ── the filings ──────────────────────────────────────────────────────────────
# (quarter, fiscal year, quarter number, accession, the quarter's column in the release's own earnings table)
RELS = [("Q4 2013", 2013, 4, "0001534701-14-000017", 0), ("Q1 2014", 2014, 1, "0001534701-14-000059", 0),
        ("Q2 2014", 2014, 2, "0001534701-14-000098", 1), ("Q3 2014", 2014, 3, "0001534701-14-000114", 1),
        ("Q4 2014", 2014, 4, "0001534701-15-000020", 1), ("Q1 2015", 2015, 1, "0001534701-15-000046", 0),
        ("Q2 2015", 2015, 2, "0001534701-15-000064", 1), ("Q3 2015", 2015, 3, "0001534701-15-000072", 0),
        ("Q4 2015", 2015, 4, "0001534701-16-000099", 0), ("Q1 2016", 2016, 1, "0001534701-16-000128", 0),
        ("Q2 2016", 2016, 2, "0001534701-16-000151", 0), ("Q3 2016", 2016, 3, "0001534701-16-000173", 0),
        ("Q4 2016", 2016, 4, "0001534701-17-000023", 0), ("Q1 2017", 2017, 1, "0001534701-17-000067", 0),
        ("Q2 2017", 2017, 2, "0001534701-17-000081", 0), ("Q3 2017", 2017, 3, "0001534701-17-000103", 0)]
KS = {2013: "0001534701-14-000042", 2014: "0001534701-15-000038", 2015: "0001534701-16-000119", 2016: "0001534701-17-000051"}
sid_no = n_src


def add(acc, pattern, title):
    global sid_no
    sid_no += 1
    p, day = G["source"](f"PSX{sid_no}", acc, pattern, title)
    return f"PSX{sid_no}", p, day


rel, ten = {}, {}
for q, fy, qn, acc, _ in RELS:
    sid, p2, day = add(acc, "EX-99.2__*", f"Phillips 66 {q} earnings release and supplemental data (8-K, exhibits 99.1 and 99.2)")
    rel[q] = dict(sid=sid, p1=path(acc, "EX-99.1__*.rows.txt"), p2=p2, day=day)
    if qn == 4:
        sid, p, day = add(KS[fy], "10-K__*", f"Phillips 66 FY{fy} 10-K")
        ten[fy] = dict(sid=sid, p=p, day=day)
    if q == "Q4 2013":
        sid_close, p_close, d_close = add("0001534701-14-000044", "8-K__*",
                                          "Phillips 66 8-K of 2014-02-26: completion of the exchange of Phillips Specialty Products Inc.")
    if q == "Q2 2014":
        sid_q2, p_q2, d_q2 = add("0001534701-14-000100", "10-Q__*", "Phillips 66 Q2 2014 10-Q")
    if q == "Q2 2016":
        sid_q6, p_q6, d_q6 = add("0001534701-16-000153", "10-Q__*", "Phillips 66 Q2 2016 10-Q")

# ── the releases ─────────────────────────────────────────────────────────────
KEEP = G["KEEP"]
WORDS = {   # company-wide figures about the period ahead that are not a guide of revenue, EPS or a margin: shown only
    "Q4 2013": "Over the next several years, Phillips 66 expects to increase its export capability to more than 500,000 barrels per day.",
    "Q1 2014": "Phillips 66 expects to increase its export capability to 550,000 barrels per day by 2016.",
    "Q2 2015": "Phillips 66's 2015 capital budget, which is primarily focused on major Midstream growth projects, is $4.6 billion.",
    "Q3 2015": "Approved 2016 capital budgets of $3.9 billion, including Phillips 66 Partners",
    "Q3 2016": "Phillips 66 capital expenditures for 2016 are expected to be approximately $3 billion, reduced from the $3.9 billion budgeted "
               "for 2016.",
    "Q4 2016": "In December 2016, Phillips 66 announced a 2017 capital budget of $2.7 billion, which includes PSXP budgeted spending of $437 "
               "million.",
    "Q3 2017": "Phillips 66 capital expenditures and investments for 2017 are expected to be approximately $2 billion, a reduction from the "
               "original budget of $2.7 billion."}


def first(p, rx, start=0, nth=0):
    """The nth row from START whose text matches RX, logged for the checklist."""
    ls = lines(p)
    hit = [x for x in ls[start:] if re.match(rx, x)][nth]
    CHECK.setdefault(p, []).append(hit)
    return cells(hit)


def layout(p2, fy, qn):
    """Columns of the quarter, its year-ago quarter, this year's and last year's totals. To 2016 last year comes first, in 2017 this year."""
    ls = lines(p2)
    i = ls.index("Phillips 66 Earnings Release Supplemental Data") + 1
    assert ls[i] in ("CONSOLIDATED INCOME STATEMENT", "CONSOLIDATED INCOME STATMENT"), ls[i]   # the Q2 2014 exhibit's own spelling
    qs = [x.strip() for x in ls[i + 3].split("|")]
    assert qs == ["1st Qtr", "2nd Qtr", "3rd Qtr", "4th Qtr", "YTD"] * 2, qs
    heads = {x for x in ls if re.fullmatch(r"20\d\d \| 20\d\d", x)}
    if ls[i + 2] == f"{fy - 1} | {fy}":
        assert heads == {ls[i + 2]}, heads
        return 5 + qn - 1, qn - 1, 5 + qn, 4, 5 + qn + 1
    assert ls[i + 2] == f"{fy} | {fy - 1}" and heads == {ls[i + 2]}, heads
    return qn - 1, qn + 1 + qn - 1, qn, qn + 1 + 4, qn + 1 + 5


def table(p2):
    """The rows a print reads from the supplemental data, every column."""
    ls = lines(p2)
    cont = "Income from continuing operations before income taxes"
    k = [i for i, x in enumerate(ls) if x.startswith("Worldwide") and "Equity Affiliates" in x][-1]
    m = ls.index("Marketing Petroleum Products Sales (MB/D)")
    m = next(i for i in range(m, m + 20) if ls[i] == "Worldwide Marketing")
    e = anchor(ls, "Per Share of Common Stock")
    e = next(i for i in range(e, e + 20) if ls[i].split("|")[0].strip() == "Diluted")
    s = next(i for i, x in enumerate(ls) if "Average Common Shares Outstanding" in x)
    return {"ns": row(p2, "Sales and other operating revenues*"),
            "pti": first(p2, re.escape(cont if any(x.startswith(cont + " |") for x in ls) else "Income before income taxes") + r" \|"),
            "tax": row(p2, "Provision for income taxes"), "ni": row(p2, "Net Income Attributable to Phillips 66"),
            "eps": first(p2, r"(Diluted|Per Share of Common Stock|Net Income Attributable to Phillips 66 Per Share of Common Stock) \|", e),
            "sh": first(p2, r"Diluted \|", s), "prod": row(p2, "Total", start=k), "products": row(p2, "Total", start=m),
            "chem": total_row(p2, "Externally Marketed Sales Volumes (MM Lbs)", "Specialties")}


prints, recasts, seen = [], [], {("Q%d %d" % (p["q"], p["fy"])): p["raw"] for p in base["prints"]}
KEYS = {"ns": "ns_m", "pti": "pti_m", "prod": "prod", "products": "products", "chem": "chem"}
year = {}
for q, fy, qn, _, col in RELS:
    x = rel[q]
    c, y, yc, yp, width = layout(x["p2"], fy, qn)
    t = table(x["p2"])
    assert all(len(v) == width for v in t.values()), (q, width, {k: len(v) for k, v in t.items()})
    r = {"ns_m": t["ns"][c], "ns_prior_m": t["ns"][y], "pti_m": t["pti"][c], "pti_prior_m": t["pti"][y], "ni_m": t["ni"][c],
         "eps_q": t["eps"][c], "eps_q_prior": t["eps"][y], "dil_sh_m": round(t["sh"][c] / 1000, 3), "prod": t["prod"][c],
         "prod_prior": t["prod"][y], "products": t["products"][c], "products_prior": t["products"][y], "chem": t["chem"][c],
         "chem_prior": t["chem"][y]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.02, (q, r)
    year[(fy, qn)] = ({k: v[yc] for k, v in t.items()}, {k: v[yp] for k, v in t.items()})
    old = seen.get(f"Q{qn} {fy - 1}")
    for k, name in KEYS.items():                    # the year-ago quarter as this release shows it, against its first print
        first_ = old[name]
        now = r[name.replace("_m", "_prior_m") if name.endswith("_m") else name + "_prior"]
        if first_ != now:
            recasts.append(f"{q}: year-ago {k} {first_:g} -> {now:g}")
    seen[q] = r
    adj = first(x["p1"], r"Adjusted earnings per share of common stock \(dollars\)")
    gaap = first(x["p1"], r"Earnings per share of common stock \(dollars\)")
    assert gaap[col] == r["eps_q"], (q, gaap, r["eps_q"])
    guide = {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}
    if q in WORDS:
        guide["shown_only"] = quote(x["p1"], WORDS[q])
    prints.append({"quarter": q, "fy": fy, "q": qn, "published": x["day"], "source": x["sid"], "release": x["day"],
                   "release_time": SOURCES[x["sid"]]["filed"] + "; the webcast later that day", "raw": r,
                   "products_label": "marketing petroleum products sales", "eps_adjusted": adj[col], **derived(r),
                   "shares_note": "the quarter's average diluted shares, as the release prints them",
                   "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (the release date was not yet public)", "guide": guide})
    assert re.search(r"webcast at (11 a\.m|12 p\.m|noon|1 p\.m)", " ".join(lines(x["p1"]))), q

# ── the full years in the Q4 releases ────────────────────────────────────────
ADJ = {"2011": base["history_vintages"][-1]["eps_normalized"]["2011"]}
FIRST12 = base["history_vintages"][-1]["eps_normalized"]["2012"]
GAAP = {y: base["history_vintages"][-1]["eps_gaap"][y] for y in ("2011", "2012")}
TESTS = {y: base["history_vintages"][-1]["one_off_tests"][y] for y in ("2008", "2011", "2012")}
ITEMS = {   # the special items each Q4 release's own table removes, by its line names
    2013: ("asset sales, impairments, claims and settlements, early debt retirement, repositioning, the exit of a business line, tax law "
           "impacts, hurricane costs, and the earnings of the discontinued operations (PSPI)",
           ("Net (gain)/loss on asset sales", "Exit of business line", "Tax law impacts", "Discontinued operations")),
    2014: ("asset dispositions, impairments, claims and settlements, the discontinued operations (PSPI, with the gain on its exchange), and "
           "$30M of lower-of-cost-or-market inventory adjustments",
           ("Asset dispositions", "Impairments", "Lower-of-cost-or-market inventory adjustments", "Discontinued operations")),
    2015: ("asset dispositions, impairments by equity affiliates, claims and settlements, pension settlement expenses, certain tax impacts, and "
           "$33M of lower-of-cost-or-market inventory adjustments",
           ("Asset dispositions", "Impairments by equity affiliates", "Pension settlement expenses", "Lower-of-cost-or-market inventory adjustments")),
    2016: ("impairments by equity affiliates, claims and settlements, certain tax impacts, deferred logistics commitments, an equity "
           "affiliate's ownership restructuring, and railcar lease costs",
           ("Impairments by equity affiliates", "Recognition of deferred logistics commitments", "Equity affiliate ownership restructuring"))}
YCOL = {2013: (1, 3), 2014: (2, 4), 2015: (2, 4), 2016: (2, 4)}      # the year and the year before in the release's earnings table
FY = {}
for p in prints:
    if p["q"] != 4:
        continue
    fy, x = p["fy"], rel[p["quarter"]]
    y, y0 = str(fy), str(fy - 1)
    now, prior = year[(fy, 4)]
    a, b = YCOL[fy]
    ae = first(x["p1"], r"Adjusted earnings per share of common stock \(dollars\)")
    ge = first(x["p1"], r"Earnings per share of common stock \(dollars\)")
    en = first(x["p1"], r"(Earnings \(loss\)|Earnings|Consolidated Earnings) \|", anchor(lines(x["p1"]), "Except as Indicated"))
    an = first(x["p1"], r"Adjusted earnings \|", anchor(lines(x["p1"]), "Except as Indicated"))
    for lab in ITEMS[fy][1]:
        first(x["p1"], re.escape(lab) + r" \|")
    assert (en[a], en[b], ge[a], ge[b]) == (now["ni"], prior["ni"], now["eps"], prior["eps"]) and ge[b] == GAAP[y0], (fy, en, ge)
    adj, adj0 = ae[a], ae[b]
    GAAP[y] = ge[a]
    d = round(an[a] - en[a], 1)
    test = one_off(y, now["ni"], max(d, 0), max(-d, 0), ge[a], x["sid"], "the release's special items, net after tax")
    assert test["kept"], test
    TESTS[y] = test
    before = FIRST12 if fy == 2013 else ADJ[y0]
    restate = {y0: adj0} if adj0 != before else {}
    assert bool(restate) == (fy == 2013), (fy, adj0, before)
    note = f"the company's full-year adjusted EPS, ${adj:.2f} for {fy} (GAAP ${ge[a]:.2f}); the release's table removes by name {ITEMS[fy][0]}"
    actual = {"fy": fy, "eps": adj, "eps_gaap": ge[a], "revenue_m": now["ns"], "revenue_prior_m": prior["ns"], "net_income_m": now["ni"],
              "diluted_shares_m": round(now["sh"] / 1000, 3), "pretax_margin": round(now["pti"] / now["ns"] * 100, 2),
              "tax_rate": round(now["tax"] / now["pti"], 4), "sales_growth": pct(prior["ns"], now["ns"]), "one_off_test": test,
              "excluded": False, "restates_eps": restate, "note": note}
    if fy == 2013:
        actual["note"] += (f"; the same table recasts 2012 without PSPI to ${adj0:.2f} (${FIRST12:.2f} in the Q4 2012 release); 2011 keeps the "
                           f"${ADJ['2011']:.2f} published before the recast")
        actual["restates_revenue_usd_b"] = {y0: round(prior["ns"] / 1000, 4)}
        actual["revenue_note"] = ("sales and other operating revenues, excise taxes in: 2013 and 2012 from the Q4 2013 release, recast without "
                                  "PSPI; the FY2012 10-K's selected data (2008-2011), the Form 10's (2007)")
    actual["shares_note"] = ("average diluted shares; 2012 is the first year with a share count of the company's own (the years before carry the "
                             f"shares distributed); {fy} from the Q4 {fy} release")
    p["fy_actual"] = actual
    ADJ[y0], ADJ[y] = adj0, adj
    FY[fy] = now

# ── the 10-Ks ────────────────────────────────────────────────────────────────
IT6 = "Item 6. SELECTED FINANCIAL DATA"
STM = "Consolidated Statement of Income | Phillips 66"
prev = base["history_vintages"][-1]
rev = dict(prev["revenue_usd_b"])
cont_eps, cont_ni = {"2008": prev["eps_normalized"]["2008"]}, {}
shares = dict(prev["diluted_shares_m"])
Q_COMM = {2013: "refining, petrochemical and plastics margins.", 2014: "refining, petrochemical and plastics margins.",
          2015: "refining, marketing and petrochemical margins.", 2016: "refining, marketing and petrochemical margins."}
Q_CHEM = {2013: "market factors.", 2014: "market factors.", 2015: "supply and demand, as well as cost factors.",
          2016: "supply and demand, as well as cost factors."}
Q_GHG = {2014: "Compliance with changes in laws and regulations that create a GHG emission trading program or GHG reduction requirements could "
               "significantly increase our costs, reduce demand for fossil energy derived products",
         2015: "The adoption of climate change legislation could result in increased operating costs and reduced demand for the refined products we "
               "produce.",
         2016: "The adoption of climate change legislation or regulation could result in increased operating costs and reduced demand for the "
               "refined products we produce."}
CLOUD = "out of scope: its scope names on-premise hardware, storage, databases and data-center outsourcing, and the {} contains no word 'cloud'"
ECOM = ("out of scope: its scope names physical retail, malls, grocery and distribution, and the {} names no e-commerce or online retailing among "
        "the competitors of its fuel marketing")
STREAM = "out of scope: its scope names television networks and pay-TV, and the {} contains no word 'streaming'"
vint, theme_reads, seg_names = [], [], ("Midstream", "Chemicals", "Refining", "Marketing and Specialties", "Corporate and Other")
WHO = "Phillips 66 (to 2012-04-30 the combined downstream businesses of ConocoPhillips)"
for fy, t in ten.items():
    p, sid, x = t["p"], t["sid"], rel[f"Q4 {fy}"]
    ls, ys = lines(p), [str(fy - i) for i in range(5)]
    i6 = [i for i, l in enumerate(ls) if l == IT6][-1]
    head = next(i for i in range(i6, i6 + 12) if ls[i] == " | ".join(ys))
    k_rev = ser(row(p, "Sales and other operating revenues", start=head, n=5), ys)
    k_cni = ser(row(p, "Income from continuing operations attributable to Phillips 66", start=head, n=5), ys)
    k_ceps = ser(first(p, r"Diluted \|", head, 0), ys)
    k_ni = ser(row(p, "Net income attributable to Phillips 66", start=head, n=5), ys)
    k_eps = ser(first(p, r"Diluted \|", head, 1), ys)
    for y in ys:                                      # the 10-K repeats the releases' totals
        assert y not in GAAP or GAAP[y] == k_eps[y], (fy, y)
        assert y not in cont_ni or cont_ni[y] == k_cni[y], (fy, y, "income from continuing operations restated again")
    cont_eps.update(k_ceps)
    cont_ni.update(k_cni)
    assert k_rev[str(fy)] == FY[fy]["ns"], fy
    rev.update({y: round(k_rev[y] / 1000, 4) for y in ys})
    s = next(i for i, l in enumerate(ls) if l.startswith("Average Common Shares Outstanding"))
    k_sh = ser(first(p, r"Diluted \|", s), ys[:3])
    for y in ys[:3]:
        if int(y) >= 2012:
            assert shares.get(y, round(k_sh[y] / 1000, 3)) == round(k_sh[y] / 1000, 3), (fy, y, "a share count restated")
            shares[y] = round(k_sh[y] / 1000, 3)
    k_pti = row(p, "Income from continuing operations before income taxes", STM)[0]
    k_tax = row(p, "Provision for income taxes", STM)[0]
    assert (k_pti, k_tax, k_sh[str(fy)]) == (FY[fy]["pti"], FY[fy]["tax"], FY[fy]["sh"]), fy
    ocf, capex = row(p, "Net Cash Provided by Operating Activities", STM)[0], row(p, "Capital expenditures and investments", STM)[0]
    i0 = anchor(ls, "Analysis of Results by Operating Segment")
    assert ls[i0 + 2] == f"{fy} | {fy - 1} | {fy - 2}", ls[i0 + 2]
    groups = []
    for lab in seg_names:
        v = first(p, r"(Total )?" + re.escape(lab) + r" \|", i0)
        groups.append([lab, v[0], pct(v[1], v[0])])
    assert sum(g[1] for g in groups) == k_rev[str(fy)], (fy, groups)
    yy = [str(y) for y in range(max(2008, fy - 9), fy + 1)]
    ni10, x10 = cont_ni["2010"], copy.deepcopy(prev["one_off_tests"]["2010"])
    x10 = one_off("2010", ni10, x10["listed_charges_m"], x10["listed_benefits_m"], cont_eps["2010"], x10["source"], x10["items_m"])
    x09 = prev["one_off_tests"]["2009"]
    x09 = one_off("2009", cont_ni["2009"], 0, x09["listed_benefits_m"], cont_eps["2009"], x09["source"], x09["items_m"])
    tests = {**TESTS, "2009": x09, "2010": x10}
    assert [y for y in yy if not tests[y]["kept"]] == ["2010"]
    normal = {y: (ADJ[y] if int(y) >= 2011 else cont_eps[y]) for y in yy if y != "2010"}
    gaap = {y: (GAAP[y] if int(y) >= 2011 else cont_eps[y]) for y in yy}
    latest_k = "the FY2013 10-K, which recasts it without PSPI (discontinued)"
    adj_txt = ", ".join(f"{y} ${ADJ[y]:.2f} (GAAP ${GAAP[y]:.2f})" for y in yy if int(y) >= 2011)
    all_text = " ".join(ls)
    assert not re.search(r"\bcloud\b|\bstreaming\b|e-commerce|electronic commerce|online retail", all_text, re.I), fy
    assert bool(re.search("electric vehicle", all_text, re.I)) == (fy == 2016), fy     # EV is live only from 2020: named in the README, not quoted
    doc = f"FY{fy} 10-K"
    comm = f"Our operating results and future rate of growth are exposed to the effects of changing commodity prices and {Q_COMM[fy]}"
    chem = ("The chemicals and plastics industry is mainly a commodity-based industry where the margins for key products are based on "
            f"{Q_CHEM[fy]}")
    vint.append(
        {"published": t["day"], "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100}", "also_sources": [x["sid"], "PSX6", "PSX5"] +
         ([ten[2013]["sid"]] if fy > 2013 else []),
         "periods": {y: per(y, k_rev[y], k_ni[y], k_eps[y], None, WHO if int(y) <= 2012 else "Phillips 66") for y in sorted(ys)},
         "eps_normalized": normal, "eps_gaap": gaap,
         "eps_excluded": {"2010": f"GAAP ${cont_eps['2010']:.2f} from continuing operations: listed one-off items of "
                                  f"${x10['listed_charges_m'] - x10['listed_benefits_m']:,.0f}M after tax, net (the Wilhelmshaven Refinery impairment "
                                  f"first), exceed the year's ${ni10:,.0f}M of income, and no figure without them is published"},
         "one_off_tests": {y: tests[y] for y in yy}, "revenue_usd_b": dict(sorted(rev.items())),
         "prev_fy_pretax_margin": round(k_pti / k_rev[str(fy)] * 100, 2), "check_year": fy, "tax_rate": round(k_tax / k_pti, 4),
         "prev_fy_sales_growth": pct(k_rev[str(fy - 1)], k_rev[str(fy)]), "fcf_b": round((ocf + capex) / 1000, 3), "fcf_label": f"FY{fy % 100}",
         "groups": groups, "groups_basis": f"{fy} sales and other operating revenues by segment (the {doc}'s segment note)",
         "diluted_shares_m": dict(sorted(shares.items())),
         "revenue_note": "sales and other operating revenues, excise taxes in, each year from the latest 10-K that reports it: from 2009 without "
                         "PSPI (discontinued), 2008 from the FY2012 10-K and 2007 from the Form 10 with it",
         "shares_note": "average diluted shares from the 10-Ks; 2012 is the first year with a share count of the company's own (the years before "
                        "carry the shares distributed)",
         "normalization": f"diluted EPS: the company's adjusted figures from 2011, {adj_txt}, which leave out named special items (the Q4 releases; "
                          f"from 2012 also PSPI's earnings, discontinued); GAAP for 2008 (${cont_eps['2008']:.2f}, the FY2012 10-K) and, from "
                          f"continuing operations, 2009 (${cont_eps['2009']:.2f}, {latest_k}), on the shares distributed",
         "words_from": f"{doc} ({sid})",
         "why_quotes": [quote(p, comm), quote(p, G["Q_COMP"]), quote(p, chem),
                        quote(p, "In addition, the petrochemicals industry is both cyclical and volatile.")],
         "energy_quote": quote(p, "Renewable fuels, alternative energy mandates and energy conservation efforts could reduce demand for refined "
                                  "products.")})
    for th, txt in (("CLOUD", CLOUD), ("ECOMMERCE", ECOM), ("STREAMING", STREAM)):
        theme_reads.append({"theme": th, "published": t["day"], "source": sid, "reading": txt.format(doc)})
    if fy in Q_GHG:     # the 10-Ks the dates from the theme's live date (2015-12-12) read
        n_ref = {2014: 14, 2015: 14, 2016: 13}[fy]
        ref = quote(p, "Our Refining segment buys, sells, and refines crude oil and other feedstocks into petroleum products (such as gasolines, "
                       f"distillates and aviation fuels) at {n_ref} refineries, mainly in the United States and Europe.")
        theme_reads.append({"theme": "ENERGY_TRANSITION", "published": t["day"], "source": sid, "doc": doc, "refining_quote": ref,
                            "transition_quote": quote(p, Q_GHG[fy]),
                            "reading": f"in scope, on the watch list: its scope names refining, and the {doc}'s own words tie climate rules to demand"})

# ── dividends, repurchase programs, the PSPI exchange ────────────────────────
dq = lambda q, s: quote(rel[q]["p1"], s)
assert not re.search(r"\$0?\.50 per", " ".join(lines(rel["Q2 2014"]["p1"]))), "the Q2 2014 release states the rate after all"
dividends = [
    {"published": d_q2, "source": sid_q2, "quarterly": 0.50, "annual": 2.00, "note": "up about 28 percent",
     "quote": quote(p_q2, "On May 7, 2014, our Board of Directors declared a quarterly cash dividend of $0.50 per common share, representing an "
                          "increase of approximately 28 percent from the prior quarter")},
    {"published": rel["Q2 2015"]["day"], "source": rel["Q2 2015"]["sid"], "quarterly": 0.56, "annual": 2.24, "note": "up 12 percent",
     "quote": dq("Q2 2015", "Increased quarterly dividend 12 percent to $0.56 per common share")},
    {"published": d_q6, "source": sid_q6, "quarterly": 0.63, "annual": 2.52, "note": "up 12.5 percent",
     "quote": quote(p_q6, "On May 4, 2016, our Board of Directors declared a quarterly cash dividend of $0.63 per common share, which represented a "
                          "12.5 percent increase from the previous quarter")},
    {"published": rel["Q2 2017"]["day"], "source": rel["Q2 2017"]["sid"], "quarterly": 0.70, "annual": 2.80, "note": "up 11 percent",
     "quote": dq("Q2 2017", "Increased quarterly dividend by 11 percent to 70 cents per common share")}]
dq("Q2 2016", "Increased quarterly dividend by 12.5 percent")
programs = [
    {"published": rel[q]["day"], "source": rel[q]["sid"], "text": text, "quote": dq(q, s)} for q, text, s in (
        ("Q4 2013", "repurchase authorizations of $5.0 billion, $2.0 billion of it new ($2.6 billion used by the end of 2013)",
         "Phillips 66’s board of directors approved $2.0 billion of additional share repurchases for total authorizations of $5.0 billion."),
        ("Q2 2014", "repurchase authorizations of $7.0 billion since 2012, $2.0 billion of it new",
         "In July, the board approved $2.0 billion of additional share repurchases for total authorizations of $7.0 billion since 2012."),
        ("Q3 2015", "a repurchase program raised by $2 billion, with about $3 billion of remaining capacity",
         "Phillips 66 recently announced a $2 billion increase to its share repurchase program, resulting in approximately $3 billion of remaining "
         "capacity under its current authorization"),
        ("Q3 2017", "a new $3 billion repurchase program, for $12 billion of authorizations since 2012",
         "Earlier this month we also announced a new $3 billion share repurchase program, increasing total authorizations to $12 billion since "
         "2012."))]
dq("Q4 2013", "the company has repurchased 44.1 million shares of common stock for $2.6 billion")
deals = [{"published": d_close, "source": sid_close, "deal": base["deals"][0]["deal"], "status": "closed",
          "quote": quote(p_close, "the exchange was completed on February 25, 2014, and resulted in 17,422,615 shares of Phillips 66 common stock "
                                  "being delivered to Phillips 66.")}]
quote(rel["Q4 2013"]["p1"], "Certain prior period amounts have been recast to reflect PSPI as Discontinued Operations.")
util = quote(ten[2015]["p"], "We expect 2016 utilization to be in the mid 90-percent range")
adds = [
    "8-K 2014-05-09, 2015-05-08, 2016-05-06 and 2017-05-05 (votes), 2014-06-04, 2014-10-06, 2015-10-23, 2016-10-07 and 2017-12-12 (directors "
    "and officers), 2017-02-09 (the bylaws)",
    "424B2 2014-11-13 with 8-K 2014-11-17, and 8-K 2017-04-21 (senior notes); S-3ASR 2015-11-10",
    f"the FY2015 10-K's '{util}': a refinery utilization figure, not a guide of revenue, EPS or a margin",
    "the changes at equity affiliates the releases report (DCP Midstream's $1.5 billion contribution of 2015, its impairments and its "
    "restructuring of January 2017) and Phillips 66 Partners' acquisitions: they stay inside the published figures",
    "the Q2 2017 release's revised Q1 2017 marketing sales (2,005 thousand barrels a day; 2,188 in the Q1 release): the Q1 print keeps its own",
    "the 10-Qs of 2014-2017 beyond the two quoted: filed after their releases, the same figures; read for guides and dividends"]

# ── the sheet: the 2012-2013 facts, then the new ones ────────────────────────
sheet = copy.deepcopy(base)
sheet["_doc"] = base["_doc"].replace("retro/generators/psx/gen_psx.py", "retro/generators/psx/gen_psx.py (2012-2013) and gen_psx_1417.py (2014-2017)")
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
ck = A.checklist or os.path.join(SP, "checklist_psx_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print("year-ago quarters a release shows differently from their first print:\n  " + "\n  ".join(recasts))
print(f"{out}: {len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints; {ck}: "
      f"{sum(len(set(v)) for v in CHECK.values())} strings")
