#!/usr/bin/env python3
"""
BMW (Bayerische Motoren Werke Aktiengesellschaft, common stock, Xetra: BMW) retrospective builder: the gate, then the models.

    python3 retro/build_bmw.py --weekly 2008-01-01 2017-12-31        # 428 refused (2008-01-04 .. 2016-03-11), 94 built (2016-03-18 .. 2017-12-29)
    python3 retro/build_bmw.py --weekly 2018-01-01 2021-12-31        # 2018-01-05 .. 2021-12-31, none refused
    python3 retro/build_bmw.py --weekly 2022-01-01 2026-11-27        # 2022-01-07 .. 2026-11-27, none refused
    python3 retro/build_bmw.py --gate-md                             # rewrite staging/retrospective/BMW/GATE.md (every range)
    python3 retro/build_bmw.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's BMW gate test)
    python3 retro/build_bmw.py 2016-03-18                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/BMW/<AS_OF>

BMW is the first ticker that does not file with the SEC (retro/README.md, "BMW"). Its facts come from BMW Group's own reports, as
retro/generators/bmw/gen_bmw.py reads them into retro/facts/BMW.json; its prices are Yahoo's BMW.DE (Xetra, euros), which records no
split, so its close is the price as traded. Weekly dates follow Xetra's trading days (the days Yahoo's BMW.DE series has a close):
one per ISO week, the week's last Xetra trading day, except in a week with a report, where it is the first Xetra trading day after
its 'published' date (the next Xetra trading day after the date BMW's financial calendar gives: no report states its time of day).

The gate. Method r2 needs, on each as-of date, a close of the stock and its own P/E: at least one full fiscal year of EPS of BMW's
common stock in a BMW report public on that date. The earliest BMW report reachable from this environment that prints one is the
Annual Report 2015 (released 2016-03-16, counted from 2016-03-17), whose five-year tables print 2011-2015: BMW's Company Reports page
lists nothing older (its quarterly reports from Q1 2015 print quarters and nine months only), and the older reports (the BMW Group
Archive, the PressClub) cannot be reached here (staging/retrospective/BMW/BLOCKED.md's record, kept in the README section). So
every date before 2016-03-18 is refused for data reachability, not by method, and each refusal says so.

The model (method r2, the FANG builder's code path; retro/README.md, "BMW"). For each date that passes the gate:
  1. the latest annual report public on AS_OF (the Annual Reports 2015 and 2016) and the prints public on AS_OF that guide a year
     after it (a fourth quarter is the annual report's year less the third-quarter report's nine months);
  2. every market statistic from Yahoo's daily BMW.DE prices truncated at AS_OF; the P/E window starts with the history's first year
     (2011, the first year of EPS a reachable report prints), up to ten years; beta is against the S&P 500 on the days both trade;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/bmw_engine.py.tmpl).
EPS is IFRS earnings per share of common stock as the reports print it (basic equals diluted, the notes say); no report lists a
one-off item for any year of the history, so none is adjusted or excluded. BMW guides in words ('slight increase', 'solid
increase') except the Automotive segment's EBIT margin, 'between 8 and 10' %, so the last full year's EPS stands, BASE is the latest
quarter's Group revenue growth as reported plus the net share change, and the margin range's midpoint is method r2's guided step
from the Automotive EBIT margin of the last full year (the HON segment-margin reading; decided here and disclosed).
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
from build_acn import MONTHS, load_series, minus_years  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "BMW.json")
ENGINE = os.path.join(HERE, "templates", "bmw_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "BMW")
SYMBOL = "BMW.DE"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
GATE_RANGES = [("2008-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-11-27")]
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"deliveries": (-29, -10, 8, 14), "fs_pbt": (-31, -13, 5, 15), "revenue": (-22, -5, 12, 19),
                     "auto_ebit_margin": (-210, -140, -70, 20), "pretax_margin": (-1270, -630, 20, 720)}
RULE_T_KEYS = {"deliveries": (1, False), "fs_pbt": (1, False), "revenue": (1, False), "auto_ebit_margin": (10, False),
               "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct",
              "deliveries_pct", "fs_pbt_pct", "auto_ebit_margin", "auto_ebit_margin_bp", "pretax_margin", "pretax_margin_bp",
              "next_print", "outlook", "derived", "sources_also"}
THEMES_READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",   # live by 2017-12-31
               "EV", "CRYPTO",                     # live from 2020-01-01 and 2020-10-21, read on BMW's annual reports (2018-2021)
               "GENAI", "GLP1"]                    # live from 2022-11-30 and 2023-08-08, read on BMW's annual reports (2022-2026)


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, trading_days, prints=()):
    """Xetra's weekly dates: the last trading day of each ISO week; in a week with a report, the first trading day after its
    'published' date (the ACN rule on BMW.DE's own trading days). The common signature of controls.py."""
    weeks = {}
    for d in sorted(trading_days):
        if start <= d <= end:
            weeks.setdefault(dt.date.fromisoformat(d).isocalendar()[:2], []).append(d)
    out = []
    for _, days in sorted(weeks.items()):
        after = [d for p in prints for d in days if days[0] <= p["published"] <= days[-1] and d > p["published"]]
        out.append(min(after) if after else days[-1])
    return out


def gate(as_of, facts, px):
    """The reasons a date cannot be built (empty: it passes the gate)."""
    why = []
    if as_of not in px:
        why.append(f"no BMW.DE close on {as_of}")
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        fr = facts["first_reachable"]
        early = [p for p in facts["prints"] if p["published"] <= as_of]
        why.append(f"no BMW Group report public on {as_of} and reachable from this environment prints a full year of EPS: the earliest "
                   f"is the {facts['sources'][fr['source']]['title'].replace('BMW Group ', '')} (released "
                   f"{facts['sources'][fr['source']]['released']}, counted from {fr['published']}); BMW's Company Reports page lists "
                   "nothing older and the BMW Group Archive and PressClub cannot be reached here (data reachability, not method)"
                   + (f"; the {', '.join(facts['sources'][p['source']]['title'].replace('BMW Group ', '') for p in early)} print"
                      f"{'s' if len(early) == 1 else ''} quarters and nine months only" if early else ""))
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# BMW: the buildability gate\n\nGenerated by `retro/build_bmw.py --gate-md` (retro/README.md, \"BMW\"). Each weekly date "
                 "(Xetra's trading days: the week's last, or in a report week the first after the report) and the reason method r2 "
                 "cannot build it, or that it passes the gate (its model is in this folder). Every refusal is data reachability: no "
                 "BMW Group report older than the Annual Report 2015 can be reached from this environment.\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
            fh.write(f"{len(sec)} dates: {sum(1 for _, w in sec if not w)} pass the gate, {sum(1 for _, w in sec if w)} refused\n")
        fh.write("```\n")


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
    the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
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
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m = lambda x, rev: x / rev * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "deliveries_pct": pct(r["deliveries_prior"], r["deliveries"]), "fs_pbt_pct": pct(r["fs_pbt_prior_m"], r["fs_pbt_m"]),
            "auto_ebit_margin": round(m(r["auto_ebit_m"], r["auto_rev_m"]), 2),
            "auto_ebit_margin_bp": round((m(r["auto_ebit_m"], r["auto_rev_m"]) - m(r["auto_ebit_prior_m"], r["auto_rev_prior_m"])) * 100, 1),
            "pretax_margin": round(m(r["pti_m"], r["rev_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["rev_m"]) - m(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert r["rev_prior_m"] > 0 and r["fs_pbt_prior_m"] > 0, (p["quarter"], "growth on a year-ago zero or loss needs its encoding first")


def history(as_of, facts):
    """The latest annual report vintage public on AS_OF, and the prints in scope."""
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    assert vintages, (as_of, "the gate passed with no annual report vintage")
    h = dict(vintages[-1])
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    first_fy = int(h["check_year"]) + 1          # the vintage's last reported year (an excluded latest year counts)
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    return h, public, prints


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Xetra trading day")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not facts["splits"] and not facts["distributions"], \
        "a split or distribution needs its encoding first"
    px = raw                                            # no split or distribution: Yahoo's close is the price as traded
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for k in ("guides", "dividends", "listings", "company_names"):
        assert not [g for g in facts[k] if g["published"] <= as_of], (k, "needs its encoding first")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    assert all(e["kind"] == "ev_company_acknowledged" and e["theme"] == "EV" for e in events), (as_of, "an event kind with no encoding")
    h, public, prints = history(as_of, facts)
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the {h['fy_label']} annual report is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    prev_seg = (public[i - 1]["deliveries_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    # 2022-2026: a distorted year (FY2022, the BMW Brilliance remeasurement gain) is excluded as the latest year and then a gap,
    # its days out of the P/E window; the last full year kept stands for the current year (the NEM, WFC and NKE FY2018 rule)
    excluded = {int(k): e for k, e in h["eps_excluded"].items()}
    assert set(excluded) <= {2022}, (as_of, "an excluded year with no encoding", sorted(excluded))
    cur_fy = int(h["check_year"]) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no guide in numbers, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s €{money(eps_now)} (common stock) stands"
    if cur_fy - 1 in excluded:
        eps_label = (f"{fy_e}: no EPS guide; FY{(cur_fy - 1) % 100:02d} (€{money(excluded[cur_fy - 1]['eps'])}) is excluded as distorted, "
                     f"so FY{last_fy % 100:02d}'s €{money(eps_now)} (common stock) stands")
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} Group revenues as reported",
                                        f"{latest['quarter'][:2]} revenues", latest["quarter"])
    # the outlook: words, and the Automotive EBIT margin range (the guided step); the latest print's outlook is the current year's
    o = latest.get("outlook")
    assert o and o["fy"] == cur_fy, (as_of, latest["quarter"], "the latest print's outlook must be the current year's")
    wd = o.get("words", {})
    # 2018-2021: an outlook table that restates last year's margin ('2017 adjusted', IFRS 15) states the step's base; a one-sided
    # bound ('at least 7') replaces the range and gives no step (the MMM 'to exceed' rule); a revised range is the latest column's
    base = o.get("auto_ebit_margin_base", h["prev_fy_auto_ebit_margin"])
    base_note = (f" ({o['auto_ebit_margin_base_note']})" if "auto_ebit_margin_base" in o else "")
    revs = f", Automotive revenues '{wd['revenues']}'" if "revenues" in wd else ""
    words_text = (f"Group profit before tax '{wd['pbt']}', deliveries '{wd['deliveries']}'{revs} (words, no field)" if wd else
                  "Group profit before tax and deliveries in words (no field)")
    was = f" (revised from '{o['auto_ebit_margin_was']}')" if o.get("auto_ebit_margin_was") else ""
    if o["auto_ebit_margin_range"] and sum(o["auto_ebit_margin_range"]) / 2 <= 0:
        # 2026: a range whose midpoint is not positive gives the step (midpoint - last) / midpoint no meaning: read as no numeric
        # guide, no step (the LLY 2008 and CRM 2012 loss-guide rule; decided in the 2022-2026 session and disclosed)
        lo, hi = o["auto_ebit_margin_range"]
        fy_margin, guided = (lo + hi) / 2, False
        step_text = (f"a range whose midpoint is not positive, so the step (midpoint less last year's margin, over the midpoint) has no "
                     f"meaning: no guided step (the LLY 2008 loss-guide rule; the margin signal reads the latest quarter's change; "
                     f"FY{h['check_year'] % 100:02d}'s {base:.2f}%)")
    elif o["auto_ebit_margin_range"]:
        lo, hi = o["auto_ebit_margin_range"]
        fy_margin, guided = (lo + hi) / 2, True
        step_text = (f"the guided step from FY{h['check_year'] % 100:02d}'s {base:.2f}%{base_note} to the {fy_margin:.1f}% midpoint")
    else:
        fy_margin, guided = o["auto_ebit_margin_bound"], False
        step_text = (f"a one-sided bound, no guided step (the margin signal reads the latest quarter's change; FY{last_fy % 100:02d}'s "
                     f"{base:.2f}%{base_note})")
    pct_sign = "" if "%" in o["auto_ebit_margin_quote"] else " %"
    guide_text = (f"{fy_now} outlook ({latest['source']}): {words_text}; Automotive EBIT margin '{o['auto_ebit_margin_quote']}'{pct_sign}{was}: {step_text}"
                  + (f" (the report's words '{o['margin_words']}' leave the range standing)" if o.get("margin_words") else ""))

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in range(1, len(common))]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)          # a day past the last reported year keeps the current year's EPS
    first_day = f"{min(eps_hist)}-01-01"           # the window starts with the history's first year (no EPS before it)
    window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day and fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in sorted(excluded))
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

    # ── durability and themes, from the reports' own words ──
    why = (f"{h['fy_label']} annual report: '{h['business_quote']}' The kind is DURABLE: {h['cyclical_note']} (the MU, MMM and AXP "
           "rule: a kind from the company's own words); the 2008-2009 deliveries and revenues in the ten-year comparison are in rule T")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= set(THEMES_READ), (as_of, "a live theme the BMW reports were not read for", live_k)
    watch, factors = [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a premium carmaker"
    theme_summary = "no theme in the registry is live for a carmaker on this date; none has dated evidence"
    if "EV" not in live_k:
        scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
        why += (f"; of the live disruption themes, {scopes}: none names a carmaker or its financial services (EV, scoped to ICE "
                "powertrains, is not live on this date)")
    else:
        # 2020 on: EV is in scope for a carmaker and read on each annual report's own risk words (the F reading); CRYPTO on the
        # report's own words; the rest name no carmaker
        other = [x for x in live if x[1] not in ("EV", "CRYPTO", "GENAI", "GLP1")]
        scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(other))
        why += f"; of the live disruption themes, {scopes}: none names a carmaker or its financial services"
        if "CRYPTO" in live_k:
            cr = [r for r in facts["theme_readings"]["CRYPTO"] if r["published"] <= as_of][-1]
            why += f"; CRYPTO is scoped to '{dict((k, sc) for _, k, sc in live)['CRYPTO']}': {cr['reading']}"
        for t in ("GENAI", "GLP1"):          # 2022-2026: each annual report's own words, text only
            if t in live_k:
                rd = [r for r in facts["theme_readings"][t] if r["published"] <= as_of][-1]
                why += f"; {t} is scoped to '{dict((k, sc) for _, k, sc in live)[t]}': {rd['reading']}"
        ev_scope = dict((k, sc) for _, k, sc in live)["EV"]
        if not events:
            why += (f"; EV is scoped to '{ev_scope}', so it is in scope for a carmaker, but not on the watch list: the {h['fy_label']} "
                    f"report's risk words, '{h['ev_quote']}', are {h['ev_reading']} (the F reading)")
            theme_summary = "EV is live and in scope, but no BMW report names a shift of demand away from its combustion-engine vehicles yet"
        else:
            e = events[-1]
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            watch = [{"theme": "EV", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: BMW's own {e['doc']}, in its '{e['heading']}', says '{e['risk_quote']}' Its business: "
                                 f"'{e['offering']}' The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. "
                                 "Re-file as DISRUPTION_EXPOSED (EV) only if dated evidence shows the market pricing electric-vehicle "
                                 "substitution of BMW's combustion-engine profits specifically.")}]
            factors = [("Electrified vehicles of its own: BMW sells them as well", 0.2, 0.10),
                       (f"EV shift ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
            sig_name = "EV shift: net effect on BMW's profit pool"
            trigger = "Demand moves from combustion-engine vehicles to electrified ones faster than BMW's margins adapt"
            theme_summary = "EV is live and company-acknowledged; no dated evidence ties the multiple to it"
            why += (f"; EV is scoped to '{ev_scope}' and the {e['doc']}'s risk report puts it on the watch list: company-acknowledged, "
                    "with no dated evidence that the market prices it for BMW (the F encoding: a factor pair netting to zero, text only)")
    key_tail = ("BMW's reports do not call the business cyclical; the bear needs\n"
                "  the 2008-2009 order of decline (deliveries -10%, revenues -5%), not one quarter's.")
    cat3 = (f"(3) The {fy_now} outlook — Automotive EBIT margin '{o['auto_ebit_margin_quote']}'{pct_sign}, the rest in words"
            + (f" (profit before tax '{wd['pbt']}')" if wd else ""))
    cat4 = (f"(4) Free cash flow — {h['fcf_label']} Automotive segment €{h['fcf_b']:.2f}B {h['fcf_note']}: "
            + ("the car business funds its investment and the dividend" if h["fcf_b"] >= 0 else "the car business outspends its cash flow"))

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:   # a report released the trading day before AS_OF (its 'published' is already the next trading day): public by AS_OF's close
        assert all(p["release"] < as_of for p in same_day), (as_of, "a report released on AS_OF itself has no encoding")
        tag = f"(day after the {same_day[-1]['quarter']} print, counted from this day)"

    company = facts["company"]
    div = h["dividend"]
    margin_line = (f'PREV_FY_MARGIN = {h["prev_fy_auto_ebit_margin"]}   # Automotive EBIT margin of {h["fy_label"]} (EBIT on segment revenues)'
                   if "auto_ebit_margin_base" not in o else
                   f'PREV_FY_MARGIN = {base}   # {o["auto_ebit_margin_base_note"]}: the guided step\'s base ({h["fy_label"]} as reported '
                   f'{h["prev_fy_auto_ebit_margin"]}%)')
    guided_line = (f"MARGIN_GUIDED   = True    # the Automotive EBIT margin range 'between {lo:g} and {hi:g}' %: its midpoint is the guided step"
                   if guided else
                   f"MARGIN_GUIDED   = False   # the Automotive EBIT margin outlook '{o['auto_ebit_margin_quote']}' %: a one-sided bound, no guided step"
                   if not o["auto_ebit_margin_range"] else
                   f"MARGIN_GUIDED   = False   # the Automotive EBIT margin outlook '{o['auto_ebit_margin_quote']}': its midpoint is not positive, no guided step")
    div_line = (f"CONS_DIVIDEND = {div['annual']:.2f}   # {div['note']} ({h['source']})")
    balance_tail = (f", dividend €{div['annual']:.2f} a share of common stock (proposed for {div['year']}); no repurchases, the preferred "
                    "employee shares in BASE as dilution")
    capital_return = f"a dividend of €{div['annual']:.2f} a share proposed for {div['year']}; no share repurchases"
    if "bought back" in h["shares_note"]:     # 2022-2026: the share buyback programmes, in BASE through the share count
        balance_tail = (f", dividend €{div['annual']:.2f} a share of common stock (proposed for {div['year']}); shares bought back held at "
                        "year-end leave the count (in BASE as the net share change)")
        capital_return = f"a dividend of €{div['annual']:.2f} a share proposed for {div['year']}; share buybacks (the count falls)"
    ids = [h["source"]] + [p["source"] for p in prints] + [x for p in prints for x in p.get("sources_also", [])] + [public[i - 1]["source"]]
    sources = [dict(id=x, **{k: v for k, v in facts["sources"][x].items() if k != "listed_on"}) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, BMW AG common stock (Xetra, BMW.DE, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/BMW.DE/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta (vs the S&P 500 on the days "
                                f"both trade), the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "deliveries_pct", "fs_pbt_pct", "auto_ebit_margin",
                   "auto_ebit_margin_bp", "pretax_margin", "pretax_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    r_ = latest["raw"]
    activity = (f"Activity: Group revenues €{r_['rev_m']:,.0f}M vs €{r_['rev_prior_m']:,.0f}M; automobile deliveries "
                f"{r_['deliveries']:,.0f} vs {r_['deliveries_prior']:,.0f}; Automotive EBIT €{r_['auto_ebit_m']:,.0f}M on "
                f"€{r_['auto_rev_m']:,.0f}M; Financial Services profit before tax €{r_['fs_pbt_m']:,.0f}M vs €{r_['fs_pbt_prior_m']:,.0f}M; "
                f"Group profit before tax €{r_['pti_m']:,.0f}M vs €{r_['pti_prior_m']:,.0f}M"
                + (f" ({latest['derived']})" if latest.get("derived") else ""))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year"
    franchise_q = (f"{latest['quarter'].split()[0]} deliveries {latest['deliveries_pct']:+.1f}%, Automotive EBIT margin "
                   f"{latest['auto_ebit_margin']:.1f}%")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
BMW Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (Xetra: BMW)  ·  Premium automobiles and motorcycles, with financial services
Generated by retro/build_bmw.py from retro/facts/BMW.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "BMW"
LISTED_SYMBOL = "BMW"
YAHOO_SYMBOL = "BMW.DE"   # the price series (Xetra, euros); the outcome benchmark stays retro_tool's default
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); automaker signals, BMW Group's own reports")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": {R(list(dict.fromkeys(e["source"] for e in events)))},
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # EUR, Xetra close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF (from the history's first year, {min(eps_hist)})
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500 (days both trade)
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({h["source"]}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
{margin_line}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # FY{h["check_year"] % 100:02d}'s Group pre-tax margin, the last year in the EPS history
TAX_RATE      = {h["tax_rate"]}   # income taxes on profit before tax of the vintage's last year
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Automotive EBIT margin change"
KIND_TEXT     = "A premium carmaker with a captive finance arm"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's Group revenue growth as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
{guided_line}
FY_MARGIN_BASE  = {fy_margin}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(shares[max(shares)] / 1000, 5)!r}   # shares of common and preferred stock at the year-end of {h["fy_label"]}, bn
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} Automotive free cash flow €{h['fcf_b']:.2f}B" + balance_tail)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = "{capital_return}"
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
    return tag, latest["quarter"], "acknowledged" if events else "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--check", nargs=2, metavar=("START", "END"), help="report which weekly dates pass the gate")
    ap.add_argument("--json", action="store_true", help="with --check: print the passing dates as a JSON list only")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: the gate's result on every weekly date of each range")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    bmw = trading_days(SYMBOL)
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in bmw.items() if k <= d})
    wk = lambda r0, r1: weekly_dates(r0, r1, sorted(bmw), facts["prints"])
    if a.gate_md:
        secs = [[(d, g(d)) for d in wk(r0, r1)] for r0, r1 in GATE_RANGES]
        os.makedirs(a.out, exist_ok=True)
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: {sum(len(x) for x in secs)} dates, {sum(1 for x in secs for _, w in x if w)} refused")
        return
    rng = a.check or a.weekly
    dates = sorted(set(list(a.dates) + (wk(*rng) if rng else [])))
    for d in dates:
        if d not in bmw:
            sys.exit(f"{d} is not a Xetra trading day")
    passing, refused = [], {}
    for d in dates:
        why = g(d)
        (refused.__setitem__(d, why) if why else passing.append(d))
    if a.check and a.json:
        print(json.dumps(passing))
        return
    built = 0
    for d in dates:
        if d in refused:
            print(f"{d}  not built: " + "; ".join(refused[d]))
        elif a.check:
            print(f"{d}  passes the gate")
        else:
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built")


if __name__ == "__main__":
    main()
