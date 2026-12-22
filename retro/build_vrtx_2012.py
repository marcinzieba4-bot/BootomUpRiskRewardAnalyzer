"""
VRTX 2012-2013: the models of the dates the owner's exception for 2011 lets through (retro/README.md, "VRTX 2008-2013"). Imported by
build_vrtx.py, which holds the gate, the exception (OWNER_KEEPS) and the command line; nothing here runs on its own.

They are kept apart from the models of 2018 on because the first built date is not the same: the history and the P/E window start with FY2011,
the signals include royalty and collaborative revenue, and rule T reads the 2001-2010 changes public on 2012-02-03. The engine is
retro/templates/vrtx_engine_2012.py.tmpl.
"""
import copy
import datetime as dt
import json
import math
import os
import sys

import retro_tool
from build_acn import MONTHS, minus_years
from build_unp import money

SYMBOL = "VRTX"
FROM, THROUGH = "2012-01-30", "2013-12-31"      # the ISO weeks these models cover
OWNER_YEARS = (2011,)                           # the years build_vrtx.OWNER_KEEPS lets into this history
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-91, -42, 7, 57), "other_revenue": (-91, -42, 7, 57), "rd": (83, 53, 23, -4), "opex_gap": (83, 52, 21, -50),
                     "pretax_margin": (-69830, -36830, -3820, 12270)}
RULE_T_KEYS = {"revenue": (1, False), "other_revenue": (1, False), "rd": (1, True), "opex_gap": (1, True), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "other_pct", "rd_pct",
              "opex_gap_pp", "pretax_margin", "pretax_margin_bp", "next_print", "fy_actual"}



def check_rule_t_values(facts):
    """Re-derive rule T's ten annual changes (2001-2010) from the fact sheet's annual figures, each pair from one 10-K."""
    for y, q in facts["rule_t_2012_pairs"].items():
        a, b = q["prior"], q["year"]
        g = lambda x, z: round((z / x - 1) * 100, 2)
        want = {"revenue": g(a["revenue_m"], b["revenue_m"]), "other_revenue": g(a["revenue_m"] - a["product_m"], b["revenue_m"] - b["product_m"]),
                "rd": g(a["rd_m"], b["rd_m"]),
                "opex_gap": round(g(a["rd_m"] + a["sga_m"], b["rd_m"] + b["sga_m"]) - g(a["revenue_m"], b["revenue_m"]), 2),
                "pretax_margin": round((b["pretax_m"] / b["revenue_m"] - a["pretax_m"] / a["revenue_m"]) * 1e4, 1)}
        for k, v in want.items():
            assert abs(facts["rule_t_2012"][k]["values"][y] - v) < 0.051, (k, y, v)


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    r1 = lambda x: round(round(x, 2), 1)
    m = lambda x, rev: x / rev * 100
    o, o0 = r["rev_m"] - r["ps_m"], r["rev_prior_m"] - r["ps_prior_m"]
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": r1((r["rev_m"] / r["rev_prior_m"] - 1) * 100), "other_pct": r1((o / o0 - 1) * 100),
            "rd_pct": r1((r["rd_m"] / r["rd_prior_m"] - 1) * 100),
            "opex_gap_pp": r1(((r["rd_m"] + r["sga_m"]) / (r["rd_prior_m"] + r["sga_prior_m"]) - 1) * 100 - (r["rev_m"] / r["rev_prior_m"] - 1) * 100),
            "pretax_margin": round(m(r["pti_m"], r["rev_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["rev_m"]) - m(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def history(as_of, facts):
    """The latest 10-K vintage with model fields public on AS_OF, extended by a Q4 release's year until its 10-K."""
    h = copy.deepcopy([v for v in facts["history_vintages"] if v["published"] <= as_of and "last_reported" in v][-1])
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    prints = [p for p in public if p["fy"] + (p["q"] == 4) > h["last_reported"]]
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if not a or a["fy"] <= h["last_reported"]:                 # the 10-K vintage, once out, wins
            continue
        y = str(a["fy"])
        if a["eps_gaap"] > 0:
            h["eps_normalized"][y] = a["eps_gaap"]
            h.update(check_year=a["fy"], check_pretax_margin=round(a["pretax_m"] / a["revenue_m"] * 100, 2), tax_rate=round(a["tax_m"] / a["pretax_m"], 4))
        else:
            h["eps_excluded"][y] = f"a GAAP loss, $({-a['eps_gaap']:.2f}) a diluted share, in the {p['quarter']} release"
        h["revenue_usd_b"][y] = round(a["revenue_m"] / 1000, 4)
        h["product_usd_b"][y] = round(a["product_m"] / 1000, 4)
        h["diluted_shares_m"][y] = a["diluted_shares_m"]
        h["prev_fy_pretax_margin"] = round(a["pretax_m"] / a["revenue_m"] * 100, 2)
        h["prev_fy_sales_growth"] = round((a["revenue_m"] / a["revenue_prior_m"] - 1) * 100, 1)
        o, o0 = a["revenue_m"] - a["product_m"], a["revenue_prior_m"] - a["product_prior_m"]
        h["groups"] = [["Net product revenues", round(a["product_m"] / 1000, 4),
                        round((a["product_m"] / a["product_prior_m"] - 1) * 100, 1) if a["product_prior_m"] else None],
                       ["Royalty and collaborative", round(o / 1000, 4), round((o / o0 - 1) * 100, 1)]]
        h["groups_basis"] = f"FY{a['fy']} revenues (net product revenues; royalty and collaborative revenues)"
        h["words_label"], h["fy_label"] = h["fy_label"], f"FY{a['fy']}"
        h["extended"] += f", FY{y[2:]} from {p['source']} ({p['published']})"
    h.setdefault("words_label", h["fy_label"])                     # the 10-K whose own words the "why" quotes
    return h, public, prints


def _pr(lo, hi):
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def forward(as_of, facts, h, latest, cur_fy):
    """BASE's revenue input: the latest fiscal-year guide in numbers for the current year, on the line it names (INCIVEK net revenues against the
    last year's net product revenues, all INCIVEK in 2011; total revenues against total revenues), else the latest quarter's revenue growth."""
    gs = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    fg = [g for g in gs if g["field"]]
    fy_now = f"FY{cur_fy % 100:02d}"
    if not fg:
        lo = hi = latest["sales_pct"]
        return lo, hi, f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue as reported", f"{latest['quarter'][:2]} revenue", \
            latest["quarter"], f"{fy_now}: no revenue, EPS or margin guide in numbers"
    g = fg[-1]
    assert g["basis"] in ("incivek", "revenue") and (g["basis"] == "revenue" or cur_fy == 2012), g
    base_b = (h["product_usd_b"] if g["basis"] == "incivek" else h["revenue_usd_b"])[str(cur_fy - 1)]
    lo, hi = (round((x / base_b - 1) * 100, 1) for x in g["usd_b"])
    what = "INCIVEK net revenues" if g["basis"] == "incivek" else "total revenues"
    label = f"{fy_now} {what} guide ${g['usd_b'][0]:g}-{g['usd_b'][1]:g}B vs FY{(cur_fy - 1) % 100:02d}'s ${base_b:.3f}B ({g['source']})"
    later = [x for x in gs if not x["field"] and x["published"] > g["published"]]
    return lo, hi, label, f"{fy_now} guide", fy_now, (
        f"{fy_now}: '{g['quote']}' ({g['source']}, {g['published']}); no EPS or margin guide (operating expense outlooks are components, display only)"
        + (f"; later words with no field: '{later[-1]['quote']}' ({later[-1]['source']}: {later[-1]['why']})" if later else ""))


def build(as_of, facts, raw, spx, engine, out, rule_t):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    first_day = facts["series_start"]
    px = raw                                            # as traded: the one split (2000) is before every price used here
    assert all(x["effective"] < f"{facts['history_start_2012']}-01-01" for x in facts["splits"] if x["published"] <= as_of), "a later split needs its encoding"
    assert rule_t(facts["rule_t_2012"], RULE_T_KEYS) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    assert not [d for d in facts["dividends"] if d["published"] <= as_of], "a dividend needs its encoding first"
    h, public, prints = history(as_of, facts)
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the {h['fy_label']} 10-K is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    prev_p = public[i - 1]
    prev_seg = (prev_p["sales_pct"], prev_p["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing, so the last full year's EPS stands ──
    excluded_tail = "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands, kept by the owner although one-offs distort it" + excluded_tail
    kept = [y for y in OWNER_YEARS if y in eps_hist]
    assert kept == [2011], (as_of, kept, "a year of the history was not kept by the owner's decision or passed the one-off test")
    lo, hi, fwd_label, fwd_short, fwd_period, guide_text = forward(as_of, facts, h, latest, cur_fy)
    fwd = [lo, hi]

    # ── market statistics, prices truncated at AS_OF, from the history start (the listing rule and the loss rule) ──
    start = max(first_day, f"{facts['history_start_2012']}-01-01")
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
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day") + "".join(
        f" ex-FY{y % 100:02d}" for y in gone)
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
    wl = h["words_label"]
    why = (f"{wl} 10-K: no 10-K calls the business cyclical, so the kind is DURABLE (label only; the LLY rule); competition, in its words: "
           f"'{h['competition_quote']}'"
           + (f"; its demand is seasonal, not cyclical: '{h['season_quote']}' (the META reading of a season)" if h.get("season_quote") else ""))
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert {k for _, k, _ in live} <= {"OFFSHORE", "CLOUD"}, (as_of, "a live theme the VRTX 10-Ks were not read for", live)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += f"; of the live disruption themes, {scopes}: none names a medicines maker"
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a medicines maker"
    theme_summary = "no theme in the registry is live for a medicines maker on this date"
    key_tail = (f"The EPS base is one year's ${money(eps_now)},\n"
                "  so a cent of it moves every price here by about 7%.")
    cat3 = f"(3) The {fy_now} outlook — {fwd_label}"
    cat4 = (f"(4) Spending — R&D {latest['rd_pct']:+.1f}% and R&D plus SG&A against revenue {latest['opex_gap_pp']:+.1f}pp in "
            f"{latest['quarter']}: the cost of the pipeline against the revenue that funds it")

    after_print = [p for p in prints if p["published"] <= as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(first weekly date after the {after_print[-1]['quarter']} release)" if after_print else f"(pre-{next_q} print)"
    for p in prints:   # a release accepted after the close counts from the next trading day, so it is public before that day's close
        assert p["release"] < p["published"] or "(before the open)" in p["release_time"], (as_of, p["quarter"])

    company = facts["company"]
    r_ = latest["raw"]
    debt_txt = (f"${r_['notes_m']:,.1f}M of convertible notes due 2015" if r_["notes_m"] else "no convertible notes due 2015 left") + f" ({latest['quarter']} release)"
    div_line = f"CONS_DIVIDEND = 0.00   # no dividend: '{h['no_dividend_quote']}' ({wl} 10-K)"
    capital_return = "no dividend and no repurchase program; the share count's net change is in BASE"
    ids = [h["source"]] + [p["source"] for p in prints] + ([prev_p["source"]] if prev_p else []) + \
        [facts["one_off_tests"][0]["source"]] + [g["source"] for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, Vertex common stock (Nasdaq: VRTX) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/VRTX/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the history start ({window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "other_pct", "rd_pct", "opex_gap_pp", "pretax_margin", "pretax_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    mm = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"     # a loss in parentheses, as the releases print it
    activity = (f"Activity: total revenue {mm(r_['rev_m'])} vs {mm(r_['rev_prior_m'])} (net product revenues {mm(r_['ps_m'])} vs "
                f"{mm(r_['ps_prior_m'])}); R&D {mm(r_['rd_m'])} vs {mm(r_['rd_prior_m'])}, SG&A {mm(r_['sga_m'])} vs "
                f"{mm(r_['sga_prior_m'])}; income (loss) before income taxes {mm(r_['pti_m'])} vs {mm(r_['pti_prior_m'])}; "
                "EPS GAAP, diluted")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year"
    g_ = h["prev_fy_sales_growth"]
    franchise = (f"Franchise: {h['fy_label']} revenue " + (f"{g_:+.1f}%" if g_ is not None else "(no prior year in the history)")
                 + f"; {latest['quarter'].split()[0]} revenue {latest['sales_pct']:+.1f}%, pre-tax margin {latest['pretax_margin']:.1f}%")
    R = repr
    norm_note = ("GAAP diluted EPS from FY2011 (1997-2010 are losses before the history); FY2011 kept by the owner's decision although the one-off test "
                 "excludes it; a loss year excluded with its own days") + (f"; extended{h['extended']}" if h["extended"] else "")
    head = f'''#!/usr/bin/env python3
"""
VRTX Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (Nasdaq: VRTX)  ·  small molecule medicines
Generated by retro/build_vrtx.py from retro/facts/VRTX.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "VRTX"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); biotechnology signals; "
               "OWNER EXCEPTION: FY2011's GAAP $0.14 anchors every date although the one-off test of r2 excludes it")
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
CURRENT_PRICE   = {close:.2f}   # USD, Nasdaq close {as_of}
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

# ── FACTS: company history ({h["source"]}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}
REVENUE_HIST  = {R(rev)}   # total revenue, USD bn; from FY2011, each year from the latest filing that reports it
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # weighted average diluted shares, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin of {h["fy_label"]} (income (loss) before income taxes on total revenue)
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # FY{h["check_year"] % 100:02d}'s pre-tax margin, the last year in the EPS history
TAX_RATE      = {h["tax_rate"]}   # the provision on income before income taxes of the last year in the EPS history
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pre-tax margin change"
KIND_TEXT     = "A small molecule medicines company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input (next-quarter guide, else the fiscal-year guide, else the latest quarter)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_pretax_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["raw"]["dil_sh_m"] / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"]})
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and marketable securities ${r_['cash_m']:,.1f}M; " + debt_txt + "; no dividend")}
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
