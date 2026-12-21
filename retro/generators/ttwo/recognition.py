"""Hindsight only. Compare three ways to anticipate next-quarter revenue growth.

Run this after the ledger has closed. Each pair uses one release and its immediate
successor. No results of this test enter the builder or r2 scoring.
"""
import argparse
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
FACTS = ROOT / 'retro/facts/TTWO.json'
FINDINGS = ROOT / 'staging/retrospective/TTWO/FINDINGS.md'


def growth(current, prior):
    return 100 * (current / prior - 1)


def comparisons(facts):
    # Isolate the period using the same "Net Bookings" measure. Keep losses,
    # launches, the accounting change and changes in consolidation in sample.
    guides = {(g['published'], g['source']): g for g in facts['guides']}
    prints = facts['prints']
    for p, following in zip(prints, prints[1:]):
        metric = p['metric']
        if not metric or metric['label'] != 'Net Bookings':
            continue
        guide = guides[p['published'], p['source']]
        if not (p['published'] < following['published'] and guide['basis'] == 'GAAP'
                and guide['next_quarter'] == following['quarter']
                and abs(guide['base'] - following['year_ago']['revenue']) <= .05):
            raise ValueError(f"{p['quarter']} needs a matching next-quarter revenue comparison")
        # Use the contemporaneous prior year denominator for the guide. The
        # subsequent release can round the same amount to a tenth of a million.
        yield dict(date=p['published'], quarter=p['quarter'], fy=p['fy'],
                   reported=growth(p['actual']['revenue'], p['year_ago']['revenue']),
                   bookings=growth(metric['current'], metric['prior']),
                   guide=growth(sum(guide['quarter']) / 2, guide['base']),
                   next_growth=growth(following['actual']['revenue'], following['year_ago']['revenue']))


def summary(rows, key):
    hits = sum(row[key] * row['next_growth'] > 0 for row in rows)
    error = median(abs(row[key] - row['next_growth']) for row in rows)
    return f'{hits}/{len(rows)} ({error:.1f} pp)'


def results(rows):
    groups = [
        ('Q2 FY2018–Q4 FY2022', [r for r in rows if r['fy'] <= 2022]),
        ('Q1 FY2023 onward', [r for r in rows if r['fy'] > 2022]),
        ('All completed pairs', rows),
        ('Only opposing signs', [r for r in rows if r['bookings'] * r['reported'] < 0]),
    ]
    return '\n'.join(
        f"* **{label}** · reported revenue {summary(group, 'reported')}, "
        f"net bookings {summary(group, 'bookings')}, management guidance {summary(group, 'guide')}."
        for label, group in groups
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='match the results in the retrospective findings')
    parser.add_argument('--details', action='store_true', help='print each release comparison')
    args = parser.parse_args()
    pairs = list(comparisons(json.loads(FACTS.read_bytes())))
    if args.details:
        for pair in pairs:
            print(json.dumps(pair))
    result = results(pairs)
    if args.check and result not in FINDINGS.read_text(encoding='utf-8'):
        raise SystemExit('TTWO recognition comparison differs from FINDINGS.md')
    print(result)
