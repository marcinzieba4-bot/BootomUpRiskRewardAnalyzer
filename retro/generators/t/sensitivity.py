"""One input at a time for retro/tools/extended_review.py. No outcome inputs."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs["AS_OF"]
    eps = inputs["EPS_NORM"]
    vintage = max((v for v in facts["history_vintages"] if v["published"] <= day), key=lambda v: v["published"])
    factor, actions = builder.scales(day, facts)

    def valuation(series, years=10, adjustments=actions):
        cutoff = builder.minus_years(day, years)
        quotes = {d: row for d,row in prices.items() if cutoff < d <= day}
        anchor = series[max(series)]
        market = builder.market(day, quotes, spx, series, anchor, vintage["year"]+1, factor, adjustments)
        if market["CURRENT_PRICE"] != inputs["CURRENT_PRICE"]:
            raise ValueError(f"{day} current quote basis changed")
        return dict(EPS_NORM=series, EPP_TODAY_EPS=anchor,
                    **{k:market[k] for k in ("PE_PCTL","YEARLY_MIN_PE","PE_NOW_PCTL")})

    if any(v != inputs[k] for k,v in valuation(eps).items()):
        raise ValueError(f"{day} unreconciled T valuation")
    yield "Five-year P/E", valuation(eps, 5)
    # Keep the pension-loss cutoff. Include FY17's tax benefit in the positive GAAP alternative.
    gaap = {int(y):v["eps"] for y,v in vintage["years"].items() if int(y) >= min(eps) and v["eps"] > 0}
    yield "Positive GAAP EPS", valuation(gaap) if gaap != eps else {}

    # Admit adjusted results even when they remove recurring amortization or venture earnings.
    # The 2020/21 recast supersedes the earlier consolidated reconciliation for those years.
    continuing = max((v["published"] for v in facts["history_vintages"]
                      if v["kind"]=="8-K" and v["year"]==2021 and v["published"]<=day), default="")
    adjusted = dict(eps)
    for record in facts["adjustments"]:
        if record["published"] > day:
            continue
        for year,key in ((record["fy"],"adjusted"),(record["fy"]-1,"adjusted_prior")):
            if year in (2020,2021) and record["published"] < continuing:
                continue
            if min(eps) <= year <= vintage["year"] and record[key]>0:
                adjusted[year] = record[key]
    yield "Issuer-adjusted EPS", valuation(adjusted) if adjusted != eps else {}
    yield "Yahoo P/E after separation", valuation(eps, adjustments=[]) if actions else {}
    yield "Quarterly growth only", {"FWD_GUIDE": (inputs["LATEST"]["sales_pct"],)*2}
    current = max((p for p in facts["prints"] if p["published"] <= day), key=lambda p:p["published"])
    yield "Combined growth in FY07", ({"FWD_GUIDE": (current["comparable_growth"],)*2}
                                     if "comparable_growth" in current else {})
