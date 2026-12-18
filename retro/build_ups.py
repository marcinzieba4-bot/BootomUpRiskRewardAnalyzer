#!/usr/bin/env python3
"""
Build UPS retrospective models from the dated fact sheet (retro/facts/UPS.json).

United Parcel Service, Inc., NYSE: UPS (CIK 1090727), the class B common stock. The OKE sibling for a package delivery company: the same
frozen rules (retro method r2), the same weekly dates and the same market statistics, with UPS's own signals and rule-T thresholds
(retro/templates/ups_engine.py.tmpl). UNP is the other transport company; nothing of its facts, outcomes or findings is used. For each
as-of date the builder
  1. selects only the history vintage, prints and EPS guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's UPS series has no split or distribution, so its
     close is the close as traded; it starts on the class B listing of 1999-11-10),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

UPS's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "UPS"; decided before any UPS model was
built or scored):
  - EPS: diluted EPS, each year from the latest filing that reports it, at the company's figure excluding the non-recurring items it
    lists where a filing prints it (the ACN rule): 1999-2003 from the FY2003 10-K's 'As Adjusted Net Income Data', 2007 $4.11 (the
    8-K of 2008-02-29) and 2008 $3.50 (the Q4 2008 release); GAAP otherwise; the ten fiscal years to the latest one;
  - a Q4 release's full year (adjusted EPS, revenue, diluted shares, margins) extends the history from its release until the 10-K
    (the NEM 2022-2026 'fy_actual' encoding): weekly dates fall between each Q4 print and its 10-K;
  - a print restated by a later filing (the 8-K of 2008-02-29 revising Q4 2007's adjusted EPS) shows the restated figures from that
    filing's date ('restated', the JPM and SCHW encoding);
  - the P/E window: from the class B listing (1999-11-10), up to ten years (the AVGO listing rule);
  - current-FY EPS: the midpoint of the latest fiscal-year EPS range for the year (the releases), a reaffirmation in words keeping the
    last range; with none (2009: the releases guide the next quarter only), the last full year's EPS (the rollover rule);
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth as reported (the UNP rule);
  - guided margin step: none (no margin guide); the margin signal uses the latest quarter's pre-tax margin change;
  - dividend: the vintage's latest declared quarterly rate (each 10-K states the January or February declaration).
From 2010 (retro/README.md, "UPS 2010-2013"; decided before any 2010-2013 model was built or scored):
  - the history adds the FY2009-FY2012 10-K vintages and the 8-K of 2012-01-27 (the change to mark-to-market pension accounting,
    applied retrospectively: a vintage of its own, the MSFT recast rule), which restates 2007-2010 at the company's adjusted EPS
    inclusive of the change ($4.23, $3.58, $2.13, $3.48: the mark-to-market loss excluded, the CAT and F reading); 2004-2006 stay as
    first reported (a seam); 2009 $2.31, 2010 $3.56 (earlier basis), 2011 $4.35, 2012 $4.53, each the Q4 release's adjusted figure;
  - a fiscal-year EPS range stated as growth on the last year's adjusted EPS ('eps_growth': the Q2 2010 release's 45-50% on $2.31,
    the Q4 2012 release's 6-12% on $4.53) is converted on that base, rounded half up to cents, and re-derived here (the SPGI FY2008 and
    V FY2013 rule); a one-sided bound ('more than 50%') is words; the pre-announcement 8-Ks of 2010-04-14 and 2013-07-12 are guides;
  - from CLOUD's 2012-10-30 the 'why' quotes every live theme's registered scope (none names package delivery).
From 2014 (retro/README.md, "UPS 2014-2017"; decided before any 2014-2017 model was built or scored):
  - the history adds the FY2013-FY2016 10-K vintages: 2013 $4.57, 2014 $4.75, 2015 $5.43, 2016 $5.75, each the Q4 release's adjusted
    figure (the mark-to-market losses, the 2014 postretirement transfer charge and the 2013 TNT and currency items excluded);
  - a single figure the company states for a year (the pre-announcement 8-Ks of 2014-01-17 and 2015-01-23: "expected to be $4.57",
    "$4.75") is a point guide ('point', the LLY and OKE rule);
  - a fiscal-year revenue growth range in numbers ('guides': the 8-K of 2014-11-13's "Revenue growth 5% to 6% higher than 2014") is
    BASE's forward revenue growth while its year is the current one (the method r2 guide rule); none other is given;
  - ECOMMERCE (live 2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) are read as out of scope: the 'why'
    quotes every live theme's scope and, from ECOMMERCE's live date, the vintage's own e-commerce words (its volume source; text only).
From 2018 (retro/README.md, "UPS 2018-2021"; decided before any 2018-2021 model was built or scored):
  - the history adds the FY2017-FY2020 10-K vintages: 2017 $6.01 (the Tax Act benefit and the mark-to-market loss excluded), 2018
    $7.24, 2019 $7.53, 2020 $8.23 (the transformation strategy costs, the 2019 legal contingencies, the UPS Freight impairment and the
    mark-to-market losses excluded), each the Q4 release's adjusted figure; the Q4 2018 release restates FY2017 to $6.00 on the
    accounting standards adopted in 2018 ('prior_eps' on its full year, from its date; the FANG 2022-2026 encoding);
  - a guide withdrawn ('withdrawn': the Q1 2020 release) leaves no range for its year, so the last full year's EPS stands; a release's
    statement that it gives no guide ('none_given') is quoted, no field;
  - a fiscal-year operating margin target in numbers ('margin_guides': the Q2 and Q3 2021 releases) is method r2's guided margin step
    from the vintage's last-year operating margin excluding the listed items (the HON, CRM and ACN rule);
  - EV (live 2020-01-01) and CRYPTO (2020-10-21) are read as out of scope (ICE powertrains, auto parts and fuel retail; payments and
    banks): the 'why' quotes the FY2019 10-K's one electric vehicle sentence (a purchase commitment) and names the words the 10-K lacks;
    from the FY2019 10-K it also quotes the competition paragraph's e-commerce companies (text only; ECOMMERCE stays out of scope).
From 2022 (retro/README.md, "UPS 2022-2026"; decided before any 2022-2026 model was built or scored):
  - the history adds the FY2021-FY2025 10-K vintages (Item 6 reserved: three years from the statements, the EPS note's diluted shares):
    2021 $12.13, 2022 $12.94, 2023 $8.78, 2024 $7.72, 2025 $7.16, each the Q4 release's adjusted figure (the ACN rule);
  - a fiscal-year revenue guide in dollars ('guides' with 'rev_guide_usd_b': a point or a range) is read as growth on the last full
    year's revenue (the UNH, LLY, HON and MMM rule) and is BASE's forward revenue growth while its year is the current one;
  - a fiscal-year operating margin guide is a guided step as before, stated as a point ('op_margin_pct'), a range ('op_margin_range',
    its midpoint) or derived from guided operating profit over guided revenue ('op_profit_b', 'revenue_b'; the UNH 2008 rule);
  - a statement that no full-year guidance is given ('withdrawn': the Q2 2025 release) ends the year's earlier EPS, revenue and margin
    guides; the FY2026 EPS points ($7.22, $7.28) are the 'point' encoding;
  - a print whose release prints no share count ('shares_note': Q3 2026, whose schedules were not filed) carries the previous print's;
  - the kind follows each vintage's own words: CYCLICAL while its risk factor names cyclicality (FY2021-FY2022), DURABLE from the FY2023
    10-K, which no longer does (the OKE and MMM rule); GENAI (live 2022-11-30) and GLP1 (2023-08-08) are read as out of scope, the
    10-K's AI words quoted (text only).
The kind is CYCLICAL: each 10-K of FY2006-FY2008 names "Cyclical and seasonal fluctuations in our operating results due to decreased
demand for our services" among its risk factors (the CB rule). No disruption theme in taxonomy_eras.json is live for a package
delivery company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, and any other live theme, until an
encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings print, where it is
the first trading day after it. Each print is dated by its filing's acceptance time (the releases were issued before the open on the
wire one or two days earlier; the 8-K is the first filing that carries them).

Output goes to staging/retrospective/UPS until the series is added to the archive (--out archive/retrospective/UPS).

Usage
  python3 retro/build_ups.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_ups.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_ups.py 2008-02-05
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/UPS/<AS_OF>
"""
import argparse
import copy
import datetime as dt
import json
import math
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "UPS.json")
ENGINE = os.path.join(HERE, "templates", "ups_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "UPS")
SYMBOL = "UPS"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"adv": (-7, -2, 3, 5), "intl": (-171, -55, 61, 667), "revenue": (-8, 0, 9, 16),
                     "op_margin": (-470, -220, 30, 480), "pretax_margin": (-800, -400, -10, 860)}
RULE_T_KEYS = {"adv": (1, False), "intl": (1, False), "revenue": (1, False), "op_margin": (10, False), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct", "adv_pct",
              "intl_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "sales_note", "adv_note",
              "intl_note", "margin_note", "eps_note", "next_print", "source_title", "fy_actual", "restated",
              "shares_note"}   # (UPS 2022-2026) a release that prints no share count
RAW_KEYS = {"rev_m", "rev_prior_m", "adv_k", "adv_prior_k", "intl_m", "intl_prior_m", "oi_m", "oi_prior_m", "pti_m", "pti_prior_m",
            "eps_q", "eps_q_prior", "dil_sh_m"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "revenue_usd_b", "diluted_shares_m", "sales_growth", "margin", "margin_note", "pretax_margin",
                  "pretax_note", "tax_rate", "tax_note", "note"}
FY_ACTUAL_OPTIONAL = {"prior_eps"}   # (UPS 2018-2021) the year before, as the Q4 release restates it
PRIOR_EPS_KEYS = {"fy", "eps", "was", "note"}
RESTATED_KEYS = {"published", "source", "eps_q", "eps_q_prior", "note", "fy_eps"}
GUIDE_BASE = {"fy", "published", "source", "doc", "quote"}
GUIDE_FIELDS = ({"eps_guide"}, {"words"},     # a fiscal-year EPS range, or words that restate it (the last numeric range stands)
                {"eps_guide", "eps_growth"},  # (UPS 2010-2013) a range stated as growth on the last year's adjusted EPS, converted
                {"eps_guide", "point"},       # (UPS 2014-2017) a single figure stated for the year (lo == hi)
                {"withdrawn"}, {"none_given"})   # (UPS 2018-2021) a guide withdrawn; a statement that no guide is given
MARGIN_GUIDE_BASE = {"fy", "published", "source", "doc", "quote"}
MARGIN_GUIDE_FIELDS = ({"op_margin_pct"},                # a point
                       {"op_margin_range"},              # (UPS 2022-2026) a range: its midpoint
                       {"op_profit_b", "revenue_b"})     # (UPS 2022-2026) derived: guided operating profit over guided revenue
REV_GUIDE_BASE = {"fy", "published", "source", "doc", "quote"}
REV_GUIDE_FIELDS = ({"rev_growth_pct"},                  # (UPS 2014-2017) growth in percent
                    {"rev_guide_usd_b"})                 # (UPS 2022-2026) revenue in dollars, read as growth on the last full year
LISTING = "1999-11-10"


def fiscal_year_end(n):
    """UPS's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current); millions of dollars, thousands of packages a day)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k == "revenue":
        return pct(*r["revenue_m"])
    if k == "adv":
        return pct(*r["adv_k"])
    if k == "intl":
        a, b = r["intl_oi_m"]
        return pct(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 2)
    (x0, x1), (s0, s1) = (r["oi_m"] if k == "op_margin" else r["pti_m"]), r["revenue_m"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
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
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    g = lambda a, b: pct(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)    # over a year-ago loss's |value| (CAT)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "adv_pct": pct(r["adv_prior_k"], r["adv_k"]), "intl_pct": g(r["intl_prior_m"], r["intl_m"]),
            "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")
    if a:
        assert FY_ACTUAL_KEYS <= set(a) <= FY_ACTUAL_KEYS | FY_ACTUAL_OPTIONAL and p["q"] == 4 and a["fy"] == p["fy"] and a["eps"] > 0, \
            (p["quarter"], "fy_actual")
        if "prior_eps" in a:
            assert set(a["prior_eps"]) == PRIOR_EPS_KEYS and a["prior_eps"]["fy"] == a["fy"] - 1, (p["quarter"], "prior_eps")
    for x in p.get("restated", []):
        assert set(x) == RESTATED_KEYS and x["published"] > p["published"], (p["quarter"], "restated")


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
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits"), (as_of, "a split or distribution in the price data needs its encoding first")
    assert not facts.get("splits") and not facts.get("distributions"), "the UPS builder has no split or distribution encoding"
    px = raw                                            # no factor: the close as traded
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert GUIDE_BASE <= set(g) and set(g) - GUIDE_BASE in GUIDE_FIELDS, (g["doc"], "a guide field with no encoding yet; decide one first")
        if "eps_growth" in g:      # (UPS 2010-2013) the range re-derived from the stated growth and its base, rounded half up to cents
            b = g["eps_growth"]
            assert facts["sources"][b["base_source"]]["published"] <= g["published"], (g["doc"], "the growth base must be public first")
            cents = lambda x: float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
            assert g["eps_guide"] == [cents(b["base"] * (1 + x / 100)) for x in b["pct"]], (g["doc"], "growth range")
        if "point" in g:           # (UPS 2014-2017) a point: one figure, quoted
            assert g["eps_guide"][0] == g["eps_guide"][1] and f"${g['eps_guide'][0]:.2f}" in g["quote"], (g["doc"], "point")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert REV_GUIDE_BASE <= set(g) and set(g) - REV_GUIDE_BASE in REV_GUIDE_FIELDS, (g.get("doc"), "a revenue guide field with no "
                                                                                          "encoding yet")
        assert len(g.get("rev_growth_pct", g.get("rev_guide_usd_b"))) == 2, g["doc"]
    for g in [g for g in facts.get("margin_guides", []) if g["published"] <= as_of]:
        assert MARGIN_GUIDE_BASE <= set(g) and set(g) - MARGIN_GUIDE_BASE in MARGIN_GUIDE_FIELDS, (g["doc"], "a margin guide field")
        assert "op_margin_pct" not in g or f"{g['op_margin_pct']:.1f}%" in g["quote"], (g["doc"], "a margin guide field")
        assert "op_margin_range" not in g or all(f"{x:.1f}%" in g["quote"] for x in g["op_margin_range"]), g["doc"]
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert not [d for d in facts["dividends"] if d["published"] <= as_of], "a dividend fact needs its encoding first (the vintage's rate)"
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        assert v["pe_window_start"] == LISTING, "the P/E window starts at the class B listing"
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # a print restated by a later filing shows the restated figures from that filing's date (the JPM and SCHW 'restated' encoding)
    public = []
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:
        rs = [x for x in p.get("restated", []) if x["published"] <= as_of]
        if rs:
            x = rs[-1]
            p = {**p, "eps_q": x["eps_q"], "eps_q_prior": x["eps_q_prior"],
                 "eps_note": p["eps_note"].split(" as adjusted")[0].replace(f"${p['eps_q']:.2f}", f"${x['eps_q']:.2f}")
                 + f" as adjusted, as restated by {x['source']} of {x['published']} ('{x['note']}')",
                 "sources_extra": [x["source"]]}
            if p.get("fy_actual"):
                p["fy_actual"] = {**p["fy_actual"], "eps": x["fy_eps"],
                                  "note": p["fy_actual"]["note"] + f"; ${x['fy_eps']:.2f} as restated by {x['source']}"}
        public.append(p)
    # a Q4 print's full-year actuals extend the annual history from its release until the 10-K vintage (the NEM 2022-2026 encoding)
    for p in [p for p in public if p.get("fy_actual")]:
        a = p["fy_actual"]
        if a["fy"] <= max(reported(h)):               # the 10-K vintage, once out, wins (and a year it has rolled out of the ten
            continue                                  # stays out: UPS 2018-2021)
        y = str(a["fy"])
        h["eps_normalized"][y] = a["eps"]
        if "prior_eps" in a:     # (UPS 2018-2021) the year before, as the Q4 release restates it (from the release's date)
            b = a["prior_eps"]
            assert h["eps_normalized"][str(b["fy"])] == b["was"], (as_of, p["quarter"], "prior_eps")
            h["eps_normalized"][str(b["fy"])] = b["eps"]
            h["normalization"] += f'; FY{b["fy"] % 100:02d} ${b["eps"]:.2f} from {p["source"]} ({p["published"]}): {b["note"]}'
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["fiscal_year_ends"][y] = f"{y}-12-31"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_note"], tax_rate=a["tax_rate"],
                 tax_note=a["tax_note"], prev_fy_sales_growth=a["sales_growth"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}',
                 sources=h["sources"] + [p["source"]] + p.get("sources_extra", []))
        for d in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):     # the ten fiscal years to the latest
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope: its year is in the history (vintage or fy_actual)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the UPS builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["adv_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest fiscal-year EPS range for the year (midpoint), else the last full year ──
    egs_all = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = [g for g in egs_all if "withdrawn" in g]        # (UPS 2018-2021) a withdrawn guide leaves no range for its year
    egs = [g for g in egs_all if "eps_guide" in g and (not wd or g["published"] > wd[-1]["published"])]
    stmts = [g for g in egs_all if "withdrawn" in g or "none_given" in g]
    if egs:
        eg = egs[-1]
        guide_ids = [eg["source"]]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = f"the {eg['doc']}'s ${money(lo)}-{money(hi)} a diluted share, midpoint"
        if "point" in eg:          # (UPS 2014-2017) a single figure for the year
            how = f"the {eg['doc']}'s ${money(lo)} a diluted share (a point)"
        if "eps_growth" in eg:     # (UPS 2010-2013) stated as growth on the last year's adjusted EPS (the SPGI FY2008 and V FY2013 rule)
            b = eg["eps_growth"]
            how = (f"the {eg['doc']}'s {b['pct'][0]:g}-{b['pct'][1]:g}% growth on FY{(eg['fy'] - 1) % 100:02d}'s adjusted ${money(b['base'])} "
                   f"({b['base_source']}) = ${money(lo)}-{money(hi)} a diluted share, midpoint")
        eps_label = (f"{fy_e}: UPS's diluted EPS guidance, {how} = ${money(eps_now)} (the company's guides, like its adjusted EPS, "
                     "exclude the charges it lists)")
        words = [g for g in egs_all if "words" in g and g["published"] > eg["published"]]
        if words:
            eps_label += f"; restated in words: '{words[-1]['quote']}' ({words[-1]['doc']}; the last range stands)"
            guide_ids.append(words[-1]["source"])
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = (f"{fy_e}: no fiscal-year EPS guide in scope (the releases guide the next quarter only), FY{last_fy % 100:02d}'s "
                     f"${money(eps_now)} stands")
        guide_ids = []
        if stmts:          # (UPS 2018-2021) the latest statement that the year's guide is withdrawn or not given, quoted
            st = stmts[-1]
            lead = (f"the {wd[-1]['doc']} withdrew the fiscal-year guide ('{wd[-1]['quote']}')" if wd else
                    "no fiscal-year EPS guide was given")
            later = f"; the {st['doc']}: '{st['quote']}'" if st is not (wd[-1] if wd else None) else ""
            eps_label = f"{fy_e}: {lead}{later}; FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)"
            guide_ids = list(dict.fromkeys(([wd[-1]["source"]] if wd else []) + [st["source"]]))
    rgs = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy and "rev_growth_pct" in g]
    if rgs:                # (UPS 2014-2017) a fiscal-year revenue growth range in numbers (the method r2 guide rule)
        rg = rgs[-1]
        fwd = list(rg["rev_growth_pct"])
        fwd_label, fwd_short, fwd_period = (f"{fy_now} revenue growth guide ({rg['doc']})", f"{fy_now} revenue guide", fy_now)
        rev_text = f"revenue growth {fwd[0]:g}-{fwd[1]:g}% from the {rg['doc']}: '{rg['quote']}'; no margin guide in numbers"
        guide_ids.append(rg["source"])
    else:
        rg = None
        fwd = [latest["sales_pct"]] * 2
        fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue as reported",
                                            f"{latest['quarter'][:2]} revenue", latest["quarter"])
        rev_text = f"no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth as reported)"
    guide_text = (f"{fy_now}: {rev_text}; "
                  + (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" if eg else
                     "no fiscal-year EPS guide for the year (the releases guide the next quarter only)" if not stmts else
                     f"no fiscal-year EPS guide for the year: '{stmts[-1]['quote']}' ({stmts[-1]['doc']})"))
    margin_guided = False                          # no margin guide: no guided step
    fy_margin_base = h["prev_fy_op_margin"]
    mgs = [g for g in facts.get("margin_guides", []) if g["published"] <= as_of and g["fy"] == cur_fy and cur_fy < 2022]
    if mgs:                # (UPS 2018-2021) a fiscal-year operating margin target: method r2's guided step (the HON, CRM and ACN rule)
        mg = mgs[-1]
        margin_guided, fy_margin_base = True, mg["op_margin_pct"]
        guide_text = guide_text.replace("no revenue or margin guide in numbers", "no revenue guide in numbers")
        guide_text += (f"; operating margin {mg['op_margin_pct']:.1f}% from the {mg['doc']}: '{mg['quote']}' (a step from {h['fy_label']}'s "
                       f"{h['prev_fy_op_margin']:.2f}% excluding the listed items: method r2's guided step)")
        guide_ids.append(mg["source"])

    fy_rev_now = None
    if cur_fy >= 2022:     # (UPS 2022-2026) the fiscal-year guides of revenue in dollars, an adjusted operating margin and, from the Q2
        # 2026 release, adjusted EPS: each field from the latest guide public on AS_OF that states it, after the year's last statement
        # that no full-year guidance is given ('withdrawn': the Q2 2025 release)
        live_g = lambda L: [g for g in L if g["published"] <= as_of and g["fy"] == cur_fy and (not wd or g["published"] > wd[-1]["published"])]
        rgs, mgs = live_g([g for g in facts["guides"] if "rev_guide_usd_b" in g]), live_g(facts.get("margin_guides", []))
        rev_y = {int(k): v for k, v in h["revenue_usd_b"].items()}
        last_rev, prev_lab = rev_y[max(rev_y)], f"FY{max(rev_y) % 100:02d}"
        assert max(rev_y) == cur_fy - 1, (as_of, "the revenue guide's base is the last full year")
        usd_txt = lambda a, b: f"${a:.1f}B" if a == b else f"${a:.1f}-{b:.1f}B"
        pct_txt = lambda a, b: f"{a:+.1f}%" if a == b else f"{a:+.1f}% to {b:+.1f}%"
        if rgs:
            rg = rgs[-1]
            lo_b, hi_b = rg["rev_guide_usd_b"]
            fwd = [round((x / last_rev - 1) * 100 + 0.0, 1) for x in (lo_b, hi_b)]
            fwd_label, fwd_short, fwd_period = f"{fy_now} revenue guide ({rg['doc']})", f"{fy_now} revenue guide", fy_now
            fy_rev_now = ((lo_b + hi_b) / 2, f"{fy_now} revenue guide midpoint ({rg['doc']})")
            rev_part = (f"revenue {usd_txt(lo_b, hi_b)} ({pct_txt(*fwd)} on {prev_lab}'s ${last_rev:.3f}B) from the {rg['doc']}: "
                        f"'{rg['quote']}'")
            guide_ids.append(rg["source"])
        else:
            rg = None
            fwd = [latest["sales_pct"]] * 2
            fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue as reported",
                                                f"{latest['quarter'][:2]} revenue", latest["quarter"])
            rev_part = f"no revenue guide in numbers (BASE takes {latest['quarter']} revenue growth as reported)"
        if mgs:
            mg = mgs[-1]
            if "op_margin_pct" in mg:
                fy_margin_base, m_how = mg["op_margin_pct"], f"{mg['op_margin_pct']:.1f}%"
            elif "op_margin_range" in mg:
                a_, b_ = mg["op_margin_range"]
                fy_margin_base, m_how = round((a_ + b_) / 2, 3), f"{a_:.1f}-{b_:.1f}%, midpoint {round((a_ + b_) / 2, 3):g}%"
            else:
                fy_margin_base = round(mg["op_profit_b"] / mg["revenue_b"] * 100 + 0.0, 2)
                m_how = (f"{fy_margin_base:.2f}%, derived: adjusted operating profit of ${mg['op_profit_b']:g}B over revenue of "
                         f"${mg['revenue_b']:.1f}B")
            margin_guided = True
            m_part = (f"adjusted operating margin {m_how} from the {mg['doc']}" + ("" if rg and mg["quote"] == rg["quote"] else
                      f": '{mg['quote']}'") + f" (a step from {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}% excluding the listed items: "
                      "method r2's guided step)")
            guide_ids.append(mg["source"])
        else:
            m_part = "no operating margin guide in numbers"
        if not egs:
            if wd:
                eps_label = (f"{fy_e}: no fiscal-year EPS guide; the {wd[-1]['doc']} gives no full-year guidance ('{wd[-1]['quote']}'), "
                             f"read as ending the year's earlier guides; FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)")
                guide_ids.append(wd[-1]["source"])
            else:
                eps_label = (f"{fy_e}: no fiscal-year EPS guide (the releases guide revenue and an adjusted operating margin, not EPS), "
                             f"FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)")
            e_part = f"no EPS guide, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        else:
            e_part = f"EPS ${money(eps_now)} from the {eg['doc']}" + ("" if rg and eg["quote"] == rg["quote"] else f": '{eg['quote']}'")
        if wd and not rg and not mgs:
            rev_part = (f"no revenue or margin guide since the {wd[-1]['doc']} ('{wd[-1]['quote']}'; BASE takes {latest['quarter']} "
                        "revenue growth as reported)")
            m_part = None
        guide_text = f"{fy_now}: " + "; ".join(x for x in (rev_part, m_part, e_part) if x)
        guide_ids = list(dict.fromkeys(guide_ids))
        cat3_now = (f"(3) The {fy_now} outlook — " + (f"EPS ${money(eps_now)} ({how})" if eg else e_part) + "; "
                    + (f"revenue {usd_txt(*rg['rev_guide_usd_b'])} ({rg['doc']})" if rg else "no revenue guide in numbers") + ", "
                    + (f"adjusted operating margin {fy_margin_base:g}% ({mgs[-1]['doc']})" if margin_guided else "no margin guide in numbers"))

    # ── dividend: the vintage's latest declared rate ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]

    # ── listing (display): NYSE: UPS ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    assert days[0] == LISTING, "Yahoo's UPS series starts at the class B listing"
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
    # the window: up to ten years, from the class B listing (the AVGO listing rule)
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a package delivery company on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    order = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",   # (UPS 2014-2017) the three later themes read as out of scope
             "EV", "CRYPTO",                                                         # (UPS 2018-2021) read as out of scope
             "GENAI", "GLP1"]                                                        # (UPS 2022-2026) read as out of scope
    assert [k for _, k, _ in live] in [order[:n] for n in range(1, len(order) + 1)], (as_of, "a live theme needs its scope reading for "
                                                                                     "UPS first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers package delivery"
    theme_summary = "no theme in the registry is live for a package delivery company on this date (OFFSHORE is scoped to IT services)"
    key_tail = ("Contract and residential ground volume carry part of the network's cost, export and\n"
                "  premium air the margin; the bear needs both to give way.")
    why = h["why"]
    if len(live) > 1:   # (UPS 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the UNH, CB, NEE and OKE wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a package delivery company on this date (of the live themes, "
                f"{scopes}: none names package delivery), so the watch list is empty")
        theme_summary = ("no theme in the registry is live for a package delivery company on this date (CLOUD and OFFSHORE are scoped "
                         "to IT)")
    if len(live) > 2:   # (UPS 2014-2017) from ECOMMERCE's 2015-01-01: the vintage's own e-commerce words, a source of its volume (text only)
        why += (f"; the FY20{vintages[-1]['fy_label'][2:]} 10-K reads e-commerce as a source of its own package volume, not as a business it displaces: "
                f"'{h['ecommerce_quote']}'")
        theme_summary = ("no theme in the registry is live for a package delivery company on this date (" +
                         ", ".join(k for _, k, _ in live) + " are scoped to other businesses; e-commerce is a source of UPS's volume)")
        if h.get("ecommerce_competitor_quote"):    # (UPS 2018-2021) from the FY2019 10-K: e-commerce companies among its competitors
            why += (f"; its competition paragraph names '{h['ecommerce_competitor_quote']}' among its competitors, read as delivery "
                    "competition, not the retail distribution ECOMMERCE's scope names (text only)")
    keys = [k for _, k, _ in live]
    if "EV" in keys:        # (UPS 2018-2021) EV's ICE powertrains, auto parts and fuel retail and CRYPTO's payments and banks name no carrier
        absent = set(h["theme_absent"])
        assert "crypto" in absent and (h["ev_quote"] is None) == ("electric vehicle" in absent), (as_of, "EV and CRYPTO words")
        ev_lead = h.get("ev_lead") or "the 10-K names electric vehicles only as UPS's own purchase"   # (UPS 2022-2026) the vintage's reading
        ev = f"{ev_lead}: '{h['ev_quote']}'" if h["ev_quote"] else "the 10-K names no electric vehicles"
        why += ("; EV is out of scope (" + ev + ")" + ("; CRYPTO is out of scope (the 10-K names no crypto)" if "CRYPTO" in keys else "")
                + " (text only)")
    if "GENAI" in keys:     # (UPS 2022-2026) GENAI's software, services and content and GLP1's food and devices name no carrier
        absent = set(h.get("theme_absent", []))
        assert (h.get("ai_quote") is None) == ("artificial intelligence" in absent), (as_of, "AI words")
        why += ("; GENAI is out of scope (" + (f"the 10-K's AI words: '{h['ai_quote']}'" if h.get("ai_quote") else
                                               "the 10-K names no artificial intelligence") + ")"
                + ("; GLP1 is out of scope (the 10-K names no GLP-1 drug)" if "GLP1" in keys else "") + " (text only)")
    kind, pit_risk = h["kind"], 2
    assert kind == "CYCLICAL" or (kind == "DURABLE" and h["published"] >= "2024-01-01"), (as_of, "the kind follows the vintage's own "
                                                                                          "words (UPS 2022-2026: DURABLE from FY2023)")
    cat3 = (f"(3) The {fy_now} outlook — EPS ${money(eps_now)} ({how}); " + (f"revenue growth {fwd[0]:g}-{fwd[1]:g}% ({rg['doc']}), no "
            "margin guide in numbers" if rg else "no revenue or margin guide in numbers") if eg else
            f"(3) The {fy_now} outlook — none for the year: UPS guides the next quarter's EPS only")
    if not eg and stmts:   # (UPS 2018-2021) withdrawn or not given; a margin target where one is stated
        cat3 = (f"(3) The {fy_now} outlook — no EPS guide ({'withdrawn by the ' + wd[-1]['doc'] if wd else 'none given'}), "
                f"FY{last_fy % 100:02d}'s ${money(eps_now)} stands; " +
                (f"operating margin {fy_margin_base:.1f}% ({mgs[-1]['doc']}), no revenue guide in numbers" if margin_guided else
                 "no revenue or margin guide in numbers"))
    if cur_fy >= 2022:     # (UPS 2022-2026)
        cat3 = cat3_now
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:            # a filing accepted after the previous day's close, public before AS_OF's open (the AVGO, CRM and SCHW rule)
        rt = same_day[-1]["release_time"]
        if "during the session" in rt:   # (UPS 2014-2017) a Friday 8-K filed during the session dates its own week (the SCHW and LYB rule)
            assert dt.date.fromisoformat(as_of).weekday() == 4 or as_of == days[-1], (as_of, same_day[-1]["quarter"])
            tag = f"(day of the {same_day[-1]['quarter']} print, filed during the session)"
        else:
            assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                             "released on AS_OF, not before the open")
            tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("sources_extra", [])]
           + [public[i - 1]["source"]] + guide_ids + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} class B common stock ({exchange}: {listed}) and S&P 500, truncated "
                             "at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]} (the class B listing day or later)"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "adv_pct",
                   "intl_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = (f"Activity: {latest['sales_note']}; {latest['adv_note']}; {latest['intl_note']}; {latest['margin_note']}; "
                f"EPS {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = (f"{fwd_label}, applied to the year (no {fy_now} revenue guide)" if rg is None else
                    f"{fwd_label}, midpoint")
    if fy_rev_now:         # (UPS 2022-2026) a revenue guide in dollars: its midpoint
        fy_rev, fy_rev_label = fy_rev_now
    franchise_q = (f"{latest['quarter'].split()[0]} U.S. domestic volume {latest['adv_pct']:+.1f}%, operating margin {latest['opm']:.2f}% "
                   f"({latest['opm_bp']:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_ups.py from retro/facts/UPS.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF (the class B common stock)
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); package delivery "
               "signals with UPS's rule-T thresholds")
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

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = ''
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided operating margin step" if margin_guided else h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's U.S. domestic volume growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"the fiscal-year revenue growth guide" if rg else "no revenue guide in numbers: the latest quarter's revenue growth as reported"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: a fiscal-year operating margin target, method r2's guided step from PREV_FY_MARGIN" if margin_guided else "False: no margin guide, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # diluted shares, bn ({latest.get("shares_note") or "the print's weighted average"})
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/UPS)")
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
