#!/usr/bin/env python3
"""
Build MO (Altria Group, Inc.) retrospective models from the dated fact sheet (retro/facts/MO.json).

    python3 retro/build_mo.py --weekly 2008-01-01 2009-12-31        # 105 dates, 2008-01-04 .. 2009-12-31
    python3 retro/build_mo.py --weekly 2010-01-04 2013-12-31        # 209 dates, 2010-01-08 .. 2013-12-31
    python3 retro/build_mo.py --weekly 2014-01-06 2017-12-31        # 208 dates, 2014-01-10 .. 2017-12-29
    python3 retro/build_mo.py --weekly 2018-01-01 2021-12-31        # 209 dates, 2018-01-05 .. 2021-12-31
    python3 retro/build_mo.py --weekly 2022-01-03 2026-12-18        # 259 dates, 2022-01-07 .. 2026-12-18
    python3 retro/build_mo.py 2008-04-04                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MO/<AS_OF> --no-index

The PM engine with Altria's own signals (retro/templates/mo_engine.py.tmpl), the same frozen rules (method r2) and weekly dates. For
each as-of date the builder selects only what was public on it, computes every market statistic from prices truncated at AS_OF, and
writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine.

Like with like across the two spin-offs (retro/README.md, "MO"). Altria distributed Kraft Foods (2007-03-30) and Philip Morris
International (2008-03-28). Yahoo books both as cash dividends, not splits, so every close is the price as traded and the drop stays in
the series, while each later filing restates earlier years without the business that left. So every annual figure carries its basis
(with_kraft, with_pmi, altria), and
  1. the P/E window pairs each day's close with the EPS of the same businesses: the latest filing public on AS_OF that reports the
     day's fiscal year on the basis the share traded on. Where no year exists on that basis (January to March of 2007 and of 2008) the
     last full year on it stands (method r2's rollover rule);
  2. current-FY EPS is the latest fiscal-year guide on the basis the share trades on; a guide for Altria without PMI is not set against
     a price with it: from the Q4 2007 release to the distribution FY2007's EPS stands (the rollover rule);
  3. the growth rules read each year's change inside one basis: EPS_NORM and REVENUE_HIST are the newest basis's years, the years before
     them scaled by the ratio of the two bases in the first year both report, so no change measures a spin-off as a fall in earnings;
  4. the return of a distribution's first day without the business is left out of volatility and beta, and the 52-week range starts at the
     last distribution (display only).
EPS is GAAP diluted EPS from continuing operations; the year's guide is the reported range where a filing gives one, else the company's
adjusted range, the only number guided (the PM rule). BASE is the latest quarter's net revenue growth without excise taxes and currency
(no filing guides revenue or a margin in numbers) plus the net buyback; a charge booked in net revenues that the release's own segment
reconciliation takes out (the leveraged lease charge of the quarter to June 2011) is left out of that growth, never out of the figures as
published. From the Q1 2012 print the two segment signals read the smokeable products segment (cigarettes and cigars, both years recast).
From 2015 the filings guide adjusted EPS only, so that range is current-FY EPS. A year whose one-off test (retro/README.md, "Retro method
r2") is 'distorted' leaves the EPS history and its own days leave the P/E window; its revenues, shares and margins stay. A withdrawn guide
voids every earlier guide for its year (the LOW 2020 rule), and the last full year in the history stands until a new range is given.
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "MO.json")
ENGINE = os.path.join(HERE, "templates", "mo_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MO")
SYMBOL = "MO"
LAST_BUILT = "2026-12-24"   # no filing after 2026-12-18 to this date (MO 2026, gap fill): later dates need their filings checked first
YAHOO_FACTORS = {"1997-04-11": 3.0}                             # the 3-for-1 split of 1997, before every P/E window
BASES = ("with_kraft", "with_pmi", "altria")                    # in the order the shares traded on them
BASIS_TEXT = {"with_kraft": "with Kraft Foods and Philip Morris International", "with_pmi": "with Philip Morris International, without Kraft Foods",
              "altria": "without Kraft Foods and Philip Morris International"}
SIGNAL_KEYS = ("volume", "cig_revenue", "oci", "revenue", "op_margin")
ENGINE_THRESHOLDS = {"volume": (-15, -9, -2, 2), "cig_revenue": (-27, -12, 3, 7), "oci": (-111, -55, 1, 227), "revenue": (-20, -9, 3, 13),
                     "op_margin": (-790, -350, 100, 530)}
DERIVED = ("sales_b", "sales_pct", "sales_xc_pct", "vol_pct", "cig_pct", "oci_pct", "op_margin", "op_margin_bp")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "basis", "raw", "next_print", "scope_note", "xc_note",
              "fy_actual", "segment", "revised", *DERIVED}
TENK_YEAR = {"MO6": "FY2006", "MO13": "FY2007", "MO23": "FY2008", "MO31": "FY2009", "MO37": "FY2010", "MO45": "FY2011", "MO55": "FY2012",
             "MO67": "FY2013", "MO73": "FY2014", "MO81": "FY2015", "MO87": "FY2016", "MO92": "FY2017", "MO100": "FY2018", "MO108": "FY2019", "MO114": "FY2020",
             "MO121": "FY2021", "MO129": "FY2022", "MO139": "FY2023", "MO146": "FY2024", "MO151": "FY2025"}
INTERNATIONAL = ("European Union", "Eastern Europe, Middle East and Africa", "Asia", "Latin America")
# options of sens_mo.py, never changed in a build
OPT = {"history": "like", "guide": "reported", "growth": "linked", "dividend": "announced", "window": 10, "q1_print": "published", "excluded": "out"}


def rule_t(rt):
    out = {}
    for k in SIGNAL_KEYS:
        unit, v = rt[k]["unit"], sorted(rt[k]["values"].values())
        n = len(v)
        assert n >= 2 and not rt[k]["lower_is_better"], k
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(v[0] + (v[0] - med)), r(v[0]), r(med), r(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derived(r):
    """A print's signal values re-derived from its raw published figures."""
    pct = lambda a, c: round((c / a - 1) * 100, 1)
    nx, n0 = r["nr_m"] - r["ex_m"], r["nr_prior_m"] - r["ex_prior_m"]
    cx, c0 = r["cig_nr_m"] - r["cig_ex_m"], r["cig_nr_prior_m"] - r["cig_ex_prior_m"]
    return {"sales_b": round(nx / 1000, 4), "sales_pct": pct(n0, nx),
            "sales_xc_pct": pct(n0 - r.get("one_off_prior_m", 0), nx - r["fx_m"] - r.get("one_off_m", 0)), "vol_pct": r["vol_stated_pct"],
            "cig_pct": pct(c0, cx), "oci_pct": pct(r["cig_oci_prior_m"], r["cig_oci_m"]), "op_margin": round(r["oi_m"] / nx * 100, 2),
            "op_margin_bp": round((r["oi_m"] / nx - r["oi_prior_m"] / n0) * 10000, 1)}


def check_print(p):
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet")
    for k, v in derived(p["raw"]).items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def quarters(q):
    """'Q3 2014' as a count of quarters."""
    return int(q[-4:]) * 4 + int(q[1])


def rate(x):
    """A dividend rate as declared: two decimals, three where it has them ($0.565)."""
    return f"{x:.2f}" if round(x, 2) == x else f"{x:.3f}"


def basis_on(day, dists):
    """The basis the share traded on that day, by the distributions already effective."""
    b = BASES[0]
    for x in dists:
        if day >= x["effective"]:
            b = x["basis_after"]
    return b


def tables(as_of, facts):
    """{basis: {year: figure}} of EPS and revenues and {year: shares}, each year from the latest filing public on AS_OF, Q4 releases included."""
    recs = [(v["published"], v["basis"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["source"], v["fy_label"])
            for v in facts["history_vintages"] if v["published"] <= as_of]
    q4 = []
    for p in facts["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] <= as_of:
            q4.append((p, a))
            y = str(a["fy"])
            f = lambda k: {y: a[k], **{ry: rv[k] for ry, rv in a["restates"].items()}}
            recs.append((p["published"], a["basis"], f("eps_normalized"), f("revenue_usd_b"), f("diluted_shares_m"), p["source"], a["fy_label"]))
            o = a.get("other_basis")
            if o:
                recs.append((p["published"], o["basis"], o["eps_normalized"], o["revenue_usd_b"], {}, p["source"], a["fy_label"]))
    recs.sort(key=lambda r: r[0])
    eps, rev, sh, src = {b: {} for b in BASES}, {b: {} for b in BASES}, {}, {}
    for _, b, e, r, s, sid, _ in recs:
        for y in e:
            eps[b][int(y)], src[(b, int(y))] = e[y], sid
        rev[b].update({int(y): v for y, v in r.items()})
        sh.update({int(y): v for y, v in s.items()})
    return eps, rev, sh, src, q4


def linked(tab, upto):
    """One like-for-like history: the newest basis's years, earlier years scaled by the two bases' ratio in the first common year."""
    order = [b for b in BASES[:BASES.index(upto) + 1] if tab[b]][::-1]
    out = dict(tab[order[0]])
    for b in order[1:]:
        y0 = min(out)
        assert y0 in tab[b], (b, y0, "the two bases share no year")
        k = out[y0] / tab[b][y0]
        out.update({y: v * k for y, v in tab[b].items() if y < y0})
    return out


def engine_text(engine, latest, h):
    """The frozen engine with the words of the segment and of the one-off the latest print reports; no rule, number or threshold changes."""
    def sub(e, pairs):
        for a, b, n in pairs:
            assert e.count(a) == n, (a, "the engine's wording changed")
            e = e.replace(a, b)
        return e
    if latest.get("segment"):
        engine = sub(engine, [
            ("PM USA revenues excl. excise", "Smokeable revenues excl. excise", 2), ("PM USA operating income", "Smokeable operating income", 1),
            ("pricing (PM USA revenues without excise taxes", "pricing (smokeable products revenues without excise taxes", 1),
            ("its revenues without excise taxes and its operating companies income, then",
             "the revenues without excise taxes and the operating\n# companies income of its segment, smokeable products (cigarettes and cigars, combined from the Q1 2012 print), then", 1),
            ("domestic cigarette shipment volume (as stated), its net revenues without excise taxes, its operating\n# companies income (charges in)",
             "domestic cigarette shipment volume (as stated), the smokeable products segment's net revenues without excise taxes\n"
             "# and its operating companies income (charges in; both quarters recast by the release)", 1)])
        if latest["fy"] >= 2013 and latest["published"] >= "2014":     # from the Q4 2013 print neither quarter is recast
            engine = sub(engine, [("(charges in; both quarters recast by the release)", "(charges in)", 1)])
    r = latest["raw"]
    if r.get("one_off_m") or r.get("one_off_prior_m"):
        item = "the leveraged lease charge" if latest["fy"] <= 2013 else "acquisition-related items"
        engine = sub(engine, [("% excl. currency); PM USA volume", f"% excl. currency and {item}); PM USA volume", 1),
                              ("% without excise taxes and currency in", f"% without excise taxes, currency and {item} in", 1)])
    if any(n == "Financial services" and g is None for n, _, g in h["groups"]):
        engine = sub(engine, [('f"new in {GROUPS_BASIS.split()[0]} (no prior year)"', '"no growth rate: FY11 net revenues were negative after the leveraged lease charge"', 1)])
    neg = [n for n, v, g in h["groups"] if g is None and v < 0 and n != "Financial services"]
    if h["published"] >= "2022" and any(g is None for _, _, g in h["groups"]):        # negative in this year or in the year before it
        engine = sub(engine, [('f"new in {GROUPS_BASIS.split()[0]} (no prior year)"', 'f"no growth rate: net revenues were negative in {GROUPS_BASIS.split()[0]} or the year before"', 1)])
    elif neg:                                      # a line whose net revenues are negative has no growth rate; it is not a new one
        engine = sub(engine, [('f"new in {GROUPS_BASIS.split()[0]} (no prior year)"', 'f"no growth rate: {GROUPS_BASIS.split()[0]} net revenues were negative"', 1)])
    return engine


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    if as_of > LAST_BUILT:
        sys.exit(f"{as_of}: the fact sheet was read to {LAST_BUILT}; extend it before building later dates")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    day_ = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    ev = chart["events"]
    factors = {day_(v["date"]): v["numerator"] / v["denominator"] for v in ev.get("splits", {}).values()}
    assert {d: x for d, x in factors.items() if d <= as_of} == YAHOO_FACTORS, (as_of, "a Yahoo factor with no encoding")
    assert not [d for d in factors if d > as_of], (as_of, "a later factor: Yahoo's closes need it undone first")
    cash = {day_(v["date"]): v["amount"] for v in ev["dividends"].values()}
    dists = [x for x in facts["distributions"] if x["effective"] <= as_of]
    for x in dists:
        assert x["published"] <= as_of and abs(cash[x["effective"]] - x["yahoo_cash"]) < 0.001, (x["name"], "Yahoo's cash record")
    known = {x["effective"] for x in dists}
    assert not [d for d, a in cash.items() if "1998-01-01" <= d <= as_of and a > 5 and d not in known], (as_of, "a distribution with no encoding")
    px = raw                                       # no split inside a window: Yahoo's close is the price as traded on every day
    for key in ("events", "company_names", "splits"):
        assert not [e for e in facts[key] if e["published"] <= as_of], (as_of, key, "needs its encoding first")
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    now_b = basis_on(as_of, dists)                 # the basis the share trades on
    h = [v for v in facts["history_vintages"] if v["published"] <= as_of and v["kind"] == "vintage"][-1]
    excluded = {t["fy"]: t for t in facts["one_off_tests"] if t["distorted"] and t["published"] <= as_of}

    eps_t, rev_t, shares, src_t, q4 = tables(as_of, facts)
    last_fy = max(y for b in BASES[:BASES.index(now_b) + 1] for y in eps_t[b])
    cur_fy = last_fy + 1
    ten = lambda d: {y: v for y, v in d.items() if y > last_fy - 10}        # the ten fiscal years to the latest one
    excluded = {} if OPT["excluded"] == "kept" else ten(excluded)
    eps_x = {y: eps_t[now_b][y] for y in excluded}
    eps_t = {b: {y: e for y, e in v.items() if y not in excluded} for b, v in eps_t.items()}
    eps_all = eps_t                                # the window's first days can need a year older than the ten (the rollover rule)
    eps_t, rev_t, shares = {b: ten(v) for b, v in eps_t.items()}, {b: ten(v) for b, v in rev_t.items()}, ten(shares)
    if OPT["growth"] == "seam":                    # sensitivity: each year from the latest filing that reports it, bases mixed
        flat = lambda t: {y: v for b in BASES[:BASES.index(now_b) + 1] for y, v in t[b].items()}
        eps_hist, rev = dict(sorted(flat(eps_t).items())), dict(sorted(flat(rev_t).items()))
    else:
        eps_hist, rev = dict(sorted(linked(eps_t, now_b).items())), dict(sorted(linked(rev_t, now_b).items()))
    full = max(eps_hist)                           # the last full year in the history (an excluded year is not in it)
    assert full == max(y for y in range(last_fy - 9, last_fy + 1) if y not in excluded) and eps_hist[full] == eps_t[now_b][full], (as_of, "no full year on the basis the share trades on")
    a4 = next((a for p, a in reversed(q4) if a["fy"] == last_fy and p["published"] > h["published"]), None)   # until the next 10-K
    q4_src = next((p for p, a in reversed(q4) if a is a4), None)

    prints = [p for p in public if p["fy"] + (1 if p["q"] == 4 else 0) >= cur_fy]
    latest = prints[-1]
    i = public.index(latest)
    prev = (public[i - 1]["vol_pct"], public[i - 1]["quarter"])
    fy_e, fy_e_s, fy_h, fy_now, fy_l = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}", f"FY{last_fy % 100:02d}"

    # ── current-FY EPS: the latest guide for the year on the basis the share trades on, else the last full year (the rollover rule) ──
    rng = lambda g: f"${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}"
    year = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    guides = [g for g in year if g["basis"] == now_b]
    off_ = guides[-1] if guides and guides[-1].get("withdrawn") else None      # a withdrawal voids every earlier guide for the year (the LOW 2020 rule)
    if OPT["guide"] == "withdrawal_ignored":       # sensitivity: the last range stands
        off_, guides = None, [g for g in guides if not g.get("withdrawn")]
    if OPT["guide"] == "adjusted_unused":
        guides = [g for g in guides if g["measure"] == "reported"]
    g = guides[-1] if guides and not off_ else None
    if g:
        eps_now = round(sum(g["eps_guide"]) / 2, 4)
        kind = "GAAP" if g["measure"] == "reported" else "adjusted"
        eps_label = f"{fy_e} {kind} diluted EPS from continuing operations, guide midpoint ({g['doc']}, {rng(g)})"
        guide_text = (f"{fy_now} guide ({g['doc']}): '{g['eps_quote']}'" + (f" ({g['note']})" if g.get("note") else "")
                      + "; no revenue or margin guide in numbers")
        cat3 = f"(3) The {fy_now} guide — {kind} diluted EPS {rng(g)} ({g['doc']})"
    elif off_:
        eps_now = eps_hist[full]
        eps_label = f"{fy_e}: the guide was withdrawn ({off_['doc']}), so FY{full % 100:02d}'s ${money(eps_now)}, the last full year in the history, stands (the rollover rule)"
        guide_text = f"{fy_now} guide withdrawn ({off_['doc']}): '{off_['eps_quote']}'; no EPS, revenue or margin guide in numbers"
        cat3 = f"(3) A new {fy_now} guide — the {off_['doc']} withdrew the last one"
    else:
        eps_now = eps_hist[full]
        o = year[-1] if year else None
        eps_label = (f"{fy_e}: no guide for the company the share holds" + (f" (the {o['doc']} guides Altria without Philip Morris International)" if o else "")
                     + f", so FY{full % 100:02d}'s ${money(eps_now)} stands (the rollover rule)")
        guide_text = (f"{fy_now} guide: " + (f"'{o['eps_quote']}' ({o['doc']}), for Altria without Philip Morris International, whose shares are still "
                      "in the price: shown, not used" if o else "none in numbers"))
        cat3 = f"(3) The announced spin-off of Philip Morris International: the {fy_now} guide is for the company without it"

    # ── forward growth: the latest quarter's net revenue growth without excise taxes and currency (r2's local-currency fallback) ──
    xc, ql = latest["sales_xc_pct"], latest["quarter"]
    if OPT["q1_print"] == "without_pmi" and now_b == "altria" and latest["basis"] == "with_pmi":
        xc = 1.8                                   # sensitivity: U.S. tobacco and financial services in the Q4 2007 release's Schedule 2
    fwd_label = f"{ql} net revenue growth excluding excise taxes and currency ({latest['xc_note']}; {latest['scope_note']})"
    fwd_comment = "no revenue guide in numbers: the latest quarter's net revenue growth excluding excise taxes and currency"

    # ── dividend: the latest rate public on AS_OF for the share as it trades ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of and d["basis"] == now_b]
    if OPT["dividend"] == "declared":
        dv = [d for d in dv if d["kind"] == "declared"]
    div = dv[-1] if dv else {"quarterly": 0.0, "quote": "none", "source": h["source"], "published": h["published"], "kind": "none declared"}
    annual = round(div["quarterly"] * 4, 2)

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    since = max([x["effective"] for x in dists], default="")
    on_b = [d for d in yr if d >= since]           # the 52-week range and low: days on the share's own basis only
    range_label = "52-week" if len(on_b) == len(yr) else f"Since {since}"
    low52, high52 = min(px[d][1] for d in on_b), max(px[d][0] for d in on_b)
    common = [d for d in yr if d in spx]
    steps = [k for k in range(1, len(common)) if common[k] not in known]      # a distribution's first day compares two different shares
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in steps]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in steps]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))

    def eps_of(d):
        """(basis, fiscal year, EPS) of the same businesses the share held on day d."""
        b, y = basis_on(d, dists), min(int(d[:4]), cur_fy)
        if OPT["history"] == "latest" and y <= last_fy:        # sensitivity: each year from the latest filing that reports it
            b = [x for x in BASES[:BASES.index(now_b) + 1] if y in eps_t[x]][-1]
        if y == cur_fy and b == now_b:
            return b, y, eps_now
        if y not in eps_t[b]:                      # no year on this basis: the last full year on it (the rollover rule)
            y = max(k for k in eps_all[b] if k < y)
        return b, y, eps_all[b][y]

    window = [d for d in days if d > minus_years(as_of, OPT["window"])]
    if OPT["history"] == "since_spin":             # sensitivity: only the days on the basis the share trades on
        window = [d for d in window if d >= since]
    if OPT["history"] == "matched_years":          # sensitivity: the January to March days with no year of their own basis left out
        window = [d for d in window if eps_of(d)[1] == min(int(d[:4]), cur_fy) or d >= since]
    gone = sorted({int(d[:4]) for d in window} & set(excluded))        # an excluded year's own days leave the window
    window = [d for d in window if int(d[:4]) not in excluded]
    used = {d: eps_of(d) for d in window}
    pe = {d: px[d][2] / used[d][2] for d in window}
    if OPT["history"] == "adjusted_price":         # sensitivity: the spun-off value taken out of the earlier prices, latest basis's EPS
        adj, k_ = {}, 1.0
        for j in range(len(days) - 1, -1, -1):
            adj[days[j]] = px[days[j]][2] * k_
            if days[j] in known:
                k_ *= 1 - cash[days[j]] / px[days[j - 1]][2]
        lk = {**eps_hist, cur_fy: eps_now}
        pe = {d: adj[d] / lk[min(int(d[:4]), cur_fy)] for d in window}
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day"
    window_label += "".join(f" ex-FY{y % 100:02d}" for y in gone)
    srt = sorted(pe.values())
    qtl = lambda p: round(srt[int(p * (len(srt) - 1))], 1)
    pctl = {"p5": qtl(.05), "p10": qtl(.10), "p25": qtl(.25), "median": qtl(.5), "p75": qtl(.75), "p90": qtl(.9), "max": round(srt[-1], 1)}
    pe_now_pctl = round(sum(v <= close / eps_now for v in srt) / len(srt) * 100)
    yearly = []
    for y in sorted({d[:4] for d in window}):
        dd = min((d for d in window if d.startswith(y)), key=lambda d: pe[d])
        yearly.append((y, round(pe[dd], 1), dd))
    ref = min(on_b, key=lambda d: px[d][2])
    by_basis = {b: dict(v) for b, v in eps_t.items() if BASES.index(b) <= BASES.index(now_b)}
    for b_, y_, e_ in used.values():               # a year older than the ten that the window's first days read
        if y_ <= last_fy:
            by_basis.setdefault(b_, {})[y_] = e_
    by_basis = {b: dict(sorted(v.items())) for b, v in by_basis.items() if v}

    # ── durability and themes, from the vintage's own words ──
    k_ = h["words_source"]
    ten_k = TENK_YEAR[k_]
    why = (f"{ten_k} 10-K ({k_}): '{h['business_quote']}' '{h['competition_quote']}' Risk factors: '{h['litigation_quote']}' '{h['regulation_quote']}' "
           f"The kind is DURABLE: the {ten_k} 10-K does not call the business cyclical")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    reads = {t["theme"]: t for t in facts.get("theme_reads", []) if t["source"] == h["source"] and t["published"] <= as_of}
    assert live[0][1] == "OFFSHORE" and all(k in reads and not reads[k]["applies"] for _, k, _ in live[1:]), (as_of, "a live theme needs its reading for Altria first", live)
    none = ("no theme in the registry covers smoking restrictions, excise taxes, tobacco litigation or the regulation the risk factors name, so the "
            "watch list is empty")
    if len(live) == 1:
        why += f"; the live disruption theme, OFFSHORE, is scoped to '{live[0][2]}', and {none}"
    else:
        why += ("; the live disruption themes are scoped to " + " and ".join(f"'{t}' ({k})" for _, k, t in live) + "; "
                + "; ".join(reads[k]["words"] for _, k, _ in live[1:]) + f"; {none}")
    if now_b == "altria":
        key_tail = ("Excise taxes, litigation and regulation are the\n  company's own named risks; the bear needs volume and pricing to fail together.")
    else:
        key_tail = ("Philip Morris International is still in the share\n  and its currency moves EPS; litigation is the company's own named risk.")
    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' results')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        p = same_day[-1]
        assert p["release"] < as_of or "after the close" not in p["release_time"], (as_of, p["quarter"], "not public before the close")
        tag = f"(day of the {p['quarter']} print, public before the close)"

    deal, deal_ids = "", []
    for x in [d for d in facts["deals"] if d["published"] <= as_of and latest["fy"] <= 2009][-1:]:     # from the Q1 2010 print both years hold UST
        deal = f"; {x['deal']}: '{x['quote']}' ({x['source']}, {x['published']}; " + (
            "pending: text only)" if x["kind"] == "agreed" else "completed: in the figures from the Q1 2009 print)" if as_of >= "2009-04-22" else
            "completed: not yet in a print)")
        deal_ids.append(x["source"])
    chain = {}
    for x in facts["deals"]:                       # from 2014: each deal's latest filing, until both quarters of a print hold it
        if "2014" <= x["published"] <= as_of:
            chain[x["deal"]] = x
    for x in chain.values():
        in_ = x.get("closed_in")
        if in_ and quarters(ql) >= quarters(in_) + 4 or x.get("ends_with") and quarters(ql) >= quarters(x["ends_with"]):
            continue
        where = "" if not in_ else ", in the figures from the " + in_ + " print" if quarters(ql) >= quarters(in_) else ", not yet in a print"
        deal += f"; {x['deal']}: '{x['quote']}' ({x['source']}, {x['published']}; {x['words']}{where})"
        deal_ids.append(x["source"])
    for x in [d for d in facts.get("buyback_programs", []) if d["published"] <= as_of][-1:]:
        deal += f"; share repurchases: {x['words']}, '{x['quote']}' ({x['source']}, {x['published']})"
        deal_ids.append(x["source"])
    rv = latest.get("revised")
    rv = rv if rv and rv["published"] <= as_of else None
    if rv:
        deal_ids.append(rv["source"])
    spun = [x for x in dists]
    dist_text = "; ".join(f"{x['name']} distributed {x['last_day_with']}: '{x['quote']}' ({x['source']})" for x in spun)
    ids = sorted({src_t[(b, y)] for b in by_basis for y in by_basis[b]}, key=lambda s: int(s[2:]))
    ids += [h["source"], h["words_source"]] + [p["source"] for p in prints] + [public[i - 1]["source"]] + [x["source"] for x in spun]
    ids += ([g["source"]] if g else [year[-1]["source"]] if year else []) + [div["source"]] + deal_ids + [t["source"] for t in excluded.values()]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, Altria Group, Inc. common stock (NYSE: MO) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/MO/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, price range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", *DERIVED)}
    r_ = latest["raw"]
    LATEST["eps_q"], LATEST["eps_q_prior"] = rv["eps_q"] if rv else r_["eps_q"], r_["eps_q_prior"]
    groups, gb = [tuple(x) for x in h["groups"]], h["groups_basis"]
    if now_b == "altria" and h["basis"] == "with_pmi":         # the shares no longer hold the international segments
        groups = [x for x in groups if x[0] not in INTERNATIONAL]
        gb += ", without the international segments distributed on 2008-03-28"
    n4 = a4 or {}
    margin, tax = n4.get("pretax_margin", h["check_pretax_margin"]), n4.get("tax_rate", h["tax_rate"])
    opm, sg = n4.get("op_margin", h["prev_fy_op_margin"]), n4.get("sales_growth", h["prev_fy_sales_growth"])
    note_b = n4.get("basis", h["basis"])
    fig_note = f"{fy_l}, {BASIS_TEXT[note_b]}"
    m_note = n4.get("margin_note") if a4 else h.get("margin_note")
    pt_note = fig_note + (f"; {m_note} (display only)" if m_note else "")
    ext = f"; FY{q4_src['fy'] % 100:02d} from the {q4_src['quarter']} release ({q4_src['source']}, {q4_src['published']})" if a4 else ""
    norm = ("GAAP diluted EPS from continuing operations, like for like: " + "; ".join(
            f"{'FY%02d' % (min(v) % 100)}-{'FY%02d' % (max(v) % 100)} {BASIS_TEXT[b]}" for b, v in list(by_basis.items())[::-1])
            + ("; years before the newest basis scaled by the two bases' ratio in their first common year, so each year's change is a published one"
               if min(eps_hist) < min(by_basis[now_b]) else "; every year of this history is a published figure of the newest basis") + ext)
    x_line = "".join(f"EPS_EXCLUDED{'' if y == min(excluded) else '_' + str(y)}  = {{{y}: {eps_x[y]}}}   # FY{y % 100:02d} is not in the history and its own days are not in the P/E window (a year distorted by one-off "
                     f"{'benefits' if t['benefit'] else 'charges'}, method r2): {t['words']} ({t['source']}, {t['published']}); its revenues, shares and margins stay\n" for y, t in sorted(excluded.items()))
    activity = (f"Activity: PM USA cigarette volume {r_['vol_b']:.1f} vs {r_['vol_prior_b']:.1f} billion units; net revenues ${r_['nr_m']:,.0f}M less excise taxes "
                f"${r_['ex_m']:,.0f}M; EPS GAAP, continuing operations"
                + (f", as revised (the company '{rv['quote']}', {rv['source']}, {rv['published']})" if rv else "") + f"; {latest['scope_note']}")
    cat2 = ("(2) Currency — revenues " + f"{latest['sales_pct']:+.1f}% as reported against {xc:+.1f}% excluding currency in {ql}: Philip Morris International's sales are abroad"
            if latest["basis"] == "with_pmi" else "(2) Excise taxes — federal and state increases move volume and trade inventories from quarter to quarter")
    rev_last = rev[last_fy]
    R = repr
    sh_txt = "the diluted weighted shares each filing reports; no spin-off changes them"
    head = f'''#!/usr/bin/env python3
"""
MO Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{facts["company"]} (NYSE: MO)  ·  {"Tobacco in the United States: cigarettes" + (", smokeless tobacco" if as_of >= "2009-01-06" else "") + " and cigars" if now_b == "altria" else "Tobacco in the United States and, through Philip Morris International, abroad"}
Generated by retro/build_mo.py from retro/facts/MO.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "MO"
LISTED_SYMBOL = "MO"
COMPANY     = {R(facts["company"])}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); tobacco signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, NYSE close {as_of}; one share {BASIS_TEXT[now_b]}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # P/E over the window below, each day's close on the EPS of the businesses the share then held
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_SPAN_LABEL  = "52-week"
RANGE_LABEL     = {R(range_label)}   # the price range starts at the last spin-off when it falls inside the year
VOL_RETURNS     = {len(ra)}   # daily returns over that span{", the first day after a spin-off left out" if len(steps) < len(common) - 1 else ""}
VOL_ANNUAL_PCT  = {vol:.3f}   # realized, daily log returns
VOL_BETA        = {beta:.2f}    # beta vs S&P 500 over the same days
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of that range, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({h["doc"]}, {h["source"]}, {h["published"]}) ──
# {dist_text}
EPS_BY_BASIS  = {R(by_basis)}   # as published: GAAP diluted EPS from continuing operations by the businesses in it; the P/E window reads these
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm}
{x_line}REVENUE_HIST  = {R({y: round(v, 4) for y, v in rev.items()})}   # net revenues less excise taxes, USD bn, like for like in the same way
SHARES_HIST   = {R({y: round(v, 1) for y, v in sorted(shares.items())})}   # {sh_txt}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(fy_l)}
PREV_FY_MARGIN = {opm}   # GAAP operating margin on net revenues less excise taxes, {fig_note}
CHECK_PRETAX_MARGIN = {margin}   # pre-tax margin on net revenues less excise taxes, {pt_note}
TAX_RATE      = {tax}   # provision for income taxes on pre-tax earnings, {pt_note}
CONS_DIVIDEND = {annual:.2f}   # ${rate(div['quarterly'])} a quarter ({div['kind']}): '{div['quote']}' ({div['source']}, {div['published']})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"
KIND_TEXT     = "A tobacco company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R((xc, xc))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(latest["next_print"].split(" results")[0])}, {R(ql[:2] + " growth (excl. excise, FX)")}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide in numbers: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {opm}
FY_REVENUE_B    = {rev_last * (1 + xc / 100):.4f}
FY_REVENUE_LABEL = {R(f"no {fy_now} revenue guide in numbers: the {ql} growth excluding excise taxes and currency on {fy_l} (display)")}
SHARES_DIL_B    = {round(r_["dil_sh_m"] / 1000, 5)!r}   # diluted shares, bn ({ql})
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(gb)}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {fy_l} net revenues excl. excise {sg:+.1f}% ({BASIS_TEXT[note_b]}); {ql.split()[0]} PM USA volume {latest['vol_pct']:+.1f}%, {'smokeable products' if latest.get('segment') else 'its'} revenues excl. excise {latest['cig_pct']:+.1f}%")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B ({BASIS_TEXT[h['basis']]}), dividend ${annual:.2f} a year; net share change in BASE{deal}")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a dividend of ${annual:.2f} a year (${rate(div['quarterly'])} a quarter)")}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live disruption theme covers a tobacco company"
THEME_SUMMARY        = "no theme in the registry is live for a tobacco company on this date"
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_2      = {R(cat2)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(f"(4) Tobacco litigation — the {ten_k} 10-K: '{h['litigation_quote']}'")}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + "\n" + engine_text(engine, latest, h))
    return tag, ql, now_b


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates) + (weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"]) if a.weekly else [])
    for d in sorted(set(dates)):
        tag, q, b = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<52}  latest print {q:<8}  share {b}")
    print(f"{len(set(dates))} dates built")


if __name__ == "__main__":
    main()
