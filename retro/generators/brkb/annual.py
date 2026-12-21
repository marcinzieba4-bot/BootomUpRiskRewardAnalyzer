"""Dated annual evidence behind the Berkshire bridge, profile and sensitivity."""
import copy
import re

from gen_early import SELECTED
from statements import figures


def index_pages(text, literal):
    """One-based PDF page, counting the cover. Whitespace can span lines."""
    for index, page in enumerate(text.split('\f'), 1):
        if literal in ' '.join(page.split()):
            return index
    raise ValueError(f'No PDF page for {literal!r}')


def revenue_groups(text, year, cols):
    """Map the current AND comparative column of the published earnings statement.

    Keep the statement's subtotals for finance and utilities through 2017.
    From 2018 investment gains are below total revenue and the statement
    gives separate railroad, energy and service lines. Do not mix formats.
    """
    s = re.sub('[. ]{2,}', ' ', text.replace('\xa0', ' '))
    rows = re.search(r'^\s*Insurance premiums earned[\s\S]{1,950}?Costs and expenses',
                     s, re.M | re.I)[0].splitlines()
    rows = [r.strip() for r in rows if r.strip()]

    def values(line):
        return figures(line, 3)[:2]

    def row(label):
        return next(r for r in rows if r.startswith(label))

    groups = {'Insurance premiums earned': values(rows[0]),
              'Sales and service': values(rows[1]),
              'Interest, dividends, other': values(row('Interest, dividend'))}
    if year < 2018:
        # Only the insurance & other section is shown by line. Finance
        # includes its own gains/losses inside the finance subtotal.
        start = next(i for i, r in enumerate(rows) if r.startswith(('Utilities', 'Railroad')))
        gains = [values(r) for r in rows[3:start-1]]
        assert len(gains) in (1, 2)
        groups['Investment gains / losses'] = list(map(sum, zip(*gains)))
        finance = rows.index(row('Finance and Financial'))
        name = 'Utilities and energy' if year < 2010 else 'Rail, utilities and energy'
        groups[name] = values(rows[finance-1])
        groups['Finance & financial products'] = values(rows[-3])
    else:
        groups['Leasing'] = values(row('Leasing'))
        rail = rows.index(row('Railroad, Utilities and Energy:'))
        groups['Rail freight'] = values(rows[rail+1])
        groups['Utility and energy'] = values(rows[rail+2])
        groups['Service and other income'] = values(rows[rail+3])
    for i, col in enumerate(cols[:2]):
        assert sum(v[i] for v in groups.values()) == col['revenue'], (year, groups, col)
    return groups


def opening_operating(calibration, sources):
    """Pre-window comparatives from the five-year table, as of FY2006."""
    result = {}
    for year in range(2002, 2006):
        row = calibration[str(year)]
        net, marks = row['net'], SELECTED[year][2]
        ids = row['sources']
        result[str(year)] = dict(
            published=max(sources[s]['published'] for s in ids), sources=ids,
            basis='Selected financial data, attributable earnings less after-tax investment and derivative gains',
            net=net, investment_gains=marks, other_exclusions=0, operating_earnings=net-marks,
            shares=row['shares'])
    return result


def annual_operating(text, release, actual, year, published, ids):
    """Original annual operating earnings. Never update these for later recasts."""
    s = re.sub('[. ]{2,}', ' ', text.replace('\xa0', ' '))
    mda = re.search(r'^\s*Insurance[\s–-]*underwriting[.$ _\t:…]+\(?\d.*\n'
                    r'([\s\S]{1,2200}?)Net earnings.*', s, re.M | re.I)[0]
    gains = figures(re.search('Investment .*gains.*', mda)[0], 3)[0]
    other = 0
    if year == 2017:
        other = figures(re.search('Tax Cuts and Jobs Act of 2017.*', mda)[0], 3)[0]
    elif year in (2018, 2020):
        other = figures(re.search('Impairment of intangible assets.*', release)[0], 4)[2]
    elif year == 2025:
        other = figures(re.search('Other-than-temporary impairment of investments.*', mda)[0], 3)[0]
    op = actual['net'] - gains - other
    basis = 'MD&A, attributable earnings less after-tax investment and derivative gains'
    if release:
        op_line = re.search(r'^\s*Operating earnings[.$ \t]+[\d,]+.*', release, re.M | re.I)
        assert figures(op_line[0], 4)[2] == op, (year, op_line[0], op)
        shares = re.search(r'Average (?:Class A equivalent|equivalent Class A) shares outstanding[.\s]+[\d,]+.*',
                           release, re.I)
        assert figures(shares[0], 4)[2] == actual['shares']
        basis = 'Year-end release, operating earnings, full-year column'
        if other:
            basis += ', also removes ' + ('Tax Act benefit' if year == 2017 else 'impairments')
    return dict(published=published, sources=list(ids), basis=basis, net=actual['net'],
                investment_gains=gains, other_exclusions=other, operating_earnings=op,
                shares=actual['shares'])


def revise_long_duration(text, vintage, published, source):
    """Apply the Q1 2023 10-Q's Item 5 on its publication date, never earlier."""
    assert 'ASU 2018-12' in text
    lines = text.split('Year ended December 31, 2021')[-1].split('Other comprehensive income:')[0]
    assert 'As revised' in lines
    amounts = {
        'premiums': figures(re.search('Insurance premiums earned.*', lines)[0], 6),
        'net': figures(re.search('Berkshire Hathaway shareholders.*', lines)[0], 6),
        'eps': figures(re.search(r'equivalent Class A share.*', text[text.index(lines):])[0], 6),
    }
    revised = copy.deepcopy(vintage)
    revised.update(source=source, published=published,
                   revision='Q1 FY2023 Form 10-Q, Item 5 p. 49. ASU 2018-12 revised FY2021 and FY2022. '
                            'The change in premiums is the entire revenue change. The after-tax change '
                            'in earnings is assigned to insurance underwriting.')
    for y, start in [('2021', 0), ('2022', 3)]:
        row = revised['fiscal_years'][y]
        for field, values in amounts.items():
            previous, delta, new = values[start:start+3]
            assert previous == row[field] and previous + delta == new, (y, field)
            row[field] = new
            if field == 'premiums':
                row['revenue'] += delta
                revised['groups']['Insurance premiums earned'][int(y == '2021')] = new
            if field == 'net':
                row['uw'] += delta
        assert abs(row['net'] * 1_000_000 / row['shares'] - row['eps']) < 1
        assert ('exclude_eps' in row) == (row['eps'] < 0)
        row['sources'].append(source)
    # Display the issuer's rounded Class B figures, while valuation uses
    # the higher-precision equivalent A share figures above divided by 1,500.
    class_b = re.search(r'equivalent Class B share.*', text[text.index(lines):])[0]
    cents = figures(class_b.replace('.', ''), 6)
    for i, y in enumerate(('2021', '2022')):
        before, step, after = cents[3*i:3*i+3]
        assert before + step == after and round(amounts['eps'][3*i+2] / 15) == after
        amounts_b = [f'${abs(c)/100:.2f}' if c >= 0 else f'(${abs(c)/100:.2f})' for c in (before, after)]
        revised['revision'] += f' FY{y} Class B EPS changed from {amounts_b[0]} to {amounts_b[1]}.'
    return revised


# Each fragment is checked against the SAME year's report when regenerating
# the ledger. Commentary is a judgement about exposure, never a score input.
DISCLOSURES = {
    2006: ('retroactive reinsurance contract with Equitas',
           'The Equitas agreement concerns claims on older policies. Its premium is outside the year-end float figure.'),
    2007: ('single reinsurance transaction with Equitas',
           'The Equitas premium makes a repeat of this year’s premium growth less likely.'),
    2008: ('long duration equity index put option contracts',
           'Changes in the value of long-dated equity puts can dominate underwriting results.'),
    2009: ('acquisition of BNSF on February 12, 2010',
           'BNSF adds a freight business with substantial capital needs.'),
    2010: ('BNSF became a wholly-owned subsidiary',
           'BNSF consolidation lifts reported revenue and adds freight cycle exposure.'),
    2011: ('earthquakes in Japan and New Zealand',
           'Earthquake losses in Japan and New Zealand show how claims can erode underwriting profit.'),
    2012: ('after-tax losses of approximately $725 million from Hurricane Sandy',
           'Hurricane Sandy cost about $725 million after tax. Catastrophe losses can recur.'),
    2013: ('purchase all of NV Energy and a major interest in H. J. Heinz',
           'NV Energy and the Heinz investment broaden the sources of non-insurance earnings.'),
    2014: ('BNSF disappointed many of its customers',
           'BNSF service failures put customer retention and capital spending in focus.'),
    2015: ('certain to lose significant coal volume',
           'Berkshire expects weaker coal traffic at BNSF.'),
    2016: ('Freight revenues from coal decreased 26.9%',
           'BNSF coal revenue fell 26.9%. Lower demand threatens rail utilization.'),
    2017: ('Revenues from coal increased 13.7%',
           'BNSF coal revenue rose 13.7%, leaving material exposure to utility fuel choices.'),
    2018: ('Revenues from coal in 2018 increased 4.3%',
           'BNSF coal revenue rose 4.3%. Power producers’ fuel choices still matter to rail earnings.'),
    2019: ('Revenues from coal decreased 7.4%',
           'BNSF coal revenue fell 7.4% on weaker pricing and volume.'),
    2020: ('Operating revenues from coal decreased 28.5%',
           'BNSF coal revenue fell 28.5%. Utility plant retirements were one of several causes.'),
    2021: ('retire an additional 16 coal generation units between 2022 and 2030',
           'Berkshire Hathaway Energy plans to retire another 16 coal generation units.'),
    2022: ('retire an additional 16 coal generation units between 2023 and 2030',
           'Berkshire Hathaway Energy still plans to retire another 16 coal generation units.'),
    2023: ('ceased coal operations at 18 coal generation units',
           'Berkshire Hathaway Energy has ended coal use at 18 generation units.'),
    2024: ('ceased coal operations at 18 generation units',
           'Berkshire Hathaway Energy reports 18 units off coal and plans more conversions or closures.'),
    2025: ('ceased coal operations at 22 generation units',
           'Berkshire Hathaway Energy reports 22 units off coal and plans further reductions.'),
}


def profile(text, year, source, published):
    # The group MD&A gives a comparison. In FY2006 a separate earlier
    # sentence gives $6.5B for a subset of policies. Never use that figure.
    matches = list(re.finditer(
        rf'Float (?:approximated|was approximately) \$([\d.]+) billion at December 31, {year}'
        rf'(?:,| and) \$[\d.]+ billion at December 31, {year-1}', ' '.join(text.split())))
    assert len(matches) == 1, (year, matches)
    match = matches[0]
    if year == 2006:
        assert 'our float had grown to $' + match[1] + ' billion' in ' '.join(text.split())
    fragment, read = DISCLOSURES[year]
    result = dict(source=source, published=published, fiscal_year=year,
                  float_b=float(match[1]), float_pdf_page=index_pages(text, match[0]),
                  quote=fragment, pdf_page=index_pages(text, fragment), assessment=read,
                  theme_watch=[])
    if year >= 2015:
        result['theme_watch'].append(dict(
            theme='ENERGY_TRANSITION', source=source, pdf_page=result['pdf_page'],
            why=('Lower coal demand could reduce rail traffic.' if year < 2021 else
                 'Replacing coal generation can raise utility capital spending.')))
    if year >= 2022:
        fuel = ('PTC also sells diesel fuel' if year == 2023 else
                'Pilot procures and sells diesel fuel')
        result['theme_watch'].append(dict(
            theme='EV', source=source, pdf_page=index_pages(text, fuel), quote=fuel,
            why='A shift to electric vehicles could reduce Pilot’s diesel sales. '
                'Berkshire also earns money from insurance, freight and manufacturing.'))
    return result
