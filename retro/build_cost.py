#!/usr/bin/env python3
"""
Build COST retrospective models from the dated fact sheet (retro/facts/COST.json).

Costco Wholesale Corporation, Nasdaq: COST (CIK 909832), a membership-warehouse retailer. A sibling of build_low.py, build_wmt.py and
build_sbux.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with signals and rule-T
thresholds of its own (retro/templates/cost_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the AS_OF share basis (the last split, two for one on
     2000-01-14, precedes every per-share fact used: each older year comes from a filing after it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year n ends on the Sunday nearest August 31 of calendar year n (52 or 53 weeks: three quarters of 12 weeks and a fourth of
16, or 17 in a 53-week year). A quarter is read against the year-ago quarter the same filing prints, whatever the weeks. The method r2
inputs map as follows (retro/README.md, "COST"; decided before any COST model was built or scored):
  - EPS: diluted, before the cumulative effect of an accounting change, each year from the latest 10-K that reports it, and at the
    company's own figure without its listed non-recurring items where it publishes one (the ACN rule);
  - current-FY EPS: the midpoint of a fiscal-year EPS range in numbers ('eps_guide'); with none, the last full year's EPS stands (the
    rollover rule). Words and one-sided bounds ('eps_words') are shown and give no field;
  - forward revenue growth: a fiscal-year net sales growth guide in numbers ('sales_guide_pct'); with none, the latest quarter's net
    sales growth (the LOW, WMT and SHW rule), on the year-ago quarter without the items the company takes out of it;
  - guided margin step: none; the margin signal takes the latest quarter's operating-margin change;
  - dividend: the latest declared rate, from the first filing that states it.
A monthly sales release is no print and no event: the ones inside the earnings releases are not used, the others are not filed.
A quarter whose earnings release is not on EDGAR is a print from the first filing that carries it (the 10-K's quarterly table), with no
comparable-sales figure (n/r, scored at BASE) if that filing gives none.

The kind is DURABLE. The builder refuses events until a theme encoding is decided, and a split the fact sheet does not encode.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with a print, where it is the first
trading day after it (the print's own day if it falls on the week's last trading day and was public before the close).

2010-2013 adds three encodings (decided before any of its dates was built or scored): a special dividend is no rate, only words beside the
rate it was declared under ('special_dividends', the SPGI 2012 rule); a vintage states whether its warehouse count holds Mexico
('warehouses_basis'); and from CLOUD's 2012-10-30 the 'why' quotes both live themes' scopes and the vintage 10-K's own cloud words
('theme_reads', the SBUX rule): CLOUD is scoped to on-premise IT, so the watch list stays empty.

2014-2017 adds three more (decided before any of its dates was built or scored): from ECOMMERCE's 2015-01-01 the vintage 10-K's competition
risk factor puts that theme on the watch list ('events', kind ecommerce_company_acknowledged, the LOW and WMT rule: a factor pair that nets
to zero, the theme signal at 2/4, text only), while the other live themes are named with their scope and the 10-K's own words; Canada and
Other International comparable sales are shown apart from the first release that splits them (Q4 FY15); and a print accepted after the close,
so dated the next trading day, may meet that day's close when it is the week's last (the MU rule).

2018-2021 adds one field and no encoding: words on one quarter ('quarter', with their own 'words_label') leave the text once that quarter's print is out
(the April 2020 cost estimate, a one-sided bound like the July 2008 warning). EV (2020-01-01, its scope names fuel retail) and CRYPTO (2020-10-21) are read on each 10-K in force ('theme_reads')
and stay out of scope, because no 10-K names electric vehicles or crypto; a theme put on the watch list needs the company's own words (the WMT rule).

2022-2026 adds one encoding (decided before any of its dates was built or scored): from the FY2022 10-K the company's own words name the policies for zero-emission
vehicles, so EV joins ECOMMERCE on the watch list ('events', kind ev_company_acknowledged, by the rule above): an entry in the text, with no factor and no signal.
GENAI (2022-11-30, its scope names no retailer) and GLP1 (2023-08-08, no 10-K names the drugs) are read on each 10-K in force ('theme_reads') and stay out of scope.

Usage
  python3 retro/build_cost.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_cost.py --weekly 2009-01-05 2009-12-31
  python3 retro/build_cost.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_cost.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_cost.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_cost.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/COST/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "COST.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "cost_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "COST")
SYMBOL = "COST"
HISTORY_YEARS = 10
LAST_SPLIT = "2000-01-14"          # Yahoo's date of the last split; every per-share fact comes from a filing after it
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "note", "eps_guide", "eps_quote", "sales_guide_pct", "sales_quote", "eps_words", "quarter", "words_label"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"comps": (1, 4, 8, 11), "gross_margin": (-30, -10, 0, 20), "sales": (4, 8, 11, 17), "membership": (6, 9, 13, 21),
                     "op_margin": (-70, -40, 0, 60)}
RULE_T_KEYS = {"comps": 1, "gross_margin": 10, "sales": 1, "membership": 1, "op_margin": 10}       # rounding unit
# the live themes this builder has read for a membership-warehouse retailer (ECOMMERCE to ENERGY_TRANSITION in 2014-2017, EV and CRYPTO in 2018-2021, GENAI and GLP1 in 2022-2026)
THEMES_READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]


def fiscal_year_end(n):
    """The Sunday nearest August 31 of calendar year n."""
    a = dt.date(n, 8, 31)
    return next(d for d in (a + dt.timedelta(days=k) for k in range(-3, 4)) if d.weekday() == 6)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to."""
    d = dt.date.fromisoformat(day)
    return d.year + 1 if d > fiscal_year_end(d.year) else d.year


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    calc = {"comps": lambda r: float(r["comps"]),
            "sales": lambda r: pct(r["prior"]["ns"], r["year"]["ns"]),
            "membership": lambda r: pct(r["prior"]["mf"], r["year"]["mf"]),
            "gross_margin": lambda r: round((r["prior"]["cogs"] / r["prior"]["ns"] - r["year"]["cogs"] / r["year"]["ns"]) * 1e4 + 0.0, 1),
            "op_margin": lambda r: round((r["year"]["op"] / r["year"]["ns"] - r["prior"]["op"] / r["prior"]["ns"]) * 1e4 + 0.0, 1)}
    out = {}
    for k, unit in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, False), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert calc[k](r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        assert n >= 2, (k, "rule T needs at least two annual values")
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        rnd = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (rnd(v[0] - (med - v[0])), rnd(v[0]), rnd(med), rnd(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures and the items the company takes out (they must match)."""
    r = p["raw"]
    u = {k: r[k] + p["adjust"][k] for k in ("ns", "mf", "cogs", "op")}
    v = {k: r[k + "0"] + p["adjust_prior"][k] for k in ("ns", "mf", "cogs", "op")}
    r1, r2 = lambda x: round(x + 0.0, 1), lambda x: round(x + 0.0, 2)
    gm = lambda t: (t["ns"] - t["cogs"]) / t["ns"] * 100
    om = lambda t: t["op"] / t["ns"] * 100
    want = {"sales_b": round(r["ns"] / 1e6, 3), "sales_pct": r1((u["ns"] / v["ns"] - 1) * 100), "sales_pct_reported": r1((r["ns"] / r["ns0"] - 1) * 100),
            "membership_m": round(r["mf"] / 1000, 1), "membership_pct": r1((u["mf"] / v["mf"] - 1) * 100), "gross_margin": r2(gm(u)),
            "gross_margin_bp": r1((gm(u) - gm(v)) * 100), "op_margin": r2(om(u)), "op_margin_bp": r1((om(u) - om(v)) * 100),
            "diluted_shares_m": round(r["shares"] / 1000, 3)}
    for k, x in want.items():
        assert p[k] == x, (p["quarter"], k, p[k], x)
    items = any(p["adjust"].values()) or any(p["adjust_prior"].values())
    assert bool(p["adjust_note"]) == items, (p["quarter"], "an item taken out needs its words, and only then")


def check_guide(g):
    assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
    for k, q in (("eps_guide", "eps_quote"), ("sales_guide_pct", "sales_quote")):
        assert (k in g) == (q in g), (g["doc"], k)
        assert k not in g or g[k][0] <= g[k][1], (g["doc"], k)


def rng(v, usd=False):
    f = (lambda x: "$" + money(x)) if usd else (lambda x: f"{x:+g}%")
    return f(v[0]) if v[0] == v[1] else f"{f(v[0])} to {f(v[1])}"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
             for v in chart.get("events", {}).get("splits", {}).values()}
    if any(s["effective"] <= as_of for s in facts["splits"]) or any(LAST_SPLIT < d <= as_of for d in yahoo):
        sys.exit(f"{as_of}: a split after {LAST_SPLIT} needs its encoding first (the per-share facts published before it)")
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if [e for e in events if e["kind"] not in ("ecommerce_company_acknowledged", "ev_company_acknowledged")]:
        sys.exit(f"{as_of}: the COST builder has no encoding for this kind of event; decide one first")
    for kind in ("distributions", "company_names"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the COST builder has no encoding for {kind}; decide one first")
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    pub_guides = [g for g in facts["guides"] if g["published"] <= as_of]
    for g in pub_guides:
        check_guide(g)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:
        for y, end in v["fiscal_year_ends"].items():      # the year ends the 10-K states must match the rule above
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        for y, s in v["eps_sources"].items():
            assert facts["sources"][s]["published"] > LAST_SPLIT, (y, s, "a per-share figure from before the last split")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 release's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; a year older than the ten stays out
            y = str(a["fy"])
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_comps=a["comps"], prev_fy_warehouses=a["warehouses"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    keep = sorted(reported(h))[-HISTORY_YEARS:]        # the ten fiscal years to the latest one
    trim = lambda d: {y: v for y, v in d.items() if int(y) in keep}
    h.update(eps_normalized=trim(h["eps_normalized"]), revenue_usd_b=trim(h["revenue_usd_b"]), diluted_shares_m=trim(h["diluted_shares_m"]))
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["comps_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    last_fy = max(eps_hist)
    cur_fy = last_fy + 1
    fy_e, fy_e_s, fy_h, fy_now, fy_last = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}", f"FY{last_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── guides for the current fiscal year: each field from the latest guide that states it in numbers ──
    guides = [g for g in pub_guides if g["fy"] == cur_fy]
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, gs = stated("eps_guide"), stated("sales_guide_pct")
    words = [g for g in guides if g.get("eps_words") and (not ge or g["published"] > ge["published"])
             and g.get("quarter") not in {p["quarter"] for p in public}]          # words on one quarter stand until its print
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 4)
        eps_label = f"{fy_e} EPS, guide midpoint ({rng(ge['eps_guide'], usd=True)}, {ge['doc']})"
    else:                                    # no fiscal-year EPS guide in numbers: the last full year's EPS stands (rollover rule)
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS guide in numbers, {fy_last}'s ${money(eps_now)} stands"
    if gs:
        fwd = list(gs["sales_guide_pct"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} net sales guide ({gs['doc']})", f"{fy_now} guide", fy_now
        fwd_kind = "fiscal-year net sales growth guide"
    else:                                    # none in numbers: the latest quarter's growth (LOW, WMT, SHW)
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"no {fy_now} net sales guide in numbers, {latest['quarter']} net sales"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} sales", latest["quarter"]
        fwd_kind = f"no net sales guide in numbers: {latest['quarter']} growth" + (
            f" without the items the company takes out ({latest['sales_pct_reported']:+.1f}% as reported)"
            if latest["sales_pct"] != latest["sales_pct_reported"] else " as reported")
    fy_rev_label = f"{fy_now} net sales guide" if gs else f"{latest['quarter']} net sales growth applied to the year (no {fy_now} net sales guide in numbers)"
    bits = [f"EPS {rng(ge['eps_guide'], usd=True)} ('{ge['eps_quote']}', {ge['doc']})" if ge else f"no {fy_now} EPS guide in numbers"]
    bits += [f"{g.get('words_label', 'EPS words')}, no field: '{g['eps_words']}' ({g['doc']}; {g['note']})" for g in words]
    bits += [f"net sales {rng(gs['sales_guide_pct'])} ('{gs['sales_quote']}', {gs['doc']})" if gs else f"no {fy_now} net sales or margin guide in numbers"]
    if latest.get("warehouse_plan"):
        bits.append(f"openings, display only: '{latest['warehouse_plan']}' ({latest['source']})")
    guide_text = f"{fy_now} guide: " + "; ".join(bits)
    margin_guided = False                    # no margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared rate ──
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    for d in divs:
        assert d["annual"] == round(d["quarterly"] * 4, 3), d
    div = divs[-1]
    dividend = div["annual"]
    dividend_note = f"${div['quarterly']:g} a quarter x4 ('{div['quote']}', {div['source']})"
    specials = [d for d in facts.get("special_dividends", []) if div["published"] <= d["published"] <= as_of]     # no rate: words only
    for d in specials:
        dividend_note += f"; the special dividend of ${d['amount']:.2f} a share ('{d['quote']}', {d['source']}) is not a rate"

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
    window_label = "10-yr"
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

    # ── era-dependent text, from facts only: no disruption theme is live for a membership-warehouse retailer on AS_OF ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of)
    if [k for _, k, _ in live] != THEMES_READ[:len(live)]:
        sys.exit(f"{as_of}: {[k for _, k, _ in live]} live: the COST builder has read {THEMES_READ} alone; decide the others first")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Membership fees are most of the operating\n"
                "  income: a renewal problem would show there first.")
    theme_summary = "no disruption theme has dated evidence"
    why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for a warehouse retailer on this date (OFFSHORE, the one theme live, "
           f"is scoped to '{live[0][2]}'), so the watch list is empty and the electronic commerce competitors its 10-K names stay in these words")
    if len(live) == 2:                       # CLOUD, live from 2012-10-30: out of scope, read on the vintage 10-K's own words
        assert "CLOUD" in h.get("theme_reads", {}), (as_of, "CLOUD is live: the vintage needs its 10-K's cloud reading")
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a warehouse retailer on this date ("
               + "; ".join(f"{k} is scoped to '{sc}'" for _, k, sc in live)
               + f"; Costco sells goods in its warehouses, not IT, and {h['theme_reads']['CLOUD']}), so the watch list is empty and the "
               "internet-based competitors its 10-K names stay in these words")
    if "ECOMMERCE" in [k for _, k, _ in live]:
        # ECOMMERCE, live from 2015-01-01 and scoped to physical retail: the vintage 10-K's competition risk factor puts it on the watch list
        # (company-acknowledged, no market read). The factor pair nets to zero and the theme signal stays at 2/4, so only text changes. The
        # registry's market-pricing event does not name Costco: quoted from its date, it re-files nothing. The other live themes are out of scope
        e = next(e for e in reversed(events) if e["published"] == h["published"] and e["theme"] == "ECOMMERCE")
        ev = next((e for e in events if e["published"] == h["published"] and e["theme"] == "EV"), None)          # from the FY2022 10-K
        reads = h.get("theme_reads", {})
        rest = [(k, sc) for _, k, sc in live if k != "ECOMMERCE" and not (ev and k == "EV")]
        assert all(k in reads for k, _ in rest if k != "OFFSHORE"), (as_of, "a live theme the vintage has not read")
        mp = [x for x in TAXO["themes"]["ECOMMERCE"]["pit_evidence"] if x["date"] <= as_of]
        mp_txt = (f" The theme registry dates the market's pricing of e-commerce to {mp[-1]['date']} ({mp[-1]['event']}), evidence that "
                  "does not name Costco." if mp else "")
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage = "ecommerce"
        watch = [{"theme": "ECOMMERCE", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Costco's own {e['doc']} says '{e['risk_quote']}' At the same time {e['offering']} "
                             f"The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}.{mp_txt} Re-file as DISRUPTION_EXPOSED "
                             "(ECOMMERCE) only if dated evidence shows the market pricing online substitution of Costco's warehouse "
                             "sales specifically.")}]
        factors = [(f"Omni-channel: {e['offering_short']} — Costco sells online itself", 0.2, 0.10),
                   (f"Online competition ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
        sig_name = "E-commerce: net effect on warehouse sales"
        trigger = "Online rivals take members' spending faster than Costco's own online sales grow"
        theme_summary = "e-commerce competition is live and company-acknowledged; no dated evidence ties the multiple to it"
        why = (h["why"] + f"; ECOMMERCE is live (from 2015-01-01, scoped to '{TAXO['themes']['ECOMMERCE']['scope']}') and its competition risk factor "
               "puts it on the watch list: company-acknowledged, with no dated evidence that the market prices it for Costco; the other live "
               "themes are out of scope (" + "; ".join(f"{k} is scoped to '{sc}'" + (f", and {reads[k]}" if k in reads else "") for k, sc in rest)
               + "; Costco sells goods in its warehouses and online, and fuel at its gas stations)")
        if ev:                               # a second watch item, text only: no factor and no signal of its own
            t = TAXO["themes"]["EV"]
            watch.append({"theme": "EV", "status": "live, company-acknowledged; no market read",
                          "reason": (f"Live: scoped to '{t['scope']}', and Costco sells gasoline. Its own {ev['doc']} says '{ev['risk_quote']}' "
                                     "Re-file as DISRUPTION_EXPOSED (EV) only if dated evidence shows the market pricing the loss of fuel sales at Costco specifically.")})
            why += (f"; EV is live (from {t['live_from']}, scoped to '{t['scope']}') and is on the watch list as well, for the gasoline Costco sells, "
                    f"on the {ev['doc']}'s own words, with no dated evidence that the market prices it for Costco")
    cat3 = (f"(3) The {fy_now} EPS guide — {rng(ge['eps_guide'], usd=True)} ({ge['doc']})" if ge else
            f"(3) {fy_now} EPS against {fy_last}'s ${money(eps_now)} — the company gives no fiscal-year EPS guide in numbers")
    cat4 = (f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.1f}bp): "
            "where wages and gasoline profits show first")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:                             # AS_OF's close may meet a print of the day only if it was public before the close
        rt_ = same_day[-1]["release_time"]
        late = "after the close), so dated the next trading day" in rt_          # accepted the evening before
        assert late or "before the open" in rt_ or "during market hours" in rt_, (as_of, rt_)
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the {'open' if late else 'close'})"

    company, exchange = h["company"], h["exchange"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p["extra_sources"]] + [public[i - 1]["source"]]
           + [g["source"] for g in guides] + [div["source"]] + [d["source"] for d in specials])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "CO0", "published": as_of, "title": "Yahoo Finance daily prices, COST and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/COST/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "published", "weeks", "sales_b", "sales_pct", "comps_pct", "membership_m", "membership_pct", "gross_margin",
                   "gross_margin_bp", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    L = latest
    vol_bits = []
    if L["comps_pct"] is None:
        vol_bits.append(f"Comparable sales: n/r for the quarter ({L['note']})")
    else:
        abroad = (f"international {L['comps_intl']:+g}%" if L["comps_intl"] is not None else
                  f"Canada {L['comps_ca']:+g}%, other international {L['comps_oi']:+g}%")
        vol_bits.append(f"Comparable sales: U.S. {L['comps_us']:+g}%, {abroad}, total company {L['comps_pct']:+g}%"
                        + (f" ({L['comps_ex']})" if L.get("comps_ex") else ""))
    if L.get("warehouses"):
        vol_bits.append(f"{L['warehouses']} warehouses at the release, Mexico included")
    if L["adjust_note"]:
        vol_bits.append(f"growth and margins on {L['adjust_note']}" + (f"; net sales {L['sales_pct_reported']:+.1f}% as reported"
                                                                     if L["sales_pct"] != L["sales_pct_reported"] else ""))
    vol_bits.append(f"EPS {L['eps_note']}")
    if L["note"] and L["comps_pct"] is not None:
        vol_bits.append(L["note"])
    wh_txt = (f"{h['prev_fy_warehouses']} warehouses at the year's end ({h.get('warehouses_basis', 'Mexico excluded')})" if h["prev_fy_warehouses"] else
              f"{L['warehouses']} warehouses at the release (Mexico included)")
    fy_rev_b = rev[last_fy] * (1 + sum(fwd) / 2 / 100)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
COST Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: COST)  ·  {h["business_line"]}
Generated by retro/build_cost.py from retro/facts/COST.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "COST"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); membership-warehouse signals with "
               "Costco's rule-T thresholds; fiscal years ending on the Sunday nearest August 31")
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's split-adjusted close x{fx:g})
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({L["source"]}, published {L["published"]}) and {fy_now} guide ──
LATEST          = {R({k: L[k] for k in latest_keys})}
PREV_COMPS      = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {L["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(L["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}% on comparable sales {h['prev_fy_comps']:+g}%, {wh_txt}; {L['quarter'].split()[0]} membership fees {L['membership_pct']:+.1f}%")}
BALANCE_TEXT    = {R(f"Balance sheet ({h['published_note']}): cash and short-term investments ${h['cash_b']:.2f}B, long-term debt ${h['debt_b']:.2f}B, free cash flow ${h['fcf_b']:.2f}B ({h['fcf_note']}), dividend ${dividend:.2f} a year")}
VOLUMES_TEXT    = {R("; ".join(vol_bits))}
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
    return tag, L["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/COST)")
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
        print(f"{d}  {tag:<50}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
