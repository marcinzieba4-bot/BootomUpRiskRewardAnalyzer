#!/usr/bin/env python3
"""Recover BlackRock Q2 2026 release-date facts from independent archives."""

import argparse
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from gen_blk_0809 import RETRO
from gen_blk_late_2026 import checked_text
from gen_blk_modern import EASTERN

ACCESSION = '0001193125-26-304013'
RELEASE = '2026-07-15'
LAST_WEEK = '2026-07-31'
SOURCE_ID = 'BLK-archived-release-news-2026-07-15'
COMPARATIVE_ID = 'BLK-modern-2025-07-15'
RELEASE_ARCHIVE = (
    'https://github.com/changshoufeng0609-cmd/nocap/blob/4ec265664eaaac0a74efcb1d5f8e6407878260e0/'
    f'data/snapshot/pr_facts/BLK/{ACCESSION}.jsonl'
)
NEWS_ARCHIVE = (
    'https://github.com/Webhose/financial-news-dataset/blob/12bc98283df6fd5edc9751e079ebdec2121b4cf7/'
    'Datasets/Financial%20and%20Economic%20News_positive_20260719072616.zip'
)
NEWS_ARTICLE = (
    'https://www.newsbreak.com/zacks-investment-research-321723880/'
    '4771830861983-compared-to-estimates-blackrock-blk-q2-earnings-a-look-at-key-metrics'
)
RELEASE_HASH = 'c494e226eff876d0926fd12c10d6142513cc8a550461582e48a79fa337d77553'
NEWS_HASH = '64a290160616eae63eaa15e425d03a08e0d76f34a4a48114f564c4edf47376a5'
RELEASE_CLOCK = '2026-07-15T10:33:30Z'
NEWS_CLOCK = '2026-07-15T17:30:00.000+03:00'
BASE_FEES = 'investment advisory, administration fees and securities lending'
PERFORMANCE_FEES = 'investment advisory performance fees'


def release_rows(rows, year):
    selection = (
        ('revenue', 'revenue', None, 'USD'),
        ('expense', 'operating_expenses', None, 'USD'),
        ('op', 'operating_income', None, 'USD'),
        ('eps', 'eps_diluted', None, 'USD/share'),
        ('base', 'segment_revenue', BASE_FEES, 'USD'),
        ('performance', 'segment_revenue', PERFORMANCE_FEES, 'USD'),
    )
    fields, evidence = {}, {}
    for field, metric, segment, unit in selection:
        matching = [
            row for row in rows
            if (row['accession'], row['ticker'], row['basis'], row['source'], row['accepted_at'])
            == (ACCESSION, 'BLK', 'GAAP', 'press_release', RELEASE_CLOCK)
            and (row['period_start'], row['period_end']) == (f'{year}-04-01', f'{year}-06-30')
            and (row['metric'], row['segment'], row['unit']) == (metric, segment, unit)
        ]
        values = {Decimal(str(row['value'])) for row in matching}
        if len(values) != 1:
            raise ValueError(f'Could not verify a single Q2 {year} {field} figure')
        value, = values
        fields[field] = float(value / (1 if unit == 'USD/share' else 1_000_000))
        evidence[field] = matching[0]['locator']
    if fields['revenue'] - fields['expense'] != fields['op']:
        raise ValueError(f'Q2 {year} GAAP financials do not reconcile')
    fields['fee'] = fields.pop('base') + fields.pop('performance')
    return fields, evidence


def news_aum(archive_path):
    if sha256(archive_path.read_bytes()).hexdigest() != NEWS_HASH:
        raise ValueError('Unexpected independent news archive revision')
    with ZipFile(archive_path) as archive:
        for name in archive.namelist():
            if not name.endswith('.json'):
                continue
            with archive.open(name) as stream:
                article = json.load(stream)
            if article.get('url') != NEWS_ARTICLE:
                continue
            if article['published'] != NEWS_CLOCK:
                raise ValueError('Unexpected publication time for the news article')
            match = re.search(r'Total Assets Under Management\s*:\s*\$([\d,]+\.\d{2}) billion', article['text'])
            if match:
                return int(Decimal(match[1].replace(',', '')) * 1000), name, match[0]
    raise ValueError('The contemporaneous firmwide AUM statement is missing')


def recover(facts, archives):
    rows = [json.loads(row) for row in checked_text(
        archives / 'BLK-2026-07-15-release.jsonl', RELEASE_HASH).splitlines()]
    current, current_evidence = release_rows(rows, 2026)
    prior, prior_evidence = release_rows(rows, 2025)
    assets, news_entry, news_text = news_aum(archives / 'Webhose-20260719.zip')
    prior_print, = (p for p in facts['prints'] if p['source'] == COMPARATIVE_ID and p['quarter'] == 'Q2 2025')
    comparison = facts['sources'][COMPARATIVE_ID]
    if comparison['published'] >= RELEASE or any(prior[k] != prior_print['current'][k] for k in prior):
        raise ValueError('The contemporaneous year-ago earnings values do not match the previous release')
    accepted = datetime.fromisoformat(RELEASE_CLOCK.replace('Z', '+00:00')).astimezone(EASTERN)
    current.update(source=SOURCE_ID, assets=assets)
    prior.update(source=SOURCE_ID, assets=prior_print['current']['assets'])

    if SOURCE_ID in facts['sources']:
        raise ValueError('July 2026 recovery is already present in the input fact sheet')
    facts['sources'][SOURCE_ID] = {
        'published': RELEASE, 'filing_date': RELEASE, 'acceptance_time_et': accepted.strftime('%H:%M:%S'),
        'title': 'BlackRock Q2 2026 archived release rows and same-day Zacks coverage', 'url': RELEASE_ARCHIVE,
        'accession': ACCESSION, 'independent_release_coverage': NEWS_ARCHIVE,
        'coverage_publication_time_et': '10:30:00', 'prior_aum_archive': comparison['url'],
        'supports': 'Release-vintage GAAP and fee rows. The current AUM is sourced to $0.01 billion. '
                    'Prior AUM is available in the original 2025 release.',
    }
    facts['rows'][SOURCE_ID] = {
        'release': json.dumps({'current': current_evidence, 'prior': prior_evidence}, sort_keys=True),
        'AUM': f'{news_entry}: {news_text}; publication {NEWS_CLOCK}; prior record {COMPARATIVE_ID}',
        'quarterly diluted shares': 'n/r in the contemporaneous archives',
    }
    facts['prints'].append(dict(published=RELEASE, source=SOURCE_ID, fy=2026, q=2, quarter='Q2 2026',
                                current=current, prior=prior))
    facts['prints'].sort(key=lambda row: row['published'])
    facts['earnings_calendar'].append(dict(published=RELEASE, source=SOURCE_ID, quarter='Q2 2026'))
    facts['earnings_calendar'].sort(key=lambda row: row['published'])
    facts['tranches'].append(dict(start=RELEASE, end=LAST_WEEK, includes_earnings_exhibits=True,
                                  contemporaneous_rounded_aum=True, quarterly_share_check_unavailable=True))
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', type=Path)
    parser.add_argument('--base-facts', type=Path, default=RETRO / 'facts' / 'BLK.json')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    facts = recover(json.loads(args.base_facts.read_text()), args.archives)
    args.out.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
