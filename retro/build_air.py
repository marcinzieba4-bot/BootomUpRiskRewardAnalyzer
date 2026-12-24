#!/usr/bin/env python3
"""
Build AIR retrospective models from the dated fact sheet (retro/facts/AIR.json).

The series key is AIR; the company is European Aeronautic Defence and Space Company EADS N.V. (Euronext Paris: EAD, euros; price key
AIR.PA), from 2 January 2014 under later names and the symbol AIR ('company_names', each from the day it applies). Paris trading days, retro method r2. For each as-of date the builder
  1. selects only the history vintage, prints, outlooks, dividends and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "AIR"):
  - EPS is the company's EPS* before goodwill and exceptionals for 2001 to 2003, where a register document prints it, and as reported from 2004;
    from 2011 its EPS* before one-offs, each year from the day the company first prints it ('eps_restated' where that is a later quarter),
  - a year that is a loss, or whose listed one-time effects exceed its profit, is excluded ('eps_excluded', the NKE FY2018,
    XOM FY2020 and ENI encoding): it leaves the EPS history and its own days leave the P/E window; revenue and shares stay,
  - current-FY EPS: the latest EPS figure of the year's outlooks ("about €1.95"); EBIT, floors and words give no field, and with no figure the
    last full year in the history stands,
    a withdrawn outlook voids the year's earlier ones ('withdrawn', 2020),
  - forward revenue growth: the latest revenue growth figure of the year's outlooks, else the latest quarter's reported growth,
  - guided margin step: none; the margin signal takes the latest quarter's EBIT* margin change,
  - the P/E window runs from 2001-09-03, the first close of the price series (method r2, "A listing inside the window"),
  - a date on which a results release is out that no permitted source holds is refused ('refused', 2022-2026; GATE.md).

Usage (from the repo root):
  python3 retro/build_air.py 2008-02-29 [...] [--out DIR]
  python3 retro/build_air.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_air.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_air.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_air.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_air.py --weekly 2022-01-01 2026-12-18
  python3 retro/build_air.py --gate-md                          # staging/retrospective/AIR/GATE.md
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/AIR/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "AIR.json")
ENGINE = os.path.join(HERE, "templates", "air_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "AIR")
SYMBOL = "AIR.PA"                     # the price series' key (retro_tool reads YAHOO_SYMBOL from each model)
YAHOO_FACTORS = {}                    # Yahoo books no factor on the series: any other needs its encoding first
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-12, -3, 7, 27), "ebit_margin": (-1470, -730, 0, 260), "book": (-21, -8, 5, 39), "deliveries": (-18, -7, 5, 18),
                     "fcf_margin": (-840, -430, -30, 520)}
RULE_T_UNITS = {"sales": 1, "ebit_margin": 10, "book": 1, "deliveries": 1, "fcf_margin": 10}      # every signal is higher-is-better
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "ebit_margin", "ebit_margin_bp", "book_b",
              "book_pct", "deliv_pct", "fcf_margin", "fcf_margin_bp", "ytd", "eps_q", "eps_q_prior", "next_print", "ebit_note", "fy_actual",
              "eps_restated",               # the first figure without one-offs for a year already in the history (2010-2013)
              "book_note",                  # (2018-2021) aircraft on order, where the release gives no order book in euros or no comparison
              "deliv_note",                 # (2022-2026) the year's deliveries, where no document of the date gives the quarter's
              "prev_sales"}                 # (2022-2026) the period before the quarter, where its own release is in no permitted source
# (2018-2021) the engine's passages that need an order book in euros: from the first release without one on, None scores BASE and prints n/r (the rule
# for a figure a company stops publishing: the signal keeps its name, thresholds and weight, and no other measure replaces it)
ENGINE_NO_BOOK = (('float(LATEST["book_pct"]), True,', '_f(LATEST["book_pct"]), True,   # None: the release gives no comparable value in euros; scored BASE'),
                  ("""order book €{L['book_b']:.1f}B ({L['book_pct']:+.1f}%); free""", """{_book}; free"""),
                  ("""print(f"  {FY_E} = {FY_PREV}""", """_book = f"order book €{L['book_b']:.1f}B ({L['book_pct']:+.1f}%)" if L['book_pct'] is not None else f"order book: {L['book_note']}"
print(f"  {FY_E} = {FY_PREV}"""))
# (2022-2026) the same for a quarter's deliveries that no document public on the date gives; used on such a print's own dates only
ENGINE_NO_DELIV = (('float(LATEST["deliv_pct"]), True,', '_f(LATEST["deliv_pct"]), True,   # None: no document public on AS_OF gives the quarter; scored BASE'),)
GUIDE_KEYS = {"fy", "published", "source", "doc", "words", "translation"}
GUIDE_FIGURES = {"eps", "eps_bound", "eps_words", "rev_growth"}      # a figure is a field; a floor (eps_bound) or words (eps_words, 2014-2017) are shown only
NOTE_KEYS = {"kind", "published", "source", "text"}
NOTE_KINDS = ("a400m", "a380", "a350", "deals", "bae", "governance", "buyback", "name", "restructuring", "policy",      # from a350 on: 2010-2013
              "a320", "a330", "dassault", "launchers", "portfolio", "compliance", "bombardier", "management",      # 2014-2017
              "accounting", "covid", "tariffs",      # 2018-2021
              "sanctions", "space", "suppliers", "targets")      # 2022-2026
NOTE_YEARS, NOTE_YEARS_FROM = 3, "2014-01-01"      # (2014-2017) a note older than three years is no longer shown
SOURCE_KEYS = ("published", "filed", "title", "url", "supports")      # the documents' addresses carry a later name: never printed
# what a full-year release replaces in the vintage until the next registration document
ACTUAL_KEYS = ("prev_fy_ebit_margin", "prev_fy_ebit_margin_note", "prev_fy_sales_growth", "prev_fy_ebit_m", "prev_fy_ebit_prior_m", "check_net_margin", "check_net_margin_note",
               "tax_rate", "tax_note", "cash_label", "net_cash_b", "fcf_b", "groups", "groups_basis")


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def rule_t_value(r):
    """One annual rule-T value from its raw figures (the year before first): a growth rate, or a margin change where revenues stand beside it."""
    if "sales_m" in r:
        (a0, a1), (p0, p1) = r["sales_m"], r["m"]
        return round((p1 / a1 - p0 / a0) * 10000, 1)
    return round((r["m"][1] / r["m"][0] - 1) * 100, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, False), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        assert n >= 2, (k, "rule T needs at least two annual values")
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(2 * v[0] - med), r(v[0]), r(med), r(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's rates from its raw published figures (they must match)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
    m, m0 = r["ebit_m"] / r["rev_m"] * 100, r["ebit_prior_m"] / r["rev_prior_m"] * 100
    c, c0 = r["ytd_fcf_m"] / r["ytd_rev_m"] * 100, r["ytd_fcf_prior_m"] / r["ytd_rev_prior_m"] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_m"], r["rev_prior_m"]), "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1),
            "book_b": round(r["book_m"] / 1000, 3) if r["book_m"] else None, "book_pct": pct(r["book_m"], r["book_prior_m"]) if r["book_prior_m"] else None, "deliv_pct": pct(r["deliv"], r["deliv_prior"]) if r["deliv"] is not None else None,
            "fcf_margin": round(c, 2), "fcf_margin_bp": round((c - c0) * 100, 1)}
    for k, v in want.items():
        assert p[k] is v is None or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert p["book_pct"] is not None or p.get("book_note"), (p["quarter"], "no order book growth and no note on it")
    assert p["deliv_pct"] is not None or p.get("deliv_note"), (p["quarter"], "no deliveries of the quarter and no note on it")


BASIS_2003 = ("two bases: 2001 to 2003 are the company's EPS before goodwill and exceptionals (amortisation of goodwill, fair-value adjustments from the EADS, Airbus and MBDA "
              "combinations, the dilution gain of 2001), 2004 on is EPS as reported unless a year's note below says otherwise")
BASIS_2004 = "EPS as reported unless a year's note below says otherwise"      # (2014-2017) once 2003 has left the ten years


def check_price_basis(facts, px, as_of):
    """The prices must be the listed share's as traded: single prices the company's documents print."""
    pb = facts["price_basis"]
    near = lambda a, b: abs(a - b) < 0.0051
    for x in pb["points"] + facts["price_points_2010_2013"] + facts["price_points_2022_2026"]:
        if x["published"] <= as_of:
            have = (max(v[0] for d, v in px.items() if d[:4] == x["day"]) if x["field"] == "highest price" else px[x["day"]][{"high": 0, "low": 1, "close": 2}[x["field"]]])
            assert near(have, x["value"]), (x, have, "the prices are not as traded")
    # (2014-2017) the reports print the average opening price of the 20 trading days to each vesting date of the share plan
    c = retro_tool.chart(SYMBOL)
    opens = {dt.datetime.fromtimestamp(t + c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): o for t, o in zip(c["timestamp"], c["indicators"]["quote"][0]["open"])}
    for x in facts["price_averages_2014_2017"] + facts["price_averages_2018_2021"]:
        if x["published"] <= as_of:
            v = [opens[d] for d in sorted(px) if d <= x["last_day"]][-x["days"]:]
            assert near(sum(v) / len(v), x["value"]), (x, sum(v) / len(v), "the prices are not as traded")


def refused(as_of, facts):
    """The reason a date cannot be built (None: it passes the gate): a results release is out that no permitted source holds."""
    return next((x["why"] for x in facts["refused"] if x["from"] <= as_of < x["before"]), None)


def write_gate_md(facts, days, out):
    """GATE.md: the weekly dates of each refused stretch, with the reason and the documents that would reopen them."""
    with open(os.path.join(out, "GATE.md"), "w", encoding="utf-8") as fh:
        fh.write("# AIR: the buildability gate\n\nGenerated by `retro/build_air.py --gate-md` (retro/README.md, \"AIR 2022-2026\"). Every weekly date from 2008 to 2026-12-18 that is not listed here is built.\n")
        week = weekly_dates(facts["refused"][0]["from"][:4] + "-01-01", days[-1], days, facts["prints"])
        for x in facts["refused"]:
            ds = [d for d in week if x["from"] <= d < x["before"]]
            fh.write(f"\n## {ds[0]} to {ds[-1]}: {len(ds)} refused\n\nReason: {x['why']}.\n\nWhat would reopen them: {x['reopens']}, from a source whose robots.txt and terms permit this use.\n\n"
                     + "\n".join(", ".join(ds[i:i + 10]) for i in range(0, len(ds), 10)) + "\n")


def build(as_of, facts, raw, spx, engine, out):
    if refused(as_of, facts):
        sys.exit(f"{as_of}: refused, {refused(as_of, facts)}")
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Paris trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
               for v in chart.get("events", {}).get("splits", {}).values()}
    assert factors == YAHOO_FACTORS, (as_of, "the price series' factors differ from the encoded ones", factors)
    px = dict(raw)
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for k in ("events", "splits", "distributions"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the AIR builder has no encoding for {k} yet; decide one first")
    live = sorted(k for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    if set(live) - {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}:
        sys.exit(f"{as_of}: live themes {live} need their reading for the company decided first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}      # an excluded year is still reported
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next registration document
    h["extended"], eps_sources = "", []
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):           # the registration document, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:            # an excluded year: reported, but out of the EPS history
                h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
            else:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            eps_sources.append(a["eps_source"])
            # (2010-2013) a results release without an average share count adds none: it enters with the registration document
            h.update(fy_label=a["fy_label"], revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]}, shares_m={**h["shares_m"], **({y: a["shares_m"]} if "shares_m" in a else {})},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}', extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})',
                     **{k: a[k] for k in ACTUAL_KEYS})
        x = p.get("eps_restated")                      # the company's first figure for a year without its one-offs, public after the vintage
        if x and p["published"] > h["published"] and str(x["fy"]) in h["eps_normalized"]:
            assert x["replaces"] in h["normalization"], (p["quarter"], "the year's own note differs")
            h["eps_normalized"] = {**h["eps_normalized"], str(x["fy"]): x["eps"]}
            h["normalization"] = h["normalization"].replace(x["replaces"], x["note"])
            if "revenue_eur_b" in x:                   # (2014-2017) a year restated for new accounting rules: its revenues with it
                h["revenue_eur_b"] = {**h["revenue_eur_b"], str(x["fy"]): x["revenue_eur_b"]}
            h["extended"] += f', FY{x["fy"] % 100:02d} EPS{" and revenues" if "revenue_eur_b" in x else ""} from {p["source"]} ({p["published"]})'
    last_count = h["shares_m"][max(h["shares_m"])]      # (2018-2021) the last average share count printed: display only once its year has left
    # (2010-2013) the ten fiscal years to the latest one: a results release's year beyond ten drops the earliest, excluded or not (the SGO rule)
    while len(reported(h)) > 10:
        y0 = str(min(reported(h)))
        if y0 in h["eps_excluded"]:
            t = f'; FY{y0[2:]} is excluded: {h["eps_excluded"][y0]}'
            assert t in h["normalization"], (as_of, y0)
            h["normalization"] = h["normalization"].replace(t, "")
        for x in [p["fy_actual"] for p in facts["prints"] if p.get("fy_actual")] + [p["eps_restated"] for p in facts["prints"] if p.get("eps_restated")]:
            if str(x["fy"]) == y0 and x.get("eps_normalized", x.get("eps")) is not None:      # (2018-2021) an included year's own note leaves with it
                h["normalization"] = h["normalization"].replace(f'; {x.get("normalization_note", x.get("note"))}', "")
        for k in ("eps_normalized", "eps_excluded", "revenue_eur_b", "shares_m"):
            h[k] = {y: v for y, v in h[k].items() if y != y0}
        if y0 == "2000":
            h["revenue_label"] = "revenues"            # the pro forma year has left
        if y0 == "2003":                               # (2014-2017) the last year before goodwill and exceptionals has left
            assert BASIS_2003 in h["normalization"], as_of
            h["normalization"] = h["normalization"].replace(BASIS_2003, BASIS_2004)
        h["extended"] += f" (FY{y0[2:]} leaves: the ten fiscal years to the latest one)"
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = tuple(latest.get("prev_sales") or (public[i - 1]["sales_pct"], public[i - 1]["quarter"]))
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)                            # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlook for the current fiscal year: EBIT, floors and words give no field (the UNP 2016 and UNH rules); from 2011 an EPS and in 2012
    # a revenue growth figure do, and the latest figure stands while a later outlook gives only a floor or words ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) - GUIDE_FIGURES - {"withdrawn"} == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet")
    gone_guides = [i for i, g in enumerate(guides) if g.get("withdrawn")]
    if gone_guides:                                # (2018-2021) a withdrawal voids every earlier outlook for its year (the LOW 2020 rule)
        guides = guides[gone_guides[-1]:]
    ga = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]                    # the last full year's EPS stands (the rollover rule)
    gap = "".join(f"; FY{y % 100:02d} is excluded: {excluded[y]}" for y in range(last_fy + 1, cur_fy))
    eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s €{money(eps_now)} stands" + (
        f" (FY{last_fy + 1} is excluded)" if cur_fy - last_fy == 2 else f" (FY{last_fy + 1} to FY{cur_fy - 1} are excluded)" if gap else "")
    eps_guides, rev_guides = [g for g in guides if "eps" in g], [g for g in guides if "rev_growth" in g]
    if eps_guides:
        ge = eps_guides[-1]
        eps_now, gap = ge["eps"], ""
        eps_label = f"{fy_e}: the outlook's figure of about €{money(eps_now)} before one-offs, {ge['doc']}"
    elif ga and "eps_bound" in ga:
        eps_label = f"{fy_e}: the outlook gives a floor ({ga['eps_bound']}), no figure, so FY{last_fy % 100:02d}'s €{money(eps_now)} stands"
    elif ga and "eps_words" in ga:                 # (2014-2017)
        eps_label = f"{fy_e}: the outlook speaks of EPS in words ({ga['eps_words']}), so FY{last_fy % 100:02d}'s €{money(eps_now)} stands" + (f" (FY{last_fy + 1} is excluded)" if gap else "")
    q2, g_now = latest["quarter"][:2], latest["sales_pct"]
    fwd = [g_now] * 2
    fwd_label = f"no {fy_now} revenue guide in numbers, {latest['quarter']} reported growth"
    fwd_short, fwd_period = f"{q2} reported revenue growth", latest["quarter"]
    fwd_kind = f"no revenue guide in numbers: {latest['quarter']} reported growth"
    fy_rev_label = f"{latest['quarter']} reported growth, applied to the year"
    if rev_guides:
        gr = rev_guides[-1]
        g_now = gr["rev_growth"]
        fwd = [g_now] * 2
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue outlook of around {g_now:g}%", f"{fy_now} revenue outlook", fy_now
        fwd_kind, fy_rev_label = f"revenue growth of around {g_now:g}% in the {gr['doc']}", f"the outlook of the {gr['doc']}"
    fy_rev_b = last_rev * (1 + g_now / 100)
    guide_text = (f"{fy_now} outlook ({ga['doc']}): '{ga['words']}'" + (f" (translation: {ga['translation']})" if ga["translation"] else "") + ("; no figure for EPS or revenue growth" if not (eps_guides or rev_guides) else "; EPS is a field, revenue growth has no figure" if not rev_guides
                     else "; EPS and the revenue growth of around " + f"{g_now:g}% are fields")
                  if ga else f"{fy_now}: no outlook yet")
    margin_guided = False                          # no margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_ebit_margin"]
    # the latest dated note of each kind: the A400M and the A380 programmes
    kinds = {}
    for n in facts["notes"]:
        assert set(n) - {"capital"} == NOTE_KEYS and n["kind"] in NOTE_KINDS, (n, "a note with no encoding yet")
        if n["published"] <= as_of:
            if as_of >= NOTE_YEARS_FROM and n["published"] <= minus_years(as_of, NOTE_YEARS):
                kinds.pop(n["kind"], None)
                continue
            kinds[n["kind"]] = n
    notes = [kinds[k] for k in NOTE_KINDS if k in kinds]
    capital = kinds.get("buyback", {}).get("capital")

    # ── dividend: the latest annual dividend proposed, from the latest document that states one ──
    divs = [(d["published"], d["annual"], d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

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
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    first_day = window[0]
    gone = sorted({fy(d) for d in window} & set(excluded))         # an excluded year's own days leave the window
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(first_day)).days / 365.25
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
    key_tail = "Aircraft are priced in dollars\n  and built largely in euros; the bear needs weak traffic or a weak dollar to reach the order book."
    scoped = "OFFSHORE is scoped to IT services"
    if "CLOUD" in live:                                # live from 2012-10-30: read on the words of the registration document in force (the SGO rule)
        for th in [t for t in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1") if t in live]:      # each on its latest reading public (2014-2017)
            rd = [t for t in facts["theme_reads"] if t["theme"] == th and t["published"] <= as_of]
            assert rd and rd[-1]["applies"] is False, (as_of, th, "read the theme on the company's own words first")
            scoped += "; " + rd[-1]["text"]
    for x in facts["kind_reads"]:                      # (2014-2017) the newest report's words on the cycle
        if x["published"] <= as_of:
            h["why"], h["why_source"] = x["why"], x["source"]
    why = ("aircraft, helicopters, space and defence systems, sold to airlines, lessors and governments; " + h["why"]
           + "; no disruption theme in the registry is live for an aerospace company on this date (" + scoped + "), so the watch list is empty")
    cat3 = f"(3) The {fy_now} outlook: {ga['translation'] or ga['words']} ({ga['doc']})" if ga else f"(3) The {fy_now} outlook — none given yet"
    raw_l = latest["raw"]
    cat4 = (f"(4) Airbus deliveries — {raw_l['deliv']} in {latest['quarter']} against {raw_l['deliv_prior']} a year before ({latest['deliv_pct']:+.1f}%): cash comes mostly on delivery"
            if latest["deliv_pct"] is not None else f"(4) Airbus deliveries — {latest['deliv_note']}: cash comes mostly on delivery")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "public by that day's Paris close" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public by the close)"
        if "after the Paris close" in same_day[-1]["release"]:      # (2022-2026) an evening release, used from the next trading day
            tag = f"(first trading day after the {same_day[-1]['quarter']} release)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    names = [x for x in facts["company_names"] if x["published"] <= as_of and x["effective"] <= as_of]      # (2014-2017) the name and symbol of the day
    if names:
        company, listed = names[-1]["name"], names[-1]["listed_symbol"]
    for x in facts["business_lines"]:
        if x["published"] <= as_of:
            h["business_line"] = x["text"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + eps_sources + [p["source"] for p in prints] + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + [n["source"] for n in notes]
           + [x["source"] for x in names[-1:]] + ([h["why_source"]] if "why_source" in h else [])
           + [next(t for t in reversed(facts["theme_reads"]) if t["theme"] == th and t["published"] <= as_of)["source"] for th in live if th not in ("OFFSHORE", "CLOUD") or th == "CLOUD" and as_of >= NOTE_YEARS_FROM])
    sources = [dict(id=i, **{k: facts["sources"][i][k] for k in SOURCE_KEYS}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices of the Euronext Paris share (euros) and the S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "ebit_margin", "ebit_margin_bp", "book_b", "book_pct", "deliv_pct", "fcf_margin", "fcf_margin_bp", "ytd", "eps_q",
                   "eps_q_prior")
    if any(p["book_pct"] is None for p in public):      # (2018-2021) from the first release without an order book in euros on
        latest_keys += ("book_note",)
        for a, b in ENGINE_NO_BOOK:
            engine = engine.replace(a, b)
    if latest["deliv_pct"] is None:                    # (2022-2026)
        for a, b in ENGINE_NO_DELIV:
            assert engine.count(a) == 1
            engine = engine.replace(a, b)
    book = f"order book €{latest['book_b']:.0f}B ({latest['book_pct']:+.1f}%)" if latest["book_pct"] is not None else f"order book: {latest['book_note']}"
    shares = {int(k): v for k, v in h["shares_m"].items()}
    volumes = (f"Airbus delivered {raw_l['deliv']} aircraft in {latest['quarter']} ({raw_l['deliv_prior']} a year before)" if latest["deliv_pct"] is not None else f"Airbus delivered {latest['deliv_note']}") + (f"; EBIT*: {latest['ebit_note']}" if latest["ebit_note"] else "")
    lead_name, lead_v = max(((n, v) for n, v, _ in groups), key=lambda x: x[1])
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    pays = f"dividend €{dividend:.2f} a year" if dividend else "no dividend"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_air.py from retro/facts/AIR.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "AIR"            # the archive's series key
LISTED_SYMBOL = {R(listed)}          # {exchange}, the primary listing
YAHOO_SYMBOL = "AIR.PA"        # the price series' key
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); aerospace signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF) ──────────
CURRENT_PRICE   = {close:.2f}   # EUR, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {first_day} .. AS_OF, {"the price series' own start" if first_day == h["pe_window_start"] else "ten years"}{"; the excluded years' days left out" if gone else ""}
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, EUR bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average shares outstanding, millions{"" if shares else f": no count is printed for these years; {last_count:.1f}, the last one printed, stands in the display"}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_ebit_margin"]}   # EBIT* margin, {h["prev_fy_ebit_margin_note"]}
CHECK_NET_MARGIN = {h["check_net_margin"]}   # {h["check_net_margin_note"]}, %, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "EBIT* margin change (quarter)"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}{gap}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {(shares[max(shares)] if shares else last_count) / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%, EBIT* €{h['prev_fy_ebit_m']:,.0f}M against €{h['prev_fy_ebit_prior_m']:,.0f}M; {lead_name} {lead:.0f}% of revenues; {book}")}
BALANCE_TEXT    = {R(f"{h['cash_label']} year-end net cash €{h['net_cash_b']:.2f}B, {h['cash_label']} free cash flow before customer financing €{h['fcf_b']:.2f}B, {pays}")}
VOLUMES_TEXT    = {R(volumes)}
DATED_NOTES     = {R([n["text"] for n in notes])}
CAPITAL_RETURN  = {R(pays + (f"; {capital}" if capital else ""))}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none live"
THEME_SIGNAL_TRIGGER = "No live disruption theme"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/AIR)")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: the refused dates")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    if a.gate_md:
        write_gate_md(facts, [d for d in sorted(raw) if d <= "2026-12-18"], os.path.abspath(a.out))
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        if a.weekly and refused(d, facts):
            print(f"{d}  refused: {refused(d, facts)}")
            continue
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
