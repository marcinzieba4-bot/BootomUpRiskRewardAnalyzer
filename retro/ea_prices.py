"""Reconstruct Electronic Arts quotes for the retrospective after delisting.

EA's Yahoo chart has only the final close. The historical CSV is the
archived Yahoo series from Paul Mooney, with its prices split-adjusted
but not dividend-adjusted. Use Stock Analysis's unadjusted-for-cash 'c'
from 2021-08-04 onward. The two sources overlap for 342 full sessions.
Cash is a separate ex-date series. Output follows retro_tool.chart's
schema so that price checks, P/E history and outcome math stay identical.
"""
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

HISTORY = ('https://www.kaggle.com/api/v1/datasets/download/paultimothymooney/'
           'stock-market-data/stock_market_data%2Fnasdaq%2Fcsv%2FEA.csv')
RECENT = 'https://stockanalysis.com/api/symbol/s/EA/history?range=Max'
DIVIDENDS = 'https://companiesmarketcap.com/electronic-arts/dividends/'
BASIS = 'EA Nasdaq, archived Yahoo via Paul Mooney and Stock Analysis, cash per CompaniesMarketCap'
FIRST, CUT, LAST = '1997-01-02', '2021-08-04', '2026-08-04'


def timestamp(day):
    return int(datetime.fromisoformat(day).replace(hour=16, tzinfo=timezone.utc).timestamp())


def download(url):
    with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as response:
        return response.read()


def assemble(history, recent, dividends):
    def ohlc(values):
        prices = tuple(map(float, values))
        op, high, low, close = prices
        if not (0 < low <= min(op, close) <= max(op, close) <= high):
            raise ValueError(f'EA price range {prices}')
        return prices

    old = {}
    for row in csv.DictReader(io.StringIO(history.decode('utf-8-sig'))):
        date = datetime.strptime(row['Date'], '%d-%m-%Y').date().isoformat()
        if date >= FIRST:
            old[date] = ohlc(row[k] for k in ('Open', 'High', 'Low', 'Close'))
    new = {r['t']: ohlc(r[k] for k in 'ohlc') for r in json.loads(recent)['data'] if CUT <= r['t'] <= LAST}
    # The final CSV row on 2022-12-12 was an intraday observation. The entire
    # period beginning at CUT comes from the daily series, including that date.
    overlap = [d for d in new if d in old and d < '2022-12-12']
    if len(overlap) != 342 or any(abs(old[d][-1] - new[d][-1]) > .005 for d in overlap):
        raise ValueError('EA source overlap changed')
    prices = {d: v for d, v in old.items() if d < CUT}
    prices.update(new)
    days = sorted(prices)
    if (days[0], days[-1], len(days), prices[LAST][-1]) != (FIRST, LAST, 7443, 209.70):
        raise ValueError('EA quote coverage changed')
    cash = {}
    for html in re.findall(r'<tr\b.*?</tr>', dividends.decode(), re.S):
        text = ' '.join(re.sub('<.*?>', ' ', html).split())
        m = re.match(r'(\d{4}-\d\d-\d\d) \$([.\d]+)', text)
        if m and m[1] in prices:
            when = timestamp(m[1])
            cash[str(when)] = dict(date=when, amount=float(m[2]))
    if len(cash) != 23 or sorted(v['amount'] for v in cash.values()) != [.17] * 6 + [.19] * 17:
        raise ValueError('EA dividend coverage changed')
    # Both splits predate the first retrospective, but matter if using
    # fetch_prices(as_traded=True) on earlier sessions.
    splits = {str(timestamp(d)): dict(date=timestamp(d), numerator=2, denominator=1, splitRatio='2:1')
              for d in ('2000-09-11', '2003-11-18')}
    quotes = {field: [prices[d][i] for d in days] for i, field in enumerate(('open', 'high', 'low', 'close'))}
    meta = dict(symbol='EA', gmtoffset=-18000, currency='USD', source=BASIS,
                provenance={url: hashlib.sha256(body).hexdigest() for url, body in
                            [(HISTORY, history), (RECENT, recent), (DIVIDENDS, dividends)]})
    return dict(meta=meta, timestamp=list(map(timestamp, days)), indicators={'quote': [quotes]},
                events=dict(splits=splits, dividends=cash))


def chart(folder):
    """Reuse the completed price history, including after the normal cache TTL."""
    path = Path(folder) / 'EA.json'
    if path.exists():
        saved = json.loads(path.read_bytes())['chart']['result'][0]
        if saved['meta'].get('source') == BASIS:
            return saved
    prices = assemble(*(download(url) for url in (HISTORY, RECENT, DIVIDENDS)))
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as fp:
        json.dump({'chart': {'result': [prices], 'error': None}}, fp, separators=(',', ':'))
    Path(fp.name).replace(path)
    return prices
