"""Issuer-specific challenges for retro/tools/extended_review.py. No outcome input."""


def variants(builder, facts, inputs, prices, spx):
    day = inputs["AS_OF"]
    reported, eps = inputs["EPS_REPORTED"], inputs["EPS_NORM"]
    fy = max(reported) + 1

    def reprice(values, years=10, *, current_eps=None):
        first = builder.minus_years(day, years)
        stock = {d: row for d, row in prices.items() if first < d <= day}
        anchor = values[max(values)] if current_eps is None else current_eps
        fields = builder.market(day, stock, spx, values, fy, current_eps=anchor)
        result = {k: fields[k] for k in ("PE_PCTL", "PE_NOW_PCTL", "YEARLY_MIN_PE")}
        result.update(EPS_NORM=values, EPP_TODAY_EPS=anchor)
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
    # Keep prior fiscal years and all growth signals on their original basis.
    # Only the earnings carried into the open year and its P/E rows change.
    recent = [r for r in facts["prints"] if r["published"] <= day][-4:]
    trailing = round(sum(r["current"]["diluted_eps"] for r in recent), 2)
    if len(recent) == 4:
        assert inputs["QUARTERLY_EPS"] == [(r["quarter"], r["current"]["diluted_eps"]) for r in recent]
    yield "Trailing four quarterly EPS", (reprice(eps, current_eps=trailing)
                                          if len(recent) == 4 and trailing > 0 else {})
    # Remove repeated sales growth where only one side includes Sprint.
    # Keep reported operating signals and the annual dilution contribution.
    override = {}
    if inputs["SCOPE_CHANGE"] == "Sprint":
        override = dict(FWD_GUIDE=(0., 0.), FY_REVENUE_B=inputs["REVENUE_HIST"][fy-1])
    yield "Flat sales across Sprint closing", override
