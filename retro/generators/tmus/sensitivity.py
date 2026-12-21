"""Issuer-specific challenges for retro/tools/extended_review.py. No outcome input."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs["AS_OF"]
    reported, eps = inputs["EPS_REPORTED"], inputs["EPS_NORM"]
    fy = max(reported) + 1

    def reprice(values, years=10):
        first = builder.minus_years(day, years)
        stock = {d: row for d, row in prices.items() if first < d <= day}
        fields = builder.market(day, stock, spx, values, fy)
        result = {k: fields[k] for k in ("PE_PCTL", "PE_NOW_PCTL", "YEARLY_MIN_PE")}
        result.update(EPS_NORM=values, EPP_TODAY_EPS=values[max(values)])
        return result

    assert all(inputs[k] == v for k, v in reprice(eps).items())
    yield "Five-year P/E", reprice(eps, 5)
    for year, label in [(2017, "GAAP FY2017"), (2022, "Include FY2022")]:
        override = {}
        if year in reported:
            override = reprice(dict(sorted((eps | {year: reported[year]}).items())))
        yield label, override
    service = inputs["LATEST"]["service_pct"]
    yield "Service growth for BASE", dict(FWD_GUIDE=(service, service))
    override = {}
    if inputs["LATEST"]["churn_bp"] is None:
        row = facts["prints"][-1]
        assert row["published"] <= day
        delta = (row["current"]["account_churn"] - row["prior"]["account_churn"]) * 100
        override = dict(LATEST=dict(inputs["LATEST"], churn_bp=round(delta, 2)))
    yield "Account churn proxy", override
