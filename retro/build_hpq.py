#!/usr/bin/env python3
"""
Build HPQ retrospective models from the dated fact sheet (retro/facts/HPQ.json).

The HPQ sibling of build_csco.py and build_intc.py: the same frozen rules (retro method r2), the same weekly dates and the same market
statistics, with the INTC and CSCO hardware signals and Hewlett-Packard's own rule-T thresholds (retro/templates/hpq_engine.py.tmpl).
For each as-of date the builder
  1. selects only the history vintage, prints, guides and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's close times the factors it books after
     AS_OF (the existing rule: retro_tool.split_factor),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Hewlett-Packard's fiscal year ends on October 31. The method r2 inputs map as follows (retro/README.md, "HPQ"; decided before any HPQ
model was built or scored):
  - EPS: GAAP diluted EPS, each year from the latest filing that reports it. FY2002 is a loss with no figure excluding only one-offs,
    so the history and the P/E window start with FY2003 (the PFE 2003, MU FY2003 and CSCO FY2001 rule);
  - current-FY EPS: the midpoint of the latest GAAP EPS range for the fiscal year (each release and three 8-Ks give one). A release that
    points to the mid-point of an earlier range is a point; one that gives no fiscal-year range leaves the last one standing;
  - forward revenue growth: the next quarter's revenue as each release guides it, against the year-ago quarter: a dollar range, a stated
    change, or a change on the quarter before. A preliminary revenue figure for the quarter just ended is a guide of its own (the INTC
    rule). Where the same filing states the currency effect or the growth without currency, that growth is used (method r2 takes the guide
    in local currency: the AMZN, WMT and DE rule);
  - guided margin step: none (no filing guides an operating margin); the margin signal uses the latest quarter's change;
  - fiscal-year revenue (the segment bridge only): the latest fiscal-year revenue guide;
  - the dividend: $0.08 a quarter, from each 10-K.
A preliminary-results 8-K is no print: it carries no margins or inventory, and the fiscal year it guides becomes current with the Q4
print (the SYK rule). The kind is DURABLE: no Hewlett-Packard 10-K read calls its own business cyclical. OFFSHORE, the one live theme,
covers the services business and each 10-K names offshore competitors: watch list, a factor pair that nets to zero (the ACN and IBM
encoding). The builder refuses events, a split inside the range and a change of name until each is encoded.

Added for 2010-2013 (retro/README.md, "HPQ 2010-2013"; decided before any model of the range was built; no earlier model changes):
  - a fiscal-year EPS guide given as a bound ('at least') is no field, so the last numeric range stands; a guided loss has no P/E and is
    read as no numeric guide, so the last full year's EPS stands;
  - a fiscal year out of the EPS history ('eps_excluded'): the last full year in the history stands where no guide does, and the year's own
    days leave the P/E window (its revenue and shares stay);
  - from November 2011 no release guides revenue: the latest quarter's growth stands in, for BASE and for the segment bridge;
  - a revision of a print ('print_revisions') moves the print's fields from its own date; the weekly dates do not follow it;
  - dividends: the quarterly rate from the first filing that states it;
  - CLOUD, live from 2012-10-30, is in scope (servers and storage) and company-acknowledged: watch list, no factor (the IBM encoding);
  - an 8-K that recasts the segments is a history vintage from its own day.

Added for 2014-2017 (retro/README.md, "HPQ 2014-2017"; decided before any model of the range was built; no earlier model changes):
  - the distribution of Hewlett Packard Enterprise (one share for each share, 2015-11-01) is a 'distributions' record: Yahoo's 2202:1000 of
    2015-11-02 is no split, so it is undone for the days before that day and every price stays as traded (the SO, HON, ABT and COP rule); the
    drop stays in the series and no per-share fact is restated;
  - the history keeps the enterprise businesses until a filing restates it: the 8-K of 2016-04-27 (a vintage) gives FY2011-FY2015 from continuing
    operations; FY2010 and earlier stay with them, a seam as published. FY2012 returns to the history there, at a profit;
  - 'company_names' and the business line change with the 8-K that reports the completion; 'separation_updates' are quoted until the recast;
  - OFFSHORE and CLOUD are scoped to services, servers and storage: once those are distributed no live theme covers the company, and
    ECOMMERCE, STREAMING and ENERGY_TRANSITION are out of scope from the day each goes live;
  - inventory growth is n/r and scores BASE (the OKE, WMB and COP rule) where no release prints the year-ago balance on the same basis.

Added for 2018-2021 (retro/README.md, "HPQ 2018-2021"; decided before any model of the range was built; no earlier model changes):
  - a release that says it gives no outlook for a year already guided withdraws the earlier ranges of that year ('withdrawn'; the LOW and MAR
    rule): the last full year's EPS stands until the next range in numbers;
  - EV and CRYPTO are out of scope from the day each goes live: they cover vehicles and payments.

Added for 2022-2026 (retro/README.md, "HPQ 2022-2026"; decided before any model of the range was built; no earlier model changes):
  - the 10-K/A of September 2023, which revises fiscal 2020-2022, is a history vintage from its own day;
  - a release that guides a year on non-GAAP EPS only ('nongaap_only') is shown and is no field: the last full year's EPS stands (the ETR rule);
  - GENAI and GLP1 are out of scope from the day each goes live: software, services and content; food and health. What the company's own 10-K
    says of AI is quoted with that reading, whichever way it points.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. A release after the close is dated the next trading day; a print so dated on a Friday, the week's last
trading day, meets that day's close (public before the open; the AVGO rule). Releases of 2011-05-17 and 2012-11-20 came before the open.

Usage
  python3 retro/build_hpq.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_hpq.py 2008-02-21
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/HPQ/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "HPQ.json")
ENGINE = os.path.join(HERE, "templates", "hpq_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "HPQ")
# Yahoo's split factors up to the range, all before the P/E window and every per-share figure read; another one needs its encoding
YAHOO_SPLITS = {"1995-04-17", "1996-07-16", "2000-10-30"}
# the engine's lines that print the inventory signal, reworded where it is n/r (no rule or number changes)
INV_NR = [('float(LATEST["inventory_gap_pp"])', "None"), ("inventories {L['inventory_pct']:+.1f}%;", "inventories n/r;"),
          ("({L['inventory_gap_pp']:+.1f}pp against revenue)", "(growth n/r)"), ("{_now(bv - cv, u):>6}", "{_now(None if cv is None else bv - cv, u):>6}"),
          ('f"BASE floor (vs {s[6]:+.0f} now)"', 'f"BASE floor (vs {_now(s[6], s[1])} now)"'),
          ("{sval-sig[6]:>+9.1f}", "{_now(None if sig[6] is None else sval - sig[6], ''):>9}")]
# themes that go live in the range and never cover the company: the registry's scope in a few words (each reading is in the README)
OUT_OF_SCOPE = {"ECOMMERCE": "physical retail", "STREAMING": "television networks", "ENERGY_TRANSITION": "oil, gas and coal",
                "EV": "combustion-engine vehicles and fuel retail", "CRYPTO": "payments networks and banks",
                "GENAI": "software seats, services hours and content that generative AI replaces", "GLP1": "food, drink and medical devices"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-25, -7, 10, 29), "gross_margin": (-450, -230, -20, 90), "opex_gap": (20, 8, -4, -10),
                     "inventory_gap": (22, 7, -7, -24), "op_margin": (-320, -130, 60, 580)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "quote", "kind", "prior_label", "prior_sales_m", "prior_source", "level_m",
              "reported_pct", "yoy_pct", "seq_pct", "seq_base_m", "seq_label", "fx_points", "fx_quote", "lc_stated_pct", "lc_quote", "display"}
FY_GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_quote", "eps_range", "revenue_m", "revenue_pct", "revenue_quote", "scope", "refers_to",
                 "eps_bound", "eps_loss_range", "withdrawn", "nongaap_only", "reason"}
WEAR = "Hewlett-Packard's\n# history starts with FY2003, after the FY2002 loss, and is long enough for every line, so each is r2's."   # the engine's comment


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: it ends on October 31."""
    return int(day[:4]) + (1 if day[5:7] in ("11", "12") else 0)


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "revenue":
        return round(pct(*r["revenue_m"]) + 0.0, 2)
    a0, a1 = r["revenue_m"]
    if k in ("gross_margin", "op_margin"):
        g0, g1 = r["gross_margin_m" if k == "gross_margin" else "op_income_m"]
        return round((g1 / a1 - g0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1) = r["rd_m"], r["sga_m"]
        return round(pct(d0 + s0, d1 + s1) - pct(a0, a1) + 0.0, 2)
    return round(pct(*r["inventory_m"]) - pct(a0, a1) + 0.0, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent or points and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's margins, growth and gaps from its raw published figures ($ millions; they must match the fact sheet)."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    gm, gm0 = r["gross_profit_m"] / r["sales_m"] * 100, r["gross_profit_prior_m"] / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    ox, ox0 = r["rd_m"] + r["sga_m"], r["rd_prior_m"] + r["sga_prior_m"]
    sg = pct(r["sales_prior_m"], r["sales_m"])
    ig = pct(r["inventory_prior_m"], r["inventory_m"]) if r["inventory_prior_m"] is not None else None
    want = dict(sales_pct=r1(sg), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])), gross_margin=round(gm + 0.0, 2),
                gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100),
                opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - sg), inventory_pct=None if ig is None else r1(ig),
                inventory_gap_pp=None if ig is None else r1(ig - sg))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    b = p.get("prev_restated")
    if b:
        assert b["sales_pct"] == r1(pct(b["sales_prior_m"], b["sales_m"])) and b["sales_m"] == r["sales_prev_q_m"], p["quarter"]


def check_guide(g):
    """A next-quarter revenue guide: its growth on the year-ago quarter, re-derived, and the currency step the same filing states."""
    assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    r1 = lambda x: round(x + 0.0, 1)
    if g["kind"] == "sequential":
        assert g["level_m"] == [r1(g["seq_base_m"] * (1 + t / 100)) for t in g["seq_pct"]], g["doc"]
    if g["kind"] != "stated":
        assert g["reported_pct"] == [r1((x / g["prior_sales_m"] - 1) * 100) for x in g["level_m"]], (g["doc"], "yoy")
    assert g["kind"] in ("level", "preliminary", "stated", "sequential") and g["reported_pct"][0] <= g["reported_pct"][1], g["doc"]
    want = ([r1(t + sum(g["fx_points"]) / len(g["fx_points"])) for t in g["reported_pct"]] if "fx_points" in g else
            [float(g["lc_stated_pct"])] * 2 if "lc_stated_pct" in g else g["reported_pct"])
    assert g["yoy_pct"] == want, (g["doc"], "growth without currency")


def check_fy_guide(g):
    assert set(g) <= FY_GUIDE_KEYS, (g["doc"], "a fiscal-year guide field with no encoding yet; decide one first")
    k = [k for k in ("eps_range", "eps_bound", "eps_loss_range", "withdrawn", "nongaap_only") if k in g]
    assert len(k) == 1, (g["doc"], "one form of EPS guide")
    if k[0] in ("eps_range", "eps_loss_range"):
        assert 0 < g[k[0]][0] <= g[k[0]][1], g["doc"]


def revised(p, revisions):
    """A print with the fields its revisions public on AS_OF move."""
    for v in revisions:
        assert set(v) <= {"published", "source", "quarter", "eps_q", "eps_note", "note", "rows"}, (v["source"], "a revised field needs its encoding")
        if v["quarter"] == p["quarter"]:
            assert v["published"] > p["published"] and not p.get("note"), v["source"]
            p = {**p, **{k: v[k] for k in ("eps_q", "eps_note", "note") if k in v},
                 "extra_sources": p.get("extra_sources", []) + [v["source"]]}
    return p


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _usd(x):
    """A per-share amount to the cent, or to the tenth of a cent for a midpoint."""
    return f"${x:.2f}" if abs(x * 100 - round(x * 100)) < 1e-6 else f"${x:.3f}"


def _usd_b(x):
    return f"${x:.3f}B" if x >= 0 else f"$({-x:.3f})B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart("HPQ")
    fx = retro_tool.split_factor(chart, as_of)         # Yahoo's close times the factors it books after AS_OF: the price as traded
    public = lambda key: [x for x in facts.get(key, []) if x["published"] <= as_of]
    dists = [x for x in public("distributions") if x["effective"] <= as_of]      # a distribution Yahoo books as a split: undone for the days before it
    undo = lambda d: math.prod(x["yahoo_factor"][0] / x["yahoo_factor"][1] for x in dists if d < x["effective"])
    px = {d: tuple(v * fx * undo(d) for v in hlc) for d, hlc in raw.items()}
    booked = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
              for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d for d in booked if d <= as_of} == YAHOO_SPLITS | {x["effective"] for x in dists}, (as_of, "a Yahoo factor with no encoding yet; decide one first")
    for key in ("splits", "listings"):
        if public(key):
            sys.exit(f"{as_of}: the HPQ builder has no encoding for '{key}' yet; decide one first")
    events = public("events")
    if events:
        sys.exit(f"{as_of}: the HPQ builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    guides, fy_guides, all_prints = public("guides"), public("fy_guides"), [revised(p, public("print_revisions")) for p in public("prints")]
    for g in guides:
        check_guide(g)
    for g in fy_guides:
        check_fy_guide(g)
    for p in all_prints:
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = public("history_vintages")
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = {**vintages[-1], "extended": ""}               # latest annual history public on AS_OF
    tenk = h["tenk"]                                   # the 10-K its quotations come from (a Q4 print moves fy_label on, not this)
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in all_prints if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:            # reported, but out of the EPS history
                h.update(eps_excluded={**h["eps_excluded"], y: a["excluded_note"]})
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
    # method r2's ten fiscal years to the latest one: a year older than that stays out
    keep = lambda d: {int(k): v for k, v in d.items() if int(k) > max(reported(h)) - 10}
    eps_hist, rev, shares = keep(h["eps_normalized"]), keep(h["revenue_usd_b"]), keep(h["diluted_shares_m"])
    latest = prints[-1]
    i = all_prints.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    before = all_prints[i - 1]                         # the quarter before, as the latest release restates it if it does
    b = latest.get("prev_restated")
    assert not b or b["quarter"] == before["quarter"], as_of
    prev = (b["sales_pct"] if b else before["sales_pct"], before["quarter"] + (f", {latest['prev_basis_note']}" if "prev_basis_note" in latest else ""))
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)                            # the last full year in the history: cur_fy - 1 unless that year is out of it
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    left_out = range(last_fy + 1, cur_fy)
    assert all(y in excluded for y in left_out), (as_of, "a latest year out of the history without its reason")
    last_rev_fy = max(rev)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── current-FY EPS: the midpoint of the latest GAAP EPS range for the fiscal year (the last numeric range stands) ──
    fy_all = [g for g in fy_guides if g["fy"] == cur_fy and "nongaap_only" not in g]
    ng_only = [g for g in fy_guides if g["fy"] == cur_fy and "nongaap_only" in g]     # (2022-2026) a non-GAAP range alone: shown, no field
    gone_at = max((i for i, g in enumerate(fy_all) if "withdrawn" in g), default=None)
    pulled = fy_all[gone_at] if gone_at is not None else None      # a withdrawal voids the ranges before it (the LOW and MAR rule)
    fy_all = fy_all[gone_at + 1:] if pulled else fy_all
    fyg = [g for g in fy_all if "eps_range" in g]      # a bound is no field: the last numeric range stands
    lastg = fy_all[-1] if fy_all else None
    guided_loss = lastg is not None and "eps_loss_range" in lastg
    if fyg and not guided_loss:
        fg = fyg[-1]
        lo, hi = fg["eps_range"]
        eps_now = (lo + hi) / 2
        eps_label = (f"{fy_e}: {_usd(eps_now)}, the mid-point of the {fg['refers_to']}'s GAAP EPS range, to which the {fg['doc']} points"
                     if "refers_to" in fg else f"{fy_e}: GAAP EPS guide {_usd(lo)}-{_usd(hi)}, the midpoint ({fg['doc']})")
        if lo == hi and "refers_to" not in fg:
            eps_label = f"{fy_e}: GAAP EPS guide of about {_usd(lo)} ({fg['doc']})"
        if "eps_bound" in lastg:
            eps_label += f"; the {lastg['doc']}'s 'at least {_usd(lastg['eps_bound'])}' is a bound, no field"
        frs = [g for g in fy_all if "revenue_m" in g or "revenue_pct" in g]
        fr = frs[-1] if frs else None
    if fyg and not guided_loss and fr is None:         # an EPS guide and no revenue guide (from the Q4 FY11 release on)
        fy_rev_b = fy_rev_label = None
        fy_text = f"{fy_now} ({fg['doc']}): '{fg['eps_quote']}'"
        if cur_fy > 2021 and lastg["published"] < latest["published"]:
            fy_text += f"; the {latest['quarter']} release gives no fiscal-year range, so this one stands"
        assert "eps_range" in lastg, as_of
    elif fyg and not guided_loss:
        last_rev = rev[last_rev_fy]
        fy_rev_b = sum(fr["revenue_m"]) / 2 / 1000 if "revenue_m" in fr else last_rev * (1 + sum(fr["revenue_pct"]) / 2 / 100)
        what = (f"${fr['revenue_m'][0] / 1000:.1f}B-${fr['revenue_m'][1] / 1000:.1f}B" if "revenue_m" in fr and fr["revenue_m"][0] != fr["revenue_m"][1]
                else f"${fr['revenue_m'][0] / 1000:.1f}B" if "revenue_m" in fr else _range(fr["revenue_pct"]))
        fy_rev_label = f"the {fy_now} revenue guide, {what} ({fr['doc']})"
        fy_text = (f"{fy_now} ({lastg['doc']}): '{lastg['eps_quote']}'"
                   + ("" if lastg["eps_quote"] == lastg["revenue_quote"] else f"; '{lastg['revenue_quote']}'")
                   + (f"; '{lastg['scope']}'" if "scope" in lastg else ""))
        if "eps_bound" in lastg:
            fy_text += f"; a one-sided bound, so the {fg['doc']}'s '{fg['eps_quote']}' stands"
        if lastg["published"] < latest["published"]:
            fy_text += f"; the {latest['quarter']} release gives no fiscal-year range, so this one stands"
    else:                                              # no numeric guide: the last full year's EPS stands (the rollover rule)
        fg, eps_now = None, eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s {_usd(eps_now)} stands"
        fy_rev_b = fy_rev_label = None
        fy_text = f"no {fy_now} guide in numbers"
        if pulled and not fy_all:                      # the outlook withdrawn, and no later one
            eps_label = (f"{fy_e}: the {pulled['doc']} gives no outlook for the year and so withdraws the earlier range; FY{last_fy % 100:02d}'s {_usd(eps_now)} stands")
            fy_text = f"{fy_now} ({pulled['doc']}): '{pulled['eps_quote']}'"
        elif ng_only and not fy_all:                     # only a non-GAAP range
            eps_label = f"{fy_e}: the {ng_only[-1]['doc']} guides non-GAAP EPS only, so FY{last_fy % 100:02d}'s {_usd(eps_now)} stands"
            fy_text = f"{fy_now} ({ng_only[-1]['doc']}): '{ng_only[-1]['eps_quote']}' '{ng_only[-1]['reason']}'; no GAAP range, so no field"
        if guided_loss:                                # a guided loss has no P/E: no numeric guide (the LLY and CRM rule)
            fr = None
            a_, b_ = lastg["eps_loss_range"]
            eps_label = (f"{fy_e}: the {lastg['doc']} guides a GAAP loss of {_usd(a_)}-{_usd(b_)} a share, which has no P/E, so FY{last_fy % 100:02d}'s "
                         f"{_usd(eps_now)} stands")
            fy_text = f"{fy_now} ({lastg['doc']}): '{lastg['eps_quote']}'"
    eps_label += "".join(f" (FY{y % 100:02d} is out of the EPS history)" for y in left_out)
    # (2014-2017) the separation: what is in the price, the guide and the history on this date
    sepu = public("separation_updates")
    apart = bool(dists)                                # the shares trade without the enterprise businesses
    recast = h.get("basis") == "continuing operations"
    if apart:
        assert sepu and sepu[-1]["stage"] == "completed" and public("company_names"), (as_of, "a distribution without its completion or the new name")
        if cur_fy < 2016:
            eps_label += "; that guide still holds the enterprise businesses distributed on 2015-11-01, which the price no longer does"

    # ── forward revenue growth: the latest numeric guide for the quarter after the latest print, against the year-ago quarter ──
    live = [g for g in guides if g["quarter"] == next_q]
    if live:
        g = live[-1]
        fwd = list(g["yoy_pct"])
        lv = g.get("level_m")
        lvl = "" if not lv else f"${lv[0]:,.0f}M" if lv[0] == lv[1] else f"${lv[0]:,.0f}M-${lv[1]:,.0f}M"
        prelim = g["kind"] == "preliminary"
        noun = "preliminary revenue" if prelim else "revenue guide"
        how = {"level": f"{lvl} against {g['prior_label']}'s ${g['prior_sales_m']:,.0f}M: {_range(g['reported_pct'])} YoY",
               "preliminary": f"{lvl} against {g['prior_label']}'s ${g['prior_sales_m']:,.0f}M: {_range(g['reported_pct'])} YoY",
               "stated": f"{_range(g['reported_pct'])} YoY as stated",
               "sequential": (f"on {g.get('seq_label')}'s ${g.get('seq_base_m', 0):,.0f}M that is {lvl}, against {g['prior_label']}'s "
                              f"${g['prior_sales_m']:,.0f}M: {_range(g['reported_pct'])} YoY")}[g["kind"]]
        if "fx_points" in g:
            how += (f"; without the currency effect the same filing states ('{g['fx_quote']}'): {_range(fwd)}, method r2's local-currency guide")
        elif "lc_stated_pct" in g:
            how += f"; without currency as the same filing states it ('{g['lc_quote']}'): {_range(fwd)}"
        fwd_label = f"{next_q} {noun} ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} {'preliminary' if prelim else 'guide'} YoY", next_q
        shown = {g.get("display"), g.get("fx_quote")}      # a sentence on both guides is quoted once
        if fyg and fg.get("scope") and fg["scope"] in shown:
            fy_text = fy_text.replace(f"; '{fg['scope']}'", "")
        guide_text = f"{next_q} {noun} ({g['doc']}): '{g['quote']}'; {how}" + (f"; '{g['display']}'" if "display" in g else "") + f"; {fy_text}"
        fwd_note = "the next quarter's revenue guide as growth on the year-ago quarter, without currency where the filing states its effect"
        cat3 = f"(3) {next_q} {noun}: {_range(fwd)} YoY; {eps_label}"
        guide_ids = [g["source"], g["prior_source"]]
    else:                                              # the latest quarter's growth stands in (the UNP rule)
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide)"
        fwd_short, fwd_period = f"{latest['quarter']} revenue YoY", latest["quarter"]
        guide_text = f"{next_q}: no revenue guide in numbers, so the latest quarter's revenue growth stands in (the UNP rule); {fy_text}"
        fwd_note = "no next-quarter guide: the latest quarter's revenue growth (the UNP rule)"
        cat3 = f"(3) {next_q} revenue: no guide in numbers; {eps_label}"
        guide_ids = []
    if fg:
        guide_ids += [fg["source"], lastg["source"]] + ([fr["source"]] if fr else []) + [x["source"] for x in fyg if x["doc"] == fg.get("refers_to")]
    elif guided_loss:
        guide_ids += [lastg["source"]]
    elif pulled and not fy_all:
        guide_ids += [pulled["source"]]
    elif ng_only and not fy_all:
        guide_ids += [ng_only[-1]["source"]]
    if fy_rev_b is None:
        fy_rev_b, fy_rev_label = rev[last_rev_fy] * (1 + sum(fwd) / 2 / 100), f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"

    # ── notes: 8-Ks since the latest release (display only) ──
    notes = [n for n in public("notes") if n["published"] > latest["published"]]
    dividend, dividend_note, dividend_doc = h["dividend_annual"], h["dividend_note"], f"{tenk} 10-K"
    dv = public("dividends")
    if dv:                                             # the quarterly rate from the first filing that states it (the INTC rule)
        dividend, dividend_note, dividend_doc = round(4 * dv[-1]["quarterly"], 4), dv[-1]["note"], dv[-1]["doc"]
        guide_ids += [dv[-1]["source"]]
    cents = lambda x: f"{x:.2f}" if abs(x * 100 - round(x * 100)) < 1e-6 else f"{x:.4f}".rstrip("0")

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
    fy = lambda d: min(fiscal_year(d), cur_fy)         # a day past the last guided year keeps that year's EPS
    # the window: up to ten years, from the start of the history (the loss year and the years before it are out)
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    assert window[0] > max(YAHOO_SPLITS), (as_of, "a split inside the P/E window needs its encoding")
    gone = sorted({fy(d) for d in window} & set(excluded))        # a year out of the history takes its own days out of the window
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
    window_label += "".join(f" ex-FY{y % 100:02d}" for y in gone)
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

    # ── era-dependent text, from facts only: OFFSHORE is the one live theme, and its scope covers the services business ──
    live_themes = sorted(k for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    never = [k for k in OUT_OF_SCOPE if k in live_themes]          # live, and out of scope throughout
    live_themes = [k for k in live_themes if k not in never]
    assert live_themes in (["OFFSHORE"], ["CLOUD", "OFFSHORE"]), (as_of, "a live theme needs its scope reading for Hewlett-Packard first", live_themes)
    off = h.get("offshore") if not apart else {"named": False, "rivals": "", "own": ""}
    who = "offshore and India-based companies" if off["named"] else "offshore companies"
    watch = [{"theme": "OFFSHORE", "status": "live, company-acknowledged; no market read",
              "reason": (f"Live: the {tenk} 10-K names {who} among the services competitors: '{off['rivals']}'. Among its own advantages it "
                         f"names '{off['own']}'. Re-file as DISRUPTION_EXPOSED (OFFSHORE) only if dated evidence shows the market pricing "
                         "offshore substitution for Hewlett-Packard specifically.")}]
    factors = [("Own services delivery with skilled global resources", 0.2, 0.1), (f"Services competition from {who}", -0.2, 0.1)]
    sig_name, trigger = "Offshore: net effect on services", "Offshore companies take services share faster than HP's own delivery"
    theme_summary = "offshore competition is live and company-acknowledged; no dated evidence ties the multiple to it"
    stage = "company-acknowledged"
    why = h["why"]
    never_text = ", ".join(f"{k} ({OUT_OF_SCOPE[k]})" for k in never)
    if apart:                                          # the services, servers and storage left with the distribution: no live theme covers what stays
        old = "of the themes in taxonomy_eras.json only OFFSHORE is live on this date, and its scope covers the services business (watch list)"
        assert why.count(old) == 1, as_of
        why = why.replace(old, "of the themes in taxonomy_eras.json that are live on this date none covers the business that stays after the separation, personal systems and "
                               "printing: OFFSHORE (IT services) and CLOUD (on-premise hardware, storage, databases and data-center outsourcing) covered businesses "
                               f"distributed to the shareholders on 2015-11-01{'; ' + never_text + ' never covered the company' if never else ''}")
        if "GENAI" in never and "genai" in h:          # (2022-2026) the reading on the company's own words
            why += f"; on GENAI {h['genai']}"
        watch, factors, stage = [], [], "no theme in scope"
        sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers personal computers and printers"
        theme_summary = "no theme in the registry covers personal computers and printers on this date; none has dated evidence"
    elif "CLOUD" in live_themes:                         # (2010-2013) in scope and company-acknowledged (the IBM encoding): watch list, no factor
        cl, th = h["cloud"], retro_tool.load_taxonomy()["themes"]["CLOUD"]
        watch.append({"theme": "CLOUD", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live from {th['live_from']} and scoped to '{th['scope']}', which covers Hewlett-Packard's servers, storage and "
                                 f"outsourcing. Its own {cl['doc']} says '{cl['risk']}' At the same time it sells into the cloud itself: "
                                 f"'{cl['offering']}'. Re-file as DISRUPTION_EXPOSED (CLOUD) only if dated evidence shows the market pricing cloud "
                                 "substitution for Hewlett-Packard specifically.")})
        old = "only OFFSHORE is live on this date, and its scope covers the services business (watch list)"
        assert why.count(old) == 1, as_of
        why = why.replace(old, "OFFSHORE and CLOUD are live on this date, and their scopes cover the services business and the servers and storage (watch list)")
        theme_summary = ("offshore competition and cloud are live and company-acknowledged; no dated evidence ties the multiple to either")
        if never:
            why += f"; also live, their scopes outside the company's businesses: {never_text}"
    demand = "Weaker PC and printing demand" if apart else "Weaker IT and PC spending"
    key_tail = (("Weaker IT and PC spending shows up in the next quarter's revenue guide and in\n" if live else
                 "Weaker IT and PC spending shows up in the next quarter's revenue and in\n") +
                "  inventory first; the bear needs it in gross margin as well.").replace("Weaker IT and PC spending", demand)
    if latest["inventory_gap_pp"] is None:             # n/r: the signal scores BASE; only the engine's wording changes
        cat4 = (f"(4) Inventory — ${latest['inventory_b']:.3f}B in {latest['quarter']}, its growth not reported on the same basis: price cuts and write-downs "
                "follow if orders slow")
        for a_, b_ in INV_NR:
            assert engine.count(a_) == 1, a_
            engine = engine.replace(a_, b_)
    else:
        cat4 = (f"(4) Inventory — {latest['inventory_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} "
                f"({latest['inventory_gap_pp']:+.1f}pp): price cuts and write-downs follow if orders slow")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # only a print public before the open can meet AS_OF's close: one released after the previous day's close, in a week with no later day
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    if any(g[2] is None for g in h["groups"]):         # (2022-2026) a segment without revenue in the prior-year column: no growth, and not a new one
        a_ = "new in {GROUPS_BASIS.split()[0]}, no prior-year revenue"
        assert engine.count(a_) == 1
        engine = engine.replace(a_, "no revenue in the prior-year column of {GROUPS_BASIS.split()[0]}")
    names = public("company_names")                    # the name in force, whichever name the vintage's own document carries
    company = names[-1]["name"] if names else h["company"]
    business_line = sepu[-1]["business_line"] if apart else h["business_line"]
    sep_text = sepu[-1]["text"] if sepu and not recast else ""
    if apart and not recast:
        sep_text += ("; the annual history" + ("" if latest.get("basis") == "continuing operations" else " and the latest print") + " still hold"
                     + ("s" if latest.get("basis") == "continuing operations" else "") + " the distributed businesses")
    groups_basis = h["groups_basis"] + (", the segments distributed on 2015-11-01 included" if apart and not recast else "")
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])] + [before["source"]] + guide_ids
           + [n["source"] for n in notes] + ([sepu[-1]["source"]] if sep_text else []) + [x["source"] for x in dists] + [x["source"] for x in names])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, HPQ and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/HPQ/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"
                                + (f"; days before {dists[-1]['effective']} hold Hewlett Packard Enterprise in the price"
                                   if dists and window[0] < dists[-1]["effective"] else "")})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "sales_cc_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior")
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h["eps_first_excluded"].items()))
    if min(eps_hist) > 2003:                           # (2010-2013) FY2003 has left the ten years, and the FY2002 loss with it
        first_excl = ""
        assert engine.count(WEAR) == 1
        engine = engine.replace(WEAR, f"Hewlett-Packard's\n# history starts with FY{min(eps_hist)}, ten fiscal years to the latest one"
                                + "".join(f" (FY{y} left out)" for y in sorted(excluded)) + ", and is long enough for every line, so each is r2's.")
    elif window[0] > "2002-11-01":
        tail = "so the history and the P/E window start with FY2003, on 2002-11-01"
        assert first_excl.endswith(tail), as_of
        first_excl = first_excl[:-len(tail)] + "so the history starts with FY2003; the ten-year P/E window starts later"
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['inventory_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else "")
                + (f"; {sep_text}" if sep_text else "")
                + (f"; since that release: {'; '.join(n['text'] for n in notes)}" if notes else ""))
    cash_return = f"dividend ${cents(dividend / 4)} a quarter ({dividend_doc}); {latest['cash_return_text']}"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
HPQ Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NYSE: HPQ)  ·  {business_line}
Generated by retro/build_hpq.py from retro/facts/HPQ.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "HPQ"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); hardware signals with "
               "Hewlett-Packard's rule-T thresholds")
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
EXCHANGE        = {R(h["exchange"])}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {h["exchange"]} close {as_of}, as traded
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
EPS_EXCLUDED  = {R(dict(sorted(excluded.items())))}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net revenue, USD bn
SHARES_HIST   = {{{", ".join(f"{y}: {v:_.1f}" for y, v in shares.items())}}}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {cents(dividend)}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} and {fy_now} guides ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no filing guides an operating margin, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_op_margin"]}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(groups_basis)}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"{latest.get('cash_label', 'Cash and short-term investments')} ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {_usd_b(h['fcf_b'])} ({h['fcf_note']}), dividend ${cents(dividend)} a year")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/HPQ)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("HPQ"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<45}  latest print {q:<8}  themes: {stage}")


if __name__ == "__main__":
    main()
