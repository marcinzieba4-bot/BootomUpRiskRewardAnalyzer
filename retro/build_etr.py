#!/usr/bin/env python3
"""
Build ETR retrospective models from the dated fact sheet (retro/facts/ETR.json).

The ETR sibling of build_nee.py (the electric utility builder of the NEE series, itself the SO builder): the same frozen rules (retro
method r2), the same weekly dates and the same market statistics, with Entergy's own signals (retro/templates/etr_engine.py.tmpl). For
each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (Yahoo's split-adjusted series times the splits
     after AS_OF: the 2-for-1 split of 2024-12-13),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The company is Entergy Corporation, NYSE: ETR, on every date of the range (its 10-Ks' Item 5), an electric utility holding company (the
Utility: six regulated utilities in Arkansas, Louisiana, Mississippi and Texas) with a merchant nuclear business (Non-Utility Nuclear,
Entergy Nuclear in the releases). Its fiscal year is the calendar year (retro/README.md, "ETR"):
  - EPS is the company's operational EPS (as-reported less its 'special items') where every special item of the year is a one-off (the
    ACN rule), and GAAP diluted EPS (before the cumulative effect of accounting changes, from continuing operations where reported)
    where the operational figure also removes a business's recurring results or costs (2004: Entergy-Koch Trading's and Gulf South's
    earnings; 2006: ENOI's results; the WM 'Further Adjusted' and PEP 2008 core rules); each year from the latest filing that reports
    it. FY1997 is excluded by the AAPL FY2002 test (its listed one-offs exceed its earnings applicable to common stock), the first year,
    so the history and the P/E window start with FY1998 while it is in a vintage's ten years.
  - Current-FY EPS is the midpoint of the latest EPS guidance range on a usable basis (each guide carries its basis): 2007 and 2008 as
    published (both bases, excluding only the announced spin-off expenses), 2009 the as-reported range (it keeps the recurring spin-off
    dis-synergies; the operational range also removes them), its July revision with the year-to-date outside-services expenses in, as
    no figure excluding only them is published.
  - No filing guides revenue or a margin in numbers: BASE is the latest quarter's operating revenue growth as reported plus the
    buyback (the UNP and NEE rule), and the margin signal uses the latest quarter's change in the operating margin.
  - The quarterly EPS signal is the operational EPS where every special item of both quarters is a one-off, as reported otherwise.
From 2010 (retro/README.md, "ETR 2010-2013"): from the Q1 2010 release the 'Non-utility nuclear spin-off expenses' include the
dis-synergies, so a print names them in 'recurring_items' and 2009-2010 stay GAAP; the 2012-2013 guides use the operational range where it
excludes only one-offs (the Vermont Yankee impairments, the ITC spin-merge and human capital management costs); the prints carry Table 2's
businesses and the merchant nuclear fleet's price as each release labels them (Entergy Wholesale Commodities from the Q4 2010 release); from
CLOUD's live date (2012-10-30) the 'why' quotes every live theme's scope and the vintage's own reading of its 10-K.
From 2014 (retro/README.md, "ETR 2014-2017"): every special item of 2013-2017 is a one-off (the costs of the decisions to close or sell
the merchant nuclear plants, impairments, sales, the DOE awards for earlier years, a terminated deal's costs), so each year is the
operational EPS; the income tax items the company keeps in both bases stay in, each year tested; the guides are the consolidated
operational ranges (the Utility, Parent & Other adjusted ranges a component, display only); from ECOMMERCE's live date (2015-01-01),
STREAMING's and ENERGY_TRANSITION's, each vintage carries its own 10-K's reading of every live theme (theme_reads): none names Entergy.
From 2018 (retro/README.md, "ETR 2018-2021"): 2017 and 2018 are the operational EPS (every special item a one-off, the 2017 tax
reform's remeasurement among them); from the Q1 2019 release the company's only non-GAAP measure, adjusted EPS, leaves out the whole Entergy
Wholesale Commodities business (its own results), so 2019 and 2020 are GAAP, the prints' EPS is as reported, and every guide of 2019-2021
(adjusted EPS) is display only ('unused': the last full year's EPS stands, the rollover rule); a year-ago loss measures EPS growth on its
absolute value (the CAT rule); EV (2020-01-01) and CRYPTO (2020-10-21) join the live themes each vintage reads on its 10-K's words.
From 2022 (retro/README.md, "ETR 2022-2026"): 2021 and 2022 stay GAAP (their adjustments still remove the EWC business's own results;
each tested on its listed lines summed, 'one_off_tests'); from 2023, the EWC wind down completed, every adjustment is a listed one-off,
so each year is the company's adjusted EPS (the ACN rule of 2008-2018) and the 2023-2026 adjusted guides are fields (2022's display
only, 'unused'); a print whose two quarters' adjustments are all one-offs takes the adjusted EPS ('adjusted'); the 2-for-1 split
effective 2024-12-13 is the 'splits' record (the shared on_basis of build_unp.py halves the per-share facts published before it, the
guides' ranges included; prices as traded); the merchant nuclear price is n/r from the Q3 2022 print, through etr2_engine.py.tmpl, the
None-tolerant copy; GENAI (2022-11-30) and GLP1 (2023-08-08) join the live themes each vintage reads on its 10-K's words.
A Q4 release comes weeks before its 10-K, so a Q4 print carries its year's actuals (fy_actual) until the 10-K, the history kept at the
ten fiscal years to the latest one (the HON, UPS and WM rule). No disruption theme in taxonomy_eras.json is live for an electric utility
in 2008-2009 (OFFSHORE is scoped to IT services), so the watch list is empty; the builder refuses events, a change of company name, a
split or distribution on or before AS_OF and any live theme without the vintage's own reading (READ_THEMES).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every release of the range came before the open; the Q1 2008 release came on a Friday
(2008-04-25), so that week is dated the release day and the print meets that day's close.

Output goes to staging/retrospective/ETR until the series is added to the archive (--out archive/retrospective/ETR).

Usage
  python3 retro/build_etr.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_etr.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_etr.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_etr.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_etr.py --weekly 2022-01-01 2026-11-27
  python3 retro/build_etr.py 2008-01-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ETR/<AS_OF>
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
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "ETR.json")
ENGINE = os.path.join(HERE, "templates", "etr_engine.py.tmpl")
ENGINE_NR = os.path.join(HERE, "templates", "etr2_engine.py.tmpl")   # (ETR 2022-2026) the None-tolerant copy: nr_engine(ENGINE)
OUT = os.path.join(ROOT, "staging", "retrospective", "ETR")
SYMBOL = "ETR"                     # the series key and Yahoo's symbol; the listing of each date comes from 'listings'
# rule T, the engine's signal thresholds over 1997-2006 (the FY2006 10-K, the vintage public on 2008-01-04): (BEAR, BASE, BULL, XBULL);
# the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"kwh": (-15, -7, 1, 3), "segment": (-7, -2, 4, 5), "revenue": (-55, -24, 8, 33), "eps": (-67, -28, 12, 44),
                     "margin": (-1270, -610, 50, 240)}
RULE_T_KEYS = {"kwh": (1, False), "segment": (1, False), "revenue": (1, False), "eps": (1, False),
               "margin": (10, False)}           # (rounding unit, lower is better)
# the live themes whose reading a vintage carries on its own 10-K's words (theme_reads, from the FY2013 vintage; retro/README.md, "ETR 2014-2017")
READ_THEMES = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",    # EV, CRYPTO: ETR 2018-2021
               "GENAI", "GLP1"}                                                                       # GENAI, GLP1: ETR 2022-2026
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_lo", "eps_hi", "display", "basis"}
# items the company lists as special that are a business's own recurring results or costs (the fact sheet's EPS basis per print)
RECURRING = {"ENOI results", "Non-utility nuclear spin-off dis-synergies", "Non-Utility Nuclear spin-off dis-synergies",
             "Entergy-Koch Trading earnings", "Gulf South Pipeline earnings"}


# (ETR 2022-2026) the n/r edits of the None-tolerant copy, each asserted once (the NEE nr_engine encoding): the merchant nuclear price is
# None from the Q3 2022 print, scores BASE and prints n/r
NR_EDITS = [
    ("# and the report wording differ.\n",
     "# and the report wording differ.\n"
     "# This copy is the one used when the latest release does not report the merchant nuclear fleet's price\n"
     "# (from the Q3 2022 release: Palisades, the last plant, shut down on 2022-05-20 and was sold in June 2022,\n"
     "# and from the Q1 2023 release the earnings materials carry no EWC table): a figure the release does not\n"
     "# report stays None, scores BASE and prints \"n/r\" (not reported). Rules, thresholds and weights are those\n"
     "# of etr_engine.py.tmpl, line for line (the BKR bkr3, SPGI spgi2, SCHW schw2 and NEE nee2 encoding;\n"
     "# retro/README.md, \"ETR 2022-2026\").\n"),
    ("def _now(v, u):", "def _f(v):\n    return None if v is None else float(v)              # a figure the release does not report stays None\n\n"
                        "def _now(v, u):"),
    ('float(LATEST["seg_pct"])', '_f(LATEST["seg_pct"])'),
    ("realized price {L['seg_pct']:+.1f}%;", "realized price {_now(L['seg_pct'], '%')};"),
    ("realized price ({L['seg_pct']:+.1f}% now)", "realized price ({_now(L['seg_pct'], '%')} now)"),
]


def nr_engine(engine):
    """The None-tolerant engine: `engine` with the n/r edits (the sensitivity variants of an engine carry over)."""
    for old, new in NR_EDITS:
        assert engine.count(old) == 1, ("an n/r edit must match the engine once", old)
        engine = engine.replace(old, new)
    return engine


def fiscal_year_end(n):
    """Entergy's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, raw):
    if k == "margin":
        (o0, r0), (o1, r1) = raw
        return round((o1 / r1 - o0 / r0) * 10000, 1)
    a, b = raw
    return round((b / a - 1) * 100, 2)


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


def check_print(p):
    """Re-derive a print's growth rates, margins and EPS growth from its raw published figures (they must match the fact sheet), and
    its EPS basis from its special items."""
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m, m0 = r["opinc_m"] / r["rev_m"] * 100, r["opinc_prior_m"] / r["rev_prior_m"] * 100
    seg = pct(r["price_prior"], r["price"]) if r["price"] is not None and r["price_prior"] is not None else None   # n/r from Q3 2022
    assert seg is not None or p["published"] >= "2022-01-01", (p["quarter"], "a missing price before 2022 needs its encoding")
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "kwh_pct": pct(r["gwh_prior"], r["gwh"]), "seg_pct": seg,
            "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
            "eps_pct": (pct(p["eps_q_prior"], p["eps_q"]) if p["eps_q_prior"] > 0 else      # a year-ago loss: on its absolute value
                        round(round((p["eps_q"] - p["eps_q_prior"]) / abs(p["eps_q_prior"]) * 100, 2), 1))}
    for k, v in want.items():
        assert p[k] == v or (v is not None and p[k] is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    # a print may name items that remove a recurring cost under a name of their own (from the Q1 2010 release the 'Non-utility nuclear
    # spin-off expenses' include the dis-synergies; retro/README.md, "ETR 2010-2013")
    rec = [n for n, a, b in p["special_items"] if n in RECURRING or n in p.get("recurring_items", [])]
    # from 2022 a print whose adjustments are all one-offs takes the company's adjusted EPS (retro/README.md, "ETR 2022-2026")
    basis = "as-reported" if rec else ("adjusted" if p["published"] >= "2022-01-01" else "operational")
    assert p["eps_basis"] == basis, (p["quarter"], "EPS basis")
    assert (p["eps_q"], p["eps_q_prior"]) == ((p["eps_op"], p["eps_op_prior"]) if basis != "as-reported" else
                                              (p["eps_gaap"], p["eps_gaap_prior"])), (p["quarter"], "EPS figures")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    taxonomy = retro_tool.load_taxonomy()["themes"]
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    ydate = lambda v: dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
    yahoo = {ydate(v): v["numerator"] / v["denominator"] for v in chart.get("events", {}).get("splits", {}).values()}
    # a split record must sit on a split date of the price data, and every split of the price data on or before AS_OF needs one
    # (on_basis restates the per-share facts published before it); the splits after AS_OF put the window on the AS_OF share basis
    # (the price as traded): the 2-for-1 split of 2024-12-13 (ETR 2022-2026, the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    assert {d for d in yahoo if d <= as_of} <= {s["effective"] for s in facts["splits"]}, (as_of, "an unencoded split")
    assert not [s for s in facts.get("distributions", []) if s["published"] <= as_of or s["effective"] <= as_of], \
        (as_of, "the ETR builder has no distribution encoding")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) - {"words", "unused"} == GUIDE_KEYS, (g["doc"], "a guide field the builder has no encoding for", set(g) ^ GUIDE_KEYS)
        assert g["eps_lo"] <= g["eps_hi"] and g["eps_lo"] > 0, (g["doc"], "a guide must be a positive range")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the ETR builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [n for n in facts["company_names"] if n["published"] <= as_of]:
        sys.exit(f"{as_of}: a change of company name needs its encoding first")
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                               # a print public on AS_OF must match its raw figures
        check_print(p)
    later_splits = [s for s in facts["splits"] if s["effective"] <= as_of]
    basis_note = lambda pub: "".join(f" (per-share figures in this text before the {s['ratio']:g}-for-1 split effective {s['effective']})"
                                     for s in later_splits if pub < s["effective"])
    ratio = lambda pub: math.prod(s["ratio"] for s in later_splits if pub < s["effective"])
    facts, split_ids = on_basis(facts, as_of)
    for g in facts["guides"]:                      # the guides' ranges on the AS_OF share basis (on_basis knows 'eps_guide' only)
        r_ = ratio(g["published"])
        if r_ != 1:
            g["eps_lo"], g["eps_hi"] = g["eps_lo"] / r_, g["eps_hi"] / r_
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage; the history keeps the ten
    # fiscal years to the latest one (the HON, UPS and WM rule)
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                      # the 10-K vintage, once out, wins
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
            h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], y: a["eps_normalized"]}),
                     eps_excluded=keep(h.get("eps_excluded", {})),
                     revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_margin=a["margin"], prev_fy_margin_note=a["margin_note"],
                     check_pretax_margin=a["check_pretax_margin"], check_pretax_note=a["check_pretax_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_kwh_pct=a["kwh_pct"], prev_fy_seg_pct=a["seg_pct"],
                     prev_fy_price=a["price"], prev_fy_gwh=a["gwh"], **({"price_label": a["price_label"]} if "price_label" in a else {}),
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     sources=h["sources"] + [p["source"]], extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, "the previous quarter must be in the fact sheet"
    prev = (public[i - 1]["kwh_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    assert all(y < min(eps_hist) for y in excluded), "an excluded year inside the history needs its encoding first"
    # a leading excluded year: the history (EPS, revenue and shares) and the P/E window start after it
    lead = max(excluded) if excluded else None
    rev = {int(k): v for k, v in h["revenue_usd_b"].items() if lead is None or int(k) > lead}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items() if lead is None or int(k) > lead}
    assert min(rev) == min(shares) == min(eps_hist) and max(rev) == max(shares) == max(eps_hist), (as_of, "history spans differ")
    pe_start = f"{lead + 1}-01-01" if lead else None
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest guidance range's midpoint on a usable basis, else the last full year's EPS ──
    allg = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    guides = [g for g in allg if "unused" not in g]     # an adjusted range that leaves out a business's own results gives no field
    shown = [g for g in allg if "unused" in g]          # (ETR 2018-2021: display only)
    assert not (guides and shown), (as_of, "a usable and an unused guide for the same year: decide which stands")
    if guides:
        g = guides[-1]
        eps_now = round((g["eps_lo"] + g["eps_hi"]) / 2, 2)
        eps_label = (f"{fy_e} guide midpoint ${money(g['eps_lo'])}-{money(g['eps_hi'])} ({g['doc']}, {g['published']}"
                     + (f"; ${money(g['eps_lo'] * ratio(g['published']))}-{money(g['eps_hi'] * ratio(g['published']))} before the split"
                        if ratio(g["published"]) != 1 else "") + ")")
        guide_text = (f"{fy_now}: EPS guidance ${money(g['eps_lo'])}-{money(g['eps_hi'])} ({g['doc']}, {g['published']}): {g['display']} "
                      f"— basis: {g['basis']}" + (f"; {g['words']}" if g.get("words") else "") + basis_note(g["published"])
                      + f"; no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth)")
    elif shown:
        g, gs = None, shown[-1]
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no EPS guide on a usable basis (the {gs['doc']}'s adjusted range leaves out the EWC business's own "
                     f"results), FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
        guide_text = (f"{fy_now}: adjusted EPS guidance ${money(gs['eps_lo'])}-{money(gs['eps_hi'])} ({gs['doc']}, {gs['published']}, "
                      f"display only): {gs['display']} — {gs['unused']}" + (f"; {gs['words']}" if gs.get("words") else "")
                      + f"; no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth)")
    else:
        g = None
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS guide in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        guide_text = f"{fy_now}: no EPS, revenue or margin guide in numbers in scope (BASE takes {latest['quarter']} revenue growth)"
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {next_q} revenue guide, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    margin_guided = False
    fy_margin_base = h["prev_fy_margin"]

    # ── dividend: the latest declared regular rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    div_pub, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    dividend_note += basis_note(div_pub)

    # ── the listing of the date ──
    lst = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert lst, (as_of, "no listing in scope")
    exchange, listed = lst[-1]["exchange"], lst[-1]["symbol"]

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
    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]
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

    # ── era text: no disruption theme in the registry is live for an electric utility on these dates ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live for a utility", "No disruption theme is live for an electric utility"
    theme_summary = "no disruption theme is live for an electric utility on this date"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in taxonomy.items() if t["live_from"] <= as_of))
    if [k for _, k, _ in live] == ["OFFSHORE"]:
        why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (OFFSHORE is scoped to '"
                          + live[0][2] + "'), so the watch list is empty and the 10-K's words on greenhouse gas rules stay here "
                          "(the PEP obesity rule)")
    elif [k for _, k, _ in live] == ["OFFSHORE", "CLOUD"]:
        # from CLOUD's 2012-10-30: every live theme with its registered scope (the NEE 2010-2013 wording), and the vintage's own reading
        # of the 10-K (retro/README.md, "ETR 2010-2013")
        assert h.get("theme_note"), (as_of, "the vintage needs its own reading of the CLOUD theme")
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (of the live themes, "
                          f"{scopes}: none names an electric utility, and {h['theme_note']}), so the watch list is empty and the "
                          "10-K's words on greenhouse gas rules stay here (the PEP obesity rule)")
    elif set(k for _, k, _ in live) <= READ_THEMES:
        # from ECOMMERCE's 2015-01-01 (STREAMING 2015-08-04, ENERGY_TRANSITION 2015-12-12): every live theme with its registered scope and
        # the vintage's own reading of its 10-K's words for each (retro/README.md, "ETR 2014-2017"); none names Entergy's business
        reads = h.get("theme_reads") or {}
        assert all(k in reads for _, k, _ in live if k != "OFFSHORE"), (as_of, "the vintage needs its own reading of every live theme")
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        readings = "; ".join(f"{k}: {reads[k]}" for _, k, _ in live if k != "OFFSHORE")
        why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (of the live themes, "
                          f"{scopes}; read on the vintage's own 10-K: {readings}), so the watch list is empty and the 10-K's words on "
                          "greenhouse gas rules stay here (the PEP obesity rule)")
    else:
        sys.exit(f"{as_of}: a theme outside {sorted(READ_THEMES)} is live ({[k for _, k, _ in live]}); decide its reading on Entergy's own words first")
    kind, pit_risk = "DURABLE", 2
    if not g and shown:
        cat3 = (f"(3) The {fy_now} adjusted EPS guidance (${money(shown[-1]['eps_lo'])}-{money(shown[-1]['eps_hi'])}, {shown[-1]['doc']}) — "
                f"display only: it leaves out the EWC business's own results, so FY{last_fy % 100:02d}'s ${money(eps_now)} anchors the "
                f"multiple")
    elif g:
        cat3 = (f"(3) The {fy_now} EPS guidance (${money(g['eps_lo'])}-{money(g['eps_hi'])}, {g['doc']}) — midpoint "
                f"${money(eps_now)} anchors the multiple")
    else:
        cat3 = f"(3) A {fy_now} EPS guidance range — none in scope"
    rw = latest["raw"]
    # from the Q4 2010 release the merchant nuclear fleet is Entergy Wholesale Commodities' (the release's own label; the frozen signal
    # keeps its name)
    who = "Entergy Wholesale Commodities' nuclear fleet's" if "Wholesale" in rw.get("price_label", "") else "Entergy Nuclear's"
    cat4 = (f"(4) {who} realized price — {latest['seg_pct']:+.1f}% in {latest['quarter']} (${rw['price']:.2f} vs "
            f"${rw['price_prior']:.2f}/MWh): contract roll-offs against Northeast power prices" if latest["seg_pct"] is not None else
            f"(4) {who} realized price — n/r in {latest['quarter']} ({latest['seg_note']}): the merchant nuclear business is gone, "
            f"so the Utility's own load growth and rate cases carry the earnings")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day of the {same_day[-1]['quarter']} print, released during the session)")

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + ([dividend_src] if dividend_src else [])
           + [lst[-1]["source"]] + split_ids + ([g["source"]] if g else []))
    sources = [dict(id=i, **{k: v for k, v in facts["sources"][i].items() if k != "accession"}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": f"Yahoo Finance daily prices, {listed} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "margin", "margin_bp", "kwh_pct", "seg_pct",
                   "eps_q", "eps_q_prior", "eps_pct", "eps_basis")
    if "biz" in rw:      # the prints from Q4 2009: Table 2's businesses and the price row as each release labels them
        by_biz = ", ".join(f"{n} ${b:.2f} to ${a:.2f}" for n, a, b in rw["biz"])
        price_txt = (f"{rw['price_label']} {latest['seg_pct']:+.1f}% (${rw['price_prior']:.2f} to ${rw['price']:.2f}/MWh)"
                     if latest["seg_pct"] is not None else f"merchant nuclear fleet price n/r ({latest['seg_note']})")
    else:
        by_biz = (f"Utility, Parent & Other ${rw['up_eps_prior']:.2f} to ${rw['up_eps']:.2f}, Entergy Nuclear ${rw['en_eps_prior']:.2f} to "
                  f"${rw['en_eps']:.2f}")
        price_txt = (f"Entergy Nuclear average realized price {latest['seg_pct']:+.1f}% (${rw['price_prior']:.2f} to "
                     f"${rw['price']:.2f}/MWh, Table 5)")
    table = "Appendix C's" if latest["published"] >= "2018-01-01" else "Table 4's"     # the releases' appendices from the Q4 2017 release
    volumes = (f"Utility retail GWh billed {latest['kwh_pct']:+.1f}% ({rw['gwh_prior']:,.0f} to {rw['gwh']:,.0f} GWh, {table} total "
               f"retail sales); {price_txt}; as-reported EPS by business: {by_biz} (display only); revenue "
               f"{latest['sales_pct']:+.1f}% as reported (${rw['rev_prior_m']:,.0f}M to ${rw['rev_m']:,.0f}M); operating income "
               f"${rw['opinc_prior_m']:,.0f}M to ${rw['opinc_m']:,.0f}M; EPS: {latest['eps_note']}" + basis_note(latest["published"]))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    dil_note = f"the release's weighted-average diluted shares ({latest['quarter']}; display only)"
    window_note = (f"; FY{lead} excluded (the AAPL FY2002 test), so the window starts {pe_start}" if lead else "")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_etr.py from retro/facts/ETR.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"   # series key
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); electric utility signals on Entergy's own lines")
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF, on the AS_OF share basis{window_note}
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{("; " + "; ".join(excluded.values())) if excluded else ""}{("; " + h["split_note"]) if h.get("split_note") else ""}
REVENUE_HIST  = {R(rev)}   # Entergy Corporation operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # diluted, millions ({h["shares_note"]})
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_margin"]}   # {h["prev_fy_margin_note"]}
CHECK_MARGIN_PCT = {h["check_pretax_margin"]}   # pre-tax margin, for the EPS check: {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_KWH        = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's revenue growth, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}   # {dil_note}
GROUPS          = {R([tuple(g_) for g_ in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, Utility retail GWh {h['prev_fy_kwh_pct']:+.1f}% ({h['prev_fy_gwh']:,.0f} GWh), {h.get('price_label', 'Entergy Nuclear realized price')} " + (f"{h['prev_fy_seg_pct']:+.1f}% (${h['prev_fy_price']:.2f}/MWh)" if h['prev_fy_seg_pct'] is not None else "n/r") + f"; {latest['quarter']} operating margin {latest['margin']:.1f}% ({latest['margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fy_label']} year-end cash ${h['cash_b']:.3f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B ({h['fcf_note']}), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    if latest["seg_pct"] is None:                  # the merchant nuclear price n/r: the None-tolerant copy (ETR 2022-2026)
        engine = nr_engine(engine)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ETR)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    with open(ENGINE_NR, encoding="utf-8") as fh:      # the committed None-tolerant copy must be nr_engine(ENGINE), line for line
        assert fh.read() == nr_engine(engine), "etr2_engine.py.tmpl must equal nr_engine(etr_engine.py.tmpl)"
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
