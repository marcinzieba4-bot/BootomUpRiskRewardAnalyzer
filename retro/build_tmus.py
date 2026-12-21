#!/usr/bin/env python3
"""Build a T-Mobile US retrospective from the dated issuer ledger and Yahoo caches.

    python3 retro/build_tmus.py --weekly 2014-01-06 2017-12-29
    python3 retro/build_tmus.py 2016-02-18

No MetroPCS price enters a statistic. See retro/generators/tmus/README.md
for the valuation gate, normalization, Rule T and event review.
"""
import argparse
from datetime import date, datetime
import json
import math
from pathlib import Path
import re
from statistics import median

from build_acn import MONTHS, load_series, minus_years, weekly_dates
import retro_tool

RETRO = Path(__file__).resolve().parent
SYMBOL = "TMUS"
FACTS = RETRO / "facts" / "TMUS.json"
ENGINE = RETRO / "templates" / "tmus_engine.py.tmpl"
OUT = RETRO.parent / "staging" / "retrospective" / SYMBOL


def pct(a, b):
    return (a/b-1)*100


def usd(v):
    return f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"


def cite(facts, sid):
    """Name a filing as a reader would, with its point-in-time date."""
    published = facts["sources"][sid]["published"]
    if re.fullmatch(r"R\d{4}Q[1-4]", sid):
        return f"Q{sid[-1]} {sid[1:5]} release, {published}"
    if re.fullmatch(r"K\d{4}", sid):
        return f"FY{sid[1:]} 10-K, {published}"
    return f"filing of {published}"


# Display wording for the dated events. The facts, quotes and dates stay in the ledger.
EVENT_TEXT = {
    "Deal": "The Sprint merger agreement ({published}) is pending. Its pro forma estimates describe a combined "
            "business; the reported results cover T-Mobile alone.",
    "Sprint": "The Sprint merger closed and T-Mobile withdrew its standalone guidance ({published}). The latest "
              "reported quarter still excludes Sprint.",
    "Update": "A June update ({published}) revised customer and cost expectations and kept the EBITDA range.",
    "Synergies": "Multi-year service revenue targets ({published}) are not a current-year guide and are not used.",
    "Plan": "The capital markets update ({published}) set multi-year service revenue targets. They are not a "
            "current-year guide and are not used.",
    "Cellular": "The UScellular asset purchase closed after the quarter, as reported on {published}. The latest "
                "results exclude it.",
    "UScellular": "The September estimates for UScellular ({published}) cover only the acquired business.",
    "Service": "Capital markets update ({published}): “{quote}.” The target excludes equipment and other revenue.",
    "Reaffirm": "The company reiterated its guidance ({published}).",
}
# What the published adjusted EPS leaves out, in the release's own terms.
ADJUSTED_TEXT = {2017: "tax-reform and other net tax benefits, spectrum gains and hurricane impacts"}


def compare(now, prior):
    """Use matched rows. Churn is monthly percent. Service costs exclude depreciation."""
    data = dict(sales_pct=pct(now["revenue"], prior["revenue"]),
                service_pct=pct(now["service"], prior["service"]),
                margin_bp=(now["op"]/now["revenue"] - prior["op"]/prior["revenue"]) * 10000)
    if "service_cost" in now and "service_cost" in prior:
        data["cost_bp"] = (now["service_cost"]/now["service"] - prior["service_cost"]/prior["service"]) * 10000
    if "phone_churn" in now and "phone_churn" in prior:
        data["churn_bp"] = (now["phone_churn"] - prior["phone_churn"]) * 100
    return data


def rule_t(calibration):
    values = {}
    years = calibration["years"]
    for y in sorted(years)[1:]:
        pair = compare(years[y], years[str(int(y)-1)])
        for k, value in pair.items():
            values.setdefault(k, []).append(value)
    thresholds = {}
    for key, series in values.items():
        assert len(series) >= 2
        descending = key in ("cost_bp", "churn_bp")
        worst, best = (max(series), min(series)) if descending else (min(series), max(series))
        mid = median(series)
        unit = 10 if key.endswith("_bp") else 1
        thresholds[key] = tuple(math.floor(val / unit + .5) * unit for val in (2*worst-mid, worst, mid, best))
    return thresholds


def market(as_of, prices, spx, eps, fy, *, current_eps=None):
    """Keep annual EPS history fixed when testing an alternative current P/E."""
    now = prices[as_of][2]
    first = minus_years(as_of, 10)
    dates = sorted(d for d in prices if first < d <= as_of and int(d[:4]) >= min(eps))
    last_year = [d for d in dates if d > minus_years(as_of, 1)]
    common = [d for d in last_year if d in spx]
    def returns(data):
        return [math.log(data[b][2]/data[a][2]) for a, b in zip(common, common[1:])]
    stock, index = returns(prices), returns(spx)
    mu, benchmark = sum(stock)/len(stock), sum(index)/len(index)
    vol = math.sqrt(sum((x-mu)**2 for x in stock) / len(stock) * 252)
    beta = sum((x-mu)*(y-benchmark) for x, y in zip(stock, index)) / sum((y-benchmark)**2 for y in index)
    anchor = eps[max(eps)] if current_eps is None else current_eps
    pe, omitted = {}, set()
    for d in dates:
        y = int(d[:4])
        if y >= fy:
            pe[d] = prices[d][2]/anchor
        elif y in eps:
            pe[d] = prices[d][2]/eps[y]
        else:
            omitted.add(y)
    ranked = sorted(pe.values())
    pctls = dict(p5=.05, p10=.10, p25=.25, median=.50, p75=.75, p90=.90, max=1)
    lows = {}
    for d, val in pe.items():
        if d[:4] not in lows or val < lows[d[:4]][0]:
            lows[d[:4]] = val, d
    duration = (date.fromisoformat(as_of) - date.fromisoformat(min(pe))).days/365.25
    label = "10-yr" if duration > 9.9 else f"{duration:.1f}-yr"
    low = min(last_year, key=lambda d: prices[d][2])
    return dict(CURRENT_PRICE=round(now, 2),
                PE_PCTL={k: round(ranked[int(x*(len(ranked)-1))], 1) for k, x in pctls.items()},
                PE_NOW_PCTL=round(sum(x <= now/anchor for x in ranked)/len(ranked)*100),
                WINDOW_LABEL=label + "".join(f" ex-FY{y%100:02d}" for y in sorted(omitted)),
                PE_WINDOW_START=min(pe), PE_OBSERVATIONS=len(ranked),
                YEARLY_MIN_PE=[(k, round(v, 1), d) for k, (v, d) in lows.items()],
                VOL_ANNUAL_PCT=round(vol, 3), VOL_BETA=round(beta, 2),
                VOL_52W_LOW=round(min(prices[d][1] for d in last_year), 2),
                VOL_52W_HIGH=round(max(prices[d][0] for d in last_year), 2),
                REF_LOW=round(prices[low][2], 2), REF_LOW_LABEL=MONTHS[int(low[5:7])-1])


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw or as_of > "2026-12-11":
        raise ValueError(f"{as_of} is outside covered trading dates")
    if as_of < facts["first_eligible"]:
        raise ValueError(f"{as_of} predates the first qualifying annual earnings of TMUS")
    def visible(category):
        return [row for row in facts[category] if row["published"] <= as_of]
    cal = facts["rule_t"]
    assert cal["published"] <= as_of
    listed = [r for r in visible("listings") if r["effective"] <= as_of]
    annual, profile = visible("history_vintages")[-1], visible("profiles")[-1]
    prints = visible("prints")[-4:]
    previous, latest = prints[-2:]
    assert all(4*(b["fy"]-a["fy"]) + b["q"]-a["q"] == 1 for a, b in zip(prints, prints[1:]))
    year = annual["year"]
    assert year == latest["fy"]-(latest["q"] != 4)
    fy = year + 1
    history = {int(y): row for y, row in annual["fiscal_years"].items()}
    assert max(history) == year and 1 <= len(history) <= 10
    last = history[year]
    revenue = {y: x["revenue"]/1000 for y, x in history.items()}
    shares = {y: x["shares"] for y, x in history.items()}
    reported = {y: x["diluted_eps"] for y, x in history.items()}
    tests = {x["fy"]: x for x in visible("normalization") if x["fy"] in history}
    eps = {y: tests[y].get("adjusted_eps", e) for y, e in reported.items() if not tests[y]["exclude"]}
    assert eps and min(eps.values()) > 0
    assert min(history) >= int(listed[0]["effective"][:4])
    fields = market(as_of, raw, spx, eps, fy)
    anchor = max(eps)
    explanation = "issuer-adjusted" if "adjusted_eps" in tests[anchor] else "GAAP continuing"
    eps_label = f"FY{anchor} {explanation} diluted EPS carried forward"
    notes = []
    for y, x in tests.items():
        if "adjusted_eps" in x:
            notes.append(f"FY{y} EPS is the company's {usd(eps[y])} excluding {ADJUSTED_TEXT[y]} "
                         f"({cite(facts, x['source'])}). GAAP diluted EPS was {usd(reported[y])}.")
        elif x["exclude"]:
            label, charge = max(x["listed_pretax_m"].items(), key=lambda kv: kv[1])
            label = re.sub(r"\s*\(\d+\)", "", label).lower()
            notes.append(f"FY{y} is left out of the EPS history and the P/E window. Its {label} of ${charge:,}M "
                         f"exceeded pretax income of ${x['pretax']:,}M, and the company published no full-year EPS "
                         f"excluding them ({cite(facts, x['source'])}). GAAP diluted EPS was {usd(reported[y])}.")
    groups = []
    for name, key in [("Service", "service"), ("Equipment", "equipment"), ("Other", "other")]:
        prior = history.get(year-1)
        groups.append((name, last[key]/1000, pct(last[key], prior[key]) if prior else None))

    cur, prior = latest["current"], latest["prior"]
    # Display checks use the same comparative columns as the scored signals.
    # Quarterly EPS is a sum of the originally released per-share amounts.
    eps_quarters = [(r["quarter"], r["current"]["diluted_eps"]) for r in prints]
    mix = {k: cur[k] - prior[k] for k in ("service", "equipment", "other")}
    mix.update(sales_change=cur["revenue"]-prior["revenue"],
               service_cost_change=cur["service_cost"]-prior["service_cost"],
               prior_shares=prior["shares"], current_shares=cur["shares"],
               sales_per_share=pct(cur["revenue"]/cur["shares"], prior["revenue"]/prior["shares"]),
               share_change=pct(cur["shares"], prior["shares"]))
    observations = {k: round(v, 2) for k, v in compare(cur, prior).items()}
    observations.setdefault("churn_bp", None)
    if observations["churn_bp"] is None:
        delta = (cur["account_churn"]-prior["account_churn"])*100
        first = next(p["quarter"] for p in visible("prints") if "phone_churn" not in p["current"])
        churn_short = (f"postpaid account churn {cur['account_churn']:.2f}% a month ({delta:+.0f} bp YoY); "
                       "phone churn is no longer reported")
        churn = (f"Postpaid account churn was {cur['account_churn']:.2f}% a month against {prior['account_churn']:.2f}% "
                 f"a year earlier ({delta:+.0f} bp). From the {first} release the company reports account churn "
                 "instead of phone churn. The phone churn signal therefore has no reading and scores BASE.")
    else:
        churn_short = f"postpaid phone churn {cur['phone_churn']:.2f}% a month ({observations['churn_bp']:+.0f} bp YoY)"
        churn = (f"Postpaid phone churn was {cur['phone_churn']:.2f}% a month against {prior['phone_churn']:.2f}% "
                 f"a year earlier ({observations['churn_bp']:+.0f} bp).")
    print_data = dict(quarter=latest["quarter"], release=latest["published"], **observations,
                      sales_b=cur["revenue"]/1000, service_b=cur["service"]/1000,
                      seq_pct=round(pct(cur["revenue"], previous["current"]["revenue"]), 2),
                      margin=round(cur["op"]/cur["revenue"]*100, 2),
                      service_cost=round(cur["service_cost"]/cur["service"]*100, 2),
                      eps_q=cur["diluted_eps"], eps_q_prior=prior["diluted_eps"])
    forward = observations["sales_pct"]
    ids = set(cal["sources"]) | {profile["source"], annual["source"]}
    ids.update(r["source"] for r in (prints if len(prints) == 4 else prints[-2:]))
    for group in (listed, history.values(), tests.values()):
        ids.update(x["source"] for x in group)

    events = {x["source"]: x for x in visible("events")}
    # The Sprint closing 8-K is dated the first day of the first combined quarter.
    scope_change = ""
    if "Sprint" in events:
        closing = date.fromisoformat(events["Sprint"]["published"])
        gap = (latest["fy"] - closing.year)*4 + latest["q"] - ((closing.month - 1)//3 + 1)
        if 0 <= gap < 4:
            ids.add("Sprint")
            scope_change = "Sprint"
    guide = latest["outlook"]
    lo, hi = guide["range_b"]
    if "Sprint" in events and latest["published"] < events["Sprint"]["published"]:
        outlook = ""
        outlook_short = "no company outlook in force since the Sprint closing withdrew standalone guidance"
    else:
        period = guide["period"].strip("'")
        outlook = f"{period} {guide['metric']} ${lo:g}B to ${hi:g}B"
        outlook_short = f"company outlook {outlook}"
        outlook = f"Company outlook ({cite(facts, latest['source'])}): {outlook}. "
    display = ""
    for event in events.values():
        pending = event["source"] == "Deal" and "Sprint" not in events
        if event["published"] >= latest["published"] or event["source"] == "Service" or pending:
            ids.add(event["source"])
            display += EVENT_TEXT[event["source"]].format(published=event["published"], quote=event["quote"]) + " "
    for row in visible("accounting"):
        if latest["fy"] == int(row["published"][:4]):
            notes.append(row["note"])
            ids.add(row["source"])
    if "Sprint" in events and latest["fy"] == 2020 and latest["q"] == 1:
        ids.add("Sprint")
        notes.append("The Sprint merger closed April 1, after the quarter. These results still exclude Sprint.")
    if "Sprint" in events and latest["fy"] == 2021 and latest["q"] == 1:
        ids.add("Sprint")      # the Sprint flat-sales line below states the one-sided comparison
    if "UScellular" in events and (latest["fy"], latest["q"]) in ((2025, 3), (2025, 4), (2026, 1), (2026, 2), (2026, 3)):
        ids.update(("Cellular", "UScellular"))
        notes.append("UScellular entered in August 2025. Revenue growth includes the change in scope.")

    dividends = visible("dividends")
    annual_div = 0.
    capital = ["no common dividend"]
    if dividends:
        d = dividends[-1]
        ids.add(d["source"])
        annual_div = round(4*d["quarterly"], 2)
        capital = [f"dividend ${d['quarterly']:.2f} a quarter, declared {d['declared']}"]
    programs = visible("buybacks")
    program = None
    if programs:
        b = programs[-1]
        through = datetime.strptime(b["quotes"]["through"], "%B %d, %Y").date().isoformat()
        if through >= as_of and not (b["source"] == "R2018Q1" and "Sprint" in events):
            ids.add(b["source"])
            program = f"{b['purpose'][0].lower()}{b['purpose'][1:]} (up to ${b['cap_b']:g}B)"
    capital.append(program or "no repurchase authorization in force")
    capital.append(f"diluted shares {mix['share_change']:+.1f}% YoY in {latest['quarter']}")
    capital = "; ".join(capital)

    share = cur["service"]/cur["revenue"]*100
    risks = (f"FY{profile['fy']} 10-K ({profile['published']}) risk factors: “{profile['quote']}” "
             f"“{profile['debt_quote']}”")
    why = f"Service was {share:.1f}% of {latest['quarter']} revenue. {risks}"
    below = cur["pretax"] - cur["op"]
    balance = (f"Financing cost, from the income statement (this series has no balance-sheet figures): "
               f"interest and other nonoperating items {'reduced' if below < 0 else 'added to'} {latest['quarter']} "
               f"pretax income by ${abs(below):,}M, {abs(below)/cur['op']*100:.0f}% of operating income of ${cur['op']:,}M")
    nfy, nq = (latest["fy"]+1, 1) if latest["q"] == 4 else (latest["fy"], latest["q"]+1)
    sources = [dict(id=k, **facts["sources"][k]) for k in sorted(ids)]
    if any(s["published"] > as_of for s in sources):
        raise ValueError("Selected an unpublished source")
    sources.append(dict(id="Market", title="Yahoo Finance daily prices, TMUS and S&P 500", published=as_of,
                        url="https://finance.yahoo.com/quote/TMUS/history/",
                        benchmark_url="https://finance.yahoo.com/quote/%5EGSPC/history/",
                        supports=f"TMUS daily highs, lows and closes through {as_of}. "
                                 f"{fields.pop('PE_OBSERVATIONS'):,} P/E observations since {fields['PE_WINDOW_START']}. "
                                 "S&P 500 closes on common trading dates for beta."))
    constants = dict(
        TICKER=SYMBOL, COMPANY="T-Mobile US, Inc.", EXCHANGE=listed[-1]["exchange"], AS_OF=as_of, PRICE_DATE=as_of,
        METHODOLOGY="House v2, retro method r2. Reported wireless operations and continuing diluted EPS.",
        SOURCES=sources, PIT_PROFILE=dict(kind=profile["kind"], risk=profile["risk"], theme_watch=profile["theme_watch"],
                                         evidence=[profile["source"], latest["source"]], why=why),
        REQUIRED_RETURN=.15, HORIZON_YEARS=2, RULE_T=rule_t(cal), **fields,
        EPS_NORM=eps, EPS_REPORTED=reported, EPS_EXCLUDED={y: reported[y] for y in reported if y not in eps},
        REVENUE_HIST=revenue, SHARES_HIST=shares, EPP_TODAY_EPS=eps[anchor], EPS_LABEL=eps_label,
        FY_E=f"FY{fy}E", PE_BASIS=f"FY{anchor} {explanation} EPS", FY_H=f"FY{fy+2}E", FY_PREV=f"FY{year%100:02d}",
        PREV_FY_MARGIN=last["op"]/last["revenue"]*100, CHECK_PRETAX_MARGIN=last["pretax"]/last["revenue"]*100,
        TAX_RATE=last["tax"]/last["pretax"], CONS_DIVIDEND=annual_div, VOL_DIVIDEND=annual_div,
        LATEST=print_data, MIX=mix, SCOPE_CHANGE=scope_change,
        QUARTERLY_EPS=eps_quarters if len(prints) == 4 else [],
        PREV_SALES=(pct(previous["current"]["revenue"], previous["prior"]["revenue"]), previous["quarter"]),
        PREV_SERVICE=(pct(previous["current"]["service"], previous["prior"]["service"]), previous["quarter"]),
        FWD_GUIDE=(forward, forward), FWD_GUIDE_LABEL=f"{latest['quarter']} total revenue growth",
        FWD_BASIS_SHORT="quarterly revenue YoY", FY_REVENUE_B=revenue[year]*(1+forward/100),
        FY_REVENUE_LABEL="latest quarter total revenue growth", MARGIN_GUIDED=False,
        FY_MARGIN_BASE=last["op"]/last["revenue"]*100, SHARES_DIL_B=cur["shares"]/1000,
        GROUPS=groups, GROUPS_BASIS=f"FY{year} revenue categories", CHURN_TEXT=churn, CHURN_SHORT=churn_short,
        GUIDE_TEXT=(outlook + display + "There is no total revenue, EPS or margin guide, so BASE carries "
                    f"{latest['quarter']} total revenue growth ({forward:+.1f}%)."),
        OUTLOOK_SHORT=outlook_short, ACCOUNTING_NOTES=notes, FILING_RISK=risks, CAPITAL_RETURN=capital,
        SHARE_GAIN_TEXT=(f"Franchise: {latest['quarter']} service revenue ${cur['service']/1000:.3f}B "
                         f"({observations['service_pct']:+.1f}% YoY), {share:.1f}% of revenue; {churn_short}"),
        BALANCE_TEXT=balance,
        THEME_FACTORS=[], THEME_SIGNAL_NAME="Substitution risk", THEME_SIGNAL_TRIGGER="A rival displaces network access",
        NEXT_PRINT=f"Q{nq} {nfy} release")
    directory = Path(out) / as_of
    directory.mkdir(exist_ok=True, parents=True)
    header = f"#!/usr/bin/env python3\n# TMUS retrospective as of {as_of}. Generated by retro/build_tmus.py.\n\n"
    body = "\n".join(f"{key} = {value!r}" for key, value in constants.items())
    (directory / "model.py").write_text(header + body + "\n" + engine, encoding="utf-8")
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
    if not args.dates and not args.weekly:
        parser.error("Supply trading dates or --weekly START END")
    if args.weekly:
        days = weekly_dates(*args.weekly, sorted(raw), facts["prints"])
        eligible = [d for d in days if d >= facts["first_eligible"]]
        print(f"{len(days)-len(eligible)} weeks before eligible earnings, {len(eligible)} eligible")
        args.dates += eligible
    if retro_tool.split_factor(retro_tool.chart(SYMBOL), facts["first_eligible"]) != 1:
        raise ValueError("Share basis changed. Reconcile before building.")
    for d in sorted(set(args.dates)):
        print(d, build(d, facts, raw, spx, engine, args.out))


if __name__ == "__main__":
    main()
