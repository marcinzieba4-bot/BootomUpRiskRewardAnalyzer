#!/usr/bin/env python3
"""Extend retro/facts/MPC.json (Marathon Petroleum Corporation) to 2014-2017: the Q4 2013 to Q3 2017 earnings releases, the FY2013 to
FY2016 10-Ks, the two-for-one split of June 2015, the Hess retail and MarkWest purchases, the dividends and repurchase programs.

It first runs gen_mpc.py (unchanged) on the same folder, checks that sheet against the committed 2011-2013 one by its hash, and only
appends to it: every earlier fact stays as it was. The discipline is the same: each figure from its own labelled row, each quoted
sentence asserted present in its own filing, every derived figure computed here, and a verbatim checklist. Method and calls:
retro/README.md, "MPC 2014-2017". Run:

    python3 retro/tools/edgar.py index 1510295 <dir>
    python3 retro/tools/edgar.py fetch 1510295 <dir> --from 2011-01-01 --to 2017-12-31 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-4 S-4/A 424B3 S-3ASR
    python3 -I retro/generators/mpc/gen_mpc_1417.py --filings <dir> [--out retro/facts/MPC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mpc_1417.json

Per-share facts stay on the share basis of their own filing. A year that a vintage carries from an older filing names that filing's date
(eps_published, gaap_published, shares_published), so the builder can put it on the AS_OF basis across the split. A later range appends
with its own generator in the same way, asserting this sheet unchanged.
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
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_mpc_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
BASE_SHA = "d3cf7d642714538574bae2ff25b7d9a523b7581dacbc9a7950c453ff69cf8c6e"   # the 2011-2013 sheet as committed

with tempfile.TemporaryDirectory() as tmp:      # the 2011-2013 generator, run as it is; its helpers are reused below
    base_out = os.path.join(tmp, "base.json")
    argv, sys.argv = sys.argv, ["gen_mpc.py", "--filings", SP, "--out", base_out, "--checklist", os.path.join(tmp, "ck.json")]
    G = {"__name__": "gen_mpc", "__file__": os.path.join(HERE, "gen_mpc.py"), "__doc__": ""}
    with open(G["__file__"], encoding="utf-8") as fh:
        exec(compile(fh.read(), G["__file__"], "exec"), G)
    sys.argv = argv
    with open(base_out, "rb") as fh:
        raw = fh.read()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2011-2013 facts differ from the committed sheet"
base = json.loads(raw)
G["CUT"] = "2017-12-31"
G["CHECK"].clear()
path, lines, quote, at, take, row, pct, ser, yrs, one_off, per, derived, published, CHECK = (
    G[k] for k in ("path", "lines", "quote", "at", "take", "row", "pct", "ser", "yrs", "one_off", "per", "derived", "published", "CHECK"))
SPLIT = "2015-06-11"

# ── the filings, in date order (the source ids follow the dates of publication) ──
RELS = [("Q4 2013", 2013, 4, "0001193125-14-025286"), ("Q1 2014", 2014, 1, "0001193125-14-174495"),
        ("Q2 2014", 2014, 2, "0001193125-14-288249"), ("Q3 2014", 2014, 3, "0001510295-14-000025"),
        ("Q4 2014", 2014, 4, "0001510295-15-000004"), ("Q1 2015", 2015, 1, "0001510295-15-000011"),
        ("Q2 2015", 2015, 2, "0001510295-15-000035"), ("Q3 2015", 2015, 3, "0001510295-15-000046"),
        ("Q4 2015", 2015, 4, "0001510295-16-000071"), ("Q1 2016", 2016, 1, "0001510295-16-000095"),
        ("Q2 2016", 2016, 2, "0001510295-16-000113"), ("Q3 2016", 2016, 3, "0001510295-16-000131"),
        ("Q4 2016", 2016, 4, "0001510295-17-000009"), ("Q1 2017", 2017, 1, "0001510295-17-000038"),
        ("Q2 2017", 2017, 2, "0001510295-17-000077"), ("Q3 2017", 2017, 3, "0001510295-17-000095")]
R = {q: acc for q, _, _, acc in RELS}
KS = {2013: "0001510295-14-000004", 2014: "0001510295-15-000007", 2015: "0001510295-16-000078", 2016: "0001510295-17-000017"}
HESS1, HESS2 = "0001193125-14-213071", "0001510295-14-000022"
MWE1, MWE2 = "0001510295-15-000031", "0001510295-15-000066"
Q217Q = "0001510295-17-000085"
OTHER = [(HESS1, "8-K__*", "Marathon Petroleum 8-K of 2014-05-27: agreement to purchase Hess Corporation's retail operations"),
         (HESS2, "8-K__*", "Marathon Petroleum 8-K of 2014-10-06: completion of the purchase of Hess's retail operations"),
         (MWE1, "8-K__*", "Marathon Petroleum 8-K of 2015-07-16: MPLX's agreement to merge with MarkWest Energy Partners"),
         (MWE2, "8-K__*", "Marathon Petroleum 8-K of 2015-12-10: completion of MPLX's merger with MarkWest Energy Partners"),
         (Q217Q, "10-Q__*", "Marathon Petroleum 10-Q for Q2 2017")]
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
    "Q4 2013": "He expects these midstream and retail capital expenditures to total approximately $4 billion",
    "Q4 2014": "MPC also announced today its 2015 capital plan of $2.53 billion",
    "Q4 2016": "MPC’s investment plan, excluding MPLX LP (NYSE: MPLX), totals approximately $1.7 billion.",
    "Q3 2017": "the company expects to repurchase at least $550 million of its shares in the fourth quarter"}
ITEMS = {   # the one-off items a release names inside its quarter's GAAP earnings (from 2014 no release publishes an adjusted figure)
    "Q1 2014": "First-quarter 2014 earnings included pretax pension settlement expenses of $64 million, which have historically been excluded "
               "in arriving at earnings adjusted for special items.",
    "Q2 2014": "Second-quarter 2014 earnings included pretax pension settlement expenses of $5 million, compared with $60 million for the "
               "second quarter of 2013.",
    "Q3 2014": "Third-quarter 2014 earnings included pretax pension settlement expenses of $21 million, compared with $23 million for the "
               "third quarter of 2013.",
    "Q1 2015": "First-quarter 2015 earnings included pretax pension settlement expenses of $1 million, compared with $64 million for the "
               "first quarter of 2014.",
    "Q3 2015": "Third-quarter 2015 earnings include a $144 million pre-tax impairment charge, or $0.17 per diluted share, related to the "
               "cancellation of the ROUX project.",
    "Q4 2015": "Fourth-quarter 2015 earnings include a pretax charge of $370 million, or $0.44 per diluted share, to value inventories at lower "
               "of cost or market (LCM).",
    "Q1 2016": "First-quarter 2016 earnings include a charge of $0.04 per diluted share related to a goodwill impairment recorded by MPLX LP "
               "(NYSE: MPLX), MPC's consolidated subsidiary, and a charge of $0.02 per diluted share to value inventories at the lower of cost "
               "or market.",
    "Q2 2016": "Second-quarter 2016 earnings include a benefit of $0.47 per diluted share related to the reversal of the company's lower of cost "
               "or market (LCM) inventory valuation reserve due to increased refined product prices during the quarter.",
    "Q3 2016": "Third-quarter 2016 earnings include a $267 million impairment charge, or $0.31 per diluted share, to impair MPC’s investment "
               "in the Sandpiper Pipeline project",
    "Q2 2017": "Second-quarter 2017 earnings include a charge of $0.05 per diluted share related to estimated losses for ongoing litigation "
               "matters and a benefit of $0.02 per diluted share related to the company’s share of a gain on asset liquidations"}
HESSN = "fuel volumes and revenues hold the Hess retail operations bought on 2014-09-30, the year-ago quarter does not (growth as reported)"
MWEN = ("revenues hold the MarkWest gathering and processing business from its merger into MPLX on 2015-12-04, the year-ago quarter does not "
        "(growth as reported)")
PFJN = ("Speedway's fuel volumes no longer hold the 41 travel centers it contributed to a joint venture in the fourth quarter of 2016, the "
        "year-ago quarter does (growth as reported)")
NOTES = {"Q4 2013": G["GB"],
         "Q1 2014": "throughputs and revenues hold the Galveston Bay refinery for the whole quarter, the year-ago quarter only from its purchase "
                    "on 2013-02-01 (growth as reported)",
         "Q4 2014": HESSN, "Q1 2015": HESSN, "Q2 2015": HESSN, "Q3 2015": HESSN, "Q4 2015": MWEN, "Q1 2016": MWEN, "Q2 2016": MWEN,
         "Q3 2016": MWEN,
         "Q4 2016": "revenues hold the MarkWest gathering and processing business for the whole quarter, the year-ago quarter only from its merger "
                    "into MPLX on 2015-12-04; Speedway contributed 41 travel centers to a joint venture during the quarter (growth as reported)",
         "Q1 2017": PFJN, "Q2 2017": PFJN, "Q3 2017": PFJN}
for q_, s_ in (("Q4 2014", "Includes the impact of Hess' retail operations and related assets beginning on the Sept. 30, 2014 acquisition date."),
               ("Q4 2015", "The results of MarkWest are included from the Dec. 4, 2015, merger date."),
               ("Q4 2016", "Decrease primarily due to the contribution of 41 travel centers to the Pilot joint venture in 4Q 2016."),
               ("Q1 2017", "First quarter 2017 operating statistics do not reflect any information for the 41 travel centers contributed to PFJ "
                           "Southeast, whereas they are reflected in the first quarter 2016 operating statistics."),
               ("Q1 2017", "Includes common-carrier pipelines and private pipelines contributed to MPLX, excluding equity method investments."),
               ("Q4 2015", "On owned common-carrier pipelines, excluding equity method investments.")):
    rq(q_, s_)


def related(p, s, off):
    """Sales to related parties, this year's and last year's: a line of its own only in some releases, inside the first line otherwise."""
    if lines(p)[s + 1].startswith("Sales to related parties |"):
        return take(p, s + 1, off + 2)[off:off + 2]
    assert re.match(r"Income (\(loss\) )?from equity method investments \|", lines(p)[s + 1]), (p, lines(p)[s + 1])
    return [0.0, 0.0]


def release(p, off=0):
    """A quarter (off=0) or, in a Q4 release, the full year (off=2), with the year before it, from the release's statement and statistics."""
    g = lambda i: take(p, i, off + 2)[off:off + 2]
    s = at(p, r"Sales and other operating revenues ?\(including consumer excise taxes\) \|", 0)
    ns, sr = g(s), related(p, s, off)
    pti = g(at(p, r"Income (\(loss\) )?before income taxes \|", 0, s))
    tax = g(at(p, r"Provision for income taxes \|", 0, s))
    ni = g(at(p, r"Net income attributable to MPC \|", 0, s))
    d = at(p, r"Diluted:", 0, s)
    eps, sh = g(at(p, r"Net income attributable to MPC per share \|", 0, d)), g(at(p, r"Weighted average shares:(\([ab]\))? \|", 0, d))
    c = at(p, r"Crude oil refined \|", 0, s)                          # the system's own table comes first, the two regions' after it
    thru = g(at(p, r"Total \|", 0, c))
    gal = g(at(p, r"Gasoline and distillate sales \(millions of gallons\) \|", 0, s))
    one = [i for i, x in enumerate(lines(p)) if re.match(r"Crude oil and refined product pipeline throughputs \(mbpd\)\([lm]\) \|", x)]
    pipe = g(one[-1]) if one else g(at(p, r"Total \|", 0, at(p, r"Crude oil pipelines \|", -1, s)))
    r = {"ns_m": ns[0] + sr[0], "ns_prior_m": ns[1] + sr[1], "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": ni[0], "eps_q": eps[0],
         "eps_q_prior": eps[1], "dil_sh_m": sh[0], "thru": thru[0], "thru_prior": thru[1], "gallons": gal[0], "gallons_prior": gal[1],
         "pipe": pipe[0], "pipe_prior": pipe[1]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.03, (p, r)
    return r, tax


prints, recasts, seen, year = [], [], {f"Q{p['q']} {p['fy']}": (p["raw"], p["published"]) for p in base["prints"]}, {}
for q, fy, qn, acc in RELS:
    p, sid = P[acc], SID[acc]
    ls = lines(p)
    s = at(p, r"\(In millions, except per-share data\)", 0)
    assert [c.strip()[:4] for c in ls[s].split("|")[1:3]] == [str(fy), str(fy - 1)], (q, ls[s])
    r, _ = release(p)
    if qn == 4:
        year[fy] = release(p, 2)
    old, first_ = seen[f"Q{qn} {fy - 1}"]
    k_ = 2 if first_ < SPLIT <= DAY[acc] else 1
    for a_, b_ in (("ns_m", "ns_prior_m"), ("pti_m", "pti_prior_m"), ("thru", "thru_prior"), ("gallons", "gallons_prior"), ("pipe", "pipe_prior")):
        if old[a_] != r[b_]:
            recasts.append(f"{q}: year-ago {a_} {old[a_]:g} -> {r[b_]:g}")
    assert abs(old["eps_q"] / k_ - r["eps_q_prior"]) < 0.0051, (q, old["eps_q"], r["eps_q_prior"])   # the split's half, to the cent
    seen[f"Q{qn} {fy}"] = (r, DAY[acc])
    adj = take(p, at(p, r"Adjusted earnings per diluted share \|", 0), 4) if fy == 2013 else None
    text = " ".join(ls)
    assert fy == 2013 or not re.search(r"adjusted (net income|earnings) per|earnings adjusted for special items (were|of)", text, re.I), q
    guide = {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}
    if q in WORDS:
        guide["shown_only"] = rq(q, WORDS[q])
    x = {"quarter": q, "fy": fy, "q": qn, "published": DAY[acc], "source": sid, "release": DAY[acc], "release_time": SOURCES[sid]["filed"],
         "raw": r, "eps_adjusted": adj[0] if adj else None, **derived(r),
         "shares_note": "the quarter's average diluted shares, as the release prints them",
         "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (the release date was not yet public)", "guide": guide}
    if fy > 2013:
        x["items_note"] = ("the release publishes no adjusted EPS" +
                           (f"; it says: '{rq(q, ITEMS[q])}'" if q in ITEMS else " and names no item in the quarter's earnings per share"))
    if q in NOTES:
        x["production_note"] = NOTES[q]
    prints.append(x)
rq("Q4 2015", "Following the merger of MPLX and MarkWest, the name of MPC's Pipeline Transportation segment, which includes the operations of "
              "MPLX, was changed to Midstream to reflect its expanded business activities.")
for x in prints:                       # the reporting line's own name, from the first release that uses it
    if x["published"] >= DAY[R["Q4 2015"]]:
        x["midstream"] = True

# ── the full years in the Q4 releases ────────────────────────────────────────
last = base["history_vintages"][-1]
adj12 = last["eps_normalized"]["2012"]
p413 = P[R["Q4 2013"]]
a13 = take(p413, at(p413, r"Adjusted earnings per diluted share \|", 0), 4)[2:4]
i13 = take(p413, at(p413, r"Pension settlement expenses \|", 0), 4)[2:4]
assert a13[1] == adj12
TESTS = dict(last["one_off_tests"])
TESTS["2013"] = one_off("2013", year[2013][0]["ni_m"], i13[0], 0, year[2013][0]["eps_q"], SID[R["Q4 2013"]], "the release's special items after tax")
item = lambda q, rx, k=2: abs(take(P[R[q]], at(P[R[q]], rx, 0), 4)[k])
pen14 = item("Q4 2014", r"Pension settlement expenses \|")
pen15, imp15, lcm15 = (item("Q4 2015", x) for x in (r"Pension settlement expenses \|", r"Impairment - cancellation of ROUX project \|",
                                                   r"Inventory market valuation charges \|"))
pen16, imp16, lcm16 = (item("Q4 2016", x) for x in (r"Pension settlement expenses \|", r"Impairments \|", r"Inventory market valuation charges \|"))
ni_ = lambda y: year[y][0]["ni_m"]
TESTS["2014"] = one_off("2014", ni_(2014), pen14, 0, year[2014][0]["eps_q"], SID[R["Q4 2014"]], "pension settlement expenses (before tax)")
TESTS["2015"] = one_off("2015", ni_(2015), pen15 + imp15 + lcm15, 0, year[2015][0]["eps_q"], SID[R["Q4 2015"]],
                        "the inventory valuation charge, the impairment of the cancelled ROUX project and pension settlement expenses (before tax)")
TESTS["2016"] = one_off("2016", ni_(2016), pen16 + imp16, lcm16, year[2016][0]["eps_q"], SID[R["Q4 2016"]],
                        "impairments and pension settlement expenses, less the reversal of the inventory valuation charge (before tax)")
assert all(t["kept"] for t in TESTS.values())
GN = {2014: (f"GAAP diluted EPS, ${{e:.2f}}: the release publishes no full-year figure without special items (${pen14:,.0f}M of pretax pension "
             "settlement expenses stay in)"),
      2015: (f"GAAP diluted EPS, ${{e:.2f}}: the release publishes no full-year figure without special items (before tax, a ${lcm15:,.0f}M charge to "
             f"value inventories at the lower of cost or market and a ${imp15:,.0f}M impairment stay in)"),
      2016: (f"GAAP diluted EPS, ${{e:.2f}}: the release publishes no full-year figure without special items (before tax, ${imp16:,.0f}M of "
             f"impairments and the ${lcm16:,.0f}M reversal of the inventory valuation charge stay in)")}
SHN = "2011 is the first year with share counts of the company's own (its first half still assumed); {} to {} give the net buyback"
for x in prints:
    if x["q"] != 4:
        continue
    fy = x["fy"]
    y, tax = year[fy]
    eps = a13[0] if fy == 2013 else y["eps_q"]
    note = (f"the company's full-year adjusted EPS, ${a13[0]:.2f} for 2013 (GAAP ${y['eps_q']:.2f}); " + G["SPECIAL"]("pension settlement expenses")
            if fy == 2013 else GN[fy].format(e=eps))
    x["fy_actual"] = G["actual"](fy, y, eps, tax[0], TESTS[str(fy)], {}, note)

# ── the 10-Ks ────────────────────────────────────────────────────────────────
REVN = G["REVN"]
Q_DIFF = {2013: "Price differentials between sweet and sour crude oils, West Texas Intermediate and Light Louisiana Sweet crude oils and other market "
                "structure differentials also affect our operating results.",
          2014: "Price differentials between sweet and sour crude oils, West Texas Intermediate (“WTI”) and Light Louisiana Sweet (“LLS”) crude oils "
                "and other market structure differentials also affect our operating results.",
          2015: "Price differentials between sweet and sour crude oils, WTI and LLS crude oils and other market structure differentials also affect our "
                "operating results."}
Q_DIFF[2016] = Q_DIFF[2015]
Q_FUEL = ("Increases in fuel mileage standards and the increased use of renewable fuels (including ethanol and advanced biofuels) may reduce demand "
          "for refined products.")
Q_GHG = ("Although uncertain, these developments could increase our costs, reduce the demand for the products we sell and create delays in our "
         "obtaining air pollution permits for new or modified facilities.")
Q_REF = {2014: "refines crude oil and other feedstocks at our seven refineries in the Gulf Coast and Midwest regions of the United States"}
Q_RET = "Non-traditional retailers, such as supermarkets, club stores and mass merchants, have affected the convenience store industry"
SCOPE_CLOUD = "out of scope: its scope names on-premise hardware, storage, databases and data-center outsourcing, and the {} "
ECOM = ("out of scope: its scope names physical retail, malls, grocery and distribution; Speedway's stores are physical retail, but the {} names "
        "'{}' and no e-commerce or online retailer among their competitors")
STREAM = "out of scope: its scope names television networks and pay-TV, and the {} contains no word 'streaming'"
vint, theme_reads = [], []
S4DAY, K11DAY, K12DAY = (next(v["published"] for v in base["history_vintages"] if v["source"] == s) for s in ("MPC5", "MPC9", "MPC15"))
Q4DAY = {2010: "2012-02-01", 2011: "2012-02-01", 2012: "2013-01-30", 2013: DAY[R["Q4 2013"]]}   # the releases with the adjusted figures
assert {p["quarter"]: p["published"] for p in base["prints"]}["Q4 2011"] == Q4DAY[2011]
assert {p["quarter"]: p["published"] for p in base["prints"]}["Q4 2012"] == Q4DAY[2012]
norm, normp = dict(last["eps_normalized"]), {"2006": S4DAY, "2007": K11DAY, "2008": K12DAY, "2009": K12DAY, "2010": Q4DAY[2010],
                                             "2011": Q4DAY[2011], "2012": Q4DAY[2012]}
gaap, gaapp = dict(last["eps_gaap"]), {"2006": S4DAY, "2007": K11DAY, **{str(y): K12DAY for y in range(2008, 2013)}}
rev, shares, sharesp = dict(last["revenue_usd_b"]), dict(last["diluted_shares_m"]), {"2011": K12DAY, "2012": K12DAY}
k_of = {"2006": "S-4", "2007": "FY2011 10-K", "2008": "FY2012 10-K"}
for fy, acc in KS.items():
    p, sid, day, doc, rsid = P[acc], SID[acc], DAY[acc], f"FY{fy} 10-K", SID[R[f"Q4 {fy}"]]
    ls, ys = lines(p), yrs(fy, fy - 4)
    i0 = at(p, r"Item 6. Selected Financial Data", -1)
    assert [c.strip()[:4] for c in ls[at(p, r"\(In millions, except per share data\) \|", 0, i0)].split("|")[1:]] == list(ys), fy
    sel = lambda lab, after=0: ser(row(p, lab, start=i0 + after, n=5), ys)
    k_rev, k_ni = sel("Revenues"), sel("Net income attributable to MPC")
    if fy <= 2014:
        k_eps = sel("Net income attributable to MPC per share", at(p, r"Diluted:", 0, i0) - i0)
    else:
        k_eps = sel("Diluted", at(p, r"Net income attributable to MPC per share:", 0, i0) - i0)
    ocf, capex = (sel(x)[ys[0]] for x in ("Net cash provided by operating activities", "Additions to property, plant and equipment"))
    y, tax = year[fy]
    p4 = P[R[f"Q4 {fy}"]]
    sr = related(p4, at(p4, r"Sales and other operating revenues ?\(including consumer excise taxes\) \|", 0), 2)[0]
    st = next(i for i, x in enumerate(ls) if re.match(r"Sales and other operating revenues \(including consumer excise taxes\) \|", x)
              and G["cells"](x)[0] == y["ns_m"] - sr)
    k_pti, k_tax = row(p, "Income before income taxes", start=st, n=3)[0], row(p, "Provision for income taxes", start=st, n=3)[0]
    dil = at(p, r"Diluted:", 0, st)
    k_sh = ser(row(p, "Weighted average shares outstanding", start=dil, n=3), ys[:3])
    assert (k_rev[ys[0]], k_ni[ys[0]], k_eps[ys[0]], k_pti, k_tax, k_sh[ys[0]]) == (
        y["ns_m"], y["ni_m"], y["eps_q"], y["pti_m"], tax[0], y["dil_sh_m"]), (fy, "the 10-K repeats its Q4 release")
    k_ = 2 if day >= SPLIT else 1                    # the first 10-K after the split restates every year it prints
    for x_ in ys[1:]:
        f_ = k_ if gaapp[x_] < SPLIT else 1
        assert abs(gaap[x_] / f_ - k_eps[x_]) < 0.0051 and round(k_rev[x_] / 1000, 4) == rev[x_], (fy, x_, gaap[x_], k_eps[x_])
    for x_ in ys[1:3]:
        assert shares[x_] * (k_ if sharesp[x_] < SPLIT else 1) == k_sh[x_], (fy, x_, "a share count restated")
    rev.update({x_: round(k_rev[x_] / 1000, 4) for x_ in ys})
    gaap.update(k_eps)
    gaapp.update({x_: day for x_ in ys})
    shares.update(k_sh)
    sharesp.update({x_: day for x_ in ys[:3]})
    k_of.update({x_: doc for x_ in ys})
    if fy == 2013:
        norm["2013"], normp["2013"] = a13[0], Q4DAY[2013]
    for x_ in ("2008", "2009") + tuple(str(z) for z in range(2014, fy + 1)):   # GAAP years: each from the latest 10-K that reports it
        norm[x_], normp[x_] = gaap[x_], gaapp[x_]
    yy = [str(z) for z in range(max(2006, fy - 9), fy + 1)]
    rx = r"Total revenues \|" if fy == 2013 else r"Customer \|"
    # this year's and last year's columns; the segment note's total differs from revenues by its own small reconciling item (up to $6M)
    a_, b_ = (take(p, i, 4) for i in [i for i, x in enumerate(ls) if re.match(rx, x) and len(G["cells"](x)) == 4][:2])
    assert sum(a_[:3]) == a_[3] and sum(b_[:3]) == b_[3] and abs(a_[3] - k_rev[ys[0]]) <= 6 and abs(b_[3] - k_rev[ys[1]]) <= 6, (fy, a_, b_)
    groups = [[n, a_[k], pct(b_[k], a_[k])] for k, n in enumerate(("Refining & Marketing", "Speedway", "Pipeline Transportation"))]
    if fy >= 2015:
        groups[2][0] = "Midstream"
        assert "(In millions) | Refining & Marketing | Speedway | Midstream | Total" in ls
    alltext = " ".join(ls)
    assert not re.search(r"\bstreaming\b|e-commerce|electronic commerce|online retail|electric vehicle", alltext, re.I), fy
    cloud = len(re.findall(r"\bcloud\b", alltext, re.I))
    assert cloud == len(re.findall(r"cloud computing arrangement", alltext, re.I)) and bool(cloud) == (fy >= 2015), (fy, cloud)
    before = lambda z: gaapp[z] < SPLIT              # figures printed before the split, quoted as printed
    adj_txt = ", ".join(f"{z} (${norm[z]:.2f}; GAAP ${last['eps_gaap'].get(z, year[2013][0]['eps_q']):.2f})" for z in ("2010", "2011", "2012", "2013"))
    gy = [z for z in yy if int(z) < 2010]
    old_src = "; ".join(f"{z} ({k_of[z]})" for z in gy)
    nz = (f"diluted EPS: the company's adjusted figures for {adj_txt}, which leave out named special items (the Q4 releases)" +
          (", all as printed before the two-for-one split of June 2015" if k_ == 2 else "") +
          f"; GAAP for {old_src} on the shares of the spin-off date")
    if fy >= 2014:
        nz += "; GAAP for " + ", ".join(f"{z} (${norm[z]:.2f})" for z in yy if int(z) >= 2014) + (
              f": no filing to date publishes {'2014' if fy == 2014 else '2014 or 2015' if fy == 2015 else f'2014 to {fy}'} without its special items")
    ghg_doc = quote(p, Q_GHG) if fy >= 2014 else None
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100}",
         "also_sources": list(dict.fromkeys([rsid] + [SID[R["Q4 2013"]]] + ["MPC14", "MPC7", "MPC15", "MPC9"] + (["MPC5"] if fy <= 2015 else []) +
                                            [SID[KS[z]] for z in KS if z < fy])),
         "periods": {z: per(z, k_rev[z], k_ni[z], k_eps[z]) if int(z) <= 2010 else {**per(z, k_rev[z], k_ni[z], k_eps[z]),
                     "issuer": "Marathon Petroleum"} for z in ys[::-1]},
         "eps_normalized": {z: norm[z] for z in yy}, "eps_published": {z: normp[z] for z in yy},
         "eps_gaap": {z: gaap[z] for z in yy}, "gaap_published": {z: gaapp[z] for z in yy}, "eps_excluded": {},
         "one_off_tests": {z: TESTS[z] for z in yy}, "normalization": nz,
         "revenue_usd_b": {z: rev[z] for z in yy}, "diluted_shares_m": dict(sorted(shares.items())), "shares_published": dict(sorted(sharesp.items())),
         "revenue_note": f"{REVN}: each year from the latest filing that reports it, the {doc}'s selected data ({ys[-1]}-{ys[0]}) first",
         "shares_note": SHN.format(2011, fy),
         "prev_fy_pretax_margin": round(k_pti / k_rev[ys[0]] * 100, 2), "check_year": fy, "tax_rate": round(k_tax / k_pti, 4),
         "prev_fy_sales_growth": pct(k_rev[ys[1]], k_rev[ys[0]]), "fcf_b": round((ocf - abs(capex)) / 1000, 3), "fcf_label": f"FY{fy % 100}",
         "groups": groups, "groups_basis": f"{fy} revenues from customers by segment (the {doc}'s segment note)",
         "words_from": f"{doc} ({sid})",
         "why_quotes": [quote(p, G["Q_CYC"]), quote(p, G["Q_COMP"] + "the marketing of refined products."), quote(p, Q_DIFF[fy])],
         "energy_quote": quote(p, Q_FUEL)}
    vint.append(v)
    reads = [("CLOUD", SCOPE_CLOUD.format(doc) + ("contains no word 'cloud'" if not cloud else
              "uses the word only for an accounting update on cloud computing arrangements")),
             ("ECOMMERCE", ECOM.format(doc, quote(p, Q_RET)))] + ([("STREAMING", STREAM.format(doc))] if fy >= 2014 else [])
    for th, txt in reads:
        theme_reads.append({"theme": th, "published": day, "source": sid, "reading": txt})
    if fy >= 2014:      # the 10-Ks the dates from the theme's live date (2015-12-12) read
        theme_reads.append({"theme": "ENERGY_TRANSITION", "published": day, "source": sid, "doc": doc, "refining_quote": quote(p, Q_REF[2014]),
                            "transition_quote": ghg_doc,
                            "reading": f"in scope, on the watch list: its scope names refining, and the {doc}'s own words tie greenhouse gas rules to demand"})
for x in prints:
    if "fy_actual" in x:
        fy = x["fy"]
        x["fy_actual"]["revenue_note"] = (f"{REVN}: {fy} from the Q4 {fy} release, the years before from the filings the last 10-K's vintage names")
        x["fy_actual"]["shares_note"] = SHN.format(2011, fy)

# ── the split, dividends, repurchase programs, deals ─────────────────────────
splits = [{"published": DAY[R["Q1 2015"]], "source": SID[R["Q1 2015"]], "ratio": 2, "effective": SPLIT,
           "quote": rq("Q1 2015", "its board of directors declared a two-for-one stock split in the form of a stock dividend, to be distributed to MPC "
                                  "shareholders on June 10. The shares are expected to begin trading on a split basis June 11.")}]
rq("Q2 2015", "Earnings per share for both periods have been adjusted to reflect the two-for-one stock split that occurred during the quarter.")
x8 = path("0001510295-15-000036", "EX-99.1__*.rows.txt")     # the 8-K that restates 2010-2014 for the split alone: half of each figure, checked here
sd = at(x8, r"Revenues \|", 0)
x8_eps = take(x8, at(x8, r"Net income attributable to MPC per share \|", 1), 5)
assert take(x8, sd, 5) == [round(rev[z] * 1000) for z in yrs(2014, 2010)]
assert all(abs(e - g / 2) < 0.0051 for e, g in zip(x8_eps, (8.78, 6.64, 9.89, 6.67, 1.74))), x8_eps
D = lambda q, quarterly, note, s: {"published": DAY[R[q]], "source": SID[R[q]], "quarterly": quarterly, "annual": round(quarterly * 4, 2),
                                   "note": note, "quote": rq(q, s)}
dividends = [D("Q2 2014", 0.50, "up 19 percent", "Increased dividend 19 percent, to $0.50 per share"),
             D("Q2 2015", 0.32, "up 28 percent", "announced a 28 percent increase in the quarterly dividend, to $0.32 per share"),
             D("Q2 2016", 0.36, "up 12.5 percent", "Increased quarterly dividend by 12.5 percent, to $0.36 per share"),
             D("Q2 2017", 0.40, "up 11 percent", "Increased quarterly dividend by 11 percent, to $0.40 per share")]
q17 = P[Q217Q]
programs = [
    {"published": DAY[R["Q2 2014"]], "source": SID[R["Q2 2014"]], "text": "another $2 billion of repurchases authorized through July 2016",
     "quote": rq("Q2 2014", "the MPC board of directors authorized up to an additional $2 billion of share repurchases through July 2016")},
    {"published": DAY[R["Q2 2015"]], "source": SID[R["Q2 2015"]],
     "text": "another $2 billion of repurchases authorized over two years ($10 billion in all, $6.9 billion of it used)",
     "quote": rq("Q2 2015", "the MPC board of directors authorized up to an additional $2 billion of share repurchases over the next two years")},
    {"published": DAY[Q217Q], "source": SID[Q217Q], "text": "another $3.0 billion of repurchases authorized ($4.39 billion left under all authorizations)",
     "quote": quote(q17, "On May 31, 2017, our board of directors approved an additional $3.0 billion share repurchase authorization.")}]
rq("Q2 2015", "the board has authorized $10 billion of share repurchases and has acquired $6.9 billion of its shares over this time period.")
quote(q17, "As of June 30, 2017, we had $4.39 billion of remaining share repurchase authorization from our board of directors.")
HN, MN_ = "Hess retail operations purchase", "MarkWest Energy Partners merger into MPLX"
B_ = lambda acc, deal, status, s: {"published": DAY[acc], "source": SID[acc], "deal": deal, "status": status, "quote": quote(P[acc], s)}
deals = [B_(HESS1, HN, "agreed", "The total consideration to be paid by Buyer is $2.874 billion comprised of a cash purchase price of $2.37 billion, "
                                 "an estimated $230 million of working capital and $274 million of capital leases."),
         B_(HESS2, HN, "closed", "Buyer paid approximately $2.82 billion in cash, subject to post-closing adjustments, in total consideration for the "
                                 "Acquisition, which was funded by a combination of cash on hand and debt financing."),
         B_(MWE1, MN_, "agreed", "Merger Sub will merge with and into MWE (the “Merger”), with MWE continuing as the surviving entity and a wholly "
                                 "owned subsidiary of MPLX."),
         B_(MWE2, MN_, "closed", "On December 4, 2015, MPLX completed the acquisition of MarkWest Energy Partners, L.P., a Delaware limited partnership")]

# the Q2 2017 10-Q books a larger litigation charge than the release of a week before: the print keeps its own release's figures
q17_pti = row(q17, "Income before income taxes", start=at(q17, r"Sales and other operating revenues", 0), n=2)[0]
adds = [
    "8-K 2015-07-30 (0001510295-15-000036): the selected financial data of 2010-2014 restated for the split alone, half of each per-share figure to the "
    "cent, nothing else changed: the split's own rule already gives it",
    "8-K 2015-05-01 (the split's and the dividend's press release, a day after the Q1 2015 release that names both)",
    "8-Ks 2015-11-10 and 2015-11-17: two amendments that raise the cash part of MPLX's merger consideration; the deal's text quotes no consideration",
    "8-K 2016-02-17 (amendment with MarkWest's statements and pro forma figures): no pro forma figure is used",
    "8-Ks 2016-05-02 and 2017-05-01: investor packets with segment income recast for the inland marine business (2016) and the terminals and pipelines "
    "(2017) moved to Midstream; no consolidated figure and no revenue by segment changes, so no new vintage",
    "8-K 2016-10-27's second release, 8-Ks 2016-10-31, 2017-01-03 and 2017-09-05: the strategic actions (sales of assets to MPLX, the Speedway review "
    "and its result), no revenue, EPS or margin guide",
    "8-K 2017-12-19: the exchange of MPLX's incentive distribution rights for units, inside the consolidated group",
    "8-Ks 2015-12-03, 2016-02-22, 2016-09-06, 2017-02-28 and 2017-06-26 (slides, market data): outlooks for capital spending, MPLX and "
    "Speedway's EBITDA only",
    f"the Q2 2017 10-Q's income before income taxes of ${q17_pti:,.0f}M ($870M in the release a week before, a larger litigation charge): the print "
    "keeps its own release's figures",
    "8-Ks on votes, directors, officers, by-laws, notes, credit and receivables facilities (2014-05-06, 2014-06-03, 2014-08-05, 2014-08-29, 2014-09-05, "
    "2014-11-26, 2015-03-09, 2015-07-30, 2015-11-02, 2015-12-14, 2016-01-08, 2016-02-29, 2016-03-03, 2016-04-29, 2016-07-26, 2016-10-05, 2016-12-16, "
    "2017-02-01, 2017-02-27, 2017-03-15, 2017-05-01, 2017-06-05, 2017-07-27)",
    "the 10-Qs of 2014-2017 beyond the one quoted: filed after their releases; read for guides, dividends and repurchases"]

# ── the sheet: the 2011-2013 facts, then the new ones ────────────────────────
sheet = copy.deepcopy(base)
sheet["_doc"] = base["_doc"].replace("retro/generators/mpc/gen_mpc.py", "retro/generators/mpc/gen_mpc.py (2011-2013) and gen_mpc_1417.py (2014-2017)")
sheet["sources"] = SOURCES
for k, new in (("history_vintages", vint), ("prints", prints), ("dividends", dividends), ("buyback_programs", programs), ("deals", deals),
               ("theme_reads", theme_reads), ("splits", splits), ("adds_nothing", adds)):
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
ck = A.checklist or os.path.join(SP, "checklist_mpc_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print("year-ago quarters a release shows differently from their first print:\n  " + "\n  ".join(recasts))
print(f"{out}: {len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints; {ck}: "
      f"{sum(len(set(v)) for v in CHECK.values())} strings")
