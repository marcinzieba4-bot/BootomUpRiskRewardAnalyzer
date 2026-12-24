#!/usr/bin/env python3
"""
Build BSX retrospective models from the dated fact sheet (retro/facts/BSX.json).

The BSX sibling of build_amgn.py (itself the LLY builder): the same frozen rules (retro method r2), the same weekly dates and the
same market statistics, with medical device signals (retro/templates/bsx_engine.py.tmpl, the BSX engine with Boston Scientific's
own rule-T thresholds). For each as-of date the builder
  1. selects only the history vintage, prints, guides and restatements whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (Yahoo's last split is 2003-11-06, the split
     record; every per-share fact was published after it, so it restates none and the close is the price as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Boston Scientific's fiscal year is the calendar year. EPS (retro/README.md, "BSX"):
  - 2002-2005 at the company's net income per share excluding net special charges (the ACN and SYK rule: the special charges the
    releases list, litigation, purchased research and development, retirement and business optimization costs, are one-offs),
    each from the latest Q4 release that prints the year on that basis;
  - 2001 is a loss with no figure excluding only one-offs, so it takes the years before it: the history and the P/E window start
    with 2002 (the MU, NEM, HON and BSX rule);
  - 2006, 2007 and 2008 are GAAP losses (the company's adjusted EPS from 2006 also removes amortization expense, which recurs, and
    stock compensation to the Q2 2007 release), each excluded as the latest year and then a gap: its own days leave the window
    (the NKE FY2018, BMY FY2015, MU and AMD rule).
The method r2 inputs map as follows:
  - current-FY EPS: the fiscal-year GAAP EPS guide midpoint (first filed for FY2009 in the Q1 2009 release; the FY2007 and FY2008
    full-year guides were given on the conference calls only, never filed); with no fiscal-year guide in a filing the last full
    year's EPS stands (the rollover rule: FY05's $1.82); a range whose midpoint is a loss has no P/E (the LLY rule),
  - forward revenue growth: every release guides the next quarter's net sales in dollars, read against the year-ago quarter's net
    sales as its own release printed them (the NVDA, INTC, CRM and ADBE level rule); where the release states the guide's growth on
    a constant currency basis (the Q1 2009 release's Q2 2009 guide, 3-9% excluding divested businesses) that stated local-currency
    range is used (method r2's LC guide); the fiscal-year net sales range in dollars (FY2009) sets the segment bridge only,
  - guided margin step: none (no margin guide in numbers); the margin signal takes the latest quarter's pre-tax margin change.
A later 8-K that updates a print's results before its 10-Q or 10-K ('restated': the 8-Ks of 2009-02-26 and 2009-11-06) replaces the
print's pre-tax income and EPS from its own date.

(BSX 2022-2026) The same rules from 2022: the FY2021-FY2025 10-Ks reserve Item 6, so each vintage takes its statement of operations'
three years and carries the rest; FY2022 is excluded as distorted by its listed one-offs (the AAPL FY2002 test on the summed lines,
as for FY2011); every next-quarter guide is reported growth, a decline included (Q4 2026); a filing that does not reaffirm the year's
GAAP EPS guide (the 8-K of 2025-05-28) voids that field only ('withdrawn' with 'scope' "eps"); the 2026 guides give adjusted EPS only
('adj_only': no field, the last full year's GAAP EPS stands); the 8-K of 2026-09-08 ('unlikely to meet' the Q3 and full year 2026
guidance, no new figure) is a withdrawal; GENAI and GLP1 are read on each vintage 10-K (GLP1 in scope by its cardio-device words, off
the watch list as no filing names GLP-1 or other weight-loss drugs).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Releases accepted before the open are dated their own day (Q2 and Q3 2007, Q4 2008); the others
came after the close and are dated the next trading day.

Output goes to staging/retrospective/BSX until the series is added to the archive (--out archive/retrospective/BSX).

Usage
  python3 retro/build_bsx.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/BSX/<AS_OF>
"""
import argparse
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
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money, on_basis, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "BSX.json")
ENGINE = os.path.join(HERE, "templates", "bsx_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "BSX")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"us": (-29, -9, 10, 82), "intl": (-17, -1, 15, 37), "sales": (-31, -6, 19, 62),
                     "gross_margin": (-1190, -620, -40, 470), "pretax_margin": (-11470, -5940, -410, 3210)}
RULE_T_KEYS = {"us": (1, False), "intl": (1, False), "sales": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def one_year_engine(engine):
    """(BSX 2014-2017) The engine for a history of one EPS year (the bounds rule of method r2): no EPS CAGR, so BULL is BASE's rate
    (its "at least BASE" floor), and the span reads the year alone. From the FY2014 vintage's ten years (2005-2014) cut at the Q4 2015
    print, FY11's $0.29 is the only year kept (2006-2010 and 2012-2016 excluded, 2005 out of the ten years). An engine string passed
    in (a sensitivity's edited copy) is transformed the same way; templates/bsx2_engine.py.tmpl must equal one_year_engine(ENGINE)."""
    reps = (
        ('# retro/README.md, "BSX").\n',
         '# retro/README.md, "BSX"). The one-year copy (BSX 2014-2017): with a single EPS year in the history, BULL is BASE\'s rate.\n'),
        ('_SPAN             = f"FY{_FY[0] % 100:02d}-FY{_FY[-1] % 100:02d}" + ',
         '_SPAN             = (f"FY{_FY[0] % 100:02d}" if len(_FY) == 1 else f"FY{_FY[0] % 100:02d}-FY{_FY[-1] % 100:02d}") + '),
        ('    "BULL":  _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]),   # EPS CAGR over the history\n',
         '    "BULL":  _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]) if len(_FY) > 1 else -math.inf,   # EPS CAGR (one '
         'year: none, BASE\'s rate below)\n'),
        ('    "BULL":  f"EPS +{SCENARIO_CAGR[\'BULL\']*100:.1f}%/yr ({_SPAN} CAGR); P/E holds its 75th pct",\n',
         '    "BULL":  (f"EPS +{SCENARIO_CAGR[\'BULL\']*100:.1f}%/yr ({_SPAN} CAGR); P/E holds its 75th pct" if len(_FY) > 1 else\n'
         '              f"EPS +{SCENARIO_CAGR[\'BULL\']*100:.1f}%/yr (no EPS CAGR in {_SPAN} alone: BASE\'s rate); P/E holds its 75th pct"),\n'),
    )
    for a, b in reps:
        assert engine.count(a) == 1, a
        engine = engine.replace(a, b)
    return engine


def fiscal_year_end(n):
    """Boston Scientific's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def eps_rng(lo, hi):
    """an EPS range: '3.80-3.95'; a loss in parentheses: '(2.06)-(1.56)'"""
    m = lambda v: f"({money(-v)})" if v < 0 else money(v)
    return m(lo) if lo == hi else f"{m(lo)}-{m(hi)}"


def usd_rng(lo, hi):
    """a dollar revenue guide in billions: '$21.8-22.8B' (the BMY form)"""
    b = lambda v: f"{v:.1f}" if round(v, 1) == v else f"{v:.2f}"
    return f"about ${b(lo)}B" if lo == hi else f"${b(lo)}-{b(hi)}B"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions)."""
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        return round((r["intl_m"][1] / r["intl_m"][0] - 1) * 100, 2)
    if k == "sales":
        return round((r["net_sales_m"][1] / r["net_sales_m"][0] - 1) * 100, 2)
    (a0, a1) = r["net_sales_m"]
    if k == "gross_margin":
        (c0, c1) = r["cost_m"]                     # the gross margin on net sales
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (p0, p1) = r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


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
    """Re-derive a print's growth and margins from its raw published figures (they must match)."""
    r = p["raw"]
    m, m0 = (r["rev_m"] - r["cos_m"]) / r["rev_m"] * 100, (r["rev_prior_m"] - r["cos_prior_m"]) / r["rev_prior_m"] * 100
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    gs = p.get("geo_stated", {})     # (BSX 2014-2017) a growth rate the release states where it prints no dollar split
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1),
            "us_pct": gs.get("us_pct") if r["us_m"] is None else round((r["us_m"] / r["us_prior_m"] - 1) * 100, 1),
            "intl_pct": gs.get("intl_pct") if r["intl_m"] is None else round((r["intl_m"] / r["intl_prior_m"] - 1) * 100, 1),
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "diluted_shares_m": float(r["diluted_shares_m"])}
    for k, v in want.items():
        assert p[k] == v or (p[k] is not None and v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    if r["us_m"] is None:      # (BSX 2010-2013) from the Q1 2013 release no U.S. and international split of net sales: n/r
        assert p["published"] >= "2013-01-01" and r["intl_m"] is None, p["quarter"]
        return
    # U.S. plus international (plus divested businesses) add to the quarter's net sales, this year and the year before
    assert abs(r["us_m"] + r["intl_m"] + r["divested_m"] - r["rev_m"]) < 1.5, (p["quarter"], "U.S. + international")
    assert abs(r["us_prior_m"] + r["intl_prior_m"] + r["divested_prior_m"] - r["rev_prior_m"]) < 1.5, (p["quarter"], "year-ago")


def restate(p, as_of):
    """A print updated by a later 8-K before its 10-Q or 10-K (the 8-Ks of 2009-02-26 and 2009-11-06), or by its own 10-Q (the Q1 2011,
    Q2 2012 and Q3 2012 10-Qs, BSX 2010-2013): from that filing's date the print takes its pre-tax income, margin and EPS (the JPM
    and SCHW 'restated' encoding)."""
    p = json.loads(json.dumps(p))
    for r in p.get("restated", []):
        if r["published"] <= as_of:
            p["raw"]["pretax_m"] = r["pretax_m"]
            p.update(eps_q=r["eps_q"], pretax_margin=r["pretax_margin"], pretax_margin_bp=r["pretax_margin_bp"],
                     restated_note=r["note"], restated_source=r["source"])
    return p


def geo(p, as_of):
    """A print's U.S. and international net sales growth (each release's worldwide sales table states both)."""
    return p["us_pct"], p["intl_pct"], p["geo_note"], None


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # every price of the window on the AS_OF share basis: Yahoo's split-adjusted series times its factors after AS_OF (none after 2003)
    chart = retro_tool.chart("BSX")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    # a split record must sit on a split date of the price data; on_basis applies it only to facts published before it (none here)
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    assert {s_ for s_ in yahoo_splits if s_ > "2002-01-01"} <= {s["effective"] for s in facts["splits"]}, \
        "a Yahoo split inside a P/E window needs its split record first"
    assert not chart.get("events", {}).get("dividends"), "a Yahoo dividend: decide its encoding first (BSX pays none to 2009)"
    assert not facts.get("distributions"), "a distribution needs the 'distributions' encoding first (the BMY and MAR rule)"
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        for y, pub in v.get("eps_published", {}).items():     # every per-share fact was published after the 2003 split
            assert all(pub >= s["effective"] for s in facts["splits"]), (y, pub)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    facts = {**facts, "prints": [restate(p, as_of) for p in facts["prints"]]}
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    # on_basis (the shared split helper) divides every Q4 print's full-year EPS; an excluded year has none, so a NaN stands in for it
    # there and None comes back after (the NKE, XOM, PFE, BMY, LLY and AMGN encoding)
    held = {p["quarter"] for p in facts["prints"] if "fy_actual" in p and p["fy_actual"]["eps_normalized"] is None}
    facts = {**facts, "prints": [{**p, "fy_actual": {**p["fy_actual"], "eps_normalized": math.nan}} if p["quarter"] in held else p
                                 for p in facts["prints"]]}
    facts, split_ids = on_basis(facts, as_of)
    for p in facts["prints"]:
        if p["quarter"] in held:
            p["fy_actual"]["eps_normalized"] = None
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # a year excluded from the EPS history ('eps_excluded': a loss with no published figure excluding only one-offs) is still
    # reported (the NKE FY2018, XOM FY2020, BMY 2015, LLY 2008 and MU rule)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a medical device maker in 2008-2009 (OFFSHORE is scoped to IT services;
    # the others are not live yet); the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the BSX builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    for k in ("company_names", "dividends", "listings"):
        if [c for c in facts.get(k, []) if c["published"] <= as_of]:
            sys.exit(f"{as_of}: the BSX builder has no encoding for '{k}'; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                        # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:        # a loss year (2007-2010, 2012): excluded, as the latest year and then a gap
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            else:                                  # (BSX 2010-2013) a kept year (FY2011, GAAP): it joins the EPS history
                h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                         eps_basis={**h.get("eps_basis", {}), y: a["eps_basis"]})
            h.update(fy_label=a["fy_label"],
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]} {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_us_pct=a["us_pct"], prev_fy_intl_pct=a["intl_pct"],
                     tax_rate=a["tax_rate"], tax_note=a["tax_note"],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            # (BSX 2010-2013) the history holds the ten fiscal years to the latest one: a Q4 print's year drops the earliest (the HON,
            # UPS, WM and TMO rule; first met on 2013-01-29, when the Q4 2012 print's year drops 2002)
            first = a["fy"] - 9
            if a["fy"] >= 2012 and min(int(k) for k in h["revenue_usd_b"]) < first:
                cut = lambda d: {k: v for k, v in d.items() if int(k) >= first}
                eps_dropped = {int(k): v for k, v in h["eps_normalized"].items() if int(k) < first}
                h.update(eps_normalized=cut(h["eps_normalized"]), eps_excluded=cut(h.get("eps_excluded", {})),
                         revenue_usd_b=cut(h["revenue_usd_b"]), diluted_shares_m=cut(h["diluted_shares_m"]),
                         normalization=h["normalization"].replace("2001 is a loss with no figure excluding only one-offs, so the history "
                                                                  "and the P/E window start with 2002; ",
                                                                  f"the ten fiscal years to the latest one, so {first - 1} leaves the "
                                                                  "history; "))
                if a["fy"] >= 2021:   # (BSX 2022-2026) a kept year that leaves the ten years (FY11 at the Q4 2021 print) leaves the list
                    for y_, v_ in eps_dropped.items():
                        h["normalization"] = h["normalization"].replace(f"FY{y_ % 100:02d} ${v_:.2f}, ", "")
                if "leaves the history; " in h["normalization"]:   # (BSX 2014-2017) a vintage that already names its first year
                    h["normalization"] = re.sub(r"the ten fiscal years to the latest one, so \d{4} leaves the history; ",
                                                f"the ten fiscal years to the latest one, so {first - 1} leaves the history; ", h["normalization"])
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    us_now, intl_now, geo_note, geo_src = geo(latest, as_of)
    prev = (geo(public[i - 1], as_of)[0], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: FY05, as FY06-FY08 are excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:              # a guide dated AS_OF meets AS_OF's close only if it was public before it
        filed = facts["sources"][g["source"]]["filed"]   # (BSX 2010-2013) accepted after the previous day's close: public before the open
        assert g["published"] < as_of or "before the open" in filed or filed[:10] < as_of, (as_of, g["source"])
    # (BSX 2018-2021) a withdrawal (the 8-K of 2020-03-30) voids every earlier guide of the year (the SPGI, UNH and MMM encoding)
    wd = next((g for g in reversed(guides) if g.get("withdrawn") and g.get("scope") != "eps"), None)
    live_g = guides[guides.index(wd) + 1:] if wd else guides
    # (BSX 2022-2026) a filing that does not reaffirm the year's GAAP EPS guide (the 8-K of 2025-05-28, scope "eps") voids the EPS
    # fields before it only; the sales guide it reaffirms stands
    wde = next((g for g in reversed(live_g) if g.get("withdrawn") and g.get("scope") == "eps"), None)
    live_e = live_g[live_g.index(wde) + 1:] if wde else live_g
    stated = lambda k, gs=None: next((g for g in reversed(live_g if gs is None else gs) if k in g), None)
    ge, ga, gr = stated("eps_guide", live_e), stated("eps_adj", live_e), stated("rev_guide_usd_b")
    gp = stated("rev_guide_pct")       # (BSX 2018-2021) the fiscal-year revenue guide stated as growth on a reported basis
    wd_e = wde if wde and not ge else None
    adj_only = bool(ga) and ga.get("adj_only") and not ge    # (BSX 2022-2026) the 2026 guides: adjusted EPS only
    loss_guide = bool(ge) and sum(ge["eps_guide"]) / 2 <= 0
    if ge and not loss_guide:
        eps_now = round(sum(ge["eps_guide"]) / 2, 3)
        eps_label = f"{fy_e} GAAP EPS, guide midpoint"
    else:   # no fiscal-year GAAP EPS guide in a filing, or a guided loss: the last full year's EPS stands (rollover rule)
        eps_now = eps_hist[last_fy]
        why = (f"the GAAP EPS guide (${eps_rng(*ge['eps_guide'])}, {ge['doc']}) is a loss, which has no P/E" if loss_guide
               else f"the {fy_now} guidance was withdrawn ({wd['doc']}: {wd['quote']}) and no later guide is in a filing" if wd
               else f"the {fy_now} GAAP EPS guide was not reaffirmed ({wd_e['doc']}: {wd_e['quote']}) and no later GAAP EPS guide is "
                    "in a filing" if wd_e
               else f"the {fy_now} EPS guide is the company's adjusted EPS only (${eps_rng(*ga['eps_adj'])}, {ga['doc']}), which also "
                    "removes amortization expense, which recurs; no GAAP EPS guide is in a filing" if adj_only
               else "no fiscal-year GAAP EPS guide in a filing (the releases guide the next quarter)")
        basis = h.get("eps_basis", {}).get(str(last_fy), "excluding net special charges")   # (BSX 2010-2013) FY11 is GAAP
        basis = "at GAAP" if basis == "GAAP" else basis
        gap = [excluded.get(y, "") for y in range(last_fy + 1, cur_fy)]
        gap_why = ("GAAP losses with no figure excluding only one-offs" if all(not g.startswith("distorted") for g in gap) else
                   # (BSX 2018-2021) a year in the gap distorted by its listed one-offs (FY2019's tax benefit)
                   ("distorted by its listed one-offs" if len(gap) == 1 else "GAAP losses or years distorted by their listed "
                    "one-offs") + ", with no figure excluding only them")
        eps_label = (f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} {basis} stands" +
                     (f" (FY{last_fy % 100 + 1:02d}" + (f"-FY{(cur_fy - 1) % 100:02d}" if cur_fy - 1 > last_fy + 1 else "") +
                      f" excluded: {gap_why})" if cur_fy - 1 > last_fy else ""))
    fy_prev_s = fy_prev_s_ = f"FY{max(rev) % 100:02d}"
    # forward revenue growth: the latest print's next-quarter net sales guide (every release of the range gives one)
    qg = latest["q_guide"]
    nq = latest["next_print"].split(" print")[0]
    # (BSX 2018-2021) a filing after the latest print on the quarter it guides: a preliminary estimate of the quarter just ended is
    # that quarter's guide (the TMO and AMD rule), a withdrawal leaves no guide (the 8-K of 2020-03-30)
    upd = [u for u in facts.get("q_updates", []) if latest["published"] <= u["published"] <= as_of and u["quarter"] == nq]
    for u in upd:                 # a filing dated AS_OF meets AS_OF's close only if it was public before it
        assert u["published"] < as_of or "before the open" in facts["sources"][u["source"]]["filed"], (as_of, u["source"])
    u = upd[-1] if upd else None
    if u and u["kind"] == "estimate":
        v = u.get("lc_point", u.get("rep_point"))
        fwd = [float(v), float(v)]
        fwd_kind = (f"{nq} preliminary estimate ({u['doc']}), {u['basis']}: '{u['quote']}' (an estimate for the quarter just ended, "
                    "read as its guide: the TMO and AMD rule)")
        fwd_label, fwd_short, fwd_period = f"{nq} estimate", f"{nq} estimate", nq
    elif qg is None or (u and u["kind"] == "withdrawn"):     # no guide: the latest quarter's net sales growth as reported
        fwd = [latest["sales_pct"], latest["sales_pct"]]
        fwd_kind = (f"no {nq} guide in a filing (" + (f"withdrawn by the {u['doc']}: '{u['quote']}'" if u else
                    f"the {latest['quarter']} release gives none and says '{latest['q_guide_none']}'") +
                    f"): the latest quarter's net sales growth as reported, {latest['quarter']} {latest['sales_pct']:+.1f}%")
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} net sales growth", "latest quarter", latest["quarter"]
    elif qg.get("rep_range"):   # (from the Q4 2018 release) the guide stated as growth on a reported basis
        fwd = [float(x) for x in qg["rep_range"]]
        fwd_kind = (f"{qg['quarter']} net sales guide ({latest['quarter']} release), stated as growth against the prior year period on a "
                    f"reported basis: '{qg['rep_quote']}'")
    elif qg.get("lc_range"):      # the guide's growth stated on a constant currency basis (method r2's LC guide)
        fwd = [float(x) for x in qg["lc_range"]]
        fwd_kind = (f"{qg['quarter']} net sales guide {usd_rng(*qg['rev_usd_b'])} ({latest['quarter']} release), " +
                    qg.get("lc_basis", "stated as growth on a constant currency basis excluding divested businesses") +   # (BSX 2014-2017)
                    f": '{qg['lc_quote']}'")
    else:                       # a dollar range against the year-ago quarter's net sales as its own release printed them
        fwd = [round((v * 1000 / qg["year_ago_m"] - 1) * 100, 1) for v in qg["rev_usd_b"]]
        fwd_kind = (f"{qg['quarter']} net sales guide {usd_rng(*qg['rev_usd_b'])} ({latest['quarter']} release) on the year-ago "
                    f"quarter's ${qg['year_ago_m']:,.0f}M ({qg['year_ago_source']}), as reported")
    if qg is not None and not u:
        fwd_label, fwd_short, fwd_period = f"{qg['quarter']} net sales guide", f"{qg['quarter']} guide", qg["quarter"]
    if gp and (not gr or gp["published"] > gr["published"]):    # (BSX 2018-2021) the growth guide on the last full year's net sales
        fy_rev_b = last_rev * (1 + sum(gp["rev_guide_pct"]) / 200)
        fy_rev_label = f"{fy_now} net sales growth guide midpoint ({gp['doc']}) on {fy_prev_s_}'s net sales"
    elif gr:      # the fiscal-year net sales range in dollars sets the segment bridge (BASE stays the next-quarter guide)
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} net sales guide midpoint ({gr['doc']})"
    else:
        fy_rev_b = last_rev * (1 + sum(fwd) / 200)
        fy_rev_label = f"no {fy_now} net sales guide in a filing: the {fwd_short}'s growth applied to the year"
    if qg is None:
        bits = [f"no {nq} guide: the {latest['quarter']} release gives none and says '{latest['q_guide_none']}'"]
    else:
        qe = qg["eps_gaap"]
        qs = (usd_rng(*qg["rev_usd_b"]) + f" ({pct_range(*fwd)})" if qg.get("rev_usd_b") else
              f"{pct_range(*qg['rep_range'])} reported")
        bits = [f"{qg['quarter']} net sales {qs}, " + (f"GAAP EPS ${eps_rng(*qe)}" if qe else       # (BSX 2022-2026) adjusted only
                f"adjusted EPS ${eps_rng(*qg['eps_adj'])} only, no GAAP figure") + " (a quarter: no fiscal-year field)"]
    bits += [f"{x['doc']}: " + ("withdrawn" if x["kind"] == "withdrawn" else f"{nq} estimate {pct_range(*fwd)}") for x in upd]
    if guides:
        bits += ([f"{fy_now} GAAP EPS ${eps_rng(*ge['eps_guide'])}" + (" (a loss: no P/E, so not used)" if loss_guide else "")]
                 if ge else []) + \
                ([f"the GAAP EPS guide not reaffirmed ({wde['doc']}: {wde['quote']})"] if wde else []) + \
                ([f"the company's adjusted EPS ${eps_rng(*ga['eps_adj'])} (shown only: it also removes amortization expense, "
                  "which recurs)"] if ga else []) + \
                ([f"{fy_now} net sales {usd_rng(*gr['rev_guide_usd_b'])} (the segment bridge)"] if gr and not gp else []) + \
                ([f"{fy_now} net sales growth {pct_range(*gp['rev_guide_pct'])} reported (the segment bridge)"] if gp else []) + \
                ([f"the {fy_now} guidance withdrawn ({wd['doc']}: {wd['quote']})" + (f"; guided again in the {live_g[0]['doc']}"
                                                                                       if live_g else "")] if wd else [])
        # (BSX 2010-2013) words on the year's guide since its last numeric range (the 8-Ks of 2010-03-15 and 2010-04-15): the range stands
        words = [w for w in facts.get("adds_nothing", {}).values()
                 if w.get("guide_fy") == cur_fy and guides[-1]["published"] <= w["published"] <= as_of]
        bits += [f"since then the {w['doc']}: '{w['quote']}' (words: the last numeric range stands)" for w in words]
        guide_text = (f"Guides ({latest['quarter']} release" + "".join(f", {g['doc']}" for g in guides if g["doc"] != f"{latest['quarter']} release")
                      + "): " + "; ".join(bits))
    else:
        fyw = latest.get("fy_guide_words") or next((p.get("fy_guide_words") for p in reversed(prints) if p.get("fy_guide_words")), None)
        bits.append(f"no {fy_now} guide in a filing" + (f" ('{fyw}': the call was not filed)" if fyw else
                                                        f" ('{facts['fy07_guide_words']['quote']}', {facts['fy07_guide_words']['source']})"
                                                        if cur_fy == 2007 else ""))
        guide_text = f"Guides ({latest['quarter']} release): " + "; ".join(bits)
    margin_guided = False                          # no margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: none (each 10-K: no cash dividend) ──
    dividend, dividend_note, dividend_src = h["dividend_annual"], h["dividend_note"], None
    # (BSX 2010-2013) a share repurchase program announced after the vintage: text only (the buyback reaches BASE through the shares)
    bb = [b for b in facts.get("buyback_programs", []) if h["published"] < b["published"] <= as_of]
    if bb:
        h = {**h, "cash_return_text": h["cash_return_text"] + "".join(f"; since then {b['text']} ({b['source']})" for b in bb)}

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
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    # an excluded year's own days leave the window (the r2 rule's "the window starts after it", for a year that is not the first)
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
    key_tail = ("Stent and defibrillator market swings drive the decline, by the company's own account\n"
                "  (the Q4 2006 release); the bear needs net sales to keep falling while charges continue.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],      # (BSX 2018-2021)
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                        "GLP1"]), \
        (as_of, "a live theme needs its scope reading for Boston Scientific first", live)
    why = (h["why"] + f"; of the live themes, OFFSHORE is scoped to '{live[0][2]}', which names no medical device maker, so the "
           "watch list is empty")
    if len(live) > 1:   # (BSX 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the SYK and MMM wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = (h["why"] + f"; no disruption theme in the registry is live for a medical device maker on this date (of the live themes, "
               f"{scopes}: none names medical devices" + (" but GLP1, read below" if len(live) > 8 else "") +   # (BSX 2022-2026)
               f"), so the watch list is empty; {h['cloud_note']}")
        theme_summary = ("no theme in the registry is live for a medical device maker on this date (CLOUD and OFFSHORE are scoped to "
                         "IT); none has dated evidence")
    if len(live) > 2:   # (BSX 2014-2017) from ECOMMERCE's 2015-01-01: each later live theme read on the vintage 10-K's own words
        reads = h.get("theme_reads", {})
        # (BSX 2022-2026) GLP1 (live from 2023-08-08) names cardio devices in its scope, so it is read as in scope for a maker of
        # cardiovascular devices; it joins the watch list only from a Boston Scientific filing that names GLP-1 or other weight-loss
        # drugs (the PEP and SYK GLP1 rule): none does, so it stays off
        scope_end = lambda k: (", in scope (its registered scope names cardio devices, which Boston Scientific makes) but off the "
                               "watch list, as no Boston Scientific filing names GLP-1 or other weight-loss drugs (the PEP and SYK "
                               "GLP1 rule)" if k == "GLP1" else ", out of scope")
        for _, k, _ in live[7:]:
            assert k in reads, (as_of, k, "a theme live from 2022 needs the vintage's reading")
        why += "; " + "; ".join(f"{k}: " + (f"read on the {h['fy_label']} 10-K, {reads[k]}" if k in reads else
                                                     "no reading in the vintage 10-K") + scope_end(k)
                                for _, k, _ in live[2:])
        theme_summary = ("no theme in the registry is live for a medical device maker on this date (CLOUD and OFFSHORE are scoped to "
                         "IT, the later themes to retail, pay-TV and fossil reserves); none has dated evidence")
        if len(live) > 5:   # (BSX 2018-2021) EV from 2020-01-01, CRYPTO from 2020-10-21
            theme_summary = ("no theme in the registry is live for a medical device maker on this date (CLOUD and OFFSHORE are scoped "
                             "to IT, the later themes to retail, pay-TV, fossil reserves, combustion vehicles"
                             + (" and payments networks" if len(live) == 7 else ", payments networks and software seats"
                                if len(live) == 8 else "") + "); none has dated evidence")
        if len(live) > 8:   # (BSX 2022-2026) GLP1 from 2023-08-08: in scope, no company acknowledgement, off the watch list
            theme_summary = ("of the themes in the registry only GLP1 is in scope for a medical device maker (its scope names cardio "
                             "devices); no Boston Scientific filing names GLP-1 or other weight-loss drugs, so the watch list is empty "
                             "(CLOUD and OFFSHORE are scoped to IT, the others to retail, pay-TV, fossil reserves, combustion vehicles, "
                             "payments networks and software seats)")
    cat3 = (f"(3) {fy_now} GAAP EPS guide ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" + (": a loss, no P/E" if loss_guide else "")
            if ge else f"(3) A {fy_now} GAAP EPS guide in a filing — withdrawn ({wd['doc']}), none since" if wd
            else f"(3) A {fy_now} GAAP EPS guide in a filing — not reaffirmed ({wd_e['doc']}), none since" if wd_e
            else f"(3) A {fy_now} GAAP EPS guide in a filing — none (adjusted EPS only, {ga['doc']})" if adj_only
            else f"(3) A {fy_now} GAAP EPS guide in a filing — none yet (the releases guide the next quarter)")
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where litigation, purchased R&D, restructuring and impairment charges land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    # a print dated AS_OF meets AS_OF's close only if it was public before it: before the open or during the session
    # (a release accepted before the open is dated its own day; the weekly date is the next trading day after it)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day after the {same_day[-1]['quarter']} release, public before the open)"

    company, exchange = h["company"], h["exchange"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides]
           + [w["source"] for w in facts.get("adds_nothing", {}).values()
              if w.get("guide_fy") == cur_fy and guides and guides[-1]["published"] <= w["published"] <= as_of]
           + ([dividend_src] if dividend_src else []) + ([geo_src] if geo_src else []) + split_ids
           + [b["source"] for b in bb] + ([latest["q_guide"]["year_ago_source"]] if latest["q_guide"] else [])
           + [x["source"] for x in upd] + ([latest["restated_source"]] if latest.get("restated_source") else [])
           + [r["source"] for p in prints for r in p.get("restated", []) if r["published"] <= as_of])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, BSX and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/BSX/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "us_pct", "intl_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    latest_view = {**latest, "us_pct": us_now, "intl_pct": intl_now}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    volumes = (f"U.S. and international net sales: {geo_note}; {latest['lc_note']}"
               + (f"; {latest['eps_note']}" if latest.get("eps_note") else "")
               + (f"; {latest['restated_note']}" if latest.get("restated_note") else ""))
    lead_name, lead_v = groups[0][0], groups[0][1]       # the largest division: Cardiovascular
    sw, gw_basis = "net sales", "net sales"
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    R = repr
    head = f'''#!/usr/bin/env python3
"""
BSX Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: BSX)  ·  {h["business_line"]}
Generated by retro/build_bsx.py from retro/facts/BSX.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "BSX"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); medical device signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's adjusted close x{fx:g})
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest_view.get(k) for k in latest_keys})}
PREV_US         = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no pre-tax margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} {sw} {h['prev_fy_sales_growth']:+.1f}% (U.S. net sales {pv(h['prev_fy_us_pct'])}, international {pv(h['prev_fy_intl_pct'])}), {lead_name} {lead:.0f}% of {gw_basis}; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and cash equivalents ${h['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    if len(eps_hist) == 1:          # (BSX 2014-2017) one EPS year in the history: the bounds-rule copy of the engine
        engine = one_year_engine(engine)
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/BSX)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    with open(ENGINE.replace("bsx_engine", "bsx2_engine"), encoding="utf-8") as fh:
        assert fh.read() == one_year_engine(engine), "templates/bsx2_engine.py.tmpl must equal one_year_engine(bsx_engine.py.tmpl)"
    raw, spx = load_series("BSX"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
