#!/usr/bin/env python3
"""
Build TT retrospective models from the dated fact sheet (retro/facts/TT.json).

TT is the series key only. To 2020-02-28 the company is Ingersoll-Rand, NYSE: IR (Ingersoll-Rand Company Limited; from 2009-07-01
Ingersoll-Rand plc), from 2020-03-02 Trane Technologies plc, NYSE: TT, and each model prints the name and symbol of its own date. The builder is the sibling of build_hon.py
(fiscal-year EPS guides) and build_hal.py (recasts from the release that prints them): the same frozen rules (retro method r2), the same
weekly dates and market statistics, with this company's signals (retro/templates/tt_engine.py.tmpl). For each as-of date it
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF: Yahoo's series times its factors after AS_OF, which is the
     price as traded (the 2-for-1 split of 2005-09-02 is inside the window; the fact sheet halves every per-share figure printed before it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any TT model was built; retro/README.md, "TT"):
  - EPS: diluted EPS from continuing operations, each year from the latest filing public on the date that reports it, GAAP unless the
    company publishes the year without its one-off items on the same operations (2008); 2004-2006 without the businesses sold in 2007
    from the 8-K that publishes them so, 2006 again from the Q4 2007 release ('restates');
  - current-FY EPS: the midpoint of the latest fiscal-year EPS guide for continuing operations without one-time items, else the last full
    year's (the rollover rule);
  - forward revenue growth: the latest guide for the next quarter where the release states its growth for the whole company, else the
    fiscal-year growth. A growth stated against a pro forma base is used as stated (the CMCSA, PYPL and TMO rule);
  - guided margin step: the operating margin expansion the releases guide for 2008 for the company before Trane; from the closing of the
    purchase the operating margin guided for the company with Trane, against the last full year's;
  - dividend: the latest quarterly rate from the first filing that states it.
The kind is DURABLE: no 10-K read calls the businesses the company keeps cyclical (label only). OFFSHORE, the one live theme of these
years, is scoped to IT services; any other live theme, any event, and any price factor after 2005 is refused until its encoding is decided.

2010-2013 (no output of 2008-2009 changes; retro/README.md, "TT 2010-2013"):
  - from the Q4 2009 release the company reports four new segments. Climate Control is no longer published: its signal is n/r and scores BASE
    (the IBM, BKR and SPGI reading), through tt2_engine.py.tmpl, the wording copy that nr_engine() gives; the others keep their lines;
  - a year distorted by a one-off with no figure without it ('eps_excluded') leaves the EPS history and its own days the P/E window (the NKE
    FY2018 and MMM encoding);
  - the spin-off of Allegion (Yahoo's 1252:1000 of 2013-12-02) is a 'distributions' record: its factor is undone for the days before it, so
    every price stays as traded (the MAR, PFE, HON and OKE rule).

2014-2017 (no output of 2008-2013 changes; retro/README.md, "TT 2014-2017"):
  - from the Q4 2013 release the company reports two segments, Climate and Industrial. Security Technologies is no longer published: its
    signal is n/r too, through tt3_engine.py.tmpl, the wording copy that nr_engine2() gives;
  - from the Q4 2014 release the guides give growth with and without currency and purchases: BASE takes the one without (method r2's
    local-currency guide, the MMM and WMT reading), the segment bridge the revenue as reported, and the signals keep reported growth;
  - ten years are counted by fiscal year, so that a year left out of the EPS history makes no room for an eleventh;
  - the kind follows the latest 10-K's own words (the CAT, CB, NEM and HON rule): CYCLICAL from the FY2016 10-K. Label only.

2018-2021 (no output of 2008-2017 changes; retro/README.md, "TT 2018-2021"):
  - the separation of the Industrial segment (Yahoo's 1289:1000 of 2020-03-02) is a second 'distributions' record, encoded like Allegion's;
  - from the Q1 2020 release the company reports three regions and no Industrial segment: that signal is n/r too, through
    tt4_engine.py.tmpl, the wording copy that nr_engine3() gives;
  - a guide marked 'withdrawn' voids every earlier guide for its year (the LOW 2020 rule), and the no-guide rules apply;
  - a vintage's 'company_kind' says what the company is once it is no longer a diversified industrial one (wording only).

2022-2026 (no output of 2008-2021 changes; retro/README.md, "TT 2022-2026"): facts only, no new encoding. The kind is DURABLE again from the
FY2021 10-K, whose risk factors no longer use the word cyclical (the same rule, read on the latest 10-K; label only).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a print in a print's week. A
print on a Friday dates its own week: its 8-K was accepted before the open or during the session, so it is public before that close.

Usage
  python3 retro/build_tt.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_tt.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_tt.py --weekly 2014-01-01 2017-12-31      # 209 dates, 2014-01-03 .. 2017-12-29
  python3 retro/build_tt.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_tt.py --weekly 2022-01-01 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18 (one call: a split by year adds part weeks)
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/TT/20*/ --no-index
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
from build_unp import money, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "TT.json")
ENGINE = os.path.join(HERE, "templates", "tt_engine.py.tmpl")
ENGINE2 = os.path.join(HERE, "templates", "tt2_engine.py.tmpl")      # (2010-2013) no Climate Control figure: nr_engine(ENGINE)
ENGINE3 = os.path.join(HERE, "templates", "tt3_engine.py.tmpl")      # (2014-2017) nor a Security Technologies figure: nr_engine2(ENGINE2)
ENGINE4 = os.path.join(HERE, "templates", "tt4_engine.py.tmpl")      # (2018-2021) nor an Industrial figure: nr_engine3(ENGINE3)
OUT = os.path.join(ROOT, "staging", "retrospective", "TT")
SYMBOL = "TT"                   # Yahoo's series and the series key; never printed as the company's symbol
SPLIT = "2005-09-02"
YAHOO_FACTORS = {"1992-06-02": 2.0, "1997-09-03": 1.5, SPLIT: 2.0, "2013-12-02": 1.252, "2020-03-02": 1.289}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"clim": (-4, 1, 6, 67), "ind": (-21, -7, 7, 14), "sec": (-10, 0, 9, 18), "revenue": (-4, 2, 9, 28), "op_margin": (-1330, -600, 130, 240)}
RULE_T_UNITS = {"clim": 1, "ind": 1, "sec": 1, "revenue": 1, "op_margin": 10}
RAW_KEYS = {k + s for k in ("rev", "clim", "ind", "sec", "trane", "op") for s in ("_m", "_prior_m")}
RAW_KEYS2 = {k + s for k in ("rev", "csol", "res", "ind", "sec", "op") for s in ("_m", "_prior_m")}     # (2010-2013) the segments from the Q4 2009 release on
RAW_KEYS3 = {k + s for k in ("rev", "climate", "ind", "op") for s in ("_m", "_prior_m")}     # (2014-2017) the two segments from the Q4 2013 release on
RAW_KEYS4 = {k + s for k in ("rev", "amer", "emea", "apac", "op") for s in ("_m", "_prior_m")}     # (2018-2021) the regions from the Q1 2020 release on
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "clim_pct", "ind_pct", "sec_pct", "op_margin", "op_margin_prior",
              "op_margin_bp", "margin_quote", "eps_q", "eps_q_prior", "eps_gaap", "eps_gaap_prior", "items_note", "diluted_shares_m", "debt_b", "debt_date", "outlook", "buyback_quote",
              "next_print", "fy_actual", "restates", "restates_note"}
GUIDE_KEYS = {"fy", "published", "source", "also_sources", "doc", "quotes", "also_quotes", "eps_guide", "eps_note", "q_guide", "fy_growth", "fy_growth_note", "fy_revenue_b", "trane_revenue_b", "op_margin_step_bp",
              "op_margin_guide", "op_margin_scope"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "sales_growth", "op_margin", "op_margin_note", "pretax_margin", "pretax_margin_note", "tax_rate", "tax_note", "groups",
            "groups_basis", "eps_note"}
RESTATE_KEYS = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"      # a loss per share as the filings print it
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
rng = lambda lo, hi: money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def nr_engine(engine):
    """(2010-2013) The engine for a print without a Climate Control figure: the same rules, weights and thresholds; the sentences that quote
    the figure name Security Technologies instead, and the segment line says that it is not reported."""
    for old, new in (
            ("# Technologies, net revenues and the operating margin) and the report wording differ.\n",
             "# Technologies, net revenues and the operating margin) and the report wording differ. Climate Control is no longer a segment the\n"
             "# company reports: its signal has no value (n/r), keeps its thresholds and weight, and scores BASE.\n"),
            ("; Climate Control {_now(L['clim_pct'], '%')}, \"\n", "; Climate Control not reported, \"\n"),
            ("the bear case needs Climate Control ({_now(L['clim_pct'], '%')} now) and Industrial Technologies\n  ({_now(L['ind_pct'], '%')} now) to give way as well.",
             "the bear case needs Security Technologies ({_now(L['sec_pct'], '%')} now) and Industrial Technologies\n  ({_now(L['ind_pct'], '%')} now) to give way as well."),
            ("the next read on Climate Control ({_now(L['clim_pct'], '%')} now) and", "the next read on Security Technologies ({_now(L['sec_pct'], '%')} now) and"),
            ("Climate Control revenues {_now(L['clim_pct'], '%')} and Industrial", "Security Technologies revenues {_now(L['sec_pct'], '%')} and Industrial")):
        assert engine.count(old) == 1, old
        engine = engine.replace(old, new)
    return engine


def nr_engine2(engine):
    """(2014-2017) nr_engine()'s copy for a print without a Security Technologies figure either: the sentences name net revenues and Industrial."""
    for old, new in (
            ("report wording differ. Climate Control is no longer a segment the\n# company reports: its signal has no value (n/r), keeps its thresholds and weight, and scores BASE.\n",
             "report wording differ. Climate Control and Security Technologies are no longer\n# segments the company reports: their signals have no value (n/r), keep their thresholds and weights, and score BASE.\n"),
            ("Climate Control not reported, \"\n      f\"Industrial {_now(L['ind_pct'], '%')}, Security {_now(L['sec_pct'], '%')};",
             "Industrial {_now(L['ind_pct'], '%')}, \"\n      f\"Climate Control and Security not reported;"),
            ("the bear case needs Security Technologies ({_now(L['sec_pct'], '%')} now) and Industrial Technologies\n", "the bear case needs net revenues ({_now(L['sales_pct'], '%')} now) and the Industrial segment\n"),
            ("the next read on Security Technologies ({_now(L['sec_pct'], '%')} now) and Industrial Technologies (", "the next read on net revenues ({_now(L['sales_pct'], '%')} now) and the Industrial segment ("),
            ("Security Technologies revenues {_now(L['sec_pct'], '%')} and Industrial Technologies revenues", "net revenues {_now(L['sales_pct'], '%')} and Industrial segment revenues")):
        assert engine.count(old) == 1, old
        engine = engine.replace(old, new)
    return engine


def nr_engine3(engine):
    """(2018-2021) nr_engine2()'s copy for a print without an Industrial figure either: the sentences name net revenues and the operating margin."""
    for old, new in (
            ("# Sibling of hon_engine.py.tmpl for Ingersoll-Rand (NYSE: IR): rules", "# Sibling of hon_engine.py.tmpl for Trane Technologies (NYSE: TT), formerly Ingersoll-Rand: rules"),
            ("Climate Control and Security Technologies are no longer\n# segments the company reports:", "Climate Control, Industrial and Security Technologies are no longer\n# segments the company reports:"),
            ("Industrial {_now(L['ind_pct'], '%')}, \"\n      f\"Climate Control and Security not reported;", "\"\n      f\"Climate Control, Industrial and Security not reported;"),
            ("the bear case needs net revenues ({_now(L['sales_pct'], '%')} now) and the Industrial segment\n  ({_now(L['ind_pct'], '%')} now) to give way as well.",
             "the bear case needs net revenues ({_now(L['sales_pct'], '%')} now) and the operating margin\n  ({_now(L['op_margin_bp'], 'bp')} now) to give way as well."),
            ("the next read on net revenues ({_now(L['sales_pct'], '%')} now) and the Industrial segment ({_now(L['ind_pct'], '%')} now)", "the next read on net revenues ({_now(L['sales_pct'], '%')} now) and the operating margin ({_now(L['op_margin_bp'], 'bp')} now)"),
            ("net revenues {_now(L['sales_pct'], '%')} and Industrial segment revenues {_now(L['ind_pct'], '%')} in", "net revenues {_now(L['sales_pct'], '%')} and an operating margin change of {_now(L['op_margin_bp'], 'bp')} in")):
        assert engine.count(old) == 1, old
        engine = engine.replace(old, new)
    return engine


def num_lit(t, as_of):
    """A number's text, with a digit separator where its decimals read as a calendar year after AS_OF's, so that the year scan sees no false one."""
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


def check_print(p):
    """Re-derive a print's growth rates from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    new = p["clim_pct"] is None                    # (2010-2013) the segments from the Q4 2009 release on
    two = new and p["sec_pct"] is None             # (2014-2017) the two segments from the Q4 2013 release on
    one = two and p["ind_pct"] is None             # (2018-2021) the regions from the Q1 2020 release on
    assert set(r) == (RAW_KEYS4 if one else RAW_KEYS3 if two else RAW_KEYS2 if new else RAW_KEYS), (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), **{f"{k}_pct": pct(r[f"{k}_prior_m"], r[f"{k}_m"]) for k in (() if one else ("ind",) if two else ("clim", "ind", "sec")[new:])},
            "op_margin_bp": round((p["op_margin"] - p["op_margin_prior"]) * 100 + 0.0, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        assert p["q"] == 4 and set(p["fy_actual"]) == FYA_KEYS and p["fy_actual"]["fy"] == p["fy"], (p["quarter"], "fy_actual")
    assert ("restates" in p) == ("restates_note" in p) and all(x and set(x) <= set(RESTATE_KEYS) for x in p.get("restates", {}).values()), (p["quarter"], "restates")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    if as_of < SPLIT:
        sys.exit(f"{as_of}: before the dates whose price factors are encoded (from {SPLIT})")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}
    assert yahoo == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's prices with the factors after AS_OF undone: as traded
    # (2010-2013) a distribution of shares is not a split: Yahoo's factor is undone for the days before it, so every price stays as traded,
    # and no per-share fact is restated (the MAR, PFE, HON and OKE rule)
    dists = [x for x in facts.get("distributions", []) if x["effective"] <= as_of]
    assert all(x["published"] <= as_of and yahoo[x["effective"]] == x["yahoo_factor"] for x in dists), (as_of, "a distribution's record")
    assert {d for d in yahoo if SPLIT < d <= as_of} == {x["effective"] for x in dists}, (as_of, "an unencoded price factor")
    for x in dists:
        px = {d: (tuple(v * x["yahoo_factor"] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    assert not [x for x in facts["events"] if x["published"] <= as_of], "an event needs its encoding first"
    assert [s["effective"] for s in facts["splits"] if s["effective"] <= as_of] == [SPLIT], "a split needs its encoding first"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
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
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full year extends the history from its release to the next 10-K, and the year it restates is replaced; ten years stay
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        assert p["q"] != 4 or a, (p["quarter"], "a Q4 print needs its full-year actuals")
        if a and a["fy"] > max(reported(h)):       # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in RESTATE_KEYS:
                d = {**h[k], y: a[k]}
                h[k] = {yy: d[yy] for yy in sorted(d, key=int) if int(yy) > a["fy"] - 10}
            h.update({"prev_fy_" + k: a[k] for k in ("sales_growth", "op_margin", "op_margin_note", "pretax_margin", "pretax_margin_note")}, fy_label=a["fy_label"], tax_rate=a["tax_rate"],
                     tax_note=f'{a["tax_note"]} ({p["source"]})', groups=a["groups"], groups_basis=a["groups_basis"], normalization=f'{h["normalization"]}; {a["eps_note"]}',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
        if "restates" in p and p["published"] > h["published"]:
            for yy, x in p["restates"].items():
                assert int(yy) in reported(h), (p["quarter"], yy, "restates a year outside the history")
                for k, v in x.items():
                    h[k] = {**h[k], yy: v}
            h["normalization"] += f"; {p['restates_note']}"
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    last_fy = max(eps_hist)
    cur_fy = last_fy + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (latest['q'] == 4)}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) - {"withdrawn"} == GUIDE_KEYS, (g["doc"], sorted(set(g) ^ GUIDE_KEYS), "a guide field with no encoding yet; decide one first")
        assert all(facts["sources"][s]["published"] <= as_of for s in [g["source"], *g["also_sources"]]), (as_of, g["doc"])
    # (2018-2021) a withdrawn guide voids every earlier one for its year (the LOW 2020 rule)
    gone_ = max((i for i, g in enumerate(guides) if g.get("withdrawn")), default=-1)
    void, guides = guides[gone_] if gone_ >= 0 else None, guides[gone_ + 1:]
    voided = f", as the guide is withdrawn ('{void['withdrawn']}', {void['doc']})" if void else ""
    stated = lambda ok: next((g for g in reversed(guides) if ok(g)), None)
    ge = stated(lambda g: g["eps_guide"])
    gq = stated(lambda g: g["q_guide"] and g["q_guide"]["quarter"] == next_q)
    gy = stated(lambda g: g["fy_growth"])
    gr = stated(lambda g: g["fy_revenue_b"])
    gm = stated(lambda g: g["op_margin_step_bp"] or g["op_margin_guide"])
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 4)
        eps_short = f"{fy_e} EPS, guide {'midpoint ' if ge['eps_guide'][0] != ge['eps_guide'][1] else ''}(${rng(*ge['eps_guide'])}, {ge['doc']})"
        eps_label = f"{eps_short[:-1]}: {ge['eps_note']})"
    else:                      # no EPS guide in numbers yet: the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        eps_label = eps_short = f"{fy_e}: no EPS guide in numbers{'' if void else ' yet'}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        eps_label += voided
    if gq:
        fwd, basis = gq["q_guide"]["growth"], gq["q_guide"]["basis"]
        fwd_label, fwd_short, fwd_period = f"{next_q} revenue guide, {basis}", f"{next_q[:2]} guide", next_q
        fwd_kind = f"the growth guided for the next quarter ({gq['doc']}), {basis}"
    elif gy:
        fwd = gy["fy_growth"]
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue guide, {gy['fy_growth_note']}", f"{fy_now} guide", fy_now
        fwd_kind = f"no growth stated for {next_q} for the whole company: the fiscal-year guide ({gy['doc']}), {gy['fy_growth_note']}"
    else:                      # no revenue guide in numbers: the latest quarter's growth, as reported (the UNP rule)
        fwd = [latest["sales_pct"]] * 2
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} revenue growth (no guide)", f"{latest['quarter'][:2]} revenue", latest["quarter"]
        fwd_kind = f"no revenue guide in numbers: {latest['quarter']} growth as reported{voided}"
    base_m = h["prev_fy_op_margin"]
    step = 0.0
    if gm:
        step = sum(gm["op_margin_step_bp"]) / 2 if gm["op_margin_step_bp"] else (sum(gm["op_margin_guide"]) / 2 - base_m) * 100
        gm_text = (f"an expansion of {gm['op_margin_step_bp'][0]} to {gm['op_margin_step_bp'][1]}bp" if gm["op_margin_step_bp"] else f"{gm['op_margin_guide'][0]:.1f}-{gm['op_margin_guide'][1]:.1f}%")
        margin_comment = f"True: operating margin guided for {gm['op_margin_scope']} ({gm['doc']}): {gm_text}, a step of {step:+.0f}bp on {h['fy_label']}'s {base_m:.2f}%"
    else:
        margin_comment = "False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change"
    fy_margin_base = round(base_m + step / 100, 4)
    last_rev = rev[last_fy]
    if gr:
        fy_rev, fy_rev_label = sum(gr["fy_revenue_b"]) / 2, f"{fy_now} revenue guide ({gr['doc']})"
    else:
        g_ = gy["fy_growth"] if gy else fwd
        fy_rev, fy_rev_label = last_rev * (1 + sum(g_) / 200), f"{fy_now} revenue guide, {gy['fy_growth_note']}" if gy else f"{fwd_label}, applied to the year"
    groups, groups_basis = h["groups"], h["groups_basis"]
    if gr and gr["trane_revenue_b"]:               # the bridge (display only): Trane's part of the year as guided, the rest split on the last full year's segments
        groups = [["Trane", round(sum(g[1] for g in groups) * gr["trane_revenue_b"] / (fy_rev - gr["trane_revenue_b"]), 1), None], *groups]
        groups_basis += f", with Trane from its closing at ${gr['trane_revenue_b']}B of the ${fy_rev:.1f}B guided"
    bits = [f"EPS ${rng(*ge['eps_guide'])} ({ge['doc']}: {ge['eps_note']})" if ge else "no EPS guide in numbers",
            f"net revenues {pct_range(*gq['q_guide']['growth'])} in {next_q} ({gq['doc']}, {gq['q_guide']['basis']})" if gq else f"no growth stated for the whole company for {next_q}"]
    bits += [f"net revenues {pct_range(*gy['fy_growth'])} for the year ({gy['doc']}, {gy['fy_growth_note']})"] if gy else []
    bits += [f"operating margin, {gm['op_margin_scope']}: {gm_text} ({gm['doc']})"] if gm else ["no margin guide in numbers"]
    guide_text = f"{fy_now} guide: " + "; ".join(bits)
    if void and not guides:
        guide_text = f"{fy_now} guide: withdrawn ({void['doc']}: '{void['withdrawn']}')"

    d_ = [d for d in facts["dividends"] if d["published"] <= as_of][-1]
    dividend = round(d_["quarterly"] * 4, 4)
    name = [n for n in facts["company_names"] if n["published"] <= as_of][-1]
    company, exchange, listed = name["company"], name["exchange"], name["symbol"]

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
    excluded = {int(k) for k in h.get("eps_excluded", {})}     # (2010-2013) a distorted year: out of the EPS history, its days out of the window
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)         # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and int(d[:4]) >= min(eps_hist)]   # ten years, from the history's first year
    gone = sorted({fy(d) for d in window} & excluded)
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

    # ── era-dependent text: no disruption theme in scope for a diversified industrial company ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of the company's own filings first", live)
    kind_ = h.get("company_kind")                  # (2018-2021) what the company is after the separation of its Industrial segment
    why = (f"{h['why']}. No disruption theme in the registry covers a {kind_ or 'diversified industrial company'} on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    r_ = {"trane_m": 0, **latest["raw"]}
    trane = f"Trane's businesses (Air Conditioning Systems and Services) ${r_['trane_m']:,.0f}M" + (f" vs ${r_['trane_prior_m']:,.0f}M" if r_["trane_prior_m"] else ", not owned a year earlier") if r_["trane_m"] else ""
    chg = "" if latest["eps_q"] == latest["eps_gaap"] else f"; EPS from continuing operations as reported {usd(latest['eps_gaap'])}"
    if latest["clim_pct"] is None and latest["sec_pct"] is None and latest["ind_pct"] is None:      # (2018-2021) the regions from the Q1 2020 release on
        two = lambda k: f"${r_[k + '_m']:,.0f}M vs ${r_[k + '_prior_m']:,.0f}M"
        activity = f"Activity: Americas {two('amer')}, Europe, Middle East & Africa {two('emea')}, Asia Pacific {two('apac')}; items: {latest['items_note']}{chg}"
        engine = nr_engine3(nr_engine2(nr_engine(engine)))
        assert engine == open(ENGINE4, encoding="utf-8").read() or facts.get("variant"), "tt4_engine.py.tmpl must be nr_engine3() of tt3_engine.py.tmpl"
    elif latest["clim_pct"] is None and latest["sec_pct"] is None:      # (2014-2017) the two segments from the Q4 2013 release on
        two = lambda k: f"${r_[k + '_m']:,.0f}M vs ${r_[k + '_prior_m']:,.0f}M"
        activity = f"Activity: Climate {two('climate')}, Industrial {two('ind')}; items: {latest['items_note']}{chg}"
        engine = nr_engine2(nr_engine(engine))
        assert engine == open(ENGINE3, encoding="utf-8").read() or facts.get("variant"), "tt3_engine.py.tmpl must be nr_engine2() of tt2_engine.py.tmpl"
    elif latest["clim_pct"] is None:               # (2010-2013) the segments from the Q4 2009 release on
        two = lambda k: f"${r_[k + '_m']:,.0f}M vs ${r_[k + '_prior_m']:,.0f}M"
        activity = (f"Activity: Climate Solutions {two('csol')}, Residential {two('res')}, Industrial {two('ind')}, Security {two('sec')}; items: {latest['items_note']}{chg}")
        engine = nr_engine(engine)
        assert engine == open(ENGINE2, encoding="utf-8").read() or facts.get("variant"), "tt2_engine.py.tmpl must be nr_engine() of the engine"
    else:
        activity = (f"Activity: Climate Control ${r_['clim_m']:,.0f}M vs ${r_['clim_prior_m']:,.0f}M, Industrial ${r_['ind_m']:,.0f}M vs ${r_['ind_prior_m']:,.0f}M, Security ${r_['sec_m']:,.0f}M vs "
                    f"${r_['sec_prior_m']:,.0f}M" + (f", {trane}" if trane else "") + f"; items: {latest['items_note']}{chg}")
    bought = f"'{latest['buyback_quote'].rstrip('.')}'" if latest["buyback_quote"] else f"no figure for share repurchases taken from the {latest['quarter']} release"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1]["release_time"]
        assert "before the open" in rt or "during the session, before the close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before its close")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the {'open' if 'before the open' in rt else 'close'})"

    ids = (list(h["sources"]) + [p["source"] for p in prints] + [s for g in guides for s in (g["source"], *g["also_sources"])] + [public[i - 1]["source"], d_["source"], *[x["source"] for x in dists]] + ([name["source"]] if name["source"] else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "sales_b", "sales_pct", "clim_pct", "ind_pct", "sec_pct", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_tt.py from retro/facts/TT.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"   # the series key of this archive{', not the listing' if listed != SYMBOL else ' and the listing'}
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); {'net revenue and operating margin signals' if kind_ else 'diversified industrial signals'}")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{h.get("kind", "DURABLE")}",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, on the share basis of AS_OF) ────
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
EPS_NORM      = {R(eps_hist)}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # net revenues, USD bn, on the operations of each year's own filing
SHARES_HIST   = {R(shares)}   # average diluted shares, millions, on the share basis after the 2005 split
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {base_m}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {num_lit(str(h["tax_rate"]), as_of)}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {d_["note"]} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided operating margin step" if gm else "Operating margin change")}
KIND_TEXT     = "A {kind_ or 'diversified industrial company'}"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_SALES      = {R(prev)}   # the previous print's net revenue growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {bool(gm)}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.3f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {num_lit(f"{latest['diluted_shares_m'] / 1000:.4f}", as_of)}   # diluted shares, bn ({latest["quarter"]})
GROUPS          = {R([tuple(g) for g in groups])}
GROUPS_BASIS    = {R(groups_basis)}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net revenues {h['prev_fy_sales_growth']:+.1f}%, operating margin {base_m:.2f}%; {latest['quarter'][:2]} operating margin {latest['op_margin']:.1f}% ({latest['op_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"Total debt about ${latest['debt_b']:.1f}B at {latest['debt_date']}, dividend ${dividend:.2f} a year")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a dividend of ${dividend:.2f} a year; {bought}")}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live theme covers {'this company' if kind_ else 'a diversified industrial'}"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = "Recurring revenue\\n  (parts, service, rentals) is the cushion the company points to."
CATALYST_3      = {R(f"(3) The {fy_now} EPS guide — ${rng(*ge['eps_guide'])} ({ge['doc']})" if ge else f"(3) An EPS guide for {fy_now} — {'withdrawn (' + void['doc'] + ')' if void else 'none in numbers yet'}")}
CATALYST_4      = {R(f"(4) End markets — the {latest['quarter']} release: '{latest['outlook'].strip('“”').rstrip('.,')}'")}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/TT)")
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
        print(f"{d}  {tag:<58}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
