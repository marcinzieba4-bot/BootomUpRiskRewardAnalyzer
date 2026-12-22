#!/usr/bin/env python3
"""Append BlackRock's 2014–2017 archive-limited tranche.

Use the 16 10-K/10-Q rows filed in this period, the pinned earnings-call
headers, and the original 8-K extracts for three dividend declarations. The
exhibit archive omits financial tables, so the exhibits cannot make those
quarterly or annual tables available earlier.
"""

import argparse
import bisect
import copy
import datetime as dt
import json
from pathlib import Path
import re

from gen_blk_0809 import RETRO, load_series, number
from gen_blk_1013 import append_filing_period, call_calendar

START = '2014-01-01'
END = '2017-12-31'
ANNUALS = {
    '2014-02-28': (2013, '0001193125-14-076587'),
    '2015-02-27': (2014, '0001193125-15-069955'),
    '2016-02-26': (2015, '0001564590-16-013511'),
    '2017-02-28': (2016, '0001564590-17-002816'),
}
QUARTERLIES = {
    '2014-05-09': (2014, 1, '0001193125-14-192207'),
    '2014-08-08': (2014, 2, '0001193125-14-302181'),
    '2014-11-07': (2014, 3, '0001193125-14-403120'),
    '2015-05-08': (2015, 1, '0001193125-15-179094'),
    '2015-08-07': (2015, 2, '0001193125-15-283171'),
    '2015-11-06': (2015, 3, '0001564590-15-009883'),
    '2016-05-10': (2016, 1, '0001564590-16-018688'),
    '2016-08-08': (2016, 2, '0001564590-16-023209'),
    '2016-11-08': (2016, 3, '0001564590-16-028171'),
    '2017-05-09': (2017, 1, '0001564590-17-009686'),
    '2017-08-08': (2017, 2, '0001564590-17-016394'),
    '2017-11-08': (2017, 3, '0001564590-17-022570'),
}
EXHIBIT_ARCHIVE = 'https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data'
EXHIBITS = (('20150115', '003'), ('20160115', '004'), ('20170113', '004'))
CALLS = (
    ('2014-01-16', '08:30 ET', '1949731-blackrock-management-discusses-q4-2013-results-earnings-call-transcript.txt'),
    ('2014-04-17', '08:30 ET', '2147703-blackrocks-ceo-discusses-q1-2014-results-earnings-call-transcript.txt'),
    ('2014-07-16', '08:30 ET', '2318675-blackrocks-blk-ceo-larry-fink-on-q2-2014-results-earnings-call-transcript.txt'),
    ('2014-10-15', '08:30 ET', '2565055-blackrocks-blk-ceo-laurence-fink-on-q3-2014-earnings-results-earnings-call-transcript.txt'),
    ('2015-01-15', '08:30 ET', '2825196-blackrocks-blk-ceo-larry-fink-on-q4-2014-results-earnings-call-transcript.txt'),
    ('2015-04-16', '08:30 ET', '3075626-blackrocks-blk-ceo-laurence-fink-on-q1-2015-earnings-results-earnings-call-transcript.txt'),
    ('2015-07-15', '08:30 ET', '3328225-blackrock-blk-laurence-douglas-fink-on-q2-2015-results-earnings-call-transcript.txt'),
    ('2015-10-14', '08:30 ET', '3572556-blackrock-blk-ceo-laurence-douglas-fink-on-q3-2015-results-earnings-call-transcript.txt'),
    ('2016-01-15', '08:30 ET', '3813686-blackrock-blk-ceo-laurence-douglas-fink-on-q4-2015-results-earnings-call-transcript.txt'),
    ('2016-04-14', '08:30 ET', '3965176-blackrocks-blk-ceo-laurence-d-fink-on-q1-2016-results-earnings-call-transcript.txt'),
    ('2016-07-14', '08:30 ET', '3988514-blackrocks-blk-ceo-laurence-d-fink-on-q2-2016-results-earnings-call-transcript.txt'),
    ('2016-10-18', '08:30 ET', '4012948-blackrocks-blk-ceo-laurence-fink-on-q3-2016-results-earnings-call-transcript.txt'),
    ('2017-01-13', '08:30 ET', '4036742-blackrocks-blk-ceo-laurence-d-fink-on-q4-2016-results-earnings-call-transcript.txt'),
    ('2017-04-19', '08:30 ET', '4063419-blackrocks-blk-ceo-laurence-fink-on-q1-2017-results-earnings-call-transcript.txt'),
    ('2017-07-17', '08:30 ET', '4088196-blackrocks-blk-ceo-laurence-fink-on-q2-2017-results-earnings-call-transcript.txt'),
    ('2017-10-11', '08:30 ET', '4112984-blackrocks-blk-ceo-laurence-fink-on-q3-2017-results-earnings-call-transcript.txt'),
)


def add_dividend_exhibits(facts, folder, days, exhibits=EXHIBITS):
    dividends = []
    for stamp, section in exhibits:
        name = f'BLK_0001364742_EX991_{stamp}_EX-99'
        # The mirror's Windows path metadata contains unescaped backslashes.
        # Read only the original SEC header fields needed to identify and date this source.
        header = (folder / f'{name}_metadata.json').read_text()
        fields = r'sec_cik|document_type|sec_filing_date|sec_accepted_date|sec_index_url'
        metadata = dict(re.findall(rf'^\s*"({fields})"\s*:\s*"([^"]+)"', header, re.M))
        if (metadata['sec_cik'], metadata['document_type'], metadata['sec_filing_date']) != ('0001364742', 'EX991', stamp):
            raise ValueError(f'wrong filing metadata for {name}')
        accepted = dt.datetime.strptime(metadata['sec_accepted_date'], '%Y%m%d%H%M%S')
        day = accepted.date().isoformat()
        published = day if day in days and accepted.time() < dt.time(16) else days[bisect.bisect_right(days, day)]
        lines = (folder / f'{name}_excerpt.txt').read_text(encoding='utf-8-sig').splitlines()
        declaration = re.compile(r'quarterly (?:cash )?dividend(?: per share)? to \$([0-9.]+)', re.I)
        line, match = next((line, found) for line in lines if (found := declaration.search(line)))
        source = f'BLK-8K-{day}'
        path = f'8k_{stamp[:4]}/{section}/{name}'
        facts['sources'][source] = {
            'published': published, 'filing_date': day, 'acceptance_time_et': accepted.strftime('%H:%M:%S'),
            'title': f'BlackRock 8-K Exhibit 99.1, filed {day}', 'url': f'{EXHIBIT_ARCHIVE}/{path}_excerpt.txt',
            'original_filing': metadata['sec_index_url'].replace('sec.gov//', 'sec.gov/'),
            'archive_metadata': f'{EXHIBIT_ARCHIVE}/{path}_metadata.json',
            'supports': 'Declared quarterly dividend only. The archived exhibit omits the original financial tables.',
        }
        facts['rows'][source] = {'declared quarterly dividend': line.strip()}
        dividends.append(dict(published=published, source=source, quarterly=number(match[1])))
    ordered = sorted([*facts['dividends'], *dividends], key=lambda fact: fact['published'])
    facts['dividends'] = [item for i, item in enumerate(ordered)
                          if i == 0 or item['quarterly'] != ordered[i - 1]['quarterly']]


def append_facts(base, paths, exhibits, days):
    facts = copy.deepcopy(base)
    for key in ('history_vintages', 'prints', 'dividends', 'earnings_calendar', 'tranches'):
        date_key = 'start' if key == 'tranches' else 'published'
        facts[key] = [record for record in facts[key] if record[date_key] < START]
    facts['sources'] = {key: obj for key, obj in facts['sources'].items() if obj['published'] < START}
    facts['rows'] = {key: rows for key, rows in facts['rows'].items() if key in facts['sources']}
    facts['batch'] = '2008-2017 reduced-data draft'
    facts['tranches'].append({'start': '2014-01-06', 'end': END,
                              'release_calendar': 'sixteen contemporaneous earnings-call dates'})
    facts['earnings_calendar'].extend(call_calendar(CALLS))
    fee_source = 'BLK-2013-11-08'
    fee_rows = facts['rows'][fee_source]
    fee_fields = ('advisory, administration and lending revenue', 'performance fees')
    components = [[number(value) for value in fee_rows[field].split(' | ')[1:5]] for field in fee_fields]
    fees_9m = [sum(pair) for pair in zip(*components)]
    append_filing_period(facts, paths, days, ANNUALS, QUARTERLIES, fee_source, fees_9m)
    add_dividend_exhibits(facts, exhibits, days)
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('filings', type=Path)
    parser.add_argument('exhibits', type=Path)
    parser.add_argument('--base-facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, default=RETRO / 'facts' / 'BLK.json')
    args = parser.parse_args()
    facts = append_facts(json.loads(args.base_facts.read_text()), args.filings, args.exhibits, sorted(load_series('BLK')))
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
