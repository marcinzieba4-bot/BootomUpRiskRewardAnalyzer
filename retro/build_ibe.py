#!/usr/bin/env python3
"""
Build IBE retrospective models from the dated fact sheet (retro/facts/IBE.json).

Iberdrola, S.A. (Mercado Continuo: IBE; Yahoo IBE.MC, euros): an electricity utility with networks, generation and renewables in
Spain, the United Kingdom (ScottishPower, acquired 2007) and the Americas (Energy East, acquired 2008-09-16), and a majority stake in
the separately listed Iberdrola Renovables. Iberdrola files nothing with the SEC: every fact comes from the filings it registered
with the Spanish regulator, the CNMV (retro/generators/ibe/gen_ibe.py; retro/README.md, "IBE"). The WEC builder for a utility, with
BMW's non-SEC pieces: the exchange's own trading days, YAHOO_SYMBOL, the euro, beta against the S&P 500 on the days both trade.
For each as-of date the builder
  1. selects only the history vintage (the audited accounts), prints, EPS guides, dividends and texts whose 'published' date is
     <= AS_OF,
  2. computes every market statistic from Yahoo's daily IBE.MC prices truncated at AS_OF (Yahoo's close is adjusted for the
     four-for-one split of 2007-10-08, the 'splits' record of the relevant fact of 2007-09-25: the builder multiplies by the splits
     after AS_OF, so the AS_OF close is the price as traded, and divides every per-share fact published before a split by its
     ratio; it refuses a date after any other Yahoo factor until it is encoded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/ibe_engine.py.tmpl).

The method r2 inputs map as follows (decided before any IBE model was built or scored):
  - EPS: IFRS EPS (basic, which the notes say equals diluted), each year from the latest accounts that report it; the Spanish-GAAP
    accounts of 1997-2004 print no EPS, so the history and the P/E window start with 2004 (the first year the IFRS accounts print;
    the BMW 'history starts with the first year a reachable report prints' reading); no year meets the one-off tests;
  - a Q4 report's year enters the history from the report only where it prints the year's EPS (the Q4 2008 report's €0.57 on the
    year-end share count, until the accounts); the Q4 2007 presentation prints net profit but no EPS, so 2007 enters with the FY2007
    accounts and, between, the year just ended stays the current year with the last full year's EPS (the rollover rule);
  - current-FY EPS: the latest numeric EPS guide for the year ('eps_guides': the ~25% EPS growth of the Energy East presentation of
    2008-09-11, a point, converted on the last full year's EPS; a later one-sided bound, 'por encima del 27%', gives no field and ends
    it), else the last full year's EPS (the rollover rule); the Strategic Plan 2008-2010's multi-year targets are display only;
  - forward revenue growth: no filing guides revenue in numbers, so the latest quarter's revenue growth stands in;
  - guided margin step: none (no margin guide);
  - the latest quarter: Iberdrola reports cumulative periods, so a quarter is its period less the one before it, each as its own
    document prints it (a Q1 is its own three months); signals revenue growth, gross margin growth, the EBIT and pre-tax margin
    changes and net profit growth, with Iberdrola's own rule-T thresholds over the IFRS years the accounts public on 2008-01-04 report;
  - dividend: the last full year's dividend per share the latest document states (interim plus complementary; the attendance premium
    excluded).
The kind is DURABLE: no Iberdrola document read for these dates calls its business cyclical. The one live theme in 2008-2009,
OFFSHORE, is scoped to IT services; the builder refuses any other live theme, event or change of name until an encoding is decided.
From 2014 (retro/README.md, "IBE 2014-2017"): net profit guides as a point ('np_point') or a growth point ('np_growth_point'), each
over the latest print's shares; the history cut to the ten fiscal years to the latest one when a Q4 report's year extends it; every
live theme (CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION) read on Iberdrola's own filings ('theme_reads') before a date is built.
From 2022 (retro/README.md, "IBE 2022-2026"): a guide that gives no field ('no_field', with its reason: words, bounds, figures that
leave out recurring items) ends any earlier figure for its year; every deal agreed from 2022 is shown beside the earlier rule's one, a
terminated deal ('deal_terminations') shows its termination until the next accounts; GENAI and GLP1 join the themes read; a later kind
reading ('kind_reading_later') names the later accounts' 'cíclico' words.

Weekly dates (--weekly START END): one per ISO week on IBE.MC's own trading days, the week's last trading day, except in a week with
a results print, where it is the first trading day after its 'published' date.

Output goes to staging/retrospective/IBE until the series is added to the archive (--out archive/retrospective/IBE).

Usage
  python3 retro/build_ibe.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_ibe.py 2008-02-21
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/IBE/<AS_OF>
"""
import argparse
import copy
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "IBE.json")
ENGINE = os.path.join(HERE, "templates", "ibe_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "IBE")
SYMBOL = "IBE.MC"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-26, -6, 14, 35), "gm": (7, 11, 14, 17), "op_margin": (-770, -350, 60, 480),
                     "ptm": (-720, -310, 90, 500), "np": (13, 16, 18, 20)}
RULE_T_KEYS = {"revenue": (1, False), "gm": (1, False), "op_margin": (10, False), "ptm": (10, False), "np": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "ytd", "ytd_prev", "derived",
              "sales_b", "sales_pct", "gm_pct", "opm", "opm_bp", "ptm", "ptm_bp", "np_pct", "next_print", "fy_actual", "fy_eps_later"}
RAW_KEYS = {f"{k}{s}" for k in ("rev", "gm", "ebit", "pbt", "np") for s in ("_m", "_prior_m")}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "revenue_eur_b", "diluted_shares_m", "sales_growth", "net_profit_m", "normalization_note"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "kind", "quote", "note"}
NP_RANGE_KEYS = {"low_pct", "high_pct", "base_np_m", "base_source", "shares_m", "shares_source"}   # (IBE 2010-2013)
NP_POINT_KEYS = {"np_m", "shares_m", "shares_source"}                                               # (IBE 2014-2017)
NP_GROWTH_POINT_KEYS = {"growth_pct", "base_np_m", "base_source", "shares_m", "shares_source"}       # (IBE 2014-2017)
NP_RANGE_ABS_KEYS = {"low_m", "high_m", "shares_m", "shares_source"}                                # (IBE 2018-2021)
THEME_ORDER = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",   # by live date (IBE 2018-2021)
               "GENAI", "GLP1"]                                                                       # (IBE 2022-2026)


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, trading_days, prints=()):
    """IBE.MC's weekly dates: the last trading day of each ISO week; in a week with a print, the first trading day after its
    'published' date (the ACN rule on the exchange's own trading days). The common signature of controls.py."""
    weeks = {}
    for d in sorted(trading_days):
        if start <= d <= end:
            weeks.setdefault(dt.date.fromisoformat(d).isocalendar()[:2], []).append(d)
    out = []
    for _, days in sorted(weeks.items()):
        after = [d for p in prints for d in days if days[0] <= p["published"] <= days[-1] and d > p["published"]]
        out.append(min(after) if after else days[-1])
    return out


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (thousands of euros)."""
    if k in ("op_margin", "ptm"):
        x = "ebit_k" if k == "op_margin" else "pbt_k"
        (x0, x1), (s0, s1) = r[x], r["rev_k"]
        return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)
    (a, b) = r[{"revenue": "rev_k", "gm": "gm_k", "np": "np_k"}[k]]
    return round((b / a - 1) * 100 + 0.0, 2)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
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


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value|
mg = lambda x, rev: x / rev * 100


def check_print(p):
    """Re-derive a print's quarter and rates from its year-to-date figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    for k in ("rev", "gm", "ebit", "pbt", "np"):
        c, prev = p["ytd"][k], (p["ytd_prev"][k] if "ytd_prev" in p else [0, 0])
        assert abs(r[f"{k}_m"] - (c[0] - prev[0])) < 1e-6 and abs(r[f"{k}_prior_m"] - (c[1] - prev[1])) < 1e-6, (p["quarter"], k, "derived quarter")
    assert ("ytd_prev" in p) == (p["q"] > 1), (p["quarter"], "a Q1 is its own three months; a later quarter needs the period before")
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]), "gm_pct": g1(r["gm_prior_m"], r["gm_m"]),
            "opm": round(mg(r["ebit_m"], r["rev_m"]), 2),
            "opm_bp": round((mg(r["ebit_m"], r["rev_m"]) - mg(r["ebit_prior_m"], r["rev_prior_m"])) * 100 + 0.0, 1),
            "ptm": round(mg(r["pbt_m"], r["rev_m"]), 2),
            "ptm_bp": round((mg(r["pbt_m"], r["rev_m"]) - mg(r["pbt_prior_m"], r["rev_prior_m"])) * 100 + 0.0, 1),
            "np_pct": g1(r["np_prior_m"], r["np_m"])}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        assert p["q"] == 4 and set(p["fy_actual"]) == FYA_KEYS and p["fy_actual"]["fy"] == p["fy"], (p["quarter"], "fy_actual")
    if "fy_eps_later" in p:
        assert p["q"] == 4 and "fy_actual" not in p, (p["quarter"], "fy_eps_later")


def dec_lit(x):
    """repr(x), with a digit separator where four decimals would read as a calendar year (4.2043 is written 4.204_3), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"-?\d+\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0)."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not an IBE.MC trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    # every split record sits on a split date of the price data with its ratio; every factor of the price data on or before AS_OF
    # needs a record (the four-for-one split of 2007-10-08); a distribution or rights issue needs its encoding first
    assert all(x["effective"] in yahoo and yahoo[x["effective"]] == x["ratio"] for x in facts["splits"] if x["effective"] <= as_of), \
        "a split's effective date and ratio must match the price data"
    unencoded = [d for d in yahoo if d <= as_of and d not in {x["effective"] for x in facts["splits"]}]
    if unencoded:
        sys.exit(f"{as_of}: Yahoo's factor of {min(unencoded)} needs its encoding first")
    assert not [x for x in facts["distributions"] if x["published"] <= as_of], (as_of, "a distribution needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the splits after AS_OF: as traded
    facts = copy.deepcopy(facts)
    splits_in = [x for x in facts["splits"] if x["effective"] <= as_of]
    ratio = lambda pub: math.prod(x["ratio"] for x in splits_in if pub < x["effective"])
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for k in ("guides", "events", "company_names"):
        assert not [g for g in facts[k] if g["published"] <= as_of], (k, "needs its encoding first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])
    # the per-share figures on the AS_OF share basis: each year's EPS and average shares by its own publication date
    split_years = [y for y in h["eps_normalized"] if ratio(h["eps_published"][y]) != 1]
    h["eps_normalized"] = {y: e / ratio(h["eps_published"][y]) for y, e in h["eps_normalized"].items()}
    h["diluted_shares_m"] = {y: n * ratio(h["shares_published"][y]) for y, n in h["diluted_shares_m"].items()}
    split_note = (f"; {', '.join(split_years)} ÷{splits_in[0]['ratio']:g} for the four-for-one split effective {splits_in[0]['effective']} "
                  f"({splits_in[0]['source']}; published before it)" if split_years else "")
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    # a Q4 report that prints the year's EPS extends the annual history from its date until the accounts (the ETR, WEC and AEP
    # rule); one that prints none (the Q4 2007 presentation) leaves its year out until the accounts: the year just ended stays the
    # current year and the last full year's EPS stands for it (the rollover rule)
    h["extended"] = ""
    eps_later = None
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):
            y = str(a["fy"])
            r_ = ratio(p["published"])
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], y: a["eps_normalized"] / r_},
                     revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"] * r_},
                     prev_fy_sales_growth=a["sales_growth"], sources=h["sources"] + [p["source"]],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]}): {a["normalization_note"]}')
        if p.get("fy_eps_later") and p["fy"] not in reported(h):
            eps_later = p
    # (IBE 2014-2017) the history holds the ten fiscal years to the latest one: a Q4 report's year beyond ten drops the earliest (the
    # HON, UPS, WM and TMO rule); no earlier date holds more than ten years, so none changes
    while len(h["eps_normalized"]) > 10:
        y0 = min(h["eps_normalized"], key=int)
        for k_ in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
            h[k_] = {y: v for y, v in h[k_].items() if y != y0}
        split_years = [y for y in split_years if y != y0]
        h["extended"] += f" (FY{y0[2:]} leaves: the ten fiscal years to the latest one)"
        split_note = (f"; {', '.join(split_years)} ÷{splits_in[0]['ratio']:g} for the four-for-one split effective {splits_in[0]['effective']} "
                      f"({splits_in[0]['source']}; published before it)" if split_years else "")
    for p in prints:                                   # a Q4 print in scope has its year in the history, or says why not
        assert p["q"] != 4 or p["fy"] in reported(h) or p.get("fy_eps_later"), (as_of, p["quarter"], "a Q4 print needs its year's EPS")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    pv = public[i - 1]
    prev_seg = (pv["gm_pct"], pv["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest numeric guide for the year (a growth point on the last full year's EPS); a later bound ends it ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in egs:
        assert ((set(g) - {"growth_pct"} == GUIDE_KEYS and g["kind"] in ("growth_point", "bound"))
                or (set(g) - NP_RANGE_KEYS == GUIDE_KEYS and g["kind"] == "np_growth_range")
                or (set(g) - NP_POINT_KEYS == GUIDE_KEYS and g["kind"] == "np_point")
                or (set(g) - NP_GROWTH_POINT_KEYS == GUIDE_KEYS and g["kind"] == "np_growth_point")
                or (set(g) - NP_RANGE_ABS_KEYS == GUIDE_KEYS and g["kind"] == "np_range")
                or (set(g) == GUIDE_KEYS and g["kind"] == "no_field")), (g["doc"], "a guide field with no encoding yet")
    eg = egs[-1] if egs else None
    guide_ids = [x for g in egs for x in (g["source"], g.get("base_source"), g.get("shares_source")) if x]
    if eg and eg["kind"] == "np_growth_range":
        # a net profit growth range (IBE 2010-2013): its midpoint on the last full year's net profit, over the share count of the
        # latest print public on the guide's date (the KMI and OKE 'net income over the latest print's shares' rule)
        mid = (eg["low_pct"] + eg["high_pct"]) / 2
        eps_now = round(eg["base_np_m"] * (1 + mid / 100) / eg["shares_m"], 4)
        eps_label = (f"{fy_e}: net profit guide, the {eg['doc']}'s '{eg['quote']}': the midpoint ({mid:+g}%) on FY{(cur_fy - 1) % 100:02d}'s "
                     f"net profit €{eg['base_np_m']:,.1f}M ({eg['base_source']}) over {eg['shares_m']:,.3f}M shares ({eg['shares_source']}) "
                     f"= €{money(eps_now)}")
        how = (f"the {eg['doc']}'s net profit range ({eg['low_pct']:g}% to {eg['high_pct']:g}% vs. {cur_fy - 1}), its midpoint on "
               f"FY{(cur_fy - 1) % 100:02d}'s net profit over the latest print's shares")
    elif eg and eg["kind"] == "np_point":
        # a net profit point (IBE 2014-2017): over the share count of the latest print public on the guide's date (the
        # np_growth_range reading)
        eps_now = round(eg["np_m"] / eg["shares_m"], 4)
        eps_label = (f"{fy_e}: net profit guide, the {eg['doc']}'s '{eg['quote']}': €{eg['np_m']:,.1f}M over {eg['shares_m']:,.3f}M "
                     f"shares ({eg['shares_source']}) = €{money(eps_now)}")
        how = f"the {eg['doc']}'s net profit point (€{eg['np_m']:,.0f}M) over the latest print's shares"
    elif eg and eg["kind"] == "np_range":
        # a net profit range in euros (IBE 2018-2021): its midpoint over the share count of the latest print public on the guide's date
        mid_m = (eg["low_m"] + eg["high_m"]) / 2
        eps_now = round(mid_m / eg["shares_m"], 4)
        eps_label = (f"{fy_e}: net profit guide, the {eg['doc']}'s '{eg['quote']}': the midpoint €{mid_m:,.1f}M over {eg['shares_m']:,.3f}M "
                     f"shares ({eg['shares_source']}) = €{money(eps_now)}")
        how = f"the {eg['doc']}'s net profit range (€{eg['low_m']:,.0f}M to €{eg['high_m']:,.0f}M), its midpoint over the latest print's shares"
    elif eg and eg["kind"] == "np_growth_point":
        # a net profit growth point (IBE 2014-2017): on the last full year's net profit, over the share count of the latest print
        # public on the guide's date
        eps_now = round(eg["base_np_m"] * (1 + eg["growth_pct"] / 100) / eg["shares_m"], 4)
        eps_label = (f"{fy_e}: net profit guide, the {eg['doc']}'s '{eg['quote']}': {eg['growth_pct']:+g}% on FY{(cur_fy - 1) % 100:02d}'s "
                     f"net profit €{eg['base_np_m']:,.1f}M ({eg['base_source']}) over {eg['shares_m']:,.3f}M shares ({eg['shares_source']}) "
                     f"= €{money(eps_now)}")
        how = (f"the {eg['doc']}'s ~{eg['growth_pct']:g}% growth of results, on FY{(cur_fy - 1) % 100:02d}'s net profit over the latest "
               "print's shares")
    elif eg and eg["kind"] == "growth_point":
        eps_now = round(eps_hist[last_fy] * (1 + eg["growth_pct"] / 100), 4)
        eps_label = (f"{fy_e}: EPS guide, the {eg['doc']}'s '{eg['quote']}' on FY{last_fy % 100:02d}'s €{money(eps_hist[last_fy])} "
                     f"= €{money(eps_now)}")
        how = f"the {eg['doc']}'s ~{eg['growth_pct']:g}% EPS growth on FY{last_fy % 100:02d}"
    else:
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = f"{fy_e}: no numeric EPS guide for the year, FY{last_fy % 100:02d}'s €{money(eps_now)} stands"
        if eg and eg["kind"] == "no_field":     # (IBE 2022-2026) a guide with no field, with its reason; an earlier figure no longer stands
            eps_label = (f"{fy_e}: the {eg['doc']}'s '{eg['quote']}' gives no field ({eg['note']}), so FY{last_fy % 100:02d}'s "
                         f"€{money(eps_now)} stands")
        elif eg:                                 # the bound: no field, and the earlier point no longer stands
            eps_label = (f"{fy_e}: the {eg['doc']}'s '{eg['quote']}' is a one-sided bound (no field), so FY{last_fy % 100:02d}'s "
                         f"€{money(eps_now)} stands")
        if eps_later:
            eps_label = (f"{fy_e}: no EPS figure for {cur_fy} is public yet ({eps_later['source']} prints its net profit only), so "
                         f"FY{last_fy % 100:02d}'s €{money(eps_now)} stands until the accounts")
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue growth (derived quarter)",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    mt = [m for m in facts["multi_year_targets"] if m["published"] <= as_of]
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); "
                  + (f"EPS from {how}: '{eg['quote']}' ({eg['note']})" if how else
                     f"'{eg['quote']}' ({eg['note']})" if eg else "no numeric EPS guide for the year in any filing public on this date")
                  + (f"; {mt[-1]['note']}: '{mt[-1]['quote']}' ({mt[-1]['source']})" if mt else ""))

    # ── dividend: the last full year's dividend per share the latest document states ──
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    d_ = divs[-1]
    dividend = d_["annual"] / ratio(d_["published"])
    dividend_note = d_["note"] + (f" (÷{ratio(d_['published']):g}: before the split)" if ratio(d_["published"]) != 1 else "")
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in range(1, len(common))]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)          # a day past the last reported year keeps the current year's EPS
    first_day = f"{min(eps_hist)}-01-01"           # the window starts with the history's first year (no EPS before it)
    window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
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

    # ── durability and themes: no disruption theme in the registry other than OFFSHORE is live in 2008-2009 ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] == THEME_ORDER[:len(live)], (as_of, "a live theme needs its reading of Iberdrola's own filings first", live)
    kr = facts.get("kind_reading_later")   # (IBE 2022-2026) the later accounts' 'cíclico' words, read
    kind_reading = kr["reading"] if kr and kr["published"] <= as_of else facts["kind_reading"]
    why = (f"{facts['business_quote']}. The kind is DURABLE: {kind_reading}; no disruption theme in the registry is live for "
           f"an electricity utility on this date (OFFSHORE is scoped to '{live[0][2]}'), so the watch list is empty")
    theme_ids = []
    if len(live) > 1:   # CLOUD (live 2012-10-30), read on Iberdrola's own words (IBE 2010-2013)
        tr = [t for t in facts.get("theme_reads", []) if t["theme"] == "CLOUD" and t["published"] <= as_of]
        assert tr, (as_of, "CLOUD needs its reading of Iberdrola's own filings first")
        why = (f"{facts['business_quote']}. The kind is DURABLE: {kind_reading}; no disruption theme in the registry is live for "
               f"an electricity utility on this date: OFFSHORE is scoped to '{live[0][2]}', and CLOUD (live {live[1][0]}) to "
               f"'{live[1][2]}', read as {tr[-1]['reading']} ({tr[-1]['source']}); so the watch list is empty")
        theme_ids = [tr[-1]["source"]]
    if len(live) > 2:   # (IBE 2014-2017) ECOMMERCE, STREAMING and ENERGY_TRANSITION from their live dates: each live theme read on
        # the latest accounts' own words
        parts, theme_ids = [], []
        for lf, k, scope in live[1:]:
            tr = [t for t in facts["theme_reads"] if t["theme"] == k and t["published"] <= as_of]
            assert tr, (as_of, k, "needs its reading of Iberdrola's own filings first")
            parts.append(f"{k} (live {lf}) to '{scope}', read as {tr[-1]['reading']} ({tr[-1]['source']})")
            theme_ids.append(tr[-1]["source"])
        why = (f"{facts['business_quote']}. The kind is DURABLE: {kind_reading}; no disruption theme in the registry is live for "
               f"an electricity utility on this date: OFFSHORE is scoped to '{live[0][2]}'; " + "; ".join(parts)
               + "; so the watch list is empty")
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for an electricity utility on this date; none has dated evidence"
    key_tail = ("Spain's networks and generation carry most of the gross margin;\n"
                "  the bear needs the regulated income and the generation margins to give way together.")
    cat3 = (f"(3) The {fy_now} outlook — EPS €{money(eps_now)} ({how}); no revenue or margin guide in numbers" if how else
            f"(3) The {fy_now} outlook — no numeric EPS guide for the year in force: Iberdrola guides in words and multi-year targets")
    cat4 = (f"(4) Net profit — {latest['quarter']} €{latest['raw']['np_m']:,.1f}M vs €{latest['raw']['np_prior_m']:,.1f}M "
            f"({latest['np_pct']:+.1f}%), the pre-tax margin {latest['ptm_bp']:+.1f}bp")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day and same_day[-1]["release"] < as_of:   # (IBE 2018-2021) registered after the previous day's close: public at the open
        assert "after the" in same_day[-1]["release_time"], (as_of, "same day")
        tag = f"(day after the {same_day[-1]['quarter']} print, registered after the previous close)"
    elif same_day:   # a print registered on AS_OF itself: before the open or during the session, public by the close
        assert "registered" in same_day[-1]["release_time"] and "after the" not in same_day[-1]["release_time"], (as_of, "same day")
        tag = f"(day of the {same_day[-1]['quarter']} print, public by the close)"

    deal_text, deal_ids = "", []
    later_text, later_ids = "", []   # (IBE 2022-2026) the deals agreed from 2022 are each shown, beside the earlier rule's one
    for d0 in [d0 for d0 in facts["pending_deals"] if d0["published"] <= as_of]:
        closes = [c for c in facts["deal_closings"] if c["deal"] == d0["source"] and c["published"] <= as_of]
        ends = [c for c in facts.get("deal_terminations", []) if c["deal"] == d0["source"] and c["published"] <= as_of]
        if d0["published"] >= "2022-01-01":
            if not closes:
                later_text, later_ids = later_text + f"; {d0['note']}", later_ids + [d0["source"]]
            elif h["published"] < closes[-1]["published"]:
                later_text, later_ids = later_text + f"; {closes[-1]['note']}", later_ids + [closes[-1]["source"]]
            continue
        if ends:   # (IBE 2022-2026) a terminated deal: its termination until the next accounts, then nothing
            deal_text, deal_ids = (f"; {ends[-1]['note']}", [ends[-1]["source"]]) if h["published"] < ends[-1]["published"] else ("", [])
        elif not closes:
            deal_text, deal_ids = f"; {d0['note']}", [d0["source"]]
        elif h["published"] < closes[-1]["published"]:
            deal_text, deal_ids = f"; {closes[-1]['note']}", [closes[-1]["source"]]
    deal_text, deal_ids = deal_text + later_text, deal_ids + later_ids
    company = facts["company"]
    caps = [c for c in facts.get("capital_notes", []) if c["published"] <= as_of]   # (IBE 2010-2013)
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [pv["source"]] + [p["ytd_prev"]["source"] for p in prints if "ytd_prev" in p]
           + guide_ids + [m["source"] for m in mt] + [d_["source"]] + deal_ids + [x["source"] for x in splits_in]
           + [c["source"] for c in caps] + theme_ids)
    sources = [dict(id=x, **{k: v for k, v in facts["sources"][x].items() if k not in ("listed_on", "file")}) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} ({exchange}: {listed}, IBE.MC, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/IBE.MC/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta (vs the S&P 500 on the days "
                                f"both trade), the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    r_ = latest["raw"]
    LATEST = {"quarter": latest["quarter"], "release": latest["release"], "sales_b": latest["sales_b"], "sales_pct": latest["sales_pct"],
              "gm_pct": latest["gm_pct"], "opm": latest["opm"], "opm_bp": latest["opm_bp"], "ptm": latest["ptm"],
              "ptm_bp": latest["ptm_bp"], "np_pct": latest["np_pct"], "np_m": r_["np_m"], "np_prior_m": r_["np_prior_m"]}
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = (f"Activity: {latest['quarter']} {latest['derived']}: revenues €{r_['rev_m']:,.1f}M vs €{r_['rev_prior_m']:,.1f}M, "
                f"gross margin €{r_['gm_m']:,.1f}M vs €{r_['gm_prior_m']:,.1f}M, EBIT €{r_['ebit_m']:,.1f}M vs €{r_['ebit_prior_m']:,.1f}M, "
                f"profit before tax €{r_['pbt_m']:,.1f}M vs €{r_['pbt_prior_m']:,.1f}M{deal_text}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    franchise_q = (f"{latest['quarter'].split()[0]} gross margin {latest['gm_pct']:+.1f}%, EBIT margin {latest['opm']:.2f}% "
                   f"({latest['opm_bp']:+.0f}bp)")
    balance_text = f"dividend €{dividend:.3f} a share for the last full year; the 2007 share issues for ScottishPower (in BASE as dilution)"
    capital_return = f"a dividend of €{dividend:.3f} a share for the last full year (interim and complementary); no buyback programme in force"
    if caps:   # (IBE 2010-2013) the scrip issues, the Qatar Holding issue, the merger, the 2013 capital reduction: text, shares in BASE
        balance_text = (f"dividend €{dividend:.3f} a share for the last full year; "
                         + "; ".join(f"{c['note']} ({c['source']})" for c in caps) + " (the new shares in BASE as dilution)")
    if d_["year"] >= 2010:
        buyback = [c for c in caps if "capital reduction" in c["note"]]
        capital_return = (f"a shareholder remuneration of €{dividend:.3f} a share for the last full year (cash and the price Iberdrola "
                          "guarantees for the scrip rights); " + (f"{buyback[-1]['note']} ({buyback[-1]['source']})" if buyback
                                                                     else "no buyback programme in force"))
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  Electricity networks, generation and renewables (Spain, United Kingdom, Americas)
Generated by retro/build_ibe.py from retro/facts/IBE.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "IBE"
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
YAHOO_SYMBOL = "IBE.MC"   # the price series (Mercado Continuo, euros); the outcome benchmark stays retro_tool's default
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); electricity utility signals "
               "with Iberdrola's rule-T thresholds, from the filings Iberdrola registered with the CNMV")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
EXCHANGE        = {R(exchange)}   # display only; {listing[-1]["note"]}
CURRENT_PRICE   = {close:.2f}   # EUR, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF (from the history's first year, {min(eps_hist)})
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500 (days both trade)
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["eps_basis"]}{split_note}
EPS_FIRST_EXCLUDED = ""
REVENUE_HIST  = {"{" + ", ".join(f"{y}: {dec_lit(round(v, 6))}" for y, v in rev.items()) + "}"}   # revenue ('importe neto de la cifra de negocios'), EUR bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average shares in circulation (the accounts' EPS note), M, on the AS_OF basis
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["fy_label"]}'s operating profit ('beneficio de explotación') on revenue, the accounts'
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["fy_label"]}'s profit before tax on revenue, the accounts'
TAX_RATE      = {dec_lit(h["tax_rate"])}   # {h["fy_label"]}'s income tax on profit before tax, the accounts'
CONS_DIVIDEND = {dividend:.4f}   # {dividend_note} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Net profit growth"
KIND_TEXT     = "An integrated electricity utility (networks, generation, renewables)"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's gross margin growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_op_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(shares[max(shares)] / 1000, 5)!r}   # the average shares of {h["fy_label"]}, bn
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(f"{h['fy_label']} revenue (one line: the segment revenues are not transcribed), EUR bn")}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(balance_text)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(capital_return)}
THEME_FACTORS   = []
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
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/IBE)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    days = trading_days(SYMBOL)
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(days), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
