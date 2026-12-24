#!/usr/bin/env python3
"""
Build DE retrospective models from the dated fact sheet (retro/facts/DE.json).

The DE sibling of build_hal.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with Deere's own
farm and construction equipment signals (retro/templates/de_engine.py.tmpl) and its fiscal year to October 31. For each as-of date the builder
  1. selects only the history vintage, prints, outlooks, dividends and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's series is adjusted for the 2-for-1 split of 2007-12-04,
     before every date built, so the close is the price as traded and the window is on one share basis (the fact sheet halves every
     per-share figure printed before the split, once),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any DE model was built; retro/README.md, "DE"):
  - EPS history: GAAP diluted EPS from continuing operations, the ten years of the 10-K's own table; 2001 (a loss at GAAP), 2002, 2006 and
    2009 use the company's figures without special items (the ACN rule),
  - current-FY EPS: the latest outlook for the year's consolidated GAAP net income in dollars, over the diluted shares of the release that gives it
    (the KMI, OKE, TRGP and VMC rule); a release without a full-year figure leaves the last one standing,
  - forward growth: the outlook for the next quarter's equipment net sales, less the currency effect it says it includes (method r2's first
    choice, a local-currency guide), a range at its midpoint; an outlook that states no currency effect is used as published,
  - guided margin step: none (no margin outlook in numbers); the margin signal uses the latest quarter's change,
  - the outlook for the full year's equipment sales sets the segment bridge only, with credit and other revenues held at the last year's level.
From the Q4 FY2018 release the company gives no outlook for a quarter: BASE takes the full year's, less its currency effect (method r2's fallback). From the
Q4 FY2019 release it gives equipment sales outlooks by division only; no company figure is stated and none is derived (the MSFT and NFLX segment rule), so BASE
is the latest quarter's equipment sales growth (the UNP rule), which also sets the bridge. A net income outlook as a range counts at its midpoint; one given with
and without tax-law charges counts without them (the ACN rule). A withdrawn outlook (2020-03-23) voids the ones before it for its year (the LOW 2020 rule).
From the Q1 FY2021 release two segments replace agriculture and turf: the farm signal is n/r and scores BASE, and none replaces it (the IBM, BKR and SPGI reading).
The revenue history and the pretax margin are the consolidated company's, credit included; the outlook, two divisions' sales and the equipment margin
are the equipment operations'. From the Q3 FY2009 release the farm division is "Agriculture and turf" (two divisions combined), against the
year-ago quarter as that release combines it. The sheet's 'notes' (costs announced outside an outlook) are display only.
The kind is DURABLE until a 10-K calls sales of the company's own equipment cyclical (the FY2024 one, 2024-12-12), then CYCLICAL (the CAT and MU rule; label only). OFFSHORE is scoped to IT services; a later theme needs its reading on the
10-K then current ('theme_reads'). Any other live theme, any event, change of name or later split is refused until its encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a print in a print's week. Every
results release of 2007-2009 came out before the open on a Wednesday.

Usage
  python3 retro/build_de.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_de.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_de.py --weekly 2014-01-06 2017-12-29      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_de.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_de.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_de.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/DE/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "DE.json")
ENGINE = os.path.join(HERE, "templates", "de_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "DE")
SYMBOL = "DE"
SPLIT = "2007-12-04"            # Yahoo's last split; the per-share figures printed before it are halved in the fact sheet
NI_GUIDE_AS_EPS = True          # the README rule; False (sens_de.py only): the last full year's EPS stands
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"ag_sales": (-70, -31, 8, 31), "cf_sales": (-47, -18, 12, 54), "sales": (-45, -19, 8, 32),
                     "eop_margin": (-1910, -920, 60, 550), "pt_margin": (-1690, -820, 60, 450)}
RULE_T_UNITS = {"ag_sales": 1, "cf_sales": 1, "sales": 1, "eop_margin": 10, "pt_margin": 10}
RAW_KEYS = {k + s for k in ("ag", "cf", "ns", "eop", "rev", "pt") for s in ("_m", "_prior_m")}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "ag_label", "sales_b", "sales_pct", "ag_pct", "cf_pct",
              "eop_margin", "eop_margin_bp", "pt_margin", "pt_margin_bp", "rev_b", "rev_pct", "eps_q", "eps_q_prior", "eps_printed", "per_share_divided_by",
              "diluted_shares_m", "diluted_shares_printed_m", "items_note", "net_debt_m", "fs_debt_m", "net_debt_date", "capex_note", "buyback_note", "outlook",
              "next_print", "fy_actual", "ag_split"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "sales_growth", "equipment_sales_b", "pretax_margin",
            "pretax_margin_note", "tax_rate", "tax_note", "groups", "groups_basis"}
FYA_OPT = {"eps_source", "eps_note"}               # the company's figure without one-offs, where the slides of the same 8-K print it
GUIDE_KEYS = {"published", "source", "doc", "fy", "next_q", "q_sales_pct", "q_currency_pp", "q_sales_lc", "fy_sales_pct", "fy_currency_pp", "ni_m", "shares_m",
              "eps", "quotes"}
GUIDE_OPT = {"q_sales_range", "fy_sales_range", "currency_source", "currency_quote", "ni_range", "ni_gaap_m"}      # a range in percent; a currency effect only the slides of the same 8-K state
WITHDRAWN_KEYS = {"published", "source", "doc", "fy", "withdrawn", "quote"}                 # a filing that withdraws the outlook for a year
NOTE_KEYS = {"published", "source", "topic", "text", "quote"}
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
usd_b = lambda m: f"${m / 1000:.1f}B" if m % 100 == 0 else f"${m / 1000:.3f}".rstrip("0") + "B"      # "$2.1B", "$2.65B", "$3.275B"
span = lambda r, v: f"{v:+d}%" if not r else f"{r[0]:+d} to {r[1]:+d}%"                              # "+15%", "+16 to +18%"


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


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    want = {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]), "cf_pct": pct(r["cf_prior_m"], r["cf_m"])}
    if r["ag_m"] is None:                          # the farm division's line has ended: two segments in its place, display only
        assert p["ag_pct"] is None and r["ag_prior_m"] is None and len(p["ag_split"]) == 2, (p["quarter"], "the lines that replace the farm division")
        for j in (1, 2):
            assert abs(sum(x[j] for x in p["ag_split"]) + r[("cf_m", "cf_prior_m")[j - 1]] - r[("ns_m", "ns_prior_m")[j - 1]]) <= 1, (p["quarter"], "segments")
        assert all(pct(x[2], x[1]) == x[3] for x in p["ag_split"]), p["quarter"]
    else:
        want["ag_pct"] = pct(r["ag_prior_m"], r["ag_m"])
    for k, s in (("eop", "ns"), ("pt", "rev")):
        a, b = r[k + "_m"] / r[s + "_m"] * 100, r[k + "_prior_m"] / r[s + "_prior_m"] * 100
        want.update({k + "_margin": round(a, 2), k + "_margin_bp": round((a - b) * 100 + 0.0, 1)})
    for k, v in want.items():
        assert abs(p[k] - v) < 0.051 if k.endswith("_bp") else abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    f = 2 if p["published"] < SPLIT else 1         # a figure printed before the split is converted once, a later one not at all
    assert p["per_share_divided_by"] == f and abs(p["eps_printed"][0] / f - p["eps_q"]) < 1e-4 and abs(p["diluted_shares_printed_m"] * f - p["diluted_shares_m"]) < 0.06, (p["quarter"], "split basis")
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and FYA_KEYS <= set(a) <= FYA_KEYS | FYA_OPT and a["fy"] == p["fy"] and a["eps_normalized"] > 0, (p["quarter"], "fy_actual (a loss year needs its encoding first)")


def check_guide(g):
    """Re-derive an outlook's local-currency growth and its EPS from the published figures."""
    assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_OPT, (g["doc"], sorted(set(g) ^ GUIDE_KEYS), "an outlook field with no encoding yet")
    for k in ("q_sales", "fy_sales"):              # a range: its midpoint is the stored percentage
        if g[k + "_pct"] is None:                  # no outlook for the quarter, or none for the company's equipment sales
            assert k + "_range" not in g and g["q_sales_pct"] is None, (g["doc"], k)
            continue
        a, b = g.get(k + "_range", [g[k + "_pct"]] * 2)
        assert a <= b and a + b == 2 * g[k + "_pct"], (g["doc"], k, "midpoint")
    assert g["q_sales_lc"] == (None if g["q_sales_pct"] is None else g["q_sales_pct"] - (g["q_currency_pp"] or 0)), (g["doc"], "currency")
    assert "ni_range" not in g or sum(g["ni_range"]) == 2 * g["ni_m"], (g["doc"], "net income midpoint")
    assert (g["ni_m"] is None) == (g["eps"] is None) and (g["eps"] is None or abs(g["eps"] - g["ni_m"] / g["shares_m"]) < 6e-4), (g["doc"], "net income over shares")


def farm_line_ended(engine, p):
    """The engine text for a print without the farm division's line: the signal keeps its name, thresholds and weight, is n/r and scores BASE; the
    two segments that replace it are shown in the text."""
    two = " and ".join(f"{n.lower()} sales {g:+.1f}%" for n, _, _, g in p["ag_split"])
    for a, b in (('float(LATEST["ag_pct"])', "None"),
                 ("# the farm equipment division's sales in the text (every release states them)\n", "# the farm equipment division's line has ended; the two segments that replace it in the text\n"),
                 ("""f"{L['ag_label'].lower()} sales went from {_now(PREV_AG[0], '%')} ({PREV_AG[1]}) to {L['ag_pct']:+.1f}% ({L['quarter']})\"""", f'"{two} ({p["quarter"]}), agriculture and turf no longer reported"'),
                 ("""{L['ag_label'].lower()} "\n      f"{L['ag_pct']:+.1f}%, construction""", f"""{two}, "\n      f"construction"""),
                 ("""the next read on {L['ag_label'].lower()} sales ({L['ag_pct']:+.1f}% now)""", "the next read on farm equipment sales (two segments now)"),
                 ("""f"{L['ag_label'].lower()} sales {L['ag_pct']:+.1f}% and construction""", f"""f"{two}, construction""")):
        assert engine.count(a) == 1, a
        engine = engine.replace(a, b)
    return engine


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert as_of >= SPLIT and retro_tool.split_factor(chart, as_of) == 1.0 and not [x for x in facts["splits"] if x["published"] <= as_of and x["effective"] > SPLIT], \
        "a later split needs its encoding first"
    px = raw
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    guides = [g for g in facts["guides"] if g["published"] <= as_of]
    voids = [g for g in guides if g.get("withdrawn")]      # filings that withdraw a year's outlook
    assert all(set(g) == WITHDRAWN_KEYS for g in voids), "a withdrawal with no encoding yet"
    guides = [g for g in guides if not g.get("withdrawn")]
    for g in guides:
        check_guide(g)
    for k in ("events", "company_names"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (k, "needs its encoding first")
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
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}       # an excluded year is still reported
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
            for gone_ in sorted(yy for yy in h["eps_normalized"] if int(yy) <= a["fy"] - 10):      # a company figure whose year leaves the ten leaves the note
                h["normalization"] = re.sub(rf"\b{gone_} \(.*?\), (?=\d)", "", h["normalization"])
                h["normalization"] = re.sub(rf"\b{gone_} \([^)]*\) and (\d{{4}} \([^)]*\)) are the company's own figures without special items, .*? halved",
                                            r"\1 is the company's own figure without special items", h["normalization"])      # one company figure left
                h["normalization"] = re.sub(rf"\b{gone_} \([^)]*\) and (\d{{4}} \([^)]*\)) are the company's own figures, without special items and without tax-law adjustments",
                                            r"\1 is the company's own figure without tax-law adjustments", h["normalization"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                d = {**h[k], y: a[k]}
                h[k] = {yy: d[yy] for yy in sorted(d, key=int) if int(yy) > a["fy"] - 10}
            h.update(fy_label=a["fy_label"], prev_fy_sales_growth=a["sales_growth"], prev_fy_pretax_margin=a["pretax_margin"],
                     prev_fy_pretax_margin_note=a["pretax_margin_note"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"], equipment_sales_b=a["equipment_sales_b"],
                     normalization=f'{h["normalization"]}; {y} is ${money(a["eps_normalized"])}' + (f", the company's own figure {a['eps_note']}" if "eps_note" in a else ""),
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["ag_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    assert not excluded, "an excluded year needs its encoding first"
    last_fy = max(eps_hist)                        # the last full year in the history: cur_fy - 1 unless that year is excluded
    cur_fy = max(reported(h)) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} FY{(latest['fy'] + (latest['q'] == 4)) % 100:02d}"

    # ── current-FY EPS: the latest outlook for the year's net income in dollars, over the diluted shares of its own release ──
    void = [w for w in voids if w["fy"] == cur_fy and w["published"] > guides[-1]["published"]]      # in force until the next release's outlook
    ni = [g for g in guides if g["fy"] == cur_fy and g["ni_m"] is not None][-1:] if NI_GUIDE_AS_EPS and not void else []
    if ni:
        n_ = ni[0]
        eps_now = n_["eps"]
        ni_txt = f"about {usd_b(n_['ni_m'])}"
        if "ni_range" in n_:
            ni_txt = f"{usd_b(n_['ni_range'][0])} to {usd_b(n_['ni_range'][1])} (midpoint {usd_b(n_['ni_m'])})"
        if "ni_gaap_m" in n_:
            ni_txt += f" without the tax-law charges ({usd_b(n_['ni_gaap_m'])} with them)"
        eps_label = f"{fy_e}: net income outlook of {ni_txt} over {n_['shares_m']:.1f}M diluted shares, {n_['doc']}"
    else:
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no net income outlook for the year in use, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        if void:
            eps_label = f"{fy_e}: net income outlook withdrawn on {void[-1]['published']}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"

    # ── forward growth: the outlook for the next quarter's equipment net sales, without the currency effect it includes ──
    g_ = guides[-1]
    assert g_["published"] == latest["published"] and g_["next_q"] == next_q and g_["fy"] == cur_fy, (as_of, "the latest release's outlook")
    fy_g = g_["fy_sales_pct"]
    if g_["q_sales_pct"] is not None:
        fwd = [x - (g_["q_currency_pp"] or 0) for x in g_.get("q_sales_range", [g_["q_sales_pct"]] * 2)]
        cur_ = "no currency effect stated" if g_["q_currency_pp"] is None else f"about {span(g_.get('q_sales_range'), g_['q_sales_pct'])} as reported, currency {g_['q_currency_pp']:+d} points"
        fwd_label, fwd_short, fwd_period = f"{next_q} equipment sales outlook ({cur_})", f"{next_q[:2]} sales outlook", next_q
    elif fy_g is not None:                         # no outlook for a quarter: the full year's (method r2's fallback)
        fwd = [fy_g - (g_["fy_currency_pp"] or 0)] * 2
        cur_ = "no currency effect stated" if g_["fy_currency_pp"] is None else f"about {fy_g:+d}% as reported, currency {g_['fy_currency_pp']:+d} points"
        fwd_label, fwd_short, fwd_period = f"{fy_now} equipment sales outlook ({cur_}; none for a quarter)", f"{fy_now} sales outlook", fy_now
    else:                                          # outlooks by division only: the latest quarter's growth
        fwd = [latest["sales_pct"]] * 2
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} equipment sales growth (no company sales outlook, by division only)", f"{latest['quarter'][:2]} sales growth", latest["quarter"]
    fwd_note = ("the next quarter's equipment net sales against the year-ago quarter, without the stated currency effect" if fwd_period == next_q else
                "the year's equipment net sales, without the stated currency effect; no outlook for a quarter" if fy_g is not None else "the latest quarter's equipment net sales against the year-ago quarter, as reported")
    if fy_g is None:
        fy_g = latest["sales_pct"]
        fy_gs, bridge = None, "the year's equipment sales at the latest quarter's growth, no company outlook, financial services and other revenues held"
    else:
        fy_gs = f"about {span(g_.get('fy_sales_range'), fy_g)}" if fy_g else "about flat"
        bridge = f"the outlook of {fy_gs} for the year's equipment sales, credit and other revenues held"
    guide_text = f"{fy_now} outlook of the {g_['doc']}: " + " ".join(f"'{q}'" for q in g_["quotes"])
    if void:
        guide_text += f"; withdrawn ({void[-1]['published']}): '{void[-1]['quote'].rstrip('.')}'"
    if ni and ni[0] is not g_:
        guide_text += f"; it gives no net income for the full year, so the {ni[0]['doc']}'s stands"
    if "currency_quote" in g_:
        guide_text += f"; the slides of the same 8-K: '{g_['currency_quote']}'"
    guide_text += f"; on markets and costs: '{latest['outlook'].rstrip('.')}'"
    # the sheet's notes, display only: costs announced after an outlook, until the next release
    notes = [x for x in facts.get("notes", []) if x["published"] <= as_of]
    assert all(set(x) == NOTE_KEYS and x["topic"] == "quarter" for x in notes), "a note with no encoding yet"
    shown = [x for x in notes if x["published"] > latest["published"]]
    guide_text += "".join(f"; {x['text']} ({x['published']}, display only): '{x['quote'].rstrip('.')}'" for x in shown)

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
    fy = lambda d: min(int(d[:4]) + (d[5:7] >= "11"), cur_fy)      # the fiscal year ends October 31; a day past the current one keeps its EPS
    window = [d for d in days if d > minus_years(as_of, 10)]
    gone = sorted({fy(d) for d in window} & set(excluded))      # an excluded year's own days leave the window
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

    # ── era-dependent text: no disruption theme in scope for an equipment maker ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Deere's own filings first", live)
    kind = h.get("kind", "DURABLE")                 # CYCLICAL where the 10-K calls sales of the company's own equipment cyclical
    assert kind in ("DURABLE", "CYCLICAL") and h["why"].startswith((kind, "PLANTED")), (as_of, kind)
    why = (f"{h['why']}. No disruption theme in the registry covers farm and construction equipment on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    r_ = latest["raw"]
    par = lambda v: f"$({-v:,.0f}M)" if v < 0 else f"${v:,.0f}M"
    activity = (f"Activity: equipment operating profit {par(r_['eop_m'])} vs {par(r_['eop_prior_m'])}; pretax income {par(r_['pt_m'])} vs {par(r_['pt_prior_m'])}, "
                f"credit included; items: {latest['items_note']}")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = list(h["sources"]) + [s for p in prints for s in (p["source"], p.get("fy_actual", {}).get("eps_source")) if s] + [public[i - 1]["source"], d_["source"], g_["source"]] + [x["source"] for x in ni + void + shown] + [g_[k] for k in ("currency_source",) if k in g_]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {h['symbol']}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "ag_label", "sales_b", "sales_pct", "ag_pct", "cf_pct", "eop_margin", "eop_margin_bp",
                                     "pt_margin", "pt_margin_bp", "rev_b", "rev_pct", "eps_q", "eps_q_prior")}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    fy_rev = h["equipment_sales_b"] * (1 + fy_g / 100) + rev[max(rev)] - h["equipment_sales_b"]
    catalyst_3 = f"(3) {fy_now} outlook — equipment sales {fy_gs}" + (f", net income about {usd_b(ni[0]['ni_m'])}" if ni else "") + ": whether the next release raises or cuts it"
    if fy_gs is None:
        rg = ni[0].get("ni_range") if ni else None
        catalyst_3 = f"(3) {fy_now} outlook — " + (f"withdrawn on {void[-1]['published']}: whether the next release gives a new one" if void else "none in use" if not ni else
                                                  "net income " + (f"{usd_b(rg[0])} to {usd_b(rg[1])}" if rg else f"about {usd_b(ni[0]['ni_m'])}") + ": whether the next release raises or cuts it")
    if latest["ag_pct"] is None:
        engine = farm_line_ended(engine, latest)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
DE Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {h["symbol"]})  ·  {h["business_line"]}
Generated by retro/build_de.py from retro/facts/DE.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); farm and construction equipment signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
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
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF{"".join(f", without the days of {y}" for y in gone)}
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R(eps_hist)}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # net sales and revenues of the consolidated company, USD bn
SHARES_HIST   = {R(shares)}   # average diluted shares, millions, on the share basis after the 2007 split
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pretax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = PREV_FY_MARGIN
TAX_RATE      = {num_lit(str(h["tax_rate"]), as_of)}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {d_["note"]} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pretax margin change"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_AG         = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(bridge)}
SHARES_DIL_B    = {num_lit(f"{latest['diluted_shares_m'] / 1000:.4f}", as_of)}
GROUPS          = {re.sub(r"\b(20)(\d\d)\.0\b", r"\1_\2.0", R([tuple(g) for g in h["groups"]]))}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales and revenues {h['prev_fy_sales_growth']:+.1f}%, " + ", ".join(f"{n.lower()} {g:+.1f}%" for n, _, g in h["groups"][:-2]) + f"; {latest['quarter'][:2]} equipment operating margin {latest['eop_margin']:.2f}% ({latest['eop_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"Equipment operations: " + (f"net debt ${latest['net_debt_m'] / 1000:.2f}B" if latest['net_debt_m'] >= 0 else f"net cash ${-latest['net_debt_m'] / 1000:.2f}B") + f" at {latest['net_debt_date']} (borrowings less cash and marketable securities); the finance arm carries ${latest['fs_debt_m'] / 1000:.1f}B of borrowings; dividend ${dividend:.2f} a year")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a dividend of ${dividend:.2f} a year; {latest['buyback_note']}")}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live theme covers farm and construction equipment"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = "Farm\\n  equipment sales are '{h.get('farm_words', 'affected by total farm cash receipts')}', by the company's own account."
CATALYST_3      = {R(catalyst_3)}
CATALYST_4      = {R(f"(4) Capital expenditures — {latest['capex_note']}")}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/DE)")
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
