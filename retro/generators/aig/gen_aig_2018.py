#!/usr/bin/env python3
"""
Extend retro/facts/AIG.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

    git show 6fcb792b3e:retro/facts/AIG.json > <sheet0817>
    python3 -I retro/generators/aig/gen_aig_2018.py --filings <dir> --facts-in <sheet0817> [--out retro/facts/AIG.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 5272 <dir>
    python3 retro/tools/edgar.py fetch 5272 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 5272 <dir> --from 2017-11-01 --to 2017-11-30 --forms 10-Q

Same discipline as the earlier AIG generators, whose Filing reader it uses: every figure from its own labelled row (kept in the fact),
every rate computed here and again by the builder, every quotation asserted in its own filing and written to <dir>/checklist_aig_2018.json
for retro/tools/verbatim.py. No filing accepted after 2021-12-31 is opened. The Q3 2017 10-Q (AG135) is read again for its nine months.

Rules (retro/README.md, "AIG 2018-2021"; decided before any 2018-2021 model was built or scored):
  - EPS: diluted EPS from continuing operations, GAAP, each year from the latest filing that reports it (the section's rule);
    'adjusted after-tax income' stays display only (it also removes realized gains and losses and hedging effects, which recur);
  - every year is tested for one-offs net of all the listed items: 2017 (the Tax Act), 2018 (restructuring and integration costs over
    almost no income) and 2020 (the loss on the Fortitude sale) are out as distorted, 2019 is kept;
  - a quarter counts from the first filing with its consolidated revenues, the 10-Q or 10-K, whenever that is after the release's day;
  - the combined ratio is General Insurance's, the segment AIG reports first from the Q4 2017 report on;
  - the FY2020 10-K has no five-year table and no quarterly table: it supplies the three years of its statement of income, and the fourth
    quarter is the year less the nine months, with EPS and shares from the release;
  - the dividend stays $0.32 a quarter in every release; acquisitions, sales and repurchases are 'capital' text.
"""
import argparse
import importlib.util
import json
import os
import re

_s = importlib.util.spec_from_file_location("gen_aig_2014", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_aig_2014.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
G, g = H.G, H.g
norm, num, pct, r1, derived, CHECK = g.norm, g.num, g.pct, g.r1, g.derived, g.CHECK

# id: (accession, folder, main-document glob, published, filed, title, what it supports)
SRC = {
    "AG136": ("0001193125-18-015274", "eightk", "8-K__*", "2018-01-22", "accepted 2018-01-22 07:14 ET, before the open", "AIG 8-K of 2018-01-22 (Item 1.01)", "the agreement to buy Validus"),
    "AG137": ("0001193125-18-036304", "eightk", "EX-99.1__*", "2018-02-09", "accepted 2018-02-08 16:33 ET, after the close: the next trading day", "AIG Q4 2017 results release (8-K, exhibit 99.1)", "the Q4 2017 insurance figures, EPS, one-off items and book value"),
    "AG138": ("0000005272-18-000022", "tenk", "10-K__*", "2018-02-20", "accepted 2018-02-16 16:45 ET, after the close: the next trading day", "AIG FY2017 10-K", "2013-2017 EPS and revenue, the 2015-2017 diluted share counts, the business and the quarterly table"),
    "AG139": ("0001144204-18-024779", "eightk", "EX-99.1__*", "2018-05-03", "accepted 2018-05-02 16:21 ET, after the close: the next trading day", "AIG Q1 2018 results release (8-K, exhibit 99.1)", "the Q1 2018 insurance figures and book value"),
    "AG140": ("0000005272-18-000031", "tenq", "10-Q__*", "2018-05-04", "accepted 2018-05-03 16:08 ET, after the close: the next trading day", "AIG Q1 2018 10-Q", "the Q1 2018 statement of income"),
    "AG141": ("0001144204-18-038772", "eightk", "EX-99.1__*", "2018-07-18", "accepted 2018-07-18 09:19 ET, before the open", "AIG press release of 2018-07-18 (8-K, exhibit 99.1)", "the closing of the Validus acquisition"),
    "AG142": ("0001144204-18-041685", "eightk", "EX-99.1__*", "2018-08-03", "accepted 2018-08-02 16:21 ET, after the close: the next trading day", "AIG Q2 2018 results release (8-K, exhibit 99.1)", "the Q2 2018 insurance figures and book value"),
    "AG143": ("0000005272-18-000037", "tenq", "10-Q__*", "2018-08-03", "accepted 2018-08-03 15:07 ET, during market hours", "AIG Q2 2018 10-Q", "the Q2 2018 statement of income"),
    "AG144": ("0001144204-18-056472", "eightk", "EX-99.1__*", "2018-11-01", "accepted 2018-10-31 16:21 ET, after the close: the next trading day", "AIG Q3 2018 results release (8-K, exhibit 99.1)", "the Q3 2018 insurance figures and book value"),
    "AG145": ("0000005272-18-000043", "tenq", "10-Q__*", "2018-11-02", "accepted 2018-11-02 12:06 ET, during market hours", "AIG Q3 2018 10-Q", "the Q3 2018 statement of income"),
    "AG146": ("0001144204-18-059699", "eightk", "EX-99.1__*", "2018-11-14", "accepted 2018-11-14 12:02 ET, during market hours", "AIG and Carlyle press release of 2018-11-14 (8-K, exhibit 99.1)", "the sale of 19.9% of Fortitude"),
    "AG147": ("0001144204-18-063258", "eightk", "EX-99.1__*", "2018-12-06", "accepted 2018-12-06 08:19 ET, before the open", "AIG remarks at a conference on 2018-12-05 (8-K, exhibit 99.1)", "the investment income expected for 2018 and 2019 (recorded, not encoded)"),
    "AG148": ("0001144204-19-007284", "eightk", "EX-99.1__*", "2019-02-14", "accepted 2019-02-13 16:53 ET, after the close: the next trading day", "AIG Q4 2018 results release (8-K, exhibit 99.1)", "the Q4 2018 insurance figures, EPS, one-off items and book value; the repurchase authorization"),
    "AG149": ("0000005272-19-000023", "tenk", "10-K__*", "2019-02-15", "accepted 2019-02-15 13:22 ET, during market hours", "AIG FY2018 10-K", "2014-2018 EPS and revenue, the 2016-2018 diluted share counts, the business and the quarterly table"),
    "AG150": ("0001144204-19-013931", "eightk", "8-K__*", "2019-03-14", "accepted 2019-03-14 14:48 ET, during market hours", "AIG 8-K of 2019-03-14 (Item 3.03)", "the Series A preferred stock"),
    "AG151": ("0001144204-19-023908", "eightk", "EX-99.1__*", "2019-05-07", "accepted 2019-05-06 16:24 ET, after the close: the next trading day", "AIG Q1 2019 results release (8-K, exhibit 99.1)", "the Q1 2019 insurance figures and book value"),
    "AG152": ("0000005272-19-000031", "tenq", "10-Q__*", "2019-05-07", "accepted 2019-05-07 14:29 ET, during market hours", "AIG Q1 2019 10-Q", "the Q1 2019 statement of income"),
    "AG153": ("0001144204-19-038246", "eightk", "EX-99.1__*", "2019-08-08", "accepted 2019-08-07 17:26 ET, after the close: the next trading day", "AIG Q2 2019 results release (8-K, exhibit 99.1)", "the Q2 2019 insurance figures and book value"),
    "AG154": ("0000005272-19-000047", "tenq", "10-Q__*", "2019-08-08", "accepted 2019-08-08 15:24 ET, during market hours", "AIG Q2 2019 10-Q", "the Q2 2019 statement of income"),
    "AG155": ("0001104659-19-058640", "eightk", "EX-99.1__*", "2019-11-01", "accepted 2019-11-01 06:47 ET, before the open", "AIG Q3 2019 results release (8-K, exhibit 99.1)", "the Q3 2019 insurance figures and book value"),
    "AG156": ("0000005272-19-000054", "tenq", "10-Q__*", "2019-11-01", "accepted 2019-11-01 10:14 ET, during market hours", "AIG Q3 2019 10-Q", "the Q3 2019 statement of income"),
    "AG157": ("0001104659-19-067099", "eightk", "8-K__*", "2019-11-26", "accepted 2019-11-25 17:16 ET, after the close: the next trading day", "AIG 8-K of 2019-11-25 (Item 1.01)", "the agreement to sell most of Fortitude"),
    "AG158": ("0001104659-20-019671", "eightk", "EX-99.1__*", "2020-02-13", "accepted 2020-02-13 06:50 ET, before the open", "AIG Q4 2019 results release (8-K, exhibit 99.1)", "the Q4 2019 insurance figures, EPS, one-off items and book value"),
    "AG159": ("0001104659-20-023889", "tenk", "10-K__*", "2020-02-24", "accepted 2020-02-21 16:26 ET, after the close: the next trading day", "AIG FY2019 10-K", "2015-2019 EPS and revenue, the 2017-2019 diluted share counts, the business and the quarterly table"),
    "AG160": ("0001104659-20-024453", "eightk", "8-K__*", "2020-02-25", "accepted 2020-02-25 06:53 ET, before the open", "AIG 8-K of 2020-02-25 (Item 8.01)", "the accelerated share repurchase"),
    "AG161": ("0001104659-20-056215", "eightk", "EX-99.1__*", "2020-05-05", "accepted 2020-05-04 16:26 ET, after the close: the next trading day", "AIG Q1 2020 results release (8-K, exhibit 99.1)", "the Q1 2020 insurance figures and book value"),
    "AG162": ("0001104659-20-056631", "tenq", "10-Q__*", "2020-05-05", "accepted 2020-05-05 10:16 ET, during market hours", "AIG Q1 2020 10-Q", "the Q1 2020 statement of income"),
    "AG163": ("0001104659-20-069206", "eightk", "8-K__*", "2020-06-03", "accepted 2020-06-03 06:30 ET, before the open", "AIG 8-K of 2020-06-02 (Item 2.01)", "the closing of the Fortitude sale"),
    "AG164": ("0001104659-20-089692", "eightk", "EX-99.1__*", "2020-08-04", "accepted 2020-08-03 17:01 ET, after the close: the next trading day", "AIG Q2 2020 results release (8-K, exhibit 99.1)", "the Q2 2020 insurance figures and book value"),
    "AG165": ("0001104659-20-090177", "tenq", "10-Q__*", "2020-08-04", "accepted 2020-08-04 14:07 ET, during market hours", "AIG Q2 2020 10-Q", "the Q2 2020 statement of income"),
    "AG166": ("0001104659-20-118179", "eightk", "8-K__*", "2020-10-27", "accepted 2020-10-26 16:29 ET, after the close: the next trading day", "AIG 8-K of 2020-10-26 (Item 8.01)", "the intention to separate Life and Retirement"),
    "AG167": ("0001104659-20-121833", "eightk", "EX-99.1__*", "2020-11-06", "accepted 2020-11-05 16:31 ET, after the close: the next trading day", "AIG Q3 2020 results release (8-K, exhibit 99.1)", "the Q3 2020 insurance figures and book value"),
    "AG168": ("0001104659-20-122282", "tenq", "10-Q__*", "2020-11-06", "accepted 2020-11-06 11:29 ET, during market hours", "AIG Q3 2020 10-Q", "the Q3 2020 statement of income"),
    "AG169": ("0001104659-21-024093", "eightk", "EX-99.1__*", "2021-02-17", "accepted 2021-02-16 16:27 ET, after the close: the next trading day", "AIG Q4 2020 results release (8-K, exhibit 99.1)", "the Q4 2020 insurance figures, EPS, one-off items and book value"),
    "AG170": ("0001104659-21-025742", "tenk", "10-K__*", "2021-02-22", "accepted 2021-02-19 16:05 ET, after the close: the next trading day", "AIG FY2020 10-K", "2018-2020 EPS, revenue and diluted share counts, and the business"),
    "AG171": ("0001104659-21-062438", "eightk", "EX-99.1__*", "2021-05-07", "accepted 2021-05-06 16:30 ET, after the close: the next trading day", "AIG Q1 2021 results release (8-K, exhibit 99.1)", "the Q1 2021 insurance figures and book value"),
    "AG172": ("0001104659-21-062977", "tenq", "10-Q__*", "2021-05-07", "accepted 2021-05-07 13:24 ET, during market hours", "AIG Q1 2021 10-Q", "the Q1 2021 statement of income"),
    "AG173": ("0001104659-21-092125", "eightk", "8-K__*", "2021-07-15", "accepted 2021-07-14 16:29 ET, after the close: the next trading day", "AIG 8-K of 2021-07-14 (Item 1.01)", "the agreements with Blackstone"),
    "AG174": ("0001104659-21-100804", "eightk", "EX-99.1__*", "2021-08-06", "accepted 2021-08-05 16:39 ET, after the close: the next trading day", "AIG Q2 2021 results release (8-K, exhibit 99.1)", "the Q2 2021 insurance figures and book value; the repurchase authorization"),
    "AG175": ("0001104659-21-101301", "tenq", "10-Q__*", "2021-08-06", "accepted 2021-08-06 12:37 ET, during market hours", "AIG Q2 2021 10-Q", "the Q2 2021 statement of income"),
    "AG176": ("0001104659-21-133068", "eightk", "8-K__*", "2021-11-03", "accepted 2021-11-02 16:39 ET, after the close: the next trading day", "AIG 8-K of 2021-11-02 (Item 8.01)", "the closing of the sale of 9.9% of Life and Retirement"),
    "AG177": ("0001104659-21-134483", "eightk", "EX-99.1__*", "2021-11-05", "accepted 2021-11-04 17:01 ET, after the close: the next trading day", "AIG Q3 2021 results release (8-K, exhibit 99.1)", "the Q3 2021 insurance figures and book value"),
    "AG178": ("0001104659-21-134956", "tenq", "10-Q__*", "2021-11-05", "accepted 2021-11-05 14:54 ET, during market hours", "AIG Q3 2021 10-Q", "the Q3 2021 statement of income"),
}
OLD_IDS = 135                           # AG1 .. AG135 are the 2008-2017 sources
G.SRC = {**SRC, "AG135": H.SRC["AG135"]}   # the 2010 reader looks its files up here


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the 2008-2017 fact sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "AIG.json"))
    a = ap.parse_args()
    base = json.load(open(a.facts_in, encoding="utf-8"))
    assert len(base["sources"]) == OLD_IDS and not set(base["sources"]) & set(SRC) and base["prints"][-1]["quarter"] == "Q3 2017"
    g.SRC = G.SRC
    F = {sid: G.Filing(a.filings, sid) for sid in G.SRC}
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    assert all("2018-01-01" <= pub(s) <= "2021-12-31" for s in SRC)
    sources = {sid: {"published": s[3], "filed": s[4], "title": s[5], "url": g.URL.format(nodash=s[0].replace("-", ""), acc=s[0]), "supports": s[6]}
               for sid, s in SRC.items()}
    cells = lambda ln: [num(c) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]
    zeros = lambda ln: [0.0 if x is None else x for x in cells(ln)]
    m2 = lambda x: f"${x:,.2f}" if x >= 0 else f"$({-x:,.2f})"
    sg = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    NII = ("Net investment income |", "Total net investment income |")
    PARTS = ("Premiums |", "Policy fees |", *NII, "Net realized capital gains (losses) |", "Net realized capital gains |", "Net realized capital losses |",
             "Net realized gains |", "Total net realized capital gains (losses) |", "Total net realized capital losses |", "Total net realized capital gains |", "Total net realized gains (losses) |", "Aircraft leasing revenue |", "Other income |")

    def revenue_rows(f, n, start=0):
        """The first revenue table with n columns: (its lines by component, the index of the total row); the components must add up."""
        for end in range(start, len(f.lines)):
            if not f.lines[end].startswith("Total revenues |") or len(cells(f.lines[end])) != n:
                continue
            s0 = max((i for i in range(end) if f.lines[i].startswith("Revenues")), default=0)
            comp = [(ln, zeros(ln)) for ln in f.lines[s0 + 1:end] if ln.startswith(PARTS)]
            tot = zeros(f.lines[end])
            if end - s0 > 18 or len(comp) not in (5, 6) or any(len(v) != n for _, v in comp):
                continue
            assert all(abs(sum(v[k] for _, v in comp) - tot[k]) <= 2 for k in range(n)), (f.sid, "revenue components")
            return comp, end
        raise AssertionError((f.sid, "no revenue table"))

    # ── the annual tables of the four 10-Ks: five years, then the three of the statement of income (Item 6 of the FY2020 10-K is empty) ──
    TABLES = {"AG138": 2017, "AG149": 2018, "AG159": 2019, "AG170": 2020}
    F["AG170"].quote("ITEM 6 | Selected Financial Data Not applicable.")
    T, ROWS, GROUPS, SH, CR, NPE_Y = {}, {}, {}, {}, {}, {}
    for sid, y in TABLES.items():
        f, n = F[sid], 5 if y < 2020 else 3
        span, rows, t = list(range(y, y - n, -1)), [], {}
        comp, end = revenue_rows(f, n)
        assert any(re.search(r"\| " + r" \| ".join(str(k) for k in span), x) for x in f.lines[end - 18:end]), (sid, "the table's years")

        def put(key, ln):
            v = zeros(ln)
            assert len(v) == n, (sid, key, ln)
            rows.append(f.quote(ln))
            t[key] = dict(zip(span, v))

        put("rev", f.lines[end])
        prem = [(ln, v) for ln, v in comp if ln.startswith(("Premiums |", "Policy fees |"))]
        assert len(prem) == 2
        rows += [f.quote(ln) for ln, _ in prem]
        t["prem"] = {yy: sum(v[k] for _, v in prem) for k, yy in enumerate(span)}
        put("nii", next(ln for ln, _ in comp if ln.startswith(NII)))
        at = lambda rx, i=end: next(k for k in range(i, i + 70) if re.match(rx, f.lines[k]))
        put("pre", f.lines[at(r"Income \(loss\) from continuing operations before income tax")])
        put("tax", f.lines[at(r"Income tax expense( \(benefit\))? \|")])
        put("inc", f.lines[at(r"Income \(loss\) from continuing operations \|")])
        d0 = at(r"Diluted:?\s*$")
        assert re.match(r"Income \(loss\) from continuing operations \|", f.lines[d0 + 1]), f.lines[d0 + 1]
        put("eps", f.lines[d0 + 1])
        T[sid], ROWS[sid], gl = t, rows, []
        for ln, v in comp:
            f.quote(ln)
            if v[0] == 0:                       # a line without revenue in the year (aircraft leasing, sold in 2014)
                continue
            gl.append([re.sub(r"^Total n", "N", re.sub(r" \((losses|loss)\)", "", ln.split("|")[0].strip())), round(v[0] / 1000, 3), r1(pct(v[1], v[0])) if min(v[:2]) > 0 else None])
        assert abs(sum(x[1] for x in gl) - t["rev"][y] / 1000) < 0.004
        GROUPS[sid] = {"groups": gl, "group_rows": [ln for ln, _ in comp], "groups_basis": f"FY{y % 100:02d} total revenues by line (FY{y % 100:02d} growth)"}
        i = next(i for i, x in enumerate(f.lines) if x.startswith("Weighted average shares outstanding:") and len(zeros(f.lines[i + 2])) == 3)
        assert f.lines[i + 2].startswith("Diluted |")
        SH[sid] = {yy: (round(x / 1e6, 6), f.quote(f.lines[i + 2])) for yy, x in zip((y, y - 1, y - 2), zeros(f.lines[i + 2]))}
        j = next(i for i, x in enumerate(f.lines) if re.match(r"Combined ratio\(\w\) \|", x) and len([z for z in cells(x) if z is not None]) == 5)
        CR[sid] = f.quote(f.lines[j]) and cells(f.lines[j])[0]
        k = max(i for i in range(j) if f.lines[i].startswith("Net premiums earned |"))
        assert j - k < 20
        NPE_Y[sid] = (f.quote(f.lines[k]), cells(f.lines[k])[:2])
    assert list(CR.values()) == [117.3, 111.4, 99.6, 104.3]
    GI = "General Insurance"

    # ── EPS: the readings, each new year tested for one-offs net of all the listed items (after tax, $ millions) ──
    prev = base["history_vintages"][-1]             # the FY2016 10-K's vintage: the years no later 10-K reports
    assert prev["published"] == "2017-02-24" and prev["sources"] == ["AG129"]

    def items(sid, want, rows_):
        """The after-tax column of the release's own twelve-month list, for the year the release reports."""
        tot = 0
        for ln, col in rows_:
            tot += zeros(F[sid].quote(ln))[col]
        assert tot == want, (sid, tot, want)
        return tot

    n17 = items("AG137", 7411, [(x, 2) for x in (
        "Changes in uncertain tax positions and other tax adjustments | — | (488) | 488 | — | 63 | (63)", "Deferred income tax valuation allowance charges | — | (43) | 43 | — | (83) | 83",
        "Impact of Tax Act | — | (6,687) | 6,687 | — | — | —", "(Gain) loss on extinguishment of debt | (5) | (2) | (3) | 74 | 26 | 48", "Income from divested businesses | (68) | (41) | (27) | (545) | (309) | (236)",
        "Non-operating litigation reserves and settlements | (129) | (45) | (84) | (41) | (14) | (27)", "Pension expense related to a one-time lump sum payment to former employees | 60 | 21 | 39 | 147 | 51 | 96",
        "Restructuring and other costs | 413 | 145 | 268 | 694 | 243 | 451")])
    n18 = items("AG148", 470, [(x, 2) for x in (
        "Changes in uncertain tax positions and other tax adjustments | - | (48) | 48 | - | (488) | 488", "Deferred income tax valuation allowance charges | - | (21) | 21 | - | (43) | 43",
        "(Gain) loss on extinguishment of debt | 7 | 1 | 6 | (5) | (2) | (3)", "Income from divested businesses | (38) | (8) | (30) | (68) | (41) | (27)",
        "Non-operating litigation reserves and settlements | 19 | 4 | 15 | (129) | (45) | (84)", "Integration and transaction costs associated with acquired businesses | 124 | 26 | 98 | - | - | -",
        "Restructuring and other costs | 395 | 83 | 312 | 413 | 145 | 268")])
    n19 = items("AG158", 277, [(x, 3) for x in (
        "Changes in uncertain tax positions and other tax adjustments | - | (30) | - | 30 | - | (48) | - | 48", "Deferred income tax valuation allowance (releases) charges | - | 43 | - | (43) | - | (21) | - | 21",
        "Loss on extinguishment of debt | 32 | 7 | - | 25 | 7 | 1 | - | 6", "(Income) loss from divested businesses | 75 | 9 | - | 66 | (38) | (8) | - | (30)",
        "Non-operating litigation reserves and settlements | (2) | - | - | (2) | 19 | 4 | - | 15", "Integration and transaction costs associated with acquired businesses | 24 | 5 | - | 19 | 124 | 26 | - | 98",
        "Restructuring and other costs | 218 | 46 | - | 172 | 395 | 83 | - | 312", "Professional fees related to regulatory or accounting changes | 12 | 2 | - | 10 | - | - | - | -")])
    n20 = items("AG169", 7115, [(x, 3) for x in (
        "Changes in uncertain tax positions and other tax adjustments(a) | - | 132 | - | (132) | - | (30) | - | 30", "Deferred income tax valuation allowance releases(b) | - | 65 | - | (65) | - | 43 | - | (43)",
        "Loss on extinguishment of debt | 12 | 2 | - | 10 | 32 | 7 | - | 25", "Loss from divested businesses | 8,525 | 1,610 | - | 6,915 | 75 | 9 | - | 66",
        "Non-operating litigation reserves and settlements | (21) | (4) | - | (17) | (2) | - | - | (2)", "Integration and transaction costs associated with acquiring or divesting businesses | 12 | 3 | - | 9 | 24 | 5 | - | 19",
        "Restructuring and other costs | 435 | 91 | - | 344 | 218 | 46 | - | 172", "Non-recurring costs related to regulatory or accounting changes | 65 | 14 | - | 51 | 12 | 2 | - | 10")])
    # income from continuing operations attributable to AIG's common shareholders: the year's line less noncontrolling interests and preferred dividends
    inc = {2017: T["AG138"]["inc"][2017] - 28, 2018: T["AG149"]["inc"][2018] - 67, 2019: T["AG159"]["inc"][2019] - 821 - 22, 2020: T["AG170"]["inc"][2020] - 115 - 29}
    F["AG138"].quote("to noncontrolling interests | 28 | 500 | 26 | (5) | 7")
    F["AG149"].quote("to noncontrolling interests | 67 | 28 | 500 | 26 | (5)")
    F["AG159"].quote("to noncontrolling interests | 821 | 67 | 28 | 500 | 26")
    F["AG159"].quote("Less: Dividends on preferred stock | 22 | - | - | - | -")
    F["AG170"].quote("Net income from continuing operations attributable to noncontrolling interests | 115 | 821 | 67")
    F["AG170"].quote("Less: Dividends on preferred stock | 29 | 22 | -")
    assert inc == {2017: -6088, 2018: 36, 2019: 3278, 2020: -5977}
    assert inc[2017] + n17 > 0 and inc[2020] + n20 > 0, "a profit without the listed items: not a loss, a distorted year"
    assert 2 * inc[2018] < inc[2018] + n18 and 2 * inc[2018] < inc[2018] + n18 - 312, "FY2018: under half, also with the restructuring costs left in"
    assert 2 * inc[2019] > inc[2019] + n19, "FY2019 is over half"
    F["AG138"].quote("Decreased primarily due to a $6.7 billion tax charge related to the enactment of the Tax Act.")
    F["AG138"].quote("Excluding this tax charge, net income increased $1.5 billion due to:")
    F["AG170"].quote("The impact to equity was primarily due to a $6.7 billion after-tax loss")
    assert (T["AG138"]["eps"][2017], T["AG149"]["eps"][2018], T["AG159"]["eps"][2019], T["AG170"]["eps"][2020]) == (-6.54, 0.04, 3.69, -6.88)
    for s in TABLES:                                # no later 10-K moves an earlier year
        for y, x in T[s]["eps"].items():
            assert x == {2013: 6.08, 2014: 5.24, 2015: 1.65, 2016: -0.70, 2017: -6.54, 2018: 0.04, 2019: 3.69, 2020: -6.88}[y], (s, y)
    adj = "the company's adjusted after-tax figure of {} also removes realized capital gains and losses and hedging effects, which recur, so no company figure leaves out only one-offs"
    F["AG137"].quote("Adjusted after-tax income (loss) attributable to AIG per diluted share (a) | 0.57 | (2.72) | NM% | 2.34 | 0.36 | NM%")
    F["AG148"].quote("Adjusted after-tax income (loss) attributable to AIG per diluted share | (0.63) | 0.57 | NM% | 1.17 | 2.34")
    F["AG158"].quote("Adjusted after-tax income (loss) attributable to AIG common shareholders per diluted share | 1.03 | (0.63) | NM% | 4.59 | 1.17")
    F["AG169"].quote("Adjusted after-tax income attributable to AIG common shareholders per diluted share (a) | 0.94 | 1.03 | (8.7 | )% | 2.52 | 4.58")
    NEW_EXCL = {"2017": "$(6.54) a share from continuing operations with the $6.7 billion tax charge of the Tax Act in it, more than the year's $6.1 billion loss: a year distorted by a one-off charge; " + adj.format("$2.34"),
                "2018": (f"$0.04 a share from continuing operations: the listed one-off items, mostly restructuring and integration costs, are ${n18:.0f}M after tax against ${inc[2018]:.0f}M of income, so the reported "
                         "figure is under half of what it would be without them: a year distorted by one-off charges; " + adj.format("$1.17")),
                "2020": (f"$(6.88) a share from continuing operations with a ${6915 / 1000:.1f} billion after-tax loss on businesses sold, mostly Fortitude, in it, more than the year's $6.0 billion loss: a year distorted by "
                         "a one-off loss; " + adj.format("$2.52"))}
    opn = "the company's 'adjusted after-tax income' also removes realized capital gains and losses and hedging effects, which recur, so it is not used"
    keep = prev["normalization"][prev["normalization"].index("FY12 is kept"):]
    assert keep.count("; FY1") == 3 and "FY15 is kept" in keep
    keep19 = f"FY19 is kept at $3.69: its listed one-off items are ${n19 / 1000:.1f} billion after tax against ${inc[2019] / 1000:.1f} billion of income"

    # ── the 10-Ks' words ──
    K = {s: F[s] for s in TABLES}
    for s, q in K.items():
        t_ = re.sub(r"stranded (tax effects|effects related|or disproportionate)", "", q.flat)
        assert not re.search(r"e-commerce|ecommerce|online retail|\bstreaming|cord.cutting|electric vehicle|autonomous|crypto|bitcoin|blockchain|digital asset", t_, re.I), s
        assert not re.search(r"fossil|decarboni|low.carbon|stranded|energy transition", t_, re.I), s
        assert not re.search(r"cyclical", re.sub(r"Consumer (non)?cyclical", "", t_), re.I), s
        assert bool(re.search(r"\bcloud", t_, re.I)) == (TABLES[s] >= 2019), s
    cat = "with implications for the insurance industry in areas such as catastrophe risk perception, pricing and modeling assumptions"
    fin = "climate change potentially poses serious financial implications for the insurance industry in areas such as underwriting, claims and investments"
    cl = "business continuity plans (including, for example, use of cloud services)"
    NOTES = {}
    for s, y in TABLES.items():
        no = lambda w: f"the FY{y} 10-K does not mention {w}"
        q = K[s].quote(cat if y < 2019 else fin)
        th = {"ECOMMERCE": no("e-commerce"), "STREAMING": no("streaming"),
              "ENERGY_TRANSITION": (f"the FY{y} 10-K speaks of climate change as a risk '{q}', not of stranded reserves" if y < 2019 else f"the FY{y} 10-K says '{q}', and not of stranded reserves")}
        if y >= 2018:
            th["EV"] = no("electric vehicles")
        if y >= 2019:
            th["CRYPTO"] = no("cryptocurrencies")
        NOTES[s] = {"cloud_note": f"the FY{y} 10-K does not contain the word cloud" if y < 2019 else f"the FY{y} 10-K names cloud services only for AIG's own '{K[s].quote(cl)}'" + (" and cloud computing in an accounting standard" if y == 2020 else ""), "theme_notes": th}
    dur = "the 10-K never calls AIG or its insurance business cyclical, so DURABLE (label only)"
    org = lambda s, where: K[s].quote(f"leading global insurance organization serving customers in {where} 80 countries and jurisdictions.")
    more = "more than"
    c18, c19, c20 = (K[s].quote(x) for s, x in (("AG149", "we had pre-tax catastrophe losses of $2.9 billion in 2018"), ("AG159", "we incurred pre-tax catastrophe losses of $1.3 billion in 2019"),
                                               ("AG170", "we incurred pre-tax catastrophe losses of $2.4 billion in 2020")))
    r17 = K["AG138"].quote("In the fourth quarter of 2017, we finalized our plan to reorganize our operating model.")
    r20 = K["AG170"].quote("AIG now reports the results of its businesses through three segments – General Insurance, Life and Retirement and Other Operations.")
    WHY = {"AG138": f"AIG is 'a {org('AG138', more)}' (FY2017 10-K, Note 1); '{r17}' (Note 3); {dur}",
           "AG149": f"AIG is 'a {org('AG149', more)}' (FY2018 10-K, Note 1); '{c18}' (Item 1A); {dur}",
           "AG159": f"AIG is 'a {org('AG159', more)}' (FY2019 10-K, Note 1); '{c19}' (Item 1A); {dur}",
           "AG170": f"AIG is 'a {org('AG170', 'approximately')}' (FY2020 10-K, Note 1); '{r20}' (Item 7); '{c20}' (Item 1A); {dur}"}
    o16 = "2011 from the FY2015 10-K, 2010 from the FY2014 10-K, 2009 from the FY2013 10-K and 2008 from the FY2012 10-K"
    SC = {"AG138": f"2013-2017 from the FY2017 10-K, 2012 from the FY2016 10-K, {o16}",
          "AG149": "2014-2018 from the FY2018 10-K, 2013 from the FY2017 10-K, 2012 from the FY2016 10-K, 2011 from the FY2015 10-K, 2010 from the FY2014 10-K and 2009 from the FY2013 10-K",
          "AG159": "2015-2019 from the FY2019 10-K, 2014 from the FY2018 10-K, 2013 from the FY2017 10-K, 2012 from the FY2016 10-K, 2011 from the FY2015 10-K and 2010 from the FY2014 10-K",
          "AG170": "2018-2020 from the FY2020 10-K, which has no five-year table, 2015-2017 from the FY2019 10-K, 2014 from the FY2018 10-K, 2013 from the FY2017 10-K, 2012 from the FY2016 10-K and 2011 from the FY2015 10-K"}
    KEEP = {"AG138": [keep], "AG149": [keep], "AG159": [keep, keep19], "AG170": [keep, keep19]}
    BV = {"AG138": 72.49, "AG149": 65.04, "AG159": 74.93, "AG170": 76.46}
    ORDER = list(TABLES)

    def vintage(sid):
        y, order, t = TABLES[sid], ORDER[:ORDER.index(sid) + 1], T[sid]
        years = [str(k) for k in range(y - 9, y + 1)]
        excl = {k: v for k, v in {**prev["eps_excluded"], **NEW_EXCL}.items() if k in years}
        eps, es, ep, rev, rs, sh, ss, sp, sr = ({} for _ in range(9))
        for k in years:
            s = next((s for s in reversed(order) if int(k) in T[s]["eps"]), None)
            if s:
                es[k], ep[k], rev[k], rs[k] = s, pub(s), round(T[s]["rev"][int(k)] / 1000, 3), s
            else:
                es[k], ep[k], rev[k], rs[k] = (prev[x][k] for x in ("eps_sources", "eps_published", "revenue_usd_b", "revenue_sources"))
            if k not in excl:
                eps[k] = T[s]["eps"][int(k)] if s else prev["eps_normalized"][k]
            s = next((s for s in reversed(order) if int(k) in SH[s]), None)
            if s:
                sh[k], sr[k], ss[k], sp[k] = *SH[s][int(k)], s, pub(s)
            else:
                sh[k], sr[k], ss[k], sp[k] = (prev[x][k] for x in ("diluted_shares_m", "shares_rows", "shares_sources", "shares_published"))
        lbl = f"FY{y % 100:02d}"
        v = {"published": pub(sid), "sources": [sid], "company": "American International Group, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": es, "eps_published": ep, "eps_excluded": excl, "eps_first_excluded": {},
             "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss, "shares_published": sp, "shares_rows": sr,
             "margin_signal_name": "Pre-tax margin change", "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income (loss) from continuing operations before income taxes {sg(t['pre'][y])} / total revenues {sg(t['rev'][y])} ({SRC[sid][5]})",
             "prev_fy_combined_ratio": CR[sid], "gi_name": GI, "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])),
             "prev_fy_npe_growth": r1(pct(t["prem"][y - 1], t["prem"][y])),
             "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income taxes {sg(t['tax'][y])} on pre-tax {sg(t['pre'][y])}, as published",
             "pe_window_start": None, "fiscal_year": "years ended December 31", "dividend_annual": 0.0, "rows": ROWS[sid],
             "business_line": "insurance: General Insurance and Life and Retirement", "kind": "DURABLE",
             "why": WHY[sid], "book_value_ps": BV[sid], **GROUPS[sid],
             "normalization": "; ".join(["diluted EPS from continuing operations before the cumulative effect of accounting changes, GAAP, each year from the latest filing that reports it "
                                         f"({SC[sid]})", opn, *KEEP[sid]]), **NOTES[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        return v

    vs = [vintage(s) for s in TABLES]
    assert [sorted(v["eps_normalized"]) for v in vs] == [["2012", "2013", "2014", "2015"]] * 2 + [["2012", "2013", "2014", "2015", "2019"]] * 2

    # ── the prints ──
    prints, ST = [], {}
    rows17 = base["prints"][-1]["rows"]["statement"]               # the nine months of 2017, as the Q3 2017 10-Q printed them
    nine = lambda *labs: [sum(cells(next(x for x in rows17 if x.startswith(lab)))[k] for lab in labs) for k in (2, 3)]
    ST[(2017, 3)] = {"npe": ([x for x in rows17 if x.startswith(("Premiums |", "Policy fees |"))], [0, 0] + nine("Premiums |", "Policy fees |")),
                     "nii": ([x for x in rows17 if x.startswith("Net investment income |")], [0, 0] + nine("Net investment income |"))}
    z17 = ["Net premiums earned | 2,245 | 2,610 | (14) | 6,512 | 8,170 | (20)", "Net premiums earned | 1,570 | 1,865 | (16) | 4,774 | 5,738 | (17)", "Net premiums earned | 2,823 | 2,918 | (3) | 8,331 | 8,536 | (2)"]
    NPE9 = {2017: ([F["AG135"].quote(x) for x in z17], [6512 + 4774 + 8331, 8170 + 5738 + 8536])}
    MARKS = "realized capital gains and losses and the fair value marks"
    pc = lambda x: "no value over a negative base" if x is None else f"{x:+.1f}%"

    def statement(sid, n):
        f = F[sid]
        comp, end = revenue_rows(f, n)
        pick = lambda heads: [(f.quote(ln), v) for ln, v in comp if ln.startswith(heads)]
        rn = lambda ln: (f.quote(ln), zeros(ln))
        pr, (nii,) = pick(("Premiums |", "Policy fees |")), pick(NII)
        j = next(i for i in range(end, end + 30) if re.match(r"Income( \(loss\))? from continuing operations before", f.lines[i]))
        pre = rn(f.lines[j] if "|" in f.lines[j] else f.lines[j + 1])
        d = next(i for i in range(j, j + 40) if re.match(r"Diluted:", f.lines[i]))
        eps = rn(f.lines[d + 1])
        w = next(i for i in range(d, d + 8) if f.lines[i].startswith("Weighted average shares outstanding"))
        shs = rn(f.lines[w + 2])
        assert "from continuing operations" in eps[0] and shs[0].startswith("Diluted") and len(pr) == 2
        out = {"npe": ([x[0] for x in pr], [sum(x[1][k] for x in pr) for k in range(n)]), "nii": ([nii[0]], nii[1]), "rev": ([f.quote(f.lines[end])], zeros(f.lines[end])),
               "pre": ([pre[0]], pre[1]), "eps": ([eps[0]], eps[1]), "shs": ([shs[0]], shs[1])}
        assert all(len(v[1]) == n for v in out.values()), (sid, out)
        return out

    def fourth(sid):
        """The last quarter's revenues, pre-tax income, diluted EPS and shares of a 10-K's quarterly table (labels may wrap)."""
        f = F[sid]
        j = next(i for i, x in enumerate(f.lines) if re.match(r"\d+\. quarterly financial information \(unaudited\)", x, re.I) and
                 any(z.startswith("Total revenues |") for z in f.lines[i:i + 12]))
        nxt = lambda i: next(x for x in f.lines[i:i + 6] if len(cells(x)) >= 8 and None not in cells(x)[-2:])
        at = lambda rx, i: next(k for k in range(i, i + 70) if re.match(rx, f.lines[k]))
        d = at(r"Diluted:", j)
        got = {"rev": nxt(at(r"Total revenues \|", j)), "pre": nxt(at(r"Income( \(loss\))? from continuing", j)), "eps": nxt(d + 1), "shs": nxt(at(r"Diluted \|", d + 1))}
        assert "operations before income tax" in got["pre"] and "operations |" in got["eps"], got
        return {k: ([f.quote(x)], cells(x)[-2:]) for k, x in got.items()}

    def add(q, y, rel, fil, next_print, note="", flip=False):
        fr, ff = F[rel], F[fil]
        two = (lambda v: [v[1], v[0]]) if flip else (lambda v: v[:2])       # the Q3 2021 release prints the earlier year first
        head = [x for x in fr.lines if re.match(r"\(\$ in millions, except per (common )?share amounts\) \|", x)][0]
        assert re.search(rf"\| {y - 1} \| {y}$" if flip else rf"\| {y} \| {y - 1}\b", fr.quote(head)), (rel, head)
        ins = [x for x in fr.lines if re.match(r"\(\$ in millions\) \|", x)][0]
        assert re.search(rf"\| {y - 1} \| {y} \| Change" if flip else rf"\| {y} \| {y - 1} \| Change", fr.quote(ins)), (rel, ins)
        npw = fr.begins("Net premiums written |")
        cr = fr.begins("General Insurance (GI) CR |" if (y, q) >= (2020, 4) else "Combined ratio |")
        ln = next(x for x in fr.lines if re.match(r"Book value per common share( \(\w\))? \|", x) and len([z for z in cells(x) if z is not None]) >= 2)
        bv = (fr.quote(ln), [z for z in cells(ln) if z is not None])
        ln = next(x for x in fr.lines if re.match(r"Adjusted after-tax income( \(loss\))? attributable to AIG( common shareholders)? per diluted share( \(\w\))? \|", x))
        op = (fr.quote(ln), [z for z in cells(ln) if z is not None])
        rows = {"release": [npw[0], cr[0], bv[0], op[0]]}
        npw, cr, bv, op = (two(x[1]) for x in (npw, cr, bv, op))
        if q < 4:
            st = statement(fil, 2 if q == 1 else 4)
            ST[(y, q)] = st
            v = {k: st[k][1][:2] for k in st}
            rows["statement"] = [x for k in ("npe", "nii", "rev", "pre", "eps", "shs") for x in st[k][0]]
            basis = "the 10-Q's statement of income"
            j = next(i for i, x in enumerate(ff.lines) if re.match(r"Combined ratio\(\w\) \|", x))     # General Insurance is the first segment table
            assert cells(ff.lines[j])[:2] == cr, (fil, ff.lines[j], cr)
            ln = next(x for x in reversed(ff.lines[j - 20:j]) if x.startswith("Net premiums earned |"))
            c = [z for z in cells(ln) if z is not None]
            npe = ([ff.quote(ln)], c[:2])
            if q == 3:
                NPE9[y] = ([ln], c[3:5])
        else:
            t, st = T[fil], ST[(y, 3)]
            less = lambda k, tk: [t[tk][y] - st[k][1][2], t[tk][y - 1] - st[k][1][3]]
            if y < 2020:
                z = fourth(fil)
                v = {k: x[1] for k, x in z.items()}
                rows["statement"] = [x for k in ("rev", "pre", "eps", "shs") for x in z[k][0]] + [x for k in ("npe", "nii") for x in st[k][0]]
                assert all(abs(p_ - q_) <= 1 for p_, q_ in zip(v["rev"][:1], [t["rev"][y] - st["rev"][1][2]] if "rev" in st else v["rev"][:1]))
                basis = "the 10-K: revenues and pre-tax income from its quarterly table, premiums and investment income the year less the nine months"
            else:
                i = max(i for i, x in enumerate(fr.lines) if x.startswith("Diluted") and "|" not in x and fr.lines[i + 1].startswith("Income (loss) from continuing operations |"))
                e_, s_ = fr.quote(fr.lines[i + 1]), fr.begins("Weighted average common shares outstanding - diluted (a) |")
                v = {"rev": less("rev", "rev"), "pre": less("pre", "pre"), "eps": cells(e_)[:2], "shs": [x * 1e6 for x in s_[1][:2]]}
                rows["release"] += [e_, s_[0]]
                rows["statement"] = [x for k in ("npe", "nii", "rev", "pre") for x in st[k][0]]
                basis = "the 10-K's year less the nine months; EPS and shares from the release"
            v["npe"], v["nii"] = less("npe", "prem"), less("nii", "nii")
            npe = ([NPE_Y[fil][0], *NPE9[y][0]], [NPE_Y[fil][1][k] - NPE9[y][1][k] for k in (0, 1)])
        rows["segment"] = npe[0]
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": (prints or base["prints"])[-1]["raw"]["revenue_m"], "npe_m": v["npe"][0],
               "npe_prior_m": v["npe"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "gi_npw_m": npw[0], "gi_npw_prior_m": npw[1], "gi_npe_m": npe[1][0], "gi_npe_prior_m": npe[1][1], "cr": cr[0], "cr_prior": cr[1], "bvps": bv[0], "bvps_prior": bv[1]}
        d, shares = derived(raw), round(v["shs"][0] / 1e6, 3)
        assert f"{raw['revenue_m']:,.0f}" not in fr.flat, (rel, "the release prints the quarter's revenues")
        published, filed, form = pub(fil), SRC[rel][4], "10-Q" if q < 4 else "10-K"
        if (pub(rel), filed) != (published, SRC[fil][4]):        # the release does not print revenues: the quarter counts from its 10-Q or 10-K
            filed = f"release {SRC[rel][4]}; its {form}, the first filing with the quarter's consolidated revenues, {SRC[fil][4]}"
            n_ = f"the release of {re.search(r'accepted (\S+)', SRC[rel][4]).group(1)} prints no consolidated revenues, so the quarter counts from its {form}"
            note = "; ".join(x for x in (n_, note) if x)
        prints.append({
            "quarter": f"Q{q} {y}", "fy": y, "q": q, "published": published, "source": rel, "extra_sources": [fil], "release": SRC[rel][3], "release_time": filed, "raw": raw, **d,
            "bvps_now": raw["bvps"], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "op_eps_q": op[0], "op_eps_q_prior": op[1], "diluted_shares_m": shares, "next_print": next_print,
            "sales_note": f"total revenues {sg(raw['revenue_m'])} vs {sg(raw['revenue_prior_m'])} a year earlier ({pc(d['sales_pct'])}; {basis}), {MARKS} in",
            "npe_note": f"premiums and policy fees {sg(raw['npe_m'])} ({pc(d['npe_pct'])}), net investment income {sg(raw['nii_m'])} ({pc(d['nii_pct'])}); {GI} net premiums written {sg(raw['gi_npw_m'])} ({pc(d['npw_pct'])}), combined ratio {raw['cr']:.1f} vs {raw['cr_prior']:.1f}",
            "eps_note": f"quarter EPS from continuing operations {m2(v['eps'][0])} vs {m2(v['eps'][1])} (diluted); the company's adjusted after-tax figure {m2(op[0])} vs {m2(op[1])}; pre-tax income (loss) from continuing operations {sg(raw['pretax_m'])} vs {sg(raw['pretax_prior_m'])}",
            "shares_note": f"{shares:,.1f}M average diluted shares in the quarter; book value per share {m2(raw['bvps'])} vs {m2(raw['bvps_prior'])} a year earlier", "gi_name": GI, "rows": rows,
            "note": "each year-ago figure is this report's own column unless a note says otherwise; the quarter before is as its own report printed it" + (f"; {note}" if note else "")})

    N1, N2, N3, N4 = "Q2 {} earnings (August)", "Q3 {} earnings (early November)", "Q4 {} earnings (February)", "Q1 {} earnings (May)"
    add(4, 2017, "AG137", "AG138", N4.format(2018), note="the combined ratio is that of the General Insurance segment from this report on, after the reorganization of the businesses; its earned premiums (a record, not shown) are the year less the nine months of three former lines")
    add(1, 2018, "AG139", "AG140", N1.format(2018))
    add(2, 2018, "AG142", "AG143", N2.format(2018))
    add(3, 2018, "AG144", "AG145", N3.format(2018), note="Validus is in the figures from its purchase on July 18, 2018")
    add(4, 2018, "AG148", "AG149", N4.format(2019))
    add(1, 2019, "AG151", "AG152", N1.format(2019))
    add(2, 2019, "AG153", "AG154", N2.format(2019))
    add(3, 2019, "AG155", "AG156", N3.format(2019))
    add(4, 2019, "AG158", "AG159", N4.format(2020))
    add(1, 2020, "AG161", "AG162", N1.format(2020))
    add(2, 2020, "AG164", "AG165", N2.format(2020), note="Fortitude leaves the figures with its sale on June 2, 2020; net investment income includes the income on the assets AIG holds for it")
    add(3, 2020, "AG167", "AG168", N3.format(2020))
    add(4, 2020, "AG169", "AG170", N4.format(2021))
    add(1, 2021, "AG171", "AG172", N1.format(2021))
    add(2, 2021, "AG174", "AG175", N2.format(2021))
    add(3, 2021, "AG177", "AG178", N3.format(2021), flip=True)
    assert [p["bvps_now"] for p in prints if p["q"] == 4] == list(BV.values())
    assert {p["quarter"]: p["eps_q"] for p in prints if p["q"] == 4} == {"Q4 2017": -7.33, "Q4 2018": -0.70, "Q4 2019": 0.97, "Q4 2020": -0.07}
    by = {p["quarter"]: p for p in base["prints"] + prints}
    for p in prints:                                  # each year-ago book value is the one its own release gave
        assert p["raw"]["bvps_prior"] == by[f"Q{p['q']} {p['fy'] - 1}"]["bvps_now"], p["quarter"]
        assert 0.8 < p["raw"]["gi_npe_m"] / p["raw"]["gi_npw_m"] < 1.25, (p["quarter"], "earned against written premiums")

    # ── dividends: every release states the $0.32 already in force, so no new rate enters; capital ──
    n_div = 0
    for sid in ("AG137", "AG139", "AG142", "AG144", "AG148", "AG151", "AG153", "AG155", "AG158", "AG161", "AG164", "AG167", "AG169", "AG171", "AG174", "AG177"):
        docs = [F[sid]]
        for pat in ("EX-99.2__*", "EX-99.3__*"):
            try:
                docs.append(G.Filing(a.filings, sid, pat))
            except AssertionError:
                pass
        n_div += any(re.search(r"\$0\.32 per share", x.flat) for x in docs)
        assert not any(re.search(r"dividend[^.$]{0,60}\$0\.(?!32)\d\d per share", x.flat) for x in docs), sid
    assert n_div == 16 and base["dividends"][-1]["quarterly"] == 0.32
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*["'" + F[sid].quote(q) + "'" for q in qs])}
    capital = [
        C("AG136", "on January 21, 2018 AIG {0} to buy Validus Holdings for {1} a share", "entered into a definitive agreement and plan of merger", "$68.00 in cash"),
        C("AG141", "on July 18, 2018 AIG {0}", "completed its acquisition of Validus Holdings, Ltd."),
        C("AG146", "on November 14, 2018 {0}", "Carlyle completed its acquisition of a 19.9% stake in Fortitude Group Holdings, LLC"),
        C("AG148", "the Board {0}", "has approved an increase in our share repurchase authorization to $2.0 billion"),
        C("AG150", "on March 14, 2019 AIG {0}, a preferred stock with a {1}", "closed the public offering of 20,000,000 depositary shares", "liquidation preference of $25,000 per share"),
        C("AG157", "under an agreement of November 25, 2019 {0}, and T&D {1}", "Carlyle FRL will purchase from AIG a 51.6% ownership interest in Fortitude for a purchase price of $1,209,359,618",
          "will purchase from AIG a 25% ownership interest in Fortitude for a purchase price of $585,930,047"),
        C("AG160", "on February 25, 2020 AIG entered into an accelerated agreement {0}", "to repurchase $500 million of the Company’s common stock"),
        C("AG163", "on June 2, 2020 AIG {0}", "completed the sale of a majority of the interests in Fortitude Group Holdings, LLC"),
        C("AG166", "on October 26, 2020 {0}", "AIG announced its intention to pursue a separation of the Company’s Life & Retirement business from AIG."),
        C("AG173", "under an agreement of July 14, 2021 a Blackstone entity {0}, the Life and Retirement holding company, {1}", "has agreed to purchase from the Company a 9.9% equity ownership interest in SAFG Retirement Services, Inc.",
          "for a purchase price of $2,200,000,000"),
        C("AG174", "{0}", "On August 3, 2021, AIG’s Board of Directors increased the Company’s share repurchase authorization to $6.0 billion"),
        C("AG176", "on November 2, 2021 AIG {0}, the Life and Retirement holding company, to a Blackstone entity", "completed its previously announced sale (the “Transaction”) of a 9.9% equity ownership interest in SAFG Retirement Services, Inc."),
    ]

    # ── recorded, not encoded ──
    f = F["AG147"]
    outlook = {"source": "AG147", "published": pub("AG147"),
               "quotes": [f.quote("we expect to meet our prior guidance of $13 billion for the full year 2018."), f.quote("For 2019, NII is expected to be flat to our 2018 forecast, that is $13 billion")],
               "use": "an outlook for net investment income only, one line of the revenues, and none for EPS or total revenues: not a guide, not encoded; so are the releases' targets for the return on equity"}

    out = json.loads(json.dumps(base))
    out["sources"].update(sources)
    out["history_vintages"] += vs
    out["prints"] += prints
    out["capital"] += capital
    out["outlook_2018"] = outlook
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
    json.dump(CHECK, open(os.path.join(a.filings, "checklist_aig_2018.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(capital)} capital notes, +{len(sources)} sources; {sum(map(len, CHECK.values()))} strings to verify")


if __name__ == "__main__":
    main()
