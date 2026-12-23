#!/usr/bin/env python3
"""Extend retro/facts/MPC.json (Marathon Petroleum Corporation) to 2022-2026: the Q4 2021 to Q3 2026 earnings releases, the FY2021 to FY2025
10-Ks, the gain on Speedway outside 2021's adjusted figure, the renewable diesel segment, the dividends, repurchase programs and deals.

It first runs gen_mpc_1821.py (unchanged; that runs the two before it) on the same folder, checks that sheet against the committed 2011-2021
one by its hash, and only appends to it: every earlier fact stays as it was. The discipline is the same: each figure from its own labelled
row, each quoted sentence asserted present in its own filing, every derived figure computed here, and a verbatim checklist. Method and
calls: retro/README.md, "MPC 2022-2026". Run:

    python3 retro/tools/edgar.py index 1510295 <dir>
    python3 retro/tools/edgar.py fetch 1510295 <dir> --from 2011-01-01 --to 2026-12-31 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-4 S-4/A 424B3 S-3ASR
    python3 -I retro/generators/mpc/gen_mpc_2226.py --filings <dir> [--out retro/facts/MPC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mpc_2226.json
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
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_mpc_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
BASE_SHA = "fd67e6c538966b51b9038b0670c0a950d062ce62b8b4f564dfedaefd38ab1c16"   # the 2011-2021 sheet as committed

with tempfile.TemporaryDirectory() as tmp:      # the 2018-2021 generator, run as it is; the helpers (gen_mpc.py's, in G) are reused below
    base_out = os.path.join(tmp, "base.json")
    argv, sys.argv = sys.argv, ["gen_mpc_1821.py", "--filings", SP, "--out", base_out, "--checklist", os.path.join(tmp, "ck.json")]
    X = {"__name__": "gen_mpc_1821", "__file__": os.path.join(HERE, "gen_mpc_1821.py"), "__doc__": ""}
    with open(X["__file__"], encoding="utf-8") as fh:
        exec(compile(fh.read(), X["__file__"], "exec"), X)
    sys.argv = argv
    with open(base_out, "rb") as fh:
        raw = fh.read()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2011-2021 facts differ from the committed sheet"
base = json.loads(raw)
E, G = X["E"], X["G"]
G["CUT"] = "2026-12-31"
G["CHECK"].clear()
path, lines, quote, at, take, cells, pct, ser, yrs, one_off, per, published, CHECK = (
    G[k] for k in ("path", "lines", "quote", "at", "take", "cells", "pct", "ser", "yrs", "one_off", "per", "published", "CHECK"))
SALES, NI, SHARE, derived, adjusted, loss = (X[k] for k in ("SALES", "NI", "SHARE", "derived", "adjusted", "loss"))

# ── the filings, in date order (the source ids follow the dates of publication) ──
ACC = lambda s: "0001510295-" + s
RELS = [(f"Q{(n + 3) % 4 + 1} {2021 + (n + 3) // 4}", 2021 + (n + 3) // 4, (n + 3) % 4 + 1, ACC(s)) for n, s in enumerate((
    "22-000006", "22-000037", "22-000061", "22-000075", "23-000005", "23-000045", "23-000067", "23-000076", "24-000005", "24-000045",
    "24-000065", "24-000078", "25-000005", "25-000038", "25-000052", "25-000059", "26-000003", "26-000039", "26-000060", "26-000069"))]
assert (RELS[0][0], RELS[-1][0]) == ("Q4 2021", "Q3 2026")
R = {q: acc for q, _, _, acc in RELS}
KS = {2021: ACC("22-000011"), 2022: ACC("23-000012"), 2023: ACC("24-000015"), 2024: ACC("25-000012"), 2025: ACC("26-000009")}
QS = {"Q3 2025": ACC("25-000064"), "Q3 2026": ACC("26-000071")}     # they print the dividend the release gives as a percentage only
todo = ([(acc, "EX-99.1__*", f"Marathon Petroleum {q} earnings release (8-K, exhibit 99.1)") for q, _, _, acc in RELS]
        + [(acc, "10-K__*", f"Marathon Petroleum FY{fy} 10-K") for fy, acc in KS.items()]
        + [(acc, "10-Q__*", f"Marathon Petroleum 10-Q for {q}") for q, acc in QS.items()])
SOURCES = dict(base["sources"])
SID, P, DAY = {}, {}, {}
for acc, pattern, title in sorted(todo, key=lambda x: published(x[0])[0]):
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
    "Q4 2021": "MPC’s capital spending outlook for 2022 is $1.7 billion.",
    "Q4 2022": "MPC’s standalone capital spending outlook for 2023 is $1.3 billion.",
    "Q4 2023": "MPC’s standalone (excluding MPLX) capital spending outlook for 2024 is $1.25 billion.",
    "Q4 2024": "MPC’s standalone (excluding MPLX) capital spending outlook for 2025 is $1.25 billion.",
    "Q4 2025": "MPC’s 2026 standalone (excluding MPLX) capital spending outlook: $1.5 billion."}
GONE = "the release reports no Speedway fuel volumes, the business having been sold on 2021-05-14"
DISC = "revenues and pre-tax income are those of continuing operations in both quarters, without Speedway; " + GONE
RDN = ("throughputs leave out the renewable diesel plants, a segment of its own from the Q4 2024 release, in both quarters; ")
NOTES = {q: (DISC if q in ("Q4 2021", "Q1 2022", "Q2 2022") else RDN + GONE if q in ("Q4 2024", "Q1 2025", "Q2 2025", "Q3 2025") else GONE)
         for q in R}
for q in ("Q4 2021", "Q1 2022", "Q2 2022"):
    rq(q, "Historic results are reported as discontinued operations.")
rq("Q4 2024", "In the fourth quarter of 2024, MPC established a Renewable Diesel segment, which includes renewable diesel activities and assets "
              "historically reported in the Refining & Marketing segment.")
rq("Q4 2024", "All prior periods have been recast for comparability.")


def release(p, off=0):
    """A quarter (off=0) or, in a Q4 release, the full year (off=2), with the year before it, from the release's statement and statistics."""
    g = lambda i: take(p, i, off + 2)[off:off + 2]
    s = at(p, SALES, 0)
    assert re.match(r"Income( \(loss\))? from equity method investments(\([a-z]\))? \|", lines(p)[s + 1]), p     # no line of related sales
    ns = g(s)
    pti = g(at(p, r"(Income|Loss|Income \(loss\)) (from continuing operations )?before income taxes \|", 0, s))
    tax = g(at(p, r"(Provision|\(Benefit\) provision|Provision \(benefit\)|Benefit) for income taxes( on continuing operations)? \|", 0, s))
    ni = g(at(p, NI, 0, s))
    d = at(p, r"Diluted:", 0, s)
    eps, sh = g(at(p, SHARE, 0, d)), g(at(p, r"Weighted average shares outstanding \(in millions\) \|", 0, d))
    thru = g(at(p, r"Net refinery throughputs? \|", 0, s))                   # the system's own table comes first, the regions' after it
    assert not [x for x in lines(p) if re.match(r"(Gasoline and distillate|Speedway fuel) sales \(millions of gallons\)", x)], p
    pipe = g(at(p, r"Pipeline throughputs \(mbpd\)\([a-z]\) \|", 0, s))
    r = {"ns_m": ns[0], "ns_prior_m": ns[1], "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": ni[0], "eps_q": eps[0], "eps_q_prior": eps[1],
         "dil_sh_m": sh[0], "thru": thru[0], "thru_prior": thru[1], "gallons": None, "gallons_prior": None, "pipe": pipe[0], "pipe_prior": pipe[1]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.06, (p, r)      # rounded shares, a little income of the participating securities
    return r, tax


NO_ADJ = {"Q1 2022", "Q1 2023", "Q1 2024", "Q1 2025"}     # the first quarters whose release gives the quarter no adjusted figure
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
    for a_, b_ in (("ns_m", "ns_prior_m"), ("pti_m", "pti_prior_m"), ("thru", "thru_prior"), ("pipe", "pipe_prior"), ("eps_q", "eps_q_prior")):
        if old[a_] != r[b_]:
            recasts.append(f"{q}: year-ago {a_} {old[a_]:g} -> {r[b_]:g}")
    seen[f"Q{qn} {fy}"] = r
    rows = [i for i, x in enumerate(ls) if re.match(r"Adjusted diluted (income|loss|income \(loss\)) per share(\([a-z]\))? \|", x)]
    assert (not rows or len(cells(ls[rows[0]])) == 1) == (q in NO_ADJ), (q, rows)
    guide = {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}
    if q in WORDS:
        guide["shown_only"] = rq(q, WORDS[q])
    x = {"quarter": q, "fy": fy, "q": qn, "published": DAY[acc], "source": sid, "release": DAY[acc], "release_time": SOURCES[sid]["filed"],
         "raw": r, "eps_adjusted": None if q in NO_ADJ else adjusted(p, 0), **derived(r),
         "shares_note": "the quarter's average diluted shares, as the release prints them",
         "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (the release date was not yet public)", "guide": guide, "midstream": True,
         "production_note": NOTES[q]}
    if q in NO_ADJ:
        x["items_note"] = ("the release publishes no adjusted EPS for the quarter and names no item in its earnings per share")
    prints.append(x)
# the $93 million more tax benefit of the 8-K of 2021-02-26 (adds_nothing); no other release restates a quarter's revenue, income or EPS
assert [x for x in recasts if not re.search(r"year-ago (thru|pipe) ", x)] == ["Q4 2021: year-ago eps_q 0.29 -> 0.44"], recasts

# ── the full years in the Q4 releases ────────────────────────────────────────
last = base["history_vintages"][-1]
TESTS = dict(last["one_off_tests"])
A_EPS, GN = {}, {}
ITEMS = {2021: "the gain on the Speedway sale, note redemption premiums, idling, pension settlement, storm and transaction costs",
         2022: "gains on asset sales and on Speedway, a LIFO inventory credit, a renewable volume obligation benefit",
         2023: "gains on asset sales, a LIFO inventory charge, the costs of an incident at the Garyville refinery",
         2024: "a gain on an asset sale, a LIFO inventory credit",
         2025: "gains on asset sales, legal settlements, a LIFO inventory credit, transaction costs, small refinery exemptions"}
for fy in KS:
    p = P[R[f"Q4 {fy}"]]
    y, tax = year[fy]
    aeps = adjusted(p, 2)
    i = at(p, r"Adjusted net income( \(loss\))? attributable to MPC \|", 0)
    an = take(p, i, 4)
    assert abs(an[2] / y["dil_sh_m"] - aeps) < 0.06 and aeps > 0, (fy, an, aeps)
    if fy > 2021:
        assert adjusted(p, 3) == A_EPS[fy - 1], (fy, "a later release restates the year before")
    else:
        assert adjusted(p, 3) == X["a20"] < 0                       # 2020 is still a loss on the company's own figure
    A_EPS[fy] = aeps
    diff = an[2] - y["ni_m"]
    t = one_off(str(fy), y["ni_m"], max(diff, 0), max(-diff, 0), y["eps_q"], SID[R[f"Q4 {fy}"]],
                f"the release's adjustments after tax and minority interests: {ITEMS[fy]}")
    if t["distorted"]:                                              # the GAAP figure fails; the company publishes the year without the items
        t.update(eps_adjusted=aeps, kept=True, kept_on="the company's own figure without the listed items (method r2)")
    TESTS[str(fy)] = t
    GN[fy] = (f"the company's full-year adjusted EPS, ${aeps:.2f} for {fy} (GAAP ${y['eps_q']:.2f}); the release's table names the items it removes "
              f"({ITEMS[fy]})")
assert [fy for fy in KS if TESTS[str(fy)]["distorted"]] == [2021]
for rx in (r"Gain on Speedway sale \|", r"Senior notes redemption make-whole premiums \|", r"Impairment and idling expenses \|", r"Pension settlement \|",
           r"Storm impacts \|", r"Transaction-related costs \|"):
    take(P[R["Q4 2021"]], at(P[R["Q4 2021"]], rx, 0), 4)
for fy, rxs in ((2022, ("Gain on sale of assets", "Gain on Speedway sale", "LIFO inventory", "Renewable volume obligation requirements")),
                (2023, ("Gain on sale of assets", "LIFO inventory", "Garyville incident response")), (2024, ("Gain on sale of assets", "LIFO inventory")),
                (2025, ("Gain on sale of assets", "Legal settlements", "LIFO inventory", "Transaction-related costs", "SRE"))):
    p = P[R[f"Q4 {fy}"]]
    i = at(p, r"Pre-tax adjustments:", 0)
    for rx in rxs:
        assert take(p, at(p, re.escape(rx) + r".*\|", 0, i), 4)[2] != 0, (fy, rx)
SHN = lambda fy: (f"share counts of the company's own, {fy - 9} to {fy}, give the net share change"
                  + ", the shares issued for Andeavor on 2018-10-01 in it")
for x in prints:
    if x["q"] == 4:
        fy = x["fy"]
        y, tax = year[fy]
        x["fy_actual"] = G["actual"](fy, y, A_EPS[fy], tax[0], TESTS[str(fy)], {}, GN[fy])

# ── the 10-Ks ────────────────────────────────────────────────────────────────
REVN = X["REVN"]
Q_DIFF = X["Q_DIFF"][2020].replace("LLS", "MEH")
Q_FUEL = X["Q_FUEL"][2020]
Q_GHG = {2021: X["Q_GHG"][2020]}
Q_GHG.update({fy: Q_GHG[2021].replace("greenhouse gas", "GHG") for fy in (2022, 2023, 2024, 2025)})
Q_REF = {fy: "refines crude oil and other feedstocks" + (", including renewable feedstocks," if fy <= 2023 else "") +
         " at our refineries in the Gulf Coast, Mid-Continent and West Coast regions of the United States" for fy in KS}
Q_RET = {fy: X["Q_RET"][2020] for fy in KS}
Q_RET[2025] = Q_RET[2025].replace("Non-traditional ", "")           # the FY2025 10-K breaks the page inside the sentence
CLOUD = {fy: E["SCOPE_CLOUD"] + ("contains no word 'cloud'" if fy <= 2022 else
                                 "uses the word only of the computing environments and services its own systems run on") for fy in KS}
ECOM = ("out of scope: its scope names physical retail, malls, grocery and distribution; the company has sold Speedway's stores, and the {} names "
        "'{}' and no e-commerce or online retailer among the competitors")
GENAI = "out of scope: its scope names software seats, IT services, business process, information, search, education and mobility products, and the {} "
AIW = {2021: "contains no words 'artificial intelligence'", 2022: "contains no words 'artificial intelligence'",
       2023: "uses the words 'artificial intelligence' of cyberattacks only",
       2024: "uses the words 'artificial intelligence' of cyberattacks and of the technologies in its own processes only"}
AIW[2025] = AIW[2024]
GLP1 = "out of scope: its scope names snacks, beverages and medical devices, and the {} contains no words 'GLP-1' or 'obesity'"
SEG = {fy: ["Refining & Marketing", "Midstream"] + (["Renewable Diesel"] if fy >= 2024 else []) for fy in KS}
vint, theme_reads = [], []
norm, normp = dict(last["eps_normalized"]), dict(last["eps_published"])
gaap, gaapp = dict(last["eps_gaap"]), dict(last["gaap_published"])
rev, shares, sharesp = dict(last["revenue_usd_b"]), dict(last["diluted_shares_m"]), dict(last["shares_published"])
X20 = last["eps_excluded"]["2020"]
OLD = X["SID"]                                                      # the 2018-2021 sources
CARRY = {"MPC14": 2012, "MPC19": 2013, "MPC27": 2014, "MPC34": 2015, "MPC38": 2016}   # an older source and the latest year it still supplies
for fy, acc in KS.items():
    p, sid, day, doc, rsid = P[acc], SID[acc], DAY[acc], f"FY{fy} 10-K", SID[R[f"Q4 {fy}"]]
    ls, ys = lines(p), yrs(fy, fy - 2)                             # no five-year table any more: the income statement's three years
    y, tax = year[fy]
    st = next(i for i, x in enumerate(ls) if re.match(SALES, x) and re.match(r"(Income|Income \(loss\)) from equity method", ls[i + 1])
              and len(cells(x)) == 3 and ls[i - 2].startswith("(In millions, except per share data) |"))
    assert [c.strip()[:4] for c in ls[st - 2].split("|")[1:]] == list(ys), fy
    k_rev = ser(take(p, st, 3), ys)
    k_pti = take(p, at(p, r"(Income|Income \(loss\)) (from continuing operations )?before income taxes \|", 0, st), 3)
    k_tax = take(p, at(p, r"(Provision|Provision \(benefit\)) for income taxes( on continuing operations)? \|", 0, st), 3)
    k_ni = ser(take(p, at(p, NI, 0, st), 3), ys)
    dil = at(p, r"Diluted:", 0, st)
    k_eps = ser(take(p, at(p, SHARE, 0, dil), 3), ys)
    k_sh = ser(take(p, at(p, r"Weighted average shares outstanding \|", 0, dil), 3), ys)
    assert (k_rev[ys[0]], k_pti[0], k_tax[0], k_ni[ys[0]], k_eps[ys[0]], k_sh[ys[0]]) == (
        y["ns_m"], y["pti_m"], tax[0], y["ni_m"], y["eps_q"], y["dil_sh_m"]), (fy, "the 10-K repeats its Q4 release")
    assert all(round(k_rev[z] / 1000, 4) == rev[z] and gaap[z] == k_eps[z] and shares[z] == k_sh[z] for z in ys[1:]), (fy, "an earlier year restated")
    rev.update({z: round(k_rev[z] / 1000, 4) for z in ys})
    gaap.update(k_eps)
    gaapp.update({z: day for z in ys})
    shares.update(k_sh)
    sharesp.update({z: day for z in ys})
    norm[str(fy)], normp[str(fy)] = A_EPS[fy], DAY[R[f"Q4 {fy}"]]
    yy = [str(z) for z in range(fy - 9, fy + 1)]
    kept = [z for z in yy if z != "2020"]
    # the segment note: revenues from external customers by segment, this year's and last year's columns
    i, seg = st, []
    for name in SEG[fy]:
        i = at(p, r"Revenues from external customers\(a\) \|", 0, i + 1)
        assert ls[i + 2].startswith(name + " segment revenues |"), (fy, name, ls[i + 2])
        seg.append(take(p, i, 3)[:2])
    j = at(p, r"(Consolidated s|S)ales and other operating revenues(\(a\))? \|", 0, i)
    other = take(p, at(p, r"Plus: other revenue \|", 0, i), 3)[:2] if fy == 2025 else [0, 0]
    tot = take(p, j, 3)[:2]
    assert [sum(v[k] for v in seg) + other[k] for k in (0, 1)] == tot == [k_rev[ys[0]], k_rev[ys[1]]], (fy, seg, tot)
    groups = [[s_, seg[k][0], pct(seg[k][1], seg[k][0])] for k, s_ in enumerate(SEG[fy])]
    cx = next(i for i, x in enumerate(ls) if re.match(r"Additions to property, plant and equipment \| \(", x) and len(cells(x)) == 3)
    net_i = max(i for i, x in enumerate(ls[:cx]) if re.match(r"Net cash provided by operating activities \|", x))
    con_i = [i for i in range(net_i - 4, net_i) if re.match(r"Cash provided by operating activities - continuing operations \|", ls[i])]
    ocf, capex, net = take(p, con_i[0] if con_i else net_i, 3)[0], take(p, cx, 3)[0], take(p, net_i, 3)[0]
    alltext = " ".join(ls)
    n_ = lambda rx: len(re.findall(rx, alltext, re.I))
    assert not n_(r"\bstreaming\b|e-commerce|electronic commerce|online retail|cryptocurrenc|digital currenc|bitcoin|blockchain|GLP-1|obesity|generative"), fy
    assert n_(r"\bcloud\b") == n_(r"cloud computing environments|cloud-based services") == (0 if fy <= 2022 else 1 if fy == 2023 else 2), fy
    assert n_(r"artificial intelligence") == n_(r"advanced artificial intelligence (cyber)?attacks|advances in artificial intelligence|integrate artificial "
                                                r"intelligence technologies into our processes") == (0 if fy <= 2022 else 1 if fy == 2023 else 3), fy
    orig = {"2012": 9.89, "2013": 6.64}
    adj_ys = [z for z in ("2012", "2013") if z in yy]
    assert all(f"{z} (${norm[z]:.2f}; GAAP ${orig[z]:.2f})" in last["normalization"] for z in adj_ys)
    nz = "diluted EPS: "
    if adj_ys:
        nz += ("the company's adjusted figures for " + ", ".join(f"{z} (${norm[z]:.2f}; GAAP ${orig[z]:.2f})" for z in adj_ys) + ", which leave out named "
               "special items (the Q4 releases), all as printed before the two-for-one split of June 2015; ")
    new = [z for z in yy if z in ("2018", "2019") or int(z) >= 2021]
    nz += ("the company's adjusted figures for " + ", ".join(f"{z} (${norm[z]:.2f}; GAAP ${gaap[z]:.2f})" for z in new) + ", from the Q4 releases of 2019 and "
           + (f"2021 to {fy}" if fy > 2021 else "2021"))
    gl = [z for z in yy if 2014 <= int(z) <= 2017]
    nz += "; GAAP for " + ", ".join(f"{z} (${norm[z]:.2f})" for z in gl) + (f": no filing up to the {doc} publishes "
                                                                           + (f"{gl[0]} to {gl[-1]}" if len(gl) > 1 else gl[0]) + " without special items")
    nz += "; 2017's holds a tax benefit of approximately $1.5 billion, $2.93 a share by its Q4 release"
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100}",
         "also_sources": list(dict.fromkeys([rsid, OLD[X["R"]["Q4 2019"]]] + [SID[R[f"Q4 {z}"]] for z in KS if z < fy]
                                            + [k for k, z in CARRY.items() if z >= fy - 9] + [OLD[k] for z, k in X["KS"].items() if z >= fy - 9]
                                            + [OLD[X["R"]["Q4 2020"]]] + [SID[KS[z]] for z in KS if z < fy])),
         "periods": {z: {**per(z, k_rev[z], k_ni[z], k_eps[z]), "issuer": "Marathon Petroleum"} for z in sorted(k_eps)},
         "eps_normalized": {z: norm[z] for z in kept}, "eps_published": {z: normp[z] for z in kept},
         "eps_gaap": {z: gaap[z] for z in yy}, "gaap_published": {z: gaapp[z] for z in yy},
         "eps_excluded": {"2020": X20}, "one_off_tests": {z: TESTS[z] for z in yy}, "normalization": nz,
         "revenue_usd_b": {z: rev[z] for z in yy}, "diluted_shares_m": {z: shares[z] for z in yy}, "shares_published": {z: sharesp[z] for z in yy},
         "revenue_note": (f"{REVN}: each year from the latest filing that reports it, the {doc}'s income statement ({ys[-1]}-{ys[0]}) first; from 2016 "
                          "without Speedway, reported as discontinued"),
         "shares_note": SHN(fy),
         "prev_fy_pretax_margin": round(k_pti[0] / k_rev[ys[0]] * 100, 2), "check_year": fy, "tax_rate": round(k_tax[0] / k_pti[0], 4),
         "prev_fy_sales_growth": pct(k_rev[ys[1]], k_rev[ys[0]]), "fcf_b": round((ocf + capex) / 1000, 3),
         "fcf_label": f"FY{fy % 100}" + (" (continuing operations)" if ocf != net else ""),
         "groups": groups, "groups_basis": f"{fy} revenues from external customers by segment (the {doc}'s segment note)",
         "words_from": f"{doc} ({sid})",
         "why_quotes": [quote(p, G["Q_CYC"]), quote(p, G["Q_COMP"] + "the marketing of refined products."), quote(p, Q_DIFF)],
         "energy_quote": quote(p, Q_FUEL)}
    vint.append(v)
    R_ = lambda th, txt, **kw: theme_reads.append({"theme": th, "published": day, "source": sid, **kw, "reading": txt})
    R_("CLOUD", CLOUD[fy].format(doc))
    R_("ECOMMERCE", ECOM.format(doc, quote(p, Q_RET[fy])))
    R_("STREAMING", E["STREAM"].format(doc))
    R_("EV", f"in scope, on the watch list: its scope names fuel retail, and the {doc}'s own words tie electric vehicle mandates to demand", doc=doc,
       ev_quote=quote(p, X["Q_EV"]))
    R_("CRYPTO", X["CRYPTO"].format(doc))
    R_("GENAI", (GENAI + AIW[fy]).format(doc))                     # live from 2022-11-30
    if fy >= 2022:                                                 # live from 2023-08-08
        R_("GLP1", GLP1.format(doc))
    R_("ENERGY_TRANSITION", f"in scope, on the watch list: its scope names refining, and the {doc}'s own words tie greenhouse gas rules to demand", doc=doc,
       refining_quote=quote(p, Q_REF[fy]), transition_quote=quote(p, Q_GHG[fy]))
for x in prints:
    if "fy_actual" in x:
        fy = x["fy"]
        x["fy_actual"]["revenue_note"] = (f"{REVN}: {fy} from the Q4 {fy} release, the years before from the filings the last 10-K's vintage names; from 2016 "
                                          "without Speedway, reported as discontinued")
        x["fy_actual"]["shares_note"] = SHN(fy)

# ── dividends, repurchase programs, deals ────────────────────────────────────
D = lambda acc, quarterly, note, s: {"published": DAY[acc], "source": SID[acc], "quarterly": quarterly, "annual": round(quarterly * 4, 2), "note": note,
                                     "quote": quote(P[acc], s)}
dividends = [D(R["Q3 2022"], 0.75, "up approximately 30 percent", "Announced dividend increase of approximately 30% to $0.75 per share"),
             D(R["Q3 2023"], 0.825, "up approximately 10 percent", "Announced quarterly dividend increase of approximately 10% to $0.825 per share"),
             D(R["Q3 2024"], 0.91, "up 10 percent", "its Board of Directors approved an increase to the quarterly dividend to $0.91 per share."),
             D(QS["Q3 2025"], 1.00, "up 10 percent", "On October 29, 2025, our board of directors declared a dividend of $1.00 per share on common stock."),
             D(QS["Q3 2026"], 1.10, "up 10 percent", "On October 28, 2026, our board of directors declared a dividend of $1.10 per share on common stock.")]
rq("Q3 2025", "Announced 10% quarterly dividend increase")
rq("Q3 2026", "Announced a 10% increase in MPC’s quarterly dividend")
assert all(DAY[QS[q]] == DAY[R[q]] for q in QS)
T5 = "another $5 billion of repurchases authorized"
AP, HAS = "the Board of Directors approved an incremental $5 billion share repurchase authorization", ("the Board of Directors has approved an incremental "
                                                                                                    "$5 billion share repurchase authorization")
programs = [{"published": DAY[R[q]], "source": SID[R[q]], "text": T5, "quote": rq(q, s)} for q, s in (
    ("Q4 2021", "announced an incremental $5 billion share repurchase authorization"),
    ("Q2 2022", "its Board of Directors has approved a separate and incremental $5 billion share repurchase authorization"),
    ("Q4 2022", HAS), ("Q1 2023", HAS), ("Q3 2023", AP), ("Q1 2024", HAS), ("Q3 2024", AP), ("Q1 2026", AP), ("Q3 2026", AP))]
MRF, NWM, RCK, MID = "Martinez renewable fuels joint venture", "MPLX Northwind Midstream purchase", "MPLX Rockies sale", "St. Paul Park and Mandan refineries sale"
B_ = lambda acc, deal, status, s: {"published": DAY[acc], "source": SID[acc], "deal": deal, "status": status, "quote": quote(P[acc], s)}
deals = [B_(R["Q1 2022"], MRF, "agreed", "The partnership will be structured as a 50/50 joint venture with Neste expected to contribute a total of $1 billion, "
                                        "inclusive of half of the total estimated development costs."),
         B_(R["Q3 2022"], MRF, "closed", "The Martinez Renewables joint venture with Neste closed on September 21, 2022."),
         B_(R["Q2 2025"], NWM, "agreed", "MPLX has entered into a definitive agreement to acquire Northwind Delaware Holdings LLC (Northwind Midstream) for "
                                         "$2.375 billion in cash."),
         B_(QS["Q3 2025"], NWM, "closed", "On August 29, 2025, MPLX completed the acquisition of 100 percent of Northwind Delaware Holdings LLC (“Northwind "
                                          "Midstream”) for $2.4 billion in cash"),
         B_(QS["Q3 2025"], RCK, "agreed", "On August 26, 2025, MPLX entered into a definitive agreement to divest its Rockies gathering and processing operations "
                                          "(the “Rockies”) to a subsidiary of Harvest Midstream (“Harvest”) for $1.0 billion in cash"),
         B_(KS[2025], RCK, "closed", "On November 12, 2025, MPLX completed the sale of its Rockies gathering and processing assets (the “Rockies”) to a "
                                     "subsidiary of Harvest Midstream (“Harvest”) for $980 million in cash."),
         B_(R["Q3 2026"], MID, "agreed", "MPC announced the divestiture of the St. Paul Park and Mandan refineries, inclusive of related midstream assets for "
                                         "$4.2 billion.")]
rq("Q3 2026", "The transaction is expected to close at the end of 2026.")

# ── read, and adding nothing ─────────────────────────────────────────────────
rq("Q3 2025", "In the third quarter of 2025, the company recorded a $56 million charge resulting from the quarterly fair value remeasurement of outstanding "
              "performance-based stock compensation.")
c26 = path(ACC("26-000029"), "8-K__*.rows.txt")
quote(c26, "MPC’s preliminary estimate of its cash")
adds = [
    "8-K 2026-04-13 (0001510295-26-000029): new credit facilities, and a preliminary estimate of the cash held on 2026-03-31: no revenue, EPS or margin",
    "8-Ks on directors, officers, votes, by-laws and health (2022-01-11, 2022-03-08, 2022-04-21, 2022-05-02, 2022-07-12, 2022-08-22, 2022-10-11, "
    "2023-01-30, 2023-04-27, 2023-05-19, 2023-10-30, 2023-12-21, 2024-01-09, 2024-01-31, 2024-04-26, 2024-05-13, 2024-08-06 (8-K/A), 2024-10-31, "
    "2025-01-24, 2025-04-30, 2025-05-02, 2025-11-04, 2025-12-18, 2026-05-01, 2026-06-29, 2026-10-29)",
    "8-Ks on notes and credit facilities (2022-07-12, 2025-02-10) and the shelf registrations (2023-05-12, 2026-05-06)",
    "the outlook tables of the releases: the next quarter's throughputs, unit costs, turnaround, distribution and corporate costs, no revenue, EPS or "
    "margin of the group; the capital plans, shown only from the Q4 releases",
    "transactions the filings price below $1 billion, or not at all: a terminal interest sold (Q3 2023), Utica interests ($625 million, Q1 2024), Whiptail ($237 million) and BANGL "
    "($715 million, Q1 2025), an ethanol joint venture sold ($425 million, Q2 2025); the Whistler pipeline venture (Q1 2024)",
    "the renewable diesel segment of the Q4 2024 release: segment income and throughputs only; no filing before the FY2024 10-K restates a year's revenue "
    "by segment, and no consolidated figure moves",
    "the $56 million stock compensation charge the Q3 2025 release names ($0.14 a share): in the company's adjusted figure too, so it stays in",
    "the 10-Qs of 2022-2026: filed on their releases' days; read for guides, dividends, repurchases and deals"]

# ── the sheet: the 2011-2021 facts, then the new ones ────────────────────────
sheet = copy.deepcopy(base)
sheet["_doc"] = base["_doc"].replace("gen_mpc_1417.py (2014-2017) and gen_mpc_1821.py (2018-2021)",
                                     "gen_mpc_1417.py (2014-2017), gen_mpc_1821.py (2018-2021) and gen_mpc_2226.py (2022-2026)")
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
ck = A.checklist or os.path.join(SP, "checklist_mpc_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print("2022-2026: year-ago quarters a release shows differently from their first print:\n  " + "\n  ".join(recasts))
print(f"{out}: {len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints; {ck}: "
      f"{sum(len(set(v)) for v in CHECK.values())} strings")
