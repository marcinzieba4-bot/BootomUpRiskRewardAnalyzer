#!/usr/bin/env python3
"""
Build RTX retrospective models from the dated fact sheet (retro/facts/RTX.json).

RTX is only the series key (Yahoo's symbol for the listing). To 2020-04-02 the company is United Technologies Corporation, NYSE: UTX, then
Raytheon Technologies Corporation, NYSE: RTX, and from 2023-07-17 RTX Corporation, CIK 101829, and every model prints the name and symbol its vintage and listing records give. The frozen rules (retro method r2), the weekly
dates and the market statistics are those of every series; the signals are the company's own (retro/templates/rtx_engine.py.tmpl). For
each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF: Yahoo's series times every factor it booked after AS_OF, which
     gives the close as traded. The 2-for-1 splits of 1999 and 2005 lie inside the P/E window and before every date, so the whole window
     is on one share basis, and the fact sheet divides each per-share figure printed before a split by it (re-derived here),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any RTX model was built or scored; retro/README.md, "RTX"):
  - EPS: diluted EPS from continuing operations before cumulative effects, as reported, each year from the latest filing that reports it;
  - current-FY EPS: the midpoint of the latest fiscal-year EPS range (or the point), from the releases;
  - forward revenue growth: the latest fiscal-year revenue figure in dollars, read as growth on the last full year's revenues (no filing
    guides a quarter); a one-sided bound or words give no figure, and with none for the year the latest quarter's growth stands;
  - no margin guide in numbers, so no guided step; the margin signal uses the latest quarter's pre-tax margin change;
  - dividend: the latest quarterly rate from the first filing that states it in numbers, else the vintage's.
The kind is CYCLICAL on each 10-K's own word for the aerospace markets (the class label only). The live themes (OFFSHORE, then CLOUD
from 2012-10-30, ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04, ENERGY_TRANSITION from 2015-12-12, EV from 2020-01-01, CRYPTO
from 2020-10-21, GENAI from 2022-11-30 and GLP1 from 2023-08-08) are scoped to other businesses. The builder refuses events, a factor in Yahoo's series that no split or distribution record
explains, and any other live theme until an encoding is decided, and every date from STOP on until the filings after it are encoded.

Added for 2010-2013 (retro/README.md, "RTX 2010-2013"), each a field an earlier fact does not carry, so 2008-2009 rebuild unchanged:
  - 'carrier_name' on a print: the segment that holds Carrier once a release no longer reports Carrier alone. Its growth, against the
    year-ago quarter as the same release shows it, is the first signal, on Carrier's own frozen thresholds (segment_engine);
  - 'shares_from': a release without a share count takes the latest quarter's count public by then (the EPS check only); its full year
    joins the share history with the 10-K;
  - 'restates' on fy_actual: a Q4 release that prints the year before on a new basis replaces that year's EPS and revenues until the
    10-K (the HON encoding);
  - a vintage from an 8-K that revises the last year for discontinued operations; 'revenue_note' and 'cloud_reading' are its texts.

Added for 2014-2017 (retro/README.md, "RTX 2014-2017"):
  - EPS is the company's adjusted figure from continuing operations for each year that a filing gives it for (from the Q4 2015 release), and so
    are the guides from then on; 'eps_detail' keeps the year's reported figure ('reported');
  - a revenue guide without a business the last published year still holds is read on that year until a filing restates it (the LOW 2011 rule);
  - 'theme_readings': the 10-K's own words on each theme that went live in 2015.

Added for 2018-2021 (retro/README.md, "RTX 2018-2021"):
  - 'distributions': Carrier and Otis, both on 2020-04-03. They are not splits. Yahoo books the two as one factor (retro_tool.restate_factor), which is undone for
    the days before them on every date, so each price stays as traded; per-share facts are not restated by them;
  - like with like across them (the MO 2008-2009 and MDLZ 2010-2013 encoding). Every annual figure is on one basis, with the two businesses or
    without ('basis'). The P/E window pairs each day's close with the EPS of the businesses one share held that day, as published; January to
    April 2020 has no full year with them, so FY2019's stands (the rollover rule). Growth is measured inside one basis: the years without them
    stand, and earlier years are scaled by the two bases' ratio in the first year both have. A year distorted on its basis leaves the history
    on that basis only. The 52-week range, volatility and beta leave out the first day after them and start the range there;
  - the dates between them and the first filing with a full year's EPS on the share's own basis are refused (gate; GATE.md);
  - 'company_names': the name from the day of the merger on;
  - carrier_pct None with 'carrier_gone': the segment that holds Carrier is no longer reported (n/r, scored BASE by the frozen engine);
  - 'eps_excluded' and a Q4 release whose year is excluded: the year and its days leave the EPS history and the P/E window, its sales and
    shares stay (the NKE FY2018 and XOM FY2020 encoding);
  - 'adj_only' on a guide: an adjusted EPS range that also leaves out recurring amortization is text, no EPS figure (the SYK and DHR rule).

Added for 2022-2026 (retro/README.md, "RTX 2022-2026"); no earlier model changes:
  - a second 'company_names' record: the name in force on the date, whichever name the vintage's own document carries;
  - GENAI and GLP1 have a reading in each vintage in use while they are live;
  - once the ten years hold no scaled year (from the Q4 2024 release for sales, the Q4 2025 release for EPS), the sentence on the scaling leaves.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. A Q4 print's twelve months extend the history from its release until the 10-K; a year that would make
eleven drops the first.

Usage
  python3 retro/build_rtx.py --weekly 2008-01-01 2026-12-18
  python3 retro/build_rtx.py 2008-01-24
  python3 retro/build_rtx.py --gate-md            # writes GATE.md: the dates refused
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/RTX/<AS_OF> --no-index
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
from build_unp import money, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "RTX.json")
ENGINE = os.path.join(HERE, "templates", "rtx_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "RTX")
SYMBOL = "RTX"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"carrier": (-10, -1, 7, 18), "pw": (-13, -4, 5, 20), "revenue": (-6, 1, 9, 21),
                     "seg_margin": (-550, -260, 40, 520), "pretax_margin": (-590, -270, 50, 520)}
RULE_T_KEYS = {"carrier": (1, False), "pw": (1, False), "revenue": (1, False), "seg_margin": (10, False), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct", "carrier_pct",
              "pw_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "sales_note", "seg_note",
              "margin_note", "eps_note", "orders_note", "cash_note", "next_print", "source_title", "fy_actual",
              "carrier_name", "shares_from", "carrier_gone"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "more_quotes", "eps_guide", "eps_guide_note", "rev_guide_usd_b", "note"}
GUIDE_OPTIONAL = {"adj_only"}      # (RTX 2018-2021) an adjusted range on a definition that leaves out recurring amortization: text only
YAHOO_FACTORS = {"1999-05-18": 2.0, "2005-06-13": 2.0, "2020-04-03": 1.6954}   # every factor from 1998 on, the last as retro_tool.py restates it; a new one is refused
STOP = "2026-12-28"     # the filings are read to the week of 2026-12-24 (none after 2026-12-18: RTX 2026, gap fill): no date from the Monday after it on is built


def fiscal_year(day):
    """The company's fiscal year is the calendar year."""
    return int(day[:4])


def eps_rng(lo, hi):
    """an EPS range: '4.65-4.85'; a point: '4.10'"""
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def usd_rng(lo, hi):
    b = lambda v: f"{v:g}"
    return f"about ${b(lo)}B" if lo == hi else f"${b(lo)}-{b(hi)}B"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars)."""
    (x0, x1) = r["x"]
    if "s" in r:
        return round((x1 / r["s"][1] - x0 / r["s"][0]) * 10000 + 0.0, 1)
    return round((x1 / x0 - 1) * 100 + 0.0, 2)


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


def check_basis(facts, h, as_of):
    """Every per-share figure and share count of a vintage, re-derived: as printed, over (times) the splits public on AS_OF that took effect
    after its source was published."""
    f = lambda sid: math.prod(s["ratio"] for s in facts["splits"] if facts["sources"][sid]["published"] < s["effective"] <= as_of)
    for y, e in h["eps_normalized"].items():
        d, n = h["eps_detail"][y], h["shares_detail"][y]
        assert d["divided_by"] == f(d["source"]) and abs(d["printed"] / d["divided_by"] - e) < 1e-4, (h["doc"], y, "EPS basis")
        assert n["times"] == f(n["source"]) and abs(n["printed_m"] * n["times"] - h["diluted_shares_m"][y]) < 0.06, (h["doc"], y, "share basis")


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    gone = r["carrier_m"] is None                      # (RTX 2018-2021) the segment left the accounts
    assert gone == (p["carrier_pct"] is None) == ("carrier_gone" in p), (p["quarter"], "the segment that holds Carrier")
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "carrier_pct": None if gone else g(r["carrier_prior_m"], r["carrier_m"]), "pw_pct": g(r["pw_prior_m"], r["pw_m"]),
            "segm": mg(r["sp_m"], r["segrev_m"]),
            "segm_bp": round((mg(r["sp_m"], r["segrev_m"]) - mg(r["sp_prior_m"], r["segrev_prior_m"])) * 100 + 0.0, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)


def spun_off(as_of, facts):
    """The distributions already effective on the date (one share no longer holds the businesses); they share one day and one pair of bases."""
    d = [x for x in facts["distributions"] if x["effective"] <= as_of]
    assert len({(x["effective"], x["basis_after"]) for x in d}) <= 1 and all(x["published"] <= x["effective"] for x in d), (as_of, "a distribution needs its encoding first")
    return d


def gate(as_of, facts):
    """Why a date cannot be built (empty: it can): after the distributions, no full year of EPS on the share's own basis is public yet."""
    d = spun_off(as_of, facts)
    if d and not [v for v in facts["history_vintages"] if v["published"] <= as_of and v.get("basis") == d[0]["basis_after"]]:
        return (f"the share no longer holds {' and '.join(x['name'] for x in d)} (distributed {d[0]['effective']}), and no filing public on the date gives a fiscal year's "
                "EPS from continuing operations without them, other than pro forma")
    return ""


def without_spun(v, kv):
    """A vintage on the share's own basis with its ten years completed (the MO and MDLZ encoding): earlier years from the last vintage with the distributed
    businesses, scaled by the two bases' ratio in the first year both have, so each year's change is one inside a single basis. Returns the ratios too."""
    v, k = copy.deepcopy(v), {}
    top = max(int(y) for y in {**v["eps_normalized"], **v["eps_excluded"]})
    for d in ("eps_normalized", "revenue_usd_b"):
        y0 = min(v[d], key=int)
        k[d] = (int(y0), v[d][y0] / kv[d][y0])
        for y, x in kv[d].items():
            if int(y) < int(y0):
                v[d][y] = round(x * k[d][1], 4)
    for y, x in kv["diluted_shares_m"].items():        # no share count changes with a distribution
        v["diluted_shares_m"].setdefault(y, x)
    for d in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[d] = {y: v[d][y] for y in sorted(v[d], key=int) if int(y) > top - 10}
    return v, k


def segment_engine(engine, name, reported, since=None, gone=False, short="United Technologies"):
    """The engine for a history that starts after FY2008 (reported: the last full year in it): what the comment says of
    the two segments' size is dated to the 10-K that chose them. Once a print carries the segment that holds Carrier, its name replaces
    Carrier's in the signal and the texts; the thresholds stay."""
    def sub(old, new, n=1):
        nonlocal engine
        assert engine.count(old) == n, (old, engine.count(old))
        engine = engine.replace(old, new)
    if reported < 2009:
        assert name == "Carrier"
        return engine
    if since:              # (RTX 2018-2021) Carrier again the segment's name (since: the first print that uses it)
        own = "# The house engine with United Technologies' own signals (revenues of Carrier and of Pratt &\n# Whitney, its two largest segments, total revenues,"
        if gone:
            sub(own, f"# The house engine with {short}{chr(39) if short.endswith('s') else chr(39) + 's'} own signals (revenues of Carrier, not reported since its\n"
                     "# distribution on 2020-04-03, and of Pratt & Whitney, total revenues,")
            sub('"Housing and construction demand falls"', '"Distributed 2020-04-03: not reported"')
            sub('"Construction and aerospace turn together"', '"Airline and defense demand turn together"')
            sub("""the bear case needs Carrier ({_now(L['carrier_pct'], '%')} now) and Pratt & Whitney
  ({_now(L['pw_pct'], '%')} now) to weaken together.""", """the bear case needs Pratt & Whitney ({_now(L['pw_pct'], '%')} now) and total revenues
  ({_now(L['sales_pct'], '%')} now) to weaken together.""")
            sub("the next read on Carrier ({_now(L['carrier_pct'], '%')} now) and Pratt & Whitney ({_now(L['pw_pct'], '%')} now)",
                "the next read on Pratt & Whitney ({_now(L['pw_pct'], '%')} now) and the segment margin")
            sub("Carrier revenues {_now(L['carrier_pct'], '%')} and Pratt & Whitney revenues", "Pratt & Whitney revenues")
        else:
            sub(own, f"# The house engine with {short}' own signals (revenues of Carrier, the segment called\n"
                     "# UTC Climate, Controls & Security to the Q3 2018 print, and of Pratt & Whitney, total revenues,")
        sub("# reported, restructuring charges and one-time items included",
            "# reported, restructuring charges and one-time items included. The first signal keeps the thresholds of the Carrier\n"
            "# segment of 1997-2006, " + ("and has no figure (scored BASE)" if gone else "the larger part of today's"))
        return engine
    if name == "Carrier":
        sub("# Whitney, its two largest segments, total revenues,", "# Whitney, its two largest segments in the FY2006 10-K, total revenues,")
        return engine
    sub("# The house engine with United Technologies' own signals (revenues of Carrier and of Pratt &\n# Whitney, its two largest segments, total revenues,",
        f"# The house engine with United Technologies' own signals (revenues of {name}, the segment\n# that holds Carrier, and of Pratt & "
        "Whitney, total revenues,")
    sub('("Carrier revenue growth", "% YoY",', f'("{name}", "% YoY",')
    sub("# reported, restructuring charges and one-time items included",
        "# reported, restructuring charges and one-time items included. The first signal keeps the thresholds of Carrier,\n# the larger part of its segment")
    sub("; Carrier {_now(L['carrier_pct'], '%')}, ", "; " + name + " {_now(L['carrier_pct'], '%')}, ")
    sub("the bear case needs Carrier ({_now", "the bear case needs " + name + " ({_now")
    sub("the next read on Carrier ({_now", "the next read on " + name + " ({_now")
    sub('f"Carrier revenues {_now', 'f"' + name + ' revenues {_now')
    return engine


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    if as_of >= STOP:
        sys.exit(f"{as_of}: the fact sheet holds the filings before {STOP}; encode the later ones first")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(f, 4) for d, f in yahoo.items() if d > "1998-01-01"} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the "
                                                                                            "encoded ones")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    # (RTX 2018-2021) distributions are not splits: from their day on, Yahoo's one factor for the day is undone for the days before it
    dists = spun_off(as_of, facts)
    since = dists[0]["effective"] if dists else ""
    if dists:
        assert not gate(as_of, facts), gate(as_of, facts)
        px = {d: (tuple(v * yahoo[since] for v in hlc) if d < since else hlc) for d, hlc in px.items()}
    names = [x for x in facts["company_names"] if x["published"] <= as_of and x["effective"] <= as_of]
    for kind in ("events",):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the RTX builder has no encoding for {kind}; decide one first")
    assert {x["effective"]: x["ratio"] for x in facts["splits"] if x["effective"] <= as_of} == \
        {d: f for d, f in yahoo.items() if "1998-01-01" < d <= as_of and d not in {x["effective"] for x in dists}}, (as_of, "the split records differ from Yahoo's")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert f"{y}-12-31" == end, (y, end)
        check_basis(facts, v, as_of)
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) - GUIDE_OPTIONAL == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) ^ GUIDE_KEYS)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    kv, ratio, own = None, None, {}
    if dists:                                          # the years without the distributed businesses, earlier ones scaled (one basis)
        assert h["basis"] == dists[0]["basis_after"] and h["company"] in [x["company"] for x in names], (as_of, "a vintage on the other basis")
        kv = [v for v in vintages if v.get("basis") != dists[0]["basis_after"]][-1]
        own = {int(y): e for y, e in h["eps_normalized"].items()}      # as published on the share's own basis
        h, ratio = without_spun(h, kv)
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):           # the 10-K vintage, once out, wins
            y = str(a["fy"])
            out_ = a["eps_normalized"] is None         # (RTX 2018-2021) the year is excluded: no EPS, its days leave the window
            assert out_ == ("excluded_note" in a) and (out_ or a["eps_normalized"] > 0), (p["quarter"], "an excluded year")
            again = {k: x for k, x in a.get("restates", {}).items() if k in h["eps_normalized"]}
            own.update({} if out_ or not dists else {a["fy"]: a["eps_normalized"]})      # a release after the distributions is on the share's own basis
            h.update(eps_normalized={**h["eps_normalized"], **{k: x["eps"] for k, x in again.items()}},
                     revenue_usd_b={**h["revenue_usd_b"], **{k: x["revenue_usd_b"] for k, x in again.items()}},
                     normalization=h["normalization"] + "".join(f'; {x["note"]}, until the 10-K' for x in again.values()),
                     **({"revenue_note": h.get("revenue_note", "revenues, USD bn") + f"; FY{int(max(again)) % 100:02d} as the {p['quarter']} release shows it"}
                        if again else {}))
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], **({} if out_ else {y: a["eps_normalized"]})},
                     eps_excluded={**h.get("eps_excluded", {}), **({y: a["excluded_note"]} if out_ else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], **({y: a["diluted_shares_m"]} if a["diluted_shares_m"] is not None else {})},
                     shares_note=h["shares_note"] + (f'; {a["shares_note"]}' if a.get("shares_note") else ""),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    ys = sorted(int(k) for k in h["eps_normalized"])
    top = max(reported(h))
    if ys[0] <= top - 10:   # the ten fiscal years to the latest one: a Q4 print's year that would make eleven drops the first
        keep = {str(y) for y in range(top - 9, top + 1)}
        cut = lambda d: {k: v for k, v in d.items() if k in keep}
        h.update(eps_normalized=cut(h["eps_normalized"]), revenue_usd_b=cut(h["revenue_usd_b"]), diluted_shares_m=cut(h["diluted_shares_m"]),
                 pe_window_start=f"{top - 9}-01-01", extended=f'{h["extended"]}; FY{ys[0] % 100:02d} leaves (the ten fiscal years to the latest one)')
        if ys[0] == 1999:                              # the vintage's sentence on 1999's charges leaves with the year
            t0, t1 = " (1999's reported figure stays:", "publishes an EPS excluding them)"
            n = h["normalization"]
            assert n.count(t0) == 1 and n.count(t1) == 1
            h["normalization"] = n[:n.index(t0)] + n[n.index(t1) + len(t1):]
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev_s = f"FY{max(rev) % 100:02d}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    stated = lambda k: next((g for g in reversed(guides) if g.get(k) is not None), None)
    ge, gr = stated("eps_guide"), stated("rev_guide_usd_b")
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 4)
        eps_label = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']})"
    else:      # no numeric EPS guide yet: the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        eps_label = eps_label_short = f"{fy_e}: no numeric EPS guide yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        adj = stated("adj_only")
        if adj:
            eps_label = eps_label_short = (f"{fy_e}: no guide used (adjusted only, without recurring amortization), FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
    if gr:                     # fiscal-year revenue figure in dollars, read as growth on the last full year
        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr["rev_guide_usd_b"]]
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue guide", f"{fy_now} guide", fy_now
        fwd_kind = (f"fiscal-year revenue guide {usd_rng(*gr['rev_guide_usd_b'])} ({gr['doc']}) on {fy_prev_s}'s ${last_rev:.3f}B "
                    "(no filing guides a quarter)")
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} revenue guide midpoint ({gr['doc']})"
    else:                      # no revenue guide in numbers: the latest quarter's revenue growth stands in
        fwd = [latest["sales_pct"]] * 2
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} revenue growth (no {fy_now} guide)", f"{latest['quarter'][:2]} revenues YoY", latest["quarter"]
        fwd_kind = f"no revenue guide in numbers: {latest['quarter']} revenue growth"
        fy_rev_b, fy_rev_label = last_rev * (1 + latest["sales_pct"] / 100), f"the {fwd_label}, applied to the year"
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]     # no filing gives a margin guide in numbers
    if guides:
        bits = ([f"EPS ${eps_rng(*ge['eps_guide'])} ({ge['doc']}: {ge['eps_guide_note']})"] if ge else
                [f"adjusted EPS ${eps_rng(*adj['adj_only'])} ({adj['doc']}), text only"] if adj else ["no EPS range in numbers"]) + \
               ([f"revenue {usd_rng(*gr['rev_guide_usd_b'])} ({pct_range(*fwd)} on {fy_prev_s}'s ${last_rev:.2f}B; {gr['doc']})"]
                if gr else ["no revenue guide in numbers"]) + \
               ["no margin guide in numbers"] + \
               [f"{g['doc']}: '{g['quote']}' ({g['note']})" for g in guides[-1:] if g.get("note")]
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet; the latest quarter's revenue growth stands in"
    margin_comment = "False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change"
    cat3 = (f"(3) The {fy_now} EPS guide — ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" if ge
            else f"(3) The company's adjusted {fy_now} range — ${eps_rng(*adj['adj_only'])} ({adj['doc']}), not on this model's EPS basis" if adj
            else f"(3) A numeric {fy_now} EPS guide — none yet")

    # ── dividend: the latest declared quarterly rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── listing (display): name and symbol of the date ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    on_b = [d for d in yr if d >= since]               # the range and the low: days on the share's own basis only
    low52, high52 = min(px[d][1] for d in on_b), max(px[d][0] for d in on_b)
    common = [d for d in yr if d in spx]
    steps = [i for i in range(1, len(common)) if common[i] != since]   # the first day after a distribution compares two different shares
    ra = [math.log(px[common[i]][2] / px[common[i - 1]][2]) for i in steps]
    rm = [math.log(spx[common[i]][2] / spx[common[i - 1]][2]) for i in steps]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}                                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    # the window: ten years to AS_OF
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    gone = sorted({fy(d) for d in window if d >= since} & set(excluded))       # an excluded year's own days leave the window
    window = [d for d in window if d < since or fy(d) not in excluded]
    if dists:                                          # each day's close over the EPS of the businesses the share held that day, as published
        k_eps = {int(y): e for y, e in kv["eps_normalized"].items()}
        own[cur_fy] = eps_now
        eps_of = lambda d: k_eps[min(fiscal_year(d), max(k_eps))] if d < since else own[fy(d)]
    else:
        assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
        eps_of = lambda d: eps[fy(d)]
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

    # ── era-dependent text, from facts only: every live theme is scoped to other businesses ──
    live = sorted((t["live_from"], k) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    known = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
    assert [k for _, k in live] == known[:len(live)], (as_of, "a live theme needs its scope reading for this company first", live)
    stage, watch, factors = "none", [], []
    field = "aerospace or defense" if names else "building systems or aerospace"      # (RTX 2018-2021) after the distributions and the merger
    sig_name, trigger = "Disruption theme: none in scope", f"No live theme covers {field}"
    theme_summary = f"no theme in the registry is live for {field} on this date; none has dated evidence"
    key_tail = ("Elevator service, aircraft engine\n  spares and military programs carry the base; heating and cooling equipment and new\n"
                "  building systems swing with housing and construction.")
    if names:
        key_tail = ("Military programs and the\n  installed engine and avionics fleet carry the base; airline traffic drives the spares.")
    scopes = "OFFSHORE is scoped to IT services" + (f" and CLOUD to on-premise hardware, storage, databases and data-center outsourcing; "
                                                    f"{h['cloud_reading']}" if len(live) > 1 else "")
    scopes += "".join(f"; {k} to {t}; {h['theme_readings'][k]}" for k, t in (
        ("ECOMMERCE", "physical retail, malls, grocery and the distribution of consumer goods"), ("STREAMING", "television networks and pay-TV"),
        ("ENERGY_TRANSITION", "oil, gas and coal reserves and refining"),
        ("EV", "combustion powertrains, auto parts and fuel retail"), ("CRYPTO", "payments networks, banks, exchanges and remittance"),
        ("GENAI", "software seats, IT services, professional information, search and education content"), ("GLP1", "snacks, beverages and sleep-apnea, diabetes and heart devices")) if k in [x for _, x in live])
    why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for {field} on this date ({scopes}), so the "
           "watch list is empty")
    kind = h["kind"]
    cat4 = f"(4) Orders and markets, in the {latest['quarter']} release's words — {latest['orders_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                          "released on AS_OF, not before the open")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day after the {same_day[-1]['quarter']} print, released after the close)")

    company = names[-1]["company"] if names else h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides] + [public[i - 1]["source"]]
           + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]]
           + ([latest["shares_from"]["source"]] if latest.get("shares_from") else []) + [x["source"] for x in dists] + [x["source"] for x in names]
           + (kv["sources"] if kv else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}, on the share basis after the 2-for-1 splits of 1999 and 2005"
                                + ("; the days before 2020-04-03 as traded, with Carrier and Otis" if dists else "")})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "carrier_pct", "pw_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q",
                   "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = (f"Activity: {latest['sales_note']}; {latest['seg_note']}; {latest['margin_note']}; {latest['orders_note']}; {latest['cash_note']}; "
                f"EPS {latest['eps_note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} segment margin {latest['segm']:.2f}% ({latest['segm_bp']:+.0f}bp YoY), "
                   f"Pratt & Whitney revenues {latest['pw_pct']:+.1f}%")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    shares_q = latest["quarter"] if not latest.get("shares_from") else f'{latest["shares_from"]["quarter"]}: the {latest["quarter"]} release prints no count'
    engine = segment_engine(engine, latest.get("carrier_name", "Carrier"), max(eps_hist), (latest["fy"], latest["q"]) >= (2018, 4), "carrier_gone" in latest,
                            {"RTX Corporation": "RTX"}.get(company, "Raytheon Technologies") if names else "United Technologies")
    basis_facts = ""
    if dists:
        (ye, ke), (yr0, kr) = ratio["eps_normalized"], ratio["revenue_usd_b"]
        h["normalization"] += "" if min(eps_hist) >= ye else (f"; FY{ye % 100:02d} is the first year on this basis in the history, so earlier years are the {kv['doc']}'s with Carrier and Otis times {ke:.4f}, "
                               f"the two bases' ratio in FY{ye % 100:02d}: each year's change is one inside a single basis"
                               + "".join(f" (FY{y % 100:02d} among them, which passes the one-off test on the accounts with them)" for y in sorted(excluded) if y in eps_hist))
        h["revenue_note"] += "" if min(rev) >= yr0 else f"; years before FY{yr0 % 100:02d} are the {kv['doc']}'s with Carrier and Otis times {kr:.4f}"
        by = {"with Carrier and Otis": k_eps, "without them": {y: own[y] for y in sorted(own) if y != cur_fy}}
        basis_facts = (f"EPS_BY_BASIS  = {by!r}   # as published; the P/E window reads the first for days before {since} (FY{max(k_eps) % 100:02d}'s for 2020, which has no "
                       "full year with them) and the second, with the current year's EPS, from then\n")
        a_ = 'print(f"  52-week range:        {CUR}'
        assert engine.count(a_) == 1
        if len(on_b) < len(yr):
            engine = engine.replace(a_, 'print(f"  Range since 2020-04-03: {CUR}')
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_rtx.py from retro/facts/RTX.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); {"aerospace and defense" if names else "building systems and"} "
               "{"" if names else "aerospace "}signals with the company's own rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
{basis_facts}REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h.get("revenue_note", "revenues, USD bn")}
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided segment margin step" if margin_guided else h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_SALES      = {R(prev)}   # the previous print's revenue growth
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}   # diluted shares, bn ({shares_q})
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, segment margin {h['prev_fy_op_margin']:.2f}%; {franchise_q}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/RTX)")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md, the weekly dates refused, and stop")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    if a.gate_md:
        px = load_series(SYMBOL)
        bad = {d: g for d in weekly_dates("2020-01-01", "2021-12-31", sorted(px), facts["prints"]) if (g := gate(d, facts))}
        with open(os.path.join(OUT, "GATE.md"), "w", encoding="utf-8") as fh:
            fh.write("# RTX: the dates not built\n\nGenerated by `retro/build_rtx.py --gate-md` (retro/README.md, \"RTX 2018-2021\"). Method r2 needs a full fiscal "
                     f"year of EPS on the share's own basis. {len(bad)} dates are refused. The first filing with one is the 8-K accepted on 2020-10-27 after the close "
                     "(accession 0000101829-20-000072); an earlier filing that prints 2019's EPS from continuing operations without Carrier and Otis would reopen them.\n\n"
                     + "".join(f"- {d}: {w}.\n" for d, w in bad.items()))
        print(len(bad), "dates refused")
        return
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        if gate(d, facts):
            print(f"{d}  not built: {gate(d, facts)}")
            continue
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<40}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
