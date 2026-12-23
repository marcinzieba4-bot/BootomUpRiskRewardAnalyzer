#!/usr/bin/env python3
"""Extend retro/facts/PSX.json (Phillips 66) to 2018-2021: the Q4 2017 to Q3 2021 earnings releases with their supplemental data, the
FY2017 to FY2020 10-Ks, the 10-Qs that print CPChem's volumes once the releases stop, the dividends, repurchase programs and one deal.

It first runs gen_psx_1417.py (unchanged, which runs gen_psx.py) on the same folder, checks that sheet against the committed 2012-2017 one
by its hash, and only appends to it: every earlier fact stays as it was. The discipline is the same: each figure from its own labelled row,
each quoted sentence asserted present in its own filing, every derived figure computed here, and a verbatim checklist. Method and calls:
retro/README.md, "PSX 2018-2021". Run:

    python3 retro/tools/edgar.py index 1534701 <dir>
    python3 retro/tools/edgar.py fetch 1534701 <dir> --from 2011-11-01 --to 2021-12-31 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-4 424B3 424B2 S-3ASR
    python3 -I retro/generators/psx/gen_psx_1821.py --filings <dir> [--out retro/facts/PSX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_psx_1821.json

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
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_psx_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
BASE_SHA = "afe3c05d8cae58fe8e236ffbec1e59fee6479df5227fa0db6229bb8ff7853bc0"   # the 2012-2017 sheet as committed

with tempfile.TemporaryDirectory() as tmp:      # the 2014-2017 generator, run as it is; its helpers are reused below
    base_out = os.path.join(tmp, "base.json")
    argv, sys.argv = sys.argv, ["gen_psx_1417.py", "--filings", SP, "--out", base_out, "--checklist", os.path.join(tmp, "ck.json")]
    H = {"__name__": "gen_psx_1417", "__file__": os.path.join(HERE, "gen_psx_1417.py"), "__doc__": ""}
    with open(H["__file__"], encoding="utf-8") as fh, contextlib.redirect_stdout(io.StringIO()):
        exec(compile(fh.read(), H["__file__"], "exec"), H)
    sys.argv = argv
    with open(base_out, "rb") as fh:
        raw = fh.read()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2012-2017 facts differ from the committed sheet"
base = json.loads(raw)
G = H["G"]
G["CUT"] = "2021-12-31"
path, lines, quote, cells, num, row = (G[k] for k in ("path", "lines", "quote", "cells", "num", "row"))
anchor, pct, ser, total_row, one_off, per, CHECK = (G[k] for k in ("anchor", "pct", "ser", "total_row", "one_off", "per", "CHECK"))
SOURCES, KEEP = G["SOURCES"], G["KEEP"]
first = H["first"]
for p in CHECK:                                   # this batch's checklist holds its own strings only
    CHECK[p] = []
assert len(SOURCES) == 33

# ── the filings ──────────────────────────────────────────────────────────────
# (quarter, fiscal year, quarter number, the release's accession, the 10-Q's accession)
RELS = [("Q4 2017", 2017, 4, "0001534701-18-000029", None), ("Q1 2018", 2018, 1, "0001534701-18-000069", "0001534701-18-000071"),
        ("Q2 2018", 2018, 2, "0001534701-18-000092", "0001534701-18-000094"), ("Q3 2018", 2018, 3, "0001534701-18-000107", None),
        ("Q4 2018", 2018, 4, "0001534701-19-000058", None), ("Q1 2019", 2019, 1, "0001534701-19-000070", "0001534701-19-000072"),
        ("Q2 2019", 2019, 2, "0001534701-19-000092", "0001534701-19-000095"), ("Q3 2019", 2019, 3, "0001534701-19-000133", "0001534701-19-000135"),
        ("Q4 2019", 2019, 4, "0001534701-20-000036", None), ("Q1 2020", 2020, 1, "0001534701-20-000083", "0001534701-20-000085"),
        ("Q2 2020", 2020, 2, "0001534701-20-000118", "0001534701-20-000120"), ("Q3 2020", 2020, 3, "0001534701-20-000151", "0001534701-20-000154"),
        ("Q4 2020", 2020, 4, "0001534701-21-000034", None), ("Q1 2021", 2021, 1, "0001534701-21-000103", "0001534701-21-000106"),
        ("Q2 2021", 2021, 2, "0001534701-21-000148", "0001534701-21-000150"), ("Q3 2021", 2021, 3, "0001534701-21-000206", "0001534701-21-000209")]
KS = {2017: "0001534701-18-000065", 2018: "0001534701-19-000063", 2019: "0001534701-20-000070", 2020: "0001534701-21-000074"}
sid_no = len(SOURCES)


def add(acc, pattern, title):
    global sid_no
    sid_no += 1
    p, day = G["source"](f"PSX{sid_no}", acc, pattern, title)
    return f"PSX{sid_no}", p, day


rel, ten, tenq = {}, {}, {}
for q, fy, qn, acc, acc_q in RELS:
    sid, p2, day = add(acc, "EX-99.2__*", f"Phillips 66 {q} earnings release and supplemental data (8-K, exhibits 99.1 and 99.2)")
    rel[q] = dict(sid=sid, p1=path(acc, "EX-99.1__*.rows.txt"), p2=p2, day=day)
    if q == "Q4 2017":
        sid_brk, p_brk, d_brk = add("0001534701-18-000060", "EX-99.1__*",
                                    "Phillips 66 8-K of 2018-02-14, exhibit 99.1: agreement to repurchase shares from a Berkshire Hathaway subsidiary")
    if qn == 4:
        sid, p, day = add(KS[fy], "10-K__*", f"Phillips 66 FY{fy} 10-K")
        ten[fy] = dict(sid=sid, p=p, day=day)
    if q == "Q4 2019":
        sid_mar, p_mar, d_mar = add("0001534701-20-000075", "EX-99.1__*",
                                    "Phillips 66 8-K of 2020-03-24, exhibit 99.1: actions in response to the business environment")
    if acc_q and q != "Q1 2018":                  # Q1 2018's 10-Q adds nothing to its release
        sid, p, day = add(acc_q, "10-Q__*", f"Phillips 66 {q} 10-Q")
        tenq[q] = dict(sid=sid, p=p, day=day)
    if q == "Q2 2021":
        sid_psxp, p_psxp, d_psxp = add("0001534701-21-000192", "8-K__*", "Phillips 66 8-K of 2021-10-27: merger agreement with Phillips 66 Partners LP")

# ── the releases ─────────────────────────────────────────────────────────────
WORDS = {   # company-wide figures about the period ahead that are not a guide of revenue, EPS or a margin: shown only
    "Q4 2017": "In December 2017, Phillips 66 announced a 2018 capital budget of $2.3 billion, which includes $595 million at PSXP.",
    "Q3 2020": "The company expects 2020 consolidated capital expenditures and investments to be $3 billion, and adjusted capital spending to be "
               "$2.9 billion, net of cash capital contributions from joint venture partners.",
    "Q4 2020": "Announced 2021 capital budget of $1.7 billion, including Phillips 66 Partners",
    "Q3 2021": "By 2030, the company expects to reduce GHG emissions intensity by 30% for Scope 1 and 2 emissions from its operations and by 15% "
               "for Scope 3 emissions from its energy products, below 2019 levels."}


def layout(p2, fy, qn):
    """Columns of the quarter, its year-ago quarter, this year's and last year's totals; this year first, quarters not yet ended left out."""
    ls = lines(p2)
    i = ls.index("Phillips 66 Earnings Release Supplemental Data") + 1
    assert ls[i] == ("CONSOLIDATED INCOME STATEMENT" if fy < 2020 else "CONSOLIDATED STATEMENT OF OPERATIONS"), ls[i]
    assert [x.strip() for x in ls[i + 3].split("|")] == ["1st Qtr", "2nd Qtr", "3rd Qtr", "4th Qtr", "YTD"] * 2, ls[i + 3]
    assert ls[i + 2] == f"{fy} | {fy - 1}", ls[i + 2]
    assert {x for x in ls if re.fullmatch(r"20\d\d \| 20\d\d", x)} == {ls[i + 2]}
    return qn - 1, qn + 1 + qn - 1, qn, qn + 1 + 4, qn + 1 + 5


def table(p2):
    """The rows a print reads from the supplemental data, every column (CPChem's volumes: None once the release has no such table)."""
    ls = lines(p2)
    k = [i for i, x in enumerate(ls) if x.startswith("Worldwide") and "Equity Affiliates" in x][-1]
    head = next(x for x in ls if x in ("Marketing Petroleum Products Sales (MB/D)", "Refined Petroleum Products Sales (MB/D)"))
    m = ls.index(head)
    m = next(i for i in range(m, m + 20) if ls[i] == "Worldwide Marketing")
    e = anchor(ls, "Per Share of Common Stock")
    s = next(i for i, x in enumerate(ls) if "Average Common Shares Outstanding" in x)
    chem = any(x.startswith("Externally Marketed Sales Volumes") for x in ls)
    return {"ns": row(p2, ("Sales and other operating revenues*", "Sales and other operating revenues")),
            "pti": first(p2, r"(Income|Income \(loss\)|Loss) before income taxes \|"),
            "tax": first(p2, r"Income tax (expense|benefit|expense \(benefit\)) \|"), "ni": first(p2, r"Net (Income|Loss|Income \(Loss\)) Attributable to Phillips 66 \|"),
            "eps": first(p2, r"Diluted \|", e), "sh": first(p2, r"Diluted \|", s), "prod": row(p2, "Total", start=k),
            "products": row(p2, "Total", start=m),
            "chem": total_row(p2, "Externally Marketed Sales Volumes (MM Lbs)", "Specialties") if chem else None}, head


def derived(r):
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]), "prod_pct": pct(r["prod_prior"], r["prod"]),
            "products_pct": pct(r["products_prior"], r["products"]),
            "chem_pct": None if r["chem"] is None else pct(r["chem_prior"], r["chem"]), "pretax_margin": round(m(r["pti_m"], r["ns_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["ns_m"]) - m(r["pti_prior_m"], r["ns_prior_m"])) * 100, 1)}


ADJ_ROW = r"Adjusted earnings( \(loss\))? per share of common stock \(dollars\)"
GAAP_ROW = r"(Earnings|Earnings \(loss\)|Loss) per share of common stock \(dollars\)"
LABEL = {"Marketing Petroleum Products Sales (MB/D)": "marketing petroleum products sales",
         "Refined Petroleum Products Sales (MB/D)": "refined petroleum products sales"}
seen = {f"Q{p['q']} {p['fy']}": p["raw"] for p in base["prints"]}
prints, recasts, year = [], [], {}
for q, fy, qn, _, _ in RELS:
    x = rel[q]
    c, y, yc, yp, width = layout(x["p2"], fy, qn)
    t, head = table(x["p2"])
    assert all(len(v) == width for v in t.values() if v is not None), (q, width, {k: v and len(v) for k, v in t.items()})
    assert (t["chem"] is None) == ((fy, qn) >= (2018, 4)), q
    chem_src = None
    if t["chem"] is not None:
        chem = (t["chem"][c], t["chem"][y])
    elif qn == 4:                                 # neither the release nor any filing prints the fourth quarter's volumes: not reported
        chem = (None, None)
    else:                                         # the 10-Q of the same day (Q2 2021: the next) prints the quarter and its year-ago quarter
        v = total_row(tenq[q]["p"], "CPChem Externally Marketed Sales Volumes*", "Specialties")
        assert len(v) == (2 if qn == 1 else 4), (q, v)
        chem, chem_src = (v[0], v[1]), tenq[q]["sid"]
    r = {"ns_m": t["ns"][c], "ns_prior_m": t["ns"][y], "pti_m": t["pti"][c], "pti_prior_m": t["pti"][y], "ni_m": t["ni"][c],
         "eps_q": t["eps"][c], "eps_q_prior": t["eps"][y], "dil_sh_m": round(t["sh"][c] / 1000, 3), "prod": t["prod"][c],
         "prod_prior": t["prod"][y], "products": t["products"][c], "products_prior": t["products"][y], "chem": chem[0], "chem_prior": chem[1]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.02, (q, r)
    year[(fy, qn)] = ({k: v and v[yc] for k, v in t.items()}, {k: v and v[yp] for k, v in t.items()})
    old = seen[f"Q{qn} {fy - 1}"]
    for k in ("ns_m", "pti_m", "prod", "products", "chem"):   # the year-ago quarter as this filing shows it, against its first print
        now = r[k.replace("_m", "_prior_m") if k.endswith("_m") else k + "_prior"]
        if old[k] != now:
            recasts.append(f"{q}: year-ago {k} {old[k]} -> {now}")
    seen[q] = r
    adj, gaap = first(x["p1"], ADJ_ROW), first(x["p1"], GAAP_ROW)
    assert gaap[0] == r["eps_q"], (q, gaap, r["eps_q"])
    guide = {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}
    if q in WORDS:
        guide["shown_only"] = quote(x["p1"], WORDS[q])
    p = {"quarter": q, "fy": fy, "q": qn, "published": x["day"], "source": x["sid"], "release": x["day"],
         "release_time": SOURCES[x["sid"]]["filed"] + "; the webcast later that day", "raw": r,
         "products_label": LABEL[head], "eps_adjusted": adj[0], **derived(r),
         "shares_note": "the quarter's average diluted shares, as the release prints them",
         "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (the release date was not yet public)", "guide": guide}
    if chem_src:
        p["chem_source"] = chem_src
    if fy == 2018:                                # 2018 net of excise taxes, 2017 with them in: the release's own footnote gives 2017's
        note = first(x["p2"], r"\* Includes excise taxes on sales of (refined )?petroleum products for periods prior to the adoption of")
        assert len(note) == 5, (q, note)
        p["excise_prior_m"] = note[qn - 1]
    prints.append(p)
    assert re.search(r"webcast at (noon|1 p\.m)", " ".join(lines(x["p1"]))), q

# ── the full years in the Q4 releases ────────────────────────────────────────
last_k = base["history_vintages"][-1]
ADJ = {y: v for y, v in last_k["eps_normalized"].items() if int(y) >= 2011}
GAAP = {y: v for y, v in last_k["eps_gaap"].items() if int(y) >= 2011}
TESTS = dict(last_k["one_off_tests"])
ITEMS = {   # the special items each Q4 release's own table removes, by its line names
    2017: ("the provisional benefit of the U.S. tax law of December 2017 ($2,735M), the gain on consolidating a business, hurricane costs, "
           "pension settlements, claims and settlements, impairments by equity affiliates and certain tax impacts",
           ("U.S. tax reform", "Gain on consolidation of business", "Hurricane-related costs", "Pension settlement expense")),
    2018: ("pension settlements, claims and settlements, impairments by equity affiliates, certain tax impacts and the U.S. tax law's last effects",
           ("Pension settlement expense", "Impairments by equity affiliates", "Certain tax impacts", "U.S. tax reform")),
    2019: ("impairments ($853M before tax), impairments by equity affiliates, claims and settlements, asset dispositions, certain tax impacts, "
           "and $65M before tax of lower-of-cost-or-market inventory adjustments",
           ("Impairments", "Impairments by equity affiliates", "Lower-of-cost-or-market inventory adjustments", "Asset dispositions")),
    2020: ("impairments ($4,241M before tax), pension settlements, asset dispositions, hurricane costs, claims and settlements, certain tax "
           "impacts, and $55M before tax of gains from lower-of-cost-or-market inventory adjustments",
           ("Impairments", "Pension settlement expense", "Lower-of-cost-or-market inventory adjustments", "Asset dispositions"))}
EXCISE = ("sales and other operating revenues, net of excise taxes from 2018 (the new revenue standard, adopted without restating earlier years) "
          "and with them in before, a seam as published")
OWN = ("2012 is the first year with a share count of the company's own (the years before carry the shares distributed)")
FY, EXCLUDED = {}, {}
for p in prints:
    if p["q"] != 4:
        continue
    fy, x = p["fy"], rel[p["quarter"]]
    y, y0 = str(fy), str(fy - 1)
    now, prior = year[(fy, 4)]
    at = anchor(lines(x["p1"]), "Except as Indicated")
    assert lines(x["p1"])[at + 1:at + 3] == [f"{fy} | {fy - 1}", "Q4 | Q3 | Year | Q4 | Year"]
    ae, ge = first(x["p1"], ADJ_ROW), first(x["p1"], GAAP_ROW)
    en = first(x["p1"], r"Consolidated Earnings( \(Loss\))? \|", at)
    an = first(x["p1"], r"Adjusted earnings( \(loss\))? \|", at)
    for lab in ITEMS[fy][1]:
        first(x["p1"], re.escape(lab) + r" \|", at)
    assert (en[2], en[4], ge[2], ge[4]) == (now["ni"], prior["ni"], now["eps"], prior["eps"]), (fy, en, ge)
    assert ge[4] == GAAP[y0] and ae[4] == ADJ[y0], (fy, "the year before restated")
    GAAP[y] = ge[2]
    d = round(an[2] - en[2], 1)
    test = one_off(y, now["ni"], max(d, 0), max(-d, 0), ge[2], x["sid"], "the release's special items, net after tax")
    actual = {"fy": fy, "eps": ae[2], "eps_gaap": ge[2], "revenue_m": now["ns"], "revenue_prior_m": prior["ns"], "net_income_m": now["ni"],
              "diluted_shares_m": round(now["sh"] / 1000, 3), "pretax_margin": round(now["pti"] / now["ns"] * 100, 2),
              "tax_rate": round(now["tax"] / now["pti"], 4), "sales_growth": pct(prior["ns"], now["ns"]), "excluded": False, "restates_eps": {}}
    usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
    if fy == 2017:                                # the mirror test: benefits larger than the income without them; the published figure stands
        assert test["distorted"] and test["listed_benefits_m"] > test["core_m"]
        test.update(kept=True, kept_on="the company's published figure without the listed items")
    if fy == 2020:                                # a loss on the company's own figure too: no P/E, so the year leaves the history (the XOM rule)
        assert ae[2] < 0 and ge[2] < 0
        test["kept"] = False
        actual.update(eps=None, excluded=True, excluded_note=f"a loss even on the company's adjusted figure, {usd(ae[2])} (GAAP {usd(ge[2])})")
        EXCLUDED[y] = actual["excluded_note"]
    else:
        ADJ[y] = ae[2]
    assert test["kept"] != actual["excluded"], test
    assert fy == 2017 or fy == 2020 or not test["distorted"], test
    TESTS[y] = test
    actual["one_off_test"] = test
    actual["note"] = (f"the company's full-year adjusted EPS, {usd(ae[2])} for {fy} (GAAP {usd(ge[2])}); the release's table removes by name "
                      f"{ITEMS[fy][0]}" + ("; the year is excluded, a loss on both figures" if fy == 2020 else ""))
    actual["shares_note"] = f"average diluted shares; {OWN}; {fy} from the Q4 {fy} release"
    if fy >= 2018:
        actual["revenue_note"] = EXCISE
    p["fy_actual"] = actual
    FY[fy] = now

# ── the 10-Ks ────────────────────────────────────────────────────────────────
rev, shares = dict(last_k["revenue_usd_b"]), dict(last_k["diluted_shares_m"])
OLD_EPS = {y: last_k["eps_normalized"][y] for y in ("2008", "2009")}
OLD_GAAP = {y: last_k["eps_gaap"][y] for y in ("2008", "2009", "2010")}
EX10 = last_k["eps_excluded"]["2010"]
Q_COMM = ("Our operating results and future rate of growth are exposed to the effects of changing commodity prices and refining, marketing and "
          "petrochemical margins.")
Q_COMP = "The refining and marketing industry is highly competitive with respect to both feedstock supply and {} markets."
Q_CHEM = ("The chemicals and plastics industry is mainly a commodity-based industry where the margins for key products are based on supply and "
          "demand, as well as cost factors.")
Q_GHG = ("The adoption of climate change legislation or regulation could result in increased operating costs and reduced demand for the refined "
         "{}products we produce.")
CLOUD = ("out of scope: its scope names on-premise hardware, storage, databases and data-center outsourcing, and the {} names the cloud only among "
         "its information systems' service providers")
ECOM = H["ECOM"]
STREAM = H["STREAM"]
OUTLETS = {2018: "Our wholesale operations utilized a network of marketers operating approximately 5,600 outlets.",
           2019: "At December 31, 2019, we had approximately 7,540 branded outlets in 48 states.",
           2020: "At December 31, 2020, we had approximately 7,590 branded outlets in 48 states and Puerto Rico."}
Q_EV = ("Advanced technology and increased use of vehicles that do not use petroleum-based transportation fuels or that are powered by hybrid "
        "engines would reduce demand for motor fuel.")
CRYPTO = ("out of scope: its scope names payments networks, banks, exchanges and remittance, and the {} contains no word 'cryptocurrency' or "
          "'blockchain'")
SEGS = ("Midstream", "Chemicals", "Refining", "Marketing and Specialties", "Corporate and Other")
WHO = H["WHO"]
vint, theme_reads = [], []
for fy, t in ten.items():
    p, sid, x, doc = t["p"], t["sid"], rel[f"Q4 {fy}"], f"FY{fy} 10-K"
    ls = lines(p)
    STM = ("Consolidated Statement of Income" if fy < 2020 else "Consolidated Statement of Operations") + " | Phillips 66"
    SALES = ("Sales and other operating revenues*", "Sales and other operating revenues")
    i_s = anchor(ls, STM)
    s_rev, s_pti = row(p, SALES, start=i_s), first(p, r"Income( \(loss\))? before income taxes \|", i_s)
    s_tax = first(p, r"Income tax expense \(benefit\) \|", i_s)
    i_w = next(i for i in range(i_s, i_s + 60) if ls[i].startswith("Weighted-Average Common Shares Outstanding"))
    s_eps = first(p, r"Diluted \|", i_s)
    s_sh = first(p, r"Diluted \|", i_w)
    assert any(re.fullmatch(rf"(Years Ended December 31 \| )?{fy} \| {fy - 1} \| {fy - 2}", l) for l in ls[i_s:i_s + 6]), (fy, ls[i_s:i_s + 6])
    if fy < 2020:
        ys = [str(fy - i) for i in range(5)]
        i6 = [i for i, l in enumerate(ls) if l == "Item 6. SELECTED FINANCIAL DATA"][-1]
        head = next(i for i in range(i6, i6 + 12) if ls[i] == " | ".join(ys))
        k_rev = ser(row(p, SALES, start=head, n=5), ys)
        i_ni = next(i for i in range(head, head + 20) if ls[i].startswith("Net income attributable to Phillips 66 |"))
        k_ni, k_eps = ser(first(p, r"Net income attributable to Phillips 66 \|", i_ni), ys), ser(first(p, r"Diluted \|", i_ni), ys)
        assert [k_rev[y] for y in ys[:3]] == s_rev and [k_eps[y] for y in ys[:3]] == s_eps, fy
    else:                                         # no selected data any more: the years in the income statement (the ACN FY21 rule)
        assert not [l for l in ls if re.match(r"Item 6\. SELECTED FINANCIAL DATA$", l)]
        ys = [str(fy - i) for i in range(3)]
        k_rev, k_eps = ser(s_rev, ys), ser(s_eps, ys)
        k_ni = ser(first(p, r"Net income \(loss\) attributable to Phillips 66 \|"), ys)
    for y in ys:                                  # the 10-K repeats the releases' and earlier 10-Ks' figures
        assert GAAP[y] == k_eps[y], (fy, y)
        assert rev.get(y, round(k_rev[y] / 1000, 4)) == round(k_rev[y] / 1000, 4), (fy, y, "sales restated")
    assert (k_rev[str(fy)], s_pti[0], s_tax[0], s_sh[0]) == (FY[fy]["ns"], FY[fy]["pti"], FY[fy]["tax"], FY[fy]["sh"]), fy
    rev.update({y: round(k_rev[y] / 1000, 4) for y in ys})
    for y, v in zip(ys[:3], s_sh):
        assert shares.get(y, round(v / 1000, 3)) == round(v / 1000, 3), (fy, y, "a share count restated")
        shares[y] = round(v / 1000, 3)
    i_cf = anchor(ls, "Consolidated Statement of Cash Flows | Phillips 66")
    ocf, capex = row(p, "Net Cash Provided by Operating Activities", start=i_cf)[0], row(p, "Capital expenditures and investments", start=i_cf)[0]
    i_c = [i for i, l in enumerate(ls) if l.startswith("Consolidated sales and other operating revenues |")
           and any(z.startswith("Total Refining |") for z in ls[i - 10:i])][0]
    i0 = [i for i in range(i_c - 40, i_c) if ls[i].replace("*", "") == f"{fy} | {fy - 1} | {fy - 2}"][-1]
    groups = []
    for lab in SEGS:
        v = first(p, ("Total " if lab in ("Midstream", "Refining", "Marketing and Specialties") else "") + re.escape(lab) + r" \|", i0)
        groups.append([lab, v[0], pct(v[1], v[0])])
    assert sum(g[1] for g in groups) == k_rev[str(fy)], (fy, groups)
    yy = [str(y) for y in range(max(2008, fy - 9), fy + 1)]
    gone = {**({"2010": EX10} if "2010" in yy else {}), **{y: v for y, v in EXCLUDED.items() if y in yy}}
    tests = {y: TESTS[y] for y in yy}
    assert [y for y in yy if not tests[y]["kept"]] == sorted(gone)
    normal = {y: (ADJ[y] if int(y) >= 2011 else OLD_EPS[y]) for y in yy if y not in gone}
    gaap = {y: (GAAP[y] if int(y) >= 2011 else OLD_GAAP[y]) for y in yy}
    adj_txt = ", ".join(f"{y} ${ADJ[y]:.2f} (GAAP ${GAAP[y]:.2f})" for y in yy if y in ADJ)
    old_txt = {"2008": f"2008 (${OLD_EPS['2008']:.2f}, the FY2012 10-K)",
               "2009": f"2009 (${OLD_EPS['2009']:.2f} from continuing operations, the FY2013 10-K, which recasts it without PSPI)"}
    olds = [old_txt[y] for y in ("2008", "2009") if y in yy]
    all_text = " ".join(ls)
    assert not re.search(r"\bstreaming\b|e-commerce|electronic commerce|online retail|cryptocurrenc|blockchain", all_text, re.I), fy
    assert bool(re.search("electric vehicle", all_text, re.I)) == (fy == 2017), fy     # EV is live only from 2020
    assert set(re.findall(r"[^ ]*\bcloud\b[^ ]* [^ ]* [^ ]*", all_text, re.I)) == {"cloud-based service providers),"}, fy
    ref = "refined product" if fy == 2017 else "refined petroleum product"
    pet = "" if fy == 2017 else "petroleum "
    comm = [quote(p, Q_COMP.format(ref)), quote(p, Q_CHEM)]
    if fy < 2020:
        comm = [quote(p, Q_COMM), *comm, quote(p, "In addition, the petrochemicals industry is both cyclical and volatile.")]
    else:                                         # the rewritten risk factors no longer say "cyclical"
        assert "both cyclical and volatile" not in all_text
        comm = [quote(p, "Our financial results are affected by changing commodity prices and margins for refined petroleum, petrochemical and "
                         "plastics products."), *comm,
                quote(p, "Historically, margins have been volatile, and we expect they will continue to be volatile in the future.")]
    energy = ("Renewable fuels, alternative energy mandates and energy conservation efforts could reduce demand for refined products." if fy == 2017
              else "Additionally, renewable fuels, alternative energy mandates and energy conservation efforts could reduce demand for refined "
                   "petroleum products.")
    srcs = [x["sid"]] + (["PSX30"] if fy > 2017 else ["PSX6", "PSX5", "PSX12", "PSX30"]) + ([ten[2017]["sid"], ten[2019]["sid"]] if fy == 2020 else
                                                                                         [ten[2017]["sid"]] if fy > 2017 else [])
    rn = EXCISE if fy >= 2018 else ("sales and other operating revenues, excise taxes in, each year from the latest 10-K that reports it: from 2009 "
                                    "without PSPI (discontinued), 2008 from the FY2012 10-K with it")
    vint.append(
        {"published": t["day"], "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100}", "also_sources": srcs,
         "periods": {y: per(y, k_rev[y], k_ni[y], k_eps[y], None, "Phillips 66") for y in sorted(ys)},
         "eps_normalized": normal, "eps_gaap": gaap, "eps_excluded": gone, "one_off_tests": tests, "revenue_usd_b": dict(sorted(rev.items())),
         "prev_fy_pretax_margin": round(s_pti[0] / k_rev[str(fy)] * 100, 2), "check_year": fy, "tax_rate": round(s_tax[0] / s_pti[0], 4),
         "prev_fy_sales_growth": pct(k_rev[str(fy - 1)], k_rev[str(fy)]), "fcf_b": round((ocf + capex) / 1000, 3), "fcf_label": f"FY{fy % 100}",
         "groups": groups, "groups_basis": f"{fy} sales and other operating revenues by segment (the {doc}'s segment note)",
         "diluted_shares_m": dict(sorted(shares.items())), "revenue_note": rn,
         "shares_note": f"average diluted shares from the 10-Ks; {OWN}",
         "normalization": f"diluted EPS: the company's adjusted figures from 2011, {adj_txt}, which leave out named special items (the Q4 releases; "
                          "from 2012 also PSPI's earnings, discontinued)"
                          + (f"; GAAP for {' and '.join(olds)}, on the shares distributed" if olds else ""),
         "words_from": f"{doc} ({sid})", "why_quotes": comm, "energy_quote": quote(p, energy)})
    for th, txt in (("CLOUD", CLOUD), ("ECOMMERCE", ECOM), ("STREAMING", STREAM)) + ((("CRYPTO", CRYPTO),) if fy >= 2019 else ()):
        theme_reads.append({"theme": th, "published": t["day"], "source": sid, "reading": txt.format(doc)})
    in_ = " in the United States and Europe."
    ref = quote(p, "Our Refining segment refines crude oil and other feedstocks into petroleum products" +
                (" (such as gasoline, distillates and aviation fuels) at 13 refineries" if fy < 2019 else
                 ", such as gasoline, distillates and aviation fuels, at 13 refineries") + in_)
    theme_reads.append({"theme": "ENERGY_TRANSITION", "published": t["day"], "source": sid, "doc": doc, "refining_quote": ref,
                        "transition_quote": quote(p, Q_GHG.format(pet)),
                        "reading": f"in scope, on the watch list: its scope names refining, and the {doc}'s own words tie climate rules to demand"})
    if fy >= 2018:                                # the 10-Ks the dates from EV's live date (2020-01-01) read
        r = {"theme": "EV", "published": t["day"], "source": sid, "doc": doc, "outlets_quote": quote(p, OUTLETS[fy])}
        if fy < 2020:
            r["reading"] = (f"its scope names fuel retail, and the company sells branded fuel ('{OUTLETS[fy]}'), but the {doc} names no electric "
                            "vehicles, so it is not on the watch list")
        else:
            r["ev_quote"] = quote(p, Q_EV)
            r["reading"] = (f"in scope, on the watch list: its scope names fuel retail ('{OUTLETS[fy]}'), and the {doc}'s own words tie vehicles "
                            "that use no petroleum-based fuel to demand")
        theme_reads.append(r)

# ── dividends, repurchase programs, the Phillips 66 Partners merger ──────────
dq = lambda q, s: quote(rel[q]["p1"], s)
assert not re.search(r"\$0?\.80|80 cents", " ".join(lines(rel["Q2 2018"]["p1"]))), "the Q2 2018 release states the rate after all"
dq("Q2 2018", "Increased quarterly dividend by 14 percent")
dividends = [
    {"published": tenq["Q2 2018"]["day"], "source": tenq["Q2 2018"]["sid"], "quarterly": 0.80, "annual": 3.20, "note": "up 14 percent",
     "quote": quote(tenq["Q2 2018"]["p"], "On May 9, 2018, our Board of Directors declared a quarterly cash dividend of $0.80 per common share.")},
    {"published": rel["Q2 2019"]["day"], "source": rel["Q2 2019"]["sid"], "quarterly": 0.90, "annual": 3.60, "note": "up 12.5 percent",
     "quote": dq("Q2 2019", "Increased quarterly dividend by 12.5% to $0.90 per common share")},
    {"published": rel["Q3 2021"]["day"], "source": rel["Q3 2021"]["sid"], "quarterly": 0.92, "annual": 3.68, "note": "up from $0.90",
     "quote": dq("Q3 2021", "Recently increased quarterly dividend to 92 cents per share")}]
programs = [
    {"published": d_brk, "source": sid_brk,
     "text": "an agreement to repurchase 35 million shares from a Berkshire Hathaway subsidiary for $3.3 billion, beside authorizations of $12 "
             "billion since 2012",
     "quote": quote(p_brk, "it has agreed to repurchase 35 million shares of Phillips 66 common stock from a wholly-owned subsidiary of Berkshire "
                           "Hathaway Inc. (NYSE: BRK.A; BRK.B) for $93.725 per share. This $3.3 billion repurchase is expected to close on Feb. 14, "
                           "2018.")},
    {"published": rel["Q1 2018"]["day"], "source": rel["Q1 2018"]["sid"],
     "text": "repurchase authorizations of $12 billion since 2012, and 35 million shares bought back in one $3.3 billion transaction in the first "
             "quarter of 2018",
     "quote": dq("Q1 2018", "First-quarter share repurchases included the repurchase of 35 million shares in a single transaction for $3.3 billion.")},
    {"published": rel["Q3 2019"]["day"], "source": rel["Q3 2019"]["sid"],
     "text": "a new $3 billion repurchase program, after authorizations of $12 billion since 2012",
     "quote": dq("Q3 2019", "we announced a new $3 billion share repurchase program")},
    {"published": d_mar, "source": sid_mar, "text": "share repurchases suspended from March 18, 2020",
     "quote": quote(p_mar, "Temporarily suspended share repurchases effective March 18.")}]
deals = [{"published": d_psxp, "source": sid_psxp, "deal": "Phillips 66 Partners LP merger", "status": "agreed",
          "quote": quote(p_psxp, "will be converted into the right to receive 0.50 (the “Exchange Ratio”) shares of common stock")}]
quote(tenq["Q2 2018"]["p"], "using the modified retrospective transition method applied to all contracts.")
adds = [
    "8-K 2018-05-10, 2019-05-08, 2020-05-07 and 2021-05-13 (votes); 2019-10-07, 2020-07-08, 2020-07-23, 2020-10-09, 2021-03-01, 2021-03-09, "
    "2021-06-07, 2021-07-15 and 2021-07-21 (directors and officers); 2020-11-12 and 2021-10-07 (answers to shareholder proposals)",
    "424B3, 424B2 and 8-K of February-March 2018, April, June and November 2020 and November 2021 (senior notes); 8-K 2019-08-01, 2020-04-07 "
    "and 2020-11-23 (credit agreements); S-3ASR 2019-07-26",
    "8-K 2018-10-26 (a 2019 capital budget between $2 billion and $2.5 billion): no guide of revenue, EPS or a margin",
    "8-K 2019-07-26 and 2019-08-01: Phillips 66 Partners' incentive distribution rights exchanged for its units inside the group; the published "
    "figures carry it (the rule for Phillips 66 Partners' acquisitions)",
    "8-K 2020-03-24 beyond the suspended repurchases (capital spending and costs cut, a term loan)",
    "8-K 2020-08-12 (the San Francisco Refinery in Rodeo to make renewable fuels) and 8-K 2021-11-08 (the Alliance Refinery to become a terminal): "
    "plans for refineries, no guided number, no deal; their costs enter inside the published quarters",
    "8-K 2021-04-05: a preliminary range of the first quarter's net loss, printed as a result on 2021-04-30; no revenue, EPS or margin",
    "S-4 of 2021-12-10 (the Phillips 66 Partners merger, the terms of the 8-K of 2021-10-27)",
    "the FY2018 and FY2020 10-Ks' yearly CPChem volumes: no filing prints a fourth quarter's once the releases stop (from Q4 2018)",
    "the other 10-Qs of 2018-2021 beyond CPChem's volumes and the dividend: the same figures; read for guides and dividends"]

# ── the sheet: the 2012-2017 facts, then the new ones ────────────────────────
sheet = copy.deepcopy(base)
sheet["_doc"] = base["_doc"].replace("gen_psx.py (2012-2013) and gen_psx_1417.py (2014-2017)",
                                     "gen_psx.py (2012-2013), gen_psx_1417.py (2014-2017) and gen_psx_1821.py (2018-2021)")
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
ck = A.checklist or os.path.join(SP, "checklist_psx_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print("year-ago quarters a filing shows differently from their first print:\n  " + "\n  ".join(recasts))
print(f"{out}: {len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints; {ck}: "
      f"{sum(len(set(v)) for v in CHECK.values())} strings")
