#!/usr/bin/env python3
"""Append BlackRock weekly inputs after the Q3 2024 filing and before Q4 earnings.

Supply the original Q3 text pinned in BLK_late_2024_source.json, the original
FY2023 Form 10-K HTML, and the pinned predecessor CompanyFacts archive.
"""

import argparse
import bisect
import copy
from hashlib import sha256
import html
import json
from pathlib import Path
import re

from gen_blk_0809 import RETRO, load_series, number
from gen_blk_modern import AuditedStatement, COMPANY_FACTS, PREDECESSOR_DIGEST, append_quarter, archive_facts

START = '2024-11-07'
END = '2025-01-10'
MANIFEST = Path(__file__).with_name('BLK_late_2024_source.json')
FY_2023 = ('https://github.com/arinzefu/finrag-arch-eval/blob/ef58fd408de1daf866d3f3083fe10d20e6e54497/'
           'data/raw/10k/blk/2024-02-23_BLK_000095017024019271.htm')
FY_2023_SEC = 'https://www.sec.gov/Archives/edgar/data/1364742/000095017024019271/blk-20231231.htm'
FY_2023_DIGEST = '2debace85ac4945d4b87f174132e21c18bcf7a5c4381982b329bc3bed05695a0'
CATALOG = 'https://github.com/changshoufeng0609-cmd/nocap/blob/4ec265664eaaac0a74efcb1d5f8e6407878260e0/data/snapshot/facts.sqlite'


def add_baseline(facts, companyfacts, days):
    raw = companyfacts.read_bytes()
    assert sha256(raw).hexdigest() == PREDECESSOR_DIGEST, companyfacts
    archive = json.loads(raw)['facts']['us-gaap']
    accession = '0000950170-24-091706'
    current, prior = [archive_facts(archive, 'revenue', f'{year}-04-01', f'{year}-06-30', accession)
                      for year in (2024, 2023)]
    filed = current['filed']
    published = days[bisect.bisect_right(days, filed)]
    source = 'BLK-Q2-2024-revenue-xbrl'
    facts['sources'][source] = dict(published=published, filing_date=filed, title='BlackRock Q2 2024 consolidated GAAP revenue',
                                    url=COMPANY_FACTS, supports='Same-accession current and year-ago quarterly revenue for the prior-quarter comparison.',
                                    original_filing='https://www.sec.gov/Archives/edgar/data/1364742/000095017024091706/blk-20240630.htm')
    facts['rows'][source] = {'Q2 2024 consolidated revenue': json.dumps(current, sort_keys=True),
                             'Q2 2023 consolidated revenue, as printed in the Q2 2024 filing': json.dumps(prior, sort_keys=True)}
    facts['prints'].append(dict(published=published, source=source, fy=2024, q=2, quarter='Q2 2024',
                               current={'revenue': current['val'] / 1e6}, prior={'revenue': prior['val'] / 1e6}))


def add_dividend(facts, annual, days):
    raw = annual.read_bytes()
    assert sha256(raw).hexdigest() == FY_2023_DIGEST, annual
    text = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', raw.decode('utf-8'))).split())
    declaration = re.search(r'On January 12, 2024, the Board of Directors approved BlackRock’s quarterly dividend of '
                            r'\$([\d.]+) per share to be paid on March 22, 2024 to stockholders of record at the close of business on March 7, 2024\.',
                            text)
    filed = '2024-02-23'
    published = days[bisect.bisect_right(days, filed)]
    source = 'BLK-FY2023-dividend'
    facts['sources'][source] = dict(published=published, filing_date=filed, title='BlackRock FY2023 Form 10-K dividend disclosure',
                                    url=FY_2023, original_filing=FY_2023_SEC, supports='Board-approved quarterly dividend rate.')
    facts['rows'][source] = {'declared quarterly cash dividend': declaration[0]}
    facts['dividends'].append(dict(published=published, source=source, quarterly=number(declaration[1])))


def append_facts(base, original, annual, companyfacts, days):
    facts = copy.deepcopy(base)
    prior_sources = {'BLK-modern-2024-11-06', 'BLK-Q2-2024-revenue-xbrl', 'BLK-FY2023-dividend'}
    for key in ('prints', 'dividends'):
        facts[key] = [row for row in facts[key] if row['source'] not in prior_sources]
    metadata = json.loads(MANIFEST.read_text())
    statement = AuditedStatement(original, metadata, days)
    assert statement.published == START
    facts['sources'][statement.source] = statement.metadata()
    facts['rows'][statement.source] = statement.evidence
    add_baseline(facts, companyfacts, days)
    add_dividend(facts, annual, days)
    append_quarter(facts, statement, metadata['period_end'])
    for key in ('prints', 'dividends'):
        facts[key].sort(key=lambda row: row['published'])
    facts['batch'] = '2008 through early 2019, November 2024 through early January 2025, and April 2025 through early July 2026 reduced-data drafts'
    facts['tranches'] = [row for row in facts['tranches'] if row['start'] != START]
    facts['tranches'].append({'start': START, 'end': END,
                              'coverage': 'Begins after the Q3 2024 Form 10-Q became eligible. Ends before the Q4 2024 earnings release.',
                              'first_excluded_release': {'date': '2025-01-15', 'acceptance_time_et': '06:44:21',
                                                         'accession': '0000950170-25-005629', 'url': CATALOG}})
    facts['tranches'].sort(key=lambda row: row['start'])
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('quarterly', type=Path)
    parser.add_argument('annual', type=Path)
    parser.add_argument('companyfacts', type=Path)
    parser.add_argument('--base-facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, default=RETRO / 'facts' / 'BLK.json')
    args = parser.parse_args()
    base = json.loads(args.base_facts.read_text())
    facts = append_facts(base, args.quarterly, args.annual, args.companyfacts, sorted(load_series('BLK')))
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
