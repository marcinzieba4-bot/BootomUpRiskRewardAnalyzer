#!/usr/bin/env python3
# Generated from dated Morgan Stanley facts, as of 2024-11-15.

TICKER = 'MS'
COMPANY = 'Morgan Stanley'
EXCHANGE = 'NYSE'
AS_OF = '2024-11-15'
PRICE_DATE = '2024-11-15'
METHODOLOGY = 'house v2 (EPP-distance adjustment), 6-section format; retro method r2; Morgan Stanley rule T'
SOURCES = [{'id': 'H97', 'published': '2002-02-15', 'title': 'Morgan Stanley Dean Witter FY2001 10-K405', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000095013002000910/0000950130-02-000910.txt', 'supports': 'Selected Financial Data, Item 6, FY1997. Diluted shares from FY1999 10-K405 Exhibit 11, Jan 2000 split basis.', 'filed': '2002-02-14', 'shares_url': 'https://www.sec.gov/Archives/edgar/data/895421/000095013000000882/0000950130-00-000882.txt', 'shares_filed': '2000-02-25'}, {'id': 'H98', 'published': '2003-02-19', 'title': 'Morgan Stanley FY2002 10-K', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000095013003001275/0000950130-03-001275.txt', 'supports': 'Selected Financial Data, Item 6, FY1998. Diluted shares from FY1999 10-K405 Exhibit 11, Jan 2000 split basis.', 'filed': '2003-02-19', 'shares_url': 'https://www.sec.gov/Archives/edgar/data/895421/000095013000000882/0000950130-00-000882.txt', 'shares_filed': '2000-02-25'}, {'id': 'H99', 'published': '2004-10-29', 'title': 'Morgan Stanley October 2004 8-K', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312504180764/0001193125-04-180764.txt', 'supports': 'Selected Financial Data, Exhibit 99.4, FY1999. Diluted shares from FY1999 10-K405 Exhibit 11, Jan 2000 split basis.', 'filed': '2004-10-28', 'shares_url': 'https://www.sec.gov/Archives/edgar/data/895421/000095013000000882/0000950130-00-000882.txt', 'shares_filed': '2000-02-25'}, {'id': 'H00', 'published': '2005-10-13', 'title': 'Morgan Stanley October 2005 8-K', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312505200365/0001193125-05-200365.txt', 'supports': 'Selected Financial Data, Exhibit 99.4, FY2000. Diluted shares from FY2001 10-K405, Consolidated Statements of Income.', 'filed': '2005-10-12', 'shares_url': 'https://www.sec.gov/Archives/edgar/data/895421/000095013002000910/0000950130-02-000910.txt', 'shares_filed': '2002-02-14'}, {'id': 'H01', 'published': '2006-02-13', 'title': 'Morgan Stanley FY2005 10-K', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312506028736/0001193125-06-028736.txt', 'supports': 'Selected Financial Data, Item 6, FY2001. Diluted shares from October 2004 8-K Exhibit 99.1, Consolidated Statements of Income.', 'filed': '2006-02-13', 'shares_url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312504180764/0001193125-04-180764.txt', 'shares_filed': '2004-10-28'}, {'id': 'H02_06', 'published': '2007-10-26', 'title': 'Morgan Stanley October 2007 8-K', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312507226045/0001193125-07-226045.txt', 'supports': 'Selected Financial Data, Exhibit 99.4, FY2002 to FY2006, recast after Discover spin-off. Diluted shares from October 2004 8-K Exhibit 99.1 for FY2002 and FY2003, this filing Exhibit 99.1 for FY2004 to FY2006.', 'filed': '2007-10-26', 'shares_url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312504180764/0001193125-04-180764.txt', 'shares_filed': '2004-10-28'}, {'id': 'R2013Q4', 'published': '2014-01-17', 'accepted_et': '2014-01-17T07:15:32-05:00', 'title': 'Q4 FY2013 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752314000120/0001157523-14-000120.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'FHFA13', 'published': '2014-02-05', 'title': 'Morgan Stanley 8-K FHFA settlement', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000095010314000764/0000950103-14-000764.txt', 'supports': 'Item 8.01. Incremental reserve and change to diluted continuing EPS in Q4 and FY2013.', 'filed': '2014-02-04', 'accepted_utc': '2014-02-04T21:25:27.000Z'}, {'id': 'K2013', 'published': '2014-02-26', 'accepted_et': '2014-02-25T16:34:54-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312514067354/0001193125-14-067354.txt', 'title': 'Morgan Stanley FY2013 Form 10-K', 'supports': 'Selected Financial Data, consolidated statements and diluted share counts. Business risks in Wealth Management JV.'}, {'id': 'R2014Q4', 'published': '2015-01-20', 'accepted_et': '2015-01-20T07:00:37-05:00', 'title': 'Q4 FY2014 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752315000138/0001157523-15-000138.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'K2014', 'published': '2015-03-02', 'accepted_et': '2015-03-02T09:16:58-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312515071980/0001193125-15-071980.txt', 'title': 'Morgan Stanley FY2014 Form 10-K', 'supports': 'Selected Financial Data, consolidated statements and diluted share counts. Business risks in Legal proceedings, Civil Division.'}, {'id': 'K2015', 'published': '2016-02-24', 'accepted_et': '2016-02-23T16:13:59-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312516473553/0001193125-16-473553.txt', 'title': 'Morgan Stanley FY2015 Form 10-K', 'supports': 'Selected Financial Data, consolidated statements and diluted share counts. Consolidated balance sheet at the fiscal year end. Business risks in Item 7, Executive Summary, Investment Management.'}, {'id': 'DOJ14', 'published': '2015-02-26', 'title': 'Morgan Stanley 8-K DOJ settlement', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000095010315001485/0000950103-15-001485.txt', 'supports': 'Item 2.02. Approximate increase in FY2014 reserves, exact change in annual continuing diluted EPS.', 'filed': '2015-02-25', 'accepted_utc': '2015-02-25T22:27:20.000Z'}, {'id': 'K14check', 'published': '2015-03-02', 'title': 'Morgan Stanley 10-K FY2014 financial statements', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312515071980/0001193125-15-071980.txt', 'supports': 'Item 6 and Note 24, exact reserve change and revised Q4. Basic share count from the release for the quarter with a loss.', 'filed': '2015-03-02', 'accepted_utc': '2015-03-02T14:16:58.000Z'}, {'id': 'R2015Q4', 'published': '2016-01-19', 'accepted_et': '2016-01-19T06:58:10-05:00', 'title': 'Q4 FY2015 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752316004228/0001157523-16-004228.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'K2016', 'published': '2017-02-28', 'accepted_et': '2017-02-27T17:05:04-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312517059212/0001193125-17-059212.txt', 'title': 'Morgan Stanley FY2016 Form 10-K', 'supports': 'Consolidated annual statements and comparatives from SEC CompanyFacts matched by accession. Consolidated balance sheet at the fiscal year end. Business risks in Item 7, Executive Summary, Wealth Management.'}, {'id': 'R2016Q4', 'published': '2017-01-17', 'accepted_et': '2017-01-17T08:15:18-05:00', 'title': 'Q4 FY2016 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752317000079/0001157523-17-000079.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'K2017', 'published': '2018-02-28', 'accepted_et': '2018-02-27T16:09:47-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312518060831/0001193125-18-060831.txt', 'title': 'Morgan Stanley FY2017 Form 10-K', 'supports': 'Consolidated annual statements and comparatives from SEC CompanyFacts matched by accession and Quarterly Results with revised tax provision. Consolidated balance sheet at the fiscal year end. Business risks in Item 7, Executive Summary, Wealth Management.'}, {'id': 'R2017Q4', 'published': '2018-01-18', 'accepted_et': '2018-01-18T08:15:22-05:00', 'title': 'Q4 FY2017 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752318000071/0001157523-18-000071.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend. Net discrete tax reconciliation includes the FY2016 comparative.'}, {'id': 'K2018', 'published': '2019-02-27', 'accepted_et': '2019-02-26T16:12:52-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000119312519051943/0001193125-19-051943.txt', 'title': 'Morgan Stanley FY2018 Form 10-K', 'supports': 'Consolidated annual statements and comparatives from SEC CompanyFacts matched by accession. Business risks in Item 7, Executive Summary, Wealth Management.'}, {'id': 'R2018Q4', 'published': '2019-01-17', 'accepted_et': '2019-01-17T07:50:32-05:00', 'title': 'Q4 FY2018 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752319000085/0001157523-19-000085.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'K2019', 'published': '2020-02-28', 'accepted_et': '2020-02-27T16:34:27-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000089542120000265/0000895421-20-000265.txt', 'title': 'Morgan Stanley FY2019 Form 10-K', 'supports': 'Consolidated annual statements and comparatives from SEC CompanyFacts matched by accession. Business risks in Competition.'}, {'id': 'R2019Q4', 'published': '2020-01-16', 'accepted_et': '2020-01-16T08:15:41-05:00', 'title': 'Q4 FY2019 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752320000072/0001157523-20-000072.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'K2020', 'published': '2021-03-01', 'accepted_et': '2021-02-26T16:23:40-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000089542121000286/0000895421-21-000286.txt', 'title': 'Morgan Stanley FY2020 Form 10-K', 'supports': 'Consolidated annual statements and comparatives from SEC CompanyFacts matched by accession. Business risks in Item 1, E*TRADE and Item 1A, acquisitions.'}, {'id': 'R2020Q4', 'published': '2021-01-20', 'accepted_et': '2021-01-20T08:15:44-05:00', 'title': 'Q4 FY2020 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752321000058/0001157523-21-000058.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'K2021', 'published': '2022-02-25', 'accepted_et': '2022-02-24T16:06:17-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000089542122000400/0000895421-22-000400.txt', 'title': 'Morgan Stanley FY2021 Form 10-K', 'supports': 'Consolidated annual statements and comparatives from SEC CompanyFacts matched by accession. Business risks in Item 1, Eaton Vance and Competition.'}, {'id': 'R2021Q4', 'published': '2022-01-19', 'accepted_et': '2022-01-19T08:15:26-05:00', 'title': 'Q4 FY2021 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752322000068/0001157523-22-000068.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'K2022', 'published': '2023-02-27', 'accepted_et': '2023-02-24T16:05:43-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000089542123000284/0000895421-23-000284.txt', 'title': 'Morgan Stanley FY2022 Form 10-K', 'supports': 'Consolidated annual statements and comparatives from SEC CompanyFacts matched by accession. Business risks in Wealth Management, Net Interest and Competition.'}, {'id': 'R2022Q4', 'published': '2023-01-17', 'accepted_et': '2023-01-17T08:15:27-05:00', 'title': 'Q4 FY2022 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752323000051/0001157523-23-000051.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'K2023', 'published': '2024-02-23', 'accepted_et': '2024-02-22T16:08:52-05:00', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000089542124000300/0000895421-24-000300.txt', 'title': 'Morgan Stanley FY2023 Form 10-K', 'supports': 'Consolidated annual statements and comparatives from SEC CompanyFacts matched by accession. Business risks in Institutional Securities, Investment Banking and Item 1A, Competition.'}, {'id': 'R2023Q4', 'published': '2024-01-16', 'accepted_et': '2024-01-16T08:15:31-05:00', 'title': 'Q4 FY2023 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000115752324000060/0001157523-24-000060.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'R2024Q2', 'published': '2024-07-16', 'accepted_et': '2024-07-16T07:36:51-04:00', 'title': 'Q2 FY2024 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000089542124000398/0000895421-24-000398.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'R2024Q3', 'published': '2024-10-16', 'accepted_et': '2024-10-16T07:28:47-04:00', 'title': 'Q3 FY2024 results (Morgan Stanley 8-K)', 'url': 'https://www.sec.gov/Archives/edgar/data/895421/000089542124000484/0000895421-24-000484.txt', 'supports': 'Exhibits 99.1 and 99.2, consolidated statements, segment and per-share data, balance sheet and common dividend'}, {'id': 'Y0', 'published': '2024-11-15', 'title': 'Yahoo Finance daily MS and S&P 500 prices', 'url': 'https://finance.yahoo.com/quote/MS/history', 'supports': 'Prices and market statistics through this date'}]
PIT_PROFILE = {'kind': 'DURABLE', 'risk': 2, 'why': 'FY2023 net revenue included $23.06B in Institutional Securities, $26.27B in Wealth Management and $5.37B in Investment Management before eliminations. Client relationships and management fees diversify the franchise beyond trading and underwriting. That supports DURABLE and obsolescence risk 2 even though earnings are sensitive to capital markets. FY2023 10-K (2024-02-23, Institutional Securities, Investment Banking and Item 1A, Competition) cites “Net revenues of $4,578 million in 2023 decreased 13%”. Lower investment banking revenue shows the sensitivity of advice and underwriting to deal activity. A recovery in issuance could coincide with lower execution fees. The reporting segments have no core business in IT services (OFFSHORE), on-premise technology (CLOUD), retail distribution (ECOMMERCE), pay TV (STREAMING), fossil fuel production (ENERGY_TRANSITION), combustion vehicles (EV), food and medical devices (GLP1). CRYPTO watch. The FY2023 10-K identifies a competitive risk (“access to digital asset capabilities and services”). Monitor whether clients bypass brokerage and custody services through digital assets. The filing alone gives no market evidence of displacement. GENAI watch. The FY2023 10-K identifies a competitive risk (“including generative artificial intelligence, will likely continue the pressure on revenues”). Monitor execution pricing and whether clients replace paid advice or trading services with automation. The filing alone gives no market evidence of displacement.', 'theme_watch': [{'theme': 'CRYPTO', 'status': 'live, company-acknowledged, no market read', 'reason': 'The FY2023 10-K identifies a competitive risk (“access to digital asset capabilities and services”). Monitor whether clients bypass brokerage and custody services through digital assets. The filing alone gives no market evidence of displacement.', 'evidence': ['K2023']}, {'theme': 'GENAI', 'status': 'live, company-acknowledged, no market read', 'reason': 'The FY2023 10-K identifies a competitive risk (“including generative artificial intelligence, will likely continue the pressure on revenues”). Monitor execution pricing and whether clients replace paid advice or trading services with automation. The filing alone gives no market evidence of displacement.', 'evidence': ['K2023']}], 'evidence': ['K2023', 'R2023Q4']}
FILING_RISK = 'FY2023 10-K (2024-02-23, Institutional Securities, Investment Banking and Item 1A, Competition) cites “Net revenues of $4,578 million in 2023 decreased 13%”. Lower investment banking revenue shows the sensitivity of advice and underwriting to deal activity. A recovery in issuance could coincide with lower execution fees.'
REQUIRED_RETURN = 0.15
HORIZON_YEARS = 2
CURRENT_PRICE = 134.06
PE_PCTL = {'p5': 7.6, 'p10': 8.3, 'p25': 9.6, 'median': 11.9, 'p75': 14.0, 'p90': 17.6, 'max': 25.9}
PE_NOW_PCTL = 100
WINDOW_LABEL = '10-yr'
YEARLY_MIN_PE = [('2014', 21.8, '2014-12-01'), ('2015', 10.7, '2015-09-29'), ('2016', 7.5, '2016-02-11'), ('2017', 11.3, '2017-04-13'), ('2018', 8.0, '2018-12-24'), ('2019', 7.9, '2019-08-15'), ('2020', 4.2, '2020-03-23'), ('2021', 8.2, '2021-01-29'), ('2022', 11.5, '2022-06-17'), ('2023', 13.6, '2023-10-27'), ('2024', 16.2, '2024-01-18')]
VOL_ANNUAL_PCT = 0.262
VOL_BETA = 1.03
VOL_52W_LOW = 76.33
VOL_52W_HIGH = 134.91
REF_LOW = 76.88
REF_LOW_LABEL = 'November'
EPS_NORM = {2014: 1.61, 2015: 2.91, 2016: 2.88, 2017: 3.6, 2018: 4.61, 2019: 4.98, 2020: 6.58, 2021: 8.22, 2022: 6.36, 2023: 5.18}
EPS_EXCLUDED = {}
REVENUE_HIST = {2014: 34.275, 2015: 35.155, 2016: 34.631, 2017: 37.945, 2018: 40.107, 2019: 41.538, 2020: 48.757, 2021: 59.755, 2022: 53.668, 2023: 54.143}
SHARES_HIST = {2014: 1971.0, 2015: 1953.0, 2016: 1887.0, 2017: 1821.0, 2018: 1738.0, 2019: 1640.0, 2020: 1624.0, 2021: 1814.0, 2022: 1713.0, 2023: 1646.0}
FY_E = 'FY2024E'
FY_E_S = 'FY24E'
FY_H = 'FY2026E'
FY_PREV = 'FY2023'
PREV_FY_MARGIN = 21.818148237075892
CHECK_PRETAX_MARGIN = 21.818148237075892
TAX_RATE = 0.2186574113265047
CONS_DIVIDEND = 3.7
VOL_DIVIDEND = 3.7
RULE_T = {'sales_pct': (-73, -29, 15, 34), 'comp_bp': (690, 380, 80, -240), 'expense_gap_pp': (15, 8, 0, -12), 'leverage_change': (7.7, 4.3, 0.9, -0.9), 'pretax_margin_bp': (-1230, -630, -30, 530)}
LATEST = {'sales_pct': 15.896933624651544, 'expense_pct': 10.896537922753646, 'comp_bp': -94.57388716314685, 'expense_gap_pp': -5.000395701897897, 'leverage': 12.137611315329918, 'leverage_change': 0.35451266699455175, 'pretax_margin_bp': 374.46625333466073, 'comp_share': 43.76909575505428, 'pretax_margin': 27.439381135019175, 'quarter': 'Q3 FY2024', 'release': '2024-10-16', 'sales_b': 15.383, 'net_revenue_m': 15383, 'eps_q': 1.88, 'eps_q_prior': 1.38, 'seq_pct': 2.4235967774152822}
PREV_SALES = (11.607341903841872, 'Q2 FY2024')
EPP_TODAY_EPS = 5.18
EPS_LABEL = 'No numeric EPS guide. FY2023 reported diluted EPS, continuing operations where separately stated.'
FWD_GUIDE = (15.9, 15.9)
FWD_GUIDE_LABEL = 'Q3 FY2024 net revenue'
FWD_PERIOD = 'Q3 FY2024'
FWD_BASIS_SHORT = 'quarterly net revenue YoY'
GUIDE_TEXT = 'No numeric consolidated revenue, EPS or margin guide in the covered filings. Use the latest comparable net revenue growth and no margin step.'
MARGIN_GUIDED = False
FY_MARGIN_BASE = 21.818148237075892
FY_REVENUE_B = 62.751737000000006
FY_REVENUE_LABEL = 'Q3 FY2024 net revenue YoY, no numerical fiscal-year guide in available filings'
SHARES_DIL_B = 1.609
GROUPS = [('Institutional Securities', 23.06, -5.464682490878525), ('Wealth Management', 26.268, 7.580783880083541), ('Investment Management', 5.37, -0.09302325581395099), ('Intersegment Eliminations', -0.555, None)]
GROUPS_BASIS = 'FY2023 segment revenue weights'
NEXT_PRINT = 'Next earnings report'
SHARE_GAIN_TEXT = 'Franchise: investment banking, trading and wealth management'
BALANCE_TEXT = 'Shareholders’ equity $103.65B, assets-to-equity 12.1x'
REVENUE_TEXT = 'Current and comparative quarters use the release and subsequent dated revisions where available.'
QUARTER_TABLE = 'Quarterly figures in USD millions · compensation 6,733 · expenses 11,083 · income taxes 995 · assets 1,258,027 · shareholders’ equity 103,647'
CAPITAL_RETURN = 'Annualized regular dividend $3.70 per share'
THEME_FACTORS = []
THEME_SIGNAL_NAME = 'Watch CRYPTO and GENAI'
THEME_SIGNAL_TRIGGER = 'New channels erode fee income'
THEME_SUMMARY = 'CRYPTO and GENAI on watch, no identified market repricing'
CATALYST_3 = '  (3) Compare completed mandates and underwriting volume with fees earned.'
CATALYST_4 = '  (4) Balance sheet leverage — assets relative to shareholders’ equity'


# ═════════════════════════════════════════════════════════════════════════════
# ENGINE — identical in every retrospective; everything above is dated facts.
# FROZEN RULES (retro method r2): scenario inputs are derived from the facts
# above, never chosen by hand, so no later knowledge can enter through them.
# Investment-bank sibling of jpm_engine.py.tmpl. Rules R1-R5, scoring,
# robustness and export are the same. Morgan Stanley's five signals use its own filings.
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
    ('Net revenue growth', '% YoY', *RULE_T['sales_pct'], LATEST['sales_pct'], True,
     'Markets and transaction revenues weaken'),
    ('Compensation share of revenue', 'bp YoY', *RULE_T['comp_bp'], LATEST['comp_bp'], False,
     'Compensation absorbs more positive net revenue'),
    ('Expense growth less revenue', 'pp', *RULE_T['expense_gap_pp'], LATEST['expense_gap_pp'], False,
     'Operating expenses do not fall as fast as revenue'),
    ('Assets-to-equity leverage', 'x YoY', *RULE_T['leverage_change'], LATEST['leverage_change'], False,
     'Assets rise relative to shareholders’ equity'),
    ('Pre-tax margin change', 'bp YoY', *RULE_T['pretax_margin_bp'], LATEST['pretax_margin_bp'], True,
     'Operating expenses take more positive net revenue'),
    (THEME_SIGNAL_NAME, '/4', 1.0, 2.0, 3.0, 4.0, 2.0, True, THEME_SIGNAL_TRIGGER),
]
WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]
CONS_SIGNALS = [(i, s[3], f'BASE floor (vs {_now(s[6], s[1].split()[0])} now)') for i, s in enumerate(SIGNALS)]

# ── SEGMENT BRIDGE (current-FY revenues split pro rata to the latest annual actuals; bear flat, bull at the historical revenue CAGR) ──
_basis = sum(v for _, v, _ in GROUPS)
SEGMENTS = [(n, (f"{lc:+.1f}% revenue in {GROUPS_BASIS.split()[0]}" if lc is not None else      # a segment new that year:
                 f"growth comparison unavailable"),                       # no growth to show
             round(FY_REVENUE_B * v / _basis, 2),
             round(FY_REVENUE_B * v / _basis, 2), round(FY_REVENUE_B * v / _basis * (1 + REV_CAGR_10Y) ** 2, 2))
            for n, v, lc in GROUPS]
CHECK_MARGIN = {"CUR": CHECK_PRETAX_MARGIN / 100, "BEAR": CHECK_PRETAX_MARGIN / 100, "BULL": CHECK_PRETAX_MARGIN / 100 + 0.004}
SHARES_HORIZON_B = SHARES_DIL_B * (1 - BUYBACK) ** 2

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
cons_annual_ret = ((1 + cons_total_ret / 100) ** (1 / HORIZON_YEARS) - 1) * 100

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
_rev_move = (f"net revenue went from {_now(PREV_SALES[0], '%')} ({PREV_SALES[1]}) to "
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
    seg_name = seg_name.removesuffix(' Group')
    print(f"  {seg_name[:28]:<28}  {CUR}{s_now:>6.2f}  {CUR}{s_bear:>5.2f}  {CUR}{s_bull:>5.2f}   "
          f"{s_bear-s_now:>+6.2f}   {s_bull-s_now:>+6.2f}")
    print(f"    {seg_desc}")
print("  " + "─" * (W-2))
print(f"  {'TOTAL':<28}  {CUR}{tot_now:>6.2f}  {CUR}{tot_bear:>5.2f}  {CUR}{tot_bull:>5.2f}   "
      f"{tot_bear-tot_now:>+6.2f}   {tot_bull-tot_now:>+6.2f}")
_fyg = FY_REVENUE_B / REVENUE_HIST[max(REVENUE_HIST)] - 1
print(f"  {FY_E} = {FY_PREV} ${REVENUE_HIST[max(REVENUE_HIST)]:.3f}B × (1 {'+' if _fyg >= 0 else '−'} {abs(_fyg)*100:.1f}%: {FY_REVENUE_LABEL}); "
      f"split pro rata to {GROUPS_BASIS}")
print(f"  {L['quarter']} ({L['release']}): net revenue ${L['sales_b']:.3f}B, "
      f"{_now(L['sales_pct'], '%')} YoY, {_now(L['seq_pct'], '%')} QoQ; operating expenses {_now(L['expense_pct'], '%')} YoY")
print(f"  Compensation share {_now(L['comp_share'], '%')} ({_now(L['comp_bp'], 'bp')} YoY); "
      f"assets-to-equity {L['leverage']:.1f}x ({_now(L['leverage_change'], 'x')} YoY)")
print(f"  Pre-tax margin {_now(L['pretax_margin'], '%')} ({_now(L['pretax_margin_bp'], 'bp')} YoY); "
      f"diluted EPS {_usd(L['eps_q'])} vs {_usd(L['eps_q_prior'])}")
print(f"  {QUARTER_TABLE}")
print(f"  {REVENUE_TEXT}")
print(f"  {GUIDE_TEXT}")
print(f"  {FILING_RISK}")
for theme in PIT_PROFILE["theme_watch"]:
    print(f"  Watch {theme['theme']} — {theme['reason']}")

# This EPS bridge uses the prior pre-tax margin and is a display check only.
tax_factor = f"(1 {'−' if TAX_RATE >= 0 else '+'} {abs(TAX_RATE)*100:.2f}%)"
eps_current = tot_now * CHECK_MARGIN["CUR"] * (1 - TAX_RATE) / SHARES_DIL_B
eps_bear = tot_bear * CHECK_MARGIN["BEAR"] * (1 - TAX_RATE) / SHARES_HORIZON_B
eps_bull = tot_bull * CHECK_MARGIN["BULL"] * (1 - TAX_RATE) / SHARES_HORIZON_B
print(f"\n  Bridge checks use {FY_PREV} pre-tax margin and effective tax rate. BULL adds 40 bp to margin.")
print("  These checks omit preferred dividends and noncontrolling interests. Scenarios use normalized EPS.")
print(f"  {FY_E} EPS check:  {CUR}{tot_now:.3f}B × {CHECK_MARGIN['CUR']*100:.2f}% pre-tax × {tax_factor} ÷ {SHARES_DIL_B:.4f}B"
      f"  ≈  {_usd(eps_current)}")
print(f"  {FY_H} BEAR check: {CUR}{tot_bear:.3f}B × {CHECK_MARGIN['BEAR']*100:.2f}% pre-tax × {tax_factor} ÷ {SHARES_HORIZON_B:.4f}B"
      f"  ≈  {_usd(eps_bear)}  (scenario {_usd(SCENARIOS['BEAR'][0])})")
print(f"  {FY_H} BULL check: {CUR}{tot_bull:.3f}B × {CHECK_MARGIN['BULL']*100:.2f}% pre-tax × {tax_factor} ÷ {SHARES_HORIZON_B:.4f}B"
      f"  ≈  {_usd(eps_bull)}  (scenario {_usd(SCENARIOS['BULL'][0])})")
print(f"  Every 1pp of pre-tax margin ≈ {CUR}{tot_now*0.01*(1-TAX_RATE)/SHARES_DIL_B:.3f} EPS ≈ {CUR}{tot_now*0.01*(1-TAX_RATE)/SHARES_DIL_B*PE_PCTL['median']:.2f}/share at the median P/E")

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
print(f"  Market composite:   {mkt_composite:.2f} / 4.00  (closest grid fit to the {REQUIRED_RETURN*100:.0f}% hurdle)")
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
  rising compensation share and balance-sheet leverage would add downside risk.""")

print(f"\n  ③ UPDATED EPP  (floor anchored on TODAY's fundamentals × trough multiple)")
print("  " + "─" * (W-2))
print(f"  Today's normalized EPS:          {CUR}{EPP_TODAY_EPS:.2f}  ({EPS_LABEL})")
print(f"  Min viable P/E at panic:          {EPP_MIN_PE:.0f}x  [median of calendar-year P/E lows: " +
      ", ".join(f"{y} {pe:.1f}x" for y, pe, _ in YEARLY_MIN_PE) + "]")
print(f"  {'─'*60}")
print(f"  UPDATED EPP:                     {CUR}{epp_updated:,.2f}/share")
print(f"  Current {CUR}{CURRENT_PRICE:,.2f} vs Updated EPP {CUR}{epp_updated:,.2f}:  {epp_gap_pct:+.0f}%  {epp_label}")
print(f"  Bear {CUR}{SCENARIOS['BEAR'][2]:,.2f} vs Updated EPP {CUR}{epp_updated:,.2f}:  {bear_vs_epp_pct:+.0f}%  "
      f"{'← bear sits below the floor' if bear_vs_epp_pct < 0 else '✓ bear stays above the floor'}")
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
print(f"  Conservative total return:  {cons_total_ret:+.1f}% over 2yr  = {cons_annual_ret:+.1f}%/yr CAGR")
_be_eps = (CURRENT_PRICE - cons_div_2yr) / CONS_EXIT_PE
_be_g   = ((_be_eps / EPP_TODAY_EPS) ** 0.5 - 1) * 100
if PE_NOW > CONS_EXIT_PE * 1.10:
    print(f"""
  {CONS_EPS_CAGR*100:.1f}% EPS growth is what is left once the premium multiple ({PE_NOW:.1f}x)
  mean-reverts to {CONS_EXIT_PE:.0f}x. Breakeven at {CONS_EXIT_PE:.0f}x needs {FY_H} EPS of {CUR}{_be_eps:.2f},
  i.e. {_be_g:.1f}%/yr — a lower exit multiple raises the earnings needed to break even.""")
else:
    print(f"""
  At {PE_NOW:.1f}x today, the conservative case assumes an exit at {CONS_EXIT_PE:.0f}x.
  Breakeven at that multiple needs {FY_H} EPS of {CUR}{_be_eps:.2f},
  or {_be_g:.1f}%/yr from the normalized EPS base.""")

print(f"\n  ⑤ VOLATILITY CONTEXT  (1-yr)")
print("  " + "─" * (W-2))
print(f"  52-week range:        {CUR}{VOL_52W_LOW:,.2f}  –  {CUR}{VOL_52W_HIGH:,.2f}  (at {(CURRENT_PRICE-VOL_52W_LOW)/(VOL_52W_HIGH-VOL_52W_LOW)*100 if VOL_52W_HIGH > VOL_52W_LOW else 100:.0f}% of range)")
print(f"  Annual dividend:      {CUR}{VOL_DIVIDEND:.2f}/share  (yield {VOL_DIVIDEND/CURRENT_PRICE*100:.1f}%)")
print(f"  Realized vol:         {VOL_ANNUAL_PCT*100:.0f}% annualized (1-yr daily log returns)")
print(f"  Beta vs broad market: {VOL_BETA:.2f}")
print(f"  1-sigma range (1yr):  {CUR}{CURRENT_PRICE - sigma_1yr:,.2f}  –  {CUR}{CURRENT_PRICE + sigma_1yr:,.2f}  ({CUR}{CURRENT_PRICE:,.2f} ± {VOL_ANNUAL_PCT*100:.0f}%)")
print(f"  2-sigma range (1yr):  {CUR}{CURRENT_PRICE - 2*sigma_1yr:,.2f}  –  {CUR}{CURRENT_PRICE + 2*sigma_1yr:,.2f}")
print(f"  {'─'*60}")
print(f"  Bear {CUR}{SCENARIOS['BEAR'][2]:,.2f} is {-sigma_needed_bear:+.1f}σ from the current price (1-yr volatility scale)")
print(f"""  An investment bank whose earnings follow capital markets: the stock is {(CURRENT_PRICE/REF_LOW-1)*100:+.0f}% off its {REF_LOW_LABEL}
  low (52 weeks) while {_rev_move}.
  The current multiple is {PE_NOW:.1f}x against a {WINDOW_LABEL} median of {PE_PCTL['median']:.1f}x.""")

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
print(f"  Return to Bear {CUR}{SCENARIOS['BEAR'][2]:.2f} is {-ev['down']*100:+.1f}%. "
      f"Return to Bull {CUR}{SCENARIOS['BULL'][2]:.2f} is {ev['up']*100:+.1f}%. "
      f"Ratio B {ratio_b:.2f}x  →  {signal_full}")
if math.isinf(ratio_b):
    print("  Ratio B is infinite because the Bull price offers no upside.")
print(f"  The {REQUIRED_RETURN*100:.0f}%/yr hurdle requires {CUR}{market_target_ev:,.2f} in two years, {_band}.")
print(f"  The closest market composite is {mkt_composite:.2f} against a model reading of {adj_composite:.2f}.")
_warnings = []
if abs(mkt_ev - market_target_ev) > 0.01 * market_target_ev:
    _warnings.append(f"Closest grid EV {CUR}{mkt_ev:,.2f} misses the hurdle target by "
                     f"{CUR}{abs(mkt_ev - market_target_ev):,.2f}. Interpret the composite gap with caution.")
else:
    print(f"  At that level, {_read}.")
for lower, higher in (("BEAR", "BASE"), ("BASE", "BULL"), ("BULL", "XBULL")):
    if SCENARIOS[higher][2] < SCENARIOS[lower][2]:
        _warnings.append(f"Scenario prices are inverted. {higher} at {CUR}{SCENARIOS[higher][2]:,.2f} "
                         f"is below {lower} at {CUR}{SCENARIOS[lower][2]:,.2f}.")
for message in _warnings:
    print(f"  Warning — {message}")

# ── ⑦ ROBUSTNESS (retrospective-only: is the verdict an artefact of one input?) ──
P = PE_PCTL
VARIANTS = [
    ("Main case",                                  dict()),
    ("Multiples one band richer (p25/p75/p90/max)", dict(scenarios=build_scenarios(pe={"BEAR": P["p25"], "BASE": P["p75"], "BULL": P["p90"], "XBULL": P["max"]}))),
    ("Multiples one band cheaper (p5/p25/med/p75)", dict(scenarios=build_scenarios(pe={"BEAR": P["p5"], "BASE": P["p25"], "BULL": P["median"], "XBULL": P["p75"]}))),
    ("Scenario EPS × 1.015²",                      dict(scenarios=build_scenarios(eps_mult=1.015 ** 2))),
    ("Scenario EPS × 0.985²",                      dict(scenarios=build_scenarios(eps_mult=0.985 ** 2))),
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
print(f"  (2) Operating leverage — compensation share {_now(L['comp_share'], '%')} in {L['quarter']} "
      f"({_now(L['comp_bp'], 'bp')} YoY)")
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
    f"{epp_gap_pct:+.0f}% vs the EPP floor ${epp_updated:,.2f} ({EPP_MIN_PE:.0f}x {FY_E_S} ${EPP_TODAY_EPS:.2f}) | "
    f"Conservative 2-yr case: {cons_total_ret:+.1f}% total ({cons_annual_ret:+.1f}%/yr CAGR) | "
    f"At {PE_NOW:.1f}x {FY_E_S} the 15% hurdle price ${market_target_ev:,.2f} sits {_band}; "
    f"revenue {_now(L['sales_pct'], '%')} YoY in {L['quarter']}, forward revenues {_pct_range(*FWD_GUIDE)} ({FWD_GUIDE_LABEL}); {THEME_SUMMARY}."
    + "".join(f" {message}" for message in _warnings)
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
