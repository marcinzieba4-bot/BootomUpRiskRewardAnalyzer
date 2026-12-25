#!/usr/bin/env python3
"""
Build DIS retrospective models from the dated fact sheet (retro/facts/DIS.json).

The DIS sibling of build_hal.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with The Walt Disney
Company's own signals (retro/templates/dis_engine.py.tmpl) and its fiscal calendar. For each as-of date the builder
  1. selects only the history vintage, prints and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded. Yahoo books the distribution of the ABC Radio business as
     a split of 10000:9865 on 2007-06-13; it is a distribution (the MAR, PFE and HON rule), so the days before it are multiplied by 10000/9865
     and the drop stays in the series. The last true split (July 1998) precedes every per-share figure of the fact sheet,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year ends on the Saturday closest to September 30 from fiscal 2005, on September 30 before. The method r2 inputs (decided before
any DIS model was built; retro/README.md, "DIS"):
  - EPS: diluted EPS from continuing operations before accounting changes; a year for which a filing prints EPS without one-off items alone uses
    that figure (the ACN rule). Fiscal 2001, distorted as reported, stays in the history on that figure,
  - each year from the latest filing public on the date that reports it; a release that restates an earlier year ('restates') replaces it from its
    own date. A filing that recasts the last 10-K's segments is a vintage of its own (the TGT rule): only the segments differ,
  - current-FY EPS: the last full year's (the rollover rule): no filing guides EPS, revenue or a margin in numbers,
  - forward revenue growth: the latest quarter's total revenue growth, as reported (the UNP, XOM and HAL rule), an extra week included,
  - guided margin step: none; the margin signal uses the latest quarter's change,
  - the sentence quoted from each release is display only,
  - OFFSHORE (scoped to IT services) and CLOUD (live from 2012-10-30, scoped to on-premise hardware and data centers) are outside the business; the
    10-Ks of fiscal 2011 to 2013 do not use the word cloud. ECOMMERCE and ENERGY_TRANSITION are read as out of scope the same way,
  - STREAMING (live from 2015-08-04) names this business, and the company's own filings say that its networks lose subscribers. It is on the watch
    list while the multiple does not discount it, and re-filed as DISRUPTION_EXPOSED by the ACN rule: a P/E at or below the 30th percentile of its
    own window, or Media Networks revenue growth under its signal's BASE mark. The factor pair nets to zero, so only text and labels move,
  - the dividend is declared once a year to fiscal 2014 and for each half of the year after; the rate for a year is then twice the latest one. It
    is zero from the filing that says none is declared (2020-05-06),
  - from the Q2 fiscal 2019 release the company's EPS also excludes the amortization of acquired assets, which recurs, so fiscal 2019 and 2021 are as
    reported (the CMCSA rule); fiscal 2020, a loss as reported with no figure excluding one-offs alone, leaves the EPS history and its days the
    P/E window (the XOM FY2020 and BMY 2020 encoding); its revenue and shares stay,
  - the two segment signals follow the line that holds the original one ('lines' of a print): Media Networks to fiscal 2020 and Linear Networks after;
    Parks and Resorts to fiscal 2018 and the parks, experiences and products segment after. Thresholds unchanged. EV and CRYPTO are out of scope,
  - from the Q4 fiscal 2023 release the former Linear Networks is split between two lines, Linear Networks and Sports: the signal reads their sum (the HON
    2016 rule), and Sports alone from the Q1 fiscal 2026 release, where Linear Networks has no figure. The parks line is Experiences,
  - fiscal 2023 fails the one-off test (reported EPS under half the EPS without the items) and no published figure excludes one-offs alone, so it is
    excluded like fiscal 2020 (the SYK FY2014 rule),
  - the company's guides ('adjusted_guide', from the Q1 fiscal 2024 release) are for an EPS that also leaves out the recurring amortization: display only,
  - GENAI and GLP1 are out of scope: their scopes name none of the company's products. A release that names no fall in subscribers says so.
Any event, guide, change of name, split or later theme is refused until its encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a print in a print's week. Every
release was accepted minutes after the close and counts from the next trading day; when that is a Friday, the week keeps that Friday, with the print in it.

Usage
  python3 retro/build_dis.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_dis.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_dis.py --weekly 2014-01-06 2017-12-31      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_dis.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_dis.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_dis.py 2008-02-07
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/DIS/20*/ --no-index
"""
import argparse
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

FACTS = os.path.join(HERE, "facts", "DIS.json")
ENGINE = os.path.join(HERE, "templates", "dis_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "DIS")
SYMBOL = "DIS"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"media_rev": (-14, -3, 9, 23), "parks_rev": (-26, -8, 10, 21), "revenue": (-6, -1, 5, 14),
                     "seg_margin": (-970, -480, 20, 320), "op_margin": (-970, -480, 10, 330)}
RULE_T_UNITS = {"media_rev": 1, "parks_rev": 1, "revenue": 1, "seg_margin": 10, "op_margin": 10}
RAW_KEYS = {k + s for k in ("rev", "media", "parks", "seg", "corp") for s in ("_m", "_prior_m")}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "media_pct", "parks_pct",
              "seg_margin", "seg_margin_bp", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior", "eps_gaap", "eps_gaap_prior", "items_note",
              "segments_note", "diluted_shares_m", "net_debt_m", "net_debt_date", "net_debt_basis", "capex_note", "outlook", "buyback_quote", "buyback_note", "next_print",
              "fy_actual", "restates", "restates_note", "subscribers_quote", "lines", "adjusted_guide"}
THEMES_READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]      # in the order they go live
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "eps_reported", "revenue_usd_b", "diluted_shares_m", "sales_growth", "pretax_margin",
            "pretax_margin_note", "tax_rate", "tax_note", "groups", "groups_basis"}
FYA_OPTIONAL = {"excluded_note", "basis_note"}      # why a year is out of the EPS history; why it is as reported
LINES = {"media": "Media Networks", "parks": "Parks and Resorts"}      # the two signals' lines as the engine names them
RESTATE_KEYS = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"      # a loss per share as the filings print it
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def fiscal_year_end(n):
    """Fiscal year n ends on the Saturday closest to September 30 from fiscal 2005 (FY2005 10-K), on September 30 before."""
    d = dt.date(n, 9, 30)
    return d if n < 2005 else min((d + dt.timedelta(days=k) for k in range(-3, 4)), key=lambda x: x.weekday() != 5)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to."""
    d = dt.date.fromisoformat(day)
    return d.year + (d > fiscal_year_end(d.year))


def num_lit(t, as_of):
    """A number's text, with a digit separator where its decimals read as a calendar year after AS_OF's (0.2076: 0.207_6), so that the year
    scan sees no false one."""
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d+\.(19|20)\d\d", t) and t[-4:] > as_of[:4] else t


def rule_t(rt):
    """Rule T thresholds from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            x = r["x"]
            v = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
            assert v == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        f = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (f(2 * v[0] - med), f(v[0]), f(med), f(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    m = lambda x, r_: x / r_ * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "media_pct": pct(r["media_prior_m"], r["media_m"]),
            "parks_pct": pct(r["parks_prior_m"], r["parks_m"])}
    for k, c in (("seg", 0), ("op", 1)):           # segment operating income, then after corporate and unallocated shared expenses
        a, b = m(r["seg_m"] - c * r["corp_m"], r["rev_m"]), m(r["seg_prior_m"] - c * r["corp_prior_m"], r["rev_prior_m"])
        want.update({k + "_margin": round(a, 2), k + "_margin_bp": round((a - b) * 100 + 0.0, 1)})
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and set(a) - FYA_OPTIONAL == FYA_KEYS and a["fy"] == p["fy"], (p["quarter"], "fy_actual")
        assert (a["eps_normalized"] is None) == ("excluded_note" in a) and (a["eps_normalized"] is None or a["eps_normalized"] > 0), (p["quarter"], "a loss is excluded, with its reason")
        assert "basis_note" not in a or a["eps_normalized"] == a["eps_reported"], (p["quarter"], "a year as reported")
    assert set(p.get("lines", LINES)) == set(LINES), (p["quarter"], "lines")
    assert ("restates" in p) == ("restates_note" in p) and all(x and set(x) <= set(RESTATE_KEYS) for x in p.get("restates", {}).values()), (p["quarter"], "restates")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert retro_tool.split_factor(chart, as_of) == 1.0 and not [x for x in facts["splits"] if x["published"] <= as_of], "a split needs its encoding first"
    dist = [x for x in facts["distributions"] if x["published"] <= as_of]      # a distribution Yahoo books as a split: undone for the days before it
    assert len(dist) == 1 and dist[0]["effective"] < as_of, "a distribution needs its encoding first"
    spin, fx = dist[0]["effective"], dist[0]["yahoo_numerator"] / dist[0]["yahoo_denominator"]
    booked = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
              for v in chart["events"]["splits"].values()}
    assert booked.get(spin) == fx, "the distribution's date and factor must match the price data"
    px = {d: tuple(v * fx for v in hlc) if d < spin else hlc for d, hlc in raw.items()}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    for k in ("events", "company_names", "guides"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (k, "needs its encoding first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]
    for y, d in h["eps_detail"].items():
        assert d["printed"] == h["eps_normalized"][y] and (d["basis"] == "GAAP") == (d["source"] == d["gaap_source"] and d["printed"] == d["gaap"]), (y, "EPS differs from its printed figure")
    for y, end in h["fiscal_year_ends"].items():   # the fiscal calendar the filings state must match the rule above
        assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}       # an excluded year is still reported
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the history from its release to the next 10-K; the ten fiscal years to the latest one stay
    h = {**h, "extended": ""}
    company = {y: d["gaap"] for y, d in h["eps_detail"].items() if d["basis"] != "GAAP"}      # the company's figure: the reported one beside it
    # and a release that prints an earlier year on a new basis replaces it until a later 10-K reports the year
    for p in prints:
        a = p.get("fy_actual")
        assert p["q"] != 4 or a, (p["quarter"], "a Q4 print needs its full-year actuals")
        if a and a["fy"] > max(reported(h)):       # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                d = {**h[k], **({y: a[k]} if a[k] is not None else {})}
                h[k] = {yy: d[yy] for yy in sorted(d, key=int) if int(yy) > a["fy"] - 10}
            if a["eps_normalized"] is None:
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded_note"]}
            elif "basis_note" not in a:
                company[y] = a["eps_reported"]
            for yy in [n for n in h["eps_detail"] if n not in h["eps_normalized"]]:      # a year that leaves the ten leaves the comment too
                h["normalization"] = re.sub(rf"\b{yy} \$[\d.]+ \(\$[\d.]+ reported\)(, |(?=;|$))", "", h["normalization"])
            h.update(fy_label=a["fy_label"], prev_fy_sales_growth=a["sales_growth"], prev_fy_pretax_margin=a["pretax_margin"],
                     prev_fy_pretax_margin_note=a["pretax_margin_note"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"],
                     normalization=f'{h["normalization"]}; {y} ' + (f'is excluded: {a["excluded_note"]}' if a["eps_normalized"] is None else f'${money(a["eps_normalized"])} as reported: {a["basis_note"]}' if "basis_note" in a
                                                                   else f'${money(a["eps_normalized"])} excluding certain items ({usd(a["eps_reported"])} reported)'),
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
        if "restates" in p and p["published"] > h["published"]:
            for yy, x in p["restates"].items():
                assert int(yy) in reported(h), (p["quarter"], yy, "restates a year outside the history")
                for k, v in x.items():
                    h[k] = dict(sorted({**h[k], yy: v}.items(), key=lambda kv: int(kv[0])))
            h["normalization"] += f"; {p['restates_note']}"
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    line, before = latest.get("lines", LINES), public[i - 1].get("lines", LINES)
    prev = (public[i - 1]["media_pct"], public[i - 1]["quarter"] + (f", {before['media']}" if before["media"] != line["media"] else ""))
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    last_fy = max(eps_hist)                        # the last full year in the history: cur_fy - 1 unless that year is excluded
    cur_fy = max(reported(h)) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} FY{(latest['fy'] + (latest['q'] == 4)) % 100:02d}"

    # ── no guide in numbers: the last full year's EPS stands, and BASE takes the latest quarter's revenue growth ──
    eps_now = eps_hist[last_fy]
    adj = latest.get("adjusted_guide", "").rstrip(".")      # a guide of the company's adjusted EPS, which also leaves out recurring amortization: display only
    eps_label = f"{fy_e}: no EPS guide {'on the reported basis' if adj else 'in numbers'}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if str(last_fy) in company:
        eps_label += f", excluding certain items ({usd(company[str(last_fy)])} reported)"
    elif last_fy > 2018:
        eps_label += ", from continuing operations as reported"
    eps_label += "".join(f"; FY{y % 100:02d} is excluded: {excluded[y]}" for y in range(last_fy + 1, cur_fy))
    if str(last_fy) in company or cur_fy > last_fy + 1:
        eps_label += f"; the check's margin is FY{(cur_fy - 1) % 100:02d}'s as reported, items included"
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short = f"no {next_q} revenue guide, {latest['quarter']} revenue as reported", f"{latest['quarter'][:2]} revenue"
    no_field = f"; for its adjusted EPS, which also leaves out recurring amortization, the release says, display only: '{adj}'" if adj else ""
    guide_text = (f"{fy_now}: no {'reported EPS' if adj else 'EPS'}, revenue or margin guide in numbers{no_field} (BASE takes {latest['quarter']} revenue growth); the {latest['quarter']} "
                  f"release, in words, display only: '{latest['outlook'].strip('“”').rstrip(',.')}'")

    d_ = [d for d in facts["dividends"] if d["published"] <= as_of][-1]
    dividend = d_["annual"]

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
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10)]
    gone = sorted({fy(d) for d in window} & set(excluded))      # an excluded year's own days leave the window
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
    window_label += "".join(f" ex-FY{y % 100:02d}" for y in gone)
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

    # ── era-dependent text: each theme that goes live needs the reading of the latest 10-K ('theme_readings' of the vintage). STREAMING alone names
    #    this business; the others are out of scope ──
    themes = retro_tool.load_taxonomy()["themes"]
    live = sorted((t["live_from"], k, t["scope"]) for k, t in themes.items() if t["live_from"] <= as_of)
    ks = [k for _, k, _ in live]
    assert ks == THEMES_READ[:len(ks)] and all(k in h.get("theme_readings", {}) for k in ks[1:]), (as_of, "a live theme needs its reading of Disney's own filings first", live)
    scopes = (f"(OFFSHORE is scoped to '{live[0][2]}'"
              + "".join(f"; {k} to '{scope}', and {h['theme_readings'][k]}" for _, k, scope in live[1:] if k != "STREAMING") + ")")
    stage, kind, risk, theme_line, watch, evidence, factors = "none", "DURABLE", 2, "", [], [], []
    sig_name, sig_trigger = "Disruption theme: none in scope", "No live theme covers media, parks or studios"
    theme_summary = "no disruption theme has dated evidence"
    key_tail = "By the 10-K, changes in the\\n  economy and in consumer tastes reach every segment."
    if "STREAMING" not in ks:
        why = f"{h['why']}. No disruption theme in the registry covers media, parks or studios on this date {scopes}"
    else:
        th, rd, ten_k = themes["STREAMING"], h["theme_readings"]["STREAMING"], h["tenk"]
        ev = [x for x in th["pit_evidence"] if x["date"] <= as_of][-1]
        floor = ENGINE_THRESHOLDS["media_rev"][1]
        discounted, weak = pe_now_pctl <= 30, latest["media_pct"] < floor
        pe_txt = f"{close / eps_now:.1f}x {fy_e_s} ({pe_now_pctl}{'th' if 10 <= pe_now_pctl % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(pe_now_pctl % 10, 'th')} percentile of its {window_label} range)"
        bits = [f"the stock trades at {pe_txt}"] * discounted + [f"{line['media']} revenue growth is {latest['media_pct']:+.1f}% in {latest['quarter']}"] * weak
        said = f"says '{latest['subscribers_quote'].rstrip('.')}'" if latest["subscribers_quote"] else "names no fall in subscribers"
        own = (f"The {ten_k} says '{rd['trend'].rstrip('.')}', {'and' if latest['subscribers_quote'] else 'but'} the {latest['quarter']} release {said}. "
               f"The theme registry dates the market's pricing of streaming to {ev['date']} ({ev['event']}).")
        others = f"The other live themes are outside the business {scopes}"
        sig_name, sig_trigger = "Streaming: net effect on networks", "Pay-TV loses subscribers faster than rates rise"
        key_tail = "By the 10-K, new distribution\\n  channels and falling subscriber levels reach the networks first." if "subscriber levels" in rd["trend"] else \
                   "By the 10-K, new distribution\\n  channels for cable and broadcast programming reach the networks first."
        subs = "a decline in subscribers" if "a decline in subscribers" in latest["subscribers_quote"] else (re.search(r"(?:a )?(?:decline|decrease) in subscribers|fewer subscribers", latest["subscribers_quote"]) or ["fewer subscribers"])[0]
        factors = [(f"Own streaming, by the {ten_k}: '{rd['own'].rstrip('.')}'", 0.2, 0.10),
                   (f"Streaming against pay-TV: the {latest['quarter']} release names '{subs}'" if latest["subscribers_quote"] else
                    f"Streaming against pay-TV: the {ten_k} names 'declines in subscriber levels', the {latest['quarter']} release none", -0.2, 0.10)]
        if bits:
            stage, kind, risk, evidence = "streaming, re-filed", "DISRUPTION_EXPOSED", 3, [h["sources"][0], latest["source"]]
            theme_line = '    "theme": "STREAMING",\n'
            why = (f"{h['why']}. Re-filed under STREAMING (scoped to '{th['scope']}'): {' and '.join(bits)}. {own} Back to DURABLE when the multiple is above the "
                   f"30th percentile and {line['media']} revenue growth is {floor}% or more. {others}")
            theme_summary = f"streaming is a live disruption theme with a dated re-file: {' and '.join(bits)}"
        else:
            stage = "streaming, watch list"
            why = f"{h['why']}. STREAMING, scoped to '{th['scope']}', is live and names the television networks: it is on the watch list. {others}"
            watch = [{"theme": "STREAMING", "status": "live, company-acknowledged; not discounted",
                      "reason": (f"{own} The stock trades at {pe_txt}, not at a discount to its own history. Re-file under DISRUPTION_EXPOSED (STREAMING) when the multiple falls to "
                                 f"the 30th percentile or lower, or {line['media']} revenue growth falls below {floor}%.")}]
            theme_summary = f"streaming is live and company-acknowledged ({ten_k}), but the multiple does not discount it"
    r_ = latest["raw"]
    chg = "" if latest["eps_q"] == latest["eps_gaap"] else f"; EPS from continuing operations as reported {usd(latest['eps_gaap'])}"
    segments = (f"Segments: {latest['segments_note']}; corporate and unallocated shared expenses ${r_['corp_m']:,.0f}M vs ${r_['corp_prior_m']:,.0f}M; "
                f"items: {latest['items_note']}{chg}")
    bought = f"'{latest['buyback_quote'].rstrip('.')}'" if latest["buyback_quote"] else latest["buyback_note"]

    paid = f"dividend ${dividend:.2f} a year" if dividend else "no dividend"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:                                   # released after the close of the trading day before: AS_OF's close is the first one after it
        assert "after the close: counted from the next trading day" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF")
        tag = f"(first close after the {same_day[-1]['quarter']} print)"

    company, exchange = h["company"], h["exchange"]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"], d_["source"], dist[0]["source"]]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {h['symbol']}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "sales_b", "sales_pct", "media_pct", "parks_pct", "seg_margin", "seg_margin_bp",
                                     "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
DIS Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {h["symbol"]})  ·  {h["business_line"]}
Generated by retro/build_dis.py from retro/facts/DIS.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{h["symbol"]}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); media and parks signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
{theme_line}    "risk": {risk},
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": {R(evidence)},
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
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
EPS_NORM      = {R(eps_hist)}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # revenue, USD bn
SHARES_HIST   = {{{", ".join(f"{y}: {v:_}" for y, v in shares.items())}}}   # average diluted shares, millions (digit separators, so that no count reads as a calendar year)
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = PREV_FY_MARGIN
TAX_RATE      = {num_lit(str(h["tax_rate"]), as_of)}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {d_["note"]} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_MEDIA      = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's revenue growth, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(latest["quarter"])}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(f"{fwd_label}, applied to the year")}
SHARES_DIL_B    = {num_lit(f"{latest['diluted_shares_m'] / 1000:.4f}", as_of)}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, " + ", ".join(f"{n} {g:+.1f}%" if g is not None else f"{n} (no year-earlier figure on the new segments)" for n, _, g in h["groups"]) + f"; {latest['quarter'].split()[0]} segment operating margin {latest['seg_margin']:.2f}% ({latest['seg_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"Net debt ${latest['net_debt_m'] / 1000:.2f}B at {latest['net_debt_date']} ({latest.get('net_debt_basis', "the company's net borrowings")}), {paid}")}
SEGMENT_TEXT    = {R(segments)}
CAPITAL_RETURN  = {R(f"{f'a dividend of ${dividend:.2f} a year' if dividend else 'no dividend'}; {bought}")}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = "{sig_name}"
THEME_SIGNAL_TRIGGER = "{sig_trigger}"
THEME_SUMMARY        = {json.dumps(theme_summary, ensure_ascii=False)}
KEY_TRIGGER_TAIL     = "{key_tail}"
CATALYST_3      = {R(f"(3) A {fy_now} guide — none {'on the reported basis' if adj else 'in numbers'}; the {latest['quarter']} release: '{latest['outlook'].strip('“”').rstrip(',.')}'")}
CATALYST_4      = {R(f"(4) Investments in parks, resorts and other property — {latest['capex_note']}")}
'''
    for k, name in LINES.items():                  # the engine's words for the two lines, where the company reports a successor
        if line[k] != name:
            assert engine.count(name) >= 4
            engine = engine.replace(name, line[k])
    if line["media"] != LINES["media"]:
        old_ = "revenue of the two largest segments"
        assert engine.count(old_) == 1
        engine = engine.replace(old_, f"{line['media']} and {line['parks']} revenue")
    if adj:
        old_ = "no revenue or EPS guide to read it against"
        assert engine.count(old_) == 1
        engine = engine.replace(old_, "no revenue guide, and no EPS guide on the reported basis, to read it against")
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/DIS)")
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
        print(f"{d}  {tag:<46}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
