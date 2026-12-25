#!/usr/bin/env python3
"""
Build FNMA (Fannie Mae) retrospective models from the dated fact sheet (retro/facts/FNMA.json).

The FNMA sibling of build_c.py (the bank precedent): the same frozen rules (retro method r2), the same weekly dates and the same market
statistics, with a mortgage guarantor's reading of the bank signal set and Fannie Mae's own rule-T thresholds
(retro/templates/fnma_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, dividends and notices whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's FNMA series: the common stock, NYSE: FNM on these
     dates; its one split, of 1996, precedes every window; any other split on or before AS_OF is refused until it is encoded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Fannie Mae's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "FNMA"; decided before any FNMA model
was built or scored):
  - revenue: net revenues (net interest income, guaranty fee income, trust management income, fee and other income), the sum the
    company's own releases print, each year from the latest 10-K that reports it;
  - EPS: diluted EPS before extraordinary items and cumulative effects, GAAP, each year from the latest 10-K that reports it; loss
    years are excluded with their own days ('eps_excluded'); the history starts with 1998, the first year in a filing on EDGAR;
  - current-FY EPS: no EPS guide in any filing, so the last full year in the history stands (the rollover rule), whatever its age;
  - forward revenue growth: no revenue guide in any filing, so the latest quarter's revenue growth stands in (the UNP rule);
  - guided margin step: none; the margin signal uses the latest quarter's pre-tax margin change;
  - dividend: the latest declared quarterly rate, each from the first filing that states it (0 once ended);
  - notices (the conservatorship, the listing, Treasury's commitment): text from their own dates; no scored input reads them.
  - listing (2010-2013): the NYSE (FNM), over the counter from the effective date of the Form 25, the new symbol from the first filing that
    states it ('listings', display only); CLOUD, live from 2012-10-30, is read on the 10-K in force ('cloud_note');
  - ECOMMERCE, STREAMING and ENERGY_TRANSITION (2014-2017) are read on the 10-K in force from each theme's first day ('theme_notes'); EV and
    CRYPTO (2018-2021), GENAI and GLP1 (2022-2026) likewise;
  - a year that prints $0.00 a share (FY2020) has no P/E and leaves the history like a loss year (the F rule); the words say which it is. FY2022 to FY2025 print $0.00 as well: FY2021's $0.01 stands.
The builder refuses guides, events, company names, distributions and any later live theme until an encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. A release public on a Friday before the close dates its own week (the UNP Good Friday rule).

Output goes to staging/retrospective/FNMA.

Usage
  python3 retro/build_fnma.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_fnma.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_fnma.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_fnma.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_fnma.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/FNMA/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "FNMA.json")
ENGINE = os.path.join(HERE, "templates", "fnma_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "FNMA")
SYMBOL = "FNMA"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-71, -30, 10, 39), "credit_cost": (820, 410, 0, -270), "expense_gap": (142, 76, 10, -27),
                     "delinquency": (46, 25, 5, -18), "pretax_margin": (-6120, -3190, -270, 2190)}
RULE_T_KEYS = {"revenue": (1, False), "credit_cost": (10, True), "expense_gap": (1, True), "delinquency": (1, True),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)
ENCODED_SPLITS = {"1996-01-16"}                        # Yahoo's four-for-one, before every P/E window


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: Fannie Mae's fiscal year is the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions or %, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "delinquency":
        return round(pct(*r["delinquency"]) + 0.0, 1)
    a0, a1 = r["revenue_m"]
    if k == "revenue":
        return round(pct(a0, a1) + 0.0, 2)
    if k == "expense_gap":
        return round(pct(*r["admin_m"]) - pct(a0, a1) + 0.0, 2)
    x0, x1 = r["credit_m" if k == "credit_cost" else "pretax_m"]
    return round((x1 / a1 - x0 / a0) * 10000 + 0.0, 1)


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
    """A print's growth, credit cost, margins and gaps from its raw published figures ($ millions; delinquency rates in %)."""
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    cc, cc0 = r["credit_m"] / r["revenue_m"] * 100, r["credit_prior_m"] / r["revenue_prior_m"] * 100
    pm, pm0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    return dict(sales_pct=r1(pct(r["revenue_prior_m"], r["revenue_m"])), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])),
                credit_cost=round(cc + 0.0, 2), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=round(pm + 0.0, 2),
                pretax_margin_bp=r1((pm - pm0) * 100), expense_pct=r1(pct(r["admin_prior_m"], r["admin_m"])),
                expense_gap_pp=r1(pct(r["admin_prior_m"], r["admin_m"]) - pct(r["revenue_prior_m"], r["revenue_m"])),
                delinquency_pct=r1(pct(r["delinquency_prior"], r["delinquency"])))


def check_print(p, as_of):
    """Re-derive a print's (and its restatement's, once public) margins, growth and gaps from its raw figures; they must match the
    fact sheet."""
    for x in [p] + [r for r in p.get("restated", []) if r["published"] <= as_of]:
        for k, v in derived(x["raw"]).items():
            assert x[k] == v, (p["quarter"], k, x[k], v)


def as_restated(p, as_of):
    """A print with its restatements applied, in order, once each is public (a quarter from the latest filing that reports it): a 10-Q
    that reports a figure differently from the release, or a later release that prints the quarter as restated."""
    q = p
    for rs in p.get("restated", []):
        if rs["published"] <= as_of:
            q = {**q, **{k: v for k, v in rs.items() if k not in ("published", "source", "rows")}}
            q["extra_sources"] = list(q.get("extra_sources", [])) + [rs["source"]]
    return q


def engine_text(engine, latest, age):
    """The engine's fixed words where the latest print makes them untrue: a credit-related income, credit costs or a delinquency rate that
    fall, and an anchor that is the last full year. Words only: no number, threshold or rule changes."""
    swaps = []
    if latest["credit_cost"] < 0:
        swaps += [("credit-related expenses {L['credit_cost']:.2f}% of revenue", "credit-related income {-L['credit_cost']:.2f}% of revenue"),
                  ("credit-related expenses took {L['credit_cost']:.1f}% of revenue in {L['quarter']} ({L['credit_cost_bp']:+.1f}bp YoY): what must turn before earnings can",
                   "a credit-related income of {-L['credit_cost']:.1f}% of revenue in {L['quarter']} ({L['credit_cost_bp']:+.1f}bp YoY): earnings lean on it")]
    if latest["published"] >= "2010-01-01" and latest["credit_cost_bp"] < 0:
        swaps.append(("bp of revenue now) rising further", "bp of revenue now) turning up"))
    if latest["delinquency_pct"] < 0:
        swaps += [("on a year ago) still climbing.", "on a year ago) climbing again."), ("Seriously delinquent loans keep rising", "Seriously delinquent loans rise again")]
    if latest["published"] >= "2014-01-01" and latest["credit_cost"] >= 0 and latest["pretax_margin"] > 0:   # an expense inside a pre-tax profit
        swaps.append(("bp YoY): what must turn before earnings can", "bp YoY): the pre-tax profit carries them"))
    if latest["credit_cost"] < 0 and latest["credit_cost_bp"] > 0 and latest["published"] >= "2014-01-01":   # an income that shrinks
        swaps.append(("bp of revenue now) rising further", "bp of revenue now, still an income) rising further"))
    if age == 1 and latest["published"] >= "2010-01-01":
        swaps += [("median of a multiple on past profit: the market does\n  not expect the EPS in use to return.", "median of its own multiples: the market does\n"
                   "  not pay for the EPS in use as it did before the loss years."),
                  ("whether the profit returns to this share count is the question", "whether the profit reaches the common stock is the question")]
    for a, b in swaps:
        assert engine.count(a) == 1, (a, "the engine's words moved")
        engine = engine.replace(a, b)
    return engine


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    if facts.get("splits") or yahoo_splits - ENCODED_SPLITS or fx != 1:
        sys.exit(f"{as_of}: a split after 1996 needs its encoding first")
    px = raw
    # no encoding is decided for these kinds of fact: refused once public
    for kind in ("guides", "company_names", "events", "distributions"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the FNMA builder has no encoding for {kind}; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p, as_of)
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
    public = [as_restated(p, as_of) for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage (not needed in 2008-2026:
    # each 10-K is public on its Q4 release's day); a year at or before the vintage's latest never comes back
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # a loss year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     # a Q4 release that prints no full-year diluted share count (Q4 2015, Q4 2016) leaves the share history as
                     # it was until the 10-K
                     diluted_shares_m={**h["diluted_shares_m"],
                                       **({y: a["diluted_shares_m"]} if a["diluted_shares_m"] is not None else {})},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_credit_cost=a["credit_cost"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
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
    # ── forward revenue growth: no revenue guide in any filing, so the latest quarter's revenue growth (the UNP rule) ──
    fwd = [latest["sales_pct"]] * 2
    fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    guide_text = (f"{next_q}: no revenue, EPS or margin guide in numbers in any filing; the latest quarter's revenue growth stands in "
                  "(the UNP rule); the " + ("releases' outlooks are on home prices and the credit loss ratio" if as_of < "2014-01-01" else
                                            "company's outlooks are on home prices, credit losses and staying profitable" if latest["published"] < "2019-10-31" else
                                            "company's outlooks are on home prices and the housing and mortgage markets" +
                                            (", and it expects lower net income in 2020 than in 2019" if "2020-05-01" <= latest["published"] < "2021-01-01" else "")) + ", which method r2 has no input for")
    cat3 = (f"(3) A {next_q} revenue guide — none: Fannie Mae gives no company-wide revenue, EPS or margin outlook {'in numbers ' if as_of >= '2018-01-01' else ''}in any filing; "
            "credit-related expenses and fair value losses are in each release")
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared quarterly rate, each from the first filing that states it ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts.get("dividends", []) if d["published"] <= as_of]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    exchange, sym = h["exchange"], h["symbol"]
    # a move of the listing after the vintage, from its effective date (display only)
    moved = [x for x in facts.get("listings", []) if h["published"] < x["published"] <= as_of and x["effective"] <= as_of]
    if moved:
        exchange, sym = moved[-1]["exchange"], moved[-1]["symbol"]
    # ── notices: company events public on AS_OF, text only (the latest of each topic) ──
    notes = {}
    for x in facts.get("notices", []):
        if x["published"] <= as_of:
            notes[x["topic"]] = x
    notes = sorted(notes.values(), key=lambda x: x["published"])
    age = cur_fy - last_fy
    anchor = (f"The EPS in use is FY{last_fy}'s, earned on {h['anchor_shares_m']:,.0f}M diluted shares; the latest quarter's count is "
              f"{latest['diluted_shares_m']:,.0f}M and its EPS {'a loss' if latest['eps_q'] < 0 else 'positive' if latest['eps_q'] > 0 else '$0.00'}")
    # FY2020, and FY2022 to FY2025: $0.00 a share, so no P/E, and no loss
    zero = [y for y in range(last_fy + 1, cur_fy) if excluded[y].startswith("$0.00")]
    assert not zero or zero == list(range(last_fy + 1, cur_fy)), (as_of, zero, "the words for loss years and years of $0.00 together need a reading")
    if len(zero) > 1:
        anchor += (f"; FY{zero[0]} {'and' if len(zero) == 2 else 'to'} FY{zero[-1]} each printed $0.00 a share, which has no P/E, and are left out, so every multiple here is on past profit")
    elif zero:
        anchor += f"; FY{zero[0]} printed $0.00 a share, which has no P/E, and is left out, so every multiple here is on past profit"
    elif age > 1:
        anchor += f"; FY{last_fy + 1}" + (f" to FY{cur_fy - 1} are loss years" if age > 2 else " is a loss year") + " and left out, so every multiple here is on past profit"
    caution = (f"EPS is FY{last_fy}'s, " + ("the last year above $0.00 a share" if zero else "the last profitable year" if age > 1 else "the last full year")
               + ("; in conservatorship" if any(x["topic"] == "conservatorship" for x in notes) else "")
               + ("; the company calls it not available to common stockholders" if any(x["topic"] == "earnings" for x in notes) else ""))
    if as_of >= "2014-01-01":                      # the display-only EPS check starts from pre-tax income: say what lies between it and the EPS in use
        anchor += (". The EPS checks below come before the " + ("dividends on" if as_of < "2019-10-02" else "amounts attributable to") + " Treasury's senior preferred stock, so they are far above the EPS in use"
                   + (f"; {h['fy_label']}'s tax rate in them is negative, a tax benefit" if h["tax_rate"] < 0 else ""))
    notice_text = [anchor + "."] + [f"Notice of {x['published']}: {x['text']}" for x in notes]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[i]][2] / px[common[i - 1]][2]) for i in range(1, len(common))]
    rm = [math.log(spx[common[i]][2] / spx[common[i - 1]][2]) for i in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}                                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    # the window: up to ten years, loss years out by their own days
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in gone)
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A credit downturn shows up in the serious delinquency rate and the provisions first;\n"
                "  the bear needs it in revenue as well.")
    theme_summary = "no disruption theme has dated evidence"
    cat4 = (f"(4) Serious delinquency rate — {latest['delinquency']:.2f}% of conventional single-family loans in {latest['quarter']} "
            f"({latest['delinquency_pct']:+.1f}% on the year-ago rate): credit losses follow it")
    why = h["why"]
    # every theme live on AS_OF is read against the company's own filings: OFFSHORE (IT services) and CLOUD are out of scope for a mortgage
    # guarantor, so the watch list is empty. A theme without a reading here is refused until a later range reads it on the filings.
    themes = retro_tool.load_taxonomy()["themes"]
    live = [k for k, t in themes.items() if t["live_from"] <= as_of]
    if "CLOUD" in live:
        assert h.get("cloud_note"), (as_of, "CLOUD is live: the vintage needs its cloud reading")
        a, cl = "(OFFSHORE is scoped to IT services)", themes["CLOUD"]
        assert why.count(a) == 1, (as_of, "the why's theme scope moved")
        why = why.replace(a, f"(OFFSHORE is scoped to IT services; CLOUD, live from {cl['live_from']}, is scoped to '{cl['scope']}', and {h['cloud_note']})")
    # ECOMMERCE, STREAMING and ENERGY_TRANSITION (2014-2017): each read on the 10-K in force, from the theme's own first day
    notes_t = h.get("theme_notes", {})
    for k in sorted((k for k in live if k not in ("OFFSHORE", "CLOUD") and k in notes_t), key=("GENAI", "GLP1").__contains__):   # these two last
        a, t = f"and {h['cloud_note']}" if k == "ECOMMERCE" else tail_, themes[k]
        assert why.count(a) == 1, (as_of, k, "the why's theme scope moved")
        tail_ = f"; {k}, live from {t['live_from']}, is scoped to '{t['scope']}', and {notes_t[k]}"
        why = why.replace(a, a + tail_)
    unread = [k for k in live if k not in ("OFFSHORE", "CLOUD") and k not in notes_t]
    if unread:
        sys.exit(f"{as_of}: the FNMA builder has no reading of the live theme(s) {unread} on Fannie Mae's filings; decide one first")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]      # a Friday release: public before that close
    if same_day:
        rt = same_day[-1]["release_time"]
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day of the {same_day[-1]['quarter']} print, released during the session)")

    company = h["company"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + [dividend_src] + [x["source"] for x in notes]
           + [y for x in moved for y in [x["source"]] + x["extra_sources"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, FNMA (the common stock) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/FNMA/history",
                    "supports": f"close ${close:.2f} on AS_OF, 52-week range, realized vol, beta, "
                                f"the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin",
                   "pretax_margin_bp", "expense_pct", "expense_gap_pp", "delinquency", "delinquency_pct", "eps_q",
                   "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"In detail: {latest['sales_note']}; {latest['credit_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; in the release's words: {latest['note']}" if latest.get("note") else ""))
    cash_return = f"dividend {dividend_note}; {latest['capital']}"
    credit = lambda v: f"credit-related {'expenses' if v >= 0 else 'income'} {abs(v):.1f}% of revenue"
    trades = f"the stock trades as {sym}" if " " not in sym else "the stock trades over the counter; no filing to date states its symbol"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
FNMA Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {sym})  ·  {h["business_line"]}
Generated by retro/build_fnma.py from retro/facts/FNMA.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "FNMA"   # the folder's name; on AS_OF {trades}
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); revenue, credit cost, expense, "
               "serious delinquency and pre-tax margin signals with Fannie Mae's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ─────────────────────
EXCHANGE, SYMBOL = {R(exchange)}, {R(sym)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days; loss years {"".join(f"and FY{y} " for y in gone if excluded[y].startswith("$0.00"))}out by their own days)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # pre-tax margin, {h["prev_fy_op_margin_note"]}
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
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in any filing: the latest quarter's revenue growth (the UNP rule)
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, {credit(h['prev_fy_credit_cost'])}; {latest['quarter'].split()[0]} {credit(latest['credit_cost'])} ({latest['credit_cost_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Balance sheet: {latest['capital']}, serious delinquency rate {latest['delinquency']:.2f}%, dividend ${dividend:.2f} a year")}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
NOTICES         = {R(notice_text)}   # text only: no scored input reads it
CAUTION         = {R(caution)}   # for the summary line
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
        fh.write(head + engine_text(engine, latest, age))
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/FNMA)")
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
