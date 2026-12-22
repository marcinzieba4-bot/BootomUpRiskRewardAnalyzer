#!/usr/bin/env python3
"""
Build META retrospective models from the dated fact sheet (retro/facts/META.json).

The META sibling of build_goog.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with
the GOOG signal set, monthly active user growth where GOOG has its receivables gap, and Facebook's own rule-T thresholds
(retro/templates/meta_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage and prints whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's META series from 2012-05-18 is Facebook, Inc.'s
     Class A common stock, NASDAQ: FB; it records no split or distribution, so every price is the close as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

META is the series key and Yahoo's symbol; the models print the name and symbol of the date (Facebook, Inc., NASDAQ: FB; the BKR
encoding). The fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "META"; decided before any META
model was built or scored):
  - the listing (method r2, "A listing inside the window"): no META stock traded before 2012-05-18, so no date before it is built
    and no pre-IPO price stands in (the CTVA and KMI rule); the P/E window runs from the listing ('pe_window_start');
  - EPS: GAAP diluted EPS attributable to Class A and Class B common stockholders, each year from the latest filing that reports it,
    the S-1/A's pre-IPO years included (the AVGO and GOOG rule); FY2007 and FY2008 are losses and the first years, so the history
    starts with FY2009; FY2012 ($0.01) is distorted by the IPO's Pre-2011 RSU expense (the AAPL FY2002 test) and has no figure
    excluding only it (the non-GAAP EPS also removes recurring share-based compensation), so it is excluded as the latest year
    (the NKE FY2018 rule): its own days leave the P/E window ('ex-FY12');
  - current-FY EPS: no filing of the period gives an EPS guide, so the last full year in the history stands (the rollover rule);
  - forward revenue growth: no filing of the period guides revenue in numbers, so the latest quarter's revenue growth stands in
    (the UNP rule), plus the net buyback (dilution) of the history's diluted shares;
  - guided margin step: none (no margin guide); the margin signal uses the latest quarter's operating-margin change.
The kind is DURABLE: no filing calls the business cyclical (the S-1/A and the 10-K name a season, not a cycle). No disruption theme in
taxonomy_eras.json is live for a social network and advertising company on these dates (OFFSHORE is scoped to IT services, CLOUD from
2012-10-30 to public cloud displacing on-premise IT), so the builder refuses events, guides, dividends, listings, company names and
splits until an encoding is decided, and any theme that goes live until its scope is read for META.

2014-2017 (retro/README.md, "META 2014-2017"; gen_meta_1417.py): the same rules. FY2013-FY2016 are GAAP and kept (no filing lists a
one-off), each Q4 print's year extending the history until its 10-K; FY2012 stays excluded ('ex-FY12'). Still no guide, dividend,
listing, name change or split in any filing (the 2016 Class C stock dividend was proposed and withdrawn, never paid). The first share
repurchase program (the 8-K of 2016-11-18) is text only ('buyback_programs'); the repurchases from Q1 2017 reach BASE only through the
history's diluted shares. ECOMMERCE, STREAMING and ENERGY_TRANSITION are read as out of scope: their scopes name physical retail, linear
TV and fossil reserves, and no Facebook 10-K of the period names the cloud, e-commerce, streaming, cord-cutting, climate or oil (asserted
in the generator). The outlook words are now named by the vintage's own document (a text fix: the 2013-02-01 model named the FY2012 10-K
one trading day early).

2018-2021 (retro/README.md, "META 2018-2021"; gen_meta_1821.py): the same rules. FY2017-FY2020 are GAAP and kept (the releases give the
per-share effects of the 2017 Tax Act, the 2019 FTC and Altera charges and the 2020 tax election, never an EPS without them, and no year
meets the AAPL FY2002 test or its mirror); each 10-K vintage holds the ten fiscal years to its latest one (FY2009 leaves with the FY2019
10-K, FY2010 with the FY2020 10-K), FY2012 still excluded. Two encodings are new:
  - 'guides': the only revenue guide in numbers in any filing of the period, the Q3 2021 release's fourth-quarter total revenue range
    ($31.5-34 billion), is read as next-quarter revenue growth against the year-ago quarter as its release published it (the CRM and
    NFLX rule) on the dates from its print to the next print; every other outlook (the 2020-2021 releases' outlook commentary: revenue
    words and total expense ranges, a cost component) is shown in the guide text, display only;
  - 'company_names': Meta Platforms, Inc. from the 8-K of 2021-10-28 (counted from 2021-10-29); the symbol stays FB, as that 8-K states
    only an intention to change it.
EV (2020-01-01) and CRYPTO (2020-10-21) are read as out of scope: their scopes name combustion powertrains and payments networks, banks,
exchanges and remittance; no Facebook 10-K names electric vehicles, and the FY2019 and FY2020 10-Ks name blockchain only as Facebook's own
proposed payments project (Libra, then Diem), not a business of Facebook's that crypto displaces. From the FY2017 10-K the "why" quotes
the vintage's own reading of the theme words ('theme_words').

2022-2026 (retro/README.md, "META 2022-2026"; gen_meta_2226.py): the same rules. FY2021-FY2025 are GAAP and kept (the releases give the
per-share or tax-rate effects of the 2022-2023 restructuring, the 2023 legal accrual and the 2025 income tax charge, never a year's EPS
without them, and no year meets the AAPL FY2002 test or its mirror); each 10-K reserves Item 6, so each vintage takes three years from its
statement of income and carries the earlier ones, the ten fiscal years to the latest (FY2012, excluded, leaves with the FY2022 10-K). New
encodings:
  - every release's CFO outlook commentary gives the next quarter's total revenue range ('guides', the 2021 encoding, now on every date);
  - 'listings': NASDAQ: META from 2022-06-09, the effective date the 8-K of 2022-05-31 states (the SPGI and NEE encoding);
  - 'dividends': $0.50 a quarter from the 8-K with the Q4 2023 release, $0.525 from the Q1 2025 10-Q (the first filing that states it),
    annualized (the PYPL encoding);
  - from the Q1 2024 release no filing reports Facebook monthly active users (the FY2023 10-K says so), so the signal is n/r and scores
    BASE through meta2_engine.py.tmpl, the None-tolerant copy; the Family daily active people line is shown, display only.
GENAI (2022-11-30) and GLP1 (2023-08-08) are read as out of scope: their scopes name software seats, IT services, professional
information, search, education and mobility, and snacks, beverages and devices, not a social network or online advertising; the 10-Ks
name generative AI as Meta's own investments and products (and, in the FY2025 10-K, AI as a field Meta competes in), quoted in the "why"
('theme_words', text only).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after the release's date (the release's date being the next trading day for a release after the close).

Output goes to staging/retrospective/META until the series is added to the archive (--out archive/retrospective/META).

Usage
  python3 retro/build_meta.py --weekly 2012-05-14 2013-12-31
  python3 retro/build_meta.py --weekly 2014-01-01 2017-12-29
  python3 retro/build_meta.py 2012-05-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/META/<AS_OF>
"""
import argparse
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "META.json")
ENGINE = os.path.join(HERE, "templates", "meta_engine.py.tmpl")
# (META 2022-2026) the None-tolerant copy for the prints without Facebook monthly active users (from the Q1 2024 release)
ENGINE2 = os.path.join(HERE, "templates", "meta2_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "META")
SYMBOL = "META"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (35, 78, 121, 186), "gross_margin": (-4030, -1880, 280, 1690), "opex_gap": (208, 56, -96, -142),
                     "mau": (24, 39, 54, 69), "op_margin": (-4620, -500, 3630, 6080)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "mau": (1, False),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
# the live themes whose scope has been read for META (from CLOUD's 2012-10-30 the 'why' quotes every live theme's registered scope)
THEMES_READ = (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"], ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],               # 2018-2021: read on the
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],     # FY2017-FY2020 10-Ks
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],           # 2022-2026: read
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"])   # on FY2021-FY2025
# each live theme's subject, for the summary line (2014-2017: read on the FY2013-FY2016 10-Ks, none of which names the cloud,
# e-commerce, streaming, cord-cutting, climate, greenhouse gases or oil; retro/README.md, "META 2014-2017")
THEME_SUBJECT = {"OFFSHORE": "IT services", "CLOUD": "on-premise IT", "ECOMMERCE": "physical retail",
                 "STREAMING": "linear TV and pay-TV", "ENERGY_TRANSITION": "fossil reserves and refining",
                 "EV": "combustion powertrains and fuel retail", "CRYPTO": "payments networks, banks, exchanges and remittance",
                 "GENAI": "software seats, IT services, professional information, search, education content and mobility",
                 "GLP1": "snacks, beverages and medical devices"}


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: Facebook's fiscal year is the calendar year."""
    return int(day[:4])


def pct(a, b):
    return (b / a - 1) * 100


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions, (prior, current)), or the company's stated MAU growth."""
    if k == "revenue":
        return round(pct(*r["revenue_m"]) + 0.0, 2)
    if k == "gross_margin":
        (c0, c1), (a0, a1) = r["cost_m"], r["revenue_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_m"], r["revenue_m"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1), (g0, g1), (a0, a1) = r["rd_m"], r["sm_m"], r["ga_m"], r["revenue_m"]
        return round(pct(d0 + s0 + g0, d1 + s1 + g1) - pct(a0, a1) + 0.0, 2)
    return float(r["mau_pct"])


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent or points and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derived(r):
    """A print's margins, growth and gaps from its raw published figures ($ millions); the generator's function."""
    r1 = lambda x: round(x + 0.0, 1)
    r2 = lambda x: round(x + 0.0, 2)
    gm, gm0 = (r["sales_m"] - r["cost_m"]) / r["sales_m"] * 100, (r["sales_prior_m"] - r["cost_prior_m"]) / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    ox, ox0 = r["rd_m"] + r["sm_m"] + r["ga_m"], r["rd_prior_m"] + r["sm_prior_m"] + r["ga_prior_m"]
    return dict(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=r1(pct(r["sales_prior_m"], r["sales_m"])),
                seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])), gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100),
                op_margin=r2(om), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)),
                opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_m"], r["sales_m"])))


def check_print(p):
    """Re-derive a print's margins, growth and gaps from its raw figures; they must match the fact sheet."""
    for k, v in derived(p["raw"]).items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def money_m_(x):
    return f"${x:,.0f}M"


def _pct_range_(a, b):
    return f"{a:+.1f}%" if a == b else f"{a:+.1f}% to {b:+.1f}%"


def _usd_b(x):
    return f"${x:.3f}B" if x >= 0 else f"$({-x:.3f})B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    listing = facts["listing"]
    if as_of < listing["date"]:
        sys.exit(f"{as_of}: no META stock traded before its listing on {listing['date']} (no pre-IPO price stands in)")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits"), "Yahoo's META series records a split: encode it (the 'splits' rule) first"
    fx = retro_tool.split_factor(chart, as_of)
    assert fx == 1.0, (as_of, fx)
    px = dict(raw)
    # no filing of the period guides revenue, EPS or a margin in numbers, declares a dividend, moves the listing, renames the company
    # or splits the stock, and no theme event is encoded: the builder refuses any such fact until its encoding is decided
    for kind in ("splits", "events"):          # (2022-2026: 'listings' and 'dividends' are encoded below)
        if [x for x in facts.get(kind, []) if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the META builder has no encoding for {kind}; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # a distorted year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    assert latest.get("role") != "previous quarter only", (as_of, latest["quarter"])
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing of the period, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label_short = (f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (FY" +
                       ", FY".join(f"{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + " excluded)") if cur_fy > last_fy + 1 else eps_label
    # ── forward revenue growth: the next quarter's revenue guide where a filing gives one in numbers (2018-2021: the Q3 2021 release's
    #    fourth-quarter range, read against the year-ago quarter as its release published it), else the latest quarter's revenue
    #    growth (the UNP rule) ──
    qg = [g for g in facts.get("guides", []) if g["published"] <= as_of and g.get("quarter") == next_q and g["published"] >= latest["published"]
          and "q_rev_guide_usd_b" in g]
    if qg:
        g = qg[-1]
        fwd = [round(pct(g["year_ago_q_rev_m"], x * 1000), 2) for x in g["q_rev_guide_usd_b"]]
        fwd_label = (f"{next_q} revenue guide ${g['q_rev_guide_usd_b'][0]:g}-{g['q_rev_guide_usd_b'][1]:g}B vs "
                     f"{money_m_(g['year_ago_q_rev_m'])} a year earlier")
        fwd_short, fwd_period = f"{next_q.split()[0]} guide YoY", next_q
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    # the outlook words are the vintage's own document's (a Q4 print extends the years, not the words; the 2014-2017 fix: before it
    # the Q4 2012 print's date named the FY2012 10-K, one trading day before that 10-K, for the S-1/A's words)
    base_label = vintages[-1]["fy_label"]
    doc = "S-1/A" if base_label == "FY11" else f"FY20{base_label[2:]} 10-K"
    words = f"; in words, the {doc}: '{h['outlook_words']}' (display only)" if h.get("outlook_words") else ""   # (none from FY2022)
    guide_text = (f"{next_q}: no revenue, EPS or margin guide in numbers in any filing; the latest quarter's revenue growth stands in "
                  f"(the UNP rule); in words only, the {doc}: '{h['outlook_words']}' (display only)")
    cat3 = (f"(3) A {next_q} revenue guide — none: Facebook gives no revenue, EPS or margin outlook in any filing; daily active "
            + ("users, mobile monthly active users and the advertising revenue line are in each release" if latest.get("mobile_reported", True)
               else "users and the advertising revenue line are in each release (mobile user counts no longer, from Q1 2017)"))
    if latest.get("outlook_note"):     # from Q1 2020 the releases carry an outlook commentary (2018-2021)
        if qg:
            guide_text = (f"{next_q}: revenue guide in numbers, {fwd_label} ({g['source']}"
                          + ("" if g["quote"] in latest["outlook_note"] else f": '{g['quote']}'") + "), no EPS or margin guide; "
                          f"{latest['outlook_note']}{words}")
            cat3 = (f"(3) The {next_q} revenue guide, {_pct_range_(*fwd)} YoY: the first revenue outlook in numbers in any Facebook "
                    "filing; daily active users and the advertising revenue line are in each release")
            if g != facts["guides"][0]:    # (2022-2026) every release's next-quarter range
                cat3 = (f"(3) The {next_q} revenue guide, {_pct_range_(*fwd)} YoY: each release's outlook commentary gives the next "
                        "quarter's total revenue range; " + ("Facebook daily active users" if latest["mau_pct"] is not None else
                                                              "Family daily active people") + " and the advertising revenue line are in each release")
        else:
            guide_text = (f"{next_q}: no revenue, EPS or margin guide in numbers in any filing; the latest quarter's revenue growth stands "
                          f"in (the UNP rule); {latest['outlook_note']}; in words, the {doc}: '{h['outlook_words']}' (display only)")
            cat3 = (f"(3) A {next_q} revenue guide — none in numbers: the release's outlook commentary gives revenue in words and a total "
                    "expense range (a cost component); daily active users and the advertising revenue line are in each release")
    fwd_note = "no revenue guide in any filing: the latest quarter's revenue growth (the UNP rule)"
    if qg and g != facts["guides"][0]:             # (2022-2026) the comment names the guide it carries
        fwd_note = "the next quarter's revenue guide against the year-ago quarter (the CRM and NFLX rule)"
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: never declared or paid to 2023; from the 8-K with the Q4 2023 release the latest declared rate, annualized ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    divs = [x for x in facts.get("dividends", []) if x["published"] <= as_of]
    if divs:
        d_ = divs[-1]
        dividend, dividend_note = d_["annual"], (f"${d_['quarterly']:.3f} a quarter, annualized: '{d_['quote']}' ({d_['doc']}, "
                                                 f"{d_['source']}, {d_['published']})").replace(".500 a quarter", ".50 a quarter")
    exchange, symbol = h["exchange"], h["listed_symbol"]
    lst = [x for x in facts.get("listings", []) if x["published"] <= as_of and x["effective"] <= as_of]
    if lst:                                    # the symbol of the date (the 8-K of 2022-05-31: META from 2022-06-09)
        exchange, symbol = lst[-1]["exchange"], lst[-1]["symbol"]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[i]][2] / px[common[i - 1]][2]) for i in range(1, len(common))]
    rm = [math.log(spx[common[i]][2] / spx[common[i - 1]][2]) for i in range(1, len(common))]
    if len(ra) >= 2:            # realized volatility and beta need at least two daily returns since the listing (the AVGO rule)
        ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
        vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
        beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    else:
        vol = beta = None
    eps = {**eps_hist, cur_fy: eps_now}                                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    # the window: up to ten years, from the listing (2012-05-18; the r2 listing rule); an excluded year's own days leave it
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert window, (as_of, "the P/E window is empty")
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    n_days = len(window)
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = (f"{n_days}-trading-day" if years < 1 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in gone)
    pe = {d: px[d][2] / eps[fy(d)] for d in window}
    srt = sorted(pe.values())
    qtl = lambda p: round(srt[int(p * (len(srt) - 1))], 1)
    pctl = {"p5": qtl(.05), "p10": qtl(.10), "p25": qtl(.25), "median": qtl(.5), "p75": qtl(.75), "p90": qtl(.9), "max": round(srt[-1], 1)}
    pe_now_pctl = round(sum(v <= close / eps_now for v in srt) / len(srt) * 100)
    yearly = []
    for y in sorted({d[:4] for d in window}):
        dd = min((d for d in window if d.startswith(y)), key=lambda d: pe[d])
        yearly.append((y, round(pe[dd], 1), dd))
    ref = min(yr, key=lambda d: px[d][2])

    company = h["company"]
    names = [x for x in facts.get("company_names", []) if x["published"] <= as_of]
    if names:                                  # the name of the date (the 8-K of 2021-10-28); the symbol stays the listing's
        company = names[-1]["company"]
    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a social network on these dates ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    keys = [k for _, k, _ in live]
    assert keys in [list(x) for x in THEMES_READ], (as_of, "a live theme needs its scope reading for META first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a social network"
    theme_summary = "no theme in the registry is live for a social network and advertising company on this date; none has dated evidence"
    key_tail = ("User growth slows first; the bear needs advertisers' budgets and the move\n"
                "  of users to mobile, where ads are new, to give way together.")
    if "substitute" not in h["why"]:     # from the FY2015 10-K the mobile substitution risk factor is gone
        key_tail = ("User growth slows first; the bear needs advertisers' budgets to give way\n"
                    "  as growth in users and engagement slows.")
    why = h["why"]
    if len(live) > 1:   # from CLOUD's 2012-10-30: every live theme with its registered scope (the OKE and WM wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a social network and advertising company on this date (of the "
                f"live themes, {scopes}: none names social networking or online advertising, and "
                + ("no Facebook filing names the cloud" if base_label in ("FY11", "FY12") else
                   vintages[-1]["theme_words"] if vintages[-1].get("theme_words") else
                   "no Facebook 10-K names the cloud, e-commerce, streaming, cord-cutting, climate, greenhouse gases or oil")
                + "), so the watch list is empty")
        theme_summary = "no theme in the registry is live for a social network on this date (CLOUD and OFFSHORE are scoped to IT)"
        if len(live) > 2:   # from ECOMMERCE's 2015-01-01: each live theme's subject, read on the 10-Ks
            theme_summary = ("no theme in the registry is live for a social network on this date ("
                             + ", ".join(f"{k} is scoped to {THEME_SUBJECT[k]}" for _, k, _ in live) + ")")
    else:
        why += ("; no disruption theme in the registry is live for a social network and advertising company on this date (OFFSHORE is "
                "scoped to IT services), so the watch list is empty")
    kind = h["kind"]
    if names:       # the name change, with its own words (the symbol stays FB until the listing fact takes effect)
        why += (f"; the name of the date: '{names[-1]['quote']}' ({names[-1]['source']}), and "
                + (f"the symbol from {lst[-1]['effective']}: '{lst[-1]['quote']}' ({lst[-1]['source']})" if lst else names[-1]['symbol_note']))
    cat4 = (f"(4) Users — monthly active users {latest['mau_pct']:+.0f}% YoY in {latest['quarter']} (the rule-T years: +69%, +39%): "
            "slower user growth would show here before revenue") if latest["mau_pct"] is not None else (
            f"(4) Users — Facebook monthly active users are no longer reported (from Q1 2024); Family daily active people "
            f"{latest['dap_pct']:+.0f}% YoY in {latest['quarter']} (display only): slower user growth would show here before revenue")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    if as_of == listing["date"]:
        tag = "(the listing day)"
    # only a print public before the open can meet AS_OF's close: Facebook released after the previous day's close, so a print dated
    # AS_OF occurs only in a week with no trading day after it (a Friday)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    ids = list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + \
        [x["source"] for x in facts.get("buyback_programs", []) if x["published"] <= as_of] + \
        [x["source"] for x in names] + ([g["source"]] if qg else []) + [x["source"] for x in lst] + [x["source"] for x in divs]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {company} Class A common stock ({exchange}: {symbol}) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/META/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "mau_b", "mau_pct", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; users: {latest['mau_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    cash_return = latest["cash_return_text"] or h["cash_return_text"]
    # a repurchase program announced after the vintage and before the print that first reports repurchases (the 8-K of 2016-11-18)
    programs = [x for x in facts.get("buyback_programs", []) if x["published"] <= as_of and x["published"] > vintages[-1]["published"]]
    if programs and not latest["cash_return_text"]:
        cash_return = (f"no dividend; no share repurchase yet: '{programs[-1]['quote']}' (8-K, {programs[-1]['source']}, "
                       f"{programs[-1]['published']})")
    # a repurchase authorization in an 8-K of its own after the latest print (2018-2021: the 8-K of 2018-12-07)
    newer = [x for x in facts.get("buyback_programs", []) if latest["published"] < x["published"] <= as_of]
    if newer and latest["cash_return_text"]:
        cash_return += f"; then '{newer[-1]['quote']}' (8-K, {newer[-1]['source']}, {newer[-1]['published']})"

    R = repr
    head = f'''#!/usr/bin/env python3
"""
{symbol} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_meta.py from retro/facts/META.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "META"   # series key (Yahoo's symbol for the history)
LISTED_SYMBOL = {R(symbol)}   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); revenue, margin, expense and "
               "monthly active user signals with Facebook's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(kind)},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ─────────────────────
EXCHANGE        = {R(exchange)}   # display only
LISTING_DATE    = {R(listing["date"])}   # the first trading day ({listing["source"]})
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({n_days} trading days; from the listing)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_RETURNS     = {len(ra)}   # daily returns in the last year (since the listing)
VOL_ANNUAL_PCT  = {f"{vol:.3f}" if vol is not None else None}   # realized, daily log returns (None: fewer than two returns)
VOL_BETA        = {f"{beta:.2f}" if beta is not None else None}    # beta vs S&P 500 over the same days
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks (or since the listing), {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions (the EPS note's Class A column)
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label_short}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} " + (f"monthly active users {latest['mau_pct']:+.0f}%" if latest['mau_pct'] is not None else f"Facebook MAUs n/r (Family DAP {latest['dap_pct']:+.0f}%)") + f", gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and marketable securities ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {_usd_b(h['fcf_b'])} ({h['fcf_note']}), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        if latest.get("mau_pct", 0) is None:       # (2022-2026) the meta2 copy: monthly active users n/r
            with open(ENGINE2, encoding="utf-8") as fh2:
                engine = fh2.read()
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/META)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
