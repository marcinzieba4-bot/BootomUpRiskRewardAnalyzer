#!/usr/bin/env python3
"""
Build NOV retrospective models from the dated fact sheet (retro/facts/NOV.json).

NOV is the series key for Novo Nordisk A/S (its Xetra symbol), not NOV Inc.; the shares priced are the B shares on their primary listing,
Copenhagen (Yahoo NOVO-B.CO), in Danish kroner, the currency the company reports in. Health care signals on the IBE builder's non-dollar
pieces: the exchange's own trading days, YAHOO_SYMBOL, prices as traded through the 'splits' records, beta against the S&P 500 on the
days both trade. For each as-of date the builder
  1. selects only the history vintage (annual report), prints, outlooks, dividends and texts whose 'published' date is <= AS_OF,
  2. computes every market statistic from Yahoo's prices truncated at AS_OF, without the rows of 'price_exclusions' (no volume, or a 2001
     copy with day and month exchanged), multiplied by the splits after AS_OF so that the close is the price as traded; every per-share
     fact published before a split is divided by its ratio; a date after a Yahoo factor with no record is refused,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/nov_engine.py.tmpl).

The method r2 inputs map as follows (decided before any NOV model was built or scored; retro/README.md, "NOV"):
  - EPS: diluted EPS as reported, each year from the latest annual report that covers it, the ten fiscal years to the latest one;
  - current-FY EPS: the last full year's (the rollover rule): the outlook guides operating profit growth, financial items and the tax
    rate, no EPS, and no EPS is derived from guided components (the AAPL and MSFT rule); they are shown in the guide line;
  - forward sales growth: the latest outlook's full-year sales growth in local currencies (a range, or a point);
  - guided margin step: none (no margin guide);
  - signals: diabetes care, biopharmaceuticals and total sales growth in kroner, the gross margin change and the operating margin change
    (without the costs of discontinuing AERx, where the announcement prints it so), the quarter against the year-ago quarter;
  - dividend: the last full year's dividend per share, proposed with the full-year results.
Kind DURABLE. OFFSHORE, the one live theme in 2008-2009, is scoped to IT services. CLOUD (live 2012-10-30), and ECOMMERCE, STREAMING and
ENERGY_TRANSITION (2015), EV and CRYPTO (2020), GENAI (2022) and GLP1 (2023) are out of scope by the reading each annual report's vintage carries ('theme_reads', from
FY2009): any other live theme, event or change of name is refused until its encoding is decided.
A one-off with a company-published figure without it (the NNIT gain of Q1 2015) follows that figure in EPS and the operating margin. From the
first print that uses it the diabetes segment carries its new name ('dc_name': Q2 2015, Q4 2017, Q4 2018 and Q4 2019), and biopharmaceuticals
its own ('bio_name': 'Biopharm' from Q4 2019, 'Rare disease' from Q1 2022); the lines themselves are unchanged. The prints of 2026 carry the
company's adjusted sales, gross profit and operating profit (no 340B provision reversals, no major impairments); their note keeps the reported ones.

Weekly dates (--weekly START END): one per ISO week on the Copenhagen trading days, the week's last, except in a week with a print, where it
is the first trading day after its 'published' date.

Usage
  python3 retro/build_nov.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_nov.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_nov.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_nov.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_nov.py --weekly 2022-01-01 2026-12-18
  python3 retro/build_nov.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/NOV/20*/ --no-index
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
from build_acn import MONTHS, load_series as _load_series, minus_years  # noqa: E402

FACTS = os.path.join(HERE, "facts", "NOV.json")
ENGINE = os.path.join(HERE, "templates", "nov_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "NOV")
SYMBOL = "NOVO-B.CO"                  # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model); never plain "NOV", another company
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"dc": (-2, 6, 14, 24), "bio": (-4, 4, 12, 34), "sales": (-4, 5, 14, 27), "gm": (-420, -180, 60, 240), "opm": (-120, -50, 20, 210)}
RULE_T_UNITS = {"dc": 1, "bio": 1, "sales": 1, "gm": 10, "opm": 10}
RAW_KEYS = {f"{k}{s}" for k in ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio") for s in ("_m", "_prior_m")} | {"eps_q", "eps_q_prior"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "dc_pct", "bio_pct", "gross_margin",
              "gross_margin_bp", "op_margin", "op_margin_bp", "op_note", "next_print", "fy_actual", "dc_name", "bio_name"}
# the signal's name (32 columns) under each name the diabetes segment has carried; a name not listed is refused
DC_SIGNAL = {"Diabetes and obesity care": "Diabetes & obesity care growth", "Diabetes care and obesity": "Diabetes care & obesity growth",
             "Diabetes and obesity": "Diabetes & obesity growth", "Diabetes and Obesity care": "Diabetes & Obesity care growth",
             "Obesity and Diabetes care": "Obesity & Diabetes care growth", "Obesity and Diabetes": "Obesity & Diabetes growth"}
BIO_SIGNAL = {"Blood & endocrine disorders": "Blood & endocrine growth"}          # the second segment's, only where '<name> growth' is over 32 columns
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "revenue_dkk_b", "diluted_shares_m", "sales_growth", "net_profit_m", "normalization_note"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "sales_lc", "sales_dkk", "kind", "quote", "components", "note"}      # 'sens_components' is not read here


def excluded():
    with open(FACTS, encoding="utf-8") as fh:
        return json.load(fh)["price_exclusions"]


def trading_days(symbol):
    """The Copenhagen trading days: Yahoo's rows without the excluded ones."""
    bad = excluded() if symbol == SYMBOL else {}
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return {d: c for d, c in closes.items() if d not in bad}


def load_series(symbol):
    s = _load_series(symbol)
    if symbol != SYMBOL:
        return s
    bad = excluded()
    missing = [d for d in bad if d not in s]
    assert not missing, ("an excluded row is no longer in Yahoo's series; regenerate the fact sheet", missing[:3])
    return {d: v for d, v in s.items() if d not in bad}


def weekly_dates(start, end, trading_days, prints=()):
    """The last trading day of each ISO week; in a week with a print, the first trading day after its 'published' date."""
    weeks = {}
    for d in sorted(trading_days):
        if start <= d <= end:
            weeks.setdefault(dt.date.fromisoformat(d).isocalendar()[:2], []).append(d)
    out = []
    for _, days in sorted(weeks.items()):
        after = [d for p in prints for d in days if days[0] <= p["published"] <= days[-1] and d > p["published"]]
        out.append(min(after) if after else days[-1])
    return out


def rule_t(rt):
    """Rule T thresholds, re-derived from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            v = (round((r["x"][1] / r["s"][1] - r["x"][0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((r["x"][1] / r["x"][0] - 1) * 100 + 0.0, 2))
            assert v == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        f = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (f(2 * v[0] - med), f(v[0]), f(med), f(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def check_print(p):
    """Re-derive a print's rates from its raw figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    m = lambda k, s: r[f"{k}{s}_m"] / r[f"sales{s}_m"] * 100
    want = {"sales_b": round(r["sales_m"] / 1000, 4), "sales_pct": pct(r["sales_prior_m"], r["sales_m"]), "dc_pct": pct(r["dc_prior_m"], r["dc_m"]),
            "bio_pct": pct(r["bio_prior_m"], r["bio_m"]), "gross_margin": round(m("gp", ""), 2), "op_margin": round(m("opx", ""), 2),
            "gross_margin_bp": round((m("gp", "") - m("gp", "_prior")) * 100 + 0.0, 1), "op_margin_bp": round((m("opx", "") - m("opx", "_prior")) * 100 + 0.0, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        assert p["q"] == 4 and set(p["fy_actual"]) == FYA_KEYS and p["fy_actual"]["fy"] == p["fy"], (p["quarter"], "fy_actual")


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's, so the year scan sees no false one."""
    t = repr(x)
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        m = re.fullmatch(r"((?:19|20)\d\d)(\.\d+)?", t)
        if m and m.group(1) > as_of[:4]:
            return f"{t[0]}_{t[1:]}"
        if re.fullmatch(r"-?\d+\.(19|20)\d\d", t):
            return t[:-1] + "_" + t[-1]
    return t


dic = lambda d, as_of: "{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in d.items()) + "}"
rng = lambda v: f"{v[0]:g}%" if v[0] == v[1] else f"{v[0]:g}% to {v[1]:g}%" if min(v) < 0 else f"{v[0]:g}-{v[1]:g}%"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Copenhagen trading day with a price")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    facts = copy.deepcopy(facts)
    splits_in = [x for x in facts["splits"] if x["effective"] <= as_of]
    assert all(yahoo.get(x["effective"]) == x["ratio"] for x in splits_in), "a split's effective date and ratio must match the price data"
    unencoded = [d for d in yahoo if d <= as_of and d not in {x["effective"] for x in splits_in}]
    if unencoded:
        sys.exit(f"{as_of}: Yahoo's factor of {min(unencoded)} needs its record first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}      # Yahoo's close times the splits after AS_OF: as traded
    ratio = lambda pub: math.prod(x["ratio"] for x in splits_in if pub < x["effective"])
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for k in ("events", "company_names"):
        assert not [g for g in facts[k] if g["published"] <= as_of], (k, "needs its encoding first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])
    split_years = [y for y in h["eps_normalized"] if ratio(h["eps_published"][y]) != 1]
    h["eps_normalized"] = {y: e / ratio(h["eps_published"][y]) for y, e in h["eps_normalized"].items()}
    h["diluted_shares_m"] = {y: n * ratio(h["shares_published"][y]) for y, n in h["diluted_shares_m"].items()}
    reported = lambda: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported()) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    # full-year results extend the annual history from their date until the annual report; the ten fiscal years to the latest one stay
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        assert p["q"] != 4 or a, (p["quarter"], "full-year results need the year's EPS")
        if a and a["fy"] not in reported():
            y, r_ = str(a["fy"]), ratio(p["published"])
            h["eps_normalized"][y], h["revenue_dkk_b"][y] = a["eps_normalized"] / r_, a["revenue_dkk_b"]
            h["diluted_shares_m"][y] = a["diluted_shares_m"] * r_
            h.update(fy_label=a["fy_label"], prev_fy_sales_growth=a["sales_growth"], sources=h["sources"] + [p["source"]])
            h["extended"] += f', FY{y[2:]} from {p["source"]} ({p["published"]}): {a["normalization_note"]}'
            while len(h["eps_normalized"]) > 10:
                y0 = min(h["eps_normalized"], key=int)
                for k in ("eps_normalized", "revenue_dkk_b", "diluted_shares_m"):
                    h[k].pop(y0)
                split_years = [x for x in split_years if x != y0]
    split_note, groups_ = "", {}          # the years by the splits their figures were published before
    for y in split_years:
        groups_.setdefault(tuple(i for i, x in enumerate(splits_in) if h["eps_published"][y] < x["effective"]), []).append(y)
    for ix, ys in groups_.items():
        xs = [splits_in[i] for i in ix]
        split_note += (f"; {', '.join(ys)} ÷{math.prod(x['ratio'] for x in xs):g} for the split{'s' * (len(xs) > 1)} of "
                       + " and ".join(f"{x['effective']} ({x['source']}{'; published before it' if len(xs) == 1 else ''})" for x in xs)
                       + (", published before both" if len(xs) > 1 else ""))
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    pv = public[i - 1]
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    last_fy = max(eps_hist)
    cur_fy = last_fy + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (latest['q'] == 4)}"

    # ── current-FY EPS (the last full year's) and the outlook ──
    eps_now = round(eps_hist[last_fy], 4)
    eps_label = f"{fy_e}: no EPS guide (the outlook guides operating profit, financial items and tax), FY{last_fy % 100:02d}'s DKK {eps_now:.2f} stands"
    gs = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    assert gs, (as_of, f"no outlook for {fy_now}")
    for g in gs:
        assert set(g) - {"sens_components"} == GUIDE_KEYS and g["kind"] in ("range", "point", "words"), (g["doc"], "a guide field with no encoding yet")
    g = gs[-1]
    fwd = list(g["sales_lc"])
    fwd_label = f"{fy_now} local-currency sales outlook"
    note = f" ({g['note']})" if g["note"] else ""
    guide_text = (f"{fy_now} outlook, {g['doc']} ({g['published']}): sales {rng(g['sales_lc'])} in local currencies, about {rng(g['sales_dkk'])} in kroner: "
                  f"'{g['quote']}'{note}; shown only: '" + "'; '".join(g["components"].split("; ")) + "'")

    d_ = [d for d in facts["dividends"] if d["published"] <= as_of][-1]
    dividend = d_["annual"] / ratio(d_["published"])
    dividend_note = d_["note"] + (f" (÷{ratio(d_['published']):g} for the split)" if ratio(d_["published"]) != 1 else "")
    bb = [b for b in facts["buybacks"] if b["published"] <= as_of][-1]
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of][-1]
    exchange, listed = listing["exchange"], listing["symbol"]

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
    window = [d for d in days if d > minus_years(as_of, 10) and d >= facts["price_window_start"]]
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

    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Novo Nordisk's own filings first", live)
    scopes = "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:])
    sector = "a medicine maker" if "GLP1" in {k for _, k, _ in live} else "a health care company"          # GLP1's scope names medical devices
    why = (f"{h['why']}. The kind is DURABLE: {facts['kind_reading']}; no disruption theme in the registry is live for {sector} on this "
           f"date (OFFSHORE is scoped to '{live[0][2]}'{scopes}), so the watch list is empty")
    dc_share = round(h["groups"][0][1] / sum(v for _, v, _ in h["groups"]) * 100, -1)
    r_ = latest["raw"]
    eps_r = ratio(latest["published"])
    cat3 = f"(3) The {fy_now} outlook — sales {rng(g['sales_lc'])} in local currencies ({g['published']}); operating profit guided too, no EPS"
    cat4 = (f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.1f}bp): sales force and R&D spending against "
            "the gross margin")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    same_day = [p for p in prints if p["published"] == as_of]
    tag = (f"(day of the {same_day[-1]['quarter']} print, public by the close)" if same_day else
           f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)")

    # the diabetes segment's name: the new one from the first print that uses it, in the engine's wording too (32 columns for the signal)
    dc_low, dc_cap = "diabetes care", "Diabetes care"
    if "dc_name" in latest:
        dc_cap = latest["dc_name"]
        dc_low = dc_cap if "Obesity" in dc_cap else dc_cap[0].lower() + dc_cap[1:]          # 'Diabetes and Obesity care' is written with capitals throughout
        assert engine.count('"Diabetes care sales growth"') == 1
        # the comments and texts first, so that no name put in is replaced again
        engine = '"@DC@"'.join(x.replace("diabetes care", dc_low).replace("Diabetes care", dc_cap) for x in engine.split('"Diabetes care sales growth"'))
        engine = engine.replace("@DC@", DC_SIGNAL.get(dc_cap) or sys.exit(f"{as_of}: the segment name {dc_cap!r} needs its signal name first"))
    bio_low = "biopharmaceuticals"
    if "bio_name" in latest:
        bio_low = latest["bio_name"]
        engine = engine.replace("Biopharmaceuticals growth", BIO_SIGNAL.get(bio_low, f"{bio_low} growth"))
        engine = engine.replace("Biopharmaceuticals", bio_low).replace("biopharmaceuticals", bio_low)

    company = facts["company"]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [pv["source"]] + [x["source"] for x in gs] + [d_["source"], bb["source"]] + [x["source"] for x in splits_in]
    # 'filed' (the 6-K's acceptance, often days after the announcement it carries) stays in the fact sheet: it can be later than AS_OF
    sources = [dict(id=x, **{k: v for k, v in facts["sources"][x].items() if k != "filed"}) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} B shares ({exchange}: {listed}, NOVO-B.CO, Danish kroner) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/NOVO-B.CO/history",
                    "supports": f"close DKK {close:.2f} as traded on AS_OF, 52-week range, realized vol, beta (vs the S&P 500 on the days both trade), "
                                f"the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "sales_b", "sales_pct", "dc_pct", "bio_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp")}
    LATEST.update(eps_q=round(r_["eps_q"] / eps_r, 4), eps_q_prior=round(r_["eps_q_prior"] / eps_r, 4))
    rev = {int(k): v for k, v in h["revenue_dkk_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = (f"{latest['quarter']}: {dc_low} DKK {r_['dc_m']:,.0f}M vs DKK {r_['dc_prior_m']:,.0f}M, {bio_low} DKK {r_['bio_m']:,.0f}M vs "
                f"DKK {r_['bio_prior_m']:,.0f}M, {latest['op_note'] if 'reported:' in latest['op_note'] else 'operating profit'} DKK {r_['opx_m']:,.0f}M vs "
                f"DKK {r_['opx_prior_m']:,.0f}M, profit before income taxes DKK {r_['pbt_m']:,.0f}M vs DKK {r_['pbt_prior_m']:,.0f}M")
    fy_rev = rev[max(rev)] * (1 + sum(g["sales_dkk"]) / 2 / 100)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
NOV Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company}, B shares ({exchange}: {listed}, in Danish kroner)  ·  {dc_cap} and {bio_low}
Generated by retro/build_nov.py from retro/facts/NOV.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "NOV"   # the series key (Novo Nordisk's Xetra symbol)
LISTED_SYMBOL = "{listed}"   # the listing priced
YAHOO_SYMBOL = "{SYMBOL}"   # the price series ({exchange}, Danish kroner); the outcome benchmark stays retro_tool's default
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); health care signals with "
               "Novo Nordisk's rule-T thresholds, from the company announcements and annual reports it filed on Form 6-K")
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
EXCHANGE        = {R(exchange)}   # {listing["note"]}
CURRENT_PRICE   = {close:.2f}   # DKK, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF (Yahoo's usable rows start on {facts["price_window_start"]})
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500 (days both trade)
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {dic({y: round(v, 4) for y, v in eps_hist.items()}, as_of)}   # {h["eps_basis"]}{split_note}
EPS_FIRST_EXCLUDED = ""
REVENUE_HIST  = {dic(rev, as_of)}   # sales, DKK bn
SHARES_HIST   = {dic({y: round(v, 3) for y, v in shares.items()}, as_of)}   # average diluted shares, M, on the AS_OF basis
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {num_lit(h["prev_fy_op_margin"], as_of)}   # the annual report's operating margin, {h["op_margin_note"]}
CHECK_PRETAX_MARGIN = {num_lit(h["check_pretax_margin"], as_of)}   # the annual report's profit before income taxes on sales
TAX_RATE      = {num_lit(h["tax_rate"], as_of)}   # the annual report's income taxes on profit before income taxes
CONS_DIVIDEND = {dividend:.4f}   # {dividend_note} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"
KIND_TEXT     = "A health care company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {dic(LATEST, as_of)}
PREV_SEG        = {R((pv["dc_pct"], pv["quarter"]))}   # the previous print's {dc_low} sales growth
EPP_TODAY_EPS   = {num_lit(eps_now, as_of)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # the outlook's sales growth in local currencies ({g["source"]}, {g["published"]})
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fy_now)}, {R(fy_now + " LC sales outlook")}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {num_lit(round(fy_rev, 4), as_of)}
FY_REVENUE_LABEL = {R(f"the outlook's sales growth as reported, {rng(g['sales_dkk'])}")}
SHARES_DIL_B    = {num_lit(round(shares[max(shares)] / 1000, 5), as_of)}   # {h["fy_label"]}'s average diluted shares, bn
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(f"FY{max(int(y) for y in vintages[-1]['eps_normalized']) % 100:02d} sales by segment, DKK bn")}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}%; {latest['quarter'].split()[0]} {dc_low} {latest['dc_pct']:+.1f}%, {bio_low} {latest['bio_pct']:+.1f}%")}
BALANCE_TEXT    = {R(f"dividend DKK {dividend:.2f} a share for the last full year; {bb['note']} (in BASE as net buyback)")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a dividend of DKK {dividend:.2f} a share for the last full year; {bb['note']} ({bb['source']})")}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live disruption theme covers {sector if "medicine" in sector else "health care"}"
THEME_SUMMARY        = "no theme in the registry is live for {sector} on this date; none has dated evidence"
KEY_TRIGGER_TAIL     = "{dc_cap} is about {dc_share:.0f}% of sales;\\n  the bear needs its growth and the margin to give way together."
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/NOV)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(trading_days(SYMBOL)), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
