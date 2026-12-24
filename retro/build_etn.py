#!/usr/bin/env python3
"""
Build ETN retrospective models from the dated fact sheet (retro/facts/ETN.json).

The ETN sibling of build_emr.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with Eaton's own signals
(retro/templates/etn_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, recasts, prints, guides, notes and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the share basis of AS_OF: Yahoo's factors after AS_OF are undone
     (the NOV, AZN, LMT and NFLX rule), and so is the factor of a distribution before it (the HON and DHR 'distributions' rule: the days before
     2001-01-02 carry the Axcelis shares, as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any ETN model was built; retro/README.md, "ETN"):
  - the fiscal year is the calendar year; days after it keep the last guided year's EPS until the Q4 release (the rollover rule),
  - EPS: GAAP diluted EPS from continuing operations, the ten-year summary of the latest 10-K. The company's 'operating earnings per share' leaves
    out charges to integrate acquired businesses, which recur in every year (the ABT, PFE, BMY and LLY rule): display only,
  - a Q4 release's full year extends the history until its 10-K, and its year-ago year on a new basis ('recasts') replaces the vintage's,
  - current-year EPS: the midpoint of the latest range of net income per share for the year, as published (discontinued operations in, where the
    company includes them); a range given only as operating earnings is taken less the integration charges the same release states,
  - BASE growth: the company's outlook for its end markets. For the next quarter where the latest filing gives one in numbers (method r2's first
    input), else for the year, plus the dollars by which the company expects to outgrow them, on the last year's sales. That is organic growth,
    without currency and deals (the MMM organic local-currency rule); no outlook: the latest quarter's organic growth,
  - each guide field comes from the latest filing that states it (the WMT rule). Reported sales guides size the segment bridge only,
  - no filing guides a consolidated margin in numbers, so there is no guided margin step.
From 2010 (ETN 2010-2013, the same rules):
  - the 2-for-1 split effective 2011-03-01: a per-share fact is put on AS_OF's share basis; the FY2010 10-K, already on the new one, is doubled before it,
  - growth over a year-ago loss is measured on the loss's absolute value (the CAT rule; Q1 2010 only),
  - a sales outlook with the acquisitions stated beside it, and no end-market outlook: BASE is what is left without them (the Q4 2012 release),
  - a guide of operating earnings with its charges in dollars is taken less those charges after tax per share (2013; the arithmetic is in the guide),
  - from its filing the name is Eaton Corporation plc; CLOUD, live from 2012-10-30, has a reading in each vintage.
From 2014 (ETN 2014-2017, the same rules):
  - the company guides its organic sales growth itself from 2015: BASE is that range. The currency effect it states joins it in the segment bridge only,
  - the summary of a 10-K that prints five years is completed with the years of the last 10-K that reports them (the ACN rule),
  - a quarter's one-off leaves its EPS and pre-tax margin where the release publishes net income per share without that item only (Q3 2017); elsewhere the
    reported figures stand,
  - STREAMING, ENERGY_TRANSITION and ECOMMERCE have a reading in each vintage from FY2013's on.
From 2018 (ETN 2018-2021, the same rules):
  - a guide may withdraw named fields, which voids them in every earlier guide for its year (the LOW, SHW and WMT rule): the last full year's EPS stands
    and BASE takes the latest quarter's organic growth,
  - adjusted EPS leaves out charges that recur, and from 2021 intangible amortization too: a guide of it is taken less the charges the same release states,
    and where the release prints the range of net income per share itself, that range is used. The adjusted range is display only,
  - the effect of businesses bought and sold on net sales, where the release states it, joins the organic and currency outlooks in the segment bridge only,
  - 2017 and 2018 enter at the net income per share their Q4 releases publish without the one-offs and nothing else,
  - several agreed deals can be open at a time (a note's 'deal'); EV and CRYPTO have a reading in each vintage in use when they are live.
From 2022 (ETN 2022-2026, the same rules):
  - each release guides organic sales growth for the next quarter too: BASE is that range (method r2's first input), and the year's range sizes the
    segment bridge only,
  - a fiscal-year segment margin range in the release (from the Q1 2024 one) is method r2's guided margin step against the last full year's segment
    margin, total segment operating profit on net sales (the HON and PH rule), and replaces the operating margin signal's value,
  - a 10-K that prints three years is completed with the years of the last 10-K that reports them; a line sold stays in the year it was sold in,
  - GENAI and GLP1 have a reading in each vintage in use when they are live.
The kind is DURABLE: no 10-K read calls the business cyclical (the MMM and CAT rule). OFFSHORE is scoped to IT services. Any other live theme, any
event or any other factor in Yahoo's series is refused until its encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a print in a print's week.

Usage
  python3 retro/build_etn.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_etn.py --weekly 2010-01-04 2013-12-31      # 209 dates
  python3 retro/build_etn.py --weekly 2014-01-06 2017-12-31      # 208 dates
  python3 retro/build_etn.py --weekly 2018-01-01 2021-12-31      # 209 dates
  python3 retro/build_etn.py --weekly 2022-01-03 2026-12-18      # one run
  python3 retro/build_etn.py 2008-01-23
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ETN/20*/ --no-index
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "ETN.json")
ENGINE = os.path.join(HERE, "templates", "etn_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ETN")
SYMBOL = "ETN"
LAST_SPLIT = "2004-02-24"      # 2-for-1; every per-share figure in the fact sheet comes from a filing made after it. Later ones: the sheet's 'splits'
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"organic": (-24, -10, 5, 12), "eps": (-137, -54, 30, 73), "sales": (-35, -12, 10, 26),
                     "op_margin": (-580, -300, -30, 240), "pt_margin": (-1130, -520, 90, 370)}
RULE_T_UNITS = {"organic": 1, "eps": 1, "sales": 1, "op_margin": 10, "pt_margin": 10}
RAW_KEYS = {k + s for k in ("sales", "cogs", "sga", "rd", "pt", "eps") for s in ("", "_prior")} | {"organic_pct"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "organic_pct", "organic_quote", "markets_pct",
              "op_margin", "op_margin_bp", "pt_margin", "pt_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "segments_note", "items_note", "integration_m", "integration_label",
              "diluted_shares_m", "net_debt_m", "net_debt_date", "outlook", "next_print", "fy_actual", "integration_text"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "sales_growth", "op_margin", "pretax_margin",
            "pretax_margin_note", "tax_rate", "tax_note", "groups", "groups_basis"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "eps_note", "op_eps_guide", "markets", "outgrow_m", "outgrow_base_m", "q_markets", "reported",
              "core_m", "core_base_m", "core_note", "outgrow_note", "extra_sources", "split_sources", "organic", "fx", "fx_note", "op_words", "deals", "deals_note", "withdrawn", "eps_name",
              "q_organic", "seg_margin"}
RECAST_KEYS = {"published", "source", "fy", "note", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "split_sources"}
NOTE_KEYS = {"published", "source", "topic", "text", "quote", "ends", "deal"}
VOIDABLE = {"eps_guide": ("eps_guide", "eps_note", "eps_name", "op_eps_guide", "op_words"), "organic": ("organic",), "fx": ("fx", "fx_note"), "deals": ("deals", "deals_note")}      # what a withdrawal can name
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)      # over a year-ago loss's absolute value (the CAT rule)
grow = lambda n, g: f"{n} {g:+.1f}%" if g is not None else f"{n} new"


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return int(day[:4])


def num_lit(t, as_of):
    """A number's text, with a digit separator where its decimals read as a calendar year after AS_OF's, so that the year scan sees no false one."""
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d+\.(19|20)\d\d", t) and t[-4:] > as_of[:4] else t


def rng(v, unit="%"):
    """A range in words: '5% to 7%', '-6% to -3%', '6%'."""
    lo, hi = v
    return f"{lo:g}{unit}" if lo == hi else f"{lo:g}{unit} to {hi:g}{unit}"


def rule_t(rt):
    """Rule T thresholds from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            x = r.get("x")
            v = (float(r["pct"]) if "pct" in r else round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r
                 else round((x[1] / x[0] - 1) * 100 + 0.0, 2))
            assert v == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        f = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (f(2 * v[0] - med), f(v[0]), f(med), f(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derived(r):
    """A print's growth rates and margins from its raw published figures."""
    m = lambda x, s: x / s * 100
    om, om0 = (m(r["sales" + s] - r["cogs" + s] - r["sga" + s] - r["rd" + s], r["sales" + s]) for s in ("", "_prior"))
    pm, pm0 = (m(r["pt" + s], r["sales" + s]) for s in ("", "_prior"))
    assert r["eps_prior"] != 0
    return {"sales_b": round(r["sales"] / 1000, 4), "sales_pct": pct(r["sales_prior"], r["sales"]), "organic_pct": r["organic_pct"],
            "op_margin": round(om, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1), "pt_margin": round(pm, 2), "pt_margin_bp": round((pm - pm0) * 100 + 0.0, 1),
            "eps_q": r["eps"], "eps_q_prior": r["eps_prior"], "eps_pct": pct(r["eps_prior"], r["eps"])}


def check_print(p):
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["raw"]) == RAW_KEYS, (p["quarter"], sorted(set(p["raw"]) ^ RAW_KEYS), "a raw field with no encoding yet")
    for k, v in derived(p["raw"]).items():
        assert abs(p[k] - v) < (0.051 if k.endswith("_bp") else 1e-9), (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and set(a) - {"segment_margin"} == FYA_KEYS and a["fy"] == p["fy"] and a["eps_normalized"] > 0, (p["quarter"], "fy_actual")


def on_basis(facts, as_of):
    """The sheet with every per-share fact on AS_OF's share basis. A fact's basis is its own date, or the split its 'split_basis' names. A split effective
    by AS_OF divides the figures published before it; figures already on the basis of a split still to come are multiplied back."""
    f = {**facts}
    splits = [s for s in facts["splits"] if s["published"] <= as_of]
    lists = {"history_vintages": (), "recasts": (), "prints": (), "guides": (), "dividends": ()}

    def factor(x):
        b = x.get("split_basis", x["published"])
        up = [s for s in splits if b < s["effective"] <= as_of]
        down = [s for s in splits if as_of < s["effective"] <= b]
        words = [f"÷{s['ratio']} for the {s['ratio']}-for-1 split effective {s['effective']}" for s in up] + \
                [f"×{s['ratio']}: stated after the {s['ratio']}-for-1 split announced but not yet effective" for s in down]
        return math.prod(s["ratio"] for s in up) / math.prod(s["ratio"] for s in down), "; ".join(words), [s["source"] for s in up + down]

    def fy_facts(x, k):
        x = {**x}
        for key, by in (("eps_normalized", 1 / k), ("diluted_shares_m", k)):
            if key in x:
                x[key] = {y: round(v * by, 4) for y, v in x[key].items()} if isinstance(x[key], dict) else round(x[key] * by, 4)
        return x

    for name in lists:
        new = []
        for x in facts[name]:
            k, words, ids = factor(x) if x["published"] <= as_of else (1, "", [])
            if k != 1:
                x = {**x, "split_sources": ids}
                if name in ("history_vintages", "recasts"):
                    x = fy_facts(x, k)
                    note = "normalization" if name == "history_vintages" else "note"
                    x[note] = f"{x[note]}; per share {words}"
                elif name == "prints":
                    x.update({key: round(x[key] / k, 4) for key in ("eps_q", "eps_q_prior")}, diluted_shares_m=round(x["diluted_shares_m"] * k, 4), split_note=f"; per share {words}")
                    if "fy_actual" in x:
                        x["fy_actual"] = fy_facts(x["fy_actual"], k)
                elif name == "guides":
                    x.update({key: [round(v / k, 4) for v in x[key]] for key in ("eps_guide", "op_eps_guide") if key in x})
                    if "eps_note" in x:
                        x["eps_note"] += f", {words}"
                else:
                    x.update(quarterly=round(x["quarterly"] / k, 4), note=f"{x['note']}, {words}")
            new.append(x)
        f[name] = new
    return f


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    # prices on AS_OF's share basis: later factors undone; a distribution before AS_OF is not a split, so its factor is undone for the days before it
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}
    assert LAST_SPLIT <= as_of and {d: r for d, r in factors.items() if LAST_SPLIT < d <= as_of} == {x["effective"]: x["ratio"] for x in facts["splits"] if x["published"] <= as_of and x["effective"] <= as_of}, "a split needs its encoding first"
    fx = retro_tool.split_factor(chart, as_of)
    dists = facts["distributions"]
    for x in dists:
        assert facts["sources"][x["source"]]["published"] <= x["effective"] <= as_of, (x["effective"], "a distribution before its filing or after AS_OF")
        day = min(d for d in raw if d >= x["effective"])
        before = max(d for d in raw if d < x["effective"])
        r = x["yahoo_ratio"][0] / x["yahoo_ratio"][1]
        assert day == x["effective"] and abs(retro_tool.split_factor(chart, before) / retro_tool.split_factor(chart, day) - r) < 1e-9, (x["effective"], "Yahoo's distribution ratio")
    adj = lambda d: fx * math.prod(x["yahoo_ratio"][0] / x["yahoo_ratio"][1] for x in dists if d < x["effective"])
    px = {d: tuple(v * adj(d) for v in raw[d]) for d in raw if d <= as_of}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    assert not [x for x in facts["events"] if x["published"] <= as_of], "an event needs its encoding first"
    facts = on_basis(facts, as_of)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    renamed = [x for x in facts["company_names"] if x["published"] <= as_of][-1:]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]
    assert all(facts["sources"][x]["published"] >= LAST_SPLIT for x in h["sources"]), "a vintage from before the last split needs its figures converted"
    years_in = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(years_in(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # an earlier year on a new basis, from its own date until a later 10-K reports the year
    h = {**h, "extended": ""}
    recast_ids = []
    for x in facts["recasts"]:
        assert set(x) <= RECAST_KEYS, (x["source"], "a recast field with no encoding yet")
        if h["published"] < x["published"] <= as_of:
            y = str(x["fy"])
            assert x["fy"] in years_in(h), (x["source"], y, "recasts a year outside the history")
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                if k in x:
                    h[k] = {**h[k], y: x[k]}
            h["normalization"] += f"; {x['note']}"
            recast_ids.append(x["source"])
    # a Q4 print's full-year actuals extend the history from its release to the next 10-K; the ten fiscal years to the latest one stay
    for p in prints:
        a = p.get("fy_actual")
        assert p["q"] != 4 or a, (p["quarter"], "a Q4 print needs its full-year actuals")
        if a and a["fy"] > max(years_in(h)):       # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                h[k] = {yy: v for yy, v in {**h[k], y: a[k]}.items() if int(yy) > a["fy"] - 10}
            h.update(fy_label=a["fy_label"], prev_fy_sales_growth=a["sales_growth"], prev_fy_op_margin=a["op_margin"], prev_fy_pretax_margin=a["pretax_margin"],
                     prev_fy_pretax_margin_note=a["pretax_margin_note"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     prev_fy_segment_margin=a.get("segment_margin"), groups=a["groups"], groups_basis=a["groups_basis"], normalization=f'{h["normalization"]}; {y} ${money(a["eps_normalized"])}',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["organic_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    last_fy = max(eps_hist)
    assert sorted(eps_hist) == sorted(rev) == sorted(shares) == list(range(last_fy - 9, last_fy + 1)), (as_of, "ten consecutive years")
    cur_fy = last_fy + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} FY{(latest['fy'] + (latest['q'] == 4)) % 100:02d}"

    # ── guides for the current fiscal year, each field from the latest filing that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) <= GUIDE_KEYS and ("outgrow_m" in g) == ("outgrow_base_m" in g), (g["source"], "a guide field with no encoding yet")
    withdrawal = None
    for i_, w in enumerate(guides):                # a withdrawal voids the fields it names in every earlier guide for the year
        if "withdrawn" in w:
            assert set(w["withdrawn"]) <= set(VOIDABLE), (w["source"], "a withdrawn field with no encoding yet")
            gone = {k for x in w["withdrawn"] for k in VOIDABLE[x]}
            guides[:i_] = [{k: v for k, v in g.items() if k not in gone} for g in guides[:i_]]
            withdrawal = w
    assert not any("organic" in g for g in guides) or not any(k in g for g in guides for k in ("markets", "outgrow_m", "q_markets", "core_m", "reported")), "an organic sales outlook beside another one has no encoding yet"
    assert all(("core_m" in g) == ("core_base_m" in g) == ("core_note" in g) and not ("core_m" in g and "markets" in g) for g in guides), "a core sales outlook with no encoding yet"
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, gu, go, gr, gp = (stated(k) for k in ("eps_guide", "markets", "outgrow_m", "reported", "op_eps_guide"))
    gc, gs, gx, gd = stated("core_m"), stated("organic"), stated("fx"), stated("deals")
    gm = stated("seg_margin")                      # a fiscal-year segment margin range: method r2's guided step (the HON and PH rule)
    if gc and gu and guides.index(gu) > guides.index(gc):
        gc = None                                  # an end-market outlook stated since
    gq = next((g for g in reversed(guides) if g.get("q_markets", {}).get("quarter") == next_q), None)
    gqo = next((g for g in reversed(guides) if g.get("q_organic", {}).get("quarter") == next_q), None)      # the next quarter's organic growth
    assert not (gq and gqo) and (not gqo or gs), (as_of, "a next-quarter organic outlook beside no outlook for the year has no encoding yet")
    if ge:
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 4)
        eps_fig = f"${money(lo)}-{money(hi)}"
        eps_label = f"{fy_e}: the {ge['doc']}'s {eps_fig} ({ge['eps_note']}), midpoint ${money(eps_now)}"
    else:
        eps_now, eps_fig = eps_hist[last_fy], None
        eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} from continuing operations stands"
    extra = go["outgrow_m"] / go["outgrow_base_m"] * 100 if go else 0.0
    if gq:
        fwd, fwd_period, fwd_short = gq["q_markets"]["pct"], next_q, f"{next_q[:2]} end-market outlook"
        fwd_label, fwd_note = f"{next_q} end-market outlook", f"the {gq['doc']}'s outlook for its end markets in the next quarter, without currency and deals"
    elif gqo:
        fwd, fwd_period, fwd_short = gqo["q_organic"]["pct"], next_q, f"{next_q[:2]} organic outlook"
        fwd_label = f"{next_q} organic growth outlook"
        fwd_note = f"the {gqo['doc']}'s outlook for its organic sales in the next quarter, without currency and deals"
    elif gc:
        fwd, fwd_period, fwd_short = [round(gc["core_m"] / gc["core_base_m"] * 100, 1)] * 2, fy_now, f"{fy_now} organic outlook"
        fwd_label = f"{fy_now} organic growth outlook"
        fwd_note = f"the {gc['doc']}'s sales outlook without acquisitions: {gc['core_note']}, ${gc['core_m']}M; no currency effect stated"
    elif gs:
        fwd, fwd_period, fwd_short = gs["organic"], fy_now, f"{fy_now} organic outlook"
        fwd_label = f"{fy_now} organic growth outlook"
        fwd_note = f"the {gs['doc']}'s outlook for its organic sales, without currency and deals"
    elif gu:
        fwd, fwd_period, fwd_short = [round(x + extra, 1) for x in gu["markets"]], fy_now, f"{fy_now} organic outlook"
        fwd_label = f"{fy_now} organic growth outlook"
        fwd_note = (f"the {gu['doc']}'s outlook for its end markets, {rng(gu['markets'])}" + (f", {go.get('outgrow_note') or 'plus the $%dM by which it expects to outgrow them' % go['outgrow_m']} ({go['doc']}), "
                    f"{extra:.1f}% of ${go['outgrow_base_m']:,.0f}M" if go else "") + "; without currency and deals")
    else:
        fwd, fwd_period, fwd_short = [latest["organic_pct"]] * 2, latest["quarter"], f"{latest['quarter'][:2]} organic sales"
        fwd_label, fwd_note = f"no {fy_now} outlook in numbers, {latest['quarter']} organic sales growth", "no outlook in numbers: the latest quarter's organic growth as the release states it"
    margin_base = prev_margin = h["prev_fy_op_margin"]
    margin_name = "Operating margin change"
    margin_note = "no margin guide in numbers, so no guided step; the signal uses the latest quarter's change"
    prev_note = f"{h['fy_label']} net sales less cost of products sold, selling and administrative, and research and development expense, on net sales"
    if gm:
        margin_base, prev_margin, margin_name = round(sum(gm["seg_margin"]) / 2, 3), h["prev_fy_segment_margin"], "Guided segment margin step"
        margin_note = f"the {fy_now} segment margin guide ({gm['doc']}), {gm['seg_margin'][0]:g}-{gm['seg_margin'][1]:g}%, midpoint, against {h['fy_label']}'s {prev_margin:.2f}%: method r2's guided step"
        prev_note = f"{h['fy_label']} total segment operating profit on net sales, the measure the company guides"
    bridge = gr["reported"] if gr else gu["markets"] if gu else [round(x + (gx["fx"] if gx else 0) + (gd["deals"] if gd else 0), 1) for x in gs["organic"]] if gs else fwd
    bridge_label = f"{fy_now} net sales outlook {rng(bridge)} ({gr['doc']})" if gr else f"{fwd_label}, applied to the year"
    if gqo:
        bridge_label = f"{fy_now} organic outlook {rng(gs['organic'])} ({gs['doc']})"
    if gs and gx:                                  # the local-currency guide and the currency effect the company states (method r2's segment bridge)
        bridge_label = f"{fy_now} organic outlook {rng(gs['organic'])} ({gs['doc']}) and currency {gx['fx']:+g}% ({gx['doc']})"
    if gs and gd:                                  # and the effect of the businesses bought and sold, where the company states it
        bridge_label = f"{fy_now} organic outlook {rng(gs['organic'])} ({gs['doc']})" + (f", currency {gx['fx']:+g}% ({gx['doc']})" if gx else "") + f" and businesses bought and sold {gd['deals']:+g}% ({gd['doc']})"
    ow = gp.get("op_words", ["operating earnings per share", "before integration charges"]) if gp else None
    eps_name = ge.get("eps_name", "net income per share") if ge else None
    bits = ([f"{eps_name} {eps_fig} ({ge['doc']})"] if ge else [f"EPS guide withdrawn ({withdrawal['doc']}), so none in numbers"] if withdrawal else ["no EPS guide in numbers"]) + \
        ([f"{ow[0]} ${money(gp['op_eps_guide'][0])}-{money(gp['op_eps_guide'][1])} {ow[1]} ({gp['doc']}), shown only"] if gp else []) + \
        ([f"end markets {rng(gu['markets'])} ({gu['doc']})"] if gu else [f"organic sales {rng(gs['organic'])} ({gs['doc']}), {'the segment bridge only' if gqo else 'used for BASE'}"] if gs else ["no organic outlook that still stands"] if withdrawal else ["no end-market outlook"]) + \
        ([f"currency {gx['fx']:+g}% of net sales ({gx['doc']}{', ' + gx['fx_note'] if 'fx_note' in gx else ''}), the segment bridge only"] if gx else []) + \
        ([f"businesses bought and sold {gd['deals']:+g}% of net sales ({gd['doc']}, {gd['deals_note']}), the segment bridge only"] if gd else []) + \
        ([f"net sales without acquisitions {fwd[0]:+g}% ({gc['doc']}), used for BASE"] if gc and not gq else []) + \
        ([f"{next_q} end markets {rng(gq['q_markets']['pct'])} ({gq['doc']}), used for BASE"] if gq else []) + \
        ([f"{next_q} organic sales {rng(gqo['q_organic']['pct'])} ({gqo['doc']}), used for BASE"] if gqo else []) + \
        ([f"segment margin {gm['seg_margin'][0]:g}-{gm['seg_margin'][1]:g}% ({gm['doc']}), a step of {(margin_base - prev_margin) * 100:+.0f}bp on {h['fy_label']}'s {prev_margin:.2f}%"] if gm else []) + \
        ([f"outgrowing them by ${go['outgrow_m']}M ({go['doc']}{', derived' if 'outgrow_note' in go else ''})"] if go else []) + \
        ([f"net sales {rng(gr['reported'])} with deals and currency ({gr['doc']}), the segment bridge only"] if gr else [])
    guide_text = f"{fy_now} guide: " + "; ".join(bits)
    # the sheet's notes, display only: an agreed purchase until its end is public
    notes = [x for x in facts["notes"] if x["published"] <= as_of]
    assert all(set(x) <= NOTE_KEYS and x["topic"] == "deal" for x in notes), "a note with no encoding yet"
    plain, by_deal = [x for x in notes if "deal" not in x], {x["deal"]: x for x in notes if "deal" in x}      # the latest note of each named deal
    shown = [x for x in plain[-1:] if not x.get("ends")] + sorted((x for x in by_deal.values() if not x.get("ends")), key=lambda x: x["published"])
    notes_text = "; ".join(f"{x['text']} ({x['source']}, {x['published']}, display only): '{x['quote'].rstrip('.,')}'" for x in shown)

    d_ = [d for d in facts["dividends"] if d["published"] <= as_of][-1]
    dividend = round(d_["quarterly"] * 4, 4)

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
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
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

    # ── era-dependent text: no disruption theme in scope for a diversified industrial ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Eaton's own filings first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers a diversified industrial on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    activity = f"Segment sales: {latest['segments_note']}; {latest['items_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company_, exchange = renamed[0]["name"] if renamed else h["company"], h["exchange"]
    split_ids = [s for x in [h, latest, ge or {}, gp or {}, d_] for s in x.get("split_sources", [])]
    ids = list(h["sources"]) + recast_ids + [p["source"] for p in prints] + [public[i - 1]["source"]] + [s for g in guides for s in [g["source"], *g.get("extra_sources", [])]] + [d_["source"]] + split_ids + [x["source"] for x in renamed] + [x["source"] for x in shown]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company_} {renamed[0]["shares"] if renamed else "common shares"} ({exchange}: {h['symbol']}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution" + "".join(f" (days before {x['effective']} as traded, with the {x['name']} shares distributed then)" for x in dists if window[0] < x["effective"])})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "sales_b", "sales_pct", "organic_pct", "op_margin", "op_margin_bp", "pt_margin", "pt_margin_bp",
                                     "eps_q", "eps_q_prior", "eps_pct")}
    fy_rev = rev[last_fy] * (1 + sum(bridge) / 2 / 100)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
ETN Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company_} ({exchange}: {h["symbol"]})  ·  {h["business_line"]}
Generated by retro/build_etn.py from retro/facts/ETN.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{h["symbol"]}"   # the listing on AS_OF
COMPANY     = {R(company_)}{f"   # SEC registrant: {renamed[0]['registrant']}; {renamed[0]['source']}, {renamed[0]['published']}" if renamed else ""}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); diversified industrial signals")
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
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
EPS_NORM      = {R(eps_hist)}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # net sales, USD bn
SHARES_HIST   = {R(shares)}   # average diluted shares, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # {"segment" if gm else "operating"} margin, {prev_note}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["fy_label"]} pretax margin, {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {num_lit(str(h["tax_rate"]), as_of)}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {d_["note"]} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {json.dumps(margin_name)}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}{latest.get("split_note", "")}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_ORG        = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {gm is not None}
FY_MARGIN_BASE  = {margin_base}   # {margin_note}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(bridge_label)}
SHARES_DIL_B    = {num_lit(f"{latest['diluted_shares_m'] / 1000:.4f}", as_of)}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, " + ", ".join(grow(n, g) for n, _, g in h["groups"]) + f"; {latest['quarter']} organic sales {latest['organic_pct']:+g}%")}
BALANCE_TEXT    = {R(f"Net debt ${latest['net_debt_m'] / 1000:.2f}B at {latest['net_debt_date']} (borrowings less cash and short-term investments), dividend ${dividend:.2f} a year")}
ACTIVITY_TEXT   = {R(activity)}
NOTES_TEXT      = {R(notes_text)}
CAPITAL_RETURN  = {R(f"a dividend of ${dividend:.2f} a year; {h['buyback_note']}")}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live theme covers an industrial"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = {R(f"{ {4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven'}[sum('(sold)' not in n for n, _, _ in h['groups'])] } segments sell" + chr(10) + "  to different end markets: the bear needs most of them to fall together.")}
CATALYST_3      = {R(f"(3) The {fy_now} outlook — " + (f"{eps_name} {eps_fig} ({ge['doc']})" if ge else "no EPS guide in numbers") + f"; the {latest['quarter']} release: '{latest['outlook'].strip('“”').rstrip('.')}'")}
CATALYST_4      = {R(f"(4) {latest['integration_text']}" if "integration_text" in latest else f"(4) Integrating acquired businesses — {'charges and transaction costs' if 'transaction' in latest.get('integration_label', '') else 'charges'} of ${latest['integration_m'][0]:.0f}M after tax in {latest['quarter']}, ${latest['integration_m'][1]:.0f}M a year earlier")}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ETN)")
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
        print(f"{d}  {tag:<46}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
