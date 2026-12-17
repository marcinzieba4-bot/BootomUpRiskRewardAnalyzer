#!/usr/bin/env python3
# Generated from dated Berkshire Hathaway filings as of 2026-12-04.

TICKER = 'BRK.B'
YAHOO_SYMBOL = 'BRK-B'
COMPANY = 'Berkshire Hathaway Inc.'
EXCHANGE = 'NYSE'
AS_OF = '2026-12-04'
PRICE_DATE = '2026-12-04'
METHODOLOGY = 'house v2 (EPP-distance adjustment), 6-section format, retro method r2, Berkshire rule T'
SOURCES = [{'id': 'BRKH1998', 'url': 'https://www.berkshirehathaway.com/1998ar/1998ar.pdf', 'published': '1999-03-30', 'title': 'Berkshire Hathaway FY1998 annual report, earnings p. 23, MD&A p. 42 (10-K 0000950150-99-000379)', 'accepted_et': '1999-03-30T00:00:00-05:00'}, {'id': 'BRKH2000', 'url': 'https://www.berkshirehathaway.com/2000ar/2000ar.pdf', 'published': '2001-03-30', 'title': 'Berkshire Hathaway FY2000 annual report, earnings p. 25, MD&A p. 46, selected financial data p. 22 (10-K 0000950150-01-000114)', 'accepted_et': '2001-03-30T00:00:00-05:00'}, {'id': 'BRKH1999', 'url': 'https://www.berkshirehathaway.com/1999ar/1999ar.pdf', 'published': '2000-03-29', 'title': 'Berkshire Hathaway FY1999 annual report, earnings p. 23, MD&A p. 43 (10-K 0000950150-00-000239)', 'accepted_et': '2000-03-29T00:00:00-05:00'}, {'id': 'BRKH2001', 'url': 'https://www.berkshirehathaway.com/2001ar/2001ar.pdf', 'published': '2002-04-01', 'title': 'Berkshire Hathaway FY2001 annual report, earnings p. 23, MD&A p. 47, selected financial data p. 20 (10-K 0000950150-02-000303)', 'accepted_et': '2002-03-29T00:00:00-05:00'}, {'id': 'BRKH2002', 'url': 'https://www.berkshirehathaway.com/2002ar/2002ar.pdf', 'published': '2003-03-28', 'title': 'Berkshire Hathaway FY2002 annual report, earnings p. 28, MD&A p. 52, selected financial data p. 24 (10-K 0000950150-03-000377)', 'accepted_et': '2003-03-27T17:19:22-05:00'}, {'id': 'BRKH2003', 'url': 'https://www.berkshirehathaway.com/2003ar/2003ar.pdf', 'published': '2004-03-15', 'title': 'Berkshire Hathaway FY2003 annual report, earnings p. 27, MD&A p. 52, selected financial data p. 24 (10-K 0000950150-04-000327)', 'accepted_et': '2004-03-12T17:23:17-05:00'}, {'id': 'BRKH2004', 'url': 'https://www.berkshirehathaway.com/2004ar/2004ar.pdf', 'published': '2005-03-15', 'title': 'Berkshire Hathaway FY2004 annual report, earnings p. 30, MD&A p. 57, selected financial data p. 27 (10-K 0000950129-05-002423)', 'accepted_et': '2005-03-15T14:59:29-05:00'}, {'id': 'BRKH2005', 'url': 'https://www.berkshirehathaway.com/2005ar/2005ar.pdf', 'published': '2006-03-13', 'title': 'Berkshire Hathaway FY2005 annual report, earnings p. 28, MD&A p. 56, selected financial data p. 55 (10-K 0000950129-06-002521)', 'accepted_et': '2006-03-10T19:21:39-05:00'}, {'id': 'BRKH2006', 'url': 'https://www.berkshirehathaway.com/2006ar/2006ar.pdf', 'published': '2007-03-02', 'title': 'Berkshire Hathaway FY2006 annual report, earnings p. 28, MD&A p. 54, selected financial data p. 53 (10-K 0000950134-07-004573)', 'accepted_et': '2007-03-01T16:16:44-05:00'}, {'id': 'BRK2018Q4', 'title': 'Q4 FY2018 results (10-K 0001193125-19-048926)', 'url': 'https://www.berkshirehathaway.com/2018ar/2018ar.pdf', 'published': '2019-02-25', 'accepted_et': '2019-02-25T06:20:28-05:00'}, {'id': 'BRK2019Q4', 'title': 'Q4 FY2019 results (10-K 0001564590-20-005874)', 'url': 'https://www.berkshirehathaway.com/2019ar/2019ar.pdf', 'published': '2020-02-24', 'accepted_et': '2020-02-24T06:23:37-05:00'}, {'id': 'BRK2020Q4', 'title': 'Q4 FY2020 results (10-K 0001564590-21-009611)', 'url': 'https://www.berkshirehathaway.com/2020ar/2020ar.pdf', 'published': '2021-03-01', 'accepted_et': '2021-03-01T06:22:33-05:00'}, {'id': 'BRK2017Q4', 'title': 'Q4 FY2017 results (10-K 0001193125-18-057033)', 'url': 'https://www.berkshirehathaway.com/2017ar/2017ar.pdf', 'published': '2018-02-26', 'accepted_et': '2018-02-26T06:12:56-05:00'}, {'id': 'BRK2021Q4', 'title': 'Q4 FY2021 results (10-K 0001564590-22-007322)', 'url': 'https://www.berkshirehathaway.com/2021ar/2021ar.pdf', 'published': '2022-02-28', 'accepted_et': '2022-02-28T06:04:52-05:00'}, {'id': 'BRK2022Q4', 'title': 'Q4 FY2022 results (10-K 0000950170-23-004451)', 'url': 'https://www.berkshirehathaway.com/2022ar/2022ar.pdf', 'published': '2023-02-27', 'accepted_et': '2023-02-27T06:04:49-05:00'}, {'id': 'BRK2023Q4', 'title': 'Q4 FY2023 results (10-K 0000950170-24-019719)', 'url': 'https://www.berkshirehathaway.com/2023ar/2023ar.pdf', 'published': '2024-02-26', 'accepted_et': '2024-02-26T06:08:31-05:00'}, {'id': 'BRK2024Q4', 'title': 'Q4 FY2024 results (10-K 0000950170-25-025210)', 'url': 'https://www.berkshirehathaway.com/2024ar/2024ar.pdf', 'published': '2025-02-24', 'accepted_et': '2025-02-24T06:03:00-05:00'}, {'id': 'BRK2025Q4', 'title': 'Q4 FY2025 results (10-K 0001193125-26-083899)', 'url': 'https://www.berkshirehathaway.com/2025ar/2025ar.pdf', 'published': '2026-03-02', 'accepted_et': '2026-03-02T06:02:28-05:00'}, {'id': 'BRK2026Q2', 'title': 'Q2 FY2026 results (10-Q 0001193125-26-341032)', 'url': 'https://www.berkshirehathaway.com/qtrly/2ndqtr26.pdf', 'published': '2026-08-10', 'accepted_et': '2026-08-10T06:01:51-04:00'}, {'id': 'BRKR2026Q2', 'title': 'Q2 FY2026 results (Berkshire news release)', 'url': 'https://www.berkshirehathaway.com/news/aug0826.pdf', 'published': '2026-08-10'}, {'id': 'BRK2026Q3', 'title': 'Q3 FY2026 results (10-Q 0001193125-26-452412)', 'url': 'https://www.berkshirehathaway.com/qtrly/3rdqtr26.pdf', 'published': '2026-11-09', 'accepted_et': '2026-11-09T06:01:15-05:00'}, {'id': 'BRKR2026Q3', 'title': 'Q3 FY2026 results (Berkshire news release)', 'url': 'https://www.berkshirehathaway.com/news/nov0726.pdf', 'published': '2026-11-09'}, {'id': 'BRKS', 'published': '2010-01-21', 'title': 'Berkshire Class B split and conversion ratio', 'url': 'https://www.berkshirehathaway.com/news/jan2010.pdf'}, {'id': 'BRKR2018Q1', 'title': 'Q1 FY2018 results (Berkshire news release)', 'url': 'https://www.berkshirehathaway.com/news/may0518.pdf', 'published': '2018-05-07'}, {'id': 'Y0', 'published': '2026-12-04', 'title': 'Daily BRK.B and S&P 500 prices through the as-of date', 'url': 'https://finance.yahoo.com/quote/BRK-B/history'}]
PIT_PROFILE = {'kind': 'DURABLE', 'risk': 2, 'why': 'Berkshire combines insurance and reinsurance with a diversified group of operating businesses.', 'theme_watch': [], 'evidence': []}
REQUIRED_RETURN = 0.15
HORIZON_YEARS = 2
CURRENT_PRICE = 581.95
PE_PCTL = {'p5': 6.1, 'p10': 6.3, 'p25': 7.2, 'median': 10.9, 'p75': 16.0, 'p90': 119.9, 'max': 137.2}
PE_NOW_PCTL = 87
WINDOW_LABEL = '10-yr ex-FY17 ex-FY22'
YEARLY_MIN_PE = [('2016', 16.4, '2016-12-05'), ('2018', 113.4, '2018-06-27'), ('2019', 5.8, '2019-01-03'), ('2020', 9.1, '2020-03-23'), ('2021', 5.7, '2021-01-27'), ('2023', 6.6, '2023-03-17'), ('2024', 8.7, '2024-01-17'), ('2025', 14.3, '2025-01-10'), ('2026', 15.0, '2026-04-22')]
VOL_ANNUAL_PCT = 0.152
VOL_BETA = 0.07
VOL_52W_LOW = 464.01
VOL_52W_HIGH = 596.92
REF_LOW = 465.4
REF_LOW_LABEL = 'April'
EPS_NORM = {2016: 9.763333333333334, 2018: 1.6306666666666667, 2019: 33.218666666666664, 2020: 17.778666666666666, 2021: 39.702666666666666, 2023: 44.27466666666667, 2024: 41.266666666666666, 2025: 31.042}
EPS_EXCLUDED = {2017: 'Tax Act benefit above half of net earnings', 2022: 'GAAP loss'}
REVENUE_HIST = {2016: 215.114, 2017: 239.933, 2018: 247.837, 2019: 254.616, 2020: 245.579, 2021: 276.185, 2022: 302.02, 2023: 364.482, 2024: 371.433, 2025: 371.444}
SHARES_HIST = {2016: 2.465739, 2017: 2.4669225, 2018: 2.4656925, 2019: 2.450919, 2020: 2.3917035, 2021: 2.26527, 2022: 2.203314, 2023: 2.17332, 2024: 2.15658, 2025: 2.1573345}
FY_E = 'FY2026E'
FY_E_S = 'FY26E'
FY_H = 'FY2028E'
FY_PREV = 'FY2025'
PREV_FY_MARGIN = 18.029097252883343
CONS_DIVIDEND = 0
VOL_DIVIDEND = 0
RULE_T = {'sales_pct': (-20, -1, 19, 78), 'uw_bp': (-1910, -940, 20, 1330), 'ii_pct': (-30, -10, 9, 142), 'premium_pct': (-25, -7, 10, 161), 'margin_bp': (-2860, -1390, 70, 810)}
LATEST_USD_M = {'revenue': 105647, 'premiums': 22435, 'uw': 1352, 'ii': 2734, 'net': 22112}
LATEST = {'sales_pct': 11.240154993050577, 'premium_pct': -0.04455335263978677, 'ii_pct': -14.052184847532223, 'uw_margin': 6.026298194784934, 'margin': 20.93007846886329, 'uw_bp': -452.8391045580404, 'margin_bp': -1149.6320890948025, 'quarter': 'Q3 FY2026', 'release': '2026-11-09', 'sales_b': 105.647, 'premiums_b': 22.435, 'net_b': 22.112, 'ii_b': 2.734, 'seq_pct': 3.7708235109225274}
PREV_SALES = (10.044857590660982, 'Q2 FY2026')
EPP_TODAY_EPS = 31.042
EPS_LABEL = 'FY2025 GAAP earnings per Class B equivalent anchor the valuation.'
FWD_GUIDE = (11.2, 11.2)
FWD_GUIDE_LABEL = 'Q3 FY2026 revenue'
FWD_PERIOD = 'Q3 FY2026'
FWD_BASIS_SHORT = 'quarterly revenue YoY'
GUIDE_TEXT = 'No consolidated numeric guide identified. The latest full quarter supplies revenue growth, with no margin step.'
MARGIN_GUIDED = False
FY_MARGIN_BASE = 18.029097252883343
FY_REVENUE_B = 413.04572800000005
FY_REVENUE_LABEL = 'Q3 FY2026 revenue YoY'
SHARES_DIL_B = 2.139558
SHARE_BASIS = 'quarterly average'
GROUPS = [('Insurance premiums earned', 88.902, 0.7308202182263246), ('Other consolidated revenue', 282.542, -0.2238890301437979)]
GROUPS_BASIS = 'FY2025 reported revenue components'
NEXT_PRINT = 'Next quarterly statement'
SHARE_GAIN_TEXT = 'Franchise: insurance and diversified operating businesses'
BALANCE_TEXT = 'Capital retention through reinvestment of earnings'
REVENUE_TEXT = 'Class B represents 1/1,500 of Class A on this date. Berkshire reports operating earnings of $12,705M for the quarter. Valuation retains recurring investment gains and losses in GAAP earnings. Since FY2018, changes in unrealized equity gains and losses enter net earnings. This can make GAAP EPS a volatile guide to the operating businesses. EPS exclusions: FY2017 (Tax Act benefit above half of net earnings), FY2022 (GAAP loss).'
CAPITAL_RETURN = 'No cash dividend declared'
THEME_FACTORS = []
THEME_SIGNAL_NAME = 'Disruption theme: none live'
THEME_SIGNAL_TRIGGER = 'No dated disruption theme'
THEME_SUMMARY = 'no disruption theme has dated evidence'
KEY_TRIGGER_TAIL = 'Watch casualty claims and insurance investment income.'
CATALYST_3 = '(3) Premiums earned — -0.0% year over year'
CATALYST_4 = '(4) Insurance investment income — -14.1% year over year'


# ═════════════════════════════════════════════════════════════════════════════
# ENGINE — identical in every retrospective; everything above is dated facts.
# FROZEN RULES (retro method r2): scenario inputs are derived from the facts
# above, never chosen by hand, so no later knowledge can enter through them.
# BRK.B uses consolidated revenue, insurance underwriting and investment
# income and the net margin attributable to Berkshire shareholders.
# ═════════════════════════════════════════════════════════════════════════════
import math

def _cagr(a, b, years):
    return (b / a) ** (1 / years) - 1

def _median(v):
    v = sorted(v); n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2

def _pct_range(lo, hi):
    return f"{lo:+g}%" if lo == hi else f"+{lo:g}-{hi:g}%" if lo >= 0 else f"{lo:+g}% to {hi:+g}%"   # "+6%", "+6-7%", "-1% to +1%"

def _ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"

def _now(v, u):
    return "n/r" if v is None else f"{v:+.1f}{u}"

def _usd(v):
    return f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"    # a loss per share in parentheses, as the filings print it

# Where a rule cannot be measured, use its own bound: BEAR's 0% cap,
# BULL's BASE floor, XBULL's BULL floor, no buyback, and a flat bridge.
_FY = sorted(EPS_NORM)     # a year excluded from the history (a distorted year, method r2) leaves a gap: growth is measured
                            # only between years in it (one-year changes between consecutive years, two-year runs between two)
EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]
_RY               = sorted(REVENUE_HIST)
REV_YOY           = [REVENUE_HIST[y] / REVENUE_HIST[y - 1] - 1 for y in _RY[1:] if y - 1 in REVENUE_HIST]
REV_MEDIAN_GROWTH = _median(REV_YOY) if REV_YOY else None                          # median revenue growth over the history
REV_CAGR_10Y      = _cagr(REVENUE_HIST[_RY[0]], REVENUE_HIST[_RY[-1]], _RY[-1] - _RY[0]) if len(_RY) > 1 else 0.0
MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0   # guided margin step, as EPS growth
_SY               = sorted(SHARES_HIST)
BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0
FWD_MID           = sum(FWD_GUIDE) / 2 / 100                                         # forward revenue growth (guide, else latest quarter)
_SPAN             = f"FY{_FY[0] % 100:02d}-FY{_FY[-1] % 100:02d}" + "".join(f" ex-FY{y % 100:02d}" for y in range(_FY[0], _FY[-1]) if y not in EPS_NORM)
_CAGR_ALL         = _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]) if len(_FY) > 1 else None
_RUNS             = [_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[1:] if y - 2 in EPS_NORM]   # runs whose ends are both in it

# R1  scenario EPS growth, current FY -> FY+2 (per year)
SCENARIO_CAGR = {
    "BEAR":  min([0.0] + EPS_YOY),                                      # worst year of the history, capped at 0
    "BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,                        # latest forward guide carried forward
    "BULL":  _CAGR_ALL if _CAGR_ALL is not None else -math.inf,          # EPS CAGR over the history (none: BASE's, below)
    "XBULL": max(_RUNS) if _RUNS else -math.inf,                         # best 2-yr run of the history (none: BULL's, below)
}
SCENARIO_CAGR["BULL"]  = max(SCENARIO_CAGR["BULL"], SCENARIO_CAGR["BASE"])
SCENARIO_CAGR["XBULL"] = max(SCENARIO_CAGR["XBULL"], SCENARIO_CAGR["BULL"])
SCENARIO_EPS = {k: round(EPP_TODAY_EPS * (1 + g) ** 2, 2) for k, g in SCENARIO_CAGR.items()}
# R2  scenario P/E = percentile band of the stock's own P/E over the window (up to 10 yr; from the listing, the listing rule)
SCENARIO_PE  = {"BEAR": PE_PCTL["p10"], "BASE": PE_PCTL["median"], "BULL": PE_PCTL["p75"], "XBULL": PE_PCTL["p90"]}
SCENARIO_TXT = {
    "BEAR":  (f"EPS {SCENARIO_CAGR['BEAR']*100:+.1f}%/yr (worst year {_SPAN}, capped at 0%); P/E to its 10th pct" if EPS_YOY else
              f"Flat EPS (no EPS change in {_SPAN} to measure: the 0% cap); P/E to its 10th pct"),
    "BASE":  f"EPS {SCENARIO_CAGR['BASE']*100:+.1f}%/yr ({FWD_BASIS_SHORT} + margin + buyback); P/E at its {WINDOW_LABEL} median",
    "BULL":  (f"EPS {SCENARIO_CAGR['BULL']*100:+.1f}%/yr ({_SPAN} CAGR, at least BASE); P/E holds its 75th pct" if _CAGR_ALL is not None else
              f"EPS {SCENARIO_CAGR['BULL']*100:+.1f}%/yr (no {_SPAN} CAGR to measure: BASE's rate); P/E holds its 75th pct"),
    "XBULL": (f"EPS {SCENARIO_CAGR['XBULL']*100:+.1f}%/yr (best 2-yr run {_SPAN}, at least BULL); P/E at its 90th pct" if _RUNS else
              f"EPS {SCENARIO_CAGR['XBULL']*100:+.1f}%/yr (no 2-yr run in {_SPAN}: BULL's rate); P/E at its 90th pct"),
}
# R3  EPP floor P/E = median of the calendar-year P/E lows, rounded down
EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))
# R4  structural factors: valuation and growth are mechanical, the rest are constant across dates
PE_NOW          = CURRENT_PRICE / EPP_TODAY_EPS
VALUATION_SCORE = round(max(-0.5, min(0.5, -(PE_NOW_PCTL - 50) / 60)), 2)    # >=80th pct -0.5, median 0, <=20th +0.5
GROWTH_SCORE    = (round(max(-0.5, min(0.5, (FWD_MID - REV_MEDIAN_GROWTH) * 10)), 2)   # 0.1 per pp vs own history
                   if REV_MEDIAN_GROWTH is not None else 0.0)                  # no revenue change in the history yet: neutral
STRUCTURAL_FACTORS = [
    (SHARE_GAIN_TEXT, 0.4, 0.20),
    (f"Multiple: {PE_NOW:.1f}x {FY_E_S} vs a {PE_PCTL['median']}x {WINDOW_LABEL} median ({_ordinal(PE_NOW_PCTL)} percentile of its own range)",
     VALUATION_SCORE, 0.25),
    ((f"Growth vs own history: {FWD_GUIDE_LABEL} {_pct_range(*FWD_GUIDE)} "
      f"vs a {REV_MEDIAN_GROWTH*100:.1f}% {len(REV_YOY)}-yr median") if REV_MEDIAN_GROWTH is not None else
     (f"Growth vs own history: {FWD_GUIDE_LABEL} {_pct_range(*FWD_GUIDE)}; no revenue change in the history "
      f"(FY{_RY[0] % 100:02d} only) to compare it with"), GROWTH_SCORE, 0.20),
    (BALANCE_TEXT, 0.3, 0.15),
] + [tuple(f) for f in THEME_FACTORS]
# R5  conservative case: base growth minus 2pp, exit at the median P/E (rounded down), signals at their BASE floor
CONS_EPS_CAGR = max(0.0, SCENARIO_CAGR["BASE"] - 0.02)
CONS_EXIT_PE  = float(math.floor(PE_PCTL["median"]))

# ── SIGNALS (thresholds frozen; values are the latest reported quarter) ───────
# Rule T thresholds are frozen from the era's dated annual comparisons.
SIGNALS = [
    ('Consolidated revenue growth', '% YoY', *RULE_T['sales_pct'], LATEST['sales_pct'], True,
     'Consolidated revenue falls'),
    ('Underwriting margin change', 'bp YoY', *RULE_T['uw_bp'], LATEST['uw_bp'], True,
     'Higher claims consume earned premiums'),
    ('Insurance investment income', '% YoY', *RULE_T['ii_pct'], LATEST['ii_pct'], True,
     'Less income from invested funds'),
    ('Earned insurance premiums', '% YoY', *RULE_T['premium_pct'], LATEST['premium_pct'], True,
     'Premium volume declines'),
    ('Net margin change', 'bp YoY', *RULE_T['margin_bp'], LATEST['margin_bp'], True,
     'Lower earnings per dollar of revenue'),
    (THEME_SIGNAL_NAME, '/4', 1.0, 2.0, 3.0, 4.0, 2.0, True, THEME_SIGNAL_TRIGGER),
]
WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]
CONS_SIGNALS = [(i, s[3], f'BASE floor (vs {_now(s[6], s[1].split()[0])} now)') for i, s in enumerate(SIGNALS)]

# ── SEGMENT BRIDGE (current-FY revenues split pro rata to the latest annual actuals; bear flat, bull at the historical revenue CAGR) ──
_basis = sum(v for _, v, _ in GROUPS)
SEGMENTS = [(n, (f"{lc:+.1f}% revenue in {GROUPS_BASIS.split()[0]}" if lc is not None else      # a segment new that year:
                 f"new in {GROUPS_BASIS.split()[0]}, no prior-year revenue"),                       # no growth to show
             round(FY_REVENUE_B * v / _basis, 2),
             round(FY_REVENUE_B * v / _basis, 2), round(FY_REVENUE_B * v / _basis * (1 + REV_CAGR_10Y) ** 2, 2))
            for n, v, lc in GROUPS]
CHECK_MARGIN = {"CUR": PREV_FY_MARGIN / 100, "BEAR": PREV_FY_MARGIN / 100, "BULL": PREV_FY_MARGIN / 100 + 0.004}
SHARES_FWD_B = SHARES_DIL_B * (1 - BUYBACK) ** 2

# ── SCORING ───────────────────────────────────────────────────────────────────
def score_signal(val, base_f, bull_f, xbull_f, hib):
    if val is None:                       # no published value: BASE
        return 2
    if hib:
        if val >= xbull_f: return 4
        if val >= bull_f:  return 3
        if val >= base_f:  return 2
        return 1
    else:
        if val <= xbull_f: return 4
        if val <= bull_f:  return 3
        if val <= base_f:  return 2
        return 1

ICONS = {4: "★ XBULL", 3: "▲ BULL", 2: "◦ BASE", 1: "⚠ BEAR"}

def softmax_probs(composite, T=0.60):
    centres = {"BEAR": 1.25, "BASE": 2.0, "BULL": 2.75, "XBULL": 3.75}
    raw = {k: math.exp(-abs(composite - c) / T) for k, c in centres.items()}
    tot = sum(raw.values())
    return {k: v / tot for k, v in raw.items()}

def expected_price(probs, scenarios):
    return sum(probs[k] * scenarios[k][2] for k in probs)

def market_implied_composite(target_ev, scenarios):
    best_c, best_probs, best_diff = None, None, None
    for c in [x / 100 for x in range(100, 401)]:
        probs = softmax_probs(c)
        diff = abs(expected_price(probs, scenarios) - target_ev)
        if best_diff is None or diff < best_diff:
            best_c, best_probs, best_diff = c, probs, diff
    return best_c, best_probs

def build_scenarios(eps_mult=1.0, pe=None):
    pe = pe or SCENARIO_PE
    return {k: (round(SCENARIO_EPS[k] * eps_mult, 2), pe[k], round(SCENARIO_EPS[k] * eps_mult * pe[k], 2), SCENARIO_TXT[k])
            for k in SCENARIO_EPS}

def legacy_tier(rb):
    if rb < 0.75: return "BUY", "◉ BUY"
    if rb < 1.10: return "ACCUMULATE", "◎ ACCUMULATE"
    if rb < 1.75: return "WATCHLIST", "◐ WATCHLIST"
    return "AVOID", "✕ AVOID"

def verdict_of(gap):
    if   gap >  0.50: return "UNDERVALUED"
    elif gap >  0.20: return "MODESTLY UNDERVALUED"
    elif gap > -0.20: return "FAIRLY VALUED"
    elif gap > -0.50: return "MODESTLY OVERVALUED"
    return "OVERVALUED"

def epp_adjustment(gap_pct):
    # ── EPP-DISTANCE ADJUSTMENT (methodology v2) ──────────────────────────────
    # Distance above the panic floor = drawdown room. LOWER IS BETTER; below floor
    # is the deep-value zone. Far above the floor penalizes the composite.
    if   gap_pct <=   0: return  0.20   # below panic floor — deep value
    elif gap_pct <=  40: return  0.00   # moderate distance — neutral
    elif gap_pct <= 100: return -0.10
    elif gap_pct <= 200: return -0.20
    return -0.30                        # far above floor — large drawdown room

def evaluate(scenarios, sca_shift=0.0, epp_pe=EPP_MIN_PE, hurdle=REQUIRED_RETURN):
    """Ratio B, adj gap and verdict for one set of assumptions (main case + robustness)."""
    proxy = sum(score_signal(cv, bf, blf, xf, hib) * w
                for (_, _, _, bf, blf, xf, cv, hib, _), w in zip(SIGNALS, WEIGHTS))
    sca = sum(s * w for _, s, w in STRUCTURAL_FACTORS) + sca_shift
    epp = EPP_TODAY_EPS * epp_pe
    gap_pct = (CURRENT_PRICE - epp) / epp * 100
    e_adj = epp_adjustment(gap_pct)
    adj = proxy + sca + e_adj
    mkt, _ = market_implied_composite(CURRENT_PRICE * (1 + hurdle) ** HORIZON_YEARS, scenarios)
    bear, bull = scenarios["BEAR"][2], scenarios["BULL"][2]
    down, up = (CURRENT_PRICE - bear) / CURRENT_PRICE, (bull - CURRENT_PRICE) / CURRENT_PRICE
    rb = round(down / up, 2) if up > 0 else float("inf")
    return {"proxy": proxy, "sca": sca, "epp": epp, "epp_gap_pct": gap_pct, "epp_adj": e_adj,
            "adj": adj, "mkt": mkt, "gap": round(adj - mkt, 2), "verdict": verdict_of(adj - mkt),
            "rb": rb, "down": down, "up": up}

# ── COMPUTE ───────────────────────────────────────────────────────────────────
W = 72
CUR = "$"

SCENARIOS = build_scenarios()
scored = [
    (name, unit, bv, bf, blf, xf, cv, hib, narr,
     score_signal(cv, bf, blf, xf, hib), w)
    for (name, unit, bv, bf, blf, xf, cv, hib, narr), w
    in zip(SIGNALS, WEIGHTS)
]
ev = evaluate(SCENARIOS)
proxy_composite  = ev["proxy"]
bear_composite   = sum(score_signal(bv, bf, blf, xf, hib) * w
                       for (_, __, bv, bf, blf, xf, ___, hib, ____), w
                       in zip(SIGNALS, WEIGHTS))
sca              = ev["sca"]
proxy_probs      = softmax_probs(proxy_composite)
bear_probs       = softmax_probs(bear_composite)
proxy_ev         = expected_price(proxy_probs, SCENARIOS)

market_target_ev = CURRENT_PRICE * ((1 + REQUIRED_RETURN) ** HORIZON_YEARS)
mkt_composite, mkt_probs = market_implied_composite(market_target_ev, SCENARIOS)
mkt_ev = expected_price(mkt_probs, SCENARIOS)

epp_updated     = ev["epp"]
epp_gap_pct     = ev["epp_gap_pct"]
bear_vs_epp_pct = (SCENARIOS["BEAR"][2] - epp_updated) / epp_updated * 100

cons_eps_2yr    = EPP_TODAY_EPS * ((1 + CONS_EPS_CAGR) ** 2)
cons_price_2yr  = cons_eps_2yr * CONS_EXIT_PE
cons_div_2yr    = CONS_DIVIDEND * 2.06
cons_total_ret  = (cons_price_2yr - CURRENT_PRICE + cons_div_2yr) / CURRENT_PRICE * 100
cons_annual_ret = cons_total_ret / 2

sigma_1yr         = CURRENT_PRICE * VOL_ANNUAL_PCT
sigma_needed_bear = (CURRENT_PRICE - SCENARIOS["BEAR"][2]) / sigma_1yr

epp_adj = ev["epp_adj"]
adj_composite = ev["adj"]
epp_label = ("✓ BELOW panic floor — deep-value zone" if epp_gap_pct <= 0
             else "moderate distance to floor" if epp_gap_pct <= 40
             else "⚠ far above floor — large drawdown room")

adj_gap  = ev["gap"]
_verdict = ev["verdict"]
ratio_b  = ev["rb"]
signal_short, signal_full = legacy_tier(ratio_b)
L = LATEST
_rev_move = (f"revenue went from {_now(PREV_SALES[0], '%')} ({PREV_SALES[1]}) to "
             f"{_now(L['sales_pct'], '%')} YoY ({L['quarter']}), {_now(L['seq_pct'], '%')} QoQ")

# ── OUTPUT ────────────────────────────────────────────────────────────────────
print()
print("═" * W)
print(f"  {TICKER}  ·  {COMPANY}  ·  {CUR}{CURRENT_PRICE:,.2f}  ·  RETROSPECTIVE as of {AS_OF}")
print(f"  Signal: {signal_full}   Ratio B: {ratio_b:.2f}x   Adj gap: {adj_gap:+.2f}  [{_verdict}]")
print(f"  Point-in-time: {len(SOURCES)} sources, latest published {max(s['published'] for s in SOURCES)}; latest print {L['quarter']} ({L['release']})")
print("═" * W)

print(f"\n  SEGMENT REVENUE BRIDGE  ({FY_E} revenue, USD bn  →  {FY_H} BEAR / BULL)")
print("  " + "─" * (W-2))
print(f"  {'Segment':<28}  {FY_E:>8}  {'Bear':>7}  {'Bull':>7}   Δ Bear   Δ Bull")
print("  " + "─" * (W-2))
tot_now = tot_bear = tot_bull = 0.0
for seg_name, seg_desc, s_now, s_bear, s_bull in SEGMENTS:
    tot_now += s_now; tot_bear += s_bear; tot_bull += s_bull
    print(f"  {seg_name[:28]:<28}  {CUR}{s_now:>6.2f}  {CUR}{s_bear:>5.2f}  {CUR}{s_bull:>5.2f}   "
          f"{s_bear-s_now:>+6.2f}   {s_bull-s_now:>+6.2f}")
    print(f"    {seg_desc}")
print("  " + "─" * (W-2))
print(f"  {'TOTAL':<28}  {CUR}{tot_now:>6.2f}  {CUR}{tot_bear:>5.2f}  {CUR}{tot_bull:>5.2f}   "
      f"{tot_bear-tot_now:>+6.2f}   {tot_bull-tot_now:>+6.2f}")
_fyg = FY_REVENUE_B / REVENUE_HIST[max(REVENUE_HIST)] - 1
print(f"  {FY_E} = {FY_PREV} ${REVENUE_HIST[max(REVENUE_HIST)]:.3f}B × (1 {'+' if _fyg >= 0 else '−'} {abs(_fyg)*100:.1f}%: {FY_REVENUE_LABEL}); "
      f"split pro rata to {GROUPS_BASIS}")
print(f"  {L['quarter']} ({L['release']}): consolidated revenue ${L['sales_b']:.3f}B, "
      f"{_now(L['sales_pct'], '%')} YoY, {_now(L['seq_pct'], '%')} QoQ")
print(f"  Insurance premiums earned ${L['premiums_b']:.3f}B ({_now(L['premium_pct'], '%')} YoY), "
      f"underwriting profit after tax / earned premiums {L['uw_margin']:+.1f}% ({L['uw_bp']:+.0f}bp YoY)")
print(f"  After-tax insurance investment income ${L['ii_b']:.3f}B ({_now(L['ii_pct'], '%')} YoY)")
print(f"  Net earnings attributable to shareholders ${L['net_b']:.3f}B, "
      f"net margin {L['margin']:+.1f}% ({L['margin_bp']:+.0f}bp YoY)")
print(f"  {REVENUE_TEXT}")
print(f"  {GUIDE_TEXT}")

# Net income attributable to Berkshire shareholders divided by reported revenue.
eps_now = tot_now * CHECK_MARGIN["CUR"] / SHARES_DIL_B
eps_bear = tot_bear * CHECK_MARGIN["BEAR"] / SHARES_FWD_B
eps_bull = tot_bull * CHECK_MARGIN["BULL"] / SHARES_FWD_B
print(f"\n  {FY_E} EPS cross-check only:  {CUR}{tot_now:.3f}B × {CHECK_MARGIN['CUR']*100:.1f}% net margin ÷ {SHARES_DIL_B:.4f}B"
      f"  =  {CUR}{eps_now:.2f}  ({SHARE_BASIS} Class B equivalents)")
print(f"  {FY_H} BEAR check: {CUR}{tot_bear:.3f}B × {CHECK_MARGIN['BEAR']*100:.1f}% ÷ {SHARES_FWD_B:.3f}B  =  {CUR}{eps_bear:.2f}"
      f"  (scenario {CUR}{SCENARIOS['BEAR'][0]:.2f})")
print(f"  {FY_H} BULL check: {CUR}{tot_bull:.3f}B × {CHECK_MARGIN['BULL']*100:.1f}% ÷ {SHARES_FWD_B:.3f}B  =  {CUR}{eps_bull:.2f}"
      f"  (scenario {CUR}{SCENARIOS['BULL'][0]:.2f})")
print(f"  Every 1pp of net margin ≈ {CUR}{tot_now*0.01/SHARES_DIL_B:.3f} EPS ≈ {CUR}{tot_now*0.01/SHARES_DIL_B*PE_PCTL['median']:.2f}/share at the median P/E")

print(f"\n  ① SIGNAL DASHBOARD")
print(f"  {'Signal':<34}  {'BEAR':>8}  {'BASE':>8}  {'BULL':>8}  {'XBULL':>8}  {'NOW':>8}  Score")
print("  " + "─" * (W-2))
for name_, unit, bv, bf, blf, xf, cv, hib, narr, s, w in scored:
    u = unit.split()[0] if unit else ""
    op = "≥" if hib else "≤"
    bv_s  = f"{bv:+.1f}{u}"
    bar   = "█" * s + "░" * (4 - s)
    print(f"  {name_:<34}  {bv_s:>8}  {f'{op}{bf:.1f}{u}':>8}  {f'{op}{blf:.1f}{u}':>8}  {f'{op}{xf:.1f}{u}':>8}  {_now(cv, u):>8}  {ICONS[s]}  {bar}")

print(f"\n  Proxy composite:    {proxy_composite:.2f} / 4.00")
print(f"  Market composite:   {mkt_composite:.2f} / 4.00  (back-solved from {CUR}{CURRENT_PRICE:,.2f} + {REQUIRED_RETURN*100:.0f}% hurdle)")
print(f"  SCA adjustment:    {sca:+.2f}  ·  EPP-distance adj {epp_adj:+.2f}  →  Adj composite {adj_composite:.2f}  →  Gap {adj_gap:+.2f}  [{_verdict}]")

print(f"\n  Structural factors:")
for desc, score, wt in STRUCTURAL_FACTORS:
    arrow = "  +" if score > 0 else "  -" if score < 0 else "  ·"
    print(f"  {arrow}  {desc}  ({score:+.2f} × {wt*100:.0f}%  =  {score*wt:+.3f})")

print(f"\n  ② BEAR CASE ANATOMY  (what variables need to do for BEAR to materialise)")
print("  " + "─" * (W-2))
print(f"  {'Signal':<34}  {'Current':>8}  {'Bear val':>8}  Move    Trigger")
for name_, unit, bv, bf, blf, xf, cv, hib, narr, s, w in scored:
    u = unit.split()[0] if unit else ""
    trigger = narr[:40] if len(narr) <= 40 else narr[:37] + "…"
    print(f"  {name_:<34}  {_now(cv, u):>8}  {f'{bv:+.1f}{u}':>8}  {_now(bv - cv if cv is not None else None, u):>6}  {trigger}")

print(f"\n  Bear composite:  {bear_composite:.2f}  →  Bear scenario price: ~{CUR}{expected_price(bear_probs, SCENARIOS):,.2f}  (model)  /  {CUR}{SCENARIOS['BEAR'][2]:,.2f} (defined)")
print(f"  Bear probability (proxy model):  {proxy_probs['BEAR']*100:.1f}%")
print(f"""
  KEY TRIGGER: {_rev_move};
  the bear case combines weaker underwriting with falling net margins. {KEY_TRIGGER_TAIL}""")

print(f"\n  ③ UPDATED EPP  (floor anchored on TODAY's fundamentals × trough multiple)")
print("  " + "─" * (W-2))
print(f"  Today's normalized EPS:          {CUR}{EPP_TODAY_EPS:.2f}  ({EPS_LABEL})")
print(f"  Min viable P/E at panic:          {EPP_MIN_PE:.0f}x  [median of calendar-year P/E lows: " +
      ", ".join(f"{y} {pe:.1f}x" for y, pe, _ in YEARLY_MIN_PE) + "]")
print(f"  {'─'*60}")
print(f"  UPDATED EPP:                     {CUR}{epp_updated:,.2f}/share")
print(f"  Current {CUR}{CURRENT_PRICE:,.2f} vs Updated EPP {CUR}{epp_updated:,.2f}:  {epp_gap_pct:+.0f}%  {epp_label}")
print(f"  Bear {CUR}{SCENARIOS['BEAR'][2]:,.2f} vs Updated EPP {CUR}{epp_updated:,.2f}:  {bear_vs_epp_pct:+.0f}%  "
      f"{'← bear sits below the floor (multiple-driven)' if bear_vs_epp_pct < 0 else '✓ bear stays above the floor'}")
print(f"  EPP-distance adjustment (v2):    {epp_adj:+.2f} on the composite")

print(f"\n  ④ CONSERVATIVE GROWTH  (2-yr, signals at BASE lower bound — no tailwinds)")
print("  " + "─" * (W-2))
print(f"  {'Signal':<34}  {'Conservative':>14}  vs Current  Rationale")
for idx, sval, srat in CONS_SIGNALS:
    sig = SIGNALS[idx]
    move = sval - sig[6] if sig[6] is not None else None
    print(f"  {sig[0]:<34}  {sval:>14.1f}  {_now(move, ''):>9}   {srat[:34]}")

print(f"\n  Conservative 2yr EPS:   {CUR}{EPP_TODAY_EPS:.2f} × (1+{CONS_EPS_CAGR*100:.1f}%)² = {CUR}{cons_eps_2yr:.2f}")
print(f"  At {CONS_EXIT_PE:.0f}x P/E (conservative):  {CUR}{cons_price_2yr:,.2f}/share")
print(f"  + Cumul. dividends (2yr):  +{CUR}{cons_div_2yr:.2f}/share")
print(f"  {'─'*60}")
print(f"  Conservative 2yr price:     {CUR}{cons_price_2yr:,.2f}  ({'▲' if cons_price_2yr > CURRENT_PRICE else '▼'}{abs(cons_price_2yr - CURRENT_PRICE):,.2f} from {CUR}{CURRENT_PRICE:,.2f})")
print(f"  Conservative total return:  {cons_total_ret:+.0f}% over 2yr  = {cons_annual_ret:+.0f}%/yr")
_be_eps = (CURRENT_PRICE - cons_div_2yr) / CONS_EXIT_PE
_be_g   = ((_be_eps / EPP_TODAY_EPS) ** 0.5 - 1) * 100
if PE_NOW > CONS_EXIT_PE * 1.10:
    print(f"""
  {CONS_EPS_CAGR*100:.1f}% EPS growth is what is left once the premium multiple ({PE_NOW:.1f}x)
  mean-reverts to {CONS_EXIT_PE:.0f}x. Breakeven at {CONS_EXIT_PE:.0f}x needs {FY_H} EPS of {CUR}{_be_eps:.2f},
  i.e. {_be_g:.1f}%/yr — the multiple, not the business, is the risk.""")
else:
    print(f"""
  At {PE_NOW:.1f}x the multiple is already near its {CONS_EXIT_PE:.0f}x median, so the conservative
  case is a growth question: breakeven at {CONS_EXIT_PE:.0f}x needs {FY_H} EPS of {CUR}{_be_eps:.2f},
  i.e. {_be_g:.1f}%/yr — the business, not the multiple, carries the risk.""")

print(f"\n  ⑤ VOLATILITY CONTEXT  (1-yr)")
print("  " + "─" * (W-2))
print(f"  52-week range:        {CUR}{VOL_52W_LOW:,.2f}  –  {CUR}{VOL_52W_HIGH:,.2f}  (at {(CURRENT_PRICE-VOL_52W_LOW)/(VOL_52W_HIGH-VOL_52W_LOW)*100 if VOL_52W_HIGH > VOL_52W_LOW else 100:.0f}th pct of range)")
print(f"  Annual dividend:      {CUR}{VOL_DIVIDEND:.2f}/share  (yield {VOL_DIVIDEND/CURRENT_PRICE*100:.1f}%)")
print(f"  Realized vol:         {VOL_ANNUAL_PCT*100:.0f}% annualized (1-yr daily log returns)")
print(f"  Beta vs broad market: {VOL_BETA:.2f}")
print(f"  1-sigma range (1yr):  {CUR}{CURRENT_PRICE - sigma_1yr:,.2f}  –  {CUR}{CURRENT_PRICE + sigma_1yr:,.2f}  ({CUR}{CURRENT_PRICE:,.2f} ± {VOL_ANNUAL_PCT*100:.0f}%)")
print(f"  2-sigma range (1yr):  {CUR}{CURRENT_PRICE - 2*sigma_1yr:,.2f}  –  {CUR}{CURRENT_PRICE + 2*sigma_1yr:,.2f}")
print(f"  {'─'*60}")
print(f"  Bear {CUR}{SCENARIOS['BEAR'][2]:,.2f} requires:  ~{sigma_needed_bear:.1f}σ price move  {'(unusual — requires fundamental break)' if sigma_needed_bear > 1.5 else '(within normal vol range)'}")
print(f"""  Berkshire trades {(CURRENT_PRICE/REF_LOW-1)*100:+.0f}% above its {REF_LOW_LABEL} low (52 weeks), while {_rev_move}.
  Investment gains and losses can move net income independently of underwriting results.""")

print(f"\n  ⑥ SCENARIO PROBABILITIES  (proxy model vs market-implied)")
print("  " + "─" * (W-2))
print(f"  {'Scenario':<8}  {'EPS':>6}  {'P/E':>6}  {'Price':>8}  {'Proxy%':>7}  {'Market%':>8}  {'Gap':>7}  Description")
for k in ["BEAR", "BASE", "BULL", "XBULL"]:
    sc = SCENARIOS[k]
    pp, mp = proxy_probs[k], mkt_probs[k]
    print(f"  {k:<8}  {sc[0]:>6.2f}  {sc[1]:>5.1f}x  {CUR}{sc[2]:>7,.2f}  {pp*100:>6.1f}%  {mp*100:>7.1f}%  {(pp-mp)*100:>+6.1f}pp  {sc[3]}")

_band = ("above the BULL case" if market_target_ev > SCENARIOS["BULL"][2] else
         "between the BASE and BULL cases" if market_target_ev > SCENARIOS["BASE"][2] else "at or below the BASE case")
_read = ("the price asks for more than the numbers support" if adj_gap < -0.20 else
         "price and numbers roughly agree" if adj_gap <= 0.20 else "the numbers support more than the price asks")
print(f"\n  Proxy EV (2yr): {CUR}{proxy_ev:,.2f}  /  Market EV: {CUR}{mkt_ev:,.2f}  /  Current: {CUR}{CURRENT_PRICE:,.2f}")
print(f"  Conservative EV (2yr, ④): {CUR}{cons_price_2yr:,.2f} + {CUR}{cons_div_2yr:.2f} divs = {CUR}{cons_price_2yr + cons_div_2yr:,.2f} total value")
print(f"  Downside (→ Bear {CUR}{SCENARIOS['BEAR'][2]:.2f}): {ev['down']*100:.1f}%   Upside (→ Bull {CUR}{SCENARIOS['BULL'][2]:.2f}): {ev['up']*100:.1f}%   Ratio B {ratio_b:.2f}x  →  {signal_full}")
print(f"""
  To earn the {REQUIRED_RETURN*100:.0f}%/yr hurdle from {CUR}{CURRENT_PRICE:,.2f} the market needs {CUR}{market_target_ev:,.2f} in two years —
  {_band}. That is a market composite of {mkt_composite:.2f} against a model
  read of {adj_composite:.2f}: {_read}.""")

# ── ⑦ ROBUSTNESS (retrospective-only: is the verdict an artefact of one input?) ──
P = PE_PCTL
VARIANTS = [
    ("Main case",                                  dict()),
    ("Multiples one band richer (p25/p75/p90/max)", dict(scenarios=build_scenarios(pe={"BEAR": P["p25"], "BASE": P["p75"], "BULL": P["p90"], "XBULL": P["max"]}))),
    ("Multiples one band cheaper (p5/p25/med/p75)", dict(scenarios=build_scenarios(pe={"BEAR": P["p5"], "BASE": P["p25"], "BULL": P["median"], "XBULL": P["p75"]}))),
    ("Scenario EPS +1.5pp/yr",                     dict(scenarios=build_scenarios(eps_mult=1.015 ** 2))),
    ("Scenario EPS -1.5pp/yr",                     dict(scenarios=build_scenarios(eps_mult=0.985 ** 2))),
    ("Structural read +0.30 (bullish SCA)",        dict(sca_shift=0.30)),
    ("EPP P/E +3 turns (softer floor)",            dict(epp_pe=EPP_MIN_PE + 3)),
    ("Hurdle 10%/yr instead of 15%",               dict(hurdle=0.10)),
]
print(f"\n  ⑦ ROBUSTNESS  (each line changes one input; classification uses the same rules)")
print("  " + "─" * (W-2))
print(f"  {'Variant':<44}  {'Ratio B':>7}  {'EPP gap':>7}  {'Adj gap':>7}  Verdict")
robustness = []
for name_, kw in VARIANTS:
    sc = kw.pop("scenarios", SCENARIOS)
    r = evaluate(sc, **kw)
    tier = legacy_tier(r["rb"])[0]
    robustness.append({"variant": name_, "ratio_b": r["rb"], "epp_gap_pct": round(r["epp_gap_pct"], 1),
                       "adj_gap": r["gap"], "verdict": r["verdict"], "legacy_tier": tier,
                       "cons_return_2yr": round(cons_total_ret, 1)})
    print(f"  {name_:<44}  {r['rb']:>6.2f}x  {r['epp_gap_pct']:>+6.0f}%  {r['gap']:>+7.2f}  {r['verdict']} / {tier}")

print()
print("═" * W)
print("  Key catalysts to watch (from the as-of date):")
print(f"  (1) {NEXT_PRINT} — revenue against the {FWD_GUIDE_LABEL}: {_pct_range(*FWD_GUIDE)} YoY")
print(f"  (2) Underwriting margin — {L['uw_margin']:+.1f}% after tax in {L['quarter']} "
      f"({L['uw_bp']:+.0f}bp YoY)")
print(f"  {CATALYST_3}")
print(f"  {CATALYST_4}")
print(f"  (5) Capital at {PE_NOW:.0f}x — {CAPITAL_RETURN}")
print(f"  {signal_full}  |  EPP floor {CUR}{epp_updated:,.2f}  |  ADD below ~{CUR}{SCENARIOS['BASE'][2]*0.85:,.2f}  |  TRIM above {CUR}{SCENARIOS['BULL'][2]:,.2f}")
print("═" * W)
print()

# ── EXPORT ────────────────────────────────────────────────────────────────────
summary = (
    f"{TICKER} (retrospective, {AS_OF}) {signal_full} — Ratio B {ratio_b:.2f}x ({ev['down']*100:.1f}% downside to Bear "
    f"${SCENARIOS['BEAR'][2]:.2f} / {ev['up']*100:+.1f}% upside to Bull ${SCENARIOS['BULL'][2]:.2f}) | "
    f"Adj composite {adj_composite:.2f} vs market {mkt_composite:.2f}: gap {adj_gap:+.2f} [{_verdict}] | "
    f"{epp_gap_pct:+.0f}% above the EPP floor ${epp_updated:,.2f} ({EPP_MIN_PE:.0f}x {FY_E_S} ${EPP_TODAY_EPS:.2f}) | "
    f"Conservative 2-yr case: {cons_total_ret:+.1f}% total ({cons_annual_ret:+.1f}%/yr) | "
    f"At {PE_NOW:.1f}x {FY_E_S} the 15% hurdle price ${market_target_ev:,.2f} sits {_band}; "
    f"{EPS_LABEL} Revenue {L['sales_pct']:+.1f}% YoY in {L['quarter']}, forward revenues {_pct_range(*FWD_GUIDE)} ({FWD_GUIDE_LABEL}); {THEME_SUMMARY}."
)
RESULT = {
    "ticker":           TICKER,
    "company":          COMPANY,
    "date":             AS_OF,
    "price":            CURRENT_PRICE,
    "signal":           signal_full,
    "signal_short":     signal_short,
    "epp":              round(epp_updated, 2),
    "epp_gap_pct":      round(epp_gap_pct, 1),
    "epp_adj":          epp_adj,
    "ratio_b":          ratio_b,
    "ratio_b_fmt":      f"{ratio_b:.2f}x",
    "proxy_composite":  round(proxy_composite, 3),
    "sca":              round(sca, 3),
    "adj_composite":    round(adj_composite, 3),
    "market_composite": mkt_composite,
    "adj_gap":          adj_gap,
    "valuation":        _verdict,
    "cons_return_2yr":  round(cons_total_ret, 1),
    "scenarios":        {k: {"eps": v[0], "pe": v[1], "price": v[2], "desc": v[3]} for k, v in SCENARIOS.items()},
    "rules":            {"scenario_cagr": {k: round(v, 4) for k, v in SCENARIO_CAGR.items()},
                         "epp_pe": EPP_MIN_PE, "valuation_score": VALUATION_SCORE, "growth_score": GROWTH_SCORE,
                         "cons_eps_cagr": round(CONS_EPS_CAGR, 4), "cons_exit_pe": CONS_EXIT_PE},
    "robustness":       robustness,
    "summary":          summary,
}
