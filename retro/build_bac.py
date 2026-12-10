#!/usr/bin/env python3
"""Build the provisional BAC analyses in a scratch directory."""
import argparse
import datetime as dt
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import retro_tool  # noqa: E402
from build_wfc import as_restated, check_print, fiscal_year, rule_t  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = HERE / "facts" / "BAC.json"
ENGINE = HERE / "templates" / "bac_engine.py.tmpl"
SYMBOL = "BAC"
DRAFT_START = "2008-01-01"
DRAFT_END = "2024-12-31"


def provisional_ranges(facts):
    prefix = (DRAFT_START, facts.get("provisional_through", "2018-12-31"))
    ranges = facts.get("provisional_ranges", [prefix]) + facts.get("credit_unavailable_ranges", [])
    return [(lo, min(hi, DRAFT_END)) for lo, hi in ranges]


def operating_signals(raw):
    """Derive GAAP operating signals without substituting a loan-balance proxy."""
    revenue, prior_revenue = raw["revenue_m"], raw["revenue_prior_m"]
    sales_growth = (revenue / prior_revenue - 1) * 100
    expense_growth = (raw["expense_m"] / raw["expense_prior_m"] - 1) * 100
    credit_cost = raw["provision_m"] / revenue * 100
    prior_credit_cost = raw["provision_prior_m"] / prior_revenue * 100
    pretax_margin = raw["pretax_m"] / revenue * 100
    prior_pretax_margin = raw["pretax_prior_m"] / prior_revenue * 100
    return dict(sales_pct=round(sales_growth + 0.0, 1),
                seq_pct=round((revenue / raw["revenue_prev_q_m"] - 1) * 100 + 0.0, 1),
                credit_cost=round(credit_cost + 0.0, 2),
                credit_cost_bp=round((credit_cost - prior_credit_cost) * 100 + 0.0, 1),
                pretax_margin=round(pretax_margin + 0.0, 2),
                pretax_margin_bp=round((pretax_margin - prior_pretax_margin) * 100 + 0.0, 1),
                expense_pct=round(expense_growth + 0.0, 1),
                expense_gap_pp=round(expense_growth - sales_growth + 0.0, 1))


def render_credit_unavailable_engine(engine):
    """Render the n/r report variant while preserving every original model template byte."""
    replacements = {
        'float(LATEST["npa_gap_pp"])': 'LATEST["npa_gap_pp"]',
        'f"BASE floor (vs {s[6]:+.0f} now)"': 'f"BASE floor (vs {s[6]:+.0f} now)" if s[6] is not None else "BASE floor (n/r now)"',
        'nonperforming assets {L[\'npa_pct\']:+.1f}% (loans {L[\'loans_pct\']:+.1f}%)': 'nonperforming assets and average loans n/r in archive',
        '_now(bv - cv, u)': '_now(None if cv is None else bv - cv, u)',
        'and nonperforming assets ({L[\'npa_gap_pp\']:+.1f}pp against loans) outgrowing the loan book.': 'and the comparable nonperforming-assets and average-loan series are unavailable in the archive.',
        '{sval-sig[6]:>+9.1f}': "{_now(None if sig[6] is None else sval - sig[6], ''):>9}",
    }
    for old, new in replacements.items():
        if engine.count(old) != 1:
            raise ValueError(f"Expected a single BAC template marker: {old}")
        engine = engine.replace(old, new)
    return engine


def build(as_of, facts, raw, spx, engine, out):
    if Path(out).resolve().is_relative_to(ROOT):
        raise ValueError("The provisional BAC output must be outside the repository")
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert retro_tool.split_factor(chart, as_of) == 1.0, "a split after AS_OF needs an encoding ('splits')"
    px = raw
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    # This draft excludes unresolved guides and corporate events. Do not silently use them.
    for kind in ("guides", "listings", "company_names", "events", "distributions"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the BAC builder has no encoding for {kind}; decide one first")
    credit_unavailable = any(lo <= as_of <= hi for lo, hi in facts.get("credit_unavailable_ranges", []))
    eligible_prints = [p for p in facts["prints"] if p["published"] <= as_of
                       and (credit_unavailable or not p.get("credit_unavailable"))]
    # All draft filings already use the post-split share basis.
    for p in eligible_prints:  # a print public on AS_OF must match its raw figures
        if p.get("credit_unavailable"):
            assert all(p[k] == v for k, v in operating_signals(p["raw"]).items()), (as_of, p["quarter"])
            assert all(p[k] is None for k in ("npa_b", "npa_pct", "loans_pct", "npa_gap_pp")), (as_of, p["quarter"])
        else:
            check_print(p, as_of)
    if not facts.get("draft") or not any(lo <= as_of <= hi for lo, hi in provisional_ranges(facts)):
        sys.exit(f"{as_of}: outside the evidence-limited BAC draft ranges")
    thresholds = rule_t(facts["rule_t"])
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    public = [as_restated(p, as_of) for p in eligible_prints]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    h = {**h, "extended": ""}
    latest = prints[-1]
    assert credit_unavailable == latest.get("credit_unavailable", False), (as_of, latest["quarter"])
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    preceding = facts.get("preceding_revenue", {}).get(latest["source"])
    if preceding:
        assert preceding["published"] <= latest["published"] <= as_of, (as_of, preceding)
        prev = (round((preceding["revenue_m"] / preceding["revenue_prior_m"] - 1) * 100, 1),
                preceding["quarter"])
        prev_source = preceding["source"]
    else:
        prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
        prev_source = public[i - 1]["source"]
    filing_lag_release = facts.get("filing_lag_releases", {}).get(as_of)
    if filing_lag_release:
        assert latest["quarter"] == filing_lag_release["prior_operating_quarter"], (as_of, latest["quarter"])
        assert latest["published"] < filing_lag_release["published"] <= as_of, (as_of, filing_lag_release)
    release = filing_lag_release or next((p for p in reversed(facts["release_evidence"]) if p["published"] <= as_of), None)
    early_annual = next((p for p in reversed(facts["release_evidence"])
                         if p["published"] <= as_of and "annual_eps" in p and p["fy"] > max(reported(h))), None)
    capital = next((p for p in reversed(facts["release_evidence"])
                    if latest["published"] < p["published"] <= as_of and "tier1" in p), None)
    if early_annual:
        fy = str(early_annual["fy"])
        annual_eps = early_annual["annual_eps"]
        if annual_eps > 0:
            h["eps_normalized"] = {**h["eps_normalized"], fy: annual_eps}
        else:
            excluded = h.get("eps_excluded", {})
            h["eps_excluded"] = {**excluded, fy: f"released diluted EPS {annual_eps:+.2f}; nonpositive annual earnings are excluded"}
        h["extended"] += f", EPS-only release {early_annual['source']} ({early_annual['published']})"
        h["normalization"] += "; full-year reported diluted EPS is available from the release. Other annual data await the subsequent filing"
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # Provisional current-FY EPS holds the latest dated full-year figure.
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: EPS guidance unavailable in draft sources, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label_short = (f"{fy_e}: EPS guidance unavailable in draft sources, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (FY" +
                       ", FY".join(f"{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + " excluded)") if cur_fy > last_fy + 1 else eps_label
    # The latest complete quarterly filing supplies the provisional growth comparison.
    fwd = [latest["sales_pct"]] * 2
    exhibit_print = latest.get("source_kind") == "earnings exhibit"
    growth_basis = "reported" if exhibit_print else "filed"
    fwd_label = f"{latest['quarter']} {growth_basis} revenue growth (draft guidance unavailable)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    guide_text = f"{next_q}: interim draft uses reported revenue growth; releases and guidance are not complete"
    cat3 = "(3) Revenue guidance not yet verified in the point-in-time release set"
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared quarterly rate, each from the first filing that states it ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts.get("dividends", [])
            if d["published"] <= as_of and (credit_unavailable or not d.get("credit_unavailable"))]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    exchange = h["exchange"]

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
    eps = {**eps_hist, cur_fy: eps_now}                                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    # Up to ten years of P/E data, bounded by the first sourced year.
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in gone)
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A credit downturn shows up in nonaccrual assets and the provision first;\n"
                "  the bear needs it in revenue as well.")
    theme_summary = "no disruption theme has dated evidence"
    cat4 = ("(4) Nonperforming assets less average loans: comparable values unavailable in the archive"
            if credit_unavailable else
            f"(4) Nonaccrual loans and other assets — {latest['npa_pct']:+.1f}% against loans {latest['loans_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['npa_gap_pp']:+.1f}pp): problem loans outgrowing the book would show here first")
    why = h["why"]
    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # File-date-only sources are available no earlier than the next normal close.
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"
        if exhibit_print and latest["release"] < as_of:
            tag = f"(first eligible session after the {latest['quarter']} exhibit)"

    if as_of >= "2019-01-01" and release and release["published"] > latest["published"]:
        separator = "." if filing_lag_release else ";"
        tag = f"({release['quarter']} EPS available{separator} {latest['quarter']} operating table retained)"

    company = h["company"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [prev_source] + ([dividend_src] if dividend_src else []) + ([release["source"]] if release else []) + ([early_annual["source"]] if early_annual else []) + ([capital["source"]] if capital else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, BAC and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/BAC/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (share basis of the available filings), 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin",
                   "pretax_margin_bp", "expense_pct", "expense_gap_pp", "npa_b", "npa_pct", "loans_pct", "npa_gap_pp", "eps_q",
                   "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['credit_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    if filing_lag_release:
        rev_text += (f". The {release['quarter']} earnings call reported diluted EPS of ${release['eps']:.2f}. "
                     f"The operating signals retain the {latest['quarter']} comparison available {latest['published']}.")
    elif release and release["published"] > latest["published"]:
        source_kind = release.get('source_kind', '8-K')
        rev_text += (f". The {release['quarter']} {source_kind} reported diluted EPS of {release['eps']:+.2f}; "
                     "the operating signals still use the most recent complete filed comparison table")
    cap_value = capital["tier1"] if capital else latest["tier1"]
    cap_period = capital["quarter"] if capital else latest["quarter"]
    cap = latest.get("capital_label", "Tier 1 capital ratio")      # (2015-2017) the CET1 ratio (fully phased-in) once Tier 1 leaves
    source_scope = "original dated earnings exhibits" if exhibit_print else "filing-only sources"
    if credit_unavailable:
        source_scope = "reduced-data archived XBRL, nonperforming-assets-minus-average-loans signal n/r and scored BASE at 15% weight"
        cash_return = f"dividend {dividend_note}; comparable capital ratio unavailable in the archive"
        balance_text = f"Comparable capital ratio, nonperforming assets and average loans unavailable in the archive, dividend ${dividend:.2f} a year"
        engine = render_credit_unavailable_engine(engine)
    else:
        cash_return = f"dividend {dividend_note}; {cap} {cap_value:.2f}% at the end of {cap_period}"
        balance_text = f"{cap} {cap_value:.2f}% ({cap_period}), reported nonperforming assets ${latest['npa_b']:.3f}B ({latest['npa_pct']:+.1f}% YoY) at the end of {latest['quarter']}, dividend ${dividend:.2f} a year"
    if filing_lag_release:
        source_scope += f", EPS-only filing lag with the {latest['quarter']} operating comparison retained"
        guide_text = f"EPS for {release['quarter']} is available from the earnings call. The draft's revenue growth reflects {latest['quarter']}."
    R = repr
    head = f'''#!/usr/bin/env python3
"""
BAC Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: BAC)  ·  {h["business_line"]}
Generated by the isolated draft from available BAC annual and quarterly documents: the constants below are bounded by
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "BAC"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("INTERNAL DRAFT: {source_scope}, release inventory incomplete; house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); revenue, credit cost, expense, "
               "nonperforming-asset and pre-tax margin signals with Bank of America's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ─────────────────────
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF (from the first year in the history)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{("; " + h["split_note"]) if h.get("split_note") else ""}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenue (net interest income plus noninterest income), USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # pre-tax margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
RULE_T_THRESHOLDS = {R(thresholds)}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label_short}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # provisional latest-available filing fallback
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year (draft guidance unverified)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R("Next eligible operating comparison" if filing_lag_release else latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, provision {h['prev_fy_credit_cost']:.1f}% of revenue; {latest['quarter'].split()[0]} provision {latest['credit_cost']:.1f}% of revenue ({latest['credit_cost_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(balance_text)}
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
    destination = Path(out) / as_of
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "model.py").open("w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--facts", type=Path, default=FACTS)
    ap.add_argument("--provisional", action="store_true", help="acknowledge the incomplete release source set")
    ap.add_argument("--out", type=Path, required=True, help="scratch output directory outside this checkout")
    a = ap.parse_args()
    with a.facts.open(encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if not a.provisional or a.out.resolve().is_relative_to(ROOT):
        ap.error("use --provisional and --out outside the repository")
    ranges = provisional_ranges(facts)
    if not facts.get("draft") or any(not any(lo <= d <= hi for lo, hi in ranges) for d in dates):
        ap.error(f"Requested date outside the evidence-limited BAC draft ranges {ranges}")
    if a.weekly:
        start, end = a.weekly
        if not any(lo <= start <= end <= hi for lo, hi in ranges):
            ap.error(f"Requested weekly range outside the evidence-limited BAC draft ranges {ranges}")
        release_dates = [{**p, "published": p.get("release_date", p["published"])} for p in facts["release_evidence"]]
        dates += weekly_dates(start, end, sorted(raw), release_dates)
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, a.out)
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
