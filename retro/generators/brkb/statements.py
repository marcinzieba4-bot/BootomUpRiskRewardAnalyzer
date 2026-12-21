"""Parse pdftotext -layout rows from Berkshire annual / interim reports."""
import re


def figures(line, count):
    nums = re.findall(r'\(\s*[\d,]+\)|\d[\d,]*|—|–', line.replace(',', ''))
    assert len(nums) >= count, (line, nums, count)
    return [0 if n in ('—', '–') else int(n.replace('(', '-').replace(')', '').replace(' ', ''))
            for n in nums[-count:]]


def tables(pdftext, year, quarter, source=None):
    # Consolidated statement and after-tax earnings breakdown, with comparatives.
    s = re.sub('[. ]{2,}', ' ', pdftext.replace('\xa0', ' '))
    stmt = re.search(r'^\s*Insurance premiums earned(.*\n)([\s\S]{1,950}?)Costs and expenses'
                     r'([\s\S]{1,2450}?)\n[^\n]*?average[^\n]*?outstanding.*', s, re.M | re.I)
    mda = re.search(r'^\s*Insurance[\s–-]*underwriting[.$ _\t:…]+\(?\d.*\n'
                    r'([\s\S]{1,2200}?)Net earnings.*', s, re.M | re.I)
    assert stmt and mda, (year, quarter)
    if source is not None:
        source['pdf_pages'] = {
            'earnings': 1 + s.count('\f', 0, stmt.start() + len(stmt[0]) - len(stmt[0].lstrip())),
            'after_tax_breakdown': 1 + s.count('\f', 0, mda.start() + len(mda[0]) - len(mda[0].lstrip())),
        }
    count = {1: 2, 2: 4, 3: 4, 4: 3}[quarter]
    revenue_block = stmt[2].strip().splitlines()
    revenue = next((l for l in revenue_block if l.strip().startswith('Total revenues')), revenue_block[-1])
    income = [l.strip() for l in mda[0].strip().splitlines() if l.strip()]
    assert 'investment income' in income[1].lower()
    income = [figures(re.sub(r'(?<=\d)\([12]\)', '', l), count) for l in income]
    assert [sum(col) for col in zip(*income[:-1])] == income[-1], (year, quarter, income)
    part = s[stmt.start():stmt.end()+200]
    eps = re.search(r'Net earnings (?:\(loss\) )?per (?:common share|share attributable|(?:average )?equivalent Class A share)[^$]+\$[^\n]+', part)
    assert eps, (year, quarter, part[-430:])
    cols = dict(revenue=figures(revenue, count), premiums=figures(stmt[1], count),
                uw=income[0], ii=income[1], net=income[-1], eps=figures(eps[0], count),
                shares=figures(stmt[0].strip().splitlines()[-1], count))
    if (year, quarter) == (2018, 3):
        # Actual A and B counts instead of equivalent A shares in this one report.
        class_b = figures(re.search('Average Class B shares outstanding.*', part)[0], count)
        cols['shares'] = [round(a + b / 1500) for a, b in zip(cols['shares'], class_b)]
    for ni, shares, per_a in zip(cols['net'], cols['shares'], cols['eps']):
        assert abs(ni * 1_000_000 / shares - per_a) < 1.1, (year, quarter, cols)
    if quarter == 4 and year <= 2020:
        note = s[re.search(r'(?i)Quarterly data\s+.*?summary of revenues', s).start():][:1200]
        if source is not None:
            source['pdf_pages']['quarterly_data'] = 1 + s.count('\f', 0, s.index(note))
        quarters = [figures(l, 4) for l in note.splitlines() if l.strip().startswith('Revenues')]
        assert [sum(row) for row in quarters] == cols['revenue'][:2], (year, quarters, cols['revenue'])
        cols['q4_revenue'] = [row[-1] for row in quarters] + [None]
    return [dict(zip(cols, values)) for values in zip(*cols.values())]
