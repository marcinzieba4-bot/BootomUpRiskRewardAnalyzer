#!/usr/bin/env python3
"""Check the offline ledger, optionally re-reading every source PDF and ECB fixing.

python3 retro/generators/dtegy/verify_sources.py
python3 retro/generators/dtegy/verify_sources.py --cache /tmp/dtegy --download
python3 retro/generators/dtegy/verify_sources.py --cache /tmp/dtegy --profiles
The second command requires curl and pdftotext (Poppler). It uses the cache
directory only for source documents. Re-run without --download to work offline.
The PDF pass also checks every quoted profile sentence on its stated page.
--profiles limits the PDF pass to the 20 annual reports and skips the ECB file.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import unicodedata
from zipfile import ZipFile

from gen_dtegy import extract, OUT, SOURCES, ECB, RULE_T_DATE


def clean(text):
    return ' '.join(unicodedata.normalize('NFKC', text).replace('\u00ad', '').split())


def squash(text):
    """Compare a quote with page text regardless of line breaks, spacing and hyphenation."""
    return re.sub(r'[\s\-\u2010\u2011]', '', unicodedata.normalize('NFKC', text).replace('\u00ad', ''))


def quotes(profile):
    """Yield (page, text) for each verbatim quote of an annual profile, fragment by fragment."""
    for name, quote in profile.get('quotes', {}).items():
        for item in ([quote['own'], quote['risk']] if name == 'pair' else [quote]):
            texts = item['text'] if isinstance(item['text'], list) else [item['text']]
            for text in texts:
                yield item['page'], text


def verify(directory, download, profiles=False):
    def cached(name, url):
        path = directory / name
        if not path.exists() and download:
            subprocess.run(['curl', '-fsSL', '--retry', '2', '--max-time', '120', url, '-o', str(path)], check=True)
        return path

    def check_pdf(item):
        key, record = item
        path = cached(key + '.pdf', record['url'])
        assert sha256(path.read_bytes()).hexdigest() == record['sha256'], (key, 'different PDF')
        text = subprocess.run(['pdftotext', '-layout', str(path), '-'], check=True, capture_output=True)
        pages = [set(map(clean, page.split('\n'))) for page in text.stdout.decode('utf-8').split('\f')]
        for field, (number, excerpt, *crop) in record['evidence'].items():
            if crop:    # a table set beside other columns, read inside its box (x, y, width, height)
                box = [a for o, v in zip('xyWH', crop[0]) for a in (f'-{o}', str(v))]
                part = subprocess.run(['pdftotext', '-layout', '-f', str(number), '-l', str(number), *box, str(path), '-'],
                                      check=True, capture_output=True)
                assert excerpt in set(map(clean, part.stdout.decode('utf-8').split('\n'))), (key, number, field)
            else:
                assert excerpt in pages[number-1], (key, number, field)
        quoted = list(quotes(record.get('profile', {})))
        if quoted:
            plain = subprocess.run(['pdftotext', str(path), '-'], check=True, capture_output=True)
            plain = plain.stdout.decode('utf-8').split('\f')
            for number, text in quoted:
                assert squash(text) in squash(plain[number-1]), (key, number, text[:60])
        return len(record['evidence']), len(quoted)

    directory.mkdir(exist_ok=True, parents=True)
    chosen = {k: v for k, v in SOURCES.items() if not profiles or 'profile' in v}
    with ThreadPoolExecutor(max_workers=3) as pool:
        counts = list(pool.map(check_pdf, chosen.items()))
    print(f'{len(chosen)} matching issuer PDFs, {sum(a for a, _ in counts)} field and page checks, '
          f'{sum(b for _, b in counts)} verbatim profile quotes')
    if profiles:
        return None
    with ZipFile(cached('eurofxref-hist.zip', ECB)) as z:
        rows = csv.reader(z.read(z.namelist()[0]).decode('utf-8').splitlines())
        assert next(rows)[:2] == ['Date', 'USD']
        observed = {d: float(x) for d, x, *_ in rows if '2005-01-01' <= d <= '2026-12-11'}
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--download', action='store_true')
    parser.add_argument('--profiles', action='store_true', help='check only the annual reports behind the profiles')
    args = parser.parse_args()
    if args.download and not args.cache:
        parser.error('--download requires --cache')
    facts = extract()
    assert json.dumps(facts, ensure_ascii=False, indent=2) + '\n' == OUT.read_text(encoding='utf-8')
    registry = facts['sources']
    for group in ('prints', 'dividends', 'events', 'profiles', 'alternate_guides', 'listings', 'fx'):
        for row in facts[group]:
            assert registry[row['source']]['published'] <= row['published']
    rule = facts['rule_t']
    assert rule['published'] <= RULE_T_DATE
    for k in rule['sources']:
        assert registry[k]['published'] <= rule['published']
    for h in facts['history_vintages']:
        for k in h['sources'] + h['date_sources']:
            assert registry[k]['published'] <= h['published']
        used = set(h['eps_normalized'])
        omitted = set(h['eps_excluded'])
        years = set(h['diluted_shares_m'])
        assert used and used.isdisjoint(omitted) and (used | omitted) == years == set(h['revenue_m'])
        assert len(years) <= 10 and max(years) == h['fy']
    print(f"{len(facts['history_vintages'])} annual vintages, {len(facts['prints'])} quarters, "
          f"{len(facts['events'])} dated updates. Ledger regenerated exactly.")
    if args.cache:
        rates = verify(args.cache, args.download, args.profiles)
        if rates is not None:
            assert rates == {r['published']: r['usd_per_eur'] for r in facts['fx']}
            print(f'{len(rates)} ECB daily USD per EUR rates verified')


if __name__ == '__main__':
    main()
