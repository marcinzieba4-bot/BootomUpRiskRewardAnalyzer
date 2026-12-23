#!/usr/bin/env python3
"""
Build SLB retrospective models from the dated fact sheet (retro/facts/SLB.json).

The SLB sibling of build_bkr.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with
Schlumberger's own oilfield services signals (retro/templates/slb_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, words and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's series is adjusted for the 2-for-1 split of
     2006-04-10, before every date built, so the close is the price as traded and the ten-year window is on one share basis (the
     fact sheet halves every per-share figure printed before the split). The days before the spin-off of the offshore drilling
     business (Sedco Forex) at the end of 1999 are priced as traded, with that business (the SO Mirant reading),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any SLB model was built; retro/README.md, "SLB"):
  - EPS: diluted EPS from continuing operations, before charges and credits where the company published that figure on the same
    continuing operations as the 10-K (2003 on; the ACN and BKR rule), GAAP for the years before,
  - current-FY EPS: the last full year's (the rollover rule): no filing guides EPS, revenue or a margin in numbers,
  - forward revenue growth: the latest quarter's total revenue growth, as reported (the UNP, XOM and BKR rule),
  - guided margin step: none; the margin signal uses the latest quarter's change,
  - the outlook sentence, the capital expenditure figure and the December 2008 profit statement are words, display only.
The kind is CYCLICAL on the 10-K's own words. OFFSHORE, the one live theme of 2008-2009, is scoped to IT services; any other live
theme, any event, change of name or split is refused until its encoding is decided. CLOUD (live 2012-10-30) has its reading in the vintage.

2010-2013 (retro/README.md, "SLB 2010-2013"; no earlier model changes):
  - from Q1 2011 Oilfield Services is the three product groups with the former Smith businesses and WesternGeco; a print then carries the
    year-ago areas as amounts (na_prior_m, intl_prior_m) instead of the release's stated growth. 'area_update' replaces them from its own date,
  - a Q4 print may restate an earlier year ('restates', the XOM and BKR encoding): its EPS and revenue replace the vintage's from the release,
  - acquired revenue stays in growth as published (the BKR rule); the words on the mergers are display only; from Q2 2016 the
    Cameron Group is the fourth product group, inside Oilfield Services as the model uses the name,
  - one filing guides the next quarter's revenue in numbers (the 8-K of 2016-04-12, for Q1 2016: 'revenue_guide'); until that
    quarter's release BASE and the growth factor take its growth on the year-ago quarter (method r2's own rule).

2018-2021 (retro/README.md, "SLB 2018-2021"; no earlier model changes):
  - the groups are the four product groups to the Q3 2020 release and the four Divisions from the Q4 2020 one; both add to revenue and to one
    pretax segment operating income, so Oilfield Services keeps its meaning,
  - businesses sold (OneStim, Drilling Tools) or put into a joint venture (Sensia) leave growth as published; the words are display only,
  - a statement in words filed on the day of a release is shown with it (the change of chief executive, 2019-07-19).

2022-2026 (retro/README.md, "SLB 2022-2026"; no earlier model changes):
  - the change of name to SLB Limited ('company_names', the ACN encoding) applies from the filing that says it has taken effect,
  - from the Q3 2025 release Digital stands alone and 'All Other' holds the rest of Digital & Integration; the sum is unchanged,
  - a one-sided bound ('full-year revenue of at least $27 billion') and a range for one quarter's segment margin set no field ('bound_note'),
  - acquired revenue (the Aker subsea business, ChampionX) stays in growth as published, like Smith and Cameron.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day; every release of 2007-2013 came before the open on
that day (a Friday, or 2011-04-21, the Thursday before Good Friday), so it meets its close. From Q2 2014 to Q3 2016 the releases came
after a Thursday's close and count from the Friday; from Q4 2016 on they come before the open again.

Usage
  python3 retro/build_slb.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_slb.py --weekly 2010-01-01 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_slb.py --weekly 2014-01-01 2017-12-31      # 209 dates, 2014-01-03 .. 2017-12-29
  python3 retro/build_slb.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_slb.py --weekly 2022-01-01 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_slb.py 2008-01-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SLB/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "SLB.json")
ENGINE = os.path.join(HERE, "templates", "slb_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SLB")
SYMBOL = "SLB"
SPLIT = "2006-04-10"            # Yahoo's last split; the per-share figures printed before it are halved in the fact sheet
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"na_rev": (-80, -30, 20, 49), "intl_rev": (-57, -22, 13, 30), "revenue": (-58, -22, 15, 34),
                     "ofs_margin": (-1500, -620, 260, 530), "pretax_margin": (-1270, -500, 270, 640)}
RULE_T_UNITS = {"na_rev": 1, "intl_rev": 1, "revenue": 1, "ofs_margin": 10, "pretax_margin": 10}
RAW_KEYS_AREAS = {k + s for k in ("rev", "cogs", "ptx", "pt_gaap", "ofs", "ofs_inc", "na") for s in ("_m", "_prior_m")} | {"intl_prior_m"}   # from Q1 2011
RAW_KEYS = {k + s for k in ("rev", "cogs", "ptx", "pt_gaap", "ofs", "wg", "ofs_inc", "wg_inc") for s in ("_m", "_prior_m")} | {"na_m", "na_yoy_pct"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "na_pct", "intl_pct",
              "gross_margin", "gross_margin_bp", "ofs_margin", "ofs_margin_bp", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior",
              "eps_gaap", "eps_gaap_prior", "charges_note", "na_quote", "areas_note", "diluted_shares_m", "net_debt_m", "net_debt_date",
              "capex_quote", "outlook", "buyback_quote", "next_print", "fy_actual", "segments_note", "deal_note", "areas_basis", "area_update",
              "year_ago_sources", "bound_note"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "sales_growth", "pretax_margin",
            "pretax_margin_note", "tax_rate", "tax_note", "groups", "groups_basis"}
RESTATE_KEYS = {"eps_normalized", "eps_gaap", "revenue_usd_b", "note"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "display"}
REVENUE_GUIDE_KEYS = {"quarter", "revenue_m", "prior_m", "prior_source"}
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
whole = lambda v: float(math.floor(v + 0.5))
usd = lambda t, v: f"${t}" if v >= 0 else f"$({t.lstrip('-')})"      # a loss per share as the filings print it


def num_lit(t, as_of):
    """A number's text, with a digit separator where its decimals read as a calendar year after AS_OF's (0.2076: 0.207_6), so that the year
    scan sees no false one."""
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d+\.(19|20)\d\d", t) and t[-4:] > as_of[:4] else t


def rule_t(rt):
    """Rule T thresholds from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            x = r["x"]
            v = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
            assert v == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        f = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (f(2 * v[0] - med), f(v[0]), f(med), f(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def as_public(p, as_of):
    """A print as its filings stood on AS_OF: the year-ago areas a later 10-Q gives as reported replace the pro forma ones from its own date."""
    u = p.get("area_update")
    p = {k: v for k, v in p.items() if k != "area_update"}
    if not u or u["published"] > as_of:
        return p
    assert set(u) == {"published", "source", "na_prior_m", "intl_prior_m"}, (p["quarter"], "area_update")
    r = {**p["raw"], "na_prior_m": u["na_prior_m"], "intl_prior_m": u["intl_prior_m"]}
    return {**p, "raw": r, "na_pct": whole((r["na_m"] / r["na_prior_m"] - 1) * 100), "intl_pct": whole(((r["ofs_m"] - r["na_m"]) / r["intl_prior_m"] - 1) * 100),
            "areas_basis": f"the year-ago areas are as reported in the 10-Q of {u['published']}", "year_ago_sources": [p["year_ago_sources"][0], u["source"]]}


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    areas = "na_prior_m" in r
    keys = RAW_KEYS_AREAS if areas else RAW_KEYS
    assert set(r) == keys, (p["quarter"], sorted(set(r) ^ keys), "a raw field with no encoding yet")
    m = lambda a, b, s: r[a + s] / r[b + s]
    d = lambda a, b: round((m(a, b, "_m") - m(a, b, "_prior_m")) * 1e4 + 0.0, 1)
    gm = lambda s: 1 - m("cogs", "rev", s)
    if areas:                                      # the year-ago areas as amounts; whole percents as before
        na, intl = (r["na_m"] / r["na_prior_m"] - 1) * 100, ((r["ofs_m"] - r["na_m"]) / r["intl_prior_m"] - 1) * 100
    # outside North America: Oilfield Services less North America, the year-ago quarter from the release's stated growth; whole percent
    else:
        na, intl = r["na_yoy_pct"], ((r["ofs_m"] - r["na_m"]) / (r["ofs_prior_m"] - r["na_m"] / (1 + r["na_yoy_pct"] / 100)) - 1) * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "na_pct": whole(na),
            "intl_pct": float(math.floor(intl + 0.5)), "gross_margin": round(gm("_m") * 100, 2),
            "gross_margin_bp": round((gm("_m") - gm("_prior_m")) * 1e4 + 0.0, 1), "ofs_margin": round(m("ofs_inc", "ofs", "_m") * 100, 2),
            "ofs_margin_bp": d("ofs_inc", "ofs"), "pretax_margin": round(m("ptx", "rev", "_m") * 100, 2), "pretax_margin_bp": d("ptx", "rev")}
    for k, v in want.items():
        assert abs(p[k] - v) < 0.051 if k.endswith("_bp") else abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        assert all(set(x) == RESTATE_KEYS for x in p["fy_actual"].get("restates", {}).values()), (p["quarter"], "restates")
        assert p["q"] == 4 and set(p["fy_actual"]) - {"restates", "shares_note"} == FYA_KEYS and p["fy_actual"]["fy"] == p["fy"], (p["quarter"], "fy_actual")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert as_of >= SPLIT and retro_tool.split_factor(chart, as_of) == 1.0 and not [x for x in facts["splits"] if x["published"] <= as_of], \
        "a split needs its encoding first"
    px = raw
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [as_public(p, as_of) for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    assert not [x for x in facts["events"] if x["published"] <= as_of], "an event needs its encoding first"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]
    for k in ("eps", "shares"):                    # the split: every figure printed before it is converted once, every later one not at all
        for y, d in h[f"{k}_detail"].items():
            f = d["divided_by"] if k == "eps" else d["times"]
            assert f == (2 if facts["sources"][d["source"]]["published"] < SPLIT else 1), (k, y, "split basis")
            v = d["printed"] / f if k == "eps" else d["printed_m"] * f
            assert abs(v - h["eps_normalized" if k == "eps" else "diluted_shares_m"][y]) < 1e-4, (k, y, "differs from its printed figure")
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the history from its release to the next 10-K; the ten fiscal years to the latest one stay
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        assert p["q"] != 4 or a, (p["quarter"], "a Q4 print needs its full-year actuals")
        if a and a["fy"] > max(reported(h)):       # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                d = {**h[k], y: a[k]}
                h[k] = {yy: d[yy] for yy in sorted(d, key=int)[-10:]}
            for yy, x in a.get("restates", {}).items():        # an earlier year on the release's basis, from the release on
                for k in ("eps_normalized", "revenue_usd_b"):
                    h[k] = {**h[k], yy: x[k]}
                h["normalization"] += f"; {x['note']}"
            h.update(shares_note=a.get("shares_note", ""), fy_label=a["fy_label"], prev_fy_sales_growth=a["sales_growth"], prev_fy_pretax_margin=a["pretax_margin"],
                     prev_fy_pretax_margin_note=a["pretax_margin_note"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"],
                     normalization=f'{h["normalization"]}; {y} ${money(a["eps_normalized"])} before charges and credits, {usd(money(a["eps_gaap"]), a["eps_gaap"])} with them',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["na_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    last_fy = max(eps_hist)
    cur_fy = last_fy + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (latest['q'] == 4)}"

    # ── no guide in numbers: the last full year's EPS stands, and BASE takes the latest quarter's revenue growth ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} before charges and credits stands"
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short = f"no {next_q} revenue guide, {latest['quarter']} revenue as reported", f"{latest['quarter'][:2]} revenue"
    gs = [g for g in facts["guides"] if g["published"] <= as_of]
    for g in gs:
        assert set(g) - {"revenue_guide", "bound_note"} == GUIDE_KEYS and set(g.get("revenue_guide", REVENUE_GUIDE_KEYS)) == REVENUE_GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    gs = [g for g in gs if g["published"] >= latest["published"]]         # a statement in words from the day of the latest release on, display only
    guide_text = (f"{fy_now}: no EPS, revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); the {latest['quarter']} "
                  f"release's outlook, in words, display only: '{latest['outlook']}'"
                  + (f" ({latest['bound_note']}, so it sets nothing)" if "bound_note" in latest else "")
                  + "".join(f"; the {g['doc']}, in words, display only: '{g['display']}'" + (f" ({g['bound_note']}, so it sets nothing)" if "bound_note" in g else "") for g in gs))
    fwd_note = "no revenue guide: the latest quarter's revenue growth, as reported"
    gq = [g for g in gs if g.get("revenue_guide", {}).get("quarter") == next_q]
    if gq:                                         # the next quarter's revenue guided in numbers, against the year-ago quarter's release
        x, doc = gq[-1]["revenue_guide"], gq[-1]["doc"]
        fwd = [pct(x["prior_m"], x["revenue_m"])] * 2
        fwd_label, fwd_short = f"{next_q} revenue guide of about ${x['revenue_m'] / 1000:.1f}B against the year-ago ${x['prior_m'] / 1000:.2f}B", f"{next_q[:2]} revenue guide"
        fwd_note = f"the {next_q} revenue guide ({gq[-1]['source']}) against the year-ago quarter's release ({x['prior_source']})"
        guide_text = (f"{fy_now}: no EPS or margin guide in numbers; {next_q} revenue of about ${x['revenue_m'] / 1000:.1f}B, {fwd[0]:+.1f}% on the year-ago quarter (BASE takes it), the "
                      f"{doc}: '{gq[-1]['display']}'; the {latest['quarter']} release's outlook, in words, display only: '{latest['outlook']}'"
                      + "".join(f"; the {g['doc']}, in words, display only: '{g['display']}'" for g in gs if g is not gq[-1]))
        a, b = "no revenue or EPS guide to read it against", "the revenue guide is for the total only, and there is no EPS guide"
        assert engine.count(a) == 1
        engine = engine.replace(a, b)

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
    fy = lambda d: min(int(d[:4]), cur_fy)         # a day past the last reported year keeps the current year's EPS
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

    # ── era-dependent text: no disruption theme in scope for an oilfield services company ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Schlumberger's own filings first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers oilfield services on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    r_ = latest["raw"]
    chg = "" if latest["charges_note"].startswith("no charges") else f"; with charges and credits " + " vs ".join(usd(f"{latest[k]:.2f}", latest[k]) for k in ("eps_gaap", "eps_gaap_prior"))
    if "wg_m" not in r_:
        activity = (f"Activity: Oilfield Services revenue ${r_['ofs_m']:,.0f}M vs ${r_['ofs_prior_m']:,.0f}M ({latest['areas_note']}); {latest['segments_note']}"
                    f"; charges: {latest['charges_note']}{chg}; gross margin with any charges {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")
    else:
        activity = (f"Activity: Oilfield Services revenue ${r_['ofs_m']:,.0f}M vs ${r_['ofs_prior_m']:,.0f}M ({latest['areas_note']}); WesternGeco ${r_['wg_m']:,.0f}M vs "
                    f"${r_['wg_prior_m']:,.0f}M, its pretax income ${r_['wg_inc_m']:,.0f}M vs ${r_['wg_inc_prior_m']:,.0f}M; charges: {latest['charges_note']}{chg}; "
                    f"gross margin with any charges {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)"
                    + (f"; {latest['segments_note']}" if "segments_note" in latest else ""))
    activity += "".join(f"; {latest[k]}" for k in ("areas_basis",) if k in latest) + (f"; '{latest['deal_note'].rstrip('.')}'" if "deal_note" in latest else "")
    bought = f"'{latest['buyback_quote'].rstrip('.')}'" if latest["buyback_quote"] else f"the {latest['quarter']} release names no share repurchase"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        evening = "after the close: counted from the next trading day" in same_day[-1]["release_time"]
        assert evening or "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day after the {same_day[-1]['quarter']} print)" if evening else f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    exchange = h["exchange"]
    # a change of company name filed after the vintage (SLB Limited replaced Schlumberger Limited on 2025-10-07)
    assert all(set(n) == {"published", "name", "source"} for n in facts["company_names"]), "company_names"
    renames = [n for n in facts["company_names"] if h["published"] < n["published"] <= as_of]
    company = renames[-1]["name"] if renames else h["company"]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"], d_["source"]] + [g["source"] for g in gs] + [g["revenue_guide"]["prior_source"] for g in gq] + latest.get("year_ago_sources", []) + [n["source"] for n in renames]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {h['symbol']}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "sales_b", "sales_pct", "na_pct", "intl_pct", "ofs_margin", "ofs_margin_bp",
                                     "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
SLB Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {h["symbol"]})  ·  {h["business_line"]}
Generated by retro/build_slb.py from retro/facts/SLB.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{h["symbol"]}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); oilfield services signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "CYCLICAL",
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
REVENUE_HIST  = {R(rev)}   # revenue, USD bn
SHARES_HIST   = {R(shares)}   # average diluted shares, millions, on the share basis after the 2006 split{"; " + h["shares_note"] if h.get("shares_note") else ""}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pretax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = PREV_FY_MARGIN
TAX_RATE      = {num_lit(str(h["tax_rate"]), as_of)}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {d_["note"]} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pretax margin change"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_NA         = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(latest["quarter"])}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(f"{fwd_label}, applied to the year")}
SHARES_DIL_B    = {num_lit(f"{latest['diluted_shares_m'] / 1000:.4f}", as_of)}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, " + ", ".join(f"{n} {g:+.1f}%" if g is not None else f"{n} new" for n, _, g in h["groups"]) + f"; {latest['quarter'].split()[0]} Oilfield Services margin {latest['ofs_margin']:.2f}% ({latest['ofs_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"Net debt ${latest['net_debt_m'] / 1000:.2f}B at {latest['net_debt_date']} (the release's own measure), dividend ${dividend:.2f} a year")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a dividend of ${dividend:.2f} a year; {bought}")}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live theme covers oilfield services"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = "Demand follows\\n  the oil and gas industry's expenditures, by the company's own account."
CATALYST_3      = {R(f"(3) A {fy_now} guide — none in numbers; the {latest['quarter']} outlook: '{latest['outlook'].rstrip('.')}'")}
CATALYST_4      = {R(f"(4) Capital expenditures — '{latest['capex_quote'].rstrip('.')}'")}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SLB)")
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
