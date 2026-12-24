#!/usr/bin/env python3
"""
Build LIN retrospective models from the dated fact sheet (retro/facts/LIN.json).

LIN is the series key (the folder, TICKER and Yahoo's symbol). To 2018-10-30 the company is Praxair, Inc., NYSE: PX (CIK 884905), and
from 2018-10-31 its successor Linde plc, NYSE: LIN (CIK 1707925), one share for one; every model prints the name and symbol of its date. The MMM sibling for an industrial gas company: the same frozen rules (retro method r2), the
same weekly dates and the same market statistics, with Praxair's own signals and rule-T thresholds (retro/templates/
lin_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded; the two-for-one split of December 2003 lies
     inside the P/E window, so the per-share facts published before it are halved (on_basis of build_unp.py) and Yahoo's prices before
     it are already on the post-split basis,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "LIN"; decided before any LIN model was built or scored):
  - EPS: diluted EPS before the cumulative effects, each year from the latest filing that reports it, at the company's figure excluding
    only one-offs where a filing prints it (the ACN rule), as reported otherwise; no year is excluded;
  - current-FY EPS: the midpoint of the latest EPS range for the year, on the basis the release guides (excluding the named charges);
    with none, the last full year's EPS stands (the rollover rule);
  - forward revenue growth: no next-quarter sales guide, so the fiscal-year sales guide: the year-over-year growth range as published
    (2007, 2008), or the range in dollars read as growth on the last full year's sales (2009; the UNH, LLY and HON rule); with none,
    the latest quarter's sales growth without currency (the LLY rule; 2016 and 2017), or where that quarter's filings give none, the
    latest quarter's that do (Q4 2016);
  - no operating margin guide, so no guided step; the next quarter's EPS guide is display only;
  - dividend: the quarterly rate each 10-K states as declared in January, or a later declaration in a release's own 8-K (the OKE rule;
    the fourth quarter of 2011).
From 2010 (retro/README.md, "LIN 2010-2013"): where the release's statement stops giving the currency effect in dollars (from the first
quarter of 2012), the same day's 10-Q gives it in whole percent (fx_pct, fx_source); a quarter with neither has no sales growth without
currency (lc_pct None, scored at BASE, printed "n/r").
A Q4 print's full-year actuals extend the history from the release until the 10-K (the rollover rule). The kind is DURABLE: the 10-Ks
call some customers' businesses cyclical, not Praxair's own (the MU, CAT and MMM rule). No disruption theme in taxonomy_eras.json is
live for an industrial gas company in 2008-2026 (OFFSHORE is scoped to IT services; CLOUD, from 2012-10-30, to IT vendors; ECOMMERCE,
STREAMING and ENERGY_TRANSITION, live in 2015, are read on each 10-K's own words, 'theme_reads'; the 'why' says so from each live date),
so the builder refuses events and any other live theme until an encoding is decided. The combination with Linde AG is
text only while pending ('pending_deals', the EXC and D encoding): the latest step public on AS_OF, in the 'why'.
From 2018 (retro/README.md, "LIN 2018-2021"):
  - the close of 2018-10-31: 'company_names' and 'listings' change the name and symbol, the pending text stops, and 'completed_deals' says whose
    figures the model holds until Linde plc's first 10-K. Praxair is the accounting acquirer, so its history continues as Linde plc's;
  - FY2018 is excluded from the EPS history ('eps_excluded', the NKE and AVGO FY2018 encoding): one-off benefits exceed its EPS without them;
  - Linde plc's adjusted figures also leave out recurring purchase accounting, so its years are as reported and its adjusted EPS ranges
    ('adj_eps_guide') are display only: the last full year's EPS in the history stands (the rollover rule);
  - a print's 'basis': 2019's compares both quarters on the company's pro forma basis, the others as reported; the signals' names say which. The
    fourth quarter of 2018 comes from the FY2018 10-K and has no comparable year-ago quarter: every change is n/r, scored at BASE;
  - EV and CRYPTO, live in 2020, are read on each 10-K's own words like the themes before them.
From 2022 (retro/README.md, "LIN 2022-2026"): as reported in both quarters throughout; the holding company of 2023-03-01 keeps the name and symbol
('completed_deals' says so until the next 10-K) and the listing moves to Nasdaq on 2023-11-07 ('listings'); GENAI and GLP1 are read like the others.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it (a release on a Friday, both of them before the open, dates its own day).

Usage
  python3 retro/build_lin.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_lin.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_lin.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_lin.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_lin.py --weekly 2022-01-01 2026-12-18
  python3 retro/build_lin.py 2008-01-24
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/LIN/20*/ --no-index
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
from build_unp import money, on_basis, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "LIN.json")
ENGINE = os.path.join(HERE, "templates", "lin_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "LIN")
SYMBOL = "LIN"        # the series key and Yahoo's symbol; the models print the listing's own symbol
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"lc": (-3, 2, 7, 14), "eps": (-52, -17, 18, 26), "sales": (-16, -4, 8, 17), "op_margin": (-340, -160, 20, 140),
                     "roc": (-330, -160, 10, 180)}
READ_THEMES = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]   # live by 2026-12-18, in this order
RULE_T_KEYS = {"lc": (1, False), "eps": (1, False), "sales": (1, False), "op_margin": (10, False), "roc": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "lc_pct",
              "op_margin", "op_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "roc", "roc_bp", "diluted_shares_m", "rows", "next_print",
              "note", "fy_actual", "fx_source", "basis", "tables_source", "note_before_10q"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "eps_guide_note", "rev_guide_pct", "rev_guide_usd_b", "rev_note",
              "q_eps_guide", "adj_eps_guide"}
BASIS_NAMES = {"as reported": "reported", "pro forma": "pro forma"}     # (LIN 2018-2021) a print's basis, as the signals name it


def fiscal_year_end(n):
    """Praxair's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "lc":
        if "stated_pct" in r:
            return r["stated_pct"]
        a0, a1 = r["sales_m"]
        if "currency_m" in r:                       # the currency effect in dollars
            return round(((a1 - r["currency_m"]) / a0 - 1) * 100, 2)
        return round(round((a1 / a0 - 1) * 100 + 0.0, 2) - r["currency_pct"], 2)
    if k in ("eps", "sales"):
        a0, a1 = r["eps" if k == "eps" else "sales_m"]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    m0, m1 = r["margin_pct" if k == "op_margin" else "roc_pct"]
    return round((m1 - m0) * 100 + 0.0, 1)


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


def lc_of(r):
    """A quarter's sales growth without currency: from the effect in dollars (the release's note), as the release states it, or the whole
    percent the quarter's 10-Q tabulates; None where no filing public with the print gives either."""
    if r.get("fx_m") is not None:
        return round(((r["rev_m"] - r["fx_m"]) / r["rev_prior_m"] - 1) * 100 + 0.0, 1)
    if "lc_stated" in r:                           # the growth itself, as a fourth quarter's own release states it (whole percent)
        return float(r["lc_stated"])
    if "fx_pct" in r:
        return round(round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1) - r["fx_pct"], 1)
    return None


def basis_engine(engine, basis, prior):
    """(LIN 2018-2021) the engine text for a print on Linde plc's figures: the same rules; the signals' names and comments say the basis, and
    a figure no filing gives prints n/r."""
    name = BASIS_NAMES[basis]
    words = {"as reported": "the figures as reported, both quarters from one filing",
             "pro forma": "the company's pro forma figures, both quarters from one filing"}[basis]
    if not prior:
        words = "the figures as reported, with no year-ago quarter on the same basis in the filing"
    for a, b, n in (
            ("# Sibling of mmm_engine.py.tmpl for Praxair, Inc. (NYSE: PX): rules", "# Sibling of mmm_engine.py.tmpl for Praxair, Inc., now Linde plc: rules", 1),
            ("# return on capital, the company's adjusted figures) and the report wording differ.",
             f"# return on capital; {words}) and the report wording differ.", 1),
            ("diluted EPS and the operating margin at the company's adjusted figures where the release", "diluted EPS and the operating margin on", 1),
            ("# gives them (the ACN rule; as reported in a quarter with no item) and the after-tax return on capital the release prints",
             f"# {words} (the adjusted ones also leave out recurring purchase accounting), and the after-tax return on capital on reported profit", 1),
            ('"EPS growth (adjusted)"', f'"EPS growth ({name})"', 1), ('"Op. margin chg (adjusted)"', f'"Op. margin chg ({name})"', 1),
            ('    return f"${v:.2f}" if v >= 0 else', '    return "n/r" if v is None else f"${v:.2f}" if v >= 0 else', 1),
            ("sales ${L['sales_b']:.2f}B {L['sales_pct']:+.1f}%; without", "sales ${L['sales_b']:.2f}B {_now(L['sales_pct'], '%')}; without", 1),
            ("return on capital {L['roc']:.1f}% (", "return on capital {_level(L['roc'])} (", 1),
            ("{L['op_margin']:.2f}% ({L['op_margin_bp']:+.1f}bp); EPS", "{L['op_margin']:.2f}% ({_now(L['op_margin_bp'], 'bp')}); EPS", 1),
            ("the company's adjusted figures where given", words, 1),
            ("({L['sales_pct']:+.1f}% now)", "({_now(L['sales_pct'], '%')} now)", 1),
            ("return on capital ({L['roc']:.1f}% now)", "return on capital ({_level(L['roc'])} now)", 1),
            ("operating {L['op_margin_bp']:+.1f}bp in {L['quarter']} (adjusted)", "operating {_now(L['op_margin_bp'], 'bp')} in {L['quarter']} (" + name + ")", 1),
            ("(adjusted) in {L['quarter']}", f"({name}) in {{L['quarter']}}", 1),
            ("def _usd(v):", 'def _level(v):\n    return "n/r" if v is None else f"{v:.1f}%"\n\ndef _usd(v):', 1)):
        assert engine.count(a) == n, (a, engine.count(a), "the engine text this basis changes")
        engine = engine.replace(a, b)
    return engine


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    # a year-ago figure no filing gives on the quarter's basis is None, and so is the change (LIN 2018-2021)
    m, m0 = round(r["oi_m"] / r["rev_m"] * 100, 2), None if r["oi_prior_m"] is None else round(r["oi_prior_m"] / r["rev_prior_m"] * 100, 2)
    g = lambda a, b: None if a is None else round((b / a - 1) * 100 + 0.0, 1)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "lc_pct": lc_of(r), "op_margin": m, "op_margin_bp": None if m0 is None else round((m - m0) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g(r["eps_q_prior"], r["eps_q"]), "roc": r["roc"],
            "roc_bp": None if r["roc_prior"] is None else round((r["roc"] - r["roc_prior"]) * 100 + 0.0, 1), "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert p.get("basis", "as reported") in BASIS_NAMES, (p["quarter"], "an unknown basis")
    assert ("fx_source" in p) == ("fx_pct" in r), (p["quarter"], "a currency effect in percent names its source")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert not {d for d in yahoo if d > as_of}, (as_of, "a Yahoo factor after AS_OF needs its encoding first")
    # a split record must sit on a split date of the price data (its ratio checked once effective; on_basis applies it from then),
    # and every split of the price data inside the window needs one (the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    assert {d for d in yahoo if minus_years(as_of, 10) < d <= as_of} <= {s["effective"] for s in facts["splits"]}, (as_of, "an unencoded "
                                                                                                                   "split")
    px = raw                                       # no factor after the range: Yahoo's close is the price as traded
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
    assert {n["name"] for n in facts["company_names"] if n["published"] <= as_of} <= {"Linde plc"}, "a change of company name needs its encoding first"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    # (LIN 2018-2021) a 10-Q filed after its release's day gives the currency effect only once it is public
    late = lambda p: "fx_source" in p and facts["sources"][p["fx_source"]]["published"] > as_of
    facts = {**facts, "prints": [{**{k: v for k, v in p.items() if k != "fx_source"}, "lc_pct": None, "note": p.get("note_before_10q", p["note"])} if late(p) else p for p in facts["prints"]]}
    # (LIN 2022-2026) and its note then quotes nothing of that 10-Q; a print with no such note may not meet a day before its 10-Q
    assert not any("note_before_10q" not in p for p in facts["prints"] if p["published"] <= as_of and "fx_pct" in p["raw"] and "fx_source" not in p), as_of
    # the shared split helper divides every print's year-ago EPS; one with none gets a NaN there and None after (the NKE pattern)
    facts = {**facts, "prints": [{**p, "eps_q_prior": math.nan} if p["eps_q_prior"] is None else p for p in facts["prints"]]}
    facts, split_ids = on_basis(facts, as_of)
    for p in facts["prints"]:
        p["eps_q_prior"] = None if math.isnan(p["eps_q_prior"]) else p["eps_q_prior"]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    window_splits = [s for s in facts["splits"] if s["effective"] > minus_years(as_of, 10) and s["effective"] <= as_of]
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # a year excluded from the EPS history ('eps_excluded': a distorted year with no published figure without its one-offs) is still reported
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the LIN builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                       # the 10-K vintage, once out, wins
            y, sid = str(a["fy"]), p["source"]
            h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]}, fy_label=a["fy_label"],
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}', prev_fy_op_margin=a["op_margin"],
                     prev_fy_op_margin_note=f'{a["fy_label"]} operating profit on sales, the company\'s adjusted figure where given ({sid})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_sales_growth=a["sales_growth"], prev_fy_lc_growth=a["lc_growth"],
                     tax_rate=a["tax_rate"], growth_basis=a.get("growth_basis"), extended=f', {a["fy_label"]} from {sid} ({p["published"]})')
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_lc = (public[i - 1]["lc_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    last_fy = max(eps_hist)                            # the last full year in the history: cur_fy - 1 unless that year is excluded
    cur_fy = max(reported(h)) + 1
    gap = "".join(f" (FY{y % 100:02d} is excluded)" for y in range(last_fy + 1, cur_fy))
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it (the WMT rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    stated = lambda *k: next((g for g in reversed(guides) if any(x in g for x in k)), None)
    ge, gr, gq = stated("eps_guide"), stated("rev_guide_pct", "rev_guide_usd_b"), stated("q_eps_guide")
    ga = stated("adj_eps_guide")                       # (LIN 2018-2021) an adjusted range that leaves out recurring costs: display only
    adj_fig = f"${money(ga['adj_eps_guide'][0])}-{money(ga['adj_eps_guide'][1])}" if ga else None
    if ge:
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        eps_fig = f"${money(lo)}" if lo == hi else f"${money(lo)}-{money(hi)}"
        eps_label = f"{fy_e}: the {ge['doc']}'s {eps_fig} a diluted share ({ge['eps_guide_note']})" + \
                    ("" if lo == hi else f", midpoint = ${money(eps_now)}")
    else:
        eps_now, eps_fig = eps_hist[last_fy], None
        eps_label = f"{fy_e}: no EPS range for the year yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands{gap}"
        if ga:
            eps_label = (f"{fy_e}: no EPS range on the history's basis (the {ga['doc']}'s {adj_fig} is adjusted and also leaves out the merger's purchase "
                         f"accounting), FY{last_fy % 100:02d}'s ${money(eps_now)} stands{gap}")
    if gr:
        note = f"; {gr['rev_note']}" if "rev_note" in gr else ""
        if "rev_guide_usd_b" in gr:                    # a fiscal-year sales range in dollars, read as growth
            d_lo, d_hi = gr["rev_guide_usd_b"]
            fwd = [round((d_lo / last_rev - 1) * 100, 2), round((d_hi / last_rev - 1) * 100, 2)]
            rev_fig = f"${d_lo:g}B" if d_lo == d_hi else f"${d_lo:g}-{d_hi:g}B"
            fwd_kind = (f"{fy_now} sales guide {rev_fig} ({gr['doc']}{note}), read as growth on {h['fy_label']} sales of ${last_rev:.3f}B "
                        "(no next-quarter or local-currency guide)")
        else:                                          # a fiscal-year growth range as published
            fwd = list(gr["rev_guide_pct"])
            rev_fig = pct_range(*fwd)
            fwd_kind = f"{fy_now} sales growth guide {rev_fig} ({gr['doc']}{note}; no next-quarter or local-currency guide)"
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide", f"{fy_now} sales guide", fy_now
        fy_rev_label = f"{fy_now} sales guide midpoint" if fwd[0] != fwd[1] else f"{fy_now} sales guide"
        rev_txt = f"sales {rev_fig} ({gr['doc']}{note})" + (f", {pct_range(*fwd)} on {h['fy_label']}'s ${last_rev:.3f}B"
                                                            if "rev_guide_usd_b" in gr else "")
    else:                                              # none: the latest quarter's sales growth without currency (LLY)
        rev_fig, rev_txt = None, "no sales guide"
        fwd = [latest["lc_pct"]] * 2
        fq, none = latest["quarter"], ""
        if latest["lc_pct"] is None:               # no figure in that quarter's filings: the latest quarter's that give one
            src = next(p for p in reversed(public) if p["lc_pct"] is not None)
            fwd, fq, none = [src["lc_pct"]] * 2, src["quarter"], f" and no currency effect in numbers for {latest['quarter']}"
        fwd_kind = f"no {fy_now} sales guide{none}: {fq} sales growth without currency"
        if next(p for p in public if p["quarter"] == fq).get("basis") == "pro forma":
            fwd_kind += " on the company's pro forma basis"
        fwd_label = f"no {fy_now} sales guide, {fq} sales ex currency"
        fwd_short, fwd_period = f"{fq[:2]} sales ex currency", fq
        fy_rev_label = f"no {fy_now} sales guide, {fq} growth without currency, applied to the year"
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    if gq and gq["published"] < latest["published"]:
        gq = None                                      # a quarter's EPS guide, shown until that quarter's print
    if guides:
        bits = ([f"EPS {eps_fig} ({ge['doc']}; {ge['eps_guide_note']})"] if ge else []) + \
               ([f"adjusted EPS {adj_fig} ({ga['doc']}; without the merger's purchase accounting too, so display only)"] if ga else []) + [rev_txt] + \
               ([f"{gq['q_eps_guide']['quarter']} EPS ${money(gq['q_eps_guide']['range'][0])}-{money(gq['q_eps_guide']['range'][1])} "
                 f"({gq['doc']}; display only)"] if gq else [])
        guide_text = f"{fy_now} guide: " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    guide_ids = [g["source"] for g in guides]

    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]     # the quarterly rate the latest 10-K states
    declared = [d for d in facts["dividends"] if h["published"] < d["published"] <= as_of]    # or one declared after it (the OKE rule)
    if declared:
        d = declared[-1]
        dividend, dividend_note = round(d["quarterly"] * 4, 2), f"${d['quarterly']:.3f} a quarter: '{d['quote']}' ({d['source']})"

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
    gone = sorted({fy(d) for d in window} & set(excluded))        # an excluded year's own days leave the window (the NKE FY2018 rule)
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for an industrial gas company on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    keys = [k for _, k, _ in live]
    assert keys == READ_THEMES[:len(keys)], (as_of, "a live theme needs its scope reading for LIN first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live theme covers industrial gases"
    theme_summary = "no theme in the registry is live for an industrial gas company on this date; none has dated evidence"
    key_tail = ("On-site gases are\n  sold under long-term contracts; the bear needs volume to fall in most regions at once.")
    why = h["why"]
    if len(live) > 1:                              # from CLOUD's live date: every live theme with its registered scope (the MMM wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for an industrial gas company on this date (of the live themes, {scopes}: "
                f"none names industrial gases), so the watch list is empty; {h['cloud_note']}")
        theme_summary = "no theme in the registry is live for an industrial gas company on this date (CLOUD and OFFSHORE are scoped to IT)"
    if len(live) > 2:                              # (LIN 2014-2017) from ECOMMERCE's 2015-01-01: each later theme's reading of the 10-K in force
        why += "".join(f"; {h['theme_reads'][k]}" for k in keys[2:])
        theme_summary = f"no theme in the registry is live for an industrial gas company on this date ({', '.join(keys)} are scoped to other industries)"
    # (LIN 2014-2017) an agreed or intended combination not completed by AS_OF is text only, in no figure (the pending-deal rule): its
    # latest public step
    pending = [d for d in facts.get("pending_deals", []) if d["published"] <= as_of][-1:]
    assert all(set(d) == {"published", "source", "note"} for d in pending), (as_of, "pending_deals")
    # (LIN 2018-2021) from the close that text stops; until the new company's first 10-K the 'why' says whose figures the model holds
    completed = [d for d in facts.get("completed_deals", []) if d["published"] <= as_of]
    assert all(set(d) == {"published", "effective", "source", "note"} and d["effective"] <= d["published"] for d in completed), (as_of, "completed_deals")
    if completed:
        pending = []
    completed = [d for d in completed if h["published"] < d["effective"]][-1:]
    why += "".join(f"; {d['note']}" for d in pending + completed)
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS {eps_fig} ({ge['doc']}, {ge['eps_guide_note']})" if ge else
            f"(3) The {fy_now} outlook — adjusted EPS {adj_fig} ({ga['doc']}), without the merger's purchase accounting too: display only" if ga else
            f"(3) The {fy_now} outlook — none yet")
    cat4 = f"(4) {fy_now} sales guide {rev_fig} ({gr['doc']})" if gr else f"(4) A {fy_now} sales guide — none yet"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print']})"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # a release accepted during the session meets its own day's close only on the week's last trading day (the UNP Good Friday rule)
        wk = lambda d: dt.date.fromisoformat(d).isocalendar()[:2]
        last_day = not [d for d in raw if d > as_of and wk(d) == wk(as_of)]
        assert "before the open" in rt or ("during the session" in rt and last_day), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, " + ("public before the open)" if "before the open" in rt else "public before the close)")

    renames = [n for n in facts["company_names"] if h["published"] < n["published"] <= as_of]     # the ACN rule: from its filing date
    company = renames[-1]["name"] if renames else h["company"]
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x.get("effective", x["published"]) <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]]
           + [p["fx_source"] for p in [public[i - 1]] + prints if "fx_source" in p] + guide_ids + split_ids
           + [d["source"] for d in declared] + [d["source"] for d in pending] + [listing[-1]["source"]]
           + [p["tables_source"] for p in [public[i - 1]] + prints if "tables_source" in p] + [d["source"] for d in completed + renames])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} {'ordinary shares' if company == 'Linde plc' else 'common stock'} ({exchange}: {listed}) and S&P 500, truncated at AS_OF"
                             + ("; before 2018-10-31 Praxair, Inc.'s, exchanged one for one" if company == "Linde plc" else ""),
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior",
                   "eps_pct", "roc", "roc_bp")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    split_txt = (f"; per-share figures published before the {window_splits[0]['ratio']}-for-1 split effective "
                 f"{window_splits[0]['effective']} halved ({window_splits[0]['source']})") if window_splits else ""
    lcp = lambda v: "n/r" if v is None else f"{v:+.1f}%"    # n/r: not reported (no figure in the filings public on AS_OF)
    bp = lambda v: "n/r" if v is None else f"{v:+.0f}bp"
    basis = latest.get("basis")
    pf = " pro forma" if basis == "pro forma" else ""
    activity = (f"Activity: {latest['quarter']}{pf} sales {lcp(latest['sales_pct'])}, without currency {lcp(latest['lc_pct'])}; "
                f"{latest['note']}")
    franchise_q = (f"{latest['quarter'].split()[0]}{pf} ex currency {lcp(latest['lc_pct'])}, operating margin {latest['op_margin']:.2f}% "
                   f"({bp(latest['op_margin_bp'])})")
    fy_pf = f" ({h['growth_basis']})" if h.get("growth_basis") else ""
    if basis:
        engine = basis_engine(engine, basis, latest["eps_q_prior"] is not None)
    if excluded and as_of >= "2022-01-01":             # (LIN 2022-2026) comments only: the template's words date from a history with no gap
        for a, b in (("The history above holds ten years with no year\n# excluded (retro/README.md, \"LIN\")", "The history above leaves out a distorted year\n# (retro/README.md, \"LIN\")"),):
            assert engine.count(a) == 1, a
            engine = engine.replace(a, b)
    norm = h["normalization"] + "".join(f"; FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items()))
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_lin.py from retro/facts/LIN.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"   # the series key
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); industrial gas signals "
               "with Praxair's rule-T thresholds")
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
EXCHANGE        = {R(exchange)}   # display only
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm}{split_txt}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions{" (after the split)" if window_splits else ""}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["fy_label"]} income before income taxes on sales, as reported, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["fy_label"]} income taxes on income before income taxes, as reported
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
KIND_TEXT     = {R("An industrial gas company")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_LC         = {R(prev_lc)}   # the previous print's sales growth without currency
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no operating margin guide in numbers, so no guided step
FY_MARGIN_BASE  = {h["prev_fy_op_margin"]}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales{fy_pf} {lcp(h['prev_fy_sales_growth'])}, without currency {lcp(h['prev_fy_lc_growth'])}; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B (operating cash flow ${h['ocf_b']:.3f}B less capital spending ${h['capex_b']:.3f}B), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/LIN)")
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
        print(f"{d}  {tag:<38}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
