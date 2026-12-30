#!/usr/bin/env python3
"""
NOW (ServiceNow, Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it (retro/README.md, "NOW").

    python3 retro/build_now.py --weekly 2008-01-01 2026-12-18     # 234 refused, 756 built (2012-06-29 .. 2026-12-18)
    python3 retro/build_now.py --gate-md                          # staging/retrospective/NOW/GATE.md
    python3 retro/build_now.py --check START END --json           # the dates that pass the gate, as JSON (firewall.py)
    python3 retro/build_now.py --asu-one-off --check START END    # the other reading of fiscal 2011: no date before the FY2020 release
    python3 retro/build_now.py 2013-02-01                         # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/NOW/<AS_OF>

The gate (method r2, the listing and loss rules): (1) a close of the stock as traded, from its first trading day, 2012-06-29; (2) a full
twelve-month year of positive EPS that the company's own filings public on the date print. The year to June 30, 2011 is that year: $0.08
diluted. The six months to December 31, 2011 are a transition period, not a year. ASU_ONE_OFF reads the revenue that the accounting
standard adopted on 2010-07-01 added to fiscal 2011 as a one-off benefit; the mirror test then excludes the year, and no date can be built
until the Q4 2020 release prints the next usable year.

The model:
  - EPS: GAAP diluted. 2012-2018 are losses and 2019 fails the mirror test (a one-off tax benefit), each excluded as the latest year and
    then a gap; no filing guides a fiscal year's EPS, so fiscal 2011's $0.08 stands until the Q4 2020 release (the rollover rule), then
    2020's $0.59, which passes both one-off tests (one_off_check re-derives them), 2021's, 2022's, 2024's and 2025's; 2023 fails the mirror
    test (a one-off tax benefit), so 2022's stands through 2024;
  - the history holds the ten fiscal years to the latest, so fiscal 2011 leaves when 2021 enters;
  - the P/E window: from the listing, up to ten years; an excluded year's own days leave it, so it restarts each January;
  - revenue: fiscal 2011 until the Q4 2012 release, then the calendar year 2011 that the filings set beside 2012; 2017, then 2016, on
    Topic 606 from the first filing that restates the year;
  - diluted shares from 2013, the first full year after the preferred stock converted; the averages of fiscal 2011 and 2012 mix in the
    pre-offering count and are left out as not comparable;
  - BASE: the next quarter's total revenue range of each release, in constant currency where the release states that growth, else in dollars
    against the year-ago quarter; before the first release, the latest quarter's growth. From the Q4 2017 release only subscription revenue is
    guided: the same reading on that line (the GILD product sales rule). A release with no outlook in figures (Q4 2020, Q1 2021): the latest
    quarter's total revenue growth in constant currency;
  - the guided margin step only where the guided fiscal-year GAAP operating margin and the last full year's are both above zero (from the Q4
    2019 release): at zero the step divides by zero (the BMW 2026 rule), and growth from a loss has no rate;
  - the 5-for-1 split effective 2025-12-18 ('splits', on_basis: the ORLY and NFLX encoding): figures published before that day are divided by
    five (share counts multiplied) on dates from it on;
  - GENAI (scoped to software seats, which ServiceNow sells) joins the watch list from the first 10-K that names AI rivals, FY2024's (the MSFT,
    CRM and ADBE rule): text and a factor pair that nets to zero.
Weekly dates: one per ISO week, the last trading day, except in a release week, where it is the first trading day after the release's date.
Yahoo's series is put back on the price as traded by retro_tool.split_factor.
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
from build_acn import MONTHS, load_series, minus_years, weekly_dates as earnings_weeks  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "NOW.json")
ENGINE = os.path.join(HERE, "templates", "now_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "NOW")
SYMBOL = "NOW"
LAST_BUILT = "2026-12-24"   # no filing after 2026-12-18 to this date (NOW 2026, gap fill): later dates need their filings checked first
GATE_RANGES = [("2008-01-01", LAST_BUILT)]
ASU_ONE_OFF = False
ENGINE_THRESHOLDS = {"subscription": (80, 98, 116, 371), "deferred": (31, 70, 109, 143), "gross_margin": (-3720, -1700, 330, 1120),
                     "opex_gap": (277, 96, -86, -283), "op_margin": (-12630, -3490, 5660, 15530)}
RULE_T_KEYS = {"subscription": (1, False), "deferred": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "op_margin": (10, False)}
# the live themes whose registered scope has been read against ServiceNow's filings
THEMES_READ = (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"], ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],
               ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"])
THEME_SUBJECT = {"OFFSHORE": "IT services", "CLOUD": "on-premise IT", "ECOMMERCE": "physical retail", "STREAMING": "linear TV and pay-TV",
                 "ENERGY_TRANSITION": "fossil reserves and refining", "EV": "combustion vehicles and fuel retail", "CRYPTO": "payments, banks and exchanges",
                 "GLP1": "food, beverages and medical devices"}
EPS_YEARS = ([2011], [2011, 2020], [2020, 2021], [2020, 2021, 2022], [2020, 2021, 2022, 2024], [2020, 2021, 2022, 2024, 2025])      # the usable years, as each filing adds one
# sentences of the engine's comments that hold only while fiscal 2011 is the one year of EPS, and their wording from the second year on
ENGINE_TWO_YEARS = [("The EPS history holds one year, fiscal 2011 (to June 30, 2011).",
                     "The EPS history holds {years}."),
                    ("(display only): with a loss year the check is negative while fiscal 2011's EPS stands", "(display only)")]


def fiscal_year(day):
    """The fiscal year of a trading day: the calendar year (every trading day of the stock falls after the change of year-end)."""
    return int(day[:4])


def pct(a, b):
    return (b / a - 1) * 100


def rule_t_value(k, r):
    if k in ("subscription", "deferred"):
        return round(pct(*r[k + "_k"]) + 0.0, 2)
    if k == "gross_margin":
        (c0, c1), (a0, a1) = r["cost_k"], r["revenue_k"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_k"], r["revenue_k"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    (x0, x1), (a0, a1) = r["opex_k"], r["revenue_k"]
    return round(pct(x0, x1) - pct(a0, a1) + 0.0, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent or points and to 10 bp."""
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


def derived(r):
    """A print's growth rates, margins and gaps from its raw published figures ($ thousands); the generator's function."""
    r1 = lambda x: round(x + 0.0, 1)
    r2 = lambda x: round(x + 0.0, 2)
    gm, gm0 = (r["sales_k"] - r["cost_k"]) / r["sales_k"] * 100, (r["sales_prior_k"] - r["cost_prior_k"]) / r["sales_prior_k"] * 100
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    ox, ox0 = r["rd_k"] + r["sm_k"] + r["ga_k"], r["rd_prior_k"] + r["sm_prior_k"] + r["ga_prior_k"]
    return dict(sales_b=round(r["sales_k"] / 1e6, 6), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
                seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), sub_pct=r1(pct(r["sub_prior_k"], r["sub_k"])),
                deferred_pct=r1(pct(r["deferred_prior_k"], r["deferred_k"])) if r["deferred_prior_k"] is not None else None,
                gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
                opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])))


def check_print(p):
    """Re-derive a print's margins, growth and gaps from its raw figures; they must match the fact sheet."""
    for k, v in derived(p["raw"]).items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def one_off_check(a):
    """The AAPL FY2002 test and its mirror on the one-off items a profitable year's release lists; True: the year is usable."""
    t = a["one_off_test"]
    ben, cha = sum(v for v in t["items_k"].values() if v > 0), -sum(v for v in t["items_k"].values() if v < 0)
    assert (ben, cha) == (t["benefits_k"], t["charges_k"])
    ok = not (ben > t["net_income_k"] - ben or cha > t["net_income_k"])
    assert ok == (not (t["mirror_fails"] or t["charges_fail"])) == ("excluded_note" not in a), (a["fy"], "the one-off test differs")
    return ok


def _pct_range_(a, b):
    return f"{a:+g}%" if a == b else f"{a:+g}% to {b:+g}%"


def _m(k):
    return f"${k / 1000:,.10g}M"


def on_basis(facts, as_of):
    """The fact sheet on the AS_OF share basis (the on_basis of build_orly.py): a split effective by AS_OF divides each per-share figure published
    before its effective day by its ratio and multiplies the share counts, a history year by the date of the filing it comes from. Words keep the basis they
    were published on and say so. No split in effect: the sheet itself, untouched."""
    splits = [s for s in facts.get("splits", []) if s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    words = lambda pub: "".join(f" (before the {s['label']} split effective {s['effective']})" for s in splits if pub < s["effective"])
    date = lambda v, key, y: f["sources"][v[key][y]]["published"]
    for v in f["history_vintages"]:
        if v["published"] > as_of or "shares_sources" not in v:
            continue
        v["eps_normalized"] = {y: round(e / k(date(v, "eps_sources", y)), 4) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: round(x * k(date(v, "shares_sources", y)), 3) for y, x in v["diluted_shares_m"].items()}
        v["eps_excluded"] = {y: t + words(date(v, "excluded_sources", y)) for y, t in v["eps_excluded"].items()}
        for key, src, how in (("normalization", "eps_sources", "per-share figures ÷"), ("shares_note", "shares_sources", "×")):
            old = [y for y in v[src] if k(date(v, src, y)) != 1]
            if old:
                v[key] += "; " + "; ".join(f"{how}{s['ratio']} for the {s['label']} split effective {s['effective']} ({s['source']}) on {old[0]}-{old[-1]}" for s in splits)
    for p in f["prints"]:
        if p["published"] <= as_of and k(p["published"]) != 1:
            r, w = k(p["published"]), words(p["published"])
            if p["eps_q"] is None or p["diluted_shares_m"] is None:          # the prospectus's quarters print none; no date after the split reads them
                continue
            of = lambda x: round(x / r, 4)
            p.update(eps_q=of(p["eps_q"]), eps_q_prior=of(p["eps_q_prior"]), diluted_shares_m=round(p["diluted_shares_m"] * r, 3),
                     eps_note=p["eps_note"] + w, shares_note=p["shares_note"] + w)
            if p.get("fy_actual"):
                p["fy_actual"].update(eps_gaap=round(p["fy_actual"]["eps_gaap"] / r, 4), diluted_shares_m=round(p["fy_actual"]["diluted_shares_m"] * r, 3))
    for b in f.get("buybacks", []):
        if b["published"] <= as_of:
            b["text"] += words(b["published"])
    return f, [s["source"] for s in splits]


def _years_(ys):
    n = {2: "two", 3: "three", 4: "four", 5: "five"}.get(len(ys), str(len(ys)))
    t = ["fiscal 2011 (to June 30, 2011)" if y == 2011 else str(y) for y in ys]
    return f"{n} years, " + ", ".join(t[:-1]) + " and " + t[-1]


# ── the gate ──
def weeks(start, end, days):
    """The gate's weekly dates before the listing: the last weekday of each ISO week on which the S&P 500 traded."""
    out = {}
    for d in sorted(x for x in days if start <= x <= end):
        out[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(out.values())


def gate(as_of, facts, closes):
    """The reasons a date cannot be built (empty: it passes)."""
    why = []
    if as_of not in closes:
        why.append(f"no ServiceNow close on {as_of}: the stock's first trading day is {facts['listing']['date']}, and no price of the private "
                   "company stands in" if as_of < facts["listing"]["date"] else f"no close on {as_of}")
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return why + (["no offering document or 10-K of the fact sheet is public"] if not why else [])
    kept = {y: e for y, e in vs[-1]["eps_normalized"].items() if e > 0}
    kept.update({str(p["fy_actual"]["fy"]): p["fy_actual"]["eps_gaap"] for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual")
                 and "one_off_test" in p["fy_actual"] and one_off_check(p["fy_actual"])})
    if ASU_ONE_OFF:
        a = facts["history_vintages"][0]["accounting_change"]
        if a["added_revenue_k"] > a["net_income_k"] - a["added_revenue_k"]:         # the mirror test
            kept.pop("2011", None)
    if not kept:
        why.append(f"no usable full year of positive EPS in the {vs[-1]['doc']}")
    return why


def write_gate_md(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n = sum(1 for _, w in rows if not w)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# NOW: the buildability gate\n\nGenerated by `retro/build_now.py --gate-md` (retro/README.md, \"NOW\"). Each weekly date and the reason "
                 "method r2 cannot build it, or that it passes the gate (its model is in this folder).\n\n```\n")
        for d, why in rows:
            fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
        fh.write(f"{len(rows)} dates: {n} pass the gate, {len(rows) - n} refused\n```\n")


def dates_of(start, end, facts, raw, spx):
    first = facts["listing"]["date"]
    before = [d for d in weeks(start, end, spx) if d < first and dt.date.fromisoformat(d).isocalendar()[:2] != dt.date.fromisoformat(first).isocalendar()[:2]]
    return before + (earnings_weeks(max(start, first), end, sorted(raw), facts["prints"]) if end >= first else [])


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day of the stock")
    if as_of > LAST_BUILT:
        sys.exit(f"{as_of}: after {LAST_BUILT}, the last date whose facts are encoded")
    why_not = gate(as_of, facts, raw)
    if why_not:
        sys.exit(f"{as_of}: not built: " + "; ".join(why_not))
    listing = facts["listing"]
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("dividends"), "a dividend needs its encoding first"
    fx = retro_tool.split_factor(chart, as_of)
    booked = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d for d in booked if d <= as_of} == {s["effective"] for s in facts["splits"] if s["effective"] <= as_of}, "a split inside the range needs its encoding first"
    px = {d: tuple(round(x * fx, 4) for x in v) for d, v in raw.items()}      # the price as traded; from a split on, earlier days on the new basis
    for kind in ("dividends", "company_names", "listings"):
        if [x for x in facts.get(kind, []) if x["published"] <= as_of]:
            sys.exit(f"{as_of}: no encoding for {kind} yet; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:
        check_print(p)
    if any(e["kind"] != "genai_company_acknowledged" for e in facts["events"] if e["published"] <= as_of):
        sys.exit(f"{as_of}: no encoding for this kind of event yet; decide one first")
    facts, split_ids = on_basis(facts, as_of)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    h = {**vintages[-1], "extended": ""}
    if ASU_ONE_OFF:                                   # fiscal 2011 out of the history as a distorted year (sensitivity only)
        h.update(eps_normalized={y: e for y, e in h["eps_normalized"].items() if y != "2011"}, eps_excluded={**h["eps_excluded"], "2011": "distorted"})
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    assert prints, (as_of, "no quarterly print in scope")
    for p in prints:                                  # a Q4 release's year extends the history until the 10-K
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):
            usable = a["eps_gaap"] > 0 and one_off_check(a)
            y = str(a["fy"])
            rev = dict(h["revenue_usd_b"])
            if "prior_revenue_usd_b" in a:            # the calendar year the release sets beside the new one replaces the June fiscal year
                rev[str(a["fy"] - 1)] = a["prior_revenue_usd_b"]
                h["revenue_note"] = f"{a['fy'] - 1} is the calendar year (unaudited) that the {p['quarter']} release sets beside {a['fy']}"
            old = a.get("restates")                   # the release restates the year before (Topic 606)
            if old:
                rev[str(old["fy"])] = old["revenue_usd_b"]
                h.update(revenue_note=old["revenue_note"], eps_excluded={**h["eps_excluded"], str(old["fy"]): old["excluded_note"]})
            h.update({k: a[k] for k in a if k.startswith("prev_fy_") or k in ("tax_rate", "tax_note", "fy_label", "groups", "groups_basis", "sub_k", "normalization")})
            if not a["shares_comparable"]:
                h["shares_note"] = h["shares_note"].replace("no other count yet", f"FY{y[2:]}'s {a['diluted_shares_m']:.1f}M carry that average for "
                                                            "half the year and are left out too")
            h.update(**({"eps_normalized": {**h["eps_normalized"], y: a["eps_gaap"]}} if usable else {"eps_excluded": {**h["eps_excluded"], y: a["excluded_note"]}}),
                     revenue_usd_b={**rev, y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], **({y: a["diluted_shares_m"]} if a["shares_comparable"] else {})},
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    ten = lambda d: {y: v for y, v in d.items() if int(y) > max(reported(h)) - 10}          # the ten fiscal years to the latest
    if len(reported(h)) > 10:
        h.update({k: ten(h[k]) for k in ("eps_normalized", "eps_excluded", "revenue_usd_b", "diluted_shares_m")}, eps_first_excluded={})
        h["shares_note"] = "; ".join("2012's 73.9M are a weighted average that holds the pre-offering common stock for half the year, and are left out as not comparable"
                                     if x.startswith("2012's 73.9M") else x for x in h["shares_note"].split("; ") if not x.startswith("fiscal 2011's"))
        h["revenue_note"] = "; ".join(x for x in h["revenue_note"].split("; ") if not x.startswith("2011 is"))
    latest = prints[-1]
    assert latest.get("role") != "previous quarter only", (as_of, latest["quarter"])
    i = public.index(latest)
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    assert sorted(eps_hist) in EPS_YEARS or ASU_ONE_OFF, (as_of, sorted(eps_hist))
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (1 if latest['q'] == 4 else 0)}"
    doc = vintages[-1]["doc"]

    # ── current-FY EPS: no fiscal-year EPS guide, so the last full year in the history stands ──
    eps_now = eps_hist[last_fy]
    losses = [y for y in range(last_fy + 1, cur_fy) if excluded[y].startswith("a GAAP loss")]
    gone_txt = ", ".join(f"FY{y % 100:02d}" for y in losses)
    if last_fy == 2011:
        eps_label = f"{fy_e}: no fiscal-year EPS guide, so the ${money(eps_now)} of fiscal 2011 (the year to June 30, 2011) stands" + (
            f"; {gone_txt} {'are losses' if ',' in gone_txt else 'is a loss'}" if gone_txt else "") + "".join(
            f"; FY{y % 100:02d} is distorted by a one-off tax benefit and left out" for y in range(last_fy + 1, cur_fy) if y not in losses)
    elif last_fy == cur_fy - 1:
        eps_label = f"{fy_e}: no fiscal-year EPS guide, so the ${money(eps_now)} of FY{last_fy}, the last full year, stands"
    else:                                             # the last full year is distorted: the one before stands (the rollover rule)
        assert not losses and all(excluded[y].startswith("distorted by a one-off benefit") for y in range(last_fy + 1, cur_fy)), (as_of, last_fy, cur_fy)
        eps_label = f"{fy_e}: no fiscal-year EPS guide, so the ${money(eps_now)} of FY{last_fy} stands" + "".join(
            f"; FY{y % 100:02d} is distorted by a one-off tax benefit and left out" for y in range(last_fy + 1, cur_fy))
    # ── forward revenue growth ──
    gs = [g for g in facts["guides"] if g["published"] <= as_of and g["published"] >= latest["published"]]
    g = next((g for g in reversed(gs) if g["quarter"] == next_q), None)
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]
    if g and g.get("line"):                           # from the Q4 2017 release: subscription revenue only
        fwd = g["cc_growth_pct"]
        amt = "-".join(f"{x / 1000:,g}" for x in g["sub_k"])
        fwd_label = f"{next_q} subscription revenue guide ${amt}M vs ${g['year_ago_sub_k'] / 1000:,g}M a year earlier, in constant currency " + (
            "as stated" if g["cc_basis"] == "stated" else "from the stated currency effect")
        fwd_short, fwd_period = f"{next_q.split()[0]} guide YoY", next_q
        fwd_note = ("the release's own constant-currency growth of the next quarter's subscription revenue guide" if g["cc_basis"] == "stated" else
                    "the next quarter's subscription revenue guide less the currency effect the release states, against the year-ago quarter") + "; total revenue is not guided"
        fs = sum(g["fy_sub_k"]) / 2 / h["sub_k"]
        fy_rev = h["revenue_usd_b"][str(cur_fy - 1)] * fs
        fy_rev_label = (f"the {fy_now} subscription revenue guide ${'-'.join(f'{x / 1000:,g}' for x in g['fy_sub_k'])}M at its midpoint against {h['fy_label']}'s "
                        f"{_m(h['sub_k'])}, applied to total revenue")
        mg, m0 = sum(g["fy_gaap_margin_pct"]) / len(g["fy_gaap_margin_pct"]), h["prev_fy_op_margin"]
        margin_guided = mg > 0 and m0 > 0
        if margin_guided:
            fy_margin_base = mg
            margin_words = f"the {fy_now} GAAP operating margin guided at {mg:g}% is a guided step from {h['fy_label']}'s {m0:.2f}%"
        elif mg > 0:
            margin_words = f"the {fy_now} GAAP operating margin guided at {mg:g}% follows {h['fy_label']}'s {m0:.2f}%: growth from a loss has no rate, so no step is taken"
        else:
            margin_words = f"the {fy_now} GAAP operating margin guided at {mg:g}% is {'zero' if mg == 0 else 'below zero'}, where a guided step has no meaning, so none is taken"
        guide_text = (f"{next_q}: subscription revenue guided at ${amt}M, {_pct_range_(*g['stated_growth_pct'])} as reported and {_pct_range_(*fwd)} in constant currency ({g['source']}); "
                      f"{fy_now}: subscription revenue ${'-'.join(f'{x / 1000:,g}' for x in g['fy_sub_k'])}M; no total revenue guide and no fiscal-year EPS guide; {margin_words}")
        cat3 = f"(3) The {next_q} subscription revenue guide, {_pct_range_(*[round(x, 1) for x in fwd])} YoY in constant currency: the release guides that line, not total revenue"
    elif not g and latest.get("no_outlook_quote"):    # a release with no outlook in figures
        fwd = [latest["cc_sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} total revenue growth in constant currency (no {next_q} guide in figures)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        fwd_note = "no outlook in figures in the release: the latest quarter's total revenue growth in constant currency, as it states it"
        fy_rev = h["revenue_usd_b"][str(cur_fy - 1)] * (1 + fwd[0] / 100)
        fy_rev_label = f"the {latest['quarter']} total revenue growth in constant currency"
        guide_text = (f"{next_q}: no outlook in figures in the release ('{latest['no_outlook_quote']}', {latest['source']}); the latest quarter's total revenue growth in constant "
                      "currency stands in; no fiscal-year EPS guide and no margin guide")
        cat3 = f"(3) The outlook for {next_q}: the {latest['quarter']} release gives none in figures"
    elif g:
        spot = [round(pct(g["year_ago_rev_k"], x), 2) for x in g["rev_k"]]
        fwd = g.get("cc_growth_pct") or spot
        amt = "-".join(f"{x / 1000:g}" for x in g["rev_k"])
        fwd_label = f"{next_q} total revenue guide ${amt}M vs {_m(g['year_ago_rev_k'])} a year earlier" + (", in constant currency as stated" if g.get("cc_growth_pct") else "")
        fwd_short, fwd_period = f"{next_q.split()[0]} guide YoY", next_q
        fwd_note = ("the release's own constant-currency growth of the next quarter's total revenue guide" if g.get("cc_growth_pct") else
                    "the next quarter's total revenue guide against the year-ago quarter")
        fr = [x / 1e6 for x in g["fy_rev_k"]]
        fy_rev = sum(fr) / len(fr)
        fy_rev_label = f"{fy_now} total revenue guide $" + "-".join(f"{x:g}" for x in fr) + "B at its midpoint" if len(fr) > 1 else f"{fy_now} total revenue guide of about ${fr[0]:g}B"
        fym = g.get("fy_gaap_margin_pct")
        margin_words = ((f"the {fy_now} GAAP operating margin guided at {fym[0]:g}% is below zero, where a guided step has no meaning, so none is taken")
                        if fym else f"no {fy_now} GAAP operating margin guide")
        guide_text = (f"{next_q}: '{g['quote']}' ({g['source']}); {fy_now}: '{g['fy_quote']}'; no fiscal-year EPS guide; {margin_words}")
        cat3 = f"(3) The {next_q} total revenue guide, {_pct_range_(*[round(x, 1) for x in fwd])} YoY: each release gives the next quarter's range"
    else:
        assert latest["quarter"] == "Q1 2012", (as_of, "a release without a next-quarter revenue guide needs its encoding first")
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        fwd_note = "no guide in the prospectus: the latest quarter's revenue growth"
        fy_rev = h["revenue_usd_b"]["2011"] * (1 + fwd[0] / 100)
        fy_rev_label = f"the {fwd_label}, applied to the year to June 30, 2011 (display only)"
        guide_text = f"{next_q}: no revenue, EPS or margin guide in the prospectus; the latest quarter's revenue growth stands in"
        cat3 = f"(3) The first release as a listed company, for {next_q}, and whether it gives an outlook"
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    exchange, symbol = h["exchange"], h["listed_symbol"]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[i]][2] / px[common[i - 1]][2]) for i in range(1, len(common))]
    rm = [math.log(spx[common[i]][2] / spx[common[i - 1]][2]) for i in range(1, len(common))]
    if len(ra) >= 2:            # realized volatility and beta need at least two daily returns since the listing (the AVGO rule)
        ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
        vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
        beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    else:
        vol = beta = None
    eps = {**eps_hist, cur_fy: eps_now}                                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    # the window: up to ten years, from the listing (2012-06-29; the r2 listing rule); an excluded year's own days leave it
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert window, (as_of, "the P/E window is empty")
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    n_days = len(window)
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = (f"{n_days}-trading-day" if years < 1 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in gone)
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

    company = h["company"]
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    keys = [k for _, k, _ in live]
    assert keys in [list(x) for x in THEMES_READ], (as_of, "a live theme needs its scope reading for ServiceNow first", keys)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers this business"
    theme_summary = ("no theme in the registry is live for a cloud software company on this date (" +
                     ", ".join(f"{k} is scoped to {THEME_SUBJECT[k]}" for k in keys if k != "GENAI") + ")")
    key_tail = ("New contracts slow first; the bear needs customers\n"
                "  to stop renewing and adding users at the same time.")
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why = h["why"] + f"; no disruption theme in the registry covers this business on this date ({scopes})"
    if "CLOUD" in keys:
        why += f": the {doc} names the cloud as ServiceNow's own delivery, the side that displaces on-premise software"
    why += ", so the watch list is empty"
    kind = h["kind"]
    genai = next((sc for _, k, sc in live if k == "GENAI"), None)
    rival = [e for e in facts["events"] if e["theme"] == "GENAI" and e["published"] == h["published"]]      # a 10-K's words lapse with the next 10-K
    if genai:
        others = ", ".join(f"{k} is scoped to {THEME_SUBJECT[k]}" for k in keys if k != "GENAI")
        assert why.count("; no disruption theme in the registry covers this business on this date (") == 1 and why.endswith(", so the watch list is empty")
        why = why.replace("; no disruption theme in the registry covers this business on this date (", "; the themes live on this date: (")
    if genai and not rival:                           # live, but the 10-K in force names no AI rival: text only
        why = why[:-len(", so the watch list is empty")] + (f". GENAI's scope names software seats, which ServiceNow sells, but a theme joins the watch list only from a company filing "
               f"that names it as a competitive risk, and the {doc} {h['ai_read']} ('{h['ai_words']}'), so the watch list is empty")
        sig_name, trigger = "Disruption theme: none on the watch list", "No live disruption theme is on the watch list"
        theme_summary = f"no theme is on the watch list for a cloud software company on this date ({others}; GENAI names software seats, but the {doc} names no AI rival)"
    elif genai:                                       # company-acknowledged, no market read, a factor pair that nets to zero
        e, stage = rival[-1], "genai"
        why = why[:-len(", so the watch list is empty")] + (f". GENAI's scope names software seats, which ServiceNow sells, and the {doc} names AI rivals, so GENAI is on the watch list, "
               "company-acknowledged with no market read; no other theme covers this business")
    watch_pe = None
    if stage == "genai":
        watch_pe = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        watch = [{"theme": "GENAI", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: ServiceNow's own {e['doc']}, under '{e['heading']}', says '{e['risk_quote']}' It sells AI of its own: '{e['offering']}' The stock trades at "
                             f"{close / eps_now:.1f}x {fy_e_s} — {watch_pe}. Re-file as DISRUPTION_EXPOSED (GENAI) only if dated evidence shows the market pricing AI substitution "
                             "of ServiceNow's software seats specifically.")}]
        factors = [("Generative AI: ServiceNow sells its own AI features on the same platform", 0.2, 0.10),
                   (f"AI competition ({e['doc']}): vendors build AI-powered automation that competes with its products", -0.2, 0.10)]
        sig_name = "Generative AI: net effect on software seats"
        trigger = "Customers move workflows to AI tools faster than ServiceNow's own AI keeps them"
        theme_summary = "generative AI is live and company-acknowledged; no dated evidence ties the multiple to it"
    cat4 = (f"(4) Deferred revenue, {latest['deferred_pct']:+.1f}% YoY in {latest['quarter']}: billings run ahead of revenue, so slower signings "
            "would show here first")
    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    if as_of == listing["date"]:
        tag = "(the listing day)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day and as_of != listing["date"]:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"])
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    buy = [b for b in facts.get("buybacks", []) if b["published"] <= as_of]      # the repurchase programme's latest statement
    ids = list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + ([g["source"]] if g else []) + split_ids + [b["source"] for b in buy[-1:]]
    split_words = "".join(f", earlier days ÷{s['ratio']} for the split effective {s['effective']}" for s in facts["splits"] if s["effective"] <= as_of)
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {symbol}) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/NOW/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF{split_words}, 52-week range, realized vol, beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "sub_pct", "deferred_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h["eps_first_excluded"].items()))
    rev_text = f"Revenue: {latest['sales_note']}; {latest['deferred_note']}; {latest['eps_note']}; {latest['shares_note']}" + (
        f"; {latest['note']}" if latest.get("note") else "")
    cash_return = buy[-1]["text"] if buy else latest["cash_return_text"] or h["cash_return_text"]
    q_ = latest["quarter"].split()[0]
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{symbol} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_now.py from retro/facts/NOW.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "NOW"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); subscription revenue, deferred "
               "revenue, margin and expense signals with ServiceNow's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(kind)},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded{split_words}) ─────────────────────
EXCHANGE        = {R(exchange)}   # display only
LISTING_DATE    = {R(listing["date"])}   # the first trading day ({listing["source"]})
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({n_days} trading days; {'from the listing' if minus_years(as_of, 10) <= listing['date'] else 'ten years'}, {'loss' if all(t.startswith('a GAAP loss') for t in excluded.values()) else 'excluded'} years' own days out)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_RETURNS     = {len(ra)}   # daily returns in the last year (since the listing)
VOL_ANNUAL_PCT  = {f"{vol:.3f}" if vol is not None else None}   # realized, daily log returns (None: fewer than two returns)
VOL_BETA        = {f"{beta:.2f}" if beta is not None else None}    # beta vs S&P 500 over the same days
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks (or since the listing), {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in sorted(rev.items())})}   # revenue, USD bn; {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 3) for y, v in sorted(shares.items())})}   # diluted, millions; {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: a guided step from the last full year's GAAP operating margin; the signal takes the step" if margin_guided else "False: no usable margin guide, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.6f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {q_} subscription revenue {latest['sub_pct']:+.1f}%, gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"{latest['cash_label']} ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['cfo_label']} cash from operations ${h['cfo_b']:.3f}B, no dividend")}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    if last_fy != 2011:
        for a_, b_ in ENGINE_TWO_YEARS:
            assert engine.count(a_) == 1, a_
            engine = engine.replace(a_, b_.replace("{years}", _years_(sorted(eps_hist))))
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    global ASU_ONE_OFF
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--asu-one-off", action="store_true")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    ASU_ONE_OFF = a.asu_one_off
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    if a.gate_md:
        rows = [(d, gate(d, facts, raw)) for s, e in GATE_RANGES for d in dates_of(s, e, facts, raw, spx)]
        write_gate_md(rows, os.path.join(a.out, "GATE.md"))
        print(f"{len(rows)} dates, {sum(1 for _, w in rows if w)} refused")
        return
    if a.check:
        rows = [(d, gate(d, facts, raw)) for d in dates_of(*a.check, facts, raw, spx)]
        if a.json:
            print(json.dumps({"pass": [d for d, w in rows if not w], "refused": {d: "; ".join(w) for d, w in rows if w}}))
        else:
            print(f"{len(rows)} dates: {sum(1 for _, w in rows if not w)} pass, {sum(1 for _, w in rows if w)} refused")
        return
    dates = list(a.dates) + (dates_of(*a.weekly, facts, raw, spx) if a.weekly else [])
    n = 0
    for d in sorted(set(dates)):
        why = gate(d, facts, raw)
        if why:
            n += 1
            if len(dates) < 40:
                print(f"{d}  not built: " + "; ".join(why))
            continue
        tag, q, _ = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<45}  latest print {q}")
    print(f"{len(set(dates)) - n} built, {n} refused")


if __name__ == "__main__":
    main()
