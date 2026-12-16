#!/usr/bin/env python3
"""
CEG (Constellation Energy Corporation) retrospective builder: the buildability gate (retro/README.md, "CEG").

    python3 retro/build_ceg.py --weekly 2008-01-01 2023-12-31        # every date refused, with its reason; nothing written but GATE.md
    python3 retro/build_ceg.py --gate-md                             # rewrite staging/retrospective/CEG/GATE.md (every range)
    python3 retro/build_ceg.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's CEG gate test)
    python3 retro/build_ceg.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
    python3 retro/build_ceg.py --pro-forma --weekly START END        # sensitivity only: the information statements' pro forma EPS counted
                                                                     # (neither writes anything; neither is a rule of method r2)
    python3 retro/build_ceg.py --weekly 2024-01-01 2026-12-11        # 8 refused (2024-01-05 .. 2024-02-23), the rest built (2024-02-28 ..)
    python3 retro/build_ceg.py 2023-11-10                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/CEG/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a regular-way close of the stock as traded, and (2) the stock's own P/E: at least
one full fiscal year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the
listing rule of AVGO, V, KMI, CTVA, LYB, META and DOW; the loss rule of F, MU, CRM, CHTR and MRNA; a predecessor's or former parent's
history is never substituted, and pro forma figures are never used: KMI, CTVA, LYB, TRGP, PYPL, DOW, CHTR, FANG):
  (1) price: Yahoo's CEG series is Constellation Energy Corporation's common stock from 2022-01-19, when-issued trading before the
      2022-02-01 distribution by Exelon Corporation; regular-way trading on the Nasdaq began on 2022-02-02 (the 8-K of that day), and
      when-issued days are not read (the DOW rule). The symbol's earlier issuer, Constellation Energy Group, Inc. (CIK 1004440), is
      another company: no row of its stock is in Yahoo's series, and none is used;
  (2) anchor: the latest information statement or 10-K vintage public on the date, extended by a Q4 release's year from the release
      until the 10-K that reports it (the CHTR q4_actuals encoding); a period counts as a year only if it is twelve months (the CTVA
      2017 rule: the information statements' nine months and the releases' year-to-date periods are not years), and only a positive
      per-share figure the filing publishes as the company's own EPS can anchor a P/E. The information statements' and the FY2021
      10-K's years are Exelon Generation Company, LLC's (net income attributable to its membership interest, no per-share figure);
      their pro forma per-share figures (2020 $1.68, the nine months of 2021 $(1.20)) are never used; the FY2022 10-K's and the Q4
      2022 release's FY2022 is a loss, $(0.49) diluted. So no weekly date of 2008-2023 passes the gate.
The FY2023 10-K and the Q4 2023 release (both 2024-02-27, the release before the open, the 10-K during the session) print the first
positive full year of CEG's own EPS (FY2023 $5.01 diluted), so the first weekly date that passes is 2024-02-28 (the earnings-week rule).

The model (method r2, the MRNA and FANG new-listing code path; retro/README.md, "CEG 2024-2026"). For each date that passes the gate:
  1. the latest 10-K vintage public on AS_OF (FY2023-FY2025), the prints public on AS_OF that guide a year after it, and a Q4 release's
     year from its release until the 10-K (each 10-K came the same day as its Q4 release, so no weekly date reads a release's year);
  2. every market statistic from Yahoo's daily prices truncated at AS_OF (no split: the close is the price as traded); the P/E window
     runs from the history start (2023-01-01: FY2022, a loss and the first year with a per-share figure, is excluded with the years
     before it), up to ten years;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/ceg_engine.py.tmpl).
EPS is GAAP diluted EPS (the company's adjusted operating earnings also remove the unrealized fair value adjustments and the
decommissioning-related activities, which recur): FY23 $5.01, FY24 $11.89, FY25 $7.40, each kept by the one-off tests on the items its
Q4 release lists. Every EPS guide is adjusted operating earnings per share, display only, so the last full year's EPS stands (the
rollover rule). No revenue or margin guide: BASE is the latest quarter's operating revenue growth plus the net buyback, and the margin
signal is the latest quarter's change. The dividend is the latest quarterly rate a filing states as declared, times four. Weekly dates:
one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading day after its
'published' date (2008-2023: the gate's ISO-week dates, unchanged).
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
from build_acn import MONTHS, load_series, minus_years, weekly_dates as earnings_weeks  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "CEG.json")
ENGINE = os.path.join(HERE, "templates", "ceg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "CEG")
SYMBOL = "CEG"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-01", "2023-12-31"), ("2024-01-01", "2026-12-11")]
MODEL_FROM = "2024-01-01"   # from here the weekly dates are the builder's (the earnings-week rule)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"gen": (-0.3, -0.1, 0.2, 0.4), "revenue": (-21, -7, 7, 24), "om": (27, 17, 8, -12),
                     "opmargin": (-1140, -550, 30, 440), "ptmargin": (-730, -540, -350, 1200)}
RULE_T_KEYS = {"gen": (0.1, False), "revenue": (1, False), "om": (1, True), "opmargin": (10, False), "ptmargin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "filed", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "gen_pct",
              "om_pct", "margin", "margin_prior", "margin_bp", "pretax_margin", "pretax_margin_bp", "next_print", "fy_actual"}
# the live themes each vintage reads on its own 10-K's words (theme_reads); any other live theme stops the builder
READ_THEMES = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def _eps_txt(p):
    if p["eps_diluted"] is not None:
        return f"{p['eps_diluted']:+.2f}"
    return f"no per-share figure (net income {p['net_income_basis']} ${p['net_income_m']:,.0f}M)".replace("$-", "-$")


def latest(as_of, facts):
    """The latest vintage public on AS_OF and its periods, extended by the Q4 releases' years until the 10-K that reports them."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None, {}, []
    v = max(vs, key=lambda v: v["published"])
    q4 = [a for a in facts.get("q4_actuals", []) if a["published"] <= as_of and str(a["fy"]) not in v["periods"]]
    return v, {**v["periods"], **{str(a["fy"]): a["period"] for a in q4}}, q4


def ttm(as_of, facts, years):
    """The sensitivity's trailing-twelve-month EPS: the last full year plus the latest public interim of the next year less its
    year-ago period (per-share figures on different share counts summed: an approximation, never a rule)."""
    last = max(years, key=int)
    e = years[last]["eps_diluted"]
    ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] == int(last) + 1]
    if e is None or not ins:
        return None, None
    i = max(ins, key=lambda i: i["published"])
    if i["prior_ytd_eps_diluted"] is None:
        return None, None
    return round(e + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2), i


def gate(as_of, facts, ceg, reading=None):
    """The reasons a date cannot be built (empty: it passes the gate). reading='ttm' or 'pro_forma' is a sensitivity, never the rule."""
    why = []
    if as_of not in ceg:
        why.append(f"no CEG close on {as_of}: Yahoo's CEG series starts on {facts['series_start']} with Constellation Energy "
                   "Corporation's when-issued trading; the symbol's earlier issuer, Constellation Energy Group, Inc. (CIK 1004440), is "
                   "another company and is not substituted")
    elif as_of < facts["listing_date"]:
        why.append(f"no regular-way close on {as_of}: Constellation Energy Corporation's common stock traded when-issued only until "
                   f"regular-way trading began on {facts['listing_date']} (when-issued days are not read)")
    v, periods, q4 = latest(as_of, facts)
    if v is None:
        # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        return why + [f"no information statement or 10-K of Constellation Energy Corporation is public on {as_of}"]
    years = {k: p for k, p in periods.items() if p["months"] == 12}
    kept = {k: p["eps_diluted"] for k, p in years.items() if p["eps_diluted"] is not None and p["eps_diluted"] > 0}
    if reading == "pro_forma" and not kept:
        kept = {k: p["eps_pro_forma"] for k, p in years.items() if p.get("eps_pro_forma") is not None and p["eps_pro_forma"] > 0}
    if reading == "ttm" and not kept:
        t, i = ttm(as_of, facts, years)
        if t is not None and t > 0:
            kept = {f"TTM to Q{i['q']} {i['fy']}": t}
    if not kept:
        doc = f"{v['fy_label']} 10-K" if v["kind"] == "10-K" else v["fy_label"]
        src = f"the {doc} ({v['source']}, {v['published']})" + "".join(
            f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
        pf = [f"{k} {p['eps_pro_forma']:+.2f}" for k, p in sorted(periods.items()) if p.get("eps_pro_forma") is not None]
        part = ", ".join(f"{k} ({p['months']} months)" for k, p in sorted(periods.items()) if p["months"] != 12)
        last_fy = max(int(k) for k in years)
        ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] > last_fy]
        interim = ""
        if ins:
            i = max(ins, key=lambda i: i["published"])
            interim = (f"; latest interim, not a year: {i['months']} months of {i['fy']} {i['ytd_eps_diluted']:+.2f} diluted "
                       f"({i['source']}, {i['published']})")
        why.append(f"no full year of positive EPS of Constellation Energy Corporation's own shares in {src}: years "
                   + ", ".join(f"{k} {_eps_txt(p)}" for k, p in sorted(years.items()))
                   + (f"; not years: {part}" if part else "") + (f"; pro forma, never used: {', '.join(pf)}" if pf else "") + interim)
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# CEG: the buildability gate\n\nGenerated by `retro/build_ceg.py --gate-md` (retro/README.md, \"CEG\" and \"CEG 2024-2026\"). "
                 "Each weekly date and the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). "
                 "2008-2023 take each ISO week's last trading day; from 2024 the dates are the builder's (in an earnings week, the first "
                 "trading day after the release).\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + (("passes the gate (built)" if d >= MODEL_FROM else "passes the gate") if not why
                                     else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused"
                     + ("; nothing written\n" if not n_pass else "\n"))
        fh.write("```\n")


# ── the model (from 2024; retro/README.md, "CEG 2024-2026") ─────────────────────────────────────────────────────────────────────
def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the
    worst; rounded half up to the key's unit (a whole percent, a tenth of a percent for nuclear output, 10 bp)."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = (lambda x: round(math.floor(x / unit + 0.5) * unit, 1)) if unit < 1 else (lambda x: math.floor(x / unit + 0.5) * unit)
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_rule_t_values(facts):
    """Re-derive rule T's annual changes from the fact sheet's annual figures (rule_t_years)."""
    yrs = {int(y): v for y, v in facts["rule_t_years"]["years"].items()}
    gen = {int(y): v for y, v in facts["rule_t_years"]["nuclear_gwh"].items()}
    g = lambda x, z: round((z / x - 1) * 100, 2)
    for y in range(min(yrs) + 1, max(yrs) + 1):
        a, b = yrs[y - 1], yrs[y]
        want = {"revenue": g(a["revenue_m"], b["revenue_m"]), "om": g(a["om_m"], b["om_m"]),
                "opmargin": round((b["opinc_m"] / b["revenue_m"] - a["opinc_m"] / a["revenue_m"]) * 1e4, 1),
                "ptmargin": round((b["pretax_m"] / b["revenue_m"] - a["pretax_m"] / a["revenue_m"]) * 1e4, 1)}
        for k, v in want.items():
            assert abs(facts["rule_t"][k]["values"][str(y)] - v) < 0.051, (k, y, v)
    for y, v in gen.items():
        assert abs(facts["rule_t"]["gen"]["values"][str(y)] - g(v["gwh_prior"], v["gwh"])) < 0.0051, ("gen", y)
    assert {str(y) for y in gen} == set(facts["rule_t"]["gen"]["values"])


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m, m0 = r["opinc_m"] / r["rev_m"] * 100, r["opinc_prior_m"] / r["rev_prior_m"] * 100
    t, t0 = r["pti_m"] / r["rev_m"] * 100, r["pti_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "gen_pct": pct(r["gwh_prior"], r["gwh"]), "om_pct": pct(r["om_prior_m"], r["om_m"]),
            "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
            "pretax_margin": round(t, 2), "pretax_margin_bp": round((t - t0) * 100, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")
    if a:
        t_ = a["one_off_test"]
        net = t_["listed_charges_m"] - t_["listed_benefits_m"]
        assert t_["income_without_m"] == t_["net_income_m"] + net, p["quarter"]
        dist = (t_["net_income_m"] < t_["income_without_m"] / 2) if net > 0 else (t_["net_income_m"] > 2 * t_["income_without_m"])
        assert t_["loss"] == (a["eps_gaap"] <= 0) and t_["distorted"] == dist and t_["kept"] == (not dist and not t_["loss"]), p["quarter"]


def history(as_of, facts):
    """The latest 10-K vintage with its model fields public on AS_OF, extended by the Q4 releases' years until their 10-K."""
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of and "eps_normalized" in v]
    assert vintages, (as_of, "the gate passed with no 10-K vintage holding a model year")
    h = dict(vintages[-1])
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["one_off_test"]["kept"], (as_of, p["quarter"], "an excluded Q4 year needs its encoding first")
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], y: a["eps_gaap"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     prev_fy_margin=a["margin"], prev_fy_margin_note=f"{a['fy_label']} operating margin ({p['source']})",
                     check_pretax_margin=a["check_pretax_margin"], check_pretax_note=f"{a['fy_label']} pre-tax margin ({p['source']})",
                     tax_rate=a["tax_rate"], tax_note=f"{a['fy_label']} income taxes on income before income taxes ({p['source']})",
                     prev_fy_sales_growth=round((a["revenue_usd_b"] / h["revenue_usd_b"][str(a["fy"] - 1)] - 1) * 100, 1),
                     prev_fy_gen_pct=a["gen_pct"], prev_fy_gwh=a["gwh"],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    return h, public, prints


def events_text(as_of, facts):
    ev = [e for e in facts["events"] if e["published"] <= as_of]
    assert {e["kind"] for e in ev} <= {"acquisition_agreed", "acquisition_closed"}, (as_of, "an event kind with no encoding")
    closed = [e for e in ev if e["kind"] == "acquisition_closed"]
    agreed = [e for e in ev if e["kind"] == "acquisition_agreed"]
    if closed:
        e = closed[-1]
        return f"; the Calpine acquisition closed: '{e['quote']}' ({e['source']}, {e['published']}): {e['note']}"
    if agreed:
        e = agreed[-1]
        return f"; the Calpine merger agreement: '{e['quote']}' ({e['source']}, {e['published']}): {e['note']}"
    return ""


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not facts["splits"], "a split needs its encoding first"
    px = raw                                            # no split: Yahoo's close is the price as traded (its dividends are cash only)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    h, public, prints = history(as_of, facts)
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the {h['fy_label']} 10-K is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, "the print before the first one in scope must be in the fact sheet"
    prev_p = public[i - 1]
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    assert all(y < min(eps_hist) for y in excluded), "an excluded year inside the history needs its encoding first"
    lead = max(excluded)                                # a leading excluded year: the history and the P/E window start after it
    rev = {int(k): v for k, v in h["revenue_usd_b"].items() if int(k) > lead}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items() if int(k) > lead}
    assert min(rev) == min(shares) == min(eps_hist) and max(rev) == max(shares) == max(eps_hist), (as_of, "history spans differ")
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: every guide is adjusted operating earnings (display only), so the last full year's EPS stands ──
    allg = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    assert all("unused" in g for g in allg), (as_of, "a usable EPS guide needs its encoding first")
    eps_now = eps_hist[last_fy]
    if allg:
        g = allg[-1]
        eps_label = (f"{fy_e}: no EPS guide on a usable basis (the {g['doc']}'s adjusted operating earnings range removes recurring "
                     f"marks), FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands")
        words = [w for x in facts["guides"] for w in [x.get("words_later")] if w and x["fy"] == cur_fy and w["published"] <= as_of]
        guide_text = (f"{fy_now}: Adjusted (non-GAAP) Operating Earnings guidance ${money(g['eps_lo'])}-{money(g['eps_hi'])} per share "
                      f"({g['doc']}, {g['published']}, display only): {g['display']} — {g['unused']}"
                      + "".join(f"; later words: '{w['quote']}' ({w['source']}, {w['published']}: {w['note']})" for w in words)
                      + f"; no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth)")
        cat3 = (f"(3) The {fy_now} adjusted operating earnings guidance (${money(g['eps_lo'])}-{money(g['eps_hi'])}, {g['doc']}) — display "
                f"only: it removes the unrealized fair value adjustments and the decommissioning-related activities, so "
                f"FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} anchors the multiple")
    else:
        eps_label = f"{fy_e}: no EPS guide in scope, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands"
        guide_text = f"{fy_now}: no EPS, revenue or margin guide in numbers in scope (BASE takes {latest['quarter']} revenue growth)"
        cat3 = f"(3) A {fy_now} EPS guidance range — none in scope yet"
    excluded_tail = "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label += excluded_tail
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {next_q} revenue guide, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])

    # ── dividend: the latest quarterly rate a filing states as declared ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], h["source"]))
    div_pub, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── market statistics, prices truncated at AS_OF, from the history start (the listing rule and the excluded first year) ──
    start = max(facts["listing_date"], f"{lead + 1}-01-01")
    days = sorted(d for d in px if start <= d <= as_of)
    close = px[as_of][2]
    yr = [d for d in px if minus_years(as_of, 1) < d <= as_of]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = sorted(d for d in yr if d in spx)
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in range(1, len(common))]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)
    window = [d for d in days if d > minus_years(as_of, 10)]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day"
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

    # ── durability and themes, from the vintage's own words ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    if not set(live_k) <= READ_THEMES:
        sys.exit(f"{as_of}: a theme outside {sorted(READ_THEMES)} is live ({live_k}); decide its reading on Constellation's own words first")
    reads = h["theme_reads"]
    assert all(k in reads for k in live_k), (as_of, "the vintage needs its own reading of every live theme")
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    readings = "; ".join(f"{k}: {reads[k]}" for k in live_k)
    why = (h["why"] + f"; no disruption theme in the registry is live for a competitive power generator on this date (of the live themes, "
           f"{scopes}; read on the vintage's own 10-K: {readings}), so the watch list is empty")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a nuclear and gas power generator"
    theme_summary = "no theme in the registry is live for a competitive power generator on this date; none has dated evidence"
    key_tail = ("Hedges and the nuclear trusts' marks move the GAAP margins\n"
                "  quarter to quarter: one quarter's margins do not make a year.")
    cat4 = (f"(4) Costs — O&M {latest['om_pct']:+.1f}% in {latest['quarter']} against revenue {latest['sales_pct']:+.1f}%: labor, "
            "contracting and outage costs against the power the fleet sells")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:   # a print dated AS_OF: public before that close (every CEG release is before the open)
        assert same_day[-1]["release_time"] == "before the open", (as_of, same_day[-1]["quarter"])
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = h["company"]
    lst = [x for x in facts["listings"] if x["published"] <= as_of and x.get("effective", "9") <= as_of and x.get("symbol")]
    exchange, listed = lst[-1]["exchange"], lst[-1]["symbol"]
    ev_txt = events_text(as_of, facts)
    ev_ids = [e["source"] for e in facts["events"] if e["published"] <= as_of]
    ids = [h["source"]] + [p["source"] for p in prints] + [prev_p["source"]] + [dividend_src, lst[-1]["source"]] + \
        ([allg[-1]["source"]] if allg else []) + \
        [w["source"] for x in facts["guides"] for w in [x.get("words_later")] if w and x["fy"] == cur_fy and w["published"] <= as_of] + ev_ids
    sources = [dict(id=x, **{k: v for k, v in facts["sources"][x].items() if k != "accession"}) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, Constellation Energy Corporation common stock (Nasdaq: CEG) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/CEG/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the history start ({window[0]})"})
    for s_ in sources:
        assert s_["published"] <= as_of, (as_of, s_["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "gen_pct", "om_pct", "margin", "margin_bp", "pretax_margin", "pretax_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    r_ = latest["raw"]
    mm_ = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
    activity = (f"Activity: operating revenues {mm_(r_['rev_m'])} vs {mm_(r_['rev_prior_m'])}; operating and maintenance {mm_(r_['om_m'])} vs "
                f"{mm_(r_['om_prior_m'])}; operating income (loss) {mm_(r_['opinc_m'])} vs {mm_(r_['opinc_prior_m'])}; income (loss) before "
                f"income taxes {mm_(r_['pti_m'])} vs {mm_(r_['pti_prior_m'])}; total nuclear generation {r_['gwh']:,.0f} vs "
                f"{r_['gwh_prior']:,.0f} GWh; EPS GAAP, diluted" + ev_txt)
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    g_ = h["prev_fy_sales_growth"]
    franchise = (f"Franchise: {h['fy_label']} operating revenues {g_:+.1f}%, nuclear generation {h['prev_fy_gen_pct']:+.1f}% "
                 f"({h['prev_fy_gwh']:,.0f} GWh); {latest['quarter']} operating margin {latest['margin']:.1f}% ({latest['margin_bp']:+.1f}bp)")
    capital_return = (f"dividend ${dividend / 4:.4f} a quarter; share repurchases reach BASE through the diluted share count")
    R = repr
    norm_note = h["normalization"] + (f"; extended{h['extended']}" if h["extended"] else "")
    head = f'''#!/usr/bin/env python3
"""
CEG Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_ceg.py from retro/facts/CEG.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{listed}"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); power generation signals on Constellation's own lines")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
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
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF (FY{lead} excluded, so it starts {lead + 1}-01-01)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({h["source"]}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}; {"; ".join(f"FY{y} excluded: {t}" for y, t in excluded.items())}
REVENUE_HIST  = {R(rev)}   # total operating revenues, USD bn, from FY{lead + 1} (the history start)
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_margin"]}   # {h["prev_fy_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}, the last year in the EPS history
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.4f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
KIND_TEXT     = "A nuclear and natural gas power generator and energy supplier"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R((prev_p["sales_pct"], prev_p["quarter"]))}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input: no revenue guide, the latest quarter's revenue growth as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["raw"]["dil_sh_m"] / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"]}, the release's weighted average)
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(f"{h['fy_label']} year-end cash and cash equivalents ${h['cash_b']:.3f}B ({h['source']}), dividend ${dividend:.2f} a year" + ev_txt)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(capital_return)}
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
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ttm", action="store_true", help="sensitivity: a trailing-twelve-month EPS anchors (writes nothing)")
    ap.add_argument("--pro-forma", action="store_true", help="sensitivity: the pro forma EPS anchors (writes nothing)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    reading = "ttm" if a.ttm else "pro_forma" if a.pro_forma else None
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    ceg, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(ceg) == facts["series_start"], (min(ceg), "Yahoo's CEG series no longer starts where the fact sheet says")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not facts["splits"], "a split needs its encoding first"
    g = lambda d: gate(d, facts, {k: c for k, c in ceg.items() if k <= d}, reading)
    # 2008-2023: the gate's own ISO-week dates (unchanged); from 2024 the builder's earnings-week dates
    wk = lambda r0, r1: (weekly_dates(r0, r1, spx) if r1 < MODEL_FROM else earnings_weeks(r0, r1, sorted(spx), facts["prints"]))
    if a.gate_md:
        assert reading is None, "GATE.md is the rule's, never a sensitivity's"
        secs = [[(d, g(d)) for d in wk(s, e)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    rng = a.check or a.weekly
    dates = list(a.dates)
    if rng:
        r0, r1 = rng
        dates += (wk(r0, min(r1, "2023-12-31")) if r0 < MODEL_FROM else []) + (wk(max(r0, MODEL_FROM), r1) if r1 >= MODEL_FROM else [])
    dates = sorted(set(dates))
    for d in dates:
        if d not in spx:
            sys.exit(f"{d} is not a trading day")
    passing, refused = [], {}
    for d in dates:
        why = g(d)
        (refused.__setitem__(d, why) if why else passing.append(d))
    if a.check:
        print(json.dumps(passing) if a.json else "\n".join(passing))
        return
    raw, spx3 = (load_series(SYMBOL), load_series("^GSPC")) if passing and not reading else (None, None)
    built = 0
    for d in dates:
        if d in refused:
            print(f"{d}  not built: " + "; ".join(refused[d]))
        elif reading:
            print(f"{d}  passes the gate")
        else:
            assert d >= MODEL_FROM, (d, "a date before 2024 passed the gate")
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built"
          + {None: "", "ttm": " (sensitivity: a trailing-twelve-month EPS counted as a year; nothing written)",
             "pro_forma": " (sensitivity: the pro forma EPS counted; nothing written)"}[reading])


if __name__ == "__main__":
    main()
