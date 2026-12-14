#!/usr/bin/env python3
"""
Extend retro/facts/MA.json from 2018-2021 to 2022-2026 with Mastercard Incorporated's own SEC filings (CIK 1141391). MA's last range.

    python3 -I retro/generators/ma/gen_ma.py --filings <dir>            # the 2008-2009 sheet first (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1013.py --filings <dir>       # 2010-2013 (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1417.py --filings <dir>       # 2014-2017 (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1821.py --filings <dir>       # 2018-2021 (byte for byte)
    python3 -I retro/generators/ma/gen_ma_2226.py --filings <dir>       # then this: appends, every earlier fact asserted unchanged

Download (www.sec.gov served edgar.py's generic client name on 2026-12-14), into the same <dir> as gen_ma.py's:

    python3 retro/tools/edgar.py fetch 1141391 <dir> --from 2009-12-01 --to 2026-12-14 --forms 8-K 10-Q 10-K 8-K/A 10-K/A

Every figure is read from its own labelled row (kept in the fact and checked against its filing) or from a quoted sentence asserted
present in its filing; every rate, share, margin and gap is computed here and again by retro/build_ma.py. The strings go to
<dir>/checklist_ma_2226.json for retro/tools/verbatim.py.

Rules (retro/README.md, "MA 2022-2026"), decided before any 2022-2026 model was built or scored:
  - EPS: GAAP, as from the Q2 2019 release: the company's non-GAAP figures still exclude the gains and losses on its equity investments,
    which recur (FY2021 $8.76, the company's $8.40; FY2022 $10.22, $10.65; FY2023 $11.83, $12.26; FY2024 $13.89, $14.60; FY2025 $16.52,
    $17.01). No year is near the one-off tests (asserted: each year's listed items are under a tenth of its net income).
  - The operating-expense special items (litigation provisions, the Russia-related impacts of 2022, the 2021 indirect tax matter, the
    restructuring charges of Q4 2024 and 2026) leave the operating margin and the expense signal wherever the release reconciles them
    (the ACN rule, as before); net revenue stays as reported (the 2022 Russia-related adjustment to net revenue is in the note only).
  - Gross revenues (the net-to-gross signal): Q1-Q3 2022 from their 10-Qs; Q4 2021 from the FY2021 10-K's year less the Q3 2021 10-Q's
    nine months ('gross_later', as before); Q4 2022 from the 8-K of 2023-02-14 (after the close, 2023-02-15), whose "Historical
    Disaggregation by Source" gives the FY2022 gross revenue the FY2022 10-K no longer prints, less the Q3 2022 10-Q's nine months. From
    the FY2022 10-K and the Q1 2023 10-Q Mastercard reports net revenue by payment network and value-added services and solutions, with
    no gross revenue or rebates, so from the Q1 2023 print the signal is n/r (BASE) on every date ('gross_note', through
    ma3_engine.py.tmpl, the n/r copy that says so).
  - No outlook in any filing: every release says the slides are on the website ('outlook_elsewhere', no field); the 8-K of 2024-11-13's
    2025-2027 objectives are multi-year words (no field, as decided in 2008); the 8-K of 2022-03-01's Russia and Ukraine shares of 2021
    net revenue are history, not a guide (text only).
  - Dividends from the first filing that states each declared rate: $0.49, $0.57, $0.66, $0.76, $0.87 (the FY2021-FY2025 10-Ks).
  - Live themes read on each vintage's 10-K words: CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV, GENAI (live 2022-11-30) and GLP1
    (live 2023-08-08) out of scope ('theme_words'); CRYPTO on the watch list, and from the FY2021 10-K each 10-K names crypto programs of
    Mastercard's own ('crypto_own_quote'), so the factor pair that nets to zero applies (the V encoding).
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
    ("Q4 2021", "0001141391-22-000006", "2022-01-27", "accepted 2022-01-27 08:03 ET (before the open)", None, None, None),
    ("Q1 2022", "0001141391-22-000086", "2022-04-28", "accepted 2022-04-28 08:01 ET (before the open)",
     "0001141391-22-000088", "2022-04-28", "accepted 2022-04-28 10:16 ET (during the session)"),
    ("Q2 2022", "0001141391-22-000148", "2022-07-28", "accepted 2022-07-28 08:03 ET (before the open)",
     "0001141391-22-000150", "2022-07-28", "accepted 2022-07-28 13:25 ET (during the session)"),
    ("Q3 2022", "0001141391-22-000161", "2022-10-27", "accepted 2022-10-27 08:02 ET (before the open)",
     "0001141391-22-000163", "2022-10-27", "accepted 2022-10-27 10:06 ET (during the session)"),
    ("Q4 2022", "0001141391-23-000008", "2023-01-26", "accepted 2023-01-26 08:01 ET (before the open)", None, None, None),
    ("Q1 2023", "0001141391-23-000057", "2023-04-27", "accepted 2023-04-27 08:02 ET (before the open)",
     "0001141391-23-000059", "2023-04-27", "accepted 2023-04-27 10:45 ET (during the session)"),
    ("Q2 2023", "0001141391-23-000129", "2023-07-27", "accepted 2023-07-27 08:02 ET (before the open)",
     "0001141391-23-000131", "2023-07-27", "accepted 2023-07-27 10:19 ET (during the session)"),
    ("Q3 2023", "0001141391-23-000155", "2023-10-26", "accepted 2023-10-26 08:03 ET (before the open)",
     "0001141391-23-000157", "2023-10-26", "accepted 2023-10-26 10:11 ET (during the session)"),
    ("Q4 2023", "0001141391-24-000011", "2024-01-31", "accepted 2024-01-31 08:03 ET (before the open)", None, None, None),
    ("Q1 2024", "0001141391-24-000085", "2024-05-01", "accepted 2024-05-01 08:04 ET (before the open)",
     "0001141391-24-000087", "2024-05-01", "accepted 2024-05-01 10:22 ET (during the session)"),
    ("Q2 2024", "0001141391-24-000159", "2024-07-31", "accepted 2024-07-31 08:06 ET (before the open)",
     "0001141391-24-000161", "2024-07-31", "accepted 2024-07-31 10:19 ET (during the session)"),
    ("Q3 2024", "0001141391-24-000200", "2024-10-31", "accepted 2024-10-31 08:05 ET (before the open)",
     "0001141391-24-000202", "2024-10-31", "accepted 2024-10-31 10:27 ET (during the session)"),
    ("Q4 2024", "0001141391-25-000003", "2025-01-30", "accepted 2025-01-30 08:02 ET (before the open)", None, None, None),
    ("Q1 2025", "0001141391-25-000088", "2025-05-01", "accepted 2025-05-01 08:03 ET (before the open)",
     "0001141391-25-000090", "2025-05-01", "accepted 2025-05-01 10:14 ET (during the session)"),
    ("Q2 2025", "0001141391-25-000170", "2025-07-31", "accepted 2025-07-31 08:03 ET (before the open)",
     "0001141391-25-000172", "2025-07-31", "accepted 2025-07-31 10:16 ET (during the session)"),
    ("Q3 2025", "0001141391-25-000191", "2025-10-30", "accepted 2025-10-30 08:03 ET (before the open)",
     "0001141391-25-000193", "2025-10-30", "accepted 2025-10-30 10:14 ET (during the session)"),
    ("Q4 2025", "0001141391-26-000003", "2026-01-29", "accepted 2026-01-29 08:03 ET (before the open)", None, None, None),
    ("Q1 2026", "0001141391-26-000029", "2026-04-30", "accepted 2026-04-30 08:03 ET (before the open)",
     "0001141391-26-000031", "2026-04-30", "accepted 2026-04-30 10:15 ET (during the session)"),
    ("Q2 2026", "0001141391-26-000081", "2026-07-30", "accepted 2026-07-30 08:07 ET (before the open)",
     "0001141391-26-000083", "2026-07-30", "accepted 2026-07-30 10:28 ET (during the session)"),
    ("Q3 2026", "0001141391-26-000122", "2026-10-29", "accepted 2026-10-29 08:04 ET (before the open)",
     "0001141391-26-000124", "2026-10-29", "accepted 2026-10-29 10:19 ET (during the session)"),
]
TENK = [  # fiscal year, accession, published, filed
    (2021, "0001141391-22-000023", "2022-02-11", "accepted 2022-02-11 09:52 ET (during the session)"),
    (2022, "0001141391-23-000020", "2023-02-15", "accepted 2023-02-14 16:48 ET (after the 16:00 ET close)"),
    (2023, "0001141391-24-000022", "2024-02-13", "accepted 2024-02-13 12:47 ET (during the session)"),
    (2024, "0001141391-25-000011", "2025-02-12", "accepted 2025-02-12 14:30 ET (during the session)"),
    (2025, "0001141391-26-000013", "2026-02-11", "accepted 2026-02-11 11:04 ET (during the session)"),
]
TENK_FY = {fy: (acc, pub) for fy, acc, pub, _ in TENK}
RECAST = ("0001141391-23-000022", "2023-02-15", "accepted 2023-02-14 17:00 ET (after the 16:00 ET close)")
OTHER8K = [  # key, accession, published, filed, title, supports (text only: no field)
    ("o22a", "0001141391-22-000027", "2022-03-02", "accepted 2022-03-01 17:08 ET (after the 16:00 ET close)",
     "Mastercard Incorporated 8-K: Russia and Ukraine (Item 8.01)", "the 2021 shares of net revenue from Russia and Ukraine (history)"),
    ("o24", "0001141391-24-000211", "2024-11-13", "accepted 2024-11-13 08:16 ET (before the open)",
     "Mastercard Incorporated 8-K: performance objectives for 2025-2027 (Item 7.01)", "the 2025-2027 objectives (multi-year words)"),
]
GAAP_EPS = {2021: 8.76, 2022: 10.22, 2023: 11.83, 2024: 13.89, 2025: 16.52}
NG_EPS = {2021: 8.40, 2022: 10.65, 2023: 12.26, 2024: 14.60, 2025: 17.01}  # the company's non-GAAP (equity marks out): display
NO_GROSS_FROM = "Q1 2023"   # from this print no 10-Q or 10-K reports gross revenue or rebates
MONTH_END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
ELSEWHERE = re.compile(r"A live audio webcast of this call, along with presentation slides, can also be accessed through the Investor "
                       r"Relations section of the [Cc]ompany[’']s website at investor\.mastercard\.com\.")
GROSS_NOTE = ("from its FY2022 10-K Mastercard reports net revenue by payment network and value-added services and solutions, each "
              "net of rebates and incentives, and no 10-Q or 10-K reports gross revenue or rebates")


def recon(f, heading):
    """The release's reconciliation table under `heading` (the first after 'Non-GAAP Reconciliations'): the 'Reported - GAAP' and the
    '(Adjusted - )Non-GAAP' rows, read by the column header, and the special-item rows between them. Returns
    (gaap_ln, gaap_cells, ng_ln, ng_cells, item labels, header)."""
    start = next(i for i, ln in enumerate(f.lines) if ln.startswith("Non-GAAP Reconciliations"))
    i = next((j for j in range(start, len(f.lines)) if f.lines[j].strip() == heading), None)
    if i is None:
        return None
    hdr = [c.strip().lower().replace("otherincome", "other income").replace("netincome", "net income") for c in f.lines[i + 1].split("|")]
    assert "operating expenses" in hdr and "diluted earnings per share" in hdr, (f.acc, heading, hdr)
    g = next(j for j in range(i, i + 6) if f.lines[j].startswith("Reported - GAAP |"))
    n = next(j for j in range(g, g + 8) if re.match(r"(Adjusted - )?Non-GAAP \|", f.lines[j]))
    items = [f.lines[j].split(" |")[0].strip() for j in range(g + 1, n)]
    G.record(f.files, f.lines[i + 1])
    G.record(f.files, f.lines[g])
    G.record(f.files, f.lines[n])
    return f.lines[g], cells(f.lines[g], hdr), f.lines[n], cells(f.lines[n], hdr), items, hdr


def num(c):
    v = nums("x | " + c)
    assert len(v) == 1, c
    return v[0]


def cells(ln, hdr):
    """A reconciliation row's cells by the header's column names (every cell of a GAAP or non-GAAP row is filled)."""
    cs = [c.strip() for c in ln.split("|")[1:]]
    assert len(cs) == len(hdr), (ln, hdr)
    col = lambda name: cs[hdr.index(name)]
    out = {"opex": num(col("operating expenses")), "eps": num(col("diluted earnings per share")),
           "tax_pct": float(col("effective income tax rate").replace("%", "").replace("(", "-").replace(")", ""))}
    if "net revenue" in hdr:
        out["rev"] = num(col("net revenue"))
    return out


def fmt(x):
    return f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--sheet", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "MA.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*": G.Filing(R, acc, pat)
    facts = json.load(open(a.sheet, encoding="utf-8"))
    before = json.dumps(facts, sort_keys=True)
    assert len(facts["prints"]) == 58 and len(facts["history_vintages"]) == 15, "start from the 2008-2021 sheet (gen_ma_1821.py)"
    assert facts["prints"][-1]["quarter"] == "Q3 2021" and len(facts["guides"]) == 2
    old_prints = {p["quarter"]: p for p in facts["prints"]}

    # ── sources, numbered after the 2008-2021 sheet's in publication order ──
    pending = []

    def src(key, acc, published, filed, title, supports):
        pending.append((published, acc, key, {"published": published, "filed": filed, "title": title,
                                              "url": URL.format(cik=CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}))
    no_gross_idx = [q for q, *_ in PRINTS].index(NO_GROSS_FROM)
    for idx, (q, acc, pub, filed, qacc, qpub, qfiled) in enumerate(PRINTS):
        r = F(acc, "EX-99.1*")
        call = re.search(r"At (\d+:\d\d [ap]\.m\. ET) today, the [Cc]ompany will host a conference call", r.flat)
        assert call, (q, "no call time")
        r.quote(call.group(0))
        assert not G.glob.glob(os.path.join(R, "eightk", acc, "EX-99.2*")), (q, "a presentation is filed")
        src("r" + q, acc, pub, f"{filed}; the call at {call.group(1)}",
            f"Mastercard Incorporated 8-K: {q} results (exhibit 99.1; no presentation filed)",
            f"{q} statements of operations, balance sheet and the reconciliation of special items")
        if qacc and idx < no_gross_idx:
            src("q" + q, qacc, qpub, qfiled, f"Mastercard Incorporated Form 10-Q for {q}",
                f"{q} gross revenues against the year-ago quarter (the revenue analysis table)")
    for fy, acc, pub, filed in TENK:
        src(f"k{fy % 100:02d}", acc, pub, filed, f"Mastercard Incorporated Form 10-K for {fy}",
            f"the {fy} history vintage: the statements of operations and the MD&A's three years, the revenue table, cash flows, the "
            f"business and risk-factor sentences quoted; the dividend declared after the year")
    src("x23", RECAST[0], RECAST[1], RECAST[2],
        "Mastercard Incorporated 8-K: new net revenue disaggregation and key metrics, 2020-2022 (Item 7.01, exhibit 99.1)",
        "the FY2022 and FY2021 gross revenue by source and rebates and incentives (the historical presentation)")
    n0 = max(int(k[2:]) for k in facts["sources"])
    assert n0 == 129, n0
    last_old = max(s["published"] for s in facts["sources"].values())
    S = {}
    for j, (pub, acc, key, rec) in enumerate(sorted(pending, key=lambda x: (x[0], x[1])), n0 + 1):
        assert pub > last_old
        S[key] = f"MA{j}"
        facts["sources"][f"MA{j}"] = rec

    rel = {q: F(acc, "EX-99.1*") for q, acc, *_ in PRINTS}

    # ── the full years from each Q4 release: the twelve-month reconciliation and statement ──
    fy_data = {}
    for q in ("Q4 2021", "Q4 2022", "Q4 2023", "Q4 2024", "Q4 2025"):
        yr = int(q[3:])
        r = rel[q]
        g_ln, gc, n_ln, nc, items, hdr = recon(r, f"Twelve Months Ended December 31, {yr}")
        ys_ln, ys = r.row(r"^Net Revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ox_ln, oxs = r.row(r"^Total operating expenses \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        os_ln, osv = r.row(r"^Operating income \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        pt_ln, ptv = r.row(r"^Income before income taxes \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        tx_ln, txv = r.row(r"^Income tax expense \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ni_ln, niv = r.row(r"^Net Income \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        sh_ln, shv = r.row(r"(?i)^Diluted Weighted-Average Shares Outstanding \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        eps_ln, epsv = r.row(r"^Diluted Earnings per Share \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+$")
        assert gc["opex"] == oxs[2] and gc["eps"] == epsv[2] == GAAP_EPS[yr] and nc["eps"] == NG_EPS[yr], (q, gc, nc, oxs, epsv)
        # the one-off tests: every listed item's after-tax effect (net income column) is under a tenth of the year's net income
        ni_col = hdr.index("net income")
        lo = next(i for i, ln in enumerate(r.lines) if ln == g_ln)
        hi = next(i for i, ln in enumerate(r.lines) if ln == n_ln)
        for ln in r.lines[lo + 1:hi]:
            c = [x.strip() for x in ln.split("|")[1:]][ni_col]
            assert abs(num(c)) < niv[2] / 10, (q, ln)
        fy_data[yr] = dict(rev=ys[2], rev0=ys[3], op=osv[2], pre=ptv[2], tax=txv[2], sh=shv[2], sp=gc["opex"] - nc["opex"],
                           opex=gc["opex"], opex_ng=nc["opex"], items=items, rows=[ys_ln, ox_ln, os_ln, pt_ln, tx_ln, sh_ln, eps_ln, g_ln,
                                                                                    n_ln], src=S["r" + q])

    # ── the FY2022 gross revenue and rebates the FY2022 10-K no longer prints: the 8-K of 2023-02-14's historical presentation ──
    x = F(RECAST[0], "EX-99.1*")
    x.quote("Represents our historical presentation of disaggregation by source for periods ended prior to December 31, 2022 and in our "
            "earnings presentation related to the period ended December 31, 2022.")
    hi_ = next(i for i, ln in enumerate(x.lines) if ln.startswith("Historical Disaggregation by Source"))
    src_rows = x.lines[hi_ + 1:hi_ + 5]
    assert [ln.split(" |")[0] for ln in src_rows] == ["Domestic assessments", "Cross-border volume fees", "Transaction processing",
                                                       "Other revenues"], src_rows
    for ln in src_rows:
        G.record(x.files, ln)
    sv = [nums(ln) for ln in src_rows]
    g22 = {2020: sum(v[0] for v in sv), 2021: sum(v[1] for v in sv), 2022: sum(v[2] for v in sv)}
    rb_ln, rbv = x.row(r"^Historical rebates and incentives \| \([\d,]+\) \| \([\d,]+\) \| \([\d,]+\)$")
    nr_ln, nrv = x.row(r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$")
    assert all(abs(g22[y] + rbv[i] - nrv[i]) < 1.5 for i, y in enumerate((2020, 2021, 2022))), (g22, rbv, nrv)
    recast = {"gross": g22, "rebates": dict(zip((2020, 2021, 2022), rbv)), "rows": src_rows + [rb_ln, nr_ln]}

    # ── the 10-K vintages ──
    old20 = facts["history_vintages"][-1]
    norm_rule = ("diluted EPS (on the shares as reclassified at the 2006 IPO, and from 2014-01-22 on the ten-for-one split's basis), each "
                 "year from the latest filing that reports it, at the company's figure excluding the special items it lists where a filing "
                 "prints it and the company's figure removes only one-offs (the ACN rule: litigation settlements and provisions, the 2006 "
                 "stock donation to the MasterCard Foundation, the 2005 incentive-plan catch-up, the 2007-2008 World Cup and "
                 "customer-agreement settlements, the termination of the U.S. employee pension plan, the Venezuela deconsolidation charge, "
                 "the European Commission fine and the Tax Act items, which the releases call special items), GAAP otherwise; from the Q2 "
                 "2019 release the company's non-GAAP figures also exclude gains and losses on equity investments, which recur, so the years "
                 "from FY2019 are GAAP while FY2017-FY2018 keep the company's figures: a seam; the ten fiscal years to the latest one")
    vintages = []
    prev = old20
    for fy, acc, pub, filed in TENK:
        k = F(acc, "10-K*")
        key = f"k{fy % 100:02d}"
        item6 = k.row(r"^Item 6\. \[?Reserved\]?$")[0]
        years = [fy - i for i in range(3)]
        sel_ln, sel = k.row(r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| \(?\d+\)?% \| \(?\d+\)?%$")
        de_ln, dev = k.row(r"^Diluted earnings per share \| [\d.]+ \| [\d.]+ \| [\d.]+ \| \(?\d+\)?% \| \(?\d+\)?%$")
        rev = dict(zip(years, sel))
        gaap3 = dict(zip(years, dev))
        for y in years:
            if y in GAAP_EPS:
                assert gaap3[y] == GAAP_EPS[y], (fy, y, de_ln)
            elif y in (2019, 2020):
                assert gaap3[y] == prev["eps_normalized"][str(y)], (fy, y)
        sh_ln, shv = k.row(r"(?i)^Diluted Weighted-Average Shares Outstanding \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        shy = dict(zip(years, shv))
        op_ln, opv = k.row(r"^Operating income \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        d = fy_data[fy]
        assert opv[0] == d["op"] and abs(rev[fy] - d["rev"]) < 0.6 and shy[fy] == d["sh"], (fy, opv, rev[fy], shy[fy], d)
        for y in years[1:]:          # the earlier years equal the vintage before (no restatement)
            assert abs(rev[y] - prev["revenue_usd_b"][str(y)] * 1000) < 0.6 and shy[y] == prev["diluted_shares_m"][str(y)], (fy, y)
        ocf_ln, ocf = k.row(r"^Net cash provided by operating activities \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ppe_ln, ppe = k.row(r"^Purchases of property(,? plant)? and equipment \| \(")
        sw_ln, sw = k.row(r"^Capitalized software \| \(")
        cash_ln, cash = k.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")
        grp_rows, rows_extra, gross_src = [], [], []
        if fy == 2021:               # the last 10-K with gross revenue by source and rebates
            gv, labels = {}, []
            for lbl in ("Domestic assessments", "Cross-border volume fees", "Transaction processing", "Other revenues", "Gross revenue",
                        r"Rebates and incentives \(contra-revenue\)", "Net revenue"):
                ln, v = k.row(rf"^{lbl} \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| ")
                grp_rows.append(ln)
                name = ln.split(" |")[0].split(" (")[0]
                gv[name] = v
                labels.append(name)
            g, b, n = gv["Gross revenue"], gv["Rebates and incentives"], gv["Net revenue"]
            assert all(abs(g[i] + b[i] - n[i]) < 1.5 for i in range(3)), (fy, g, b, n)
            groups = [[lbl, round(gv[lbl][0] / 1000, 3), r1(pct(gv[lbl][1], gv[lbl][0]))] for lbl in labels[:4]]
            groups.append(["Rebates and incentives", round(b[0] / 1000, 3), r1(pct(-b[1], -b[0]))])
            groups_basis = (f"FY{fy % 100:02d} gross revenue by type ({', '.join(x.lower() for x in labels[:4])}), less rebates and "
                            f"incentives (FY{fy} 10-K's revenue analysis; growth on FY{(fy - 1) % 100:02d})")
            ntg = r2(n[0] / g[0] * 100)
        else:                        # from the FY2022 10-K: net revenue by category, no gross revenue or rebates
            assert not re.search(r"(?m)^Gross revenue \|", k.text) and not re.search(r"(?m)^Rebates and incentives", k.text), fy
            groups = []
            for lbl in ("Payment network", "Value-added services and solutions"):
                ln, v = k.row(rf"^{lbl} \| [\d,]+ \| [\d,]+ \| [\d,]+ \| \(?\d+\)?% \| \(?\d+\)?%$")
                grp_rows.append(ln)
                groups.append([lbl, round(v[0] / 1000, 3), r1(pct(v[1], v[0]))])
            assert abs(sum(x[1] for x in groups) * 1000 - rev[fy]) < 1.5, (fy, groups)
            groups_basis = (f"FY{fy % 100:02d} net revenue by category, payment network and value-added services and solutions, each net of "
                            f"rebates and incentives (FY{fy} 10-K's revenue table; growth on FY{(fy - 1) % 100:02d}); no gross revenue")
            if fy == 2022:           # the gross revenue of the historical presentation, the 8-K of 2023-02-14 (the same day)
                ntg = r2(recast["gross"][2022] and nrv[2] / recast["gross"][2022] * 100)
                assert nrv[2] == rev[2022]
                rows_extra = recast["rows"]
                gross_src = [S["x23"]]
            else:
                ntg = None
        # the 'why': the 10-K's own words
        quotes = [k.quote(re.search(r"Mastercard is a technology company[^.]*\.", k.flat).group(0)),
                  k.quote("Adverse economic trends in key countries in which we operate may adversely affect our financial performance."),
                  k.quote(re.search(r"We compete worldwide with payments? networks such as Visa, American Express, JCB, China UnionPay and "
                                    r"Discover, among others\.", k.flat).group(0))]
        low = k.flat.lower()
        assert "cyclical" not in low and "streaming" not in low and "electric vehicle" not in low, fy
        assert "oil and gas" not in low and "glp-1" not in low and "obesity" not in low and "weight-loss" not in low, fy
        assert "weight loss" not in low, fy
        ecom = k.quote(re.search(r"(?:New entrants against whom we compete|Certain of our competitors) have developed alternative(?: "
                                 r"payments systems, e-commerce payments systems and payments systems for mobile devices|, e-commerce "
                                 r"and/or mobile device payments systems), as well as physical store locations\.", k.flat).group(0))
        clim = k.quote(re.search(r"Our transaction switching systems and other offerings [^.]*\(including those related to climate "
                                 r"change\)\.", k.flat).group(0))
        ghg = (k.quote(re.search(r"These matters include initiatives to reduce greenhouse gas emissions[^.]*\.", k.flat).group(0))
               if "greenhouse" in low else None)
        if "cloud" in low:
            cloud = k.quote("Deploying our cloud-native technology infrastructure to adapt to evolving market conditions and further enhance "
                            "speed, resiliency and scalability")
            cloud_txt = (f"the FY{fy} 10-K's cloud is Mastercard's own technology infrastructure and offerings ('{cloud}'), not a "
                         "data-center outsourcer's")
        else:
            cloud_txt = f"the FY{fy} 10-K names no cloud"
        if "generative" in low:
            ai = k.quote("We utilize our data using traditional analytical methodologies and an ever-increasing range of AI, including "
                         "machine learning, natural-language processing, neural networks and generative AI.")
            ai_txt = f"the FY{fy} 10-K's generative AI is a technique Mastercard itself uses on its data ('{ai}')"
        else:
            ai = k.quote(re.search(r"Moreover, we use our (?:artificial intelligence \(“AI”\)|AI) and data analytics, along with our cyber risk "
                                   r"assessment capabilities, to help (?:enable )?financial institutions, merchants, corporations and "
                                   r"governments (?:to )?secure their digital assets across each of these five layers\.", k.flat).group(0))
            ai_txt = (f"the FY{fy} 10-K names no generative AI, and its AI is Mastercard's own analytics ('{ai}') and a subject of data "
                      "regulation")
        theme_words = {
            "CLOUD": cloud_txt,
            "ECOMMERCE": (f"the FY{fy} 10-K's e-commerce is a payments field in which Mastercard's own payment programs compete ('{ecom}'), "
                          "not a retailer's"),
            "STREAMING": f"the FY{fy} 10-K names no streaming",
            "ENERGY_TRANSITION": (f"the FY{fy} 10-K names climate change only among the events that could interrupt its systems ('{clim}')"
                                  + (f" and its own emissions initiatives ('{ghg}')" if ghg else "")
                                  + "; Mastercard holds no reserves or refinery"),
            "EV": f"the FY{fy} 10-K names no electric vehicle",
            "GENAI": ai_txt,
            "GLP1": f"the FY{fy} 10-K names no GLP-1 drug, obesity or weight loss",
        }
        crypto = k.quote(re.search(r"(?:Technological changes[^.]*?(?:cryptocurrency|digital assets)[^.]*\.|The payments industry is "
                                   r"subject to rapid and significant technological changes, including new technologies and changes to "
                                   r"existing technologies \(such as (?:cryptocurrency|digital assets) and blockchain[^.]*\.)",
                                   k.flat).group(0))
        own = k.quote({
            2021: ("During 2021, we announced the expansion of several programs that enabled consumers to either use their cards to purchase "
                   "cryptocurrencies or to convert their cryptocurrencies back into fiat currencies at their respective financial "
                   "institutions."),
            2022: ("Helping consumers safely and easily purchase cryptocurrencies and non-fungible tokens (“NFTs”) as well as enabling "
                   "consumers to spend their converted crypto holdings on Mastercard card offerings and cash out their crypto wallets using "
                   "Mastercard Send"),
            2023: ("Helping consumers safely and easily purchase cryptocurrencies and non-fungible tokens (“NFTs”) as well as enabling "
                   "consumers to spend their converted crypto holdings on Mastercard card offerings and cash out their crypto wallets using "
                   "Mastercard Send"),
            2024: ("We work with a wide range of crypto players to enable consumers to buy cryptocurrencies on card and spend those balances "
                   "anywhere our brands are accepted."),
            2025: ("Our solutions enable consumers to use our cards to purchase digital assets and spend those balances across our acceptance "
                   "network using crypto co-brand cards."),
        }[fy])
        # EPS: the ten fiscal years to the latest one
        eps = dict(prev["eps_normalized"])
        eps_src = dict(prev["eps_sources"])
        for y in years:
            if y in GAAP_EPS or y in (2019, 2020):
                eps[str(y)], eps_src[str(y)] = gaap3[y], S[key]
        revenue = {**prev["revenue_usd_b"], **{str(y): round(rev[y] / 1000, 6) for y in years}}
        revenue_src = {**prev["revenue_sources"], **{str(y): S[key] for y in years}}
        shares = {**prev["diluted_shares_m"], **{str(y): v for y, v in shy.items()}}
        shares_src = {**prev["shares_sources"], **{str(y): S[key] for y in shy}}
        keep = lambda dd: {y: dd[y] for y in sorted(dd) if int(y) > fy - 10}
        eps, eps_src, revenue, revenue_src, shares, shares_src = map(keep, (eps, eps_src, revenue, revenue_src, shares, shares_src))
        assert sorted(eps) == sorted(revenue) == sorted(shares) == [str(y) for y in range(fy - 9, fy + 1)], fy
        carried = {y: s for y, s in revenue_src.items() if s != S[key]}
        pre, tax_rate = d["pre"], round(d["tax"] / d["pre"], 4)
        op_adj = opv[0] + d["sp"]
        comp = {y: v for y, v in {2017: 4.58, 2018: 6.49}.items() if str(y) in eps}
        norm = (norm_rule + "; " + (", ".join(f"FY{y} ${x:.2f}" for y, x in sorted(comp.items()))
                                    + " are the company's figures (the Q4 releases; GAAP " + ", ".join(
                                        f"${v:.2f}" for y, v in {2017: 3.65, 2018: 5.60}.items() if y in comp) + "); " if comp else "")
                + "the years from FY2019 are GAAP ("
                + ", ".join(f"FY{y} ${eps[str(y)]:.2f}" + (f", the company's non-GAAP ${NG_EPS[y]:.2f}" if y in NG_EPS else "")
                            for y in range(2019, fy + 1))
                + "), the company's non-GAAP figures still excluding the gains and losses on equity investments, which recur"
                + ("; the earlier years' company figures are as first published (FY2016 $3.77" + ("; FY2013 $2.61, FY2015 $3.43; FY2014 "
                                                                                                    "GAAP $3.10" if fy == 2021 else "")
                   + ")" if fy <= 2025 and "2016" in eps else ""))
        v = {**prev, "published": pub, "fy_label": f"FY{fy % 100:02d}",
             "sources": [S[key]] + gross_src + [x for x in dict.fromkeys([eps_src[y] for y in sorted(eps_src)] + list(carried.values())
                                                                          + [shares_src[y] for y in sorted(shares_src)]) if x != S[key]],
             "why": " ".join(f"'{q}'" for q in quotes) + ("; no 10-K calls the business cyclical (the economy and spending are a 'why', "
                                                          "not the company's own label: the LOW, SHW, JPM and V reading), so the kind is "
                                                          "DURABLE"),
             "why_tail_builder": True,
             "eps_normalized": eps, "eps_sources": eps_src, "eps_excluded": {}, "eps_first_excluded": {},
             "revenue_usd_b": revenue, "revenue_sources": revenue_src, "diluted_shares_m": shares, "shares_sources": shares_src,
             "carried_from": {"revenue": {y: s for y, s in sorted(carried.items())},
                              "diluted_shares": {y: s for y, s in sorted(shares_src.items()) if s != S[key]}},
             "item6": item6,
             "normalization": norm, "theme_words": theme_words, "crypto_quote": crypto, "crypto_own_quote": own,
             "crypto_note": (f"the FY{fy} 10-K names {'cryptocurrency' if 'cryptocurrency' in crypto else 'digital assets'} among the "
                             "technological changes and crypto natives among the emerging players that could disrupt traditional "
                             "financial markets, and names crypto programs of Mastercard's own"),
             "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${opv[0]:,.1f}M" + (
                 f" plus the special items in operating expenses (${d['opex']:,.0f}M as reported, ${d['opex_ng']:,.0f}M excluding them, "
                 f"the Q4 {fy} release)" if d["sp"] else "") + f" over net revenue ${rev[fy]:,.1f}M"),
             "prev_fy_pretax_margin_note": (f"FY{fy % 100:02d} income before income taxes on the EPS basis: ${pre:,.0f}M (GAAP), over net "
                                            f"revenue ${rev[fy]:,.0f}M (the Q4 {fy} release)"),
             "rows": [item6, sel_ln, de_ln, sh_ln, op_ln, ocf_ln, ppe_ln, sw_ln, cash_ln] + grp_rows + rows_extra + d["rows"]}
        if fy >= 2022:
            v["business_line"] = ("payments network: net revenue from the payment network and from value-added services and solutions, "
                                  "each net of rebates and incentives")
        if ntg is None:
            v["gross_note"] = GROSS_NOTE
        ocf_v, capex_v = ocf[0], ppe[0] + sw[0]
        v.update({"prev_fy_op_margin": r2(op_adj / rev[fy] * 100), "prev_fy_pretax_margin": r2(pre / rev[fy] * 100),
                  "tax_rate": tax_rate,
                  "tax_note": f"FY{fy % 100:02d} tax rate on the EPS basis: ${d['tax']:,.0f}M over ${d['pre']:,.0f}M (GAAP) (the Q4 {fy} release)",
                  "fcf_b": round((ocf_v + capex_v) / 1e3, 3), "fcf_label": f"FY{fy % 100:02d}",
                  "fcf_note": (f"net cash provided by operating activities ${ocf_v:,.0f}M less purchases of property and equipment and "
                               f"capitalized software ${-capex_v:,.0f}M"),
                  "cash_b": round(cash[0] / 1e3, 3), "groups": groups, "groups_basis": groups_basis,
                  "prev_fy_net_to_gross": ntg, "prev_fy_sales_growth": r1(pct(rev[fy - 1], rev[fy]))})
        vintages.append(v)
        prev = v
    assert vintages[-1]["eps_normalized"] == {"2016": 3.77, "2017": 4.58, "2018": 6.49, "2019": 7.94, "2020": 6.37, "2021": 8.76,
                                              "2022": 10.22, "2023": 11.83, "2024": 13.89, "2025": 16.52}, vintages[-1]["eps_normalized"]

    # ── the quarterly prints ──
    prints, prior = [], {}
    q321 = F("0001141391-21-000182", "10-Q*")
    g9_ln, g9v = q321.row(r"^Gross revenue \| 7,826 \| 5,935 \| 21,473 \| 17,190$")
    gross_check = {2021: (g9v[2], g9v[3], g9_ln)}
    q3_src = {2021: next(k for k, s in facts["sources"].items() if s["title"] == "Mastercard Incorporated Form 10-Q for Q3 2021")}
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
        t1 = recon(r, f"Three Months Ended {MONTH_END[qn]}, {yr}")
        t0 = recon(r, f"Three Months Ended {MONTH_END[qn]}, {yr - 1}")
        assert t1 and t0, q
        g_ln, gc, n_ln, nc, items, hdr = t1
        g0_ln, gc0, n0_ln, nc0, items0, hdr0 = t0
        assert (gc["opex"], gc0["opex"]) == (ox[0], ox[1]) and (gc["eps"], gc0["eps"]) == (eg[0], eg[1]), (q, gc, gc0, ox, eg)
        if "rev" in gc:
            assert (gc["rev"], gc0["rev"]) == (rv[0], rv[1]), q
        rev_adj = [(gc.get("rev", 0) - nc.get("rev", gc.get("rev", 0))), (gc0.get("rev", 0) - nc0.get("rev", gc0.get("rev", 0)))]
        sp = [gc["opex"] - nc["opex"], gc0["opex"] - nc0["opex"]]
        # gross revenues
        gross_later, gross_note = None, None
        if qacc and idx < no_gross_idx:
            t = F(qacc, "10-Q*")
            g_rl, gv = t.row(r"^Gross revenue \| [\d,]+ \| [\d,]+")
            gross_m, gross_prior_m = gv[0], gv[1]
            g_rows = [g_rl]
            g_txt = f"gross revenue ${gv[0]:,.0f}M vs ${gv[1]:,.0f}M (the 10-Q's revenue table, its own year-ago column)"
            gross_src, gross_pub = S["q" + q], qpub
            if qn == 3:
                gross_check[yr] = (gv[2], gv[3], g_rl)
                q3_src[yr] = S["q" + q]
        elif idx >= no_gross_idx:    # no 10-Q or 10-K reports gross revenue from 2023: n/r on every date
            if qacc:
                t = F(qacc, "10-Q*")
                assert not re.search(r"(?m)^Gross revenues? \|", t.text) and not re.search(r"(?m)^Rebates and incentives", t.text), q
                pn_ln, _ = t.row(r"^Payment network \| [\d,]+ \| [\d,]+")
                g_rows = [pn_ln]
            else:
                g_rows = []
            assert "gross revenue" not in r.flat.lower(), q
            gross_m = gross_prior_m = None
            g_txt = "gross revenue not reported (" + GROSS_NOTE + ": the net-to-gross signal is n/r)"
            gross_note = GROSS_NOTE
            gross_src, gross_pub = None, pub
        else:                        # Q4 2021 and Q4 2022: n/r until the 10-K or the recast 8-K
            assert "gross revenue" not in r.flat.lower(), q
            gross_m = gross_prior_m = None
            g_rows = []
            g_txt = "gross revenue not reported (the release prints none and no presentation is filed: the net-to-gross signal is n/r)"
            gross_src, gross_pub = None, pub
            g9, g90, g9row = gross_check[yr]
            if yr == 2021:
                kk = F(TENK_FY[2021][0], "10-K*")
                ky_ln, ky = kk.row(r"^Gross revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ")
                gl = {"published": TENK_FY[2021][1], "source": S["k21"], "gross_m": ky[0] - g9, "gross_prior_m": ky[1] - g90,
                      "rows": [ky_ln, g9row],
                      "note": (f"gross revenue: the FY2021 10-K's year (${ky[0]:,.0f}M vs ${ky[1]:,.0f}M) less the Q3 2021 10-Q's nine "
                               f"months (${g9:,.0f}M vs ${g90:,.0f}M), from the 10-K's date (the 2016 gross_later encoding)")}
            else:
                gl = {"published": RECAST[1], "source": S["x23"], "gross_m": recast["gross"][2022] - g9,
                      "gross_prior_m": recast["gross"][2021] - g90, "rows": recast["rows"][:4] + [g9row],
                      "note": (f"gross revenue: the FY2022 gross revenue of the 8-K of 2023-02-14's historical presentation (the four "
                               f"sources, ${recast['gross'][2022]:,.0f}M vs ${recast['gross'][2021]:,.0f}M; the FY2022 10-K prints none) "
                               f"less the Q3 2022 10-Q's nine months (${g9:,.0f}M vs ${g90:,.0f}M), from the 8-K's date (the gross_later "
                               "encoding)")}
            gross_later = gl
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
        pp = prints[-1] if prints else old_prints["Q3 2021"]
        prev_q_m, pr_ln = pp["raw"]["sales_m"], pp["rows"]["rev"]
        period_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn]
        raw = {"sales_m": rv[0], "sales_prior_m": rv[1], "sales_prev_q_m": prev_q_m,
               "gross_m": gross_m, "gross_prior_m": gross_prior_m,
               "opex_m": ox[0], "opex_prior_m": ox[1], "special_m": sp[0], "special_prior_m": sp[1],
               "op_income_m": op[0], "op_income_prior_m": op[1], "receivables_m": ar[0], "receivables_prior_m": ar_prior_m}
        rows = {"rev": rv_ln, "opex": ox_ln, "op": op_ln, "eps": eg_ln, "sh": sh_ln, "ar": ar_ln, "cash": cash_ln, "ltd": ltd_ln,
                "ar_prior": ar0_ln, "prev_q_revenue": pr_ln, "recon": g_ln, "recon_ng": n_ln, "recon_prior": g0_ln,
                "recon_ng_prior": n0_ln}
        for j, gr in enumerate(g_rows):
            rows[f"gross{j + 1}"] = gr
        der = derived_nr(raw)
        el = ELSEWHERE.search(r.flat)
        assert el, q
        elsewhere = r.quote(el.group(0))
        eps_note = (f"diluted EPS {fmt(eg[0])} vs {fmt(eg[1])} as reported (GAAP: the company's non-GAAP EPS also excludes gains and losses "
                    f"on equity investments, which recur; its figures {fmt(nc['eps'])} vs {fmt(nc0['eps'])})")
        lab = lambda its: ", ".join(re.sub(r"\s*\d+(,\d+)*$", "", x) for x in its if not x.startswith("(Gains)")) or "none"
        if any(sp):
            special_note = (f"operating expenses ${ox[0]:,.0f}M as reported and ${nc['opex']:,.0f}M excluding special items, against "
                            f"${ox[1]:,.0f}M and ${nc0['opex']:,.0f}M a year earlier (the release's reconciliation; the quarter's items: "
                            f"{lab(items)}; the year-ago quarter's: {lab(items0)}): the special items in operating expenses leave the "
                            "operating margin and the expense signal, as the reconciliation does")
        else:
            special_note = "no special item in either quarter's operating expenses (the release's reconciliation)"
        note = None
        if any(rev_adj):
            note = (f"the release's reconciliation also adjusts net revenue for the Russia-related impacts (${rv[0]:,.0f}M as reported, "
                    f"${nc['rev']:,.0f}M adjusted; a year earlier ${rv[1]:,.0f}M and ${nc0.get('rev', rv[1]):,.0f}M): net revenue stays as "
                    "reported")
        p = {"quarter": q, "fy": yr, "q": qn, "published": pub, "source": S["r" + q], "release": G.rel_day(pub, filed),
             "release_time": filed, "period_end": f"{yr}-{period_end}", "raw": raw, "rows": rows,
             "extra_sources": [x for x in dict.fromkeys(([gross_src] if gross_src and gross_src != S["r" + q] else []) + [ar_prior_src])
                               if x != S["r" + q]],
             "gross_published": gross_pub, **der,
             "sales_b": round(raw["sales_m"] / 1000, 3), "eps_q": eg[0], "eps_q_prior": eg[1], "diluted_shares_m": sh[0],
             "receivables_b": round(raw["receivables_m"] / 1000, 3), "cash_b": round(cash[0] / 1000, 3),
             "sales_note": (f"net revenue ${raw['sales_m']:,.1f}M vs ${raw['sales_prior_m']:,.1f}M a year earlier, ${prev_q_m:,.1f}M the "
                            f"quarter before; {g_txt}"),
             "receivables_note": f"accounts receivable ${raw['receivables_m']:,.1f}M ({yr}-{period_end}) vs ${ar_prior_m:,.1f}M a year earlier ({day})",
             "eps_note": eps_note, "eps_basis": "GAAP",
             "shares_note": f"diluted weighted average shares {sh[0]:.0f}M (the release rounds to millions)",
             "debt_note": f"long-term debt ${ltd_v[0]:,.1f}M",
             "special_note": special_note,
             "next_print": f"Q{qn % 4 + 1} {yr + (1 if qn == 4 else 0)} print",
             "outlook_words": None, "outlook_fy": yr + 1 if qn == 4 else yr, "outlook_headings": None,
             "outlook_elsewhere": elsewhere, "note": note}
        if gross_later:
            p["gross_later"] = gross_later
        if gross_note:
            p["gross_note"] = gross_note
        prior[q] = {"ar_ln": ar_ln, "ar_m": ar[0], "src": S["r" + q], "period_end": f"{yr}-{period_end}"}
        if qn == 4:
            d = fy_data[yr]
            a_ = {"fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": GAAP_EPS[yr], "revenue_usd_b": round(d["rev"] / 1000, 6),
                  "diluted_shares_m": d["sh"],
                  "normalization_note": (f"FY{yr % 100:02d} ${GAAP_EPS[yr]:.2f} (GAAP; the company's non-GAAP {fmt(NG_EPS[yr])} also removes "
                                         f"the equity-investment marks), from the Q4 {yr} release until the FY{yr} 10-K"),
                  "op_margin": r2((d["op"] + d["sp"]) / d["rev"] * 100),
                  "op_margin_note": (f"FY{yr % 100:02d} operating income ${d['op']:,.1f}M" + (
                      f" plus the special items in operating expenses (${d['opex']:,.0f}M as reported, ${d['opex_ng']:,.0f}M excluding "
                      "them)" if d["sp"] else "") + f" over net revenue ${d['rev']:,.1f}M (the Q4 release)"),
                  "pretax_margin": r2(d["pre"] / d["rev"] * 100),
                  "pretax_margin_note": (f"FY{yr % 100:02d} income before income taxes on the EPS basis, ${d['pre']:,.0f}M (GAAP), over net "
                                         "revenue (the Q4 release's statement)"),
                  "sales_growth": r1(pct(d["rev0"], d["rev"])), "tax_rate": round(d["tax"] / d["pre"], 4),
                  "tax_note": f"FY{yr % 100:02d} tax rate on the EPS basis",
                  "rows": list(d["rows"]),
                  "net_to_gross": None,
                  "groups": [["Net revenue", round(d["rev"] / 1000, 3), r1(pct(d["rev0"], d["rev"]))]],
                  "groups_basis": (f"FY{yr % 100:02d} net revenue (the Q4 release prints no gross revenue or category split); growth on "
                                   "the year before")}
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

    # ── the 8-Ks that add text only: the 2021 Russia and Ukraine shares (history) and the 2025-2027 objectives (multi-year words) ──
    o22 = F(OTHER8K[0][1], "8-K*")
    o22.quote("As a point of reference, in 2021, about 4% of our net revenues were derived from business conducted within, into and out of "
              "Russia, and similarly approximately 2% of our net revenues were related to Ukraine.")
    o24 = F(OTHER8K[1][1], "8-K*")
    for ln in (r"^•Net revenue compound annual growth rate \(“CAGR”\) % \| High-end of low-double-digits$",
               r"^•Annual operating margin percentage \| Minimum 55%$", r"^•Earnings per share CAGR % 2,3 \| Mid-teens$"):
        o24.row(ln)

    dividends = list(facts["dividends"])
    for fy, rate in ((2021, 0.49), (2022, 0.57), (2023, 0.66), (2024, 0.76), (2025, 0.87)):
        k = F(TENK_FY[fy][0], "10-K*")
        rx = re.search(r"On ((?:November|December) \d+, " + str(fy) + r"), our Board of Directors declared a quarterly cash dividend of \$"
                       + f"{rate:.2f}" + r" per share paid on [^.]*\.", k.flat)
        if rx:
            when, quote = rx.group(1), k.quote(rx.group(0))
        else:                        # the FY2025 10-K states it in its table
            quote, vv = k.row(rf"^(December \d+, {fy}) \| {rate:.2f} \| ")
            when = quote.split(" |")[0]
        dividends.append({"published": TENK_FY[fy][1], "quarterly": rate, "source": S[f"k{fy % 100:02d}"],
                          "note": f"${rate:.2f} a quarter, declared {when} (the FY{fy} 10-K, the first filing that states it)",
                          "quote": quote})

    facts["history_vintages"] = facts["history_vintages"] + vintages
    facts["prints"] = facts["prints"] + prints
    facts["dividends"] = dividends
    facts["sources"] = dict(sorted(facts["sources"].items(), key=lambda kv: int(kv[0][2:])))
    # every 2008-2021 fact unchanged
    old = json.loads(before)
    assert facts["prints"][:58] == old["prints"] and facts["history_vintages"][:15] == old["history_vintages"]
    assert all(facts["sources"][k] == v for k, v in old["sources"].items()) and facts["dividends"][:11] == old["dividends"]
    assert facts["rule_t"] == old["rule_t"] and facts["guides"] == old["guides"]
    with open(a.sheet, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(R, "checklist_ma_2226.json"), "w", encoding="utf-8") as fh:
        json.dump(G.CHECK, fh, indent=1, ensure_ascii=False)
    print(f"wrote {a.sheet}: {len(facts['prints'])} prints, {len(facts['history_vintages'])} vintages, "
          f"{sum(len(v) for v in G.CHECK.values())} new checked strings")
    for p in prints:
        print(p["quarter"], p["published"], p["sales_pct"], p["net_to_gross_bp"], p["opex_gap_pp"], p["receivables_gap_pp"],
              p["op_margin_bp"], p["eps_q"], p["eps_q_prior"], p["raw"]["special_m"], p["raw"]["special_prior_m"])
    for v in vintages:
        print(v["fy_label"], v["published"], v["prev_fy_net_to_gross"], v["prev_fy_op_margin"], v["prev_fy_pretax_margin"], v["tax_rate"],
              v["fcf_b"], v["groups"])


def derived_nr(raw):
    """gen_ma.derived, with the net-to-gross share None where a print reports no gross revenue."""
    if raw["gross_m"] is not None:
        return G.derived(raw)
    d = G.derived({**raw, "gross_m": 1.0, "gross_prior_m": 1.0})
    d.update(net_to_gross=None, net_to_gross_bp=None)
    return d


if __name__ == "__main__":
    main()
