#!/usr/bin/env python3
"""
Build KMB retrospective models from the dated fact sheet (retro/facts/KMB.json).

Kimberly-Clark Corporation, NYSE: KMB (CIK 55785). The PG sibling with a calendar fiscal year: the same frozen rules (retro method r2),
the same weekly dates and the same market statistics, with Kimberly-Clark's own signals and rule-T thresholds
(retro/templates/kmb_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, each price multiplied by the factors Yahoo dates after AS_OF
     (one, of 2014-11-03: the health care spin-off, a 'distributions' record), so the close is the close as traded; from that date the
     factor is undone for the days before it (the SO, OKE, HON and MMM rule), and no model of an earlier date names it,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "KMB"; decided before any KMB model was built or scored):
  - EPS: diluted EPS at the company's figure excluding listed one-offs where a filing on the same basis prints it (unusual items in
    1997-1999; the one strategic cost reduction plan of 2005-2008 and the other listed items from 2005), else as reported from continuing
    operations, each year from the latest filing that reports it, the ten fiscal years to the latest one;
  - a Q4 print's fiscal year ('fy_actual') extends the history from its release until the year's 10-K (the ACN rollover rule);
  - current-FY EPS: the midpoint of the latest numeric EPS range for the year, else the last full year's EPS (the rollover rule);
  - forward revenue growth: the fiscal year's organic sales growth range, else a numeric sales range that states no currency effect
    ('for_base', the 2007 outlook), else the latest quarter's organic sales growth (net sales growth less the currency points of the
    release's own table); words keep the last range (the ACN words rule);
  - no filing states an operating margin range, so there is no guided step and the margin signal is the latest quarter's change;
  - dividend: the latest quarterly rate, from the first filing read that states it.
From 2014 (retro/README.md, "KMB 2014-2017"): the 8-K of 2014-11-05 recasting 2010-2013 without the health care business is a vintage of its
own, and from it the current-FY EPS is the range from continuing operations ('continuing'); 'spin_off_updates' are the filings' own statements
of the spin-off (text only; the completed one until the next 10-K); organic sales words show beside the last range in numbers.
The kind is DURABLE (each 10-K uses 'cyclical' of its fiber markets only, or not at all; label only). No theme in the registry is live for a health and
hygiene products company on these dates: the watch list is empty; the builder refuses events, a change of name and any other live theme
until an encoding is decided. ECOMMERCE, STREAMING and ENERGY_TRANSITION, live from 2015, are read on each vintage's 10-K ('theme_reads').
From 2018 (retro/README.md, "KMB 2018-2021"): a withdrawn outlook ('withdrawn') voids every earlier guide for its year (the LOW, SHW and WMT rule),
so the rules for a year without a guide apply until the next range; EV and CRYPTO, live from 2020, are read on the 10-Ks too.
From 2022 (retro/README.md, "KMB 2022-2026"): an EPS guide stated as growth on the last full year's adjusted EPS is converted on that base
('eps_growth', the UPS rule); a stated change of the year's adjusted operating margin in basis points is method r2's guided step
('fy_margin', the PM, HON and SPGI rule); EPS growth in words ('eps_words') is shown only, so the last full year's EPS stands; the pending and
completed deals are text ('deal_updates'), a completed one until the next vintage; the listing moves to Nasdaq on 2025-05-30; GENAI and GLP1 are
read on the 10-Ks.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. Every earnings 8-K of 2008-2013 was accepted before the open or during the session
(2011-10-24, 2012-01-24, 2012-04-20, 2012-07-26, 2012-10-24), and every one of 2014-2026 before it, so a Friday release's own close is after it.

Output goes to staging/retrospective/KMB until the series is added to the archive (--out archive/retrospective/KMB).

Usage
  python3 retro/build_kmb.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_kmb.py 2008-04-25
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/KMB/<AS_OF>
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
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "KMB.json")
ENGINE = os.path.join(HERE, "templates", "kmb_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "KMB")
SYMBOL = "KMB"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"org": (-1, 1, 4, 4), "vol": (-1, 1, 3, 4), "sales": (-15, -5, 5, 8), "gross_margin": (-310, -170, -20, 380),
                     "op_margin": (-430, -210, 20, 190)}
RULE_T_KEYS = {"org": (1, False), "vol": (1, False), "sales": (1, False), "gross_margin": (10, False), "op_margin": (10, False)}
RULE_T_YEARS = {"org": (2002, 2006), "vol": (2002, 2006), "sales": (1997, 2006), "gross_margin": (1997, 2006), "op_margin": (1997, 2006)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "period", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "org_pct", "vol_pct", "price_pct", "gm", "gm_bp", "opm", "opm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "next_print",
              "sales_note", "org_note", "margin_note", "eps_note", "fy_actual"}
RAW_KEYS = {"sales_m", "sales_prior_m", "gross_m", "gross_prior_m", "op_m", "op_prior_m", "op_reported_m", "table_total", "volume", "price",
            "mix", "currency", "eps_q", "eps_q_prior", "dil_sh_m"}
# from Q4 2009: the table's points of acquired or restructuring volume; from Q1 2012: gross profit as reported beside the adjusted one used
RAW_OPTIONAL = {"acq_exit", "gross_reported_m"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "margin", "margin_note", "pretax_margin",
                  "pretax_note", "tax_rate", "tax_note", "sales_growth", "note", "rows"}
GUIDE_BASE = {"kind", "fy", "published", "source", "doc", "quote"}
# required fields, optional fields
GUIDE_KINDS = {"eps": ({"eps_guide", "basis"}, {"note", "eps_growth", "growth_base"}), "eps_words": ({"why"}, set()),
               "fy_margin": ({"margin_step_bp"}, set()), "fy_org": ({"org_pct"}, set()), "fy_org_words": ({"why"}, set()),
               "fy_sales": ({"sales_pct"}, {"for_base"}), "op_words": ({"why"}, set()),
               "withdrawn": (set(), set())}      # the year's outlook withdrawn: every earlier guide for the year is void
EPS_BASIS = {"adjusted": "adjusted EPS", "reported": "EPS", "continuing": "adjusted EPS from continuing operations"}
# the registry themes live by the last date built and Kimberly-Clark's reading of each (retro/README.md, "KMB"): out of its business
THEMES_READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
# Yahoo's factors. The two splits precede the P/E window and every per-share fact (the 'splits' records); the third is the health care
# spin-off (the 'distributions' record)
YAHOO_FACTORS = {"1992-01-03": 2.0, "1997-04-03": 2.0, "2014-11-03": 1.043}


# comment text of the engine, replaced in the models whose latest print has another basis
ENGINE_ORG, ENGINE_ORG_ALSO = ("sales growth less the currency points of the release's table)",
                               "sales growth less the currency and the acquired or restructuring volume points of the release's table)")
ENGINE_ORG_EXIT = "sales growth less the currency points and the points of acquired, sold or exited businesses of the release's table)"      # from 2022
ENGINE_GROSS, ENGINE_GROSS_ADJ = "the gross margin as reported and\n", "the company's adjusted gross margin and\n"


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars; points from the table of causes)."""
    if k == "vol":
        return r["pct"]
    a, b = r["sales_m"]
    if k == "org":
        return round((b / a - 1) * 100 - sum(r["points_out"]) + 0.0, 1)
    if k == "sales":
        return round((b / a - 1) * 100 + 0.0, 2)
    x0, x1 = r["gross_m"] if k == "gross_margin" else r["op_m"]
    return round((x1 / b - x0 / a) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        assert set(rt[k]["raw"]) == set(rt[k]["values"]) == {str(y) for y in range(RULE_T_YEARS[k][0], RULE_T_YEARS[k][1] + 1)}, (k, "years")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(v[0] + (v[0] - med)), r(v[0]), r(med), r(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert RAW_KEYS <= set(r) <= RAW_KEYS | RAW_OPTIONAL, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    mg = lambda x, s: round(x / s * 100 + 0.0, 2)
    gm, opm = mg(r["gross_m"], r["sales_m"]), mg(r["op_m"], r["sales_m"])
    want = {"sales_b": round(r["sales_m"] / 1000, 4), "sales_pct": round((r["sales_m"] / r["sales_prior_m"] - 1) * 100 + 0.0, 1),
            "org_pct": round(r["table_total"] - r["currency"] - r.get("acq_exit", 0.0) + 0.0, 1), "vol_pct": r["volume"], "price_pct": r["price"],
            "gm": gm, "gm_bp": round((gm - mg(r["gross_prior_m"], r["sales_prior_m"])) * 100, 1),
            "opm": opm, "opm_bp": round((opm - mg(r["op_prior_m"], r["sales_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert r["table_total"] == p["sales_pct"], (p["quarter"], "the table of causes and the income statement differ")
    a = p.get("fy_actual")
    if a:
        assert set(a) == FY_ACTUAL_KEYS and p["q"] == 4 and a["fy"] == p["fy"] and a["eps"] > 0, (p["quarter"], "full-year actuals")


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d\.(19|20)\d\d", t) else t


def digits(x):
    """repr(x), with a digit separator in decimals that would read as a later calendar year (1.2068 is written 1.206_8)."""
    return re.sub(r"\.((?:19|20)\d)(\d)$", r".\1_\2", repr(x))


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0)."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def pct_txt(lo, hi):
    if lo < 0:
        return f"{lo:g}%" if lo == hi else f"{lo:g}% to {hi:g}%"
    return f"{lo:g}%" if lo == hi else f"{lo:g}-{hi:g}%"


def fq_label(fy, q):
    return f"Q{q} {fy}"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    splits = {s["effective"]: s for s in facts["splits"] if s.get("published", "") <= as_of}
    dists = [x for x in facts["distributions"] if x["effective"] <= as_of]
    encoded = set(splits) | {x["effective"] for x in dists}
    unencoded = sorted(d for d in yahoo if d not in encoded)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    for d, s in splits.items():
        assert round(yahoo[d], 4) == s["ratio"], (d, "a split's ratio differs from Yahoo's")
    for x in dists:
        assert x["published"] <= x["effective"] and round(yahoo[x["effective"]], 4) == x["yahoo_factor"], (x["effective"], "Yahoo's distribution factor")
    fx = retro_tool.split_factor(chart, as_of)
    # Yahoo's close times the later factors, and for the days before a distribution its factor too: every price as traded (a spin-off is no split)
    before = lambda d: math.prod(x["yahoo_factor"] for x in dists if d < x["effective"])
    px = {d: tuple(v * fx * before(d) for v in hlc) for d, hlc in raw.items()}
    facts = copy.deepcopy(facts)
    for k in ("history_vintages", "prints", "guides", "dividends"):      # "the latest" below is the last one listed
        ds = [x["published"] for x in facts[k] if x["published"] <= as_of]
        assert ds == sorted(ds), (as_of, k, "the fact sheet lists them out of date order")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    src_pub = lambda x: facts["sources"][x]["published"]
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v["fiscal_year_ends"].items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        for sid_ in [*v["eps_sources"].values(), *v["revenue_sources"].values(), *v["shares_sources"].values(), *v["sources"]]:
            assert src_pub(sid_) <= v["published"], (v["fy_label"], sid_, "a vintage before one of its sources")
        # every per-share figure and share count was published after the last split public on AS_OF
        assert all(src_pub(x) > max(splits) for x in [*v["eps_sources"].values(), *v["shares_sources"].values()]), "a pre-split basis"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        k = g.get("kind")
        assert k in GUIDE_KINDS and GUIDE_BASE | GUIDE_KINDS[k][0] <= set(g) <= GUIDE_BASE | GUIDE_KINDS[k][0] | GUIDE_KINDS[k][1], \
            (g.get("doc"), "a guide field with no encoding yet; decide one first")
        assert src_pub(g["source"]) <= g["published"], (g["doc"], "a guide before its source")
        if "eps_growth" in g:                          # growth on the last full year's adjusted EPS, converted (the UPS 'eps_growth' rule)
            assert g["eps_guide"] == [round(g["growth_base"] * (1 + x / 100), 4) for x in g["eps_growth"]], (g["doc"], "the converted range")
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        assert src_pub(p["source"]) <= p["published"], (p["quarter"], "a print before its source")
        check_print(p)
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    margins = {int(k): v for k, v in h["op_margins"].items()}
    # a Q4 print's fiscal-year actuals extend the annual history from its release until the year's 10-K (the ACN rollover rule)
    fy_ids = []
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] <= max(reported(h)):        # only a year newer than the vintage's ten
            continue
        y = str(a["fy"])
        h["eps_normalized"][y], h["eps_gaap"][y] = a["eps"], a["eps_gaap"]
        margins[a["fy"]] = a["margin"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["eps_sources"][y] = h["revenue_sources"][y] = h["shares_sources"][y] = p["source"]
        h["fiscal_year_ends"][y] = f"{y}-12-31"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_note"], tax_rate=a["tax_rate"], tax_note=a["tax_note"],
                 prev_fy_sales_growth=a["sales_growth"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}')
        fy_ids.append(p["source"])
        for d in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):   # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the KMB builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["org_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = fq_label(latest["fy"] + (1 if nq == 4 else 0), nq % 4 + 1)
    gl = [g for g in facts["guides"] if g["published"] <= as_of]
    guide_ids = []
    wd = [i for i, g in enumerate(gl) if g["kind"] == "withdrawn" and g["fy"] == cur_fy]
    void = gl[wd[-1]] if wd else None
    if void:                                           # a withdrawal voids every guide for the year listed before it
        gl = [g for i, g in enumerate(gl) if g["fy"] != cur_fy or i > wd[-1]]

    # ── current-FY EPS: the latest numeric range for the year (midpoint), else the last full year's EPS ──
    egs = [g for g in gl if g["kind"] == "eps" and g["fy"] == cur_fy]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        eps_label = f"{fy_e}: EPS guide, the {eg['doc']}'s {EPS_BASIS[eg['basis']]} ${money(lo)}-{money(hi)}, midpoint = ${money(eps_now)}"
        if "eps_growth" in eg:
            assert eg["growth_base"] == eps_hist[last_fy], (as_of, eg["doc"], "growth on another base than the last full year's EPS")
            eps_label = (f"{fy_e}: EPS guide, the {eg['doc']}'s {EPS_BASIS[eg['basis']]} growth of {pct_txt(*eg['eps_growth'])} on FY{last_fy % 100:02d}'s "
                         f"${money(eg['growth_base'])} = ${lo:.4f}-{hi:.4f}, midpoint (converted, the UPS 'eps_growth' rule) = ${money(eps_now)}")
        eps_txt = f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" + (f" ('{eg['note']}')" if "note" in eg else "")
        guide_ids.append(eg["source"])
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS range for the year in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)"
        eps_txt = f"no EPS range for the year (FY{last_fy % 100:02d}'s ${money(eps_now)} stands)"
        if void:
            eps_label = eps_label.replace("no EPS range for the year in scope", f"the year's EPS range is withdrawn ({void['doc']})")
            eps_txt += f"; the year's outlook is withdrawn: '{void['quote']}' ({void['doc']})"
            guide_ids.append(void["source"])
    ew = [g for g in gl if g["kind"] == "eps_words" and g["fy"] == cur_fy]
    if ew and (not eg or ew[-1]["published"] > eg["published"]):
        eps_txt += f"; shown only: '{ew[-1]['quote']}' ({ew[-1]['doc']}, {ew[-1]['why']})"
        guide_ids.append(ew[-1]["source"])

    # ── forward revenue growth: the fiscal year's organic sales range, else a sales range that states no currency effect, else the
    # latest quarter's organic sales growth ──
    of = lambda k: [g for g in gl if g["kind"] == k and g["fy"] == cur_fy]
    fg, fw, sg, ow = of("fy_org"), of("fy_org_words"), of("fy_sales"), of("op_words")
    sb = [g for g in sg if "for_base" in g]
    if fg:
        q = fg[-1]
        fwd = list(q["org_pct"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} organic sales guide", f"{fy_now} organic guide", fy_now
        rev_txt = f"BASE takes the {q['doc']}'s fiscal-year organic sales range: '{q['quote']}'"
        guide_ids.append(q["source"])
    elif sb:
        q = sb[-1]
        fwd = list(q["sales_pct"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide", f"{fy_now} sales guide", fy_now
        rev_txt = f"BASE takes the {q['doc']}'s fiscal-year sales range, {q['for_base']}: '{q['quote']}'"
        guide_ids.append(q["source"])
    else:
        fwd = [latest["org_pct"]] * 2
        fwd_label, fwd_short, fwd_period = (f"no organic sales range for {fy_now}, {latest['quarter']} organic sales growth",
                                            f"{latest['quarter'][:2]} organic", latest["quarter"])
        rev_txt = f"no organic sales range in numbers (BASE takes {latest['quarter']}'s organic sales growth, {latest['org_pct']:+g}%)"
    if fw and (not fg or fw[-1]["published"] > fg[-1]["published"]):
        rev_txt += f"; shown only: '{fw[-1]['quote']}' ({fw[-1]['doc']}, {fw[-1]['why']})"
        guide_ids.append(fw[-1]["source"])
    rev_now = h["revenue_usd_b"][str(last_fy)]
    if sg:
        sgr = sg[-1]["sales_pct"]
        fy_rev = rev_now * (1 + sum(sgr) / 2 / 100)
        fy_rev_label = f"the {sg[-1]['doc']}'s {fy_now} net sales growth {pct_txt(*sgr)}"
        if sg[-1] is not (sb[-1] if sb else None):
            rev_txt += f"; net sales: '{sg[-1]['quote']}' ({sg[-1]['doc']})"
        guide_ids.append(sg[-1]["source"])
    else:
        fy_rev = rev_now * (1 + sum(fwd) / 2 / 100)
        fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} net sales range)"

    # ── margin: a stated change of the year's adjusted operating margin (2023) is the guided step; no other filing states a margin ──
    prev_margin = margins[last_fy]
    prev_margin_note = h["prev_fy_op_margin_note"]
    fy_margin_base = prev_margin
    margin_guided = False
    margin_comment = "False: no operating margin guide for the year, so no guided step; the signal uses the latest quarter's change"
    mtxt = "no operating margin guide"
    margin_signal_name = h["margin_signal_name"]
    mg_ = of("fy_margin")
    if mg_:
        step = mg_[-1]["margin_step_bp"]
        margin_guided, margin_signal_name = True, "Guided op. margin step"
        fy_margin_base = round(prev_margin + sum(step) / 200, 2)
        margin_comment = (f"the {mg_[-1]['doc']}'s stated change of the year's adjusted operating margin, {sum(step) / 2:+g}bp on FY{last_fy % 100:02d}'s "
                          f"{prev_margin:.2f}%: the guided step, also the margin signal")
        mtxt = f"adjusted operating margin {sum(step) / 2:+g}bp ('{mg_[-1]['quote']}', {mg_[-1]['doc']}), a guided step"
        guide_ids.append(mg_[-1]["source"])
    if ow and not mg_:
        mtxt += f" ('{ow[-1]['quote']}', {ow[-1]['doc']}, {ow[-1]['why']})"
        guide_ids.append(ow[-1]["source"])
    guide_text = f"{fy_now}: {rev_txt}; {mtxt}; {eps_txt}"
    # the latest filing's statement of the health care spin-off; the completed one until the next vintage
    su = [x for x in facts["spin_off_updates"] if x["published"] <= as_of]
    if su and (su[-1]["status"] == "pending" or h["published"] <= su[-1]["published"]):
        guide_text += f"; {su[-1]['text']} ({su[-1]['doc']})"
        if su[-1]["status"] == "completed" and latest["published"] < su[-1]["published"]:
            guide_text += f"; {latest['quarter']}'s figures, released before it, still include it"
        guide_ids.append(su[-1]["source"])
    # each other deal's latest statement; a completed one until the next vintage
    dl = [x for x in facts.get("deal_updates", []) if x["published"] <= as_of]
    for name in dict.fromkeys(x["deal"] for x in dl):
        x = [x for x in dl if x["deal"] == name][-1]
        assert src_pub(x["source"]) <= x["published"], (x["doc"], "a deal statement before its source")
        if x["status"] == "pending" or h["published"] <= x["published"]:
            guide_text += f"; {x['text']} ({x['doc']})"
            guide_ids.append(x["source"])

    # ── dividend: the latest quarterly rate ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): NYSE: KMB ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]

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
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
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

    # ── era-dependent text, from facts only: OFFSHORE and, from 2012-10-30, CLOUD are live, neither scoped to its business ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] == THEMES_READ[:len(live)], (as_of, "a live theme needs its scope reading for KMB first", live)
    why = (h["why"] + "; live themes: " + "; ".join(f"{k} (from {lf}), scoped to '{sc}'" for lf, k, sc in live)
           + ": not Kimberly-Clark's business (health and hygiene products), so the watch list is empty"
           + "".join(f"; {k} read on the 10-K: {h['theme_reads'][k]}" for _, k, _ in live if k not in ("OFFSHORE", "CLOUD")))
    watch, factors = [], []
    sig_name, trigger = "Disruption: none live in scope", "A registry theme comes to cover health and hygiene products"
    theme_summary = "no disruption theme in the registry is live for a health and hygiene products company on this date"
    stage = "none in scope"
    key_tail = ("Brands, pricing and cost savings carry the margin; the bear needs\n"
                "  pulp, resin and energy costs that they cannot cover.")
    kind, pit_risk = h["kind"], 2
    assert kind == "DURABLE", (as_of, kind)
    cat3 = (f"(3) The {fy_now} outlook — EPS ${money(eps_now)} ({'guided' if eg else 'last full year'}); {'sales' if sb and not fg else 'organic sales'} {pct_txt(*fwd)} "
            f"({fwd_short}); " + (f"guided operating margin step {sum(mg_[-1]['margin_step_bp']) / 2:+g}bp" if mg_ else "no operating margin guide"))
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1]["release_time"]
        assert f"after the close: counts from {as_of}" in rt or "public before that day's open" in rt or "during the session" in rt, \
            (as_of, same_day[-1]["quarter"], "released on AS_OF, not before its close")
        tag = (f"(first close after the {same_day[-1]['quarter']} release, accepted after the prior close)" if "after the close" in rt
               else f"(day of the {same_day[-1]['quarter']} release, public before the {'close' if 'during the session' in rt else 'open'})")

    company = h["company"]
    ids = (list(h["sources"]) + fy_ids + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + [dividend_src, listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]} (prices as traded on each day"
                                + "".join(f"; the days before {x['effective']} with the health care business" for x in dists if x["effective"] > window[0]) + ")"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "org_pct", "vol_pct", "price_pct", "gm", "gm_bp", "opm", "opm_bp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    shares_note = h["shares_note"]
    activity = f"Activity: {latest['sales_note']}; {latest['org_note']}; {latest['margin_note']}; EPS {latest['eps_note']}"
    franchise_q = (f"{latest['quarter'].split()[0]} organic sales {latest['org_pct']:+.1f}%, volume {latest['vol_pct']:+.0f} points, "
                   f"gross margin {latest['gm']:.2f}% ({latest['gm_bp']:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    # the engine's comment on the signals names each value's basis: say so where a print's table or gross profit has another one
    for old, new, on in ((ENGINE_ORG, ENGINE_ORG_EXIT if latest["published"] > "2022" else ENGINE_ORG_ALSO, latest["raw"].get("acq_exit")),
                         (ENGINE_GROSS, ENGINE_GROSS_ADJ, "gross_reported_m" in latest["raw"])):
        assert engine.count(old) == 1, old
        engine = engine.replace(old, new) if on else engine
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_kmb.py from retro/facts/KMB.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); branded health and hygiene "
               "products signals with Kimberly-Clark's rule-T thresholds; calendar fiscal year")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
    "risk": {pit_risk},
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
EXCHANGE        = {R(exchange)}   # display only; {listing[-1]["note"]}
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}; calendar fiscal years) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = ''
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {"{" + ", ".join(f"{y}: {num_lit(round(v, 3), as_of)}" for y, v in shares.items()) + "}"}   # {shares_note}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # {prev_margin_note}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(margin_signal_name)}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's organic sales growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_label}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # diluted shares, bn
GROUPS          = {"[" + ", ".join(f"({g[0]!r}, {digits(g[1])}, {g[2]!r})" for g in h["groups"]) + "]"}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text}, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/KMB)")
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
        print(f"{d}  {tag:<46}  latest print {q:<8}  themes: {stage}")


if __name__ == "__main__":
    main()
