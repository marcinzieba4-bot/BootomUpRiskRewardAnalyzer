#!/usr/bin/env python3
"""
Build ORLY retrospective models from the dated fact sheet (retro/facts/ORLY.json).

The ORLY sibling of build_tgt.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with
auto-parts retail signals in the LOW layout (retro/templates/orly_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and steps of the CSK Auto purchase whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (Yahoo's series times the split factors it books after AS_OF),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "ORLY"):
  - current-FY EPS: the midpoint of the latest EPS range a filing gives for the year, on the company's basis without the charges of the
    CSK purchase where it gives one; no range: the last full year's EPS stands,
  - forward revenue growth: the year's total revenue guide in dollars (releases from February 2011), read as growth on the last full
    year's sales; before it no filing guides total sales, so the latest quarter's sales growth as published, an acquisition included;
    no filing guides the next quarter's sales, and the comparable-store ranges are shown and drive nothing,
  - the year's operating margin guide (from February 2011) is a guided step from the last full year's margin and sets the margin signal;
    before it no step, and the signal takes the latest quarter's change,
  - no dividend; the share count grows over the decade, so the buyback term is negative,
  - a share repurchase authorization between two reports replaces the text on the return of cash,
  - the themes of taxonomy_eras.json that go live from 2015 on are read on the 10-K in force (a vintage's 'theme_reads'); each is out of scope or
    not named as a risk, so the watch list stays empty and the reading joins the durability text. A live theme without a reading: no model,
  - a 10-K whose risk factors name a live theme puts it on the watch list until the next 10-K ('events', the LOW rule): online competitors from
    the FY2017 10-K (a factor pair that nets to zero, the theme signal at 2/4), electric vehicles from the FY2020 10-K (an entry in the text, no
    factor: the COST and PSX rule). Text only, never re-filed,
  - the 15-for-1 split effective 2025-06-10 ('splits', on_basis: the UNP and AVGO rule) divides every per-share figure published before that day by 15 and multiplies every
    share count, each by its own filing's date; prices are as traded on AS_OF. Before that day only words speak of it, from the filing that announces it,
  - a guide marked 'withdrawn' voids every earlier figure for its year (the LOW 2020 rule), and the rules for a year without a guide apply: the last
    full year's EPS, the latest quarter's sales growth, no guided margin step.
A Q4 release adds its year to the history, which keeps the ten years to the latest one ("Adding dates", step 4).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. A release counts from EDGAR's acceptance of its 8-K; one accepted before the close on the week's last
trading day meets that day's close.

Output goes to staging/retrospective/ORLY until the series is added to the archive (--out archive/retrospective/ORLY).

Usage
  python3 retro/build_orly.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_orly.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_orly.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_orly.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_orly.py --weekly 2022-01-03 2026-12-18
  python3 retro/build_orly.py 2008-02-26
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ORLY/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "ORLY.json")
ENGINE = os.path.join(HERE, "templates", "orly_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ORLY")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"comps": (0, 3, 7, 10), "gross_margin": (-170, -70, 30, 130), "sales": (4, 12, 20, 95),
                     "inventory_gap": (51, 25, -1, -8), "op_margin": (-520, -250, 20, 130)}
RULE_T_KEYS = {"comps": (1, False), "gross_margin": (10, False), "sales": (1, False), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)


# words of the frozen engine that speak of a year without a sales or margin guide, or of a company that buys back nothing
GUIDED_WORDS = [
    ("# forward revenue growth (the latest quarter: no filing guides sales)", "# forward revenue growth (the year's sales guide)"),
    ("# the latest quarter's growth carried forward", "# the guided growth, the guided margin step and the share count"),
    ("{FWD_BASIS_SHORT} growth and the share count)", "{FWD_BASIS_SHORT}, guided margin step and the share count)"),
    ("# the EPS check runs on the last full year's operating margin less", "# the EPS check runs on the guided operating margin less last year's"),
]
WITHDRAWN_WORDS = [("(the latest quarter: no filing guides sales)", "(the latest quarter: the year's sales guide is withdrawn)")]
BUYBACK_WORDS = [("{CAPITAL_RETURN}: where the cash goes instead\")", "{CAPITAL_RETURN}\")")]


# the themes read so far: those live by 2013 (none for this business), then those of 2015, 2020, 2022 and 2023, each on the 10-K in force
THEMES_BEFORE = {"OFFSHORE", "CLOUD"}
THEMES_READ = ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")
THEME_WORDS = {"ECOMMERCE": "e-commerce displacing physical retail", "EV": "battery-electric vehicles displacing combustion powertrains and their parts suppliers"}
EVENT_KINDS = {"ECOMMERCE": "ecommerce_company_acknowledged", "EV": "ev_company_acknowledged"}


def read_themes(as_of, h, listed=()):
    """the reading of the themes live on AS_OF from 2015 on, as words that replace 'no disruption theme is live for it'; '' before the first.
    listed: the themes the 10-K in force puts on the watch list"""
    themes = retro_tool.load_taxonomy()["themes"]
    live = {k for k, t in themes.items() if t["live_from"] <= as_of}
    unread = live - THEMES_BEFORE - set(THEMES_READ)
    if unread:
        sys.exit(f"{as_of}: {sorted(unread)} live: the ORLY builder has read {THEMES_READ} alone; decide the others first")
    now = [k for k in THEMES_READ if k in live]
    if not now:
        return ""
    reads = h["theme_reads"]                     # a vintage without them, or without one that is live, has no model
    assert not set(listed) - set(now), (as_of, listed)
    named = [k for k in now if k in THEME_WORDS]  # ECOMMERCE, then EV: their scope covers a parts chain, so the 10-K's words decide
    out = "; ".join(f"{k} ({THEME_WORDS[k]}) is live " + ("and on the watch list" if k in listed else "but not on the watch list") + f": {reads[k]}" for k in named)
    return out + "".join(f"; {k} is {reads[k]}, out of scope" for k in now if k not in named)


def swap(engine, words):
    for old, new in words:
        assert engine.count(old) == 1, old
        engine = engine.replace(old, new)
    return engine


def fiscal_year(day):
    """O'Reilly's fiscal year is the calendar year."""
    return int(day[:4])


def eps_rng(lo, hi):
    """an EPS range: '3.13-3.17', or one figure for a point"""
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def rule_t(rt):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst; rounded
    half up to whole percent and points and to 10 bp. Every value but comparable store sales (a published figure) is first re-derived from
    the raw figures the fact sheet keeps, each change within one filing."""
    r2 = lambda x: round(x + 1e-12, 2) + 0.0
    g = lambda v: (v[1] / v[0] - 1) * 100
    raw = lambda k: rt[k]["raw"].items()
    step = lambda r: r2((r["profit_k"][1] / r["sales_k"][1] - r["profit_k"][0] / r["sales_k"][0]) * 1e4)
    want = {"sales": {y: r2(g(r["sales_k"])) for y, r in raw("sales")},
            "gross_margin": {y: step(r) for y, r in raw("gross_margin")}, "op_margin": {y: step(r) for y, r in raw("op_margin")},
            "inventory_gap": {y: r2(g(r["inventory_k"]) - g(r["sales_k"])) for y, r in raw("inventory_gap")}}
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        assert k == "comps" or all(abs(v - want[k][y]) < 0.011 for y, v in rt[k]["values"].items()), (k, "values differ from the raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][t] for t in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth, margins and inventory growth from its raw published figures (they must match)."""
    r = p["raw"]
    m, m0 = r["gross_k"] / r["sales_k"] * 100, r["gross_prior_k"] / r["sales_prior_k"] * 100
    o, o0 = r["opinc_k"] / r["sales_k"] * 100, r["opinc_prior_k"] / r["sales_prior_k"] * 100
    sp = round((r["sales_k"] / r["sales_prior_k"] - 1) * 100, 1)
    ip = round((r["inv_k"] / r["inv_prior_k"] - 1) * 100, 1)
    want = {"sales_b": round(r["sales_k"] / 1e6, 3), "sales_pct": sp, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1),
            "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1), "inventory_pct": ip, "inventory_gap_pp": round(ip - sp, 1),
            "diluted_shares_m": round(r["diluted_shares_k"] / 1000, 3)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def on_basis(facts, as_of):
    """The fact sheet on the AS_OF share basis (the shared on_basis of build_unp.py, for a sheet without dividends): a split effective by AS_OF
    divides each per-share figure published before its effective day by its ratio and multiplies the share counts, a history year by the date of
    the 10-K it comes from (eps_sources, shares_sources). No split in effect: the sheet itself, untouched."""
    splits = [s for s in facts.get("splits", []) if s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    date = lambda v, key, y: facts["sources"][v[key][y]]["published"] if key in v else v["published"]
    words = lambda pub: "".join(f" (before the {s['label']} split effective {s['effective']})" for s in splits if pub < s["effective"])      # for words that keep the basis they were published on
    for v in f["history_vintages"]:
        if v["published"] > as_of:
            continue
        for key, src, mult, note in (("eps_normalized", "eps_sources", lambda x, r: round(x / r, 4), "split_note"), ("diluted_shares_m", "shares_sources", lambda x, r: round(x * r, 3), "shares_note")):
            ks = {y: k(date(v, src, y)) for y in v[key]}
            v[key] = {y: mult(x, ks[y]) if ks[y] != 1 else x for y, x in v[key].items()}
            ys = [y for y in sorted(ks) if ks[y] != 1]
            if ys:
                span = "" if len(ys) == len(ks) else f" on {ys[0]}-{ys[-1]}"
                v[note] = "; ".join(f"{'per share ÷' if note == 'split_note' else '×'}{s['ratio']} for the {s['label']} split effective {s['effective']} ({s['source']}){span}" for s in splits)
        v["cash_return_text"] += words(v["published"])
    for p in f["prints"]:
        if p["published"] <= as_of and k(p["published"]) != 1:
            r = k(p["published"])
            p.update(eps_q=round(p["eps_q"] / r, 4), eps_q_prior=round(p["eps_q_prior"] / r, 4), diluted_shares_m=round(p["diluted_shares_m"] * r, 3))
            p["cash_return_text"] += words(p["published"])
            if p.get("fy_actual"):
                p["fy_actual"].update(eps_normalized=round(p["fy_actual"]["eps_normalized"] / r, 4), diluted_shares_m=round(p["fy_actual"]["diluted_shares_m"] * r, 3))
    for g in f["guides"]:
        if g["published"] <= as_of and "eps_guide" in g and k(g["published"]) != 1:
            g["eps_guide_note"] = f"${money(g['eps_guide'][0])}-{money(g['eps_guide'][1])}{words(g['published']).replace(' (', ' ').replace(')', '')}; {g['eps_guide_note']}"
            g["eps_guide"] = [e / k(g["published"]) for e in g["eps_guide"]]
    return f, [s["source"] for s in splits]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # every price of the window on one share basis: Yahoo's series times the split factors it books after AS_OF. Every per-share figure of the
    # sheet to 2021 is printed on the basis after the June 2005 split (10-Ks of FY2005 on); a later split is a 'splits' record (on_basis)
    chart = retro_tool.chart("ORLY")
    fx = retro_tool.split_factor(chart, as_of)
    booked = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for v in chart.get("events", {}).get("splits", {}).values()}
    if as_of >= "2022-01-01":                # every split of the price series after the first vintage must be encoded, and on its own day
        assert {d for d in booked if "2008-01-01" < d <= as_of} == {s["effective"] for s in facts.get("splits", []) if s["effective"] <= as_of}, "a split of the price data without a 'splits' record"
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it
    # stays in scope after the 10-K that follows it)
    first_fy = max(int(k) for k in h["eps_normalized"]) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for an auto parts chain in 2008-2013 (CLOUD is scoped to enterprise IT); those of 2015 and 2020 are read on
    # each 10-K (read_themes). The one kind of event is a 10-K's own risk factor on a live theme; any other needs its encoding decided first
    if any(e["published"] <= as_of and EVENT_KINDS.get(e["theme"]) != e["kind"] for e in facts["events"]):
        sys.exit(f"{as_of}: the ORLY builder has no encoding for this kind of event; decide one first")
    events = {e["theme"]: e for e in facts["events"] if e["published"] == h["published"]}      # a 10-K's words lapse with the next 10-K
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(map(int, h["eps_normalized"])):      # the 10-K vintage, once out, wins; a year older than it stays out
            y = str(a["fy"])
            ten = lambda s, v: {k: x for k, x in {**s, y: v}.items() if int(k) > int(y) - 10}     # the ten fiscal years to the latest one
            h.update(fy_label=a["fy_label"],
                     eps_normalized=ten(h["eps_normalized"], a["eps_normalized"]),
                     revenue_usd_b=ten(h["revenue_usd_b"], a["revenue_usd_b"]),
                     diluted_shares_m=ten(h["diluted_shares_m"], a["diluted_shares_m"]),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_comps=a["comps_pct"], prev_fy_stores=a["stores"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     other_expense_b=a["other_expense_b"], other_expense_note=f'{a["fy_label"]} operating income less income before income taxes ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            if "fcf_b" in a:
                h.update(fcf_b=a["fcf_b"], fcf_label=a["fy_label"], fcf_note=a["fcf_note"])
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["comps_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(eps_hist) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    all_guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = next((g for g in reversed(all_guides) if g.get("withdrawn")), None)         # a withdrawal voids every earlier figure for its year (the LOW 2020 rule)
    guides = [g for g in all_guides if not wd or g["published"] > wd["published"]]
    if guides:
        wd = None                            # a guide given after a withdrawal stands
    ge = next((g for g in reversed(guides) if "eps_guide" in g), None)
    gw = next((g for g in reversed(guides) if "fy_words" in g), None)
    if gw and ge and gw["published"] < ge["published"]:
        gw = None                            # a later figure replaces words about an earlier one
    last_fy = f"FY{(cur_fy - 1) % 100:02d}"
    if ge:                                   # a figure stands until a later figure replaces it
        eps_now = round(sum(ge["eps_guide"]) / 2, 3)
        eps_label = f"{fy_e} EPS, guide midpoint"
    else:                                    # no EPS range for the year in a filing: the last full year's EPS stands (rollover rule)
        eps_now = eps_hist[cur_fy - 1]
        eps_label = f"{fy_e} EPS, {last_fy}'s figure standing ({'the guide is withdrawn' if wd else 'no guide in a filing'})"
    # the year's revenue and margin guides, each a level: growth on the last full year's sales, a step from its operating margin (the LOW rule)
    gr = next((g for g in reversed(guides) if "rev_guide_usd_b" in g), None)
    gm = next((g for g in reversed(guides) if "op_margin_guide_pct" in g), None)
    prev_rev = h["revenue_usd_b"][str(cur_fy - 1)]
    if gr:
        fwd = [round((v / prev_rev - 1) * 100, 1) for v in gr["rev_guide_usd_b"]]
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide", f"{fy_now} sales guide", fy_now
        lo, hi = gr["rev_guide_usd_b"]
        fwd_kind = f"fiscal-year total revenue guide, ${lo:g}-{hi:g}B on {last_fy}'s ${prev_rev:.2f}B ({gr['doc']}); no next-quarter sales guide"
        fy_rev_label = f"{fy_now} sales guide, midpoint"
        fy_rev = sum(gr["rev_guide_usd_b"]) / 2
    else:   # no filing guides total sales: the latest quarter's growth as published, an acquisition included (the AVGO, FCX and NVDA rule)
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"no {fy_now} sales guide, {latest['quarter']} sales"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} sales", latest["quarter"]
        fwd_kind = f"{'the sales guide is withdrawn' if wd else 'no sales guide in numbers'}: {latest['quarter']} sales growth as reported" + (f" ({latest['growth_note']})" if latest.get("growth_note") else "")
        fy_rev_label = f"{latest['quarter']} sales growth applied to the year (no {fy_now} sales guide)"
        fy_rev = prev_rev * (1 + fwd[0] / 100)
    if guides:
        bits = [f"EPS ${eps_rng(*ge['eps_guide'])} ({ge['eps_guide_note']}; {ge['doc']})" if ge else f"no {fy_now} EPS range in a filing"]
        if gr:
            bits.append(f"sales ${gr['rev_guide_usd_b'][0]:g}-{gr['rev_guide_usd_b'][1]:g}B, {fwd[0]:+g}% to {fwd[1]:+g}% on {last_fy}'s ${prev_rev:.2f}B ({gr['doc']})")
        if gm:
            bits.append(f"operating margin {gm['op_margin_guide_pct'][0]:g}-{gm['op_margin_guide_pct'][1]:g}% and gross margin {gm['gross_margin_guide_pct'][0]:g}-{gm['gross_margin_guide_pct'][1]:g}% ({gm['doc']})")
        if gw:
            bits.append(f"{gw['fy_words']} ({gw['doc']})")
        guide_text = f"{fy_now} guide: " + "; ".join(bits)
    elif wd:
        guide_text = f"{fy_now} guide: {wd['fy_words']} ({wd['doc']})"
    else:
        guide_text = f"{fy_now}: no guide in a filing yet"
    prev_margin = h["prev_fy_op_margin"]
    margin_base = round(sum(gm["op_margin_guide_pct"]) / 2, 3) if gm else prev_margin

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
    window = [d for d in days if d > minus_years(as_of, 10)]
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

    # ── text from facts only: the step of the CSK Auto purchase public on AS_OF, until the vintage that reports it ──
    steps = [x for x in facts["deal"] if h["published"] < x["published"] <= as_of]
    cat3 = (f"(3) {fy_now} EPS guide ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" if ge else
            f"(3) A {fy_now} EPS guide again — the year's guide is withdrawn" if wd else f"(3) A {fy_now} EPS guide in a filing — none yet")
    # the return of cash: a repurchase authorization announced after the vintage, or after the latest print, replaces its text
    caps = [c for c in facts.get("capital", []) if c["published"] <= as_of]
    cap_h = next((c for c in reversed(caps) if c["published"] > h["published"]), None)
    cap_p = next((c for c in reversed(caps) if c["published"] > latest["published"]), None)
    cap_h_text = cap_h["text"] if cap_h else h["cash_return_text"]
    if cap_h and cap_h["published"] < latest["published"]:
        cap_h_text, cap_h = latest["cash_return_text"], None      # a print after it gives the newer figures
    cap_p_text = cap_p["text"] if cap_p else latest["cash_return_text"]
    cat4 = (f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.1f}bp): "
            "where expense deleverage shows first")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]     # only a release public before AS_OF's close can meet it
    if same_day:
        rt = same_day[-1]["release_time"]      # accepted after the close of the day before, before the open or during the session
        assert rt.endswith(f"counts from {as_of}") or "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], rt)
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    themes_txt = read_themes(as_of, h, tuple(events))
    why, theme_name, theme_trigger, theme_sum = h["why"], "Disruption theme: none live", "No live disruption theme", "no disruption theme has dated evidence"
    if themes_txt:
        end = "no disruption theme is live for it"
        assert why.endswith(end), as_of
        why = why[:-len(end)] + themes_txt
        theme_name, theme_trigger = "Disruption theme: none on the watch list", "A live theme reaches the watch list"
        theme_sum = "no live disruption theme is on the watch list"
    # a theme named in the risk factors of the 10-K in force: company-acknowledged, with no dated evidence that the market prices it for O'Reilly (the LOW rule).
    # The factor pair nets to zero and the theme signal stays at 2/4, so only text changes
    watch, factors = [], []
    if events:
        e = events["ECOMMERCE"]
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        at = f"The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED"
        watch.append({"theme": "ECOMMERCE", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: O'Reilly's own {e['doc']} says {e['risk_quote']}. At the same time {e['offering']}. {at} (ECOMMERCE) only if dated evidence shows the market pricing "
                                 "online substitution of O'Reilly's store sales specifically.")})
        factors = [(f"Omnichannel: {e['offering_short']} — O'Reilly sells online itself", 0.2, 0.10), (f"Online competition ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
        theme_name, theme_trigger = "E-commerce: net effect on store sales", "Online rivals take share faster than O'Reilly's own online orders grow"
        theme_sum = "e-commerce competition is live and company-acknowledged; no dated evidence ties the multiple to it"
        if "EV" in events:                   # a second entry, text only: no factor and no signal of its own (the COST and PSX rule)
            v = events["EV"]
            watch.append({"theme": "EV", "status": "live, company-acknowledged; no market read",
                          "reason": f"Live: O'Reilly's own {v['doc']} says {v['risk_quote']} {at} (EV) only if dated evidence shows the market pricing electric vehicles into O'Reilly specifically."})
            theme_sum = "e-commerce competition and electric vehicles are live and company-acknowledged; no dated evidence ties the multiple to either"

    renames = [n for n in facts.get("company_names", []) if h["published"] < n["published"] <= as_of]
    company = renames[-1]["name"] if renames else h["company"]
    exchange = h["exchange"]
    split_eps = f"; {h['split_note']}, the figures named before it as published" if h.get("split_note") else ""
    split_shares = f", {h['shares_note']}" if h.get("shares_note") else ""
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in all_guides] + [x["source"] for x in steps] + [c["source"] for c in (cap_h, cap_p) if c]
           + [n["source"] for n in renames] + [public[i - 1]["source"]] + split_ids)
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "OR0", "published": as_of, "title": "Yahoo Finance daily prices, ORLY and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/ORLY/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "comps_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    eps_note = (f"; operating margin {latest['op_margin_note']}" if latest.get("op_margin_note") else "") + \
               (f"; EPS {latest['eps_note']}" if latest.get("eps_note") else "")
    comps_txt = f"comparable store sales {latest['comps_pct']:+.1f}%" + (f" ({latest['comps_note']})" if latest.get("comps_note") else "")
    growth_txt = f"; sales growth: {latest['growth_note']}" if latest.get("growth_note") else ""
    deal_txt = f"; {steps[-1]['text']}" if steps else ""
    volumes = (f"{comps_txt[0].upper()}{comps_txt[1:]}; inventory ${latest['raw']['inv_k'] / 1e6:.2f}B {latest['inventory_pct']:+.1f}% year on year"
               f"{growth_txt}{eps_note}{deal_txt}")
    stores_txt, comps_fy = h["prev_fy_stores"], f"comparable store sales {h['prev_fy_comps']:+.1f}%"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
ORLY Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: ORLY)  ·  {h["business_line"]}
Generated by retro/build_orly.py from retro/facts/ORLY.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "ORLY"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); auto-parts retail signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {json.dumps(watch, ensure_ascii=False) if watch else "[]"},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{split_eps}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions{split_shares}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # operating margin, {h["prev_fy_op_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
OTHER_EXPENSE_B = {h["other_expense_b"]}   # {h["other_expense_note"]}
CONS_DIVIDEND = 0.0   # no dividend
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_COMPS      = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {bool(gm)}   # {"the year's operating margin guide: BASE adds the guided step and the signal uses it" if gm else "no margin guide in numbers, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {margin_base}{"   # " + fy_now + " operating margin guide, midpoint (" + gm["doc"] + ")" if gm else ""}
FY_REVENUE_B    = {fy_rev:.3f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}% on {comps_fy}, {stores_txt}; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"Cash ${latest['cash_b'] * 1000:,.0f}M and debt ${latest['debt_b'] * 1000:,.0f}M at {latest['period_end']}, {h['fcf_label']} free cash flow {'-' if h['fcf_b'] < 0 else ''}${abs(h['fcf_b']) * 1000:,.0f}M, {cap_h_text}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(cap_p_text)}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(theme_name)}
THEME_SIGNAL_TRIGGER = {R(theme_trigger)}
THEME_SUMMARY        = {R(theme_sum)}
KEY_TRIGGER_TAIL     = 'The bear needs repair\\n  work deferred and price competition to rise while comparable store sales fall.'
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    # the engine's words for a year guided in sales and margin, and for a company that buys back stock (words only: no number changes)
    if gr:
        engine = swap(engine, GUIDED_WORDS)
    elif wd:
        engine = swap(engine, WITHDRAWN_WORDS)
    if caps:
        engine = swap(engine, BUYBACK_WORDS)
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ORLY)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("ORLY"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}")


if __name__ == "__main__":
    main()
