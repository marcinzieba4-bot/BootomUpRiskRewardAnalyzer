#!/usr/bin/env python3
"""
Build MDLZ retrospective models from the dated fact sheet (retro/facts/MDLZ.json).

MDLZ is the series key (Yahoo's symbol). The company is Kraft Foods Inc. (KFT; NYSE, NASDAQ from 2012-06-26) to 2012-10-01 and Mondelēz
International, Inc. (NASDAQ: MDLZ) from 2012-10-02 (CIK 1103982), and the models print only the name, symbol and exchange the filings give on the
date. The PG sibling for a packaged food company with calendar fiscal years:
the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with Kraft's own signals and rule-T
thresholds (retro/templates/mdlz_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, restatements, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's MDLZ series from the listing on 2001-06-13; Yahoo lists no
     factor and its closes equal the 10-Ks' price tables for 2001-2008, so the close is the close as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "MDLZ"; decided before any MDLZ model was built or scored):
  - EPS: diluted GAAP EPS, from continuing operations once a business is discontinued, each year from the latest filing that reports it, the
    ten fiscal years to the latest one; a filing between 10-Ks that restates a year is a 'restatements' record until the next vintage;
  - a Q4 print's fiscal year ('fy_actual') extends the history from its release until the year's 10-K (the ACN rollover rule);
  - current-FY EPS: the midpoint of the latest numeric GAAP EPS guide for the year; a one-sided bound ('eps_bound') is shown only and the last
    numeric figure stands; none for the year: the last full year's EPS (the rollover rule);
  - forward revenue growth: the fiscal year's organic net revenue growth guide (the ACN fallback: no next-quarter guide is given; a one-sided
    bound, 'org_bound', is shown only and the last numeric figure stands), else the latest quarter's organic growth;
  - no operating margin guide in numbers: no guided step, the margin signal takes the latest quarter's change;
  - the P/E window runs from the listing (the listing-inside-the-window rule), up to ten years;
  - dividend: the latest quarterly rate, from the first filing read that states it.
The kind is DURABLE (no 10-K read calls the business cyclical; label only). OFFSHORE (scoped to IT services) and, from 2012-10-30, CLOUD (scoped to
hardware, software and data centers) are the registry themes live to 2014; the builder refuses events, a new Yahoo factor, a distribution or a change of
name not in the fact sheet, any other live theme and any date after LAST_BUILT until an encoding is decided.

The spin-off of the North American grocery business (Kraft Foods Group, effective 2012-10-02; retro/README.md, "MDLZ 2010-2013"). Yahoo books it as a
cash dividend of $14.173, not a factor, so its closes stay as traded. Every annual figure carries its basis ('with_grocery', 'snacks'), as published:
  - the P/E window pairs each day's close with the EPS of the businesses one share held that day, from the latest filing public on AS_OF; January to
    September 2012 has no full year with the grocery business, so the last one stands (the rollover rule);
  - growth is measured inside one basis: from 2012-10-02 the years without the grocery business stand and earlier years are scaled by the two bases'
    ratio in the first year both have (EPS and net revenues apart); a year distorted by one-off items on its basis leaves the history;
  - a guide for the company with the grocery business is not set against the share without it;
  - the 52-week range, volatility and beta leave out the first day after the spin-off and start the range there;
  - the date between the spin-off and the first filing with annual EPS on the share's basis (2012-10-05) is refused (the gate; GATE.md).

Added for 2014-2017 (retro/README.md, "MDLZ 2014-2017"; no earlier output changes):
  - a latest year distorted by one-off benefits (FY2015: the gain on the coffee business transactions; 'eps_excluded', on a Q4 print 'excluded') leaves
    the EPS history and its own days leave the P/E window ("ex-FY15"); its net revenues and shares stay; the last year in the history gives the
    current year's EPS (the rollover rule) and the margins of the EPS check;
  - the Adjusted Operating Income margin guide ('op_margin') is shown only, like the Adjusted EPS guide ('op_eps'): no guided step;
  - ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) are read on each vintage's 10-K ('theme_reads', printed once
    live): out of scope, so the watch list stays empty.

Added for 2018-2021 (retro/README.md, "MDLZ 2018-2021"; no earlier output changes):
  - a withdrawn outlook ('withdrawn', 2020-04-29) voids every earlier guide for its year until the company guides the year again;
  - once the ten years no longer reach the years before the spin-off's link year, or a year left out, the notes on them end;
  - EV (2020-01-01) and CRYPTO (2020-10-21) are read on each vintage's 10-K: out of scope.

Added for 2022-2026 (retro/README.md, "MDLZ 2022-2026"; no earlier output changes):
  - GENAI (2022-11-30) is read on each vintage's 10-K: out of scope;
  - GLP1 (2023-08-08) names snacks in its scope, so it is in scope: off the watch list until a company filing names weight-loss drugs, then on it
    ('glp1_acknowledged', the FY2023 10-K; the PEP and SBUX GLP1 rule: company-acknowledged, no market read, text only);
  - once no day of the P/E window is older than the spin-off, the EPS with the grocery business and its filing leave the model.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the
first trading day after it. Output goes to staging/retrospective/MDLZ until the series is added to the archive.

Usage
  python3 retro/build_mdlz.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_mdlz.py --weekly 2010-01-01 2013-12-31        # 209 dates: 208 built, 2012-10-05 refused
  python3 retro/build_mdlz.py --weekly 2014-01-06 2017-12-31        # 208 dates
  python3 retro/build_mdlz.py --weekly 2018-01-01 2021-12-31        # 209 dates
  python3 retro/build_mdlz.py --weekly 2022-01-03 2026-12-18        # 259 dates
  python3 retro/build_mdlz.py --gate-md                             # rewrite GATE.md
  python3 retro/build_mdlz.py 2008-05-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MDLZ/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "MDLZ.json")
ENGINE = os.path.join(HERE, "templates", "mdlz_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MDLZ")
SYMBOL = "MDLZ"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"org": (0, 1, 3, 5), "vol": (-1, 0, 2, 3), "sales": (-8, -3, 2, 26), "gross_margin": (-510, -230, 50, 220),
                     "op_margin": (-930, -490, -40, 400)}
RULE_T_YEARS = {"org": 5, "vol": 6, "sales": 9, "gross_margin": 9, "op_margin": 9}
RULE_T_KEYS = {"org": (1, False), "vol": (1, False), "sales": (1, False), "gross_margin": (10, False), "op_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "period", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "org_pct", "vol_pct", "gm", "gm_bp", "opm", "opm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "next_print",
              "sales_note", "org_note", "margin_note", "eps_note", "fy_actual", "basis"}
RAW_KEYS = {"sales_m", "sales_prior_m", "gm_m", "gm_prior_m", "oi_m", "oi_prior_m", "eps_q", "eps_q_prior", "dil_sh_m", "org_pct",
            "drivers_pp", "sales_pct_stated"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "margin", "margin_note", "pretax_margin",
                  "pretax_note", "gross_margin", "tax_rate", "tax_note", "sales_growth", "note"}
FY_ACTUAL_OPT = {"rows", "excluded"}
GUIDE_BASE = {"kind", "fy", "published", "source", "doc", "quote"}
GUIDE_KINDS = {"eps": {"eps_guide", "ex_items", "note"}, "eps_bound": {"why", "level", "ex_items"}, "fy_org": {"org_pct"},
               "org_bound": {"why", "level"}, "op_eps": {"why", "level"},
               "op_margin": {"why", "level", "base"}, "withdrawn": set()}
# the registry themes read for a packaged food company so far (retro/README.md, "MDLZ")
THEMES_READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
LAST_BUILT = "2026-12-24"   # no filing after 2026-12-18 to this date (MDLZ 2026, gap fill): later dates need their filings checked first
# Yahoo lists no factor for the series; any factor it comes to list refuses the build until it is encoded
YAHOO_FACTORS = {}


def spun_off(as_of, facts):
    """The distribution already effective on the date (the share no longer holds the business), else None."""
    d = [x for x in facts["distributions"] if x["effective"] <= as_of]
    assert len(d) <= 1 and all(x["published"] <= as_of for x in d), (as_of, "a distribution needs its encoding first")
    return d[0] if d else None


def gate(as_of, facts):
    """Why a date cannot be built (empty: it can): after a spin-off, no full year of EPS on the share's own basis is public yet."""
    x = spun_off(as_of, facts)
    if x and not [v for v in facts["history_vintages"] if v["published"] <= as_of and v.get("basis") == x["basis_after"]]:
        return (f"the share no longer holds {x['name']} (effective {x['effective']}) and no filing public on the date gives a fiscal year's EPS from "
                "continuing operations without it")
    return ""


def without_spun(v, kv):
    """The vintage's history on the share's basis with the ten years completed: earlier years from the last vintage with the spun-off business, scaled by
    the two bases' ratio in the first year both have, so each year's change is one inside a single basis. Returns the vintage and the two ratios."""
    v = copy.deepcopy(v)
    top, k = max(int(y) for y in {**v["eps_normalized"], **v["eps_excluded"]}), {}
    for d, s in (("eps_normalized", "eps_sources"), ("revenue_usd_b", "revenue_sources")):
        y0 = min(v[d], key=int)
        k[d] = (y0, v[d][y0] / kv[d][y0])
        for y, x in kv[d].items():
            if int(y) < int(y0):
                v[d][y], v[s][y] = round(x * k[d][1], 4), kv[s][y]
    for y, x in kv["diluted_shares_m"].items():                       # no share count changes with the spin-off
        if y not in v["diluted_shares_m"]:
            v["diluted_shares_m"][y], v["shares_sources"][y] = x, kv["shares_sources"][y]
    for d in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[d] = {y: v[d][y] for y in sorted(v[d], key=int) if int(y) > top - 10}
    return v, k


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (millions of dollars): the 10-K's stated effects over the prior year's net revenues, or the
    change between two years of one 10-K."""
    if k in ("org", "vol"):
        assert len(r["effects_m"]) == (1 if k == "vol" else 2) and all(f"(${x:,} million" in r["text"] for x in r["effects_m"]), (k, r["text"])
        return round(sum(r["effects_m"]) / r["sales_prior_m"] * 100 + 0.0, 2)
    if k == "sales":
        a, b = r["sales_m"]
        return round((b / a - 1) * 100 + 0.0, 2)
    (x0, x1), (s0, s1) = (r["gm_m"] if k == "gross_margin" else r["oi_m"]), r["sales_m"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            if y != "rows":
                assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) == RULE_T_YEARS[k], (k, "rule T reads the years the 10-Ks published by 2008-01-04 report")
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
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    mg = lambda x, s: round(x / s * 100 + 0.0, 2)
    want = {"sales_b": round(r["sales_m"] / 1000, 3), "sales_pct": g(r["sales_prior_m"], r["sales_m"]),
            "org_pct": r["org_pct"], "vol_pct": round(sum(r["drivers_pp"][:-1]) + 0.0, 1),
            "gm": mg(r["gm_m"], r["sales_m"]), "gm_bp": round((mg(r["gm_m"], r["sales_m"]) - mg(r["gm_prior_m"], r["sales_prior_m"])) * 100, 1),
            "opm": mg(r["oi_m"], r["sales_m"]), "opm_bp": round((mg(r["oi_m"], r["sales_m"]) - mg(r["oi_prior_m"], r["sales_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert abs((r["sales_m"] / r["sales_prior_m"] - 1) * 100 - r["sales_pct_stated"]) < 0.051, (p["quarter"], "stated growth and the statement differ")
    assert len(r["drivers_pp"]) in (2, 3) and abs(sum(r["drivers_pp"]) - r["org_pct"]) < 0.21, (p["quarter"], "the drivers and organic growth differ")
    a = p.get("fy_actual")
    if a:
        assert FY_ACTUAL_KEYS <= set(a) <= FY_ACTUAL_KEYS | FY_ACTUAL_OPT and p["q"] == 4 and a["fy"] == p["fy"] and a["eps"] > 0, \
            (p["quarter"], "full-year actuals")


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0)."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def pct_txt(lo, hi):
    if lo < 0:
        return f"{lo:g}%" if lo == hi else f"{lo:g}% to {hi:g}%"
    return f"{lo:g}%" if lo == hi else f"{lo:g}-{hi:g}%"


def fq_label(fy, q):
    return f"Q{q} FY{fy % 100:02d}"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    if as_of > LAST_BUILT:
        sys.exit(f"{as_of}: the filings were read to {LAST_BUILT}; extend the fact sheet before building later dates")
    if gate(as_of, facts):
        sys.exit(f"{as_of}: refused, {gate(as_of, facts)}")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    assert not yahoo and not facts["splits"], (as_of, "a split needs its encoding first")
    dist = spun_off(as_of, facts)
    cash = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["amount"] for v in chart["events"]["dividends"].values()}
    assert {d: a for d, a in cash.items() if a > 2 and d <= as_of} == ({dist["effective"]: dist["yahoo_cash"]} if dist else {}), \
        (as_of, "a distribution in Yahoo's record with no encoding")
    px = raw                                                         # no factor: Yahoo's close is the close as traded
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    src_pub = lambda x: facts["sources"][x]["published"]
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert g.get("kind") in GUIDE_KINDS and GUIDE_BASE <= set(g) <= GUIDE_BASE | {"basis"} | GUIDE_KINDS[g["kind"]], \
            (g.get("doc"), "a guide field with no encoding yet; decide one first")
        assert src_pub(g["source"]) <= g["published"], (g["doc"], "a guide before its source")
        if g["kind"].endswith("_bound"):
            assert re.search(r"at least|-plus|or more|%\+|\d\+ percent", g["quote"], re.I), (g["doc"], "a bound without its words")
    names = [n for n in facts["company_names"] if n["published"] <= as_of and n["effective"] <= as_of]
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        assert src_pub(p["source"]) <= p["published"], (p["quarter"], "a print before its source")
        check_print(p)
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    kv = None
    if dist:                                           # the years without the spun-off business, earlier ones scaled (one basis)
        assert h["basis"] == dist["basis_after"], (as_of, "a vintage on the other basis")
        kv = [v for v in vintages if v.get("basis") == dist["basis_before"]][-1]
        own = {int(y): e for y, e in h["eps_normalized"].items()}      # as published on the share's basis
        h, ratio = without_spun(h, kv)
    excluded = h["eps_excluded"]                       # years whose EPS is distorted: out of the EPS history, their other figures stay
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in excluded}
    margins = {int(k): v for k, v in h["op_margins"].items()}
    # a Q4 print's fiscal-year actuals extend the annual history from its release until the year's 10-K (the ACN rollover rule)
    fy_ids = []
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] <= max(reported(h)):
            continue
        y = str(a["fy"])
        h["eps_gaap"][y] = a["eps_gaap"]
        if "excluded" in a:
            excluded[y] = a["excluded"]
        else:
            h["eps_normalized"][y] = a["eps"]
            if dist:
                own[a["fy"]] = a["eps"]
        margins[a["fy"]] = a["margin"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["eps_sources"][y] = h["revenue_sources"][y] = h["shares_sources"][y] = p["source"]
        h["fiscal_year_ends"][y] = f"{y}-12-31"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_note"], tax_rate=a["tax_rate"], tax_note=a["tax_note"],
                 prev_fy_sales_growth=a["sales_growth"], gross_margin=a["gross_margin"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}')
        fy_ids.append(p["source"])
        for d in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):   # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    # a filing after the vintage that first prints a year on a new basis (a business discontinued, a new accounting method), until the next vintage
    rs_ids = []
    for r in [r for r in facts["restatements"] if h["published"] < r["published"] <= as_of]:
        assert set(r) <= {"published", "source", "eps", "revenue_usd_b", "rows", "why", "note"}, (r["published"], "a restatement field")
        for y, e in r["eps"].items():
            if y in h["eps_normalized"]:
                h["eps_normalized"][y] = e
                h["eps_sources"][y] = r["source"]
                if dist:
                    own[int(y)] = e
        for y, b in r.get("revenue_usd_b", {}).items():
            if y in h["revenue_usd_b"]:
                h["revenue_usd_b"][y] = b
                h["revenue_sources"][y] = r["source"]
        h["normalization"] += f"; {r['why']} ({r['source']}, {r['published']})"
        rs_ids.append(r["source"])
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the MDLZ builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["org_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy, base_fy = max(eps_hist), max(reported(h))   # the last year with an EPS in the history; the last year reported
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = fq_label(latest["fy"] + (1 if nq == 4 else 0), nq % 4 + 1)
    gl = [g for g in facts["guides"] if g["published"] <= as_of]
    other = []
    if dist:                                           # a guide for the company with the spun-off business is not set against the share without it
        other = [g for g in gl if g["fy"] == cur_fy and g.get("basis") == dist["basis_before"] and g["kind"] == "fy_org"]
        gl = [g for g in gl if g.get("basis") == dist["basis_after"]]
    wd = [g for g in gl if g["kind"] == "withdrawn" and g["fy"] == cur_fy]     # a withdrawn outlook voids every earlier guide for its year
    if wd:
        gl = [g for g in gl if g["fy"] != cur_fy or g["published"] > wd[-1]["published"]]
    voided = bool(wd) and not [g for g in gl if g["fy"] == cur_fy]              # until the company guides the year again
    guide_ids = []

    # ── current-FY EPS: the latest numeric guide for the year (midpoint, GAAP), else the last full year's EPS; one-sided bounds shown only ──
    m2 = lambda x: f"{x:.2f}"
    rng = lambda lo, hi: f"${m2(lo)}" if lo == hi else f"${m2(lo)}-{m2(hi)}"
    egs = [g for g in gl if g["kind"] == "eps" and g["fy"] == cur_fy]
    ebs = [g for g in gl if g["kind"] == "eps_bound" and g["fy"] == cur_fy]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        eps_label = f"{fy_e}: EPS guide, the {eg['doc']}'s diluted GAAP EPS of {rng(lo, hi)}" + (f", midpoint = ${money(eps_now)}" if lo != hi else "")
        eps_txt = f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" + (f" ('{eg['note']}')" if "note" in eg else "")
        guide_ids.append(eg["source"])
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        left = "".join(f"; FY{y % 100:02d} is left out, distorted" for y in range(last_fy + 1, base_fy + 1))
        eps_label = f"{fy_e}: no numeric EPS guide for the year in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule{left})"
        eps_txt = f"no numeric EPS guide for the year (FY{last_fy % 100:02d}'s ${money(eps_now)} stands{left})"
    if ebs and (not eg or ebs[-1]["published"] > eg["published"]):
        eps_txt += f"; shown only: '{ebs[-1]['quote']}' ({ebs[-1]['doc']}: {ebs[-1]['why']})"
        guide_ids.append(ebs[-1]["source"])
    oes = [g for g in gl if g["kind"] == "op_eps" and g["fy"] == cur_fy]
    if oes:
        eps_txt += f"; shown only: '{oes[-1]['quote']}' ({oes[-1]['doc']}: {oes[-1]['why']})"
        guide_ids.append(oes[-1]["source"])

    # ── forward revenue growth: the fiscal year's organic guide (no next-quarter guide exists), else the latest quarter's organic growth ──
    fg = [g for g in gl if g["kind"] == "fy_org" and g["fy"] == cur_fy]
    fb = [g for g in gl if g["kind"] == "org_bound" and g["fy"] == cur_fy]
    if fg:
        q = fg[-1]
        fwd = list(q["org_pct"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} organic net revenue guide", f"{fy_now} organic guide", fy_now
        rev_txt = f"BASE takes the {q['doc']}'s fiscal-year organic net revenue growth: '{q['quote']}'"
        guide_ids.append(q["source"])
    else:
        fwd = [latest["org_pct"]] * 2
        fwd_label, fwd_short, fwd_period = (f"no numeric organic guide, {latest['quarter']} organic growth", f"{latest['quarter'][:2]} organic",
                                            latest["quarter"])
        rev_txt = f"no numeric organic net revenue guide (BASE takes {latest['quarter']}'s organic growth, {latest['org_pct']:+g}%)"
        if other:
            rev_txt += (f"; shown only: '{other[-1]['quote']}' ({other[-1]['doc']}: a guide for the company with the grocery business the share no longer "
                        "holds)")
            guide_ids.append(other[-1]["source"])
    if fb and (not fg or fb[-1]["published"] > fg[-1]["published"]):
        rev_txt += f"; shown only: '{fb[-1]['quote']}' ({fb[-1]['doc']}: {fb[-1]['why']})"
        guide_ids.append(fb[-1]["source"])
    if voided:
        rev_txt += f"; the outlook for the year is withdrawn: '{wd[-1]['quote']}' ({wd[-1]['doc']})"
        guide_ids.append(wd[-1]["source"])
    rev_now = h["revenue_usd_b"][str(base_fy)]
    fy_rev = rev_now * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} net revenue guide)"

    # ── margin: no filing guides an operating margin in numbers, so no guided step ──
    if base_fy != last_fy:                             # the latest year is distorted: the last full year is the last one in the EPS history
        lab = f"FY{last_fy % 100:02d}"
        ref_y = [v for v in vintages if v["fy_label"] == lab][-1]
        h.update({k: ref_y[k] for k in ("prev_fy_op_margin", "prev_fy_op_margin_note", "check_pretax_margin", "check_pretax_note", "tax_rate", "tax_note")})
    prev_margin = margins[last_fy]
    prev_margin_note = h["prev_fy_op_margin_note"]
    fy_margin_base, margin_guided = prev_margin, False
    margin_comment = "False: no operating margin guide for the year, so no guided step; the signal uses the latest quarter's change"
    no_margin = "no operating margin guide"
    oms = [g for g in gl if g["kind"] == "op_margin" and g["fy"] == cur_fy]
    if oms:                                            # the adjusted margin leaves out the costs the EPS here keeps in: shown only
        no_margin = "no reported operating margin guide"
        guide_ids.append(oms[-1]["source"])
    guide_text = (f"{fy_now}: {rev_txt}; {no_margin}" + (f" (shown only: '{oms[-1]['quote']}', {oms[-1]['doc']}: {oms[-1]['why']})" if oms else "")
                  + f"; {eps_txt}")

    # ── dividend: the latest quarterly rate ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of and (not dist or d.get("basis") == dist["basis_after"])]
    if dist and not dv:                                # no filing states a rate for the share after the spin-off yet
        dv = [{"quarterly": 0.0, "source": dist["source"], "note": f"no rate stated yet for the share after the spin-off ({dist['source']})"}]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display) ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    since = dist["effective"] if dist else ""
    on_b = [d for d in yr if d >= since]               # the range and the low: days on the share's own basis only
    range_cut = len(on_b) < len(yr)
    low52, high52 = min(px[d][1] for d in on_b), max(px[d][0] for d in on_b)
    common = [d for d in yr if d in spx]
    steps = [i for i in range(1, len(common)) if common[i] != since]   # the first day after a spin-off compares two different shares
    ra = [math.log(px[common[i]][2] / px[common[i - 1]][2]) for i in steps]
    rm = [math.log(spx[common[i]][2] / spx[common[i - 1]][2]) for i in steps]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}                                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    if dist:                                           # each day's close over the EPS of the businesses the share held that day, as published
        k_eps = {int(y): e for y, e in kv["eps_normalized"].items()}
        own[cur_fy] = eps_now
        eps_of = lambda d: k_eps[min(fiscal_year(d), max(k_eps))] if d < since else own[fy(d)]
        gone = sorted({fy(d) for d in window if d >= since} & {int(y) for y in excluded})   # an excluded year's own days leave the window
        window = [d for d in window if d < since or fy(d) not in gone]
    else:
        gone = []
        eps_of = lambda d: eps[fy(d)]
        assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    assert window[0] >= facts["listings"][0]["effective"], (as_of, "a P/E before the first trading day")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in gone)
    pe = {d: px[d][2] / eps_of(d) for d in window}
    srt = sorted(pe.values())
    qtl = lambda p: round(srt[int(p * (len(srt) - 1))], 1)
    pctl = {"p5": qtl(.05), "p10": qtl(.10), "p25": qtl(.25), "median": qtl(.5), "p75": qtl(.75), "p90": qtl(.9), "max": round(srt[-1], 1)}
    pe_now_pctl = round(sum(v <= close / eps_now for v in srt) / len(srt) * 100)
    yearly = []
    for y in sorted({d[:4] for d in window}):
        dd = min((d for d in window if d.startswith(y)), key=lambda d: pe[d])
        yearly.append((y, round(pe[dd], 1), dd))
    ref = min(on_b, key=lambda d: px[d][2])

    # ── era-dependent text, from facts only: OFFSHORE (scoped to IT services), CLOUD from 2012-10-30 (scoped to hardware and data centers) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] == THEMES_READ[:len(live)], (as_of, "a live theme needs its scope reading for MDLZ first", live)
    glp1 = [x for x in live if x[1] == "GLP1"]           # names snacks: read apart, below
    live = [x for x in live if x[1] != "GLP1"]
    why = (h["why"] + "; live themes: " + "; ".join(f"{k} (from {lf}), scoped to '{sc}'" for lf, k, sc in live)
           + ": not this company's business (packaged food)" + (", so the watch list is empty" if not glp1 else "")
           + (f"; {h['cloud_note']}" if "CLOUD" in [k for _, k, _ in live] else "")
           + "".join(f"; {k}: {h['theme_reads'][k]}" for _, k, _ in live if k not in ("OFFSHORE", "CLOUD")))
    watch, factors = [], []
    sig_name, trigger = "Disruption: none live in scope", "A registry theme comes to cover packaged food"
    theme_summary = "no disruption theme in the registry is live for a packaged food company on this date"
    stage = "none in scope"
    if glp1:
        (lf, _, sc), e = glp1[0], h.get("glp1_acknowledged")
        why += f"; GLP1 (from {lf}), scoped to '{sc}': "
        if e:
            why += (f"in scope, as it names snacks, and the {e['doc']} names it among the shifts in consumer preferences ('{e['risk_quote']}'), so it is on the watch list: "
                    "company-acknowledged, no market read, text only")
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            watch = [{"theme": "GLP1", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: the company's own {e['doc']}, under '{e['heading']}', says '{e['risk_quote']}' The stock trades at {close / eps_now:.1f}x {fy_e_s} — "
                                 f"{val_word}. Re-file as DISRUPTION_EXPOSED (GLP1) only if dated evidence shows the market pricing lower demand from weight-loss drugs into "
                                 "Mondelēz International's own multiple.")}]
            sig_name, trigger = "GLP-1: named in the 10-K, no figure given", "Weight-loss drugs cut snack volumes"
            theme_summary = "GLP-1 drugs are live and company-acknowledged; no dated evidence ties the multiple to them"
            stage = "glp1"
        else:
            why += h["theme_reads"]["GLP1"]
            sig_name, trigger = "Disruption: GLP-1 in scope, off the list", "A company filing names lower demand from weight-loss drugs"
            theme_summary = "GLP-1 drugs are the one live theme that names snacks; no company filing public on the date names them, so the watch list is empty"
    key_tail = ("Brands, pricing and cost savings carry the margin; the bear needs\n"
                "  volume losses that pricing and savings cannot cover.")
    kind, pit_risk = h["kind"], 2
    assert kind == "DURABLE", (as_of, kind)
    cat3 = (f"(3) The {fy_now} outlook — EPS ${money(eps_now)} ({'guided' if eg else 'last full year'}); organic net revenues {pct_txt(*fwd)} "
            f"({fwd_short}); {no_margin}")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1]["release_time"]
        assert f"after the close: counts from {as_of}" in rt or "public before that day's open" in rt, \
            (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = (f"(first close after the {same_day[-1]['quarter']} release, accepted after the prior close)" if "after the close" in rt
               else f"(day of the {same_day[-1]['quarter']} release, public before the open)")

    company = names[-1]["name"] if names else h["company"]
    deals = {}
    for x in facts.get("deals", []):                   # announced and closed deals: text only, until the next history vintage
        if h["published"] < x["published"] <= as_of:
            deals[x["topic"]] = x
    grocery = bool(dist) and (window[0] < since or min(eps_hist) < int(ratio["eps_normalized"][0]) or min(map(int, h["revenue_usd_b"])) < int(ratio["revenue_usd_b"][0]))
    ids = (list(h["sources"]) + ([dist["source"]] + (list(kv["sources"]) if grocery else []) if dist else []) + fy_ids + rs_ids + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + [dividend_src, listing[-1]["source"]] + [x["source"] for x in deals.values()])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "org_pct", "vol_pct", "gm", "gm_bp", "opm", "opm_bp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    shares_note = h["shares_note"]
    if "buyback" in deals:                             # an authorization newer than the vintage replaces its cash return sentence
        h["cash_return_text"] = f"{deals['buyback']['text']} ({deals['buyback']['source']})"
    div_text = f"dividend ${dividend:.2f} a year" if dividend else "no dividend rate stated yet for the share after the spin-off"
    activity = f"Activity: {latest['sales_note']}; {latest['org_note']}; {latest['margin_note']}; EPS {latest['eps_note']}"
    activity += "".join(f"; {x['text']} ({x['source']})" for x in deals.values())
    if dist and latest["basis"] == dist["basis_before"]:
        activity += "; this print still has the grocery business, which the share no longer holds"
    basis_facts, norm_note, rev_note = "", h["normalization"], ""
    if dist:
        (ye, ke), (yr0, kr) = ratio["eps_normalized"], ratio["revenue_usd_b"]
        last_k, first_k = max(k_eps), min(k_eps)
        scaled = lambda hist, y0: min(hist) < int(y0)      # earlier years, scaled, are still among the ten
        first = base_fy - 9                                # the first of the ten fiscal years
        norm_note += ("" if not scaled(eps_hist, ye) else
                      f"; FY{int(ye) % 100:02d} is the first year on this basis in the history, so earlier years are the {kv['doc']}'s with the grocery business "
                      f"times {ke:.4f}, the two bases' ratio in FY{int(ye) % 100:02d}: each year's change is one inside a single basis")
        norm_note += ("".join(f"; FY{int(y) % 100:02d} (${x['eps']:.2f}) is left out, distorted: {x['why']}" for y, x in excluded.items() if int(y) >= first))
        rev_note = "" if not scaled(rev, yr0) else f"; years before FY{int(yr0) % 100:02d} are the {kv['doc']}'s with the grocery business times {kr:.4f}"
        by = {"with the grocery business": {y: k_eps[y] for y in sorted(k_eps)}, "without it": {y: own[y] for y in sorted(own) if y != cur_fy}}
        basis_facts = (f"EPS_BY_BASIS  = {by!r}   # as published; the P/E window reads the first for days before {since} (FY{last_k % 100:02d}'s for 2012, "
                       f"which has no full year with it) and the second, with the current year's EPS, from then\n")
        if not grocery:                                    # no day of the window and no year of the history has the grocery business any more
            del by["with the grocery business"]
            basis_facts = f"EPS_BY_BASIS  = {by!r}   # as published; every day of the P/E window is without the grocery business\n"
        assert engine.count("The history holds the ten fiscal years to the latest one on\n# every date") == 1, "the engine's history comment"
        engine = engine.replace("The history holds the ten fiscal years to the latest one on\n# every date",
                                "The history holds the ten fiscal years to the latest one,\n# less the years EPS_NORM's comment leaves out")
        engine = engine.replace('print(f"  52-week range:        {CUR}', 'print(f"  {RANGE_LABEL + \':\':<22}{CUR}') if range_cut else engine
        assert not range_cut or engine.count("RANGE_LABEL") == 1, "the engine's range line"
    franchise_q = (f"{latest['quarter'].split()[0]} organic net revenues {latest['org_pct']:+.1f}%, volume/mix {latest['vol_pct']:+.1f}pp, "
                   f"gross margin {latest['gm']:.2f}% ({latest['gm_bp']:+.0f}bp)")
    if dist and latest["basis"] == dist["basis_before"]:
        franchise_q += ", with the grocery business"
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_mdlz.py from retro/facts/MDLZ.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); packaged food "
               "signals with the company's rule-T thresholds; calendar fiscal years")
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
{f'RANGE_LABEL     = "Since {since}"   # the range and the low start at the spin-off; volatility and beta leave its first day out' + chr(10) if range_cut else ""}REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}; calendar fiscal years) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}
{basis_facts}EPS_FIRST_EXCLUDED = ''
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net revenues, USD bn{rev_note}
SHARES_HIST   = {"{" + ", ".join(f"{y}: {num_lit(round(v, 3), as_of)}" for y, v in shares.items()) + "}"}   # {shares_note}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # {prev_margin_note}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's organic net revenue growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_label}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # diluted shares, bn
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text}, {div_text}, {h['cash_return_text']}")}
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


def write_gate_md(facts, dates, path):
    bad = {d: gate(d, facts) for d in dates if gate(d, facts)}
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# MDLZ: the dates not built\n\nGenerated by `retro/build_mdlz.py --gate-md` (retro/README.md, \"MDLZ 2010-2013\"). Method r2 needs a full fiscal year "
                 "of EPS on the share's own basis.\n\n" + "".join(f"- {d}: {w}.\n" for d, w in bad.items())
                 + f"\n{len(dates)} weekly dates from {dates[0]} to {dates[-1]}: {len(dates) - len(bad)} built, {len(bad)} refused.\n")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MDLZ)")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md, the refused dates of every range")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    if a.gate_md:
        print(write_gate_md(facts, weekly_dates("2008-01-01", LAST_BUILT, sorted(raw), facts["prints"]), os.path.join(a.out, "GATE.md")))
    for d in sorted(set(dates)):
        if gate(d, facts):
            print(f"{d}  refused: {gate(d, facts)}")
            continue
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<46}  latest print {q:<8}  themes: {stage}")


if __name__ == "__main__":
    main()
