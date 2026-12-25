#!/usr/bin/env python3
"""
Extend retro/facts/AIG.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is unchanged.

    git show 2c854ac295:retro/facts/AIG.json > <sheet0821>
    python3 -I retro/generators/aig/gen_aig_2022.py --filings <dir> --facts-in <sheet0821> [--out retro/facts/AIG.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 5272 <dir>
    python3 retro/tools/edgar.py fetch 5272 <dir> --from 2022-01-01 --to 2026-12-25 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A

Same discipline as the earlier AIG generators, whose Filing reader it uses: every figure from its own labelled row (kept in the fact),
every rate computed here and again by the builder, every quotation asserted in its own filing and written to <dir>/checklist_aig_2022.json
for retro/tools/verbatim.py. The nine months of 2021 come from the rows of the Q3 2021 print already in the sheet.

Rules (retro/README.md, "AIG 2022-2026"; decided before any 2022-2026 model was built or scored):
  - EPS: diluted EPS from continuing operations, GAAP, each year from the latest filing that reports it (the section's rule);
    'adjusted after-tax income' stays display only (it also removes realized gains and losses and hedging effects, which recur);
  - every year is tested for one-offs net of all the listed items: 2021 to 2025 are all kept;
  - Corebridge (Life and Retirement) leaves continuing operations with the 8-K of 2024-06-24, which recasts 2023 and its quarters: a
    vintage of its own; 2022 follows with the FY2024 10-K; no filing recasts 2021; the pro forma 8-K of 2024-06-13 is not used;
  - a quarter counts from the first filing with its consolidated revenues, the 10-Q or 10-K, whenever that is after the release's day;
  - every release of the range prints the earlier year first; the column heads of each are asserted;
  - a fourth quarter is the year less the nine months, with EPS and shares from the release;
  - the kind is CYCLICAL from the first 10-K whose risk factors call AIG's markets 'historically cyclical' (FY2023; the CB and PGR rule);
  - the Investor Day targets of 2025-03-31 are recorded, not encoded; sales, authorizations and stakes are 'capital' text.
"""
import argparse
import importlib.util
import json
import os
import re

_s = importlib.util.spec_from_file_location("gen_aig_2018", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_aig_2018.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
G, g = H.G, H.g
norm, num, pct, r1, derived, CHECK = g.norm, g.num, g.pct, g.r1, g.derived, g.CHECK

AFTER = "accepted {} ET, after the close: the next trading day"
DAY = "accepted {} ET, during market hours"
OPEN = "accepted {} ET, before the open"
REL, Q, K_ = "AIG {} results release (8-K, exhibit 99.1)", "AIG {} 10-Q", "AIG FY{} 10-K"
FIGS, FIGY, ST_ = "the {} insurance figures and book value", "the {} insurance figures, EPS, one-off items and book value", "the {} statement of income"
# id: (accession, folder, main-document glob, published, filed, title, what it supports)
SRC = {
    "AG179": ("0001104659-22-024314", "eightk", "EX-99.1__*", "2022-02-17", AFTER.format("2022-02-16 17:04"), REL.format("Q4 2021"), FIGY.format("Q4 2021")),
    "AG180": ("0001104659-22-024701", "tenk", "10-K__*", "2022-02-17", DAY.format("2022-02-17 15:27"), K_.format(2021), "2019-2021 EPS, revenue and diluted share counts, and the business"),
    "AG181": ("0001104659-22-055284", "eightk", "EX-99.1__*", "2022-05-04", AFTER.format("2022-05-03 16:27"), REL.format("Q1 2022"), FIGS.format("Q1 2022") + "; the repurchase authorization"),
    "AG182": ("0001104659-22-056167", "tenq", "10-Q__*", "2022-05-05", OPEN.format("2022-05-05 08:10"), Q.format("Q1 2022"), ST_.format("Q1 2022")),
    "AG183": ("0001104659-22-087286", "eightk", "EX-99.1__*", "2022-08-09", AFTER.format("2022-08-08 16:37"), REL.format("Q2 2022"), FIGS.format("Q2 2022")),
    "AG184": ("0000005272-22-000021", "tenq", "10-Q__*", "2022-08-09", DAY.format("2022-08-09 10:14"), Q.format("Q2 2022"), ST_.format("Q2 2022")),
    "AG185": ("0001104659-22-101574", "eightk", "8-K__*", "2022-09-21", AFTER.format("2022-09-20 16:25"), "AIG 8-K of 2022-09-20 (Item 1.01)", "the initial public offering of Corebridge"),
    "AG186": ("0001104659-22-113509", "eightk", "EX-99.1__*", "2022-11-02", AFTER.format("2022-11-01 16:26"), REL.format("Q3 2022"), FIGS.format("Q3 2022")),
    "AG187": ("0000005272-22-000027", "tenq", "10-Q__*", "2022-11-03", AFTER.format("2022-11-02 16:30"), Q.format("Q3 2022"), ST_.format("Q3 2022")),
    "AG188": ("0001104659-23-022410", "eightk", "EX-99.1__*", "2023-02-16", AFTER.format("2023-02-15 16:30"), REL.format("Q4 2022"), FIGY.format("Q4 2022")),
    "AG189": ("0000005272-23-000007", "tenk", "10-K__*", "2023-02-17", DAY.format("2023-02-17 13:24"), K_.format(2022), "2020-2022 EPS, revenue and diluted share counts, and the business"),
    "AG190": ("0001104659-23-056045", "eightk", "EX-99.1__*", "2023-05-05", AFTER.format("2023-05-04 16:32"), REL.format("Q1 2023"), FIGS.format("Q1 2023") + "; the $0.36 dividend"),
    "AG191": ("0000005272-23-000023", "tenq", "10-Q__*", "2023-05-08", AFTER.format("2023-05-05 16:36"), Q.format("Q1 2023"), ST_.format("Q1 2023")),
    "AG192": ("0001104659-23-063215", "eightk", "8-K__*", "2023-05-23", AFTER.format("2023-05-22 17:07"), "AIG 8-K of 2023-05-22 (Item 7.01)", "the agreement to sell the Validus reinsurance business"),
    "AG193": ("0000005272-23-000029", "eightk", "EX-99.1__*", "2023-08-02", AFTER.format("2023-08-01 16:21"), REL.format("Q2 2023"), FIGS.format("Q2 2023") + "; the repurchase authorization"),
    "AG194": ("0000005272-23-000033", "tenq", "10-Q__*", "2023-08-02", DAY.format("2023-08-02 12:11"), Q.format("Q2 2023"), ST_.format("Q2 2023")),
    "AG195": ("0000005272-23-000041", "eightk", "EX-99.1__*", "2023-11-02", AFTER.format("2023-11-01 17:01"), REL.format("Q3 2023"), FIGS.format("Q3 2023") + "; the closing of the Validus Re sale"),
    "AG196": ("0000005272-23-000045", "tenq", "10-Q__*", "2023-11-02", DAY.format("2023-11-02 11:35"), Q.format("Q3 2023"), ST_.format("Q3 2023")),
    "AG197": ("0000005272-24-000017", "eightk", "EX-99.1__*", "2024-02-14", AFTER.format("2024-02-13 16:54"), REL.format("Q4 2023"), FIGY.format("Q4 2023")),
    "AG198": ("0000005272-24-000023", "tenk", "10-K__*", "2024-02-14", DAY.format("2024-02-14 15:48"), K_.format(2023), "2021-2023 EPS, revenue and diluted share counts, and the business"),
    "AG199": ("0000005272-24-000047", "eightk", "EX-99.1__*", "2024-05-02", AFTER.format("2024-05-01 16:23"), REL.format("Q1 2024"), FIGS.format("Q1 2024") + "; the $0.40 dividend and the repurchase authorization"),
    "AG200": ("0000005272-24-000051", "tenq", "10-Q__*", "2024-05-02", DAY.format("2024-05-02 15:04"), Q.format("Q1 2024"), ST_.format("Q1 2024")),
    "AG201": ("0001104659-24-062171", "eightk", "8-K__*", "2024-05-16", OPEN.format("2024-05-16 06:01"), "AIG 8-K of 2024-05-16 (Item 1.01)", "the agreement to sell about 20% of Corebridge to Nippon Life"),
    "AG202": ("0000005272-24-000058", "eightk", "8-K__*", "2024-06-10", OPEN.format("2024-06-10 06:30"), "AIG 8-K of 2024-06-10 (Items 1.01 and 7.01)", "the deconsolidation of Corebridge"),
    "AG203": ("0000005272-24-000068", "eightk", "EX-99.1__*", "2024-06-25", AFTER.format("2024-06-24 21:11"), "AIG selected financial information of 2024-06-24 (8-K, exhibit 99.1)", "2023 EPS and revenue with Corebridge as discontinued operations"),
    "AG204": ("0000005272-24-000075", "eightk", "EX-99.1__*", "2024-08-01", AFTER.format("2024-07-31 16:21"), REL.format("Q2 2024"), FIGS.format("Q2 2024")),
    "AG205": ("0000005272-24-000079", "tenq", "10-Q__*", "2024-08-01", DAY.format("2024-08-01 11:04"), Q.format("Q2 2024"), ST_.format("Q2 2024")),
    "AG206": ("0000005272-24-000121", "eightk", "EX-99.1__*", "2024-11-05", AFTER.format("2024-11-04 16:23"), REL.format("Q3 2024"), FIGS.format("Q3 2024")),
    "AG207": ("0000005272-24-000126", "tenq", "10-Q__*", "2024-11-07", DAY.format("2024-11-07 12:02"), Q.format("Q3 2024"), ST_.format("Q3 2024")),
    "AG208": ("0000005272-25-000004", "eightk", "EX-99.1__*", "2025-02-12", AFTER.format("2025-02-11 16:19"), REL.format("Q4 2024"), FIGY.format("Q4 2024") + "; the closing of the Nippon Life sale"),
    "AG209": ("0000005272-25-000012", "tenk", "10-K__*", "2025-02-14", AFTER.format("2025-02-13 16:49"), K_.format(2024), "2022-2024 EPS, revenue and diluted share counts, and the business"),
    "AG210": ("0000005272-25-000017", "eightk", "8-K__*", "2025-03-31", OPEN.format("2025-03-31 06:32"), "AIG 8-K of 2025-03-31 (Items 7.01 and 8.01)", "the repurchase authorization; the Investor Day (its targets recorded, not encoded)"),
    "AG211": ("0000005272-25-000036", "eightk", "EX-99.1__*", "2025-05-02", AFTER.format("2025-05-01 16:19"), REL.format("Q1 2025"), FIGS.format("Q1 2025") + "; the $0.45 dividend"),
    "AG212": ("0000005272-25-000040", "tenq", "10-Q__*", "2025-05-02", DAY.format("2025-05-02 13:49"), Q.format("Q1 2025"), ST_.format("Q1 2025")),
    "AG213": ("0000005272-25-000077", "eightk", "EX-99.1__*", "2025-08-07", AFTER.format("2025-08-06 16:19"), REL.format("Q2 2025"), FIGS.format("Q2 2025")),
    "AG214": ("0000005272-25-000081", "tenq", "10-Q__*", "2025-08-07", DAY.format("2025-08-07 12:39"), Q.format("Q2 2025"), ST_.format("Q2 2025")),
    "AG215": ("0000005272-25-000156", "eightk", "EX-99.1__*", "2025-11-05", AFTER.format("2025-11-04 16:19"), REL.format("Q3 2025"), FIGS.format("Q3 2025") + "; the Convex, Onex and Everest agreements"),
    "AG216": ("0000005272-25-000160", "tenq", "10-Q__*", "2025-11-05", DAY.format("2025-11-05 12:43"), Q.format("Q3 2025"), ST_.format("Q3 2025")),
    "AG217": ("0000005272-26-000014", "eightk", "EX-99.1__*", "2026-02-11", AFTER.format("2026-02-10 16:19"), REL.format("Q4 2025"), FIGY.format("Q4 2025")),
    "AG218": ("0000005272-26-000023", "tenk", "10-K__*", "2026-02-12", DAY.format("2026-02-12 11:44"), K_.format(2025), "2023-2025 EPS, revenue and diluted share counts, and the business"),
    "AG219": ("0000005272-26-000048", "eightk", "EX-99.1__*", "2026-05-01", AFTER.format("2026-04-30 16:17"), REL.format("Q1 2026"), FIGS.format("Q1 2026") + "; the $0.50 dividend and the Convex and Onex stakes"),
    "AG220": ("0000005272-26-000052", "tenq", "10-Q__*", "2026-05-01", DAY.format("2026-05-01 12:44"), Q.format("Q1 2026"), ST_.format("Q1 2026")),
    "AG221": ("0000005272-26-000072", "eightk", "EX-99.1__*", "2026-08-07", AFTER.format("2026-08-06 16:21"), REL.format("Q2 2026"), FIGS.format("Q2 2026") + "; the sale of the last Corebridge shares"),
    "AG222": ("0000005272-26-000076", "tenq", "10-Q__*", "2026-08-07", DAY.format("2026-08-07 11:49"), Q.format("Q2 2026"), ST_.format("Q2 2026")),
    "AG223": ("0000005272-26-000101", "eightk", "EX-99.1__*", "2026-11-04", AFTER.format("2026-11-03 16:24"), REL.format("Q3 2026"), FIGS.format("Q3 2026")),
    "AG224": ("0000005272-26-000104", "tenq", "10-Q__*", "2026-11-04", DAY.format("2026-11-04 12:23"), Q.format("Q3 2026"), ST_.format("Q3 2026")),
}
OLD_IDS = 178                           # AG1 .. AG178 are the 2008-2021 sources
G.SRC = SRC                             # the 2010 reader looks its files up here


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the 2008-2021 fact sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "AIG.json"))
    a = ap.parse_args()
    base = json.load(open(a.facts_in, encoding="utf-8"))
    assert len(base["sources"]) == OLD_IDS and not set(base["sources"]) & set(SRC) and base["prints"][-1]["quarter"] == "Q3 2021"
    g.SRC = G.SRC
    F = {sid: G.Filing(a.filings, sid) for sid in SRC}
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    assert all("2022-01-01" <= pub(s) <= "2026-12-18" for s in SRC)
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5], "url": g.URL.format(nodash=s[0].replace("-", ""), acc=s[0]), "supports": s[6]}
               for sid, s in SRC.items()}
    cells = lambda ln: [num(c) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
    zeros = lambda ln: [0.0 if x is None else x for x in cells(ln)]
    some = lambda ln: [x for x in cells(ln) if x is not None]
    m2 = lambda x: f"${x:,.2f}" if x >= 0 else f"$({-x:,.2f})"
    sg = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    bn = lambda x: f"${x / 1000:.1f} billion"
    PREM, NII = ("Premiums |", "Policy fees |"), ("Total net investment income |",)
    PART = re.compile(r"(Premiums|Policy fees|Total net investment income|Total net realized (gains|losses)( \(losses\))?|Other income( \(loss\))?) \|")

    def revenue_rows(f, n):
        """The first revenue table with n columns: (its lines by component, the index of the total row); the components must add up."""
        for end, x in enumerate(f.lines):
            if not x.startswith("Total revenues |") or len(cells(x)) != n:
                continue
            s0 = max((i for i in range(end) if f.lines[i].startswith("Revenues")), default=0)
            comp = [(ln, zeros(ln)) for ln in f.lines[s0 + 1:end] if PART.match(ln)]
            if end - s0 > 18 or len(comp) not in (4, 5) or any(len(v) != n for _, v in comp):
                continue
            tot = zeros(x)
            assert all(abs(sum(v[k] for _, v in comp) - tot[k]) <= 2 for k in range(n)), (f.sid, "revenue components")
            return comp, end
        raise AssertionError((f.sid, "no revenue table"))

    # ── the five 10-Ks: the three years of each statement of income ──
    TABLES = {"AG180": 2021, "AG189": 2022, "AG198": 2023, "AG209": 2024, "AG218": 2025}
    RECAST = "AG203"
    T, ROWS, GROUPS, SH, CR, NPE_Y, NCI = {}, {}, {}, {}, {}, {}, {}
    label = lambda ln: re.sub(r"^Total n", "N", re.sub(r" \((losses|loss)\)", "", ln.split("|")[0].strip()))
    for sid, y in TABLES.items():
        f, span, rows, t = F[sid], [y, y - 1, y - 2], [], {}
        comp, end = revenue_rows(f, 3)
        assert any(x.endswith(f"| {y} | {y - 1} | {y - 2}") for x in f.lines[end - 18:end]), (sid, "the table's years")

        def put(key, ln):
            v = zeros(ln)
            assert len(v) == 3, (sid, key, ln)
            rows.append(f.quote(ln))
            t[key] = dict(zip(span, v))

        put("rev", f.lines[end])
        prem = [(ln, v) for ln, v in comp if ln.startswith(PREM)]
        assert len(prem) == (2 if y < 2024 else 1)
        rows += [f.quote(ln) for ln, _ in prem]
        t["prem"] = {yy: sum(v[k] for _, v in prem) for k, yy in enumerate(span)}
        put("nii", next(ln for ln, _ in comp if ln.startswith(NII)))
        at = lambda rx, i=end: next(k for k in range(i, i + 50) if re.match(rx, f.lines[k]))
        put("pre", f.lines[at(r"Income( \(loss\))? from continuing operations before income tax")])
        put("tax", f.lines[at(r"Income tax expense( \(benefit\))? \|")])
        put("inc", f.lines[at(r"Income( \(loss\))? from continuing operations \|")])
        d0 = at(r"Diluted:\s*$")
        assert re.match(r"Income( \(loss\))? from continuing operations \|", f.lines[d0 + 1]), f.lines[d0 + 1]
        put("eps", f.lines[d0 + 1])
        nc, dv = (zeros(f.quote(f.lines[at(rx)])) for rx in (r"(Less: )?Net income( \(loss\))?( from continuing operations)? attributable to noncontrolling interests \|", r"Less: Dividends on preferred stock"))
        NCI[sid] = [x + z for x, z in zip(nc if y < 2024 else (0, 0, 0), dv)]          # to common shareholders; Corebridge's minorities are in discontinued operations from the recast on
        i = at(r"Weighted average shares outstanding:", d0)
        assert f.lines[i + 2].startswith("Diluted |")
        SH[sid] = {yy: (round(x / 1e6, 6), f.quote(f.lines[i + 2])) for yy, x in zip(span, zeros(f.lines[i + 2]))}
        T[sid], ROWS[sid], gl = t, rows, []
        for ln, v in comp:
            f.quote(ln)
            gl.append([label(ln), round(v[0] / 1000, 3), r1(pct(v[1], v[0])) if min(v[:2]) > 0 else None])
        assert abs(sum(x[1] for x in gl) - t["rev"][y] / 1000) < 0.004
        GROUPS[sid] = {"groups": gl, "group_rows": [ln for ln, _ in comp], "groups_basis": f"FY{y % 100:02d} total revenues by line (FY{y % 100:02d} growth)"}
        j = next(i for i, x in enumerate(f.lines) if re.match(r"Combined ratio\(\w\) \|", x) and len(some(x)) == 5)      # General Insurance is the first segment table
        CR[sid] = f.quote(f.lines[j]) and cells(f.lines[j])[0]
        k = max(i for i in range(j) if f.lines[i].startswith("Net premiums earned |"))
        assert j - k < 25
        NPE_Y[sid] = (f.quote(f.lines[k]), cells(f.lines[k])[:2])
    assert list(CR.values()) == [95.8, 91.9, 90.6, 91.8, 90.1]
    GI = "General Insurance"
    # what the later 10-Ks change in an earlier year: the insurance accounting standard adopted in 2023, and Corebridge out in 2024
    assert {s: {y: v for y, v in T[s]["eps"].items()} for s in TABLES} == {
        "AG180": {2021: 10.82, 2020: -6.88, 2019: 3.69}, "AG189": {2022: 13.01, 2021: 10.82, 2020: -6.88}, "AG198": {2023: 4.98, 2022: 12.94, 2021: 11.95},
        "AG209": {2024: 4.07, 2023: 3.74, 2022: 3.63}, "AG218": {2025: 5.43, 2024: 4.07, 2023: 3.74}}

    # ── the recast of 2023 with Corebridge as discontinued operations (8-K of 2024-06-24): the page of statements, one line of text ──
    f = F[RECAST]
    order = f.quote("4Q23 3Q23 2Q23 1Q23 Revenues: Premiums $ 5,871 $ 6,031 $ 6,543 $ 6,614 $ 6,376 $ 25,564")          # Q1 2024, the four quarters of 2023, the year 2023
    REC = {"prem": order, "nii": f.quote("Total net investment income 979 909 856 837 844 3,446"), "rgl": f.quote("Total net realized gains (losses) (87) (418) (135) (14) (511) (1,078)"),
           "oth": f.quote("Other income — 4 3 (1) — 6"), "rev": f.quote("Total revenues 6,763 6,526 7,267 7,436 6,709 27,938"),
           "pre": f.quote("Income (loss) from continuing operations before income taxes - AIG as recasted 1,058 479 1,100 886 402 2,867"),
           "tax": f.quote("Income tax (benefit) expense - AIG as recasted 261 (383) 399 45 65 126"), "inc": f.quote("Income from continuing operations - AIG as recasted 797 862 701 841 337 2,741"),
           "eps": f.quote("Income from continuing operations - AIG as recasted 1.13 1.21 0.97 1.14 0.44 3.74")}
    last = {k: num(v.split()[-1]) for k, v in REC.items()}
    assert last["prem"] + last["nii"] + last["rgl"] + last["oth"] == last["rev"]
    T[RECAST] = {k: {2023: last[k]} for k in ("rev", "prem", "nii", "pre", "tax", "inc", "eps")}
    assert all(T["AG209"][k][2023] == last[k] for k in ("rev", "prem", "nii", "pre", "tax", "inc", "eps")), "the FY2024 10-K repeats the recast year"
    ROWS[RECAST], CR[RECAST] = list(REC.values()), CR["AG198"]
    f.quote("Previously reported results for the General Insurance segment were not impacted by the deconsolidation of Corebridge.")
    GROUPS[RECAST] = {"groups": [["Premiums", 25.564, None], ["Net investment income", 3.446, None], ["Net realized gains", -1.078, None], ["Other income", 0.006, None]],
                      "group_rows": [REC[k] for k in ("prem", "nii", "rgl", "oth")], "groups_basis": "FY23 total revenues by line, without Corebridge (no FY22 beside it)"}

    # ── EPS: each new year tested for one-offs net of all the listed items (after tax, $ millions; the lines the ranges before counted) ──
    ONE = re.compile(r"(Changes in uncertain tax positions|Deferred income tax valuation allowance|(\(Gain\) l|L)oss on extinguishment of debt|Net (\(gain\) loss|gain) on divestitures|Non-operating litigation reserves|"
                     r"Pension expense related|Non-operating pension expenses|Integration and transaction costs|Restructuring and other costs|Non-recurring costs|Net impact from elimination of international reporting lag)")

    def listed(sid, first=False):
        """The after-tax column of the twelve-month list for the year reported (the second of the two years; first: the year before)."""
        L = F[sid].lines
        i = max(i for i, x in enumerate(L) if x.startswith("Pre-tax income") and "including noncontrolling interests |" in x)
        e = next(k for k in range(i, i + 45) if L[k].startswith("Adjusted pre-tax income/Adjusted after-tax"))
        assert any(x.startswith("Twelve Months Ended December 31,") for x in L[i - 8:i]), sid
        got = {}
        for ln in L[i:e]:
            if ONE.match(ln):
                c = zeros(F[sid].quote(ln))
                got[label(ln)] = c[len(c) // 2 - 1] if first else c[-1]
        return got

    ITEMS = {2021: listed("AG179"), 2022: listed("AG188"), 2023: listed("AG197"), "2023r": listed("AG208", True), 2024: listed("AG208"), 2025: listed("AG217")}
    L = F["AG209"].lines                            # 2022 without Corebridge: the last year of the FY2024 10-K's own three-year list
    i = next(i for i, x in enumerate(L) if x.startswith("Pre-tax income/net income (loss), including noncontrolling interests |") and len(cells(x)) == 12)
    ITEMS["2022r"] = {label(ln): zeros(F["AG209"].quote(ln))[-1] for ln in L[i:i + 32] if ONE.match(ln)}
    assert len(ITEMS["2022r"]) == 10
    net = {k: sum(v.values()) for k, v in ITEMS.items()}
    assert net == {2021: -1878, 2022: 804, 2023: -780, "2023r": -339, 2024: 381, 2025: 134, "2022r": 631}, net
    inc = {2021: ("AG180", 2021), 2022: ("AG189", 2022), 2023: ("AG198", 2023), "2023r": ("AG209", 2023), "2022r": ("AG209", 2022), "2021r": ("AG198", 2021), 2024: ("AG209", 2024), 2025: ("AG218", 2025)}
    inc = {k: T[s]["inc"][y] - NCI[s][TABLES[s] - y] for k, (s, y) in inc.items()}
    assert inc == {2021: 9359, 2022: 10248, 2023: 3614, "2023r": 2712, "2022r": 2861, "2021r": 10338, 2024: 2678, 2025: 3097}, inc
    net["2021r"] = net[2021]                        # the list of 2021 is not printed again
    for k in inc:                                   # neither under half of, nor more than double, the income without the listed items
        assert 0.5 < inc[k] / (inc[k] + net[k]) < 2, k
    # 2022's gain on the derivative embedded in the Fortitude arrangement: a fair value mark that recurs (2020 to 2023 all have one)
    F["AG188"].quote("Net realized gains on Fortitude Re funds withheld embedded derivative | 603 | 126 | — | 477 | (7,481) | (1,571) | — | (5,910)")
    F["AG179"].quote("Net realized (gains) losses on Fortitude Re funds withheld embedded derivative | 2,645 | 555 | - | 2,090 | 603 | 126 | - | 477")
    F["AG197"].quote("Net realized (gains) losses on Fortitude Re funds withheld embedded derivative | (7,481) | (1,571) | — | (5,910) | 2,007 | 422 | — | 1,585")
    assert inc[2022] / (inc[2022] - 5910) > 2, "counted as a one-off benefit it would exclude the year"
    opn = "the company's 'adjusted after-tax income' also removes realized capital gains and losses and hedging effects, which recur, so it is not used"
    prev = base["history_vintages"][-1]             # the FY2020 10-K's vintage: the years no later 10-K reports
    assert prev["published"] == "2021-02-22" and prev["sources"] == ["AG170"]
    KEPT = {"20" + x[2:4]: x for x in re.split(r"; (?=FY\d\d is kept)", prev["normalization"])[1:]}
    assert sorted(KEPT) == ["2012", "2013", "2014", "2015", "2019"]
    scope = "with Life and Retirement (Corebridge) in it"

    def kept(sid, yy, e):
        """Why a new year is kept, on the scope the vintage reports it."""
        if yy == 2021:
            return (f"FY21 is kept at {m2(e)}{', ' + scope if sid in ('AG203', 'AG209', 'AG218') else ''}: its listed one-off items, mostly a gain on affordable housing properties sold, add {bn(-net[2021])} net "
                    f"after tax to {bn(inc[2021 if sid in ('AG180', 'AG189') else '2021r'])} of income")
        if yy == 2022:
            if sid in ("AG209", "AG218"):
                return f"FY22 is kept at {m2(e)}: its listed one-off items take {bn(net['2022r'])} net after tax from {bn(inc['2022r'])} of income"
            return (f"FY22 is kept at {m2(e)}{', ' + scope if sid == 'AG203' else ''}: its listed one-off items take {bn(net[2022])} net after tax from {bn(inc[2022])} of income; the $5.9 billion after-tax gain on the "
                    "derivative embedded in the Fortitude reinsurance arrangement is a fair value mark, which recurs with either sign, so it is not one of them")
        n, i = (net["2023r"], inc["2023r"]) if yy == 2023 and sid != "AG198" else (net[yy], inc[yy])
        return f"FY{yy % 100} is kept at {m2(e)}: its listed one-off items {'add' if n < 0 else 'take'} {bn(abs(n))} net after tax {'to' if n < 0 else 'from'} {bn(i)} of income"

    F["AG179"].quote("Net (gain) loss on divestitures | 8,525 | 1,610 | - | 6,915 | (3,044) | (650) | - | (2,394)")
    assert "affordable housing" in F["AG179"].flat

    # ── the 10-Ks' words ──
    K = {s: F[s] for s in TABLES}
    AI = re.compile(r"artificial intelligence", re.I)
    for s, q in K.items():
        t_ = re.sub(r"stranded (tax effects|effects related|or disproportionate)", "", q.flat)
        assert not re.search(r"e-commerce|ecommerce|online retail|\bstreaming|cord.cutting|electric vehicle|autonomous|crypto|bitcoin|blockchain|digital asset|\bcloud|GLP-1|semaglutide|obesity|weight.loss", t_, re.I), s
        assert not re.search(r"fossil|decarboni|low.carbon|stranded|energy transition", t_, re.I), s
        assert bool(re.search(r"cyclical", re.sub(r"Consumer (non)?cyclical", "", t_), re.I)) == (TABLES[s] >= 2023), s
        assert AI.search(t_) and bool(re.search(r"generative", t_, re.I)) == (TABLES[s] >= 2024), s
    CLI = {s: K[s].quote(f"climate change presents significant financial implications for {'the insurance industry' if s == 'AG180' else 'AIG' if y < 2024 else 'us'} in areas such as underwriting, claims and investments")
           for s, y in TABLES.items()}
    REGS = "external data, algorithms and artificial intelligence in insurance practices, including underwriting, marketing, and claims practices"
    RISK = "the rapidly developing technology associated with {} and the implementation thereof within our operations, by our third-party vendors and by competitors"
    GEN = {"AG180": f"the FY2021 10-K names artificial intelligence only as something regulators look at ('{K['AG180'].quote(REGS)}')",
           "AG189": f"the FY2022 10-K names artificial intelligence only as something regulators look at ('{K['AG189'].quote(REGS)}')",
           "AG198": f"the FY2023 10-K names artificial intelligence as a matter for regulators and a risk in use ('{K['AG198'].quote(RISK.format('artificial intelligence'))}'), not as a substitute for insurance",
           "AG209": f"the FY2024 10-K names generative artificial intelligence as AIG's own tool ('{K['AG209'].quote('Responsibly scale the use of generative artificial intelligence (AI)')}') and a risk in use, not as a substitute for insurance",
           "AG218": f"the FY2025 10-K names generative artificial intelligence as AIG's own tool and a risk in use ('{K['AG218'].quote('Our development and use of new technology, such as generative artificial intelligence, may present risks.')}'), not as a substitute for insurance"}
    NOTES = {}
    for s, y in TABLES.items():
        no = lambda w: f"the FY{y} 10-K does not mention {w}"
        th = {"ECOMMERCE": no("e-commerce"), "STREAMING": no("streaming"), "ENERGY_TRANSITION": f"the FY{y} 10-K says '{CLI[s]}', and not of stranded reserves",
              "EV": no("electric vehicles"), "CRYPTO": no("cryptocurrencies"), "GENAI": GEN[s]}
        if y >= 2022:                               # the FY2021 10-K is no longer in force when GLP1 goes live
            th["GLP1"] = no("obesity drugs")
        NOTES[s] = {"cloud_note": f"the FY{y} 10-K does not contain the word cloud", "theme_notes": th}
    dur = "the 10-K never calls AIG or its insurance business cyclical, so DURABLE (label only)"
    cyc = {s: K[s].quote(f"the property and casualty insurance markets are historically cyclical and experience periods of relatively strong premium rates followed by periods of increased competition that {v} premium rates down")
           for s, v in (("AG198", "push"), ("AG209", "push"), ("AG218", "drive"))}
    lead = lambda s: K[s].quote("is a leading global insurance organization serving customers in approximately 70 countries and jurisdictions.")
    three = {s: K[s].quote(x) for s, x in (("AG180", "AIG reports the results of its businesses through three segments – General Insurance, Life and Retirement and Other Operations."),
                                           ("AG189", "AIG reports the results of its businesses through three segments – General Insurance, Life and Retirement and Other Operations."),
                                           ("AG198", "AIG reports the results of its businesses through three segments – General Insurance, Life and Retirement and Other Operations."),
                                           ("AG209", "AIG has three reportable segments: North America Commercial, International Commercial and Global Personal."),
                                           ("AG218", "AIG has three reportable segments, North America Commercial, International Commercial and Global Personal."))}
    cat = K["AG180"].quote("we incurred pre-tax catastrophe losses of $1.4 billion in 2021")
    CY = lambda s: f"'{cyc[s]}' (Item 1A), so CYCLICAL (label only)"
    WHY = {"AG180": f"AIG '{lead('AG180')}' (FY2021 10-K, Note 1); '{three['AG180']}' (Item 7); '{cat}' (Item 1A); {dur}",
           "AG189": f"AIG '{lead('AG189')}' (FY2022 10-K, Note 1); '{three['AG189']}' (Item 7); {dur}",
           "AG198": f"'{three['AG198']}' (FY2023 10-K, Item 7); {CY('AG198')}",
           "AG209": f"'{three['AG209']}' (FY2024 10-K, Note 1); {CY('AG209')}",
           "AG218": f"'{three['AG218']}' (FY2025 10-K, Note 1); {CY('AG218')}"}
    WHY[RECAST] = (f"{CY('AG198').replace('Item 1A', 'FY2023 10-K, Item 1A')}; from the 8-K of June 24, 2024 "
                   f"'{F[RECAST].quote('income(loss) from continuing operations solely represents the results of the remaining operations of AIG.')}'")
    NOTES[RECAST] = NOTES["AG198"]
    LR, NOLR = "insurance: General Insurance and Life and Retirement", "insurance: General Insurance"
    BV = {"AG180": 79.97, "AG189": 53.83, "AG198": 65.14, RECAST: 65.14, "AG209": 70.16, "AG218": 76.44}
    YEAR = {**TABLES, RECAST: 2023}
    ORDER = sorted(YEAR, key=pub)
    assert ORDER.index(RECAST) == 3
    name = {**{s: f"the FY{y} 10-K" for s, y in TABLES.items()}, RECAST: "the 8-K of 2024-06-24"}
    OLDNAME = {"AG170": "the FY2020 10-K", "AG159": "the FY2019 10-K", "AG149": "the FY2018 10-K", "AG138": "the FY2017 10-K", "AG129": "the FY2016 10-K"}

    def vintage(sid):
        y, order, t = YEAR[sid], ORDER[:ORDER.index(sid) + 1], T[sid]
        years = [str(k) for k in range(y - 9, y + 1)]
        excl = {k: v for k, v in prev["eps_excluded"].items() if k in years}
        eps, es, ep, rev, rs, sh, ss, sp, sr = ({} for _ in range(9))
        for k in years:
            s = next((s for s in reversed(order) if int(k) in T[s]["eps"]), None)
            if s:
                es[k], ep[k], rev[k], rs[k] = s, pub(s), round(T[s]["rev"][int(k)] / 1000, 3), s
            else:
                es[k], ep[k], rev[k], rs[k] = (prev[x][k] for x in ("eps_sources", "eps_published", "revenue_usd_b", "revenue_sources"))
            if k not in excl:
                eps[k] = T[s]["eps"][int(k)] if s else prev["eps_normalized"][k]
            s = next((s for s in reversed(order) if s in SH and int(k) in SH[s]), None)
            if s:
                sh[k], sr[k], ss[k], sp[k] = *SH[s][int(k)], s, pub(s)
            else:
                sh[k], sr[k], ss[k], sp[k] = (prev[x][k] for x in ("diluted_shares_m", "shares_rows", "shares_sources", "shares_published"))
        lbl, runs = f"FY{y % 100:02d}", []
        for k in reversed(years):                   # which filing each year comes from, the newest first
            n = name.get(es[k]) or OLDNAME[es[k]]
            if runs and runs[-1][0] == n:
                runs[-1][1].append(k)
            else:
                runs.append([n, [k]])
        sc = ", ".join(f"{ks[-1]}-{ks[0]} from {n}" if len(ks) > 1 else f"{ks[0]} from {n}" for n, ks in runs)
        why = [KEPT[k] if k in KEPT else kept(sid, int(k), eps[k]) for k in years if k in eps]
        if y >= 2023 and sid != "AG198":
            why.insert(0, f"Corebridge is in discontinued operations in the figures {'of 2023' if sid == RECAST else 'from 2022 on'} and still inside those of {2022 if sid == RECAST else 2021} and before, which no filing to date recasts")
        two = y - 1 in t["rev"]
        v = {"published": pub(sid), "sources": [sid], "company": "American International Group, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": es, "eps_published": ep, "eps_excluded": excl, "eps_first_excluded": {},
             "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss, "shares_published": sp, "shares_rows": sr,
             "margin_signal_name": "Pre-tax margin change", "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income (loss) from continuing operations before income taxes {sg(t['pre'][y])} / total revenues {sg(t['rev'][y])} ({SRC[sid][5]})",
             "prev_fy_combined_ratio": CR[sid], "gi_name": GI, "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])) if two else None,
             "prev_fy_npe_growth": r1(pct(t["prem"][y - 1], t["prem"][y])) if two else None,
             "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income taxes {sg(t['tax'][y])} on pre-tax {sg(t['pre'][y])}, as published",
             "pe_window_start": None, "fiscal_year": "years ended December 31", "dividend_annual": 0.0, "rows": ROWS[sid],
             "business_line": LR if sid in ORDER[:3] else NOLR, "kind": "DURABLE" if y < 2023 else "CYCLICAL",
             "why": WHY[sid], "book_value_ps": BV[sid], **GROUPS[sid],
             "normalization": "; ".join(["diluted EPS from continuing operations before the cumulative effect of accounting changes, GAAP, each year from the latest filing that reports it "
                                         f"({sc})", opn, *why]), **NOTES[sid]}
        if not two:
            v["prev_fy_growth_note"] = "n/r (the recast gives no FY22 beside it)"
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        return v

    vs = [vintage(s) for s in ORDER]
    assert [sorted(v["eps_normalized"]) for v in vs] == [["2012", "2013", "2014", "2015", "2019", "2021"], ["2013", "2014", "2015", "2019", "2021", "2022"], ["2014", "2015", "2019", "2021", "2022", "2023"],
                                                         ["2014", "2015", "2019", "2021", "2022", "2023"], ["2015", "2019", "2021", "2022", "2023", "2024"], ["2019", "2021", "2022", "2023", "2024", "2025"]]
    assert vs[2]["eps_normalized"]["2023"] == 4.98 and vs[3]["eps_normalized"] == {**vs[2]["eps_normalized"], "2023": 3.74}

    # ── the prints ──
    prints, ST = [], {}
    r21 = base["prints"][-1]["rows"]               # the nine months of 2021, as the Q3 2021 10-Q printed them
    row21 = lambda *labs: ([x for lab in labs for x in r21["statement"] if x.startswith(lab)], [sum(cells(next(x for x in r21["statement"] if x.startswith(lab)))[k] for lab in labs) for k in range(4)])
    ST[(2021, 3)] = {"npe": row21(*PREM), "nii": row21(*NII), "rev": row21("Total revenues |"), "pre": row21("Income (loss) from continuing operations before income tax")}
    NPE9 = {2021: (r21["segment"], cells(r21["segment"][0])[3:5])}
    MARKS = "realized capital gains and losses and the fair value marks"
    pc = lambda x: "no value over a negative base" if x is None else f"{x:+.1f}%"

    def statement(sid, n, y):
        f = F[sid]
        comp, end = revenue_rows(f, n)
        assert any(re.search(rf"\| {y} \| {y - 1}$" if n == 2 else rf"\| {y} \| {y - 1} \| {y} \| {y - 1}$", x) for x in f.lines[end - 18:end]), (sid, "the statement's years")
        pick = lambda heads: [(f.quote(ln), v) for ln, v in comp if ln.startswith(heads)]
        rn = lambda ln: (f.quote(ln), zeros(ln))
        pr, (nii,) = pick(PREM), pick(NII)
        pre = rn(next(x for x in f.lines[end:end + 30] if re.match(r"Income( \(loss\))?( from continuing operations)? before income tax", x)))
        w = next(i for i in range(end, end + 60) if f.lines[i].startswith("Weighted average shares outstanding"))
        d = next(i for i in range(end, w) if re.match(r"Diluted", f.lines[i]))
        eps = rn(f.lines[d] if "|" in f.lines[d] else f.lines[d + 1])                      # without discontinued operations (2026) the line is net income's
        shs = rn(f.lines[w + 2])
        assert ("from continuing operations" in eps[0]) == (y < 2026) and shs[0].startswith("Diluted") and len(pr) == (2 if (y, n) in ((2024, 2),) or y < 2024 else 1), sid
        out = {"npe": ([x[0] for x in pr], [sum(x[1][k] for x in pr) for k in range(n)]), "nii": ([nii[0]], nii[1]), "rev": ([f.quote(f.lines[end])], zeros(f.lines[end])),
               "pre": ([pre[0]], pre[1]), "eps": ([eps[0]], eps[1]), "shs": ([shs[0]], shs[1])}
        assert all(len(v[1]) == n for v in out.values()), (sid, out)
        return out

    RESTATED = {"Q1 2023": 69.95, "Q2 2023": 58.64, "Q3 2023": 52.76, "Q4 2023": 55.15}   # year-ago book values restated for the 2023 accounting standard

    def add(q, y, rel, fil, next_print, note=""):
        fr, ff = F[rel], F[fil]
        two = lambda v: [v[1], v[0]]                                        # every release of the range prints the earlier year first
        head = next(x for x in fr.lines if re.match(r"\(\$ (and shares )?in millions, except per (common )?share (amounts|data)\) \|", x))
        assert re.search(rf"\| {y - 1} \| {y}\b", fr.quote(head)), (rel, head)
        ins = next(x for x in fr.lines if re.match(r"\(\$ in millions\) \|", x))
        assert re.search(rf"\| {y - 1} \| {y} \| Change", fr.quote(ins)), (rel, ins)
        find = lambda rx: next((fr.quote(x), some(x)) for x in fr.lines if re.match(rx, x) and len(some(x)) >= 2)
        npw, cr = find(r"Net premiums written \|"), find(r"General Insurance \(GI\) (CR|Combined ratio \(CR\)) \|")
        bv, op = find(r"Book value per (common )?share \|"), find(r"Adjusted after-tax income per diluted share attributable to AIG common shareholders(\*| \(\w\))? \|")
        rows = {"release": [npw[0], cr[0], bv[0], op[0]]}
        npw, cr, bv, op = (two(x[1]) for x in (npw, cr, bv, op))
        if q < 4:
            st = statement(fil, 2 if q == 1 else 4, y)
            ST[(y, q)] = st
            v = {k: st[k][1][:2] for k in st}
            rows["statement"] = [x for k in ("npe", "nii", "rev", "pre", "eps", "shs") for x in st[k][0]]
            basis = "the 10-Q's statement of income"
            j = next(i for i, x in enumerate(ff.lines) if re.match(r"Combined ratio\(\w\) \|", x))     # General Insurance is the first segment table
            assert cells(ff.lines[j])[:2] == cr, (fil, ff.lines[j], cr)
            ln = next(x for x in reversed(ff.lines[j - 25:j]) if x.startswith("Net premiums earned |"))
            c = cells(ln)
            npe = ([ff.quote(ln)], c[:2])
            if q == 3:
                NPE9[y] = ([ln], c[3:5])
        else:
            t, st = T[fil], ST[(y, 3)]
            less = lambda k, tk: [t[tk][y] - st[k][1][2], t[tk][y - 1] - st[k][1][3]]
            i = max(i for i, x in enumerate(fr.lines) if x.startswith("Diluted") and "|" not in x and re.match(r"Income( \(loss\))? from continuing operations \|", fr.lines[i + 1]))
            w = next(k for k in range(i, i + 8) if fr.lines[k].startswith("Weighted average shares outstanding"))
            e_, s_ = fr.quote(fr.lines[i + 1]), fr.quote(fr.lines[w + 2])
            assert s_.startswith("Diluted")
            v = {"rev": less("rev", "rev"), "pre": less("pre", "pre"), "eps": two(cells(e_)), "shs": [x * 1e6 for x in two(cells(s_))]}
            rows["release"] += [e_, s_]
            rows["statement"] = [x for k in ("npe", "nii", "rev", "pre") for x in st[k][0]]
            basis = "the 10-K's year less the nine months; EPS and shares from the release"
            v["npe"], v["nii"] = less("npe", "prem"), less("nii", "nii")
            npe = ([NPE_Y[fil][0], *NPE9[y][0]], [NPE_Y[fil][1][k] - NPE9[y][1][k] for k in (0, 1)])
        rows["segment"] = npe[0]
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": (prints or base["prints"])[-1]["raw"]["revenue_m"], "npe_m": v["npe"][0],
               "npe_prior_m": v["npe"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "gi_npw_m": npw[0], "gi_npw_prior_m": npw[1], "gi_npe_m": npe[1][0], "gi_npe_prior_m": npe[1][1], "cr": cr[0], "cr_prior": cr[1], "bvps": bv[0], "bvps_prior": bv[1]}
        d, shares = derived(raw), round(v["shs"][0] / 1e6, 3)
        assert "total revenues |" not in fr.flat.lower(), (rel, "the release prints consolidated revenues")
        published, filed, form = pub(fil), SRC[rel][4], "10-Q" if q < 4 else "10-K"
        if (pub(rel), filed) != (published, SRC[fil][4]):        # the release does not print revenues: the quarter counts from its 10-Q or 10-K
            filed = f"release {SRC[rel][4]}; its {form}, the first filing with the quarter's consolidated revenues, {SRC[fil][4]}"
            n_ = f"the release of {re.search(r'accepted (\S+)', SRC[rel][4]).group(1)} prints no consolidated revenues, so the quarter counts from its {form}"
            note = "; ".join(x for x in (n_, note) if x)
        fees, what = "premiums and policy fees" if len(st["npe"][0]) == 2 else "premiums", " from continuing operations" if y < 2026 else ""
        prints.append({
            "quarter": f"Q{q} {y}", "fy": y, "q": q, "published": published, "source": rel, "extra_sources": [fil], "release": SRC[rel][3], "release_time": filed, "raw": raw, **d,
            "bvps_now": raw["bvps"], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "op_eps_q": op[0], "op_eps_q_prior": op[1], "diluted_shares_m": shares, "next_print": next_print,
            "sales_note": f"total revenues {sg(raw['revenue_m'])} vs {sg(raw['revenue_prior_m'])} a year earlier ({pc(d['sales_pct'])}; {basis}), {MARKS} in",
            "npe_note": f"{fees} {sg(raw['npe_m'])} ({pc(d['npe_pct'])}), net investment income {sg(raw['nii_m'])} ({pc(d['nii_pct'])}); {GI} net premiums written {sg(raw['gi_npw_m'])} ({pc(d['npw_pct'])}), combined ratio {raw['cr']:.1f} vs {raw['cr_prior']:.1f}",
            "eps_note": f"quarter EPS{what} {m2(v['eps'][0])} vs {m2(v['eps'][1])} (diluted); the company's adjusted after-tax figure {m2(op[0])} vs {m2(op[1])}; pre-tax income (loss){what} {sg(raw['pretax_m'])} vs {sg(raw['pretax_prior_m'])}",
            "shares_note": f"{shares:,.1f}M average diluted shares in the quarter; book value per share {m2(raw['bvps'])} vs {m2(raw['bvps_prior'])} a year earlier", "gi_name": GI, "rows": rows,
            "note": "each year-ago figure is this report's own column unless a note says otherwise; the quarter before is as its own report printed it" + (f"; {note}" if note else "")})

    N1, N2, N3, N4 = "Q2 {} earnings (August)", "Q3 {} earnings (early November)", "Q4 {} earnings (February)", "Q1 {} earnings (May)"
    ldti = F["AG191"].quote("LDTI")
    std = f"the year-ago figures are restated for the accounting standard on long-duration insurance contracts adopted on January 1, 2023 ({ldti})"
    disc = "Corebridge, deconsolidated on June 9, 2024, is in discontinued operations in both years; the quarter before, as its own report printed it, still has it in"
    add(4, 2021, "AG179", "AG180", N4.format(2022))
    add(1, 2022, "AG181", "AG182", N1.format(2022))
    add(2, 2022, "AG183", "AG184", N2.format(2022))
    add(3, 2022, "AG186", "AG187", N3.format(2022))
    add(4, 2022, "AG188", "AG189", N4.format(2023))
    add(1, 2023, "AG190", "AG191", N1.format(2023), note=std)
    add(2, 2023, "AG193", "AG194", N2.format(2023), note=std)
    add(3, 2023, "AG195", "AG196", N3.format(2023), note=std)
    add(4, 2023, "AG197", "AG198", N4.format(2024), note=std)
    add(1, 2024, "AG199", "AG200", N1.format(2024))
    add(2, 2024, "AG204", "AG205", N2.format(2024), note=disc)
    add(3, 2024, "AG206", "AG207", N3.format(2024))
    add(4, 2024, "AG208", "AG209", N4.format(2025))
    add(1, 2025, "AG211", "AG212", N1.format(2025))
    add(2, 2025, "AG213", "AG214", N2.format(2025))
    add(3, 2025, "AG215", "AG216", N3.format(2025))
    add(4, 2025, "AG217", "AG218", N4.format(2026))
    add(1, 2026, "AG219", "AG220", N1.format(2026))
    add(2, 2026, "AG221", "AG222", N2.format(2026))
    add(3, 2026, "AG223", "AG224", N3.format(2026))
    assert [p["bvps_now"] for p in prints if p["q"] == 4] == [BV[s] for s in TABLES]
    assert {p["quarter"]: p["eps_q"] for p in prints if p["q"] == 4} == {"Q4 2021": 4.38, "Q4 2022": 0.35, "Q4 2023": 0.12, "Q4 2024": 1.51, "Q4 2025": 1.35}
    by = {p["quarter"]: p for p in base["prints"] + prints}
    for p in prints:                                  # each year-ago book value is the one its own release gave, but for the restated ones
        k = p["raw"]["bvps_prior"]
        assert k == RESTATED.get(p["quarter"], by[f"Q{p['q']} {p['fy'] - 1}"]["bvps_now"]), p["quarter"]
        assert 0.75 < p["raw"]["gi_npe_m"] / p["raw"]["gi_npw_m"] < 1.35, (p["quarter"], "earned against written premiums")

    # ── dividends and capital ──
    D = lambda sid, qd, q: {"published": pub(sid), "quarterly": qd, "source": sid, "note": f"${qd * 4:.2f} a year, ${qd:.2f} a quarter ('{F[sid].quote(q)}')"}
    dividends = [
        D("AG190", 0.36, "The AIG Board of Directors declared a quarterly cash dividend on AIG common stock of $0.36 per share, a 12.5% increase from the prior dividend paid in March 2023 of $0.32 per share."),
        D("AG199", 0.40, "On April 30, 2024, the AIG Board of Directors declared a quarterly cash dividend on AIG common stock of $0.40 per share."),
        D("AG211", 0.45, "On May 1, 2025, the AIG Board of Directors declared a quarterly cash dividend on AIG common stock of $0.45 per share."),
        D("AG219", 0.50, "On April 30, 2026, the AIG Board of Directors declared a quarterly cash dividend on AIG common stock of $0.50 per share, representing an 11% increase from prior quarterly dividends."),
    ]
    rate = {d["source"]: d["quarterly"] for d in dividends}
    now = 0.32
    for p in prints:                                  # every release states the rate in force
        now = rate.get(p["source"], now)
        f = F[p["source"]]
        got = re.findall(r"dividend (?:of|on AIG common stock of) \$(0\.\d\d) per share", f.flat)
        assert got and set(map(float, got)) <= {now}, (p["source"], got, now)
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*["'" + F[sid].quote(q) + "'" for q in qs])}
    capital = [
        C("AG181", "{0}", "On May 3, 2022, the Board of Directors authorized share repurchases of $6.5 billion of AIG Common Stock"),
        C("AG185", "in the initial public offering of Corebridge, the Life and Retirement holding company, AIG sold {0} by an agreement of September 14, 2022", "80,000,000 shares of Corebridge Common Stock at a public offering price of $21.00 per share"),
        C("AG192", "on May 22, 2023 AIG {0}, RenaissanceRe", "has agreed to sell its interests in Validus Holdings, Ltd. and Validus Specialty, LLC to Acquiror"),
        C("AG193", "{0}", "On August 1, AIG Board of Directors increased share repurchase authorization to $7.5 billion"),
        C("AG195", "{0}", "On November 1, 2023, AIG closed the sale of Validus Re."),
        C("AG199", "{0}", "AIG Board of Directors also increased the share repurchase authorization to $10.0 billion effective May 1"),
        C("AG201", "on May 16, 2024 AIG {0} to Nippon Life for {1}", "agreed to sell 121,956,256 shares of Corebridge common stock, representing approximately 20% of the issued and outstanding Corebridge common stock at signing,", "$3,838,012,158.82 in cash"),
        C("AG202", "{0}", "On June 10, 2024, AIG announced that it has met the requirements for the deconsolidation for accounting purposes of Corebridge."),
        C("AG208", "the sale to Nippon Life closed: {0}", "$3.8 billion of proceeds from the sale of a 21.6% ownership stake in Corebridge to Nippon Life and other transactions that have reduced our ownership to 22.7%"),
        C("AG210", "on March 29, 2025 the Board {0}", "authorized the repurchase of up to $7.5 billion of the Company's common stock"),
        C("AG215", "{0} and {1}", "On October 30, AIG announced strategic investments in Convex Group, a privately held global specialty insurer, and Onex Corporation, a global asset manager",
          "On October 27, AIG announced definitive agreements to acquire the renewal rights for a majority of Everest Group’s global retail commercial insurance portfolios"),
        C("AG219", "{0}", "On February 6, AIG completed the acquisition of a 35% equity interest in Convex Group Limited and a 9.9% ownership stake in its majority shareholder Onex Corporation"),
        C("AG221", "{0}", "On May 7, AIG sold its remaining interest in Corebridge Financial, Inc. (Corebridge) for aggregate proceeds of approximately $710 million"),
    ]

    # ── recorded, not encoded ──
    G.SRC = {**SRC, "AG210": (*SRC["AG210"][:2], "EX-99.1__*", *SRC["AG210"][3:])}
    g.SRC = G.SRC
    f = G.Filing(a.filings, "AG210")
    targets = {"source": "AG210", "published": pub("AG210"),
               "quotes": [f.quote("Operating EPS CAGR 20%+ Core Operating ROE 10% - 13% GI Expense Ratio <30% Dividends Per Share CAGR 10%+ (2025-2026) PERFORMANCE METRICS 2025 - 2027F"),
                          f.quote("Operating EPS CAGR refers to the target growth over the three-year period (2025-2027).")],
               "use": "targets over three years for the company's own adjusted EPS, a return on equity and an expense ratio, none for a year's EPS or revenue: not a guide, not encoded"}

    out = json.loads(json.dumps(base))
    out["sources"].update(sources)
    out["history_vintages"] += vs
    out["prints"] += prints
    out["dividends"] += dividends
    out["capital"] += capital
    out["targets_2025"] = targets
    for k, v in base.items():                         # every earlier fact is unchanged
        if isinstance(v, list):
            assert out[k][:len(v)] == v, k
        elif k == "sources":
            assert list(out[k].items())[:len(v)] == list(v.items())
        else:
            assert out[k] == v, k
    for k in ("history_vintages", "prints", "dividends", "capital"):
        d = [x["published"] for x in out[k]]
        assert d == sorted(d), (k, d)
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(CHECK, open(os.path.join(a.filings, "checklist_aig_2022.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(sources)} sources; {sum(map(len, CHECK.values()))} strings to verify")


if __name__ == "__main__":
    main()
