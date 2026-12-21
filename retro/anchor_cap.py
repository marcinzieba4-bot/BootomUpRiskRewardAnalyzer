"""Method r4's cap on the age of the EPS anchor (retro/README.md, "Method r4").

A week is built only if the EPS that anchors its valuation is the current fiscal year's guide, the latest full year,
or a year carried across one excluded year: at most two fiscal years before the current one. AVGO (FY2008 across
FY2009) and XOM (FY2019 across FY2020) carry an anchor that far. An older anchor values the stock on earnings from a
business that has since reported only losses or distorted years, so method r4 builds no model for that week.
"""

MAX_AGE = 2


class StaleAnchor(Exception):
    """The week's EPS anchor is older than MAX_AGE fiscal years: method r4 builds no model for it."""


def check(as_of, current_fy, anchor_fy):
    """Return the anchor's age in fiscal years, or raise StaleAnchor when it exceeds the cap."""
    age = current_fy - anchor_fy
    if age > MAX_AGE:
        raise StaleAnchor(f'{as_of}: the FY{anchor_fy} EPS anchor is {age} fiscal years before FY{current_fy} '
                          f'(cap {MAX_AGE}); no model under method r4')
    return age
