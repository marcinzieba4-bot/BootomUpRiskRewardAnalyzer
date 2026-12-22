"""One input at a time for retro/tools/extended_review.py. No outcome inputs."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs["AS_OF"]
    eps = inputs["EPS_NORM"]
    vintage = max((v for v in facts["history_vintages"] if v["published"] <= day), key=lambda v: v["published"])
    factor, actions = builder.scales(day, facts)

    def valuation(series, years=10, adjustments=actions, post=None):
        cutoff = builder.minus_years(day, years)
        quotes = {d: row for d,row in prices.items() if cutoff < d <= day}
        anchor = series[max(series)]
        # One perimeter for each P/E reading (owner decision 6), unless a case states its own.
        post = builder.perimeter(vintage, facts, adjustments) if post is None else post
        market = builder.market(day, quotes, spx, series, anchor, vintage["year"]+1, factor, adjustments, post)
        if market["CURRENT_PRICE"] != inputs["CURRENT_PRICE"]:
            raise ValueError(f"{day} current quote basis changed")
        return dict(EPS_NORM=series, EPP_TODAY_EPS=anchor,
                    **{k:market[k] for k in ("PE_PCTL","YEARLY_MIN_PE","PE_NOW_PCTL")})

    if any(v != inputs[k] for k,v in valuation(eps).items()):
        raise ValueError(f"{day} unreconciled T valuation")
    yield "Five-year P/E", valuation(eps, 5)
    # Start where the history starts (FY2008's recast loss stays out). Include FY17's tax benefit in the positive GAAP alternative.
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
    # The rule before owner decision 6: every pre-distribution day at the price as traded, whatever its EPS perimeter.
    mixed = valuation(eps, post=frozenset()) if builder.perimeter(vintage, facts, actions) else {}
    yield "Price as traded before separation", mixed
    yield "Quarterly growth only", {"FWD_GUIDE": (inputs["LATEST"]["sales_pct"],)*2}
    guides = sorted((g for g in facts["guidance"]
                     if g["fy"] == vintage["year"] + 1 and g["published"] <= day),
                    key=lambda g: g["published"])
    override = {}
    if guides and builder.revenue_floor(guides[-1]):
        # Ignore the open-ended update. Retain the last usable guidance in this
        # fiscal year if it survived, otherwise use the latest quarter.
        growth = (inputs["LATEST"]["sales_pct"],) * 2
        for guide in reversed(guides[:-1]):
            if guide.get("withdrawn"):
                break
            if "revenue_pct" in guide and not builder.revenue_floor(guide):
                growth = tuple(guide["revenue_pct"])
                break
        override = {"FWD_GUIDE": growth}
    yield "Skip one-sided revenue floors", override
    current = max((p for p in facts["prints"] if p["published"] <= day), key=lambda p:p["published"])
    yield "Combined growth in FY07", ({"FWD_GUIDE": (current["comparable_growth"],)*2}
                                     if "comparable_growth" in current else {})
