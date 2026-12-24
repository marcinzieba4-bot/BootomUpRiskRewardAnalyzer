#!/usr/bin/env python3
"""Extend retro/facts/MPC.json (Marathon Petroleum Corporation) to 2018-2021: the Q4 2017 to Q3 2021 earnings releases, the FY2017 to
FY2020 10-Ks, the tax law of December 2017, the Andeavor merger, the sale of Speedway, the dividends and repurchase programs.

It first runs gen_mpc_1417.py (unchanged; that runs gen_mpc.py) on the same folder, checks that sheet against the committed 2011-2017 one by
its hash, and only appends to it: every earlier fact stays as it was. The discipline is the same: each figure from its own labelled row, each
quoted sentence asserted present in its own filing, every derived figure computed here, and a verbatim checklist. Method and calls:
retro/README.md, "MPC 2018-2021". Run:

    python3 retro/tools/edgar.py index 1510295 <dir>
    python3 retro/tools/edgar.py fetch 1510295 <dir> --from 2011-01-01 --to 2021-12-31 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-4 S-4/A 424B3 S-3ASR
    python3 -I retro/generators/mpc/gen_mpc_1821.py --filings <dir> [--out retro/facts/MPC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mpc_1821.json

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
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/MPC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_mpc_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
BASE_SHA = "b98a6513ffbfc0ab457870dcb655746410ab9fdad864e940fa1a9e317425306d"   # the 2011-2017 sheet as committed

with tempfile.TemporaryDirectory() as tmp:      # the 2014-2017 generator, run as it is; its helpers (gen_mpc.py's, in E) are reused below
    base_out = os.path.join(tmp, "base.json")
    argv, sys.argv = sys.argv, ["gen_mpc_1417.py", "--filings", SP, "--out", base_out, "--checklist", os.path.join(tmp, "ck.json")]
    E = {"__name__": "gen_mpc_1417", "__file__": os.path.join(HERE, "gen_mpc_1417.py"), "__doc__": ""}
    with open(E["__file__"], encoding="utf-8") as fh:
        exec(compile(fh.read(), E["__file__"], "exec"), E)
    sys.argv = argv
    with open(base_out, "rb") as fh:
        raw = fh.read()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2011-2017 facts differ from the committed sheet"
base = json.loads(raw)
G = E["G"]
G["CUT"] = "2021-12-31"
G["CHECK"].clear()
path, lines, quote, at, take, cells, pct, ser, yrs, one_off, per, published, CHECK = (
    G[k] for k in ("path", "lines", "quote", "at", "take", "cells", "pct", "ser", "yrs", "one_off", "per", "published", "CHECK"))
SPLIT = E["SPLIT"]

# ── the filings, in date order (the source ids follow the dates of publication) ──
RELS = [("Q4 2017", 2017, 4, "0001510295-18-000010"), ("Q1 2018", 2018, 1, "0001510295-18-000034"),
        ("Q2 2018", 2018, 2, "0001510295-18-000122"), ("Q3 2018", 2018, 3, "0001510295-18-000209"),
        ("Q4 2018", 2018, 4, "0001510295-19-000010"), ("Q1 2019", 2019, 1, "0001510295-19-000038"),
        ("Q2 2019", 2019, 2, "0001510295-19-000094"), ("Q3 2019", 2019, 3, "0001510295-19-000132"),
        ("Q4 2019", 2019, 4, "0001510295-20-000002"), ("Q1 2020", 2020, 1, "0001510295-20-000062"),
        ("Q2 2020", 2020, 2, "0001510295-20-000081"), ("Q3 2020", 2020, 3, "0001510295-20-000102"),
        ("Q4 2020", 2020, 4, "0001510295-21-000019"), ("Q1 2021", 2021, 1, "0001510295-21-000062"),
        ("Q2 2021", 2021, 2, "0001510295-21-000111"), ("Q3 2021", 2021, 3, "0001510295-21-000125")]
R = {q: acc for q, _, _, acc in RELS}
KS = {2017: "0001510295-18-000024", 2018: "0001510295-19-000014", 2019: "0001510295-20-000006", 2020: "0001510295-21-000027"}
AND1, AND2 = "0001193125-18-140584", "0001193125-18-289740"
SPW1, SPW2 = "0001510295-20-000080", "0001510295-21-000078"
OTHER = [(AND1, "EX-99.1__*", "Marathon Petroleum 8-K of 2018-04-30, exhibit 99.1: agreement to acquire Andeavor"),
         (AND2, "8-K__*", "Marathon Petroleum 8-K of 2018-10-01: completion of the merger with Andeavor"),
         (SPW1, "8-K__*", "Marathon Petroleum 8-K of 2020-08-03: agreement to sell Speedway to 7-Eleven"),
         (SPW2, "EX-99.1__*", "Marathon Petroleum 8-K of 2021-05-14, exhibit 99.1: close of the sale of Speedway and return of capital plans")]
todo = ([(acc, "EX-99.1__*", f"Marathon Petroleum {q} earnings release (8-K, exhibit 99.1)") for q, _, _, acc in RELS]
        + [(acc, "10-K__*", f"Marathon Petroleum FY{fy} 10-K") for fy, acc in KS.items()] + OTHER)
SOURCES = dict(base["sources"])
SID, P, DAY = {}, {}, {}
for acc, pattern, title in sorted(todo, key=lambda x: published(x[0])):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    sid = f"MPC{len(SOURCES) + 1}"
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/1510295/{acc.replace('-', '')}/{name}.htm"}
    SID[acc], P[acc], DAY[acc] = sid, p, day
assert [s["published"] for s in SOURCES.values()] == sorted(s["published"] for s in SOURCES.values())
rq = lambda q, s: quote(P[R[q]], s)

# ── the releases ─────────────────────────────────────────────────────────────
KEEP = G["KEEP"]
WORDS = {   # figures a release states about the period ahead that are not a guide of revenue, EPS or a margin: shown only
    "Q4 2017": "MPC’s investment plan, excluding MPLX, totals approximately $1.6 billion.",
    "Q1 2019": "The company's second quarter 2019 outlook for the R&M segment includes total throughput guidance of 2,925 thousand barrels per day "
               "and total direct operating costs of $8.70 per barrel.",
    "Q1 2020": "Consolidated capital spending reductions of $1.4 billion, or approximately 30%, which takes expected spending levels down to $3.0 "
               "billion for 2020.",
    "Q2 2021": "The company reiterated its commitment to repurchase the remaining $9 billion of shares within the next 12 to 16 months.",
    "Q3 2021": "reiterated its commitment to repurchase the remaining $7.5 billion of shares by the end of 2022"}
ITEMS = {   # the one-off items a release names inside its quarter's GAAP earnings (to Q1 2019 no release publishes an adjusted EPS)
    "Q4 2017": "Earnings for the fourth quarter and full year include a tax benefit of approximately $1.5 billion (or $3.04 and $2.93 per diluted "
               "share for the fourth quarter and full year, respectively) as a result of remeasuring certain net deferred tax liabilities using "
               "the lower corporate tax rate.",
    "Q3 2018": "Third quarter 2018 earnings included pre-tax charges of $49 million related to pension settlement and transaction costs, or "
               "approximately $0.08 per diluted share.",
    "Q4 2018": "Earnings included costs of $745 million, or $1.06 per diluted share, due to purchase accounting related inventory effects, "
               "expenses associated with the Andeavor combination, and MPLX debt extinguishment costs.",
    "Q1 2019": "First quarter 2019 earnings included a net benefit of $0.08 per diluted share related to a non-cash gain which was partially "
               "offset by transaction-related costs and prior period tax adjustments."}
# the consumer excise taxes inside each 2017 quarter's revenues, from that quarter's own release (the year-ago quarters of 2018)
PRE = {**{q: acc for q, _, _, acc in E["RELS"]}, "Q4 2017": R["Q4 2017"]}
ptax = {}
for n_ in (1, 2, 3, 4):
    pp = path(PRE[f"Q{n_} 2017"], "EX-99.1__*.rows.txt")
    ptax[n_] = take(pp, at(pp, r"Consumer excise taxes \|", 0), 2)[0]
rq("Q1 2018", "elected to report certain taxes on a net basis. We applied the standard using the modified retrospective method and, therefore, "
              "comparative information continues to reflect certain taxes on a gross basis.")
rq("Q4 2018", "The 2017 periods include consumer excise taxes. In 2018, most of the consumer excise taxes are reported on a net basis following "
              "the January 1, 2018 adoption of ASC 606 - Revenue from Contracts with Customers.")
rq("Q4 2018", "Includes the results of Andeavor from the October 1, 2018 acquisition date forward.")
TAXN = lambda n: (f"revenues leave out most consumer excise taxes from 2018, while the year-ago quarter's hold ${ptax[n]:,.0f} million of them "
                  "(growth as reported)")
ANDN = ("throughputs, fuel volumes, revenues and pipeline volumes hold Andeavor from its purchase on 2018-10-01, the year-ago quarter does not "
        "(growth as reported)")
DISC = ("revenues and pre-tax income are those of continuing operations in both quarters: the release presents Speedway as discontinued and the "
        "group's fuel sales to it as third-party sales")
GONE = "; it reports no Speedway fuel volumes, the business having been sold on 2021-05-14"
NOTES = {"Q4 2017": E["PFJN"].replace("in the fourth quarter of 2016, the year-ago quarter does", "during the fourth quarter of 2016, the year-ago "
                                      "quarter does in part"),
         "Q1 2018": TAXN(1), "Q2 2018": TAXN(2), "Q3 2018": TAXN(3), "Q4 2018": ANDN + "; " + TAXN(4), "Q1 2019": ANDN, "Q2 2019": ANDN,
         "Q3 2019": ANDN, "Q3 2020": DISC, "Q4 2020": DISC, "Q1 2021": DISC, "Q2 2021": DISC + GONE, "Q3 2021": DISC + GONE}
assert NOTES["Q4 2017"] != E["PFJN"]
rq("Q3 2020", "Speedway’s results are required to be presented separately as discontinued operations.")
rq("Q3 2020", "Speedway sales to retail customers and net results are reflected in income from discontinued operations, net of tax and Refining & "
              "Marketing intercompany sales to Speedway are presented as third-party sales.")
rq("Q2 2021", "The sale of Speedway to 7-Eleven closed on May 14, 2021.")
SALES = r"Sales and other operating revenues ?(\(including consumer excise taxes\))?(\([a-z]\))? ?\|"
NI, SHARE = r"Net (income|loss|income \(loss\)) attributable to MPC \|", r"Net (income|loss|income \(loss\))( attributable to MPC)? per share \|"


def related(p, s, off):
    """Sales to related parties, this year's and last year's: a line of its own to Q1 2019, inside the first line from Q2 2019."""
    x = lines(p)[s + 1]
    if x.startswith("Sales to related parties |"):
        return take(p, s + 1, off + 2)[off:off + 2]
    assert re.match(r"(Income|Loss|Income \(loss\)) from equity method investments(\([a-z]\))? \|", x), (p, x)
    return [0.0, 0.0]


def release(p, off=0):
    """A quarter (off=0) or, in a Q4 release, the full year (off=2), with the year before it, from the release's statement and statistics.
    From Q3 2020 income before income taxes is that of continuing operations, as the release's statement prints it."""
    g = lambda i: take(p, i, off + 2)[off:off + 2]
    s = at(p, SALES, 0)
    ns, sr = g(s), related(p, s, off)
    pti = g(at(p, r"(Income|Loss|Income \(loss\)) (from continuing operations )?before income taxes \|", 0, s))
    tax = g(at(p, r"(Provision|\(Benefit\) provision|Provision \(benefit\)|Benefit) for income taxes( on continuing operations)? \|", 0, s))
    ni = g(at(p, NI, 0, s))
    d = at(p, r"Diluted:", 0, s)
    eps, sh = g(at(p, SHARE, 0, d)), g(at(p, r"Weighted average shares( outstanding)?( \(in millions\))?:? \|", 0, d))
    c = at(p, r"Crude oil refined \|", 0, s)                          # the system's own table comes first, the regions' after it
    thru = g(at(p, r"(Total|Net refinery throughput) \|", 0, c))
    gl = [i for i, x in enumerate(lines(p)) if i > s and re.match(r"(Gasoline and distillate|Speedway fuel) sales \(millions of gallons\) \|", x)]
    gal = g(gl[0]) if gl else [None, None]
    pipe = g(at(p, r"(Crude oil (and|&) refined product pipeline|Pipeline) throughputs \(mbpd\)\([a-z]\) \|", 0, s))
    r = {"ns_m": ns[0] + sr[0], "ns_prior_m": ns[1] + sr[1], "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": ni[0], "eps_q": eps[0],
         "eps_q_prior": eps[1], "dil_sh_m": sh[0], "thru": thru[0], "thru_prior": thru[1], "gallons": gal[0], "gallons_prior": gal[1],
         "pipe": pipe[0], "pipe_prior": pipe[1]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.03, (p, r)
    return r, tax


def derived(r):
    """gen_mpc.py's growth rates; none of Speedway's gallons once a release prints none."""
    if r["gallons"] is not None:
        return G["derived"](r)
    return {**G["derived"]({**r, "gallons": 1.0, "gallons_prior": 1.0}), "gallons_pct": None}


def adjusted(p, k):
    """The company's adjusted diluted EPS from the release's reconciliation (k: 0 the quarter's, 2 and 3 a Q4 release's full years)."""
    return take(p, at(p, r"Adjusted diluted (earnings|income|loss|income \(loss\)|earnings \(loss\)) per share(\([a-z]\))? \|", 0), k + 1)[k]


prints, recasts, seen, year = [], [], {f"Q{p['q']} {p['fy']}": p["raw"] for p in base["prints"]}, {}
for q, fy, qn, acc in RELS:
    p, sid = P[acc], SID[acc]
    ls = lines(p)
    s = at(p, r"\(In millions, except per.share data\)", 0)
    assert [c.strip()[:4] for c in ls[s].split("|")[1:3]] == [str(fy), str(fy - 1)], (q, ls[s])
    r, _ = release(p)
    if qn == 4:
        year[fy] = release(p, 2)
    old = seen[f"Q{qn} {fy - 1}"]
    for a_, b_ in (("ns_m", "ns_prior_m"), ("pti_m", "pti_prior_m"), ("thru", "thru_prior"), ("gallons", "gallons_prior"), ("pipe", "pipe_prior"),
                   ("eps_q", "eps_q_prior")):
        if r[b_] is not None and old[a_] != r[b_]:
            recasts.append(f"{q}: year-ago {a_} {old[a_]:g} -> {r[b_]:g}")
    seen[f"Q{qn} {fy}"] = r
    with_adj = (fy, qn) >= (2019, 2)
    assert with_adj or not re.search(r"adjusted (net income|earnings|diluted).{0,40}per|earnings adjusted for special items (were|of)", " ".join(ls), re.I), q
    guide = {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}
    if q in WORDS:
        guide["shown_only"] = rq(q, WORDS[q])
    x = {"quarter": q, "fy": fy, "q": qn, "published": DAY[acc], "source": sid, "release": DAY[acc], "release_time": SOURCES[sid]["filed"],
         "raw": r, "eps_adjusted": adjusted(p, 0) if with_adj else None, **derived(r),
         "shares_note": "the quarter's average diluted shares, as the release prints them",
         "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (the release date was not yet public)", "guide": guide, "midstream": True}
    if not with_adj:
        x["items_note"] = ("the release publishes no adjusted EPS" +
                           (f"; it says: '{rq(q, ITEMS[q])}'" if q in ITEMS else " and names no item in the quarter's earnings per share"))
    if q in NOTES:
        x["production_note"] = NOTES[q]
    prints.append(x)
# the Q2 2017 10-Q's larger litigation charge (the 2014-2017 notes) and the 8-K of 2020-11-06 (adds_nothing): no other EPS is restated
assert [x for x in recasts if "eps_q" in x] == ["Q2 2018: year-ago eps_q 1 -> 0.93", "Q3 2021: year-ago eps_q -1.57 -> -1.36"], recasts

# ── the full years in the Q4 releases ────────────────────────────────────────
last = base["history_vintages"][-1]
TESTS = dict(last["one_off_tests"])
p417, p418, p419, p420 = (P[R[f"Q4 {y}"]] for y in (2017, 2018, 2019, 2020))
item = lambda p, rx, k=2: take(p, at(p, rx, 0), 4)[k]
pen17, lit17, imp17 = (item(p417, x) for x in (r"Pension settlement expenses \|", r"Litigation \|", r"Impairments \|"))
assert pen17 < 0 and lit17 < 0 and imp17 > 0
TAX17 = 1500.0       # "a tax benefit of approximately $1.5 billion" (ITEMS)
TESTS["2017"] = one_off("2017", year[2017][0]["ni_m"], -(pen17 + lit17), TAX17 + imp17, year[2017][0]["eps_q"], SID[R["Q4 2017"]],
                        "the tax law's benefit of approximately $1.5 billion and an impairment line of the opposite sign, less pension settlement and "
                        "litigation expenses (before tax)")
Q18 = rq("Q4 2018", "Full-year earnings also included costs of $789 million, or $1.50 per diluted share, primarily due to purchase accounting related "
                    "inventory effects and expenses associated with the Andeavor combination.")
TESTS["2018"] = one_off("2018", year[2018][0]["ni_m"], 789.0, 0, year[2018][0]["eps_q"], SID[R["Q4 2018"]],
                        "the release's costs of $789 million: purchase accounting inventory effects, Andeavor transaction costs")
an = lambda k: item(p419, r"Adjusted net income attributable to MPC \|", k)
a19, a18 = adjusted(p419, 2), adjusted(p419, 3)
assert an(3) - year[2018][0]["ni_m"] == 789.0 and year[2019][0]["eps_q_prior"] == year[2018][0]["eps_q"]
TESTS["2019"] = one_off("2019", year[2019][0]["ni_m"], an(2) - year[2019][0]["ni_m"], 0, year[2019][0]["eps_q"], SID[R["Q4 2019"]],
                        "the release's adjustments after tax and minority interests, mostly an MPLX goodwill impairment")
a20 = adjusted(p420, 2)
an20 = item(p420, r"Adjusted net income \(loss\) attributable to MPC \|", 2)
assert adjusted(p420, 3) == a19 and a20 < 0 and all(TESTS[y]["kept"] for y in ("2017", "2018", "2019"))
TESTS["2020"] = {"fy": 2020, "net_income_m": year[2020][0]["ni_m"], "adjusted_net_income_m": an20, "items_m": "the release's reconciliation: impairments, "
                 "restructuring, a LIFO liquidation charge, transaction costs, less litigation and asset sale gains", "eps_gaap": year[2020][0]["eps_q"],
                 "eps_adjusted": a20, "core_m": an20, "distorted": True, "kept": False, "source": SID[R["Q4 2020"]]}
loss = lambda e: f"$({-e:.2f})"
X20 = (f"a loss on the company's own figure too, {loss(a20)} a share excluding the items its release lists ({SID[R['Q4 2020']]}; GAAP {{}}), so it has "
       "no P/E (method r2)")
GN = {2017: (f"GAAP diluted EPS, ${year[2017][0]['eps_q']:.2f}: the release publishes no full-year figure without special items (a tax benefit of "
             "approximately $1.5 billion from the tax law of December 2017, $2.93 a share by the release, stays in)"),
      2018: (f"GAAP diluted EPS, ${year[2018][0]['eps_q']:.2f}: the release publishes no full-year figure without special items (costs of $789 million, "
             "$1.50 a share by the release, mostly from the Andeavor purchase, stay in)"),
      2019: (f"the company's full-year adjusted EPS, ${a19:.2f} for 2019 (GAAP ${year[2019][0]['eps_q']:.2f}) and ${a18:.2f} for 2018 (GAAP "
             f"${year[2019][0]['eps_q_prior']:.2f}), the first for whole years since 2013; the release's table names the items it removes (impairments, "
             "purchase accounting inventory effects, transaction costs, restructuring gains, a debt extinguishment, a tax credit of prior periods)"),
      2020: f"FY20 is reported and left out of the EPS history: {X20.format(loss(year[2020][0]['eps_q']))}"}
SHN = lambda fy: (f"2011 is the first year with share counts of the company's own (its first half still assumed); 2011 to {fy} give the net share change"
                  + (", the shares issued for Andeavor on 2018-10-01 in it" if fy >= 2018 else ""))
for x in prints:
    if x["q"] != 4:
        continue
    fy = x["fy"]
    y, tax = year[fy]
    eps = {2019: a19}.get(fy, y["eps_q"])
    x["fy_actual"] = G["actual"](fy, y, eps, tax[0], TESTS[str(fy)], {"2018": a18} if fy == 2019 else {}, GN[fy])
    if fy == 2020:
        x["fy_actual"].update(eps=None, excluded=True, excluded_note=X20.format(loss(y["eps_q"])),
                              restates_revenue_usd_b={"2019": round(y["ns_prior_m"] / 1000, 4)})

# ── the 10-Ks ────────────────────────────────────────────────────────────────
REVN = G["REVN"].replace("consumer excise taxes in", "consumer excise taxes included to 2017 and mostly left out from 2018")
REV17 = G["REVN"]
Q_DIFF = {2017: E["Q_DIFF"][2016],
          2018: "Price differentials between sweet and sour crude oils, ANS, WTI and LLS crude oils and other market structure differentials also affect "
                "our operating results."}
Q_DIFF[2019] = Q_DIFF[2020] = Q_DIFF[2018].replace("structure differentials", "structure impacts")
Q_FUEL = {2017: "Increases in fuel mileage standards and requirements for zero emission vehicles may reduce demand for refined product."}
Q_FUEL[2018] = Q_FUEL[2017]
Q_FUEL[2019] = Q_FUEL[2020] = ("We may experience a decrease in demand for refined products due to an increase in combined fleet mileage or due to refined "
                               "products being replaced by renewable fuels.")
Q_GHG = {2017: "Because the issue of climate change continues to receive scientific and political attention, there is the potential for further legislation "
               "or regulation that could result in increased operating costs and reduced consumer demand for the traditional transportation fuels we "
               "produce, transport, store and sell.",
         2018: "These include actions to develop international, federal, regional or statewide programs, which could require reductions in our greenhouse "
               "gas or other emissions, establish a carbon tax and decrease the demand for our refined products."}
Q_GHG[2019] = Q_GHG[2018]
Q_GHG[2020] = Q_GHG[2018].replace("for our refined", "for refined")
Q_EV = "Demand for our refined products also may decrease as a result of low carbon fuel standard programs or electric vehicle mandates."
Q_REF = {2017: "refines crude oil and other feedstocks at our six refineries in the Gulf Coast and Midwest regions of the United States",
         2018: "refines crude oil and other feedstocks at our 16 refineries in the West Coast, Gulf Coast and Mid-Continent regions of the United States",
         2019: "refines crude oil and other feedstocks at our 16 refineries in the Gulf Coast, Mid-Continent and West Coast regions of the United States",
         2020: "refines crude oil and other feedstocks at our refineries in the Gulf Coast, Mid-Continent and West Coast regions of the United States"}
Q_RET = {2017: E["Q_RET"], 2018: E["Q_RET"],
         2019: "Non-traditional transportation fuel retailers, such as supermarkets, club stores and mass merchants, have affected the convenience store "
               "industry",
         2020: "Non-traditional transportation fuel retailers, such as supermarkets, club stores and mass merchants, may be better able to withstand "
               "volatile market conditions"}
CLOUD = E["SCOPE_CLOUD"] + "uses the word only of the applications its own systems run on"
ECOM = {fy: E["ECOM"] for fy in (2017, 2018, 2019)}
ECOM[2020] = E["ECOM"].replace("Speedway's stores are physical retail, but", "Speedway's stores, agreed to be sold, are physical retail, but")
assert ECOM[2020] != E["ECOM"]
CRYPTO = ("out of scope: its scope names payments networks, banks, exchanges and remittance, and the {} contains no word 'cryptocurrency', 'digital currency' "
          "or 'blockchain'")
SEG = {2017: ["Refining & Marketing", "Speedway", "Midstream"], 2018: ["Refining & Marketing", "Retail", "Midstream"],
       2019: ["Refining & Marketing", "Retail", "Midstream"], 2020: ["Refining & Marketing", "Midstream"]}
vint, theme_reads = [], []
norm, normp = dict(last["eps_normalized"]), dict(last["eps_published"])
gaap, gaapp = dict(last["eps_gaap"]), dict(last["gaap_published"])
rev, shares, sharesp = dict(last["revenue_usd_b"]), dict(last["diluted_shares_m"]), dict(last["shares_published"])
k_of = {"2008": "FY2012 10-K", "2009": "FY2013 10-K"}
assert all(f"{y} ({d})" in last["normalization"] for y, d in k_of.items())
nis = {}
CARRY = {"MPC7": 2011, "MPC14": 2012, "MPC19": 2013, "MPC15": 2008, "MPC20": 2009}    # an older source and the latest year it still supplies
for fy, acc in KS.items():
    p, sid, day, doc, rsid = P[acc], SID[acc], DAY[acc], f"FY{fy} 10-K", SID[R[f"Q4 {fy}"]]
    ls, ys = lines(p), yrs(fy, fy - 4)
    i0 = at(p, r"(Item 6\. Selected Financial Data|ITEM 6\. SELECTED FINANCIAL DATA)$", -1)
    assert [c.strip()[:4] for c in ls[at(p, r"\(In millions, except per share data\) \|", 0, i0)].split("|")[1:]] == list(ys), fy
    k_rev = ser(take(p, at(p, r"(Revenues|Sales and other operating revenue(\([a-z]\))+) \|", 0, i0), 5), ys)
    y, tax = year[fy]
    # the income statement, its three years; the revenue line leaves the related parties' apart to FY2018
    st = next(i for i, x in enumerate(ls) if i > i0 and re.match(SALES, x) and re.match(r"(Sales to related parties|Income \(loss\) from equity method|"
              r"Income from equity method)", ls[i + 1]) and len(cells(x)) == 3)
    y3 = ys[:3]
    k_pti = take(p, at(p, r"Income (\(loss\) from continuing operations )?before income taxes \|", 0, st), 3)
    k_tax = take(p, at(p, r"(Provision|\(Benefit\) provision|Provision \(benefit\)) for income taxes( on continuing operations)? \|", 0, st), 3)
    k_ni3 = ser(take(p, at(p, NI, 0, st), 3), y3)
    dil = at(p, r"Diluted:", 0, st)
    k_eps3 = ser(take(p, at(p, SHARE, 0, dil), 3), y3)
    k_sh = ser(take(p, at(p, r"Weighted average shares outstanding \|", 0, dil), 3), y3)
    if fy <= 2019:
        k_ni = ser(take(p, at(p, r"Net income attributable to MPC \|", 0, i0), 5), ys)
        k_eps = ser(take(p, at(p, r"Diluted \|", 0, i0), 5), ys)
        assert all(k_ni[z] == k_ni3[z] and k_eps[z] == k_eps3[z] for z in y3), fy
        assert (k_pti[0], k_tax[0], k_ni[ys[0]], k_eps[ys[0]]) == (y["pti_m"], tax[0], y["ni_m"], y["eps_q"]), (fy, "the 10-K repeats its Q4 release")
        assert all(round(k_rev[z] / 1000, 4) == rev[z] for z in ys[1:]), fy
    else:               # the selected data prints continuing operations only; the statement's net income and EPS hold both
        k_ni, k_eps = k_ni3, k_eps3
        assert k_pti[0] == y["pti_m"] and [tax[0] - k_tax[0], k_ni["2020"] - y["ni_m"]] == [93.0, 93.0]      # the 8-K of 2021-02-26: $93 million less tax
        quote(p, "As a result of the agreement to sell Speedway, its results are reported separately as discontinued operations for all periods presented.")
        assert round(k_rev["2019"] / 1000, 4) == round(y["ns_prior_m"] / 1000, 4) != rev["2019"]
    # the FY2019 10-K prints $67 million less revenue and selling expense than its release, the same income
    assert y["ns_m"] - k_rev[ys[0]] == (67 if fy == 2019 else 0) and k_sh[ys[0]] == y["dil_sh_m"], fy
    assert all(gaap[z] == k_eps[z] for z in k_eps if z != ys[0]) and all(shares[z] == k_sh[z] for z in y3[1:]), (fy, "an earlier year restated")
    nis.update(k_ni)
    rev.update({z: round(k_rev[z] / 1000, 4) for z in ys})
    gaap.update(k_eps)
    gaapp.update({z: day for z in k_eps})
    shares.update(k_sh)
    sharesp.update({z: day for z in y3})
    for z in (str(w) for w in range(2014, min(fy, 2018) + 1)):          # GAAP years: each from the latest 10-K that reports it
        norm[z], normp[z] = gaap[z], gaapp[z]
    if fy >= 2019:      # 2018 and 2019 on the company's figure, from the Q4 2019 release
        norm.update({"2018": a18, "2019": a19})
        normp.update({"2018": DAY[R["Q4 2019"]], "2019": DAY[R["Q4 2019"]]})
    yy = [str(z) for z in range(fy - 9, fy + 1)]
    kept = [z for z in yy if z != "2020"]
    # the segment note: revenues from customers by segment, this year's and last year's blocks
    hd = "(In millions) | " + " | ".join(SEG[fy]) + " | Total"
    blocks = [i for i, x in enumerate(ls) if x == hd and "Revenues" in ls[i + 2]][:2]
    assert [ls[i + 1] for i in blocks] == [f"Year Ended December 31, {z}" for z in (fy, fy - 1)], (fy, blocks)
    n_ = len(SEG[fy])

    def seg_rev(i):
        t = take(p, at(p, r"Third party(\(a\))? \|", 0, i), n_ + 1)
        r_ = take(p, at(p, r"Related party \|", 0, i), n_ + 1) if fy <= 2018 else [0.0] * (n_ + 1)
        v_ = [a + b for a, b in zip(t, r_)]
        assert sum(v_[:-1]) == v_[-1], (fy, v_)
        return v_

    a_, b_ = (seg_rev(i) for i in blocks)
    assert a_[-1] == k_rev[ys[0]] and b_[-1] == k_rev[ys[1]], (fy, a_, b_)
    groups = [[s_, a_[k], pct(b_[k], a_[k])] for k, s_ in enumerate(SEG[fy])]
    cx = next(i for i, x in enumerate(ls) if re.match(r"Additions to property, plant and equipment \| \(", x))
    ocf_i = max(i for i, x in enumerate(ls[:cx]) if re.match(r"Net cash provided by operating activities \|" if fy <= 2019 else
                                                             r"Cash provided by operating activities - continuing operations \|", x))
    ocf, capex = take(p, ocf_i, 3)[0], take(p, cx, 3)[0]
    alltext = " ".join(ls)
    assert not re.search(r"\bstreaming\b|e-commerce|electronic commerce|online retail|cryptocurrenc|digital currenc|bitcoin|blockchain", alltext, re.I), fy
    assert len(re.findall(r"\bcloud\b", alltext, re.I)) == len(re.findall(r"cloud applications|cloud-based or hosted", alltext, re.I)) > 0, fy
    adj_ys = [z for z in ("2010", "2011", "2012", "2013") if z in yy]
    orig = {"2010": 1.74, "2011": 6.67, "2012": 9.89, "2013": 6.64}         # GAAP as printed beside the adjusted figures
    assert all(f"{z} (${norm[z]:.2f}; GAAP ${orig[z]:.2f})" in last["normalization"] for z in adj_ys)
    nz = ("diluted EPS: the company's adjusted figures for " + ", ".join(f"{z} (${norm[z]:.2f}; GAAP ${orig[z]:.2f})" for z in adj_ys) +
          ", which leave out named special items (the Q4 releases), all as printed before the two-for-one split of June 2015")
    if fy >= 2019:
        nz += (f"; its adjusted figures for 2018 (${a18:.2f}; GAAP ${gaap['2018']:.2f}) and 2019 (${a19:.2f}; GAAP ${gaap['2019']:.2f}), from the Q4 2019 "
               "release")
    older = [z for z in yy if int(z) < 2010]
    if older:
        nz += "; GAAP for " + "; ".join(f"{z} ({k_of[z]})" for z in older) + " on the shares of the spin-off date"
    gl = [z for z in yy if 2014 <= int(z) <= min(fy, 2018 if fy < 2019 else 2017)]
    nz += "; GAAP for " + ", ".join(f"{z} (${norm[z]:.2f})" for z in gl) + f": no filing up to the {doc} publishes {gl[0]} to {gl[-1]} without its special items"
    nz += "; 2017's holds a tax benefit of approximately $1.5 billion, $2.93 a share by the 10-K"
    quote(p, "Earnings for 2017 include a tax benefit of approximately $1.5 billion")
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100}",
         "also_sources": list(dict.fromkeys([rsid] + ([SID[R["Q4 2019"]]] if fy >= 2019 else []) + [k for k, z in CARRY.items() if z >= fy - 9] +
                                            [s_ for s_, z in (("MPC27", 2014), ("MPC34", 2015), ("MPC38", 2016)) if z >= fy - 9] +
                                            [SID[KS[z]] for z in KS if z < fy])),
         "periods": {z: {**per(z, k_rev[z], k_ni[z], k_eps[z]), "issuer": "Marathon Petroleum"} for z in sorted(k_eps)},
         "eps_normalized": {z: norm[z] for z in kept}, "eps_published": {z: normp[z] for z in kept},
         "eps_gaap": {z: gaap[z] for z in yy}, "gaap_published": {z: gaapp[z] for z in yy},
         "eps_excluded": {"2020": X20.format(loss(gaap["2020"]))} if fy == 2020 else {},
         "one_off_tests": {z: TESTS[z] for z in yy}, "normalization": nz,
         "revenue_usd_b": {z: rev[z] for z in yy}, "diluted_shares_m": dict(sorted(shares.items())), "shares_published": dict(sorted(sharesp.items())),
         "revenue_note": (f"{REV17 if fy == 2017 else REVN}: each year from the latest filing that reports it, the {doc}'s selected data ({ys[-1]}-{ys[0]}) first"
                          + ("; from 2016 without Speedway, reported as discontinued" if fy == 2020 else "")),
         "shares_note": SHN(fy),
         "prev_fy_pretax_margin": round(k_pti[0] / k_rev[ys[0]] * 100, 2), "check_year": fy, "tax_rate": round(k_tax[0] / k_pti[0], 4),
         "prev_fy_sales_growth": pct(k_rev[ys[1]], k_rev[ys[0]]), "fcf_b": round((ocf + capex) / 1000, 3),
         "fcf_label": f"FY{fy % 100}" + (" (continuing operations)" if fy == 2020 else ""),
         "groups": groups, "groups_basis": f"{fy} revenues from customers by segment (the {doc}'s segment note)",
         "words_from": f"{doc} ({sid})",
         "why_quotes": [quote(p, G["Q_CYC"]), quote(p, G["Q_COMP"] + "the marketing of refined products."), quote(p, Q_DIFF[fy])],
         "energy_quote": quote(p, Q_FUEL[fy])}
    vint.append(v)
    R_ = lambda th, txt, **kw: theme_reads.append({"theme": th, "published": day, "source": sid, **kw, "reading": txt})
    R_("CLOUD", CLOUD.format(doc))
    R_("ECOMMERCE", ECOM[fy].format(doc, quote(p, Q_RET[fy])))
    R_("STREAMING", E["STREAM"].format(doc))
    if fy >= 2018:      # the 10-Ks that the dates from the theme's live date (2020-01-01) read
        R_("EV", f"in scope, on the watch list: its scope names fuel retail, and the {doc}'s own words tie electric vehicle mandates to demand", doc=doc,
           ev_quote=quote(p, Q_EV))
    if fy >= 2019:      # live from 2020-10-21
        R_("CRYPTO", CRYPTO.format(doc))
    R_("ENERGY_TRANSITION", f"in scope, on the watch list: its scope names refining, and the {doc}'s own words tie greenhouse gas rules to demand", doc=doc,
       refining_quote=quote(p, Q_REF[fy]), transition_quote=quote(p, Q_GHG[fy]))
quote(P[KS[2020]], "We have agreed to sell Speedway to 7-Eleven.")
for x in prints:
    if "fy_actual" in x:
        fy = x["fy"]
        x["fy_actual"]["revenue_note"] = (f"{REV17 if fy == 2017 else REVN}: {fy} from the Q4 {fy} release, the years before from the filings the last 10-K's vintage names"
                                          + ("; 2019 and 2020 without Speedway, reported as discontinued" if fy == 2020 else ""))
        x["fy_actual"]["shares_note"] = SHN(fy)

# ── dividends, repurchase programs, deals ────────────────────────────────────
D = lambda q, quarterly, note, s: {"published": DAY[R[q]], "source": SID[R[q]], "quarterly": quarterly, "annual": round(quarterly * 4, 2),
                                   "note": note, "quote": rq(q, s)}
dividends = [D("Q4 2017", 0.46, "up 15 percent", "Increased quarterly dividend by 15 percent, to $0.46 per share"),
             D("Q4 2018", 0.53, "up 15 percent", "Announced 15% increase in quarterly dividend to $0.53 per share"),
             D("Q4 2019", 0.58, "up 9.4 percent", "the company announced a 9.4% increase in its quarterly dividend to $0.58 per share")]
programs = [
    {"published": DAY[AND1], "source": SID[AND1], "text": "another $5 billion of repurchases authorized",
     "quote": quote(P[AND1], "MPC’s board approved an incremental $5 billion of repurchase authorization")},
    {"published": DAY[R["Q1 2020"]], "source": SID[R["Q1 2020"]], "text": "share repurchases temporarily suspended",
     "quote": rq("Q1 2020", "Share repurchases have temporarily been suspended.")},
    {"published": DAY[SPW2], "source": SID[SPW2], "text": "another $7.1 billion of repurchases authorized ($10 billion with the $2.9 billion left before it)",
     "quote": quote(P[SPW2], "Together with the remaining previous authorization of $2.9 billion, MPC has the authority to repurchase up to a total of $10 "
                             "billion of its common stock.")}]
quote(P[SPW2], "the company’s board of directors approved an additional $7.1 billion share repurchase authorization.")
AN, SEP, SALE = "Andeavor merger", "Speedway separation", "Speedway sale"
B_ = lambda acc, deal, status, s, **kw: {"published": DAY[acc], "source": SID[acc], "deal": deal, "status": status, **kw, "quote": quote(P[acc], s)}
deals = [B_(AND1, AN, "agreed", "they have entered into a definitive merger agreement under which MPC will acquire all of ANDV’s outstanding shares, "
                                "representing a total equity value of $23.3 billion and total enterprise value of $35.6 billion"),
         B_(AND2, AN, "closed", "MPC will pay approximately $3.5 billion in cash and issue 240 million shares of MPC common stock to former holders of "
                                "Andeavor in connection with the Merger."),
         B_(R["Q3 2019"], SEP, "planned", "our intent to separate Speedway into an independent company"),
         B_(SPW1, SALE, "agreed", "Sellers have agreed to transfer the assets and liabilities constituting the Company’s convenience store business, "
                                  "including the sale of retail transportation fuel and convenience store offerings (the “Business”) to Purchaser for a "
                                  "purchase price of $21 billion", replaces=SEP),
         B_(SPW2, SALE, "closed", "today announced the close of the $21 billion sale of Speedway to 7-Eleven, Inc.")]

# ── read, and adding nothing ─────────────────────────────────────────────────
x1 = path("0001510295-20-000107", "8-K__*.rows.txt")
quote(x1, "These revisions had no effect on segment operating results, income from discontinued operations, adjusted earnings or cash flows as previously "
          "reported by the Company.")
x2 = path("0001510295-21-000026", "8-K__*.rows.txt")
quote(x2, "These revisions had no effect on segment operating results, income from discontinued operations, cash flows or adjusted earnings as previously "
          "reported by the Company.")
s4 = path("0001193125-18-175608", "S-4__*.rows.txt")
quote(s4, "Neither MPC nor Andeavor, as a matter of course, makes public long-term projections as to future revenues, earnings or other results")
adds = [
    "S-4 2018-05-25 and its amendments (0001193125-18-175608): management forecasts given to the bankers for their opinions, which the filing says the company "
    "does not make public as a matter of course: not a guide",
    "8-K 2020-04-22 (0001510295-20-000042): estimated ranges for the finished first quarter of 2020, before impairments and inventory charges: a statement "
    "about one quarter, replaced by its release on 2020-05-05",
    "8-K 2020-11-06 (0001510295-20-000107): the third quarter of 2020 with $132 million more tax benefit, $(1.36) a share instead of $(1.57); no pre-tax, "
    "adjusted or operating figure moves, and the print keeps its own release's figures",
    "8-K 2021-02-26 (0001510295-21-000026): the fourth quarter of 2020 with $93 million more tax benefit; the FY2020 10-K of the same day carries it",
    "8-K 2021-01-25 (0001510295-21-000014): Speedway's own combined statements, no figure of the group",
    "8-K 2019-03-18: a corrected table of crude oil sources, no other figure",
    "the outlook tables of the releases from Q2 2019 on: the next quarter's throughputs, unit costs, turnaround and corporate costs, fuel volumes and store "
    "sales, no revenue, EPS or margin of the group; the capital plans in tables",
    "slides and investor packets (8-Ks 2018-01-08, 2018-04-02, 2018-05-15, 2018-06-06, 2018-09-05, 2018-11-01, 2018-12-04, 2019-01-07, 2019-04-01, "
    "2019-05-09, 2019-05-10, 2019-09-03): synergies, EBITDA and capital spending; the 2018-04-02 one shows a dropdown's effect on one quarter",
    "steps inside the group: the dropdown of 2018-02-01, MPLX's merger with Andeavor Logistics (8-Ks 2019-05-08 and 2019-08-01), the midstream review and "
    "its end (8-K 2020-03-18)",
    "steps of deals whose text stands: the Andeavor votes, antitrust and litigation notices (8-Ks 2018-07-03, 2018-07-25, 2018-09-14, 2018-09-18, 2018-09-24), "
    "Speedway's draft Form 10 and later target date (8-K 2020-06-15) and the regulators' timing (8-K 2021-03-23)",
    "8-K 2020-09-30: severance charges expected for one quarter, inside its release's adjustments",
    "8-Ks on votes, directors, officers, by-laws, plans, notes and credit facilities (2018-01-04, 2018-02-01, 2018-02-02, 2018-05-01, 2018-08-10, 2018-08-31, "
    "2018-10-05, 2018-11-14, 2019-01-30, 2019-04-26, 2019-06-25, 2019-07-25, 2019-09-27, 2019-11-01, 2019-12-16, 2020-04-27, 2020-05-04, 2020-09-28, "
    "2020-11-13, 2020-11-18, 2021-01-13, 2021-05-04, 2021-05-20, 2021-06-23, 2021-08-02, 2021-08-04)",
    "the 10-Qs of 2018-2021: filed on or after their releases' days; read for guides, dividends and repurchases"]

# ── the sheet: the 2011-2017 facts, then the new ones ────────────────────────
sheet = copy.deepcopy(base)
sheet["_doc"] = base["_doc"].replace("and gen_mpc_1417.py (2014-2017)", "gen_mpc_1417.py (2014-2017) and gen_mpc_1821.py (2018-2021)").replace(
    "gen_mpc.py (2011-2013) gen", "gen_mpc.py (2011-2013), gen")
assert sheet["_doc"] != base["_doc"]
sheet["sources"] = SOURCES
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
out = A.out or os.path.join(REPO, "retro", "facts", "MPC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_mpc_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print("year-ago quarters a release shows differently from their first print:\n  " + "\n  ".join(recasts))
print(f"{out}: {len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints; {ck}: "
      f"{sum(len(set(v)) for v in CHECK.values())} strings")
