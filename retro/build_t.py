#!/usr/bin/env python3
"""Build a self-contained AT&T point-in-time retrospective.

    python3 retro/build_t.py --weekly 2008-01-01 2009-12-31
    python3 retro/build_t.py 2026-01-16

EDGAR acceptance gates statement vintages, restatements, guidance, and
company disclosures. Cash dividends and the distribution use public action
dates. See retro/generators/t/README.md for price and EPS conventions.
"""

from functools import lru_cache
import argparse
import datetime as dt
import json
import math
from pathlib import Path
from statistics import median

from build_acn import MONTHS, load_series, minus_years, weekly_dates
import retro_tool

RETRO = Path(__file__).resolve().parent
SYMBOL = "T"
FACTS = RETRO / "facts" / "T.json"
ENGINE = RETRO / "templates" / "t_engine.py.tmpl"
OUT = RETRO.parent / "staging" / "retrospective" / SYMBOL


def pct(current, prior):
    return (current / prior - 1) * 100


def operating_margin(row):
    return row["op"] / row["revenue"] * 100


def expense(row):
    return row["revenue"] - row["op"]


def signal_margin(row):
    return row.get("adjusted_margin", operating_margin(row))


def compare(current, prior):
    growth = pct(current["revenue"], prior["revenue"])
    return dict(revenue=growth, service=pct(current["service"], prior["service"]),
                subscribers=pct(current["subscribers"], prior["subscribers"]),
                expense_gap=pct(expense(current), expense(prior)) - growth,
                margin=(signal_margin(current) - signal_margin(prior)) * 100)


def operating_bridge(latest):
    """Reconcile the same filing's dollar changes. Keep segment and group scopes distinct."""
    current, prior = latest["current"], latest["prior"]
    service = current["service"] - prior["service"]
    sales = current["revenue"] - prior["revenue"]
    mix = current["service"] / current["revenue"] * 100
    change = mix - prior["service"] / prior["revenue"] * 100
    lines = []
    svc = (f"U.S. wireless service ${current['service']/1000:.3f}B in {latest['quarter']} "
           f"({pct(current['service'], prior['service']):+.1f}% YoY)")
    subs = (f"{current['subscribers']/1000:.1f}M wireless subscribers "
            f"({pct(current['subscribers'], prior['subscribers']):+.1f}%)")
    if "comparable_growth" in latest:
        # Cingular was not consolidated in the group comparator.
        franchise = (f"Franchise: {svc}, {mix:.1f}% of revenue; {subs}. The year-earlier company did not "
                     "consolidate Cingular, so its revenue mix is not comparable")
        lines.append(f"U.S. wireless service changed by USD {service:+,}M year over year. The year-earlier "
                     "company did not consolidate Cingular, so the revenue comparison spans different businesses.")
    else:
        franchise = f"Franchise: {svc}, {mix:.1f}% of revenue ({round(change, 1) or 0.0:+.1f}pp YoY); {subs}"
        lines.append(f"Revenue change, USD M YoY: U.S. wireless service {service:+,}, "
                     f"all other {sales-service:+,}, total {sales:+,}.")
        if service > 0 and sales < service:
            lines.append("The rest of the business absorbed " +
                         ("all of the wireless service gain." if sales <= 0 else
                          f"{(service-sales)/service:.0%} of the wireless service gain."))
        elif service < 0 and sales > 0:
            lines.append("Growth outside wireless service more than offset its decline.")
    op = current["op"] - prior["op"]
    pretax = current["pretax"] - prior["pretax"]
    lines.append(f"Profit change, USD M YoY: reported operating income {op:+,}, "
                 f"net nonoperating items {pretax-op:+,}, pre-tax income {pretax:+,}.")
    if op * pretax < 0:
        lines.append("Operating and pre-tax income moved in opposite directions.")
    return franchise, lines


def revenue_floor(guide):
    """Only explicit lower bounds. A point estimate can also have equal endpoints.

    A one-sided bound gives no revenue field (the UNP "below 80%" and LOW "tracking ahead of" rules), so BASE
    falls back to the latest quarter's revenue growth. Claude review, 2026-12-21.
    """
    return "revenue_pct" in guide and guide["note"].startswith("Lower bound")


def usd(value):
    """A loss per share in parentheses, as the filings print it."""
    return f"${value:.2f}" if value >= 0 else f"$({-value:.2f})"


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def pct_range(low, high):
    return f"{low:+g}%" if low == high else f"+{low:g}-{high:g}%" if low >= 0 else f"{low:+g}% to {high:+g}%"


def exclusion_note(year, why, years, facts, as_of):
    """State why a year left the EPS history, with the dated figures behind the rule."""
    reported = years[str(year)]["eps"]
    if why.startswith("Pension recast"):
        recast = min(v["published"] for v in facts["history_vintages"] if str(year) in v["excluded"])
        return (f"FY{year} is out of the EPS history: the pension recast published {recast} turned it into a loss "
                f"({usd(reported)}) and AT&T published no adjusted figure for it. Its own trading days leave the "
                "P/E window; earlier years stay in the history.")
    if why.startswith("Tax reform"):
        evidence = next(a for a in facts["adjustments"] if a["fy"] == year and a["published"] <= as_of)
        row = next(r for r in evidence["rows"] if r.startswith("Tax reform"))
        benefit = float(row.split("|")[3].strip().strip("()"))
        return (f"FY{year} is out of the EPS history: its ${benefit:.2f} tax-reform benefit is more than half of its "
                f"{usd(reported)} reported EPS, and AT&T's adjusted EPS also removes amortization.")
    assert why.startswith("Loss year"), why
    return (f"FY{year} is out of the EPS history: a reported loss of {usd(reported)} per share, and AT&T's adjusted "
            "EPS removes recurring amortization.")


def catalyst_lines(facts, as_of, latest, fy, guide, floor, guided, fwd, forward, signals, reported, dividend,
                   annual_div, payout, anchor_year, price):
    """Five dated catalysts, built only from the fact sheet on the as-of date."""
    current = latest["current"]
    quarter, year = latest["q"] % 4 + 1, latest["fy"] + (latest["q"] == 4)
    ago = next((p["published"] for p in facts["prints"] if (p["fy"], p["q"]) == (year - 1, quarter)), None)
    now = f"{forward:+.1f}% YoY in {latest['quarter']}"
    first = f"(1) Q{quarter} FY{year} release" + (f" (a year earlier: {ago})" if ago else "") + ": "
    if guided:
        first += f"revenue against the FY{fy} outlook of {pct_range(*fwd)} ({now})"
    elif floor:
        first += f"revenue against “{guide['quotes'][0]}”, a lower bound only ({now})"
    elif guide.get("withdrawn"):
        first += f"revenue growth ({now}); the FY{fy} outlook was withdrawn on {guide['published']}"
    elif guide.get("adjusted_eps"):
        first += f"revenue growth ({now}); FY{fy} outlook “{guide['quotes'][0]}” (company-adjusted, not the model's EPS basis)"
    elif guide:
        first += f"revenue growth ({now}); the FY{fy} outlook gives no revenue figure (“{guide['quotes'][0]}”)"
    else:
        first += f"revenue growth ({now}); no FY{fy} outlook yet"
    mix = current["service"] / current["revenue"] * 100
    second = (f"(2) U.S. wireless service: ${current['service']/1000:.3f}B in {latest['quarter']}, "
              f"{signals['service']:+.1f}% YoY, {mix:.1f}% of revenue")
    scope = (" (retail wireless)" if latest["fy"] >= 2026 else
             " (excluding connected devices)" if latest["fy"] >= 2024 else "")
    third = (f"(3) Wireless subscribers{scope}: {current['subscribers']/1000:.1f}M, "
             f"{signals['subscribers']:+.1f}% YoY")
    fourth = (f"(4) Costs: operating expenses {pct(expense(current), expense(latest['prior'])):+.1f}% against revenue "
              f"{signals['revenue']:+.1f}% (gap {round(signals['expense_gap'], 1) or 0.0:+.1f}pp); operating margin "
              f"{signal_margin(current):.2f}%, {round(signals['margin']) or 0:+d}bp YoY")
    fifth = (f"(5) Dividend: ${dividend['quarterly']:.4f} a quarter ({dividend['when']} {dividend['declared']}), "
             f"{annual_div / price:.1%} yield at ${price:.2f}, {payout:.0%} of FY{anchor_year} EPS")
    if reported and reported[-1]["kind"] == "agreement":
        deal = reported[-1]
        fifth += f"; the DIRECTV stake sale agreed on {deal['published']} has not been reported closed"
    return [first, second, third, fourth, fifth]


def revised(release, as_of):
    """Keep the original earnings date. Apply later comparisons only when public."""
    data = {k: v for k, v in release.items() if k != "restated"}
    for update in release.get("restated", []):
        if update["published"] <= as_of:
            data["current"] = {**data["current"], **update["current"]}
            data["prior"] = {**data["prior"], **update["prior"]}
            # A change in the accounting basis supersedes the older margin reconciliation.
            for side in ("current", "prior"):
                data[side].pop("adjusted_margin", None)
            data.update(revised=update["published"], revision_source=update["source"],
                        revision_note=update["note"])
    return data


def rule_t(calibration):
    """Same-filing comparisons. Wireless service has a shorter pre-start history."""
    yearly = []
    for change in calibration["changes"].values():
        pair = [{k: row[which] for k, row in change.items()} for which in ("now", "prior")]
        current, prior = pair
        growth = pct(current["revenue"], prior["revenue"])
        values = dict(revenue=growth, subscribers=pct(current["subscribers"], prior["subscribers"]),
                      expense_gap=pct(expense(current), expense(prior)) - growth,
                      margin=(operating_margin(current) - operating_margin(prior)) * 100)
        if "service" in change:
            values.update(service=pct(current["service"], prior["service"]))
        yearly.append(values)
    thresholds = {}
    for key in yearly[-1]:
        vals = [row[key] for row in yearly if key in row]
        worst, best = (max(vals), min(vals)) if key == "expense_gap" else (min(vals), max(vals))
        mid = median(vals)
        unit = 10 if key == "margin" else 1
        thresholds[key] = tuple(math.floor(val / unit + .5) * unit for val in (2*worst-mid, worst, mid, best))
    return thresholds


@lru_cache(maxsize=1)
def prices_chart():
    return retro_tool.chart(SYMBOL)


def scales(as_of, facts):
    # Undo future Yahoo adjustments on the whole as-of series. After the
    # distribution, preserve actual price / actual EPS for old P/E observations.
    # Return and range data stay on one consistent, distribution-adjusted basis.
    factor = retro_tool.split_factor(prices_chart(), as_of)
    actions = [d for d in facts["distributions"] if max(d["published"], d["effective"]) <= as_of]
    return factor, actions


def perimeter(annual, facts, actions):
    """Owner decision 6 (2026-12-22), one perimeter for each P/E reading: the fiscal years whose EPS figure was first
    published on or after a distribution. AT&T reports WarnerMedia as discontinued from then on, so those figures
    exclude the distributed business, and a pre-distribution day that uses one keeps the distribution-adjusted price."""
    published = {y: facts["sources"][s]["published"] for y, s in annual["eps_sources"].items()}
    return frozenset((event["effective"], int(y)) for event in actions for y, day in published.items()
                     if day >= event["effective"])


def market(as_of, prices, spx, eps, eps_now, current_fy, factor, actions, post=frozenset()):
    days = sorted(day for day in prices if day <= as_of)
    close = prices[as_of][2] * factor
    year = [day for day in days if day > minus_years(as_of, 1)]
    common = [day for day in year if day in spx]
    returns = [math.log(prices[cur][2] / prices[prev][2]) for prev, cur in zip(common, common[1:])]
    market_returns = [math.log(spx[cur][2] / spx[prev][2]) for prev, cur in zip(common, common[1:])]
    a_mean, m_mean = sum(returns) / len(returns), sum(market_returns) / len(market_returns)
    vol = math.sqrt(sum((value - a_mean) ** 2 for value in returns) / len(returns) * 252)
    beta = (sum((a - a_mean) * (m - m_mean) for a, m in zip(returns, market_returns))
            / sum((m - m_mean) ** 2 for m in market_returns))

    history = {**eps, current_fy: eps_now}

    window = {}
    cutoff = minus_years(as_of, 10)
    anchor_year = max(eps)
    for day in days:
        fy = min(int(day[:4]), current_fy)
        year_eps = history.get(fy)
        if day > cutoff and year_eps:
            basis = factor
            for event in actions:
                # A pre-distribution price includes the distributed business: restore it to as traded unless that
                # day's EPS already excludes the business (the current year uses the anchor year's figure).
                if day < event["effective"] and (event["effective"], anchor_year if fy == current_fy else fy) not in post:
                    basis *= event["yahoo_factor"]
            window[day] = prices[day][2] * basis / year_eps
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
        'WINDOW_LABEL': ('10-yr' if duration > 9.9 else f'{duration:.1f}-yr') +
                        "".join(f" ex-FY{y%100:02d}" for y in range(min(eps), current_fy) if y not in eps),
        'YEARLY_MIN_PE': [(calendar_year, round(pe, 1), day) for calendar_year, (pe, day) in lows.items()],
        'VOL_ANNUAL_PCT': round(vol, 3), 'VOL_BETA': round(beta, 2),
        'VOL_52W_LOW': round(factor * min(prices[day][1] for day in year), 2),
        'VOL_52W_HIGH': round(factor * max(prices[day][0] for day in year), 2),
        'REF_LOW': round(factor * prices[local_low][2], 2), 'REF_LOW_LABEL': MONTHS[int(local_low[5:7]) - 1],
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
    franchise, bridge = operating_bridge(latest)
    forward = round(signals["revenue"], 1)
    year, years = annual["year"], annual["years"]
    assert year == latest["fy"] - (latest["q"] != 4)
    last = years[str(year)]
    fy = year + 1
    eps = {int(y): x for y, x in annual["eps_normalized"].items()}
    revenue = {int(y): row["revenue"] / 1000 for y, row in years.items()}
    shares = {int(y): row["shares"] for y, row in years.items()}
    margin = operating_margin(last)
    # Two lines, not reported segments: the fact sheet carries U.S. wireless service and total revenue only.
    other_now, other_prior = current["revenue"] - current["service"], prior["revenue"] - prior["service"]
    same_scope = "comparable_growth" not in latest
    groups = [("U.S. wireless service", current["service"]/1000,
               round(signals["service"], 1) if same_scope else None),
              ("All other revenue", other_now/1000,
               round(pct(other_now, other_prior), 1) if same_scope else None)]
    dividend = max((d for d in facts["dividends"] if d["published"] <= as_of), key=lambda d: d["published"])
    annual_div = round(dividend["quarterly"] * 4, 4)
    factor, actions = scales(as_of, facts)
    reported = [e for e in facts["events"] if e["published"] <= as_of]
    ids = [row["source"] for change in calibration["changes"].values() for row in change.values()]
    ids += [*annual["sources"], annual["source"], dividend["source"], previous["source"]]
    if "declaration_source" in dividend:
        ids.append(dividend["declaration_source"])
    if "revision_source" in previous:
        ids.append(previous["revision_source"])
    profile = max((x for x in facts["profiles"] if x["published"] <= as_of), key=lambda x: x["published"])
    evidence = [profile["source"], latest["source"], *(e["source"] for e in reported)]
    if "revision_source" in latest:
        evidence.append(latest["revision_source"])
    ids.extend(evidence)
    adjusted = next((a for a in facts["adjustments"] if a["published"]<=as_of and a["fy"]==year
                     and "adjusted_margin" in a and annual["kind"]!="8-K"), None)
    if adjusted:
        ids.append(adjusted["margin_source"])
    watch = []
    theme_name, trigger = "Disruption theme: none live", "No live disruption theme"
    theme_summary = "legacy line losses and wireless competition remain operating risks"
    event = reported[-1] if reported else None
    if event and event["kind"] != "sold" and as_of >= "2015-08-04":
        mode = "Direct exposure through pay TV" if event["kind"] in ("video", "media") else "Equity exposure via DIRECTV"
        status = "Company-acknowledged risk" if 2015 <= profile["fy"] <= 2021 else "Industry exposure"
        watch = [dict(theme="STREAMING", status=status,
                      reason=f"{mode}: streaming can divert video subscriptions and programming revenue.")]
        theme_name, trigger = "Streaming", "Subscribers leave pay TV"
        theme_summary = "streaming competition is on watch"
    # The theme pair of the Claude series (+0.20 x 10%, -0.20 x 10%, net 0): only on dates where the fact sheet already
    # quotes both sides. Risk: the 10-K's streaming wording (FY2015-FY2021 10-Ks). Opportunity: the Time Warner content,
    # owned from the 2018-06-18 8-K until the WarnerMedia separation. Other watch dates carry no pair.
    theme_factors = []
    media = next((e for e in reported if e["kind"] == "media"), None)
    if watch and 2015 <= profile["fy"] <= 2021 and media and not any(e["kind"] == "separation" for e in reported):
        theme_factors = [(f"Content: {media['note'][:1].lower()}{media['note'][1:-1]} "
                          f"(8-K, {media['published']}: “{media['quotes'][1]}”)", 0.2, 0.10),
                         (f"Streaming competition (FY{profile['fy']} 10-K, {profile['published']}): “{profile['quote']}”",
                          -0.2, 0.10)]
    why = (f"Network subscriptions support recurring sales: U.S. wireless service brought in "
           f"${current['service']/1000:.3f}B in {latest['quarter']}. "
           f"FY{profile['fy']} 10-K ({profile['published']}) on competition: “{profile['quote']}”.")
    if event:
        why += " " + event["note"]

    revenue_notes = []
    if "comparable_growth" in latest:
        ids.append(latest["comparable_source"])
        revenue_notes.append(f"Acquisitions inflate reported growth. With BellSouth and Cingular in both periods, "
                             f"AT&T reports pro forma growth of {latest['comparable_growth']:.1f}%.")
    if latest["fy"] >= 2026:
        revenue_notes.append("Subscriber growth is retail wireless.")
    elif latest["fy"] >= 2024:
        revenue_notes.append("The subscriber count excludes connected devices.")
    if actions and (latest["fy"], latest["q"]) == (2022, 1):
        original = prints[-1]["current"]["revenue"] / 1000
        revenue_notes.append(f"Headline revenue was USD {original:.3f}B, WarnerMedia included; the figures above are "
                             "continuing operations.")
    if "adjusted_margin" in current or "adjusted_margin" in prior:
        revenue_notes.append(f"The operating margin excludes the items AT&T identifies (reported: "
                             f"{operating_margin(current):.2f}% vs {operating_margin(prior):.2f}%); "
                             "expense growth is as reported.")
    revenue_text = " ".join(revenue_notes)
    guide = max((g for g in facts["guidance"] if g["fy"] == fy and g["published"] <= as_of),
                key=lambda g: g["published"], default={})
    floor = revenue_floor(guide)
    guided = "revenue_pct" in guide and not floor
    fwd = tuple(guide["revenue_pct"]) if guided else (forward, forward)
    label = f"FY{fy} revenue outlook" if guided else f"{latest['quarter']} revenue growth"
    guide_text = ""
    if guide:
        ids.append(guide["source"])
        if "base_source" in guide:
            ids.append(guide["base_source"])
        if guide.get("withdrawn"):
            guide_text = f"FY{fy} outlook withdrawn ({guide['published']}). "
        else:
            guide_text = f"FY{fy} outlook ({guide['published']}): “{guide['quotes'][0]}”. "
            if guide.get("adjusted_eps") and "EPS" not in guide["quotes"][0]:
                guide_text += ("Adjusted EPS target " + " to ".join(f"${x:.2f}" for x in guide["adjusted_eps"])
                               + ". ")
            if guide["note"] and not floor:
                guide_text += guide["note"] + " "
            if "adjusted_eps" in guide or "adjusted_margin_pct" in guide:
                guide_text += "Adjusted targets are on a different basis from reported EPS and are not model inputs. "
    if floor:
        guide_text += (f"A lower bound alone gives no revenue figure, so BASE takes {latest['quarter']} revenue growth "
                       f"({forward:+.1f}%).")
    elif guided:
        guide_text += "BASE takes the revenue outlook."
    else:
        guide_text += f"No revenue figure, so BASE takes {latest['quarter']} revenue growth ({forward:+.1f}%)."
    base = (guide.get("base_m", last["revenue"]) if guided else last["revenue"]) / 1000
    impact = (guide.get("impact_m", 0) if guided else 0) / 1000
    anchor_year = max(eps)
    basis = "company-adjusted" if eps[anchor_year] != years[str(anchor_year)]["eps"] else "reported"
    eps_label = f"FY{anchor_year} {basis} diluted EPS carried forward"
    if basis == "company-adjusted":
        eps_label += f"; reported {usd(years[str(anchor_year)]['eps'])}"
    eps_notes = [exclusion_note(int(y), why_ex, years, facts, as_of) for y, why_ex in annual["excluded"].items()]
    if adjusted:
        margin = adjusted["adjusted_margin"]
    # Display-only EPS check, on the anchor year's own basis: pre-tax margin and tax rate of the year that anchors EPS.
    check_row = years[str(anchor_year)]
    nonoperating = (check_row["pretax"] - check_row["op"]) / check_row["revenue"] * 100
    check_adjusted = next((a for a in facts["adjustments"] if a["published"] <= as_of and a["fy"] == anchor_year
                           and "adjusted_margin" in a), None) if basis == "company-adjusted" else None
    check_tax = check_row["tax"] / check_row["pretax"] if check_row["pretax"] else -1.0
    if check_adjusted:
        check_margin = check_adjusted["adjusted_margin"] + nonoperating
        check_note = (f"Check inputs are FY{anchor_year}'s: company-adjusted operating margin "
                      f"{check_adjusted['adjusted_margin']:.1f}% plus reported net nonoperating items "
                      f"({nonoperating:+.1f}% of revenue), and a {check_tax:.1%} tax rate.")
    else:
        check_margin = check_row["pretax"] / check_row["revenue"] * 100
        check_note = f"Check inputs are FY{anchor_year}'s reported pre-tax margin and tax rate."
    post = perimeter(annual, facts, actions)
    if actions:
        moved = sorted({year for _, year in post})
        eps_notes.append("P/E readings before 2022-04-11 use the price as traded, which included WarnerMedia" +
                         (f", except where that year's EPS already excludes it (FY{moved[0]} on): those use the "
                          "distribution-adjusted price, so each reading keeps one business scope. " if moved
                          else "; the EPS history still includes WarnerMedia. ") +
                         "Range and volatility use distribution-adjusted prices.")
    sources = [dict(id=key, **facts["sources"][key]) for key in sorted(set(ids))]
    if any(s["published"] > as_of for s in sources):
        raise ValueError(f"{as_of}: a selected source is not yet public")
    sources.append(dict(id="Market", title="Yahoo Finance daily prices, T and S&P 500", published=as_of,
                        url="https://finance.yahoo.com/quote/T/history/",
                        benchmark_url="https://finance.yahoo.com/quote/%5EGSPC/history/",
                        supports="Daily high, low and close through the as-of date for valuation, range and "
                                 "volatility. Daily S&P 500 closes on matching dates for beta."))
    latest_metrics = dict(
        quarter=latest["quarter"], release=latest["published"], revenue_m=current["revenue"],
        sales_b=current["revenue"]/1000,
        sales_pct=forward, seq_pct=round(pct(current["revenue"], previous["current"]["revenue"]), 1),
        service_b=current["service"]/1000, service_pct=round(signals["service"], 1),
        subscribers_m=current["subscribers"]/1000, subscribers_pct=round(signals["subscribers"], 1),
        margin=round(signal_margin(current), 2), margin_bp=round(signals["margin"], 1),
        expense_pct=round(pct(expense(current), expense(prior)), 1), expense_gap_pp=round(signals["expense_gap"], 1),
        eps_q=current["eps"], eps_q_prior=prior["eps"])
    if "revised" in latest:
        latest_metrics.update(revised=latest["revised"], revision_source=latest["revision_source"],
                              revision_note=latest["revision_note"])
    mkt = market(as_of, raw, spx, eps, eps[anchor_year], fy, factor, actions, post)
    payout = annual_div / eps[anchor_year]
    for item in watch:
        item["reason"] += (f" At {mkt['CURRENT_PRICE'] / eps[anchor_year]:.1f}x FY{anchor_year} EPS the stock sits at the "
                           f"{ordinal(mkt['PE_NOW_PCTL'])} percentile of its own P/E range; no dated evidence ties that to streaming.")
    balance = (f"Dividend: ${annual_div:.2f} a year, {payout:.1%} of FY{anchor_year} EPS ({usd(eps[anchor_year])})"
               + ("; more than the carried earnings" if payout > 1 else ""))
    catalysts = catalyst_lines(facts, as_of, latest, fy, guide, floor, guided, fwd, forward, signals, reported,
                               dividend, annual_div, payout, anchor_year, mkt["CURRENT_PRICE"])
    constants = {
        "TICKER": SYMBOL, "LISTED_SYMBOL": SYMBOL, "EXCHANGE": "NYSE", "COMPANY": "AT&T Inc.",
        "AS_OF": as_of, "PRICE_DATE": as_of, "METHODOLOGY": "House v2, retro method r2. Domestic wireless and consolidated financials.",
        "SOURCES": sources,
        "PIT_PROFILE": dict(kind="DURABLE", risk=2, theme_watch=watch, evidence=evidence, why=why),
        "REQUIRED_RETURN": .15, "HORIZON_YEARS": 2, "RULE_T": rule_t(calibration),
        **mkt,
        "EPS_NORM": eps, "REVENUE_HIST": revenue, "SHARES_HIST": shares,
        "FY_E": f"FY{fy}E", "FY_E_S": f"FY{fy % 100:02d}E", "FY_H": f"FY{fy + 2}E", "FY_PREV": f"FY{year % 100:02d}",
        "PREV_FY_MARGIN": margin, "CHECK_PRETAX_MARGIN": check_margin, "TAX_RATE": check_tax,
        "CHECK_YEAR": anchor_year, "CHECK_NOTE": check_note,
        "CONS_DIVIDEND": annual_div, "VOL_DIVIDEND": annual_div, "MARGIN_SIGNAL_NAME": "Operating margin change",
        "LATEST": latest_metrics, "PREV_SALES": (pct(previous["current"]["revenue"], previous["prior"]["revenue"]), previous["quarter"]),
        "EPP_TODAY_EPS": eps[anchor_year], "EPS_LABEL": eps_label, "EPS_NOTES": eps_notes,
        "EPS_BASIS": f"FY{anchor_year} {basis} EPS",
        "FWD_GUIDE": fwd, "FWD_GUIDE_LABEL": label, "FWD_BASIS_SHORT": "FY guide" if guided else "quarterly revenue YoY",
        "FWD_PERIOD": f"FY{fy}" if guided else latest["quarter"], "GUIDE_TEXT": guide_text,
        "MARGIN_GUIDED": False, "FY_MARGIN_BASE": margin,
        "FY_REVENUE_B": base * (1 + sum(fwd) / 200) + impact, "FY_REVENUE_LABEL": label,
        "BRIDGE_BASE": base, "BRIDGE_IMPACT": impact,
        "SHARES_DIL_B": current["shares"]/1000, "GROUPS": groups, "GROUPS_BASIS": latest["quarter"],
        "OPERATING_BRIDGE": bridge,
        "SHARE_GAIN_TEXT": franchise,
        "BALANCE_TEXT": balance,
        "REVENUE_TEXT": revenue_text,
        "THEME_FACTORS": theme_factors, "THEME_SIGNAL_NAME": theme_name, "THEME_SIGNAL_TRIGGER": trigger,
        "THEME_SUMMARY": theme_summary,
        "CATALYSTS": catalysts,
    }
    destination = Path(out) / as_of
    destination.mkdir(parents=True, exist_ok=True)
    heading = f"#!/usr/bin/env python3\n# {SYMBOL} retrospective as of {as_of}. Generated by retro/build_t.py.\n\n"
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
    for day in sorted(set(dates)):
        print(day, build(day, facts, raw, spx, engine, args.out))


if __name__ == "__main__":
    main()
