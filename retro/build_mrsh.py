#!/usr/bin/env python3
"""Build a Marsh & McLennan Companies point-in-time retrospective.

    python3 retro/build_mrsh.py --weekly 2008-01-01 2009-12-31
    python3 retro/build_mrsh.py 2026-01-16

MRSH is the series and price key. Reports show the listing on the as-of date.
The latest earnings release supplies reported quarterly comparisons. A
fourth-quarter release extends the annual history. Annual filings and 8-K
recasts replace the relevant financials from their eligibility dates.
See retro/generators/mrsh/README.md for the accounting choices.
"""

import argparse
import datetime as dt
import json
import math
from pathlib import Path
from statistics import median

from build_acn import MONTHS, load_series, minus_years, weekly_dates
import retro_tool

RETRO = Path(__file__).resolve().parent
SYMBOL = "MRSH"
FACTS = RETRO / "facts" / "MRSH.json"
ENGINE = RETRO / "templates" / "mrsh_engine.py.tmpl"
OUT = RETRO.parent / "staging" / "retrospective" / SYMBOL


def pct(current, prior):
    return (current / prior - 1) * 100


def operating_margin(row):
    return row["op"] / row["revenue"] * 100


def expense(row):
    return row["revenue"] - row["op"]


def compare(current, prior):
    growth = pct(current["revenue"], prior["revenue"])
    return dict(revenue=growth, risk=pct(current["risk"], prior["risk"]),
                consulting=pct(current["consulting"], prior["consulting"]),
                expense_gap=pct(expense(current), expense(prior)) - growth,
                margin=(operating_margin(current) - operating_margin(prior)) * 100)


def revised(release, as_of):
    """Keep the original earnings date. Apply later comparisons only when public."""
    data = {k: v for k, v in release.items() if k != "restated"}
    for update in release.get("restated", []):
        if update["published"] <= as_of:
            data["current"] = {**data["current"], **update["current"]}
            data["prior"] = {**data["prior"], **update["prior"]}
            data.update(eps_q=update["eps_q"], revised=update["published"], revision_source=update["source"],
                        revision_note=update["note"])
    return data


def rule_t(calibration):
    """The nine measurable year-over-year changes in the pre-start decade."""
    yearly = []
    for year in range(1998, 2007):
        pair = []
        for y in (str(year), str(year - 1)):
            values = calibration["years"][y].copy()
            if year >= 2003:
                values.update(calibration["continuing"][y])
            pair.append(values)
        yearly.append(compare(*pair))
    thresholds = {}
    for key in yearly[0]:
        vals = [row[key] for row in yearly]
        worst, best = (max(vals), min(vals)) if key == "expense_gap" else (min(vals), max(vals))
        mid = median(vals)
        unit = 10 if key == "margin" else 1
        thresholds[key] = tuple(math.floor(val / unit + .5) * unit for val in (2*worst-mid, worst, mid, best))
    return thresholds


def market(as_of, prices, spx, eps, eps_now, current_fy):
    days = sorted(day for day in prices if day <= as_of)
    close = prices[as_of][2]
    year = [day for day in days if day > minus_years(as_of, 1)]
    common = [day for day in year if day in spx]
    returns = [math.log(prices[cur][2] / prices[prev][2]) for prev, cur in zip(common, common[1:])]
    market_returns = [math.log(spx[cur][2] / spx[prev][2]) for prev, cur in zip(common, common[1:])]
    a_mean, m_mean = sum(returns) / len(returns), sum(market_returns) / len(market_returns)
    vol = math.sqrt(sum((value - a_mean) ** 2 for value in returns) / len(returns) * 252)
    beta = (sum((a - a_mean) * (m - m_mean) for a, m in zip(returns, market_returns))
            / sum((m - m_mean) ** 2 for m in market_returns))

    history = {**eps, current_fy: eps_now}
    window = {day: prices[day][2] / history[min(int(day[:4]), current_fy)] for day in days
              if day > minus_years(as_of, 10) and int(day[:4]) >= min(eps)}
    ranked = sorted(window.values())
    positions = {'p5': .05, 'p10': .1, 'p25': .25, 'median': .5, 'p75': .75, 'p90': .9, 'max': 1}
    percentiles = {label: round(ranked[int(fraction * (len(ranked) - 1))], 1)
                   for label, fraction in positions.items()}
    lows = {}
    for day, pe in window.items():
        cal_year = day[:4]
        if cal_year not in lows or pe < lows[cal_year][0]:
            lows[cal_year] = (pe, day)
    duration = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(min(window))).days / 365.25
    local_low = min(year, key=lambda day: prices[day][2])
    return {
        'CURRENT_PRICE': round(close, 2), 'PE_PCTL': percentiles,
        'PE_NOW_PCTL': round(sum(value <= close / eps_now for value in ranked) / len(ranked) * 100),
        'WINDOW_LABEL': '10-yr' if duration > 9.9 else f'{duration:.1f}-yr',
        'YEARLY_MIN_PE': [(calendar_year, round(pe, 1), day) for calendar_year, (pe, day) in lows.items()],
        'VOL_ANNUAL_PCT': round(vol, 3), 'VOL_BETA': round(beta, 2),
        'VOL_52W_LOW': round(min(prices[day][1] for day in year), 2),
        'VOL_52W_HIGH': round(max(prices[day][0] for day in year), 2),
        'REF_LOW': round(prices[local_low][2], 2), 'REF_LOW_LABEL': MONTHS[int(local_low[5:7]) - 1],
    }


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw or as_of < "2008-01-01" or as_of > "2026-12-11":
        raise ValueError(f"{as_of} is outside the covered trading dates")
    calibration = facts["rule_t"]
    if calibration["published"] > as_of:
        raise ValueError("Rule T baseline unavailable")
    annual = max((v for v in facts["history_vintages"] if v["published"] <= as_of), key=lambda v: v["published"])
    prints = [p for p in facts["prints"] if p["published"] <= as_of]
    previous, latest = [revised(p, as_of) for p in prints[-2:]]
    assert 4 * (latest["fy"] - previous["fy"]) + latest["q"] - previous["q"] == 1
    current, prior = latest["current"], latest["prior"]
    signals = compare(current, prior)
    forward = round(signals["revenue"], 1)
    year, years = annual["year"], annual["years"]
    assert year == latest["fy"] - (latest["q"] != 4)
    last = years[str(year)]
    fy = year + 1
    eps = {int(y): x for y, x in annual["eps_normalized"].items()}
    revenue = {int(y): row["revenue"] / 1000 for y, row in years.items()}
    shares = {int(y): row["shares"] for y, row in years.items()}
    margin = operating_margin(last)
    groups = [("Risk and Insurance Services", last["risk"]/1000, None),
              ("Consulting", last["consulting"]/1000, None),
              ("Other and eliminations", (last["revenue"]-last["risk"]-last["consulting"])/1000, None)]
    dividend = max((d for d in facts["dividends"] if d["published"] <= as_of), key=lambda d: d["published"])
    annual_div = round(dividend["quarterly"] * 4, 3)
    listings = [x for x in facts["listings"] if max(x["published"], x["effective"]) <= as_of]
    listed, exchange = (listings[-1]["symbol"], listings[-1]["exchange"]) if listings else ("MMC", "NYSE")

    ids = [row[k] for records in [calibration["years"], calibration["continuing"], years]
           for row in records.values() for k in ("source", "segment_source") if k in row]
    profile = max((x for x in facts["profiles"] if x["published"] <= as_of), key=lambda x: x["published"])
    evidence = [profile["source"], latest["source"]]
    if "revision_source" in latest and latest["revision_source"] not in evidence:
        evidence.append(latest["revision_source"])
    ids += [annual["source"], *annual["eps_sources"].values(), previous["source"], *evidence, dividend["source"]]
    if "revision_source" in previous:
        ids.append(previous["revision_source"])
    if listings:
        ids.append(listings[-1]["source"])
    watch, factors = [], []
    theme_name, trigger = "Disruption theme", "Clients bypass the broker"
    theme_summary = "the filings alone do not establish that investors price substitution"
    if annual["watch"]:
        ids.append(annual["watch"])
        assert annual["watch"] == profile["source"]
        watch = [dict(theme="GENAI", status="Company-acknowledged risk",
                      reason=f"FY{profile['fy']} Form 10-K identifies generative AI as a competitive threat. "
                             "The filing alone does not establish a market discount for substitution.")]
        factors = [("Generative AI tools may increase productivity", .2, .10),
                   ("Generative AI could bring new competitors", -.2, .10)]
        theme_name, trigger = "Generative AI", "Clients replace advisory work with tools"
        theme_summary = "generative AI is on watch following the company's own disclosure"
    why = (f"Insurance placements and consulting fees diversify the business. In {latest['quarter']}, "
           f"Risk and Insurance Services generated ${current['risk']/1000:.3f}B "
           f"and Consulting ${current['consulting']/1000:.3f}B. "
           "Repeat demand for risk advice supports durability, but fees and commissions can fall. "
           f"FY{profile['fy']} Form 10-K, {profile['published']}. {profile['assessment']}")
    revenue_text = "Quarterly comparisons use the earnings release. EPS is diluted, from continuing operations."
    if "revised" in latest:
        revenue_text = (f"FY{latest['fy']} Form 10-K ({latest['revised']}) updates the quarterly comparison. "
                        "Segments and shares come from the release. EPS is diluted, from continuing operations.")
    sources = [dict(id=key, **facts["sources"][key]) for key in sorted(set(ids))]
    if any(s["published"] > as_of for s in sources):
        raise ValueError(f"{as_of}: a selected source is not yet public")
    sources.append(dict(id="Market", title=f"Yahoo Finance daily prices, {listed} and S&P 500", published=as_of,
                        url=f"https://finance.yahoo.com/quote/{SYMBOL}/history/",
                        benchmark_url="https://finance.yahoo.com/quote/%5EGSPC/history/",
                        supports="Daily high, low and close through the as-of date for valuation, range and "
                                 "volatility. Daily S&P 500 closes on matching dates for beta."))
    latest_metrics = dict(
        quarter=latest["quarter"], release=latest["published"], revenue_m=current["revenue"],
        sales_b=current["revenue"]/1000,
        sales_pct=forward, seq_pct=round(pct(current["revenue"], previous["current"]["revenue"]), 1),
        risk_b=current["risk"]/1000, risk_pct=round(signals["risk"], 1),
        consulting_b=current["consulting"]/1000, consulting_pct=round(signals["consulting"], 1),
        margin=round(operating_margin(current), 2), margin_bp=round(signals["margin"], 1),
        expense_pct=round(pct(expense(current), expense(prior)), 1), expense_gap_pp=round(signals["expense_gap"], 1),
        eps_q=latest["eps_q"], eps_q_prior=prior["eps"])
    if "revised" in latest:
        latest_metrics.update(revised=latest["revised"], revision_source=latest["revision_source"],
                              revision_note=latest["revision_note"])
    basis = "issuer-adjusted" if str(year) in annual["eps_sources"] else "GAAP"
    constants = {
        "TICKER": SYMBOL, "LISTED_SYMBOL": listed, "EXCHANGE": exchange, "COMPANY": "Marsh & McLennan Companies, Inc.",
        "AS_OF": as_of, "PRICE_DATE": as_of, "METHODOLOGY": "House v2, retro method r2. Reported segment revenue and operating margin.",
        "SOURCES": sources,
        "PIT_PROFILE": dict(kind="DURABLE", risk=2, theme_watch=watch, evidence=evidence, why=why),
        "REQUIRED_RETURN": .15, "HORIZON_YEARS": 2, "RULE_T": rule_t(calibration),
        **market(as_of, raw, spx, eps, eps[year], fy),
        "EPS_NORM": eps, "REVENUE_HIST": revenue, "SHARES_HIST": shares,
        "FY_E": f"FY{fy}E", "FY_E_S": f"FY{fy % 100:02d}E", "FY_H": f"FY{fy + 2}E", "FY_PREV": f"FY{year % 100:02d}",
        "PREV_FY_MARGIN": margin, "CHECK_OPERATING_MARGIN": margin, "TAX_RATE": last["tax"]/last["pretax"],
        "CONS_DIVIDEND": annual_div, "VOL_DIVIDEND": annual_div, "MARGIN_SIGNAL_NAME": "Operating margin change",
        "LATEST": latest_metrics, "PREV_SALES": (pct(previous["current"]["revenue"], previous["prior"]["revenue"]), previous["quarter"]),
        "EPP_TODAY_EPS": eps[year], "EPS_LABEL": f"FY{year} {basis} diluted EPS from continuing operations carried forward",
        "FWD_GUIDE": (forward, forward), "FWD_GUIDE_LABEL": f"{latest['quarter']} revenue growth",
        "FWD_BASIS_SHORT": "quarterly revenue YoY", "FWD_PERIOD": latest["quarter"],
        "GUIDE_TEXT": "No numeric consolidated guide identified in the filings. Base growth uses the latest reported quarter.",
        "MARGIN_GUIDED": False, "FY_MARGIN_BASE": margin,
        "FY_REVENUE_B": revenue[year] * (1 + forward / 100), "FY_REVENUE_LABEL": "reported quarterly revenue growth",
        "SHARES_DIL_B": current["shares"]/1000, "GROUPS": groups, "GROUPS_BASIS": f"FY{year} segment revenue",
        "NEXT_PRINT": "Next earnings release",
        "SHARE_GAIN_TEXT": "Brokerage and consulting draw on different sources of client demand.",
        "BALANCE_TEXT": "Fixed operating franchise score. Quarterly margin changes enter the dashboard.",
        "REVENUE_TEXT": revenue_text,
        "CAPITAL_RETURN": f"Quarterly dividend of ${dividend['quarterly']:.3f} per share declared {dividend['declared']}, annualized at ${annual_div:.2f}.",
        "THEME_FACTORS": factors, "THEME_SIGNAL_NAME": theme_name, "THEME_SIGNAL_TRIGGER": trigger,
        "THEME_SUMMARY": theme_summary, "KEY_TRIGGER_TAIL": "A simultaneous slowdown puts pressure on margins.",
        "CATALYST_3": f"(3) Consulting demand against {signals['consulting']:+.1f}% revenue growth.",
        "CATALYST_4": f"(4) Cost discipline against a {signals['expense_gap']:+.1f}pp expense growth gap.",
    }
    destination = Path(out) / as_of
    destination.mkdir(parents=True, exist_ok=True)
    heading = f"#!/usr/bin/env python3\n# {listed} retrospective as of {as_of}. Generated by retro/build_mrsh.py.\n\n"
    values = "\n".join(f"{name} = {value!r}" for name, value in constants.items())
    (destination / "model.py").write_text(heading + values + "\n" + engine, encoding="utf-8")
    return latest["quarter"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dates", nargs="*")
    parser.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    parser.add_argument("--facts", type=Path, default=FACTS)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    facts, engine = json.loads(args.facts.read_text()), ENGINE.read_text()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = args.dates
    if args.weekly:
        dates += weekly_dates(*args.weekly, sorted(raw), facts["prints"])
    if not dates:
        parser.error("Supply trading dates or --weekly START END")
    if retro_tool.split_factor(retro_tool.chart(SYMBOL), min(dates)) != 1:
        raise ValueError("Price cache has a new share basis. Reconcile before building.")
    for day in sorted(set(dates)):
        print(day, build(day, facts, raw, spx, engine, args.out))


if __name__ == "__main__":
    main()
