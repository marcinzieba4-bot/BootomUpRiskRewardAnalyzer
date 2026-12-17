"""Reproduce the 1996–2006 Berkshire training-period ledger from printed tables.

Run with Python 3 and redirect standard output to annual.json. Report page
numbers are printed folios. For each value use the latest comparative column
of the relevant table available by 4 January 2008. Annual report dates are
the SEC filing dates of the corresponding 10-K, used as availability bounds.
The earnings history before 2002 includes goodwill amortization.
"""
import json

# Report year: 10-K filing date, SEC accession (CIK 1067983), printed pages
# for Consolidated Statements of Earnings and Results of Operations in MD&A,
# and the Selected Financial Data table (where used).
REPORTS = {
    1998: ('1999-03-30', '0000950150-99-000379', 23, 42, None),
    1999: ('2000-03-29', '0000950150-00-000239', 23, 43, None),
    2000: ('2001-03-30', '0000950150-01-000114', 25, 46, 22),
    2001: ('2002-03-29', '0000950150-02-000303', 23, 47, 20),
    2002: ('2003-03-27', '0000950150-03-000377', 28, 52, 24),
    2003: ('2004-03-12', '0000950150-04-000327', 27, 52, 24),
    2004: ('2005-03-15', '0000950129-05-002423', 30, 57, 27),
    2005: ('2006-03-13', '0000950129-06-002521', 28, 56, 55),
    2006: ('2007-03-01', '0000950134-07-004573', 28, 54, 53),
}

# Selected Financial Data for the Past Five Years. Dollars in millions,
# except GAAP Class A EPS. The third amount is the after-tax gain disclosed
# under Earnings in AR2000/2001 and in the table footnote from AR2002.
#         total,  gains, after tax, premiums,  net,  EPS
SELECTED = {
    1996: (10500, 2484, 1605,  4118,  2489, 2065),
    1997: (10430, 1106,  704,  4761,  1901, 1542),
    1998: (14014, 2415, 1553,  5481,  2830, 2262),
    1999: (24890, 1247,  809, 14306,  1557, 1025),
    2000: (34849, 4499, 2746, 19343,  3328, 2185),
    2001: (38593, 1624,  923, 17905,   795,  521),
    2002: (42235,  838,  566, 19182,  4286, 2795),
    2003: (63859, 4083, 2729, 21493,  8151, 5309),
    2004: (74382, 3471, 2259, 21085,  7308, 4753),
    2005: (81663, 5408, 3530, 21997,  8528, 5538),
    2006: (98539, 2635, 1709, 23964, 11015, 7144),
}

# Consolidated Statements of Earnings: average Class A equivalent shares.
# MD&A: after-tax insurance underwriting and investment income, USD millions.
DETAILS = {
    1996: (1205257,   143,  593),
    1997: (1233192,   298,  704),
    1998: (1251363,   171,  731),
    1999: (1519703,  -897, 1769),
    2000: (1522933, -1041, 1946),
    2001: (1527234, -2654, 1968),
    2002: (1533294,  -284, 2096),
    2003: (1535405,  1114, 2276),
    2004: (1537716,  1008, 2045),
    2005: (1539775,    27, 2412),
    2006: (1541807,  2485, 3120),
}


def ledger():
    sources, annual = {}, {}
    for year, (filed, accession, stmt, mda, table) in REPORTS.items():
        title = (f'Berkshire Hathaway FY{year} annual report, earnings p. {stmt}, '
                 f'MD&A p. {mda}')
        if table:
            title += f', selected financial data p. {table}'
        sources[f'BRKH{year}'] = {
            'url': f'https://www.berkshirehathaway.com/{year}ar/{year}ar.pdf',
            'published': filed,
            'title': f'{title} (10-K {accession})',
        }

    for year, (total, gains, after_tax, premiums, net, eps) in SELECTED.items():
        summary, detail = min(year + 4, 2006), min(year + 2, 2006)
        shares, uw, ii = DETAILS[year]
        assert abs(net * 1_000_000 / shares - eps) < 1
        label = 'investment and derivative' if summary >= 2005 else 'investment'
        annual[str(year)] = {
            'sources': [f'BRKH{y}' for y in sorted({summary, detail})],
            'revenue': total, 'premiums': premiums,
            'uw': uw, 'ii': ii, 'net': net,
            'eps': eps, 'shares': shares,
            'note': (f'FY{summary} report, five-year table. Revenue {total} incl. '
                     f'{label} gains {gains}. Net {net} incl. after-tax gains '
                     f'{after_tax}. FY{detail} report for average shares and '
                     'after-tax insurance results.'),
        }
    return {'sources': sources, 'annual': annual}


if __name__ == '__main__':
    print(json.dumps(ledger(), indent=2))
