#!/usr/bin/env python3
"""
Build BKNG retrospective models from the dated fact sheet (retro/facts/BKNG.json).

priceline.com Incorporated, The Priceline Group Inc. from 2014-04-01, Booking Holdings Inc. from 2018-02-21, Nasdaq: PCLN, BKNG from 2018-02-27 (CIK 1075531), an online travel company.
BKNG is only the series key (TICKER, the folder, the symbol under which the price history is served): each model prints the name and symbol the stock had on its date, from the vintage's own
10-K. The NFLX sibling (build_nflx.py) with priceline.com's fields: the same frozen rules (retro method r2), the same weekly dates and
market statistics, with its operating metrics as signals (gross bookings, hotel room nights, the gross margin, advertising growth against
gross profit growth, the operating margin) and its own rule-T thresholds (retro/templates/bkng_engine.py.tmpl). For each as-of date it
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the AS_OF share basis (the prices as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "BKNG"; decided before any BKNG model was built or scored):
  - EPS: GAAP diluted EPS applicable to common stockholders, each year from the latest filing that reports it: the releases' pro forma
    net income excludes stock-based compensation and amortization, which recur. 1997-2002 are losses; FY2005 is distorted by a one-off
    tax benefit (the mirror of the AAPL FY2002 test) and takes FY2003-FY2004 with it, so the history and the P/E window start with FY2006
    (2006-01-01) and the bounds rule applies until the history holds the changes and runs to measure;
  - current-FY EPS: the midpoint of the latest fiscal-year GAAP EPS range a release states; a release that guides only the next quarter
    leaves the last range standing; with no range for the year, the last full year's EPS stands (the rollover rule);
  - forward revenue growth: the next-quarter guide, which the releases state as a year-over-year percentage of dollar revenues; from the
    Q3 2016 release they guide gross profit and no revenue, so the latest quarter's revenue growth stands in (the UNP rule); from the
    Q4 2017 release they guide revenue at constant currency too, which method r2 takes (its local-currency guide); the 8-K of
    2020-03-09 withdraws the Q1 2020 guide (a withdrawal voids the quarter's earlier guides, the RCL and MAR rule) and none follows;
  - from the Q1 2018 release no cost of revenues or gross profit: the gross margin signal has no value and scores BASE ("n/r"), advertising
    is set against total revenues, and 2018's growth rates and margin changes compare with 2017's gross profit, as the releases do;
    for such prints the builder swaps the engine's lines that read a gross margin (NO_GROSS_MARGIN; no rule changes);
  - a distorted latest year (FY2020) leaves the history and the P/E window alone (eps_excluded; the NKE FY2018 rule);
  - the twenty-five-for-one split effective 2026-04-06: from that day every per-share figure published before it is divided by 25 (on_basis);
  - from the Q2 2025 release a table guides the next quarter at constant currency again; its yearly column is in words (display), but for the
    Q3 2025 release's "About 12%", which sets the segment bridge's total;
  - no margin guide: no guided step; the signal uses the latest quarter's year-on-year change;
  - no fiscal-year revenue guide: the segment bridge's total is the last year's revenues at the forward growth rate (display);
  - dividend: none to the Q4 2023 release; then the latest declared rate, from the first filing that states it.
The kind is DURABLE: no 10-K of the range calls the business cyclical. No disruption theme in taxonomy_eras.json is live for an online
travel company on these dates: OFFSHORE is scoped to IT services, and CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV, CRYPTO, GENAI and GLP1 are
read on each vintage 10-K's own words (theme_reads) and are out of scope. A change of the registrant's name applies from its filing's date
(company_names). The builder refuses events and a distribution until an encoding is decided, and any other live theme.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. A print is dated by EDGAR's acceptance of its 8-K; one accepted before the close on the week's last
trading day has no later day in its week and meets that day's close (release_time 'before the open' or 'during the session').

Output goes to staging/retrospective/BKNG until the series is added to the archive (--out archive/retrospective/BKNG).

Usage
  python3 retro/build_bkng.py --weekly 2018-01-01 2021-12-31      # one range at a time: a rebuild across a seam between ranges adds a stray folder
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/BKNG/<AS_OF>
"""
import argparse
import copy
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

FACTS = os.path.join(HERE, "facts", "BKNG.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "bkng_engine.py.tmpl")
# (from the Q1 2018 release) a latest print without a gross margin: the engine's lines that read it, with the ones that take its place;
# score_signal gives a missing value BASE, and no rule, threshold or weight changes
NO_GROSS_MARGIN = [
    ('float(LATEST["gross_margin_bp"])', "None"),                    # no cost of revenues or gross profit is published: scored BASE
    ('f"BASE floor (vs {s[6]:+.0f} now)")', 'f"BASE floor (vs {s[6]:+.0f} now)" if s[6] is not None else "BASE floor (n/r now)")'),
    ("against gross profit {L['gp_pct']:+.1f}% (gap", "against total revenues {L['gp_pct']:+.1f}% (gap"),
    ("gross margin {L['gross_margin']:.2f}% ({L['gross_margin_bp']:+.1f}bp);", "gross margin n/r (no cost of revenues or gross profit is published);"),
    ("{_now(bv - cv, u):>6}", "{_now(None if cv is None else bv - cv, u):>6}"),
    ("{sval-sig[6]:>+9.1f}", "{'n/r' if sig[6] is None else format(sval - sig[6], '+.1f'):>9}")]
OUT = os.path.join(ROOT, "staging", "retrospective", "BKNG")
SYMBOL = "BKNG"         # the series key and the symbol of the price history; the models print the listing of their date
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "growth_stated", "yoy_pct", "quote", "eps_guide", "eps_quote",
              "eps_guide_note", "note", "display", "basis", "withdrawn", "fy_growth_stated", "fy_quote"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"bookings": (-52, -5, 41, 52), "nights": (22, 37, 51, 240), "gross_margin": (-550, -70, 420, 1560),
                     "adv_gap": (18, 13, 9, -167), "op_margin": (-510, -110, 280, 19410)}
RULE_T_KEYS = {"bookings": (1, False), "nights": (1, False), "gross_margin": (10, False), "adv_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year(day):
    """priceline.com's fiscal year is the calendar year (each 10-K: 'Year Ended December 31')."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current)), or the growth rate the 10-K itself states."""
    if "stated_pct" in r:
        return r["stated_pct"]
    if k == "nights":
        a, b = r["nights_m"]
        return round((b / a - 1) * 100 + 0.0, 2)
    if k == "adv_gap":
        (a0, a1), (g0, g1) = r["advertising_k"], r["gross_profit_k"]
        return round((a1 / a0 - g1 / g0) * 100 + 0.0, 2)
    num = r["gross_profit_k"] if k == "gross_margin" else r["op_income_k"]
    (x0, x1), (a0, a1) = num, r["revenue_k"]
    return round((x1 / a1 - x0 / a0) * 10000 + 0.0, 1)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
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


def check_print(p):
    """Re-derive a print's growth rates, margins and changes from its raw published figures ($ thousands; they must match)."""
    r = p["raw"]
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    if "nights_stated_pct" in r:      # (2010-2013) a release that rounds its levels: the growth rates are the ones it states
        for k in ("bookings", "nights"):
            unit = {"bookings": r.get("bookings_unit_k", 1000), "nights": r.get("nights_unit_k", 100)}[k]       # $1 million ($0.1 billion from Q4 2023); 0.1 million nights (1 million from Q4 2018)
            unit *= 2 if "nights_unit_k" in r else 1          # (2018-2021) within one unit: a total can be cut, not rounded
            a, b, g = r[f"{k}_prior_k"], r[f"{k}_k"], r[f"{k}_stated_pct"]
            assert (b - unit / 2) / (a + unit / 2) - 1.0006 <= g / 100 <= (b + unit / 2) / (a - unit / 2) - 0.9994, (p["quarter"], k, g)
    new = r["gross_profit_k"] is None             # (from Q1 2018) no gross profit: no gross margin, and advertising against total revenues
    gm, gm0 = (0, 0) if new else (r["gross_profit_k"] / r["sales_k"] * 100, r["gross_profit_prior_k"] / r["sales_prior_k"] * 100)
    base = r["sales_k"] / r["sales_prior_k"] if new else r["gross_profit_k"] / r["gross_profit_prior_k"]
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    want = dict(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=pct(r["sales_prior_k"], r["sales_k"]),
                seq_pct=pct(r["sales_prev_q_k"], r["sales_k"]), bookings_b=round(r["bookings_k"] / 1e6, 4),
                bookings_pct=r.get("bookings_stated_pct", pct(r["bookings_prior_k"], r["bookings_k"])), nights_m=round(r["nights_k"] / 1000, 3),
                nights_pct=r.get("nights_stated_pct", pct(r["nights_prior_k"], r["nights_k"])), gross_margin=None if new else round(gm + 0.0, 2),
                gross_margin_bp=None if new else round((gm - gm0) * 100 + 0.0, 1),
                adv_gap=round((r["advertising_k"] / r["advertising_prior_k"] - base) * 100 + 0.0, 1),
                op_margin=round(om + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1),
                cash_b=round((r["cash_k"] + r["sti_k"]) / 1e6, 4), debt_b=round((r["convertible_debt_k"] + r.get("short_term_debt_k", 0) + r.get("long_term_debt_k", 0)) / 1e6, 4))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def check_guide(g):
    if g.get("growth_stated"):     # the next quarter's revenue growth, a percentage the release states
        assert g["yoy_pct"][0] <= g["yoy_pct"][1], (g["doc"], g["yoy_pct"])
    if g.get("withdrawn"):         # it voids the quarter's earlier guides and states nothing itself
        assert g.get("quarter") and not any(k in g for k in ("yoy_pct", "growth_stated", "eps_guide")), g["doc"]
    if g.get("eps_guide") is not None:
        assert g["eps_guide"][0] <= g["eps_guide"][1], g["doc"]


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values whose
    share basis predates it and multiplies share counts by it (the NFLX, NVDA and GOOG helper). A figure's basis is its filing's date (a history
    year's, the filing it comes from: 'eps_sources', 'shares_sources'). The one-for-six reverse split effective 2003-06-16 precedes the P/E window
    and every filing whose per-share figures a model reads, so it changes nothing (asserted); (2022-2026) the twenty-five-for-one split effective
    2026-04-06 divides every per-share figure published before it by 25 from that day. Only facts public on
    AS_OF are read. Without a split in the window the sheet is returned as it is."""
    due = [s for s in facts["splits"] if s["effective"] <= as_of]
    early = [s for s in due if s["effective"] < facts["history_vintages"][0]["pe_window_start"]]
    for x in facts["history_vintages"] + facts["prints"] + facts["guides"] + facts["dividends"]:
        if x["published"] <= as_of:
            assert all(x["published"] > s["effective"] for s in early), (x["published"], "a per-share fact predates the split")
    splits = [s for s in due if s not in early]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    public = lambda key: [x for x in f[key] if x["published"] <= as_of]
    pub = lambda v, kind, y: f["sources"][v[kind][y]]["published"]
    name = " and ".join(s["label"] for s in splits)
    for v in public("history_vintages"):
        for kind, src, op in (("eps_normalized", "eps_sources", lambda x, r: x / r), ("diluted_shares_m", "shares_sources", lambda x, r: x * r)):
            for y in v[kind]:
                r = k(pub(v, src, y))
                if r != 1:
                    v[kind][y] = op(v[kind][y], r)
        for s in splits:
            ys = [y for y in sorted(v["eps_normalized"]) if y in v["eps_sources"] and pub(v, "eps_sources", y) < s["effective"]]
            if ys:
                v["normalization"] += (f"; per share ÷{s['ratio']:g} for the {s['label']} split effective {s['effective']} ({s['source']}) on "
                                       f"FY{ys[0][2:]}-FY{ys[-1][2:]}, the dollar figures of this note as first published")
        if v.get("dividend_annual"):
            v["dividend_annual"] /= k(v["published"])
    for p in public("prints"):
        r = k(p["published"])
        if r == 1:
            continue
        for key in ("eps_q", "eps_q_prior", "ytd_eps"):
            if p.get(key) is not None:
                p[key] = round(p[key] / r, 6)
        p["diluted_shares_m"] = p["diluted_shares_m"] * r
        p["eps_note"] = p["eps_note"].replace("; ", f" (as published, before the {name} split); ", 1)
        p["shares_note"] += f" (as published, before the {name} split)"
        a = p.get("fy_actual")
        if a:
            if a["eps_normalized"] is not None:
                a["eps_normalized"] /= r
            a["diluted_shares_m"] *= r
            a["normalization_note"] += f" (÷{r:g} for the split)"
    for g in public("guides"):
        r = k(g["published"])
        if r != 1 and g.get("eps_guide") is not None:
            g["eps_guide"] = [x / r for x in g["eps_guide"]]
    for d in public("dividends"):
        r = k(d["published"])
        if r != 1:
            d["quarterly"], d["note"] = d["quarterly"] / r, d["note"] + f", ÷{r:g} for the {name} split"
    return f, [s["source"] for s in splits]


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _eps_rng(v):
    m = lambda x: f"({money(-x)})" if x < 0 else money(x)
    return m(v[0]) if v[0] == v[1] else f"{m(v[0])}-{m(v[1])}"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    listing = facts["listing"]["first_trading_day"]
    assert min(raw) == listing, ("the price data must start on the fact sheet's first day", min(raw), listing)
    # every price of the window on the AS_OF share basis: the price series times the splits after AS_OF (the price as traded)
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts["splits"] if s["effective"] <= as_of), "a split's effective date must match the price data"
    # a split in the price data on or before AS_OF that the fact sheet does not encode: refuse (the SHW and HON rule)
    encoded = {s["effective"] for s in facts.get("splits", [])}
    if any(d <= as_of and d not in encoded for d in yahoo_splits):
        sys.exit(f"{as_of}: the price data has a split on or before AS_OF that the fact sheet does not encode; encode it first")
    for kind in ("events", "distributions"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the BKNG builder has no encoding for {kind}; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # a guide public on AS_OF may carry only encoded fields
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in facts["history_vintages"]:
        assert v["fiscal_year"] == "ends December 31"
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert (a["eps_normalized"] is None) == ("excluded_note" in a), (p["quarter"], "an excluded year carries its note and no EPS")
            if a["eps_normalized"] is None:       # (FY2020) a distorted latest year: its revenue, shares and margins only (the NKE FY2018 rule)
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({} if a["eps_normalized"] is None else {y: a["eps_normalized"]})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"], prev_fy_bookings_growth=a["bookings_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    fy_guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy and not g.get("quarter")]
    stated = lambda k: next((g for g in reversed(fy_guides) if g.get(k) is not None), None)
    ge = stated("eps_guide")
    loss_guide = bool(ge) and sum(ge["eps_guide"]) / 2 <= 0
    if ge and not loss_guide:
        eps_now = round(sum(ge["eps_guide"]) / 2, 6)
        eps_label = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
    else:      # no numeric EPS guide, or a guided loss (no P/E): the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        why = (f"the EPS guide (${_eps_rng(ge['eps_guide'])}, {ge['doc']}) is not positive, which has no P/E" if loss_guide
               else "no numeric EPS guide")
        eps_label = f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    eps_label_short = (f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']})" if ge and not loss_guide
                       else eps_label)
    # ── forward revenue growth: the latest numeric guide for the quarter after the latest print, as growth on the year-ago quarter;
    # with none in scope, the latest quarter's revenue growth (the UNP rule) ──
    nqg = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q]
    wd = max((i for i, g in enumerate(nqg) if g.get("withdrawn")), default=None)       # a withdrawal voids every earlier guide for the quarter
    withdrawal = nqg[wd] if wd is not None else None
    nqg = nqg[wd + 1:] if wd is not None else nqg
    qg = [g for g in nqg if g.get("growth_stated")]
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        fwd_label = f"{next_q} revenue guide ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} guide YoY", next_q
        if g.get("basis"):         # (from the Q4 2017 release) the release's constant-currency row, method r2's local-currency guide
            fwd_label = f"{next_q} revenue guide ({g['doc']}, {g['basis']})"
        q_text = (f"{next_q} revenue {_range(fwd)} YoY{' at ' + g['basis'] if g.get('basis') else ''}, the growth the release states ('{g['quote']}'); display only: {g['display']}"
                  + (f"; {g['note']}" if g.get("note") else ""))
        guide_ids = [g["source"]]
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide in numbers)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        q_text = f"{next_q}: no revenue guide in numbers; the latest quarter's revenue growth stands in (the UNP rule)"
        guide_ids = []
        # (2016-2017) a release that guides the next quarter's gross profit and no revenue: display only, never BASE (the UNP rule)
        dg = nqg
        if withdrawal and not dg:      # (2020) the release's guide withdrawn by a later 8-K: the no-guide rule
            fwd_label = f"{latest['quarter']} revenue growth ({next_q} guide withdrawn)"
            q_text = (f"{next_q}: guidance withdrawn ({withdrawal['doc']}: '{withdrawal['quote']}'); the latest quarter's revenue growth stands in "
                      "(the UNP rule)")
            guide_ids = [withdrawal["source"]]
        if dg:
            g = dg[-1]
            label, lo, hi = (x.strip() for x in g["quote"].split("|"))
            fwd_label = f"{latest['quarter']} revenue growth (no {next_q} revenue guide)"
            q_text = (f"{next_q}: the {g['doc']} guides gross profit growth ({lo} to {hi}, '{label}') and no revenue, so the latest quarter's "
                      f"revenue growth stands in (the UNP rule); display only: {g['display']}")
            guide_ids = [g["source"]]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)      # no fiscal-year revenue guide in any release (the bridge's total, display)
    fy_rev_label = f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)"
    words = fy_guides[-1] if fy_guides and not ge else None       # (from the Q2 2025 release) a yearly column, in words but for one release
    fyg = words if words and words.get("fy_growth_stated") is not None else None
    if fyg:
        fy_rev_b = last_rev * (1 + fyg["fy_growth_stated"] / 100)
        fy_rev_label = f"the {fy_now} revenue guide of the {fyg['doc']}, as reported"
    elif words:
        fy_rev_label = f"the {fwd_label}, YoY, applied to the year (the {fy_now} revenue guide is in words)"
    bits = ([f"EPS ${_eps_rng(ge['eps_guide'])} ({ge['doc']}: {ge['eps_guide_note']})"
             + (" (not positive: no P/E, so not used)" if loss_guide else "")] if ge else [f"no {fy_now} EPS range in numbers"])
    bits += [f"{fy_now} revenue growth about {fyg['fy_growth_stated']:g}% as reported" if fyg else f"no {fy_now} revenue guide" + (" in numbers" if words else "")]
    bits += [g["display"] for g in fy_guides[-1:] if g.get("display")]
    if ge and ge["published"] < latest["published"]:      # the latest release guides the next quarter only: the last range stands
        ytd = f"; the nine months' GAAP EPS are ${latest['ytd_eps']:.2f}" if latest.get("ytd_eps") is not None else ""
        bits += [f"the {latest['quarter']} release states no {fy_now} range, so the {ge['doc']}'s stands (the last numeric range){ytd}"]
    # the sentence that no yearly EPS guidance is given speaks for the fiscal years guided when it was made (made in 2008 and 2009)
    pol = [x for x in facts.get("guidance_policy", []) if x["published"] <= as_of and cur_fy - int(x["published"][:4]) < 1]
    if pol and not fy_guides:
        bits += [f"the releases guide the next quarter only: '{pol[-1]['quote']}' ({pol[-1]['doc']})"]
    elif not fy_guides and not [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q]:      # (from Q1 2020)
        bits += [f"the {latest['quarter']} release gives no guide in numbers"]
    elif not fy_guides:
        bits += [f"the {latest['quarter']} release guides the next quarter only"]
    if words:
        fy_guides = [words]
    guide_text = (f"{next_q} outlook: {q_text}; {fy_now} guide" + (f" ({', '.join(dict.fromkeys(g['doc'] for g in fy_guides))})" if fy_guides else "")
                  + ": " + "; ".join(bits) + "; no margin guide")
    cat3 = (f"(3) The {fy_now} EPS guide — ${_eps_rng(ge['eps_guide'])} GAAP ({ge['doc']})" if ge else
            f"(3) A numeric {fy_now} EPS guide — none given")
    margin_guided = False                          # no margin guide in any release: the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]
    guide_src = [g["source"] for g in fy_guides] + [x["source"] for x in pol[-1:] if not fy_guides]

    # ── dividend: none to 2024-02-22; then the latest declared rate, from the first filing that states it (the MSFT and GOOG rule); the
    # balance text's convertible notes from the latest release's balance sheet ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    if h["dividend_annual"] is not None:
        divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    debt_text = f"convertible senior notes ${latest['debt_b']:.3f}B on the balance sheet"
    if latest["raw"].get("long_term_debt_k"):      # (from the Q3 2014 release) other senior notes beside the convertible ones
        debt_text = f"convertible and other senior notes ${latest['debt_b']:.3f}B on the balance sheet"
    if latest["raw"].get("short_term_debt_k"):     # (from the Q1 2021 release) the current part under its own name
        debt_text = f"short-term and long-term debt (senior{' and convertible' if latest.get('convertible_outstanding', True) else ''} notes) ${latest['debt_b']:.3f}B on the balance sheet"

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
    # the window: up to ten years, not before the day after the excluded first year (FY2005: 2006-01-01, after the listing)
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    assert window[0] >= listing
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

    # (2014-2017) a change of the registrant's name filed after the vintage's 10-K (the ACN rule): the name of the date
    renames = [n for n in facts.get("company_names", []) if h["published"] < n["published"] <= as_of]
    company = renames[-1]["name"] if renames else h["company"]
    group = "priceline.com" if company == "priceline.com Incorporated" else company.removesuffix(" Inc.")

    # ── era-dependent text, from facts only: no disruption theme is live for an online travel company on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Weaker travel demand shows up in room nights and\n"
                "  room prices first, then in gross bookings, gross profit and the margin.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(k for k, t in TAXO["themes"].items() if t["live_from"] <= as_of)
    if live == ["CLOUD", "OFFSHORE"]:      # (2010-2013) CLOUD, live from 2012-10-30: out of scope, read on the vintage 10-K's own words
        cl, reads = TAXO["themes"]["CLOUD"], h.get("theme_reads", {})
        assert "CLOUD" in reads, (as_of, "CLOUD is live: the vintage needs its 10-K's cloud reading")
        why = (h["why"] + f"; the disruption themes live in taxonomy_eras.json on this date are out of scope: OFFSHORE is scoped to IT services, "
               f"and CLOUD (live from {cl['live_from']}) to '{cl['scope']}', where {group} sells travel reservations and "
               f"{reads['CLOUD']}; so the watch list is empty; the travel-demand and competition words are a cycle and a competitive field, not "
               "a theme")
    elif set(live) > {"CLOUD", "OFFSHORE"}:   # (2015-2026) ECOMMERCE, STREAMING and ENERGY_TRANSITION too, EV from 2020-01-01, CRYPTO from 2020-10-21, GENAI from 2022-11-30, GLP1 from 2023-08-08: each read on the vintage 10-K's own words
        assert set(live) <= {"CLOUD", "OFFSHORE", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}, (as_of, live, "a theme with no encoding is live")
        reads = h.get("theme_reads", {})
        assert set(live) - {"OFFSHORE"} <= set(reads), (as_of, live, "a live theme needs the vintage 10-K's reading")
        parts = [f"{k} (live from {TAXO['themes'][k]['live_from']}) to '{TAXO['themes'][k]['scope']}': {reads[k]}"
                 for k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1") if k in live]
        why = (h["why"] + "; the disruption themes live in taxonomy_eras.json on this date are out of scope for a seller of online travel "
               "reservations: OFFSHORE is scoped to IT services, " + "; ".join(parts) + "; so the watch list is empty; the travel-demand and "
               "competition words are a cycle and a competitive field, not a theme")
    else:
        assert live == ["OFFSHORE"], (as_of, live, "a theme with no encoding is live: decide its encoding first")
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for an online travel company on this date (OFFSHORE, the one theme "
               "live, is scoped to IT services), so the watch list is empty; the leisure-travel and competition words are a cycle and a "
               "competitive field, not a theme")
    cat4 = (f"(4) Advertising — {latest['adv_pct']:+.1f}% YoY in {latest['quarter']} against {'total revenues' if latest['gross_margin'] is None else 'gross profit'} {latest['gp_pct']:+.1f}%: "
            "what the traffic costs")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF occurs only in a week with no trading day after it: its 8-K was accepted before that day's close (before the
    # open, or during the session: the release itself is dated the evening before), or after the close of the day before (2010-2013)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        when = same_day[-1]["release_time"].split(":")[0]
        assert when in ("before the open", "during the session", "after the close") and same_day[-1]["last_day_of_week"], \
            (as_of, same_day[-1]["quarter"], when)
        tag = f"(day of the {same_day[-1]['quarter']} print, " + (
            "public before the open)" if when == "before the open" else "filed during the session)" if when == "during the session"
            else "public since the evening before)")

    exchange, symbol = h["exchange"], h["symbol"]
    # (2010-2013) the repurchase authorizations announced since the vintage's 10-K (display only; the next 10-K's own words replace them)
    bb = [x for x in facts.get("buyback_programs", []) if h["published"] < x["published"] <= as_of]
    ids = (list(h["sources"]) + [facts["listing"]["source"]] + [p["source"] for p in prints]
           + [public[i - 1]["source"]] + guide_ids + guide_src + [s for s in latest.get("extra_sources", [])] + [x["source"] for x in bb]
           + [n["source"] for n in renames] + ([dividend_src] if dividend_src else []) + split_ids)
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {symbol} (series key {SYMBOL}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (the series on the AS_OF share basis), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "bookings_b", "bookings_pct", "intl_pct", "intl_lc_pct",
                   "nights_m", "nights_pct", "gross_margin", "gross_margin_bp", "adv_pct", "gp_pct", "adv_gap", "op_margin",
                   "op_margin_bp", "eps_q", "eps_q_prior")
    # (from the Q1 2016 release) no international bookings: the report line prints the total's constant-currency growth instead
    if latest.get("intl_pct") is None:
        latest_keys = tuple("total_lc_pct" if k == "intl_pct" else k for k in latest_keys if k != "intl_lc_pct")
        old = "(international {L['intl_pct']:+.1f}%, {L['intl_lc_pct']:+.1f}% excluding currency)"
        assert engine.count(old) == 1
        engine = engine.replace(old, "({L['total_lc_pct']:+.1f}% excluding currency)")
    if latest["gross_margin"] is None:
        for old, new in NO_GROSS_MARGIN:
            assert engine.count(old) <= 1, old
            engine = engine.replace(old, new)
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['volume_note']}; {latest['adv_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    share_gain = (f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%, gross bookings {h['prev_fy_bookings_growth']:+.1f}%"
                  f"{'' if h['prev_fy_gross_margin'] is None else ', gross margin %.1f%%' % h['prev_fy_gross_margin']}; {latest['quarter'].split()[0]} gross bookings {latest['bookings_pct']:+.1f}% "
                  f"YoY, room-nights {latest['nights_pct']:+.1f}%")
    where = lambda x: x.get("doc") or f"the company's press release, 8-K of {x['published']}"
    cash_return = h["cash_return_text"] + "".join(
        f"; since then: '{x['quote']}' ({where(x)})" for x in bb) + (f"; dividend {dividend_note}" if dividend else "")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{symbol} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_bkng.py from retro/facts/BKNG.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "BKNG"   # series key (the symbol of the price history)
LISTED_SYMBOL = {R(symbol)}   # the listing on AS_OF ({exchange}), as the company's own filings print it
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); online travel signals with "
               "priceline.com's own rule-T thresholds; the P/E window after FY2005")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, on the AS_OF share basis) ───────
LISTING_DATE    = "{listing}"   # first day of the price data ({facts["listing"]["exchange"]}): the P/E window starts no earlier
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days)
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}), the {next_q} outlook and the {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # the next-quarter revenue guide as growth on the year-ago quarter (else the latest quarter's growth)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(share_gain)}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and short-term investments ${latest['cash_b']:.3f}B ({latest['quarter']}), {debt_text}, {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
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
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/BKNG)")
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
