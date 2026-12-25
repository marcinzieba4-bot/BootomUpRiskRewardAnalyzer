#!/usr/bin/env python3
"""
Build FDX retrospective models from the dated fact sheet (retro/facts/FDX.json).

FedEx Corporation, NYSE: FDX (CIK 1048911). The FDX sibling of build_ups.py: the same frozen rules (retro method r2), the same weekly dates and
the same market statistics, with FedEx's own signals and rule-T thresholds (retro/templates/fdx_engine.py.tmpl) and its fiscal calendar. UPS is
a precedent for encodings only; nothing of its facts, outcomes or findings is used. For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the share basis of AS_OF (the price series times any later change of
     the share basis, the NOV, AZN and LMT rule), so the close is the close as traded,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

FedEx's fiscal year N ends on May 31 of N. The method r2 inputs map as follows (retro/README.md, "FDX"; decided before any FDX model was built or
scored):
  - EPS: diluted, continuing operations before accounting changes, each year from the latest filing that reports it, at the company's figure
    without one-off items where a filing prints it (the ACN rule);
  - a Q4 release's full year extends the history from its release until the 10-K ('fy_actual', the NEM encoding), the year before restated where the
    release prints another figure for it ('prior_eps', the UPS encoding); the ten fiscal years to the latest one;
  - current-FY EPS: the midpoint of the latest fiscal-year EPS range; a release that guides the next quarter only leaves the year's last range
    standing, its quarter guide shown as text; no range for the year: the last full year's EPS (the rollover rule);
  - forward revenue growth: no filing guides revenue in numbers, so the latest quarter's revenue growth as reported (the UNP and UPS rule);
  - guided margin step: none (no margin guide); the margin signal uses the latest quarter's change in the operating margin as reported;
  - dividend: the latest declared quarterly rate, the vintage's or a later 8-K's.
From fiscal 2013's releases (retro/README.md, "FDX 2010-2013"):
  - International Priority: the release of 2012-09-18 splits the line into International Priority and International Economy; the signal keeps its scope and
    reads their printed total, the export line ('ip_line'), and the text takes that name;
  - operating margin: where a release prints operating income without the listed charges, that figure ('oi_own', the ACN rule);
  - an EPS range guided as growth on the last full year's EPS ('eps_growth', the NKE and WMT rule): that year's EPS times the midpoint rate.
From fiscal 2014's 10-K on (retro/README.md, "FDX 2014-2017"):
  - a recast 8-K that moves a consolidated figure is a vintage from its own day (June 12, 2015: mark-to-market pension accounting);
  - fiscal 2017 stands as reported and its ranges are those before the year-end pension remeasurement only: the company's adjusted figures of that year also leave
    out recurring amortization, so they do not remove one-off items alone;
  - FedEx SmartPost is merged into FedEx Ground: the U.S. packages line reads the printed total from fiscal 2016's first release;
  - ECOMMERCE, STREAMING and ENERGY_TRANSITION are read as out of scope; the 'why' carries the 10-K's own words on e-commerce ('ecommerce_quote', text only).
From fiscal 2018's third-quarter release on (retro/README.md, "FDX 2018-2021"):
  - a fiscal-year guide of revenue growth and of the operating margin in numbers ('guides': fiscal 2019, 9% and 8.5%) is BASE's forward growth and method r2's guided
    margin step, from the figure the company gives on the same basis ('op_margin_base', the ACN rule for a restated base); a later release that neither repeats nor
    withdraws them leaves them standing;
  - a statement about the EPS forecast ('eps_status'): 'suspended' voids every earlier field of its year (the LOW and HON rule), 'words' and 'none' give no field; all are
    quoted, and the last full year's EPS stands (the rollover rule);
  - the recast 8-K of September 6, 2018 (pension presentation rules) is a vintage: operating income moves, EPS does not;
  - the Q4 FY18 release prints fiscal 2017 without its one-off items alone, so $12.09 replaces the reported figure from its day ('prior_eps');
  - EV and CRYPTO are read as out of scope; the 'why' carries the 10-K's own words on electric vehicles ('ev_quote', text only).
From fiscal 2022's third-quarter release on (retro/README.md, "FDX 2022-2026"):
  - revenue growth guided in numbers without a margin guide is BASE's growth: the next quarter's ('period', method r2's first choice) until that quarter is reported, else the
    fiscal year's; "approximately flat" is 0 percent; words ('rev_words') give no figure and leave the year's last one standing (the ACN rule);
  - a withdrawn EPS forecast ('withdrawn') voids the year's earlier ranges as a suspension does;
  - the yield signal keeps its scope when FedEx Express and FedEx Ground become one segment: U.S. priority and deferred packages, weighted by volume;
  - FedEx Freight is distributed on June 1, 2026 ('distributions', the ABT, COP and HPQ rule): Yahoo's factor is undone for the days before, so every price stays as traded;
    the history holds the freight business until a filing takes it out;
  - from June 1, 2026 the fiscal year ends on December 31. The Q4 FY26 release guides calendar 2026 ('guides_calendar', 'calendar' guides): that is the current year from its
    release, for the days from June 1, 2026. The recast 8-K of July 21, 2026 is a vintage from its own day whose last two years are calendar 2024 and 2025 ('calendar_from');
    the months between the last fiscal and the first calendar year keep the EPS of the reported year they fell in ('transition_eps');
  - GENAI and GLP1 are read as out of scope; the 'why' carries the 10-K's own words on artificial intelligence ('ai_quote', text only).
The kind is CYCLICAL: each 10-K's risk factors say "The transportation industry is highly cyclical and especially susceptible to trends in
economic activity" (the CB rule). No disruption theme in taxonomy_eras.json covers package delivery on these dates (OFFSHORE is scoped to IT
services, CLOUD to hardware, storage, databases and data-center outsourcing), so the builder refuses events, and any other live theme, until an encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings print, where it is the first
trading day after it. Output goes to staging/retrospective/FDX until the series is added to the archive (--out archive/retrospective/FDX).

Usage
  python3 retro/build_fdx.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_fdx.py 2008-06-20
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/FDX/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "FDX.json")
ENGINE = os.path.join(HERE, "templates", "fdx_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "FDX")
SYMBOL = "FDX"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"dom": (-1, 1, 4, 15), "ip": (-12, -2, 8, 15), "revenue": (1, 5, 9, 19), "yield": (-4, -1, 2, 7), "op_margin": (-280, -120, 30, 280)}
RULE_T_UNIT = {"dom": 1, "ip": 1, "revenue": 1, "yield": 1, "op_margin": 10}      # every signal is higher-is-better
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct", "dom_pct", "ip_pct", "yield_pct",
              "opm", "opm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "sales_note", "dom_note", "ip_note", "yield_note", "margin_note", "eps_note",
              "next_print", "source_title", "fy_actual", "ip_line", "oi_own", "us_lines", "calendar", "guides_calendar", "next_label"}
RAW_KEYS = {"rev_m", "rev_prior_m", "express_k", "express_prior_k", "ground_k", "ground_prior_k", "ip_k", "ip_prior_k", "yield_usd", "yield_prior_usd", "oi_m",
            "oi_prior_m", "eps_q", "eps_q_prior", "dil_sh_m"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "revenue_usd_b", "diluted_shares_m", "sales_growth", "margin", "margin_note", "pretax_margin", "pretax_note",
                  "tax_rate", "tax_note", "note"}
PRIOR_EPS_KEYS = {"fy", "eps", "was", "note"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide"}
OTHER_GUIDE_KEYS = ({"rev_growth", "op_margin", "op_margin_base", "margin_quote"}, {"eps_status"},      # (FDX 2018-2021) a revenue and margin guide; a statement on EPS
                    {"rev_growth"}, {"rev_growth", "calendar"}, {"rev_growth", "period"}, {"rev_growth", "period", "rev_basis"}, {"rev_words"})   # (FDX 2022-2026) revenue alone
GROWTH_KEYS = {"eps_growth", "eps_growth_base"}      # a range guided as growth (percent) on the last full year's EPS


def fiscal_year_end(n):
    """FedEx's fiscal year n ends on May 31 of n."""
    return dt.date(n, 5, 31)


def fiscal_year(day):
    d = dt.date.fromisoformat(day)
    return d.year if d <= fiscal_year_end(d.year) else d.year + 1


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current))."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k == "revenue":
        return pct(*r["revenue_m"])
    if k == "dom":
        return pct(*(e + g for e, g in zip(r["express_k"], r["ground_k"])))
    if k in ("ip", "yield"):
        return pct(*r["ip_k" if k == "ip" else "yield_usd"])
    (x0, x1), (s0, s1) = r["oi_m"], r["revenue_m"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one median-to-worst step
    beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, unit in RULE_T_UNIT.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, False), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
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
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "dom_pct": pct(r["express_prior_k"] + r["ground_prior_k"], r["express_k"] + r["ground_k"]), "ip_pct": pct(r["ip_prior_k"], r["ip_k"]),
            "yield_pct": pct(r["yield_prior_usd"], r["yield_usd"]), "opm": mg(r["oi_m"], r["rev_m"]),
            "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")
    if a:
        assert FY_ACTUAL_KEYS <= set(a) <= FY_ACTUAL_KEYS | {"prior_eps"} and p["q"] == 4 and a["fy"] == p["fy"] and a["eps"] > 0, (p["quarter"], "fy_actual")
        assert "prior_eps" not in a or (set(a["prior_eps"]) == PRIOR_EPS_KEYS and a["prior_eps"]["fy"] == a["fy"] - 1), (p["quarter"], "prior_eps")


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (1.0201 is written 1.020_1)."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.search(r"\.(19|20)\d\d$", t) else t


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # every price of the window on the AS_OF share basis: the price series times the changes of the share basis after AS_OF, so the close is as traded
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    dists = [x for x in facts.get("distributions", []) if x["published"] <= as_of and x["effective"] <= as_of]
    for x in dists:        # (FDX 2022-2026) a distribution Yahoo books as a split: undone for the days before it, so every price stays as traded
        k = x["yahoo_factor"][0] / x["yahoo_factor"][1]
        assert abs(yahoo.pop(x["effective"]) - k) < 1e-9, (as_of, "the distribution's date and factor must match the price data")
        px = {d: tuple(v * k for v in hlc) if d < x["effective"] else hlc for d, hlc in px.items()}
    in_window = {d: r for d, r in yahoo.items() if minus_years(as_of, 10) < d <= as_of}
    known = {s["effective"]: s["ratio"] for s in facts["splits"] if s["effective"] <= as_of}
    assert all(known.get(d) == r for d, r in in_window.items()), (as_of, "a split or distribution in the price data needs its encoding first")
    # every per-share figure of the fact sheet was printed after the last split it records, so none is converted
    assert all(d < min(v["published"] for v in facts["history_vintages"]) for d in known), "a split after a vintage needs its encoding first"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert set(g) - {"calendar"} in (GUIDE_KEYS, GUIDE_KEYS | GROWTH_KEYS) and 0 < g["eps_guide"][0] <= g["eps_guide"][1], (g["doc"], "a guide field with no encoding yet; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) - {"fy", "published", "source", "doc", "quote"} in OTHER_GUIDE_KEYS and g.get("eps_status", "words") in ("words", "suspended", "withdrawn", "none"), (g["doc"], "a guide field with no encoding yet; decide one first")
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v["fiscal_year_ends"].items():
            assert (f"{y}-12-31" if int(y) >= v.get("calendar_from", 9999) else fiscal_year_end(int(y)).isoformat()) == end, (y, end)
        assert not v["eps_excluded"] and v["pe_window_start"] is None, "an excluded year or a later window start needs its encoding first"
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    extended = ""
    # a Q4 print's full-year actuals extend the annual history from its release until the 10-K vintage (the NEM 2022-2026 encoding)
    for p in [p for p in public if p.get("fy_actual")]:
        a = p["fy_actual"]
        if a["fy"] <= max(reported(h)) or "calendar_from" in h:   # the 10-K vintage, once out, wins; a year older than its ten stays out; no May year follows a calendar one
            continue
        y = str(a["fy"])
        if "prior_eps" in a:                          # the year before, as the Q4 release restates it, from the release's date
            b = a["prior_eps"]
            assert h["eps_normalized"][str(b["fy"])] == b["was"], (as_of, p["quarter"], "prior_eps")
            h["eps_normalized"][str(b["fy"])] = b["eps"]
            h["eps_notes"] = [n for n in h["eps_notes"] if n[0] != b["fy"]] + [[b["fy"], f"{b['note']} ({p['source']}, {p['published']})"]]
        h["eps_normalized"][y] = a["eps"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["fiscal_year_ends"][y] = fiscal_year_end(a["fy"]).isoformat()
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"], check_pretax_margin=a["pretax_margin"],
                 check_pretax_note=a["pretax_note"], tax_rate=a["tax_rate"], tax_note=a["tax_note"], prev_fy_sales_growth=a["sales_growth"],
                 eps_notes=h["eps_notes"] + [[a["fy"], f'{a["note"]} ({p["source"]}, {p["published"]})']], sources=h["sources"] + [p["source"]])
        extended += f", FY{y[2:]} from {p['source']} ({p['published']})"
        for d in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):     # the ten fiscal years to the latest
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    first_fy = max(reported(h)) + 1
    # the EPS notes of the ten years on show, in year order, the note on the other years last
    notes = sorted((n for n in h["eps_notes"] if n[0] is None or n[0] in reported(h)), key=lambda n: n[0] or 9999)
    if reported(h) <= {n[0] for n in notes}:            # (FDX 2018-2021) every year of the ten has its own note: no other year is left to speak of
        notes = [n for n in notes if n[0] is not None]
    normalization = h["normalization"] + ": " + "; ".join(n[1] for n in notes)
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    recast_cal = "calendar_from" in h                  # (FDX 2022-2026) the history ends with calendar years: the current one is the guided calendar year
    cal = any(p.get("guides_calendar") for p in public)      # from the Q4 FY26 release the company guides a calendar year
    prints = [p for p in public if guide_fy(p) >= first_fy and (not recast_cal or p.get("calendar") or p.get("guides_calendar"))]
    assert not any(p.get("calendar") and p["q"] == 4 for p in public), (as_of, "a calendar year's Q4 print needs its encoding first")
    if cal and not recast_cal:
        prints = [p for p in public if p.get("calendar") or p.get("guides_calendar")]
    for p in prints:                                   # a Q4 print in scope: its year is in the history (vintage or fy_actual)
        assert p["q"] != 4 or p["fy"] in reported(h) or recast_cal, (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the FDX builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["dom_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = latest.get("next_label") or f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"
    lab = lambda y: f"calendar {y}" if y >= h.get("calendar_from", 9999) else f"FY{y % 100:02d}"
    guide_year = cur_fy                                # the year the filings' guides name
    if cal:                                            # the slot after the last fiscal year is the guided calendar year (until the recast, FY26 is that slot's neighbour)
        guide_year = max(p["guides_calendar"] for p in public if p.get("guides_calendar"))
        assert cur_fy == guide_year + (0 if recast_cal else 1), (as_of, "calendar year")
        fy_e, fy_e_s, fy_h, fy_now = f"CY{guide_year}E", f"CY{guide_year % 100:02d}E", f"CY{guide_year + 2}E", f"calendar {guide_year}"
    ours = lambda g: g["fy"] == guide_year and bool(g.get("calendar")) == cal
    apart = bool(dists)                                # the price no longer holds the distributed business

    # ── current-FY EPS: the latest fiscal-year EPS range for the year (midpoint), else the last full year ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and ours(g)]
    sts = [g for g in facts["guides"] if g["published"] <= as_of and ours(g) and "eps_status" in g]
    void = max((g["published"] for g in sts if g["eps_status"] in ("suspended", "withdrawn")), default="")
    egs = [g for g in egs if g["published"] > void]     # a suspended forecast: no earlier field of the year stands (the LOW and HON rule)
    mgs = [g for g in facts["guides"] if g["published"] <= as_of and ours(g) and "op_margin" in g and g["published"] > void]
    # (FDX 2022-2026) revenue growth guided alone: the next quarter's until that quarter is reported (a withdrawn yearly forecast does not touch it), else the year's
    rq = [g for g in facts["guides"] if g["published"] <= as_of and ours(g) and "period" in g and not any(p["quarter"] == g["period"] for p in public)]
    ry = [g for g in facts["guides"] if g["published"] <= as_of and ours(g) and "rev_growth" in g and "op_margin" not in g and "period" not in g and g["published"] > void]
    rw = [g for g in facts["guides"] if g["published"] <= as_of and ours(g) and "rev_words" in g and g["published"] > void]
    rg = (rq or ry or [None])[-1]
    st = sts[-1] if sts and not egs else None           # shown only while no range in numbers is in force
    qgs = [g for g in facts["quarter_guides"] if g["published"] <= as_of and ours(g) and (not egs or g["published"] > egs[-1]["published"])]
    q_txt = f"; the {qgs[-1]['doc']} guides one quarter only: '{qgs[-1]['quote'].rstrip(',')}'" if qgs else ""
    guide_ids = [g["source"] for g in egs[-1:] + qgs[-1:]]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = f"the {eg['doc']}'s ${money(lo)}-{money(hi)} a diluted share, midpoint"
        if "eps_growth" in eg:                         # guided as growth on the last full year's EPS, the basis of the history (the NKE and WMT rule)
            (g0, g1), base = eg["eps_growth"], eg["eps_growth_base"]
            assert base == eps_hist[last_fy] and [round(base * (1 + x / 100), 3) for x in (g0, g1)] == [lo, hi], (as_of, "a growth guide on another base needs its encoding first")
            eps_now = round(base * (1 + (g0 + g1) / 200), 3)
            how = f"the {eg['doc']}'s EPS growth of {g0:g}-{g1:g}% on {lab(last_fy)}'s ${money(base)}, midpoint"
        eps_label = f"{fy_e}: {how} = ${money(eps_now)}" + ("; the year's last range stands" if qgs else "")
        eps_txt = f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote'].rstrip(',')}'" + (q_txt + ", so the year's last range stands" if qgs else "")
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no fiscal-year EPS range so far, {lab(last_fy)}'s ${money(eps_now)} stands (the rollover rule)"
        eps_txt = f"no fiscal-year EPS range so far, {lab(last_fy)}'s ${money(eps_now)} stands" + q_txt
        if st:
            how = {"words": "the {} guides the year's EPS in words only", "suspended": "the {} suspends the year's EPS forecast", "withdrawn": "the {} withdraws the year's EPS forecast", "none": "the {} gives no EPS forecast for the year"}[st["eps_status"]].format(st["doc"])
            eps_label = f"{fy_e}: {how}, {lab(last_fy)}'s ${money(eps_now)} stands (the rollover rule)"
            eps_txt = f"{how} ('{st['quote']}'), so {lab(last_fy)}'s ${money(eps_now)} stands" + q_txt
            guide_ids.append(st["source"])
    if apart and not cal:                               # the ABT, COP and HPQ reading: the price is without the business, the year's EPS still with it
        eps_label += f"; it still holds {dists[-1]['of']}, which the price no longer does since {dists[-1]['effective']}"
    elif cal and not recast_cal:
        eps_label += f"; from continuing operations, without {dists[-1]['of']}, which the history to FY{last_fy % 100:02d} still holds"
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenues as reported", f"{latest['quarter'][:2]} revenues", latest["quarter"])
    guide_text = f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth as reported); {eps_txt}"
    margin_guided, prev_margin, prev_margin_note, fy_margin = False, h["prev_fy_op_margin"], h["prev_fy_op_margin_note"], h["prev_fy_op_margin"]
    rev_note = ""
    if rg:                 # (FDX 2022-2026) revenue growth guided in numbers, without a margin guide: BASE's growth; no guided margin step
        fwd = list(rg["rev_growth"])
        of = f"{rg['period']}" if "period" in rg else fy_now
        fwd_label, fwd_short, fwd_period = f"{of} revenue growth guide ({rg['doc']})", f"{of} revenue guide", of
        later = [g for g in rw if g["published"] > rg["published"]]
        span = f"{fwd[0]:g}%" if fwd[0] == fwd[1] else f"{fwd[0]:g}% to {fwd[1]:g}%"
        rev_note = f"revenue growth of {span} for {of} ('{rg['quote']}'" + (f", {rg['rev_basis']}" if "rev_basis" in rg else "") + f"; {rg['doc']})"
        if later:
            rev_note += f"; the {later[-1]['doc']} puts it in words only ('{later[-1]['quote']}'), so the last figure stands"
        guide_text = f"{fy_now}: {rev_note}; no margin guide in numbers, so no guided step; {eps_txt}"
        guide_ids += [rg["source"]] + [g["source"] for g in later[-1:]]
    elif rw:
        guide_text = guide_text.replace("no revenue or margin guide in numbers (", f"no revenue or margin guide in numbers (the {rw[-1]['doc']} says '{rw[-1]['quote']}'; ")
        guide_ids.append(rw[-1]["source"])
    if mgs:                # (FDX 2018-2021) the year's revenue growth and operating margin guided in numbers: BASE's growth and method r2's guided step
        g = mgs[-1]
        fwd, margin_guided, fy_margin, prev_margin = list(g["rev_growth"]), True, g["op_margin"], g["op_margin_base"]
        prev_margin_note = f"FY{last_fy % 100:02d} operating margin as the {mgs[0]['doc']} gives it for comparison: on the pension presentation rules of fiscal {cur_fy}, without the listed items"
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue growth guide ({g['doc']})", f"{fy_now} revenue guide", fy_now
        guide_text = (f"{fy_now}: revenue growth of {fwd[0]:g}% ('{g['quote']}') and an operating margin of {fy_margin:g}% ('{g['margin_quote']}'), both from the {g['doc']}, the margin against "
                      f"FY{last_fy % 100:02d}'s {prev_margin:g}% on the same basis (method r2's guided step)" +
                      (f"; the {latest['quarter']} release neither repeats nor withdraws them, so they stand" if latest["published"] > g["published"] else "") + f"; {eps_txt}")
        guide_ids.append(g["source"])
        if mgs[0] is not g:
            guide_ids.append(mgs[0]["source"])

    # ── dividend: the latest declared rate ──
    divs = [(h["published"], h["dividend_annual"], h["dividend_note"], None)]
    divs += [(d["published"], round(d["quarterly"] * 4, 2), d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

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
    eps = {**eps_hist, cur_fy: eps_now}                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)         # a day past the last guided year keeps that year's EPS
    if recast_cal:                                     # calendar years from 'calendar_from'; the months before it that no calendar year covers keep the EPS of their reported year
        t = h["transition_eps"]
        assert t["from"] == (fiscal_year_end(h["calendar_from"] - 1) + dt.timedelta(days=1)).isoformat() and t["to"] == f"{h['calendar_from'] - 1}-12-31", "transition months"
        eps["transition"] = t["eps"]
        fy = lambda d: fiscal_year(d) if d < t["from"] else "transition" if d <= t["to"] else min(int(d[:4]), cur_fy)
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

    # ── era-dependent text: no disruption theme in the registry covers package delivery on these dates (OFFSHORE is scoped to IT services) ──
    live = [k for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of]
    late = [(k, w) for k, w in (("ECOMMERCE", "ECOMMERCE to the retail it displaces"), ("STREAMING", "STREAMING to pay television"),
                                ("ENERGY_TRANSITION", "ENERGY_TRANSITION to oil, gas and coal")) if k in live]
    newer = [k for k in ("EV", "CRYPTO", "GENAI", "GLP1") if k in live]    # (FDX 2018-2021, 2022-2026) read as out of scope: FedEx buys vehicles and moves parcels
    assert sorted(live) in ([], ["OFFSHORE"], ["CLOUD", "OFFSHORE"]) or (late and sorted(live) == sorted(["CLOUD", "OFFSHORE"] + [k for k, _ in late] + newer)), (as_of, "a live theme needs its scope reading for FDX first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers package delivery"
    theme_summary = "no theme in the registry covers a package and freight carrier on this date (OFFSHORE is scoped to IT services)"
    if "CLOUD" in live:    # from 2012-10-30: read as out of scope (the UPS wording); the 10-Ks name the cloud only as a way to send documents to print
        theme_summary = "no theme in the registry covers a package and freight carrier on this date (CLOUD and OFFSHORE are scoped to IT)"
    why = h["why"]
    if late:               # from 2015-01-01: the 10-K's own words read e-commerce as a source of volume, not as something that displaces the carrier (text only)
        theme_summary = ("no theme in the registry covers a package and freight carrier on this date (CLOUD and OFFSHORE are scoped to IT, " + ", ".join(w for _, w in late) +
                         "); e-commerce is a source of its volume")
        why += f" On e-commerce the same 10-K says '{h['ecommerce_quote']}': a source of its volume, not the retail that ECOMMERCE's scope says it displaces"
        if h.get("shipper_quote"):
            why += f"; its risk factors add that '{h['shipper_quote']}' (competition in delivery, outside that scope)"
    if newer:
        assert len(late) == 3 and h.get("ev_quote"), (as_of, "EV words")
        words = [("EV", "EV to combustion powertrains, auto parts and fuel retail"), ("CRYPTO", "CRYPTO to payments, banks and exchanges"),
                 ("GENAI", "GENAI to software, services, search and content"), ("GLP1", "GLP1 to food, drinks and devices")]
        theme_summary = theme_summary.replace("); e-commerce", ", " + ", ".join(w for k, w in words if k in newer) + "); e-commerce")
        why += f"; EV's scope is out as well: the company buys such vehicles ('{h['ev_quote']}')" + ("; the 10-K names no crypto asset" if "CRYPTO" in newer else "")
        if "GENAI" in newer:
            why += f"; GENAI's scope is out: the 10-K names artificial intelligence as a tool or a matter of keeping up ('{h['ai_quote'].rstrip('.')}'), not as a substitute for carrying parcels"
        if "GLP1" in newer:
            why += "; the 10-K names no GLP-1 drug"
    key_tail = ("By the 10-K, missed volume projections\n  can leave too much capacity: the bear needs lower volume and lower yields together.")
    cat3 = (f"(3) The {fy_now} outlook — EPS ${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — " + (how if st else "no fiscal-year EPS range so far") + f", {lab(last_fy)}'s ${money(eps_now)} stands")
    if margin_guided:
        cat3 = cat3.replace("no revenue or margin guide in numbers", f"revenue growth of {fwd[0]:g}% and an operating margin of {fy_margin:g}% ({mgs[-1]['doc']})")
    if rg:
        cat3 = cat3.replace("no revenue or margin guide in numbers", f"revenue growth guide {fwd[0]:g}%" + (f" to {fwd[1]:g}%" if fwd[0] != fwd[1] else "") + f" for {fwd_period} ({rg['doc']}), no margin guide in numbers")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1]["release_time"]
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [x["source"] for x in dists] + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + ([dividend_src] if dividend_src else [])
           + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {company} ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution from {window[0]}" + "".join(f" (days before {x['effective']} as traded, with {x['of']})" for x in dists)})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "opm", "opm_bp", "eps_q", "eps_q_prior", "dom_pct", "ip_pct", "yield_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = f"Activity: {latest['sales_note']}; {latest['dom_note']}; {latest['ip_note']}; {latest['yield_note']}; {latest['margin_note']}; EPS {latest['eps_note']}"
    franchise_q = f"{latest['quarter'].split()[0]} U.S. domestic packages {latest['dom_pct']:+.1f}%, operating margin {latest['opm']:.2f}% ({latest['opm_bp']:+.0f}bp)"
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest[k] for k in latest_keys}
    R = repr
    # the engine's words for a renamed line and for the margin's basis follow the filings public on AS_OF (the numbers and rules do not change)
    if "ip_line" in latest:
        for a, b in (("International Priority volume, revenue, the", "international export volume, revenue, the"), ('"International Priority growth"', f'"{latest["ip_line"]} growth"'),
                     ("International Priority packages a day and the\n", "international export packages a day (International Priority and\n# International Economy, one line in the releases before fiscal 2013) and the\n")):
            assert engine.count(a) == 1, a
            engine = engine.replace(a, b)
        engine = engine.replace("International Priority packages {", "international export packages {").replace("International Priority ({", "international export ({")
        engine = engine.replace("International Priority {", "international export {")
        assert engine.count("International Priority") == 1, "an International Priority label the export line needs its own words for"
    if latest.get("us_lines"):        # (FDX 2022-2026) one Federal Express segment: one U.S. total; the yield keeps the scope of the former FedEx Express line
        for a, b in (("U.S. domestic packages a day at FedEx Express and FedEx Ground together,", "U.S. domestic packages a day (one total since FedEx Express and FedEx Ground became one segment),"),
                     ("U.S. domestic revenue per package at FedEx Express (its operating statistics);", "U.S. domestic revenue per priority and deferred package, weighted by volume (the former FedEx Express line);"),
                     ("(both package networks)", "(all services)")):
            assert engine.count(a) == 1, a
            engine = engine.replace(a, b)
    if recast_cal:
        a = '_SPAN             = f"FY{_FY[0] % 100:02d}-FY{_FY[-1] % 100:02d}"'
        assert engine.count(a) == 1
        engine = engine.replace(a, '_SPAN             = f"FY{_FY[0] % 100:02d}-CY{_FY[-1] % 100:02d}"')
    if any(p.get("oi_own") for p in public):
        a = "# reported, one-off charges in (no release prints operating income without them)"
        assert engine.count(a) == 1
        engine = engine.replace(a, "# reported, or without the listed one-off charges in a quarter whose release prints it that way")
    if any(g[2] is None and g[1] > 0 for g in h["groups"]):      # a segment acquired in the year: no year-earlier revenues in the release's table
        a = 'if lc is not None else "between the segments",'
        assert engine.count(a) == 1
        engine = engine.replace(a, 'if lc is not None else "between the segments" if v < 0 else "no year-earlier revenues",')
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {dists[-1]["business_line"] if dists else h["business_line"]}
Generated by retro/build_fdx.py from retro/facts/FDX.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); package delivery "
               "signals with FedEx's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{h["kind"]}",
    "risk": 2,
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

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{extended}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {normalization}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # {prev_margin_note}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided operating margin step" if margin_guided else h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's U.S. domestic package growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"the fiscal-year revenue growth guide" if margin_guided else f"the {fwd_period} revenue growth guide" if rg else "no revenue guide in numbers: the latest quarter's revenue growth as reported"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"a fiscal-year operating margin guide: the guided step from PREV_FY_MARGIN; the signal uses it" if margin_guided else "no margin guide, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.2f}
FY_REVENUE_LABEL = {R(f"{fwd_label}, applied to the year" + (f"; the base is FY{last_fy % 100:02d} revenues, {dists[-1]['of']} still in them" if cal and not recast_cal else ""))}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # diluted shares, bn (the print's weighted average)
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/FDX)")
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
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
