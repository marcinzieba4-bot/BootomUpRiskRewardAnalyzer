"""Verizon consolidated statements. Amounts in USD millions, shares in millions."""

import re


def number(cell):
    cell = cell.strip().replace('$', '').replace(',', '').strip()
    if cell in ('—', '–', '-'):
        return 0
    if not cell or cell == '*':
        return None
    cell = cell.replace('(', '-').replace(')', '').strip()
    return float(cell) if '.' in cell else int(cell)


def find(rows, pattern, start=0, stop=None):
    for i in range(start, min(stop or len(rows), len(rows))):
        if re.search(pattern, rows[i], re.I):
            return i
    raise LookupError((pattern, start, stop, rows[start : start + 2]))


def cells(row):
    return row.split(' | ')[1:]


def statement(rows, column, start=0, annual=False, adjusted=False):
    for i in range(start, len(rows)):
        if re.match(r'^(Total )?Operating Revenues? \|', rows[i], re.I):
            if annual and len(cells(rows[i])) != 3:
                continue
            if any(re.match('^Operating Expenses', row, re.I) for row in rows[i + 1 : i + 4]):
                break
    else:
        raise LookupError('no consolidated statement')
    end = i + 37
    oi = find(rows, r'^Operating Income.*? \|', i, i + 14)
    da = find(rows, r'^Depreciation and amortization', i, oi)
    interest = find(rows, r'^Interest expense', oi, end)
    find(rows, r'income tax.*\|', interest + 1, end)
    diluted = find(rows, r'^Diluted .*per.*Share', interest, end)
    shares = find(rows, r'^Weighted.*share', diluted, diluted + 10) if not adjusted else None

    def get(n):
        if n == shares and not cells(rows[n]):
            return number(rows[n + 1].split(' | ')[column])
        pos = column - 1 if n == shares and column >= 3 and not annual and len(cells(rows[n])) == 4 else column
        return number(cells(rows[n])[pos])

    row = dict(
        revenue_m=get(i),
        operating_income_m=get(oi),
        depreciation_m=get(da),
        interest_m=abs(get(interest)),
        diluted_eps=get(find(rows, r'\|', diluted + 1, diluted + 3)),
        diluted_shares_m=get(shares) if shares else None,
    )
    operating_expenses = next(
        (k for k in range(da + 1, oi) if rows[k].lower().startswith('total operating expenses')), None
    )
    if operating_expenses:
        assert row['revenue_m'] - get(operating_expenses) == row['operating_income_m'], rows[oi]
    assert abs(row['diluted_eps']) < 20 and (adjusted or 2200 < row['diluted_shares_m'] < 5000), row
    if adjusted:
        return {
            'adjusted_eps': row['diluted_eps'],
            'adjusted_op_m': row['operating_income_m'],
            'adjusted_revenue_m': row['revenue_m'],
        }
    return row


def selected(rows):
    i = next(
        (
            i
            for i, row in enumerate(rows)
            if row.lower().startswith('operating revenues |')
            and len(cells(row)) == 5
            and rows[i + 1].lower().startswith('operating income |')
        ),
        None,
    )
    if i is None:
        return []
    eps = find(rows, r'^Per common share.*diluted', i, i + 12)
    return [
        dict(
            revenue_m=number(cells(rows[i])[j]),
            operating_income_m=number(cells(rows[i + 1])[j]),
            diluted_eps=number(cells(rows[eps])[j]),
        )
        for j in range(5)
    ]


def annual(rows, fy):
    updates = {fy - i: r for i, r in enumerate(selected(rows))}
    assert (fy < 2020) == bool(updates), fy
    for j in range(3):
        data = statement(rows, j, annual=True)
        for k, v in updates.get(fy - j, {}).items():
            assert data[k] == v, (fy, j, k, v, data)
        updates[fy - j] = data
    return updates


def with_segments(rows, year, curr, prior):
    found = []
    for row in rows:
        if not re.match(r'^Total (Operating )?Revenues? \|', row, re.I) or len(cells(row)) != 6:
            continue
        a, b = (number(v) for v in cells(row)[3:5])
        if not (25000 <= a <= 115000) or abs(a - curr['revenue_m']) < 2000:
            continue
        found.append((a, b))
    a, b = found[:2]
    first, second = ('Consumer', 'Business') if year >= 2019 else ('Wireless', 'Wireline')
    if year < 2009:
        a, b = b, a
    assert a[0] > b[0] or year < 2009
    other = (curr['revenue_m'] - a[0] - b[0], prior['revenue_m'] - a[1] - b[1])
    assert abs(other[0]) < 12000, (year, found)
    curr['groups'] = [[first, *a], [second, *b], ['Corporate and eliminations', *other]]
