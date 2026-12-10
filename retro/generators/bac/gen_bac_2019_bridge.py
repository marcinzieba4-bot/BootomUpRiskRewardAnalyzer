"""Extend provisional BAC facts only through the defensible early-2019 bridge."""

import argparse
from bisect import bisect_right
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from gen_bac_0809 import load_series
from gen_bac_1013 import extend_filings
from gen_bac_1417 import verify_quote

START = '2019-01-01'
END = '2019-04-26'
Q4_EXHIBIT_URL = 'https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2019/004/BAC_0000070858_EX991_20190116_EX-99_excerpt.txt'
Q4_EXHIBIT_SHA256 = 'e588eef6ef4dc3c3d5439be434c538e2739dc49f762b65c572ab3086458e2bae'
SEC_INDEX = 'https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0000070858/filings.tsv'


def available_after_close(filing, days):
    accepted = datetime.fromisoformat(filing['acceptedAt'].replace('Z', '+00:00')).astimezone(ZoneInfo('America/New_York'))
    if filing['filed'] != accepted.date().isoformat() or accepted.hour < 16:
        raise ValueError(f'Unexpected before-close or mismatched acceptance date for {filing["accn"]}')
    return days[bisect_right(days, accepted.date().isoformat())]


def verify_boundary(rows, days):
    year_end = rows['0000070858-19-000012']
    unavailable = rows['0000070858-19-000026']
    if (year_end['form'], year_end['reportDate']) != ('10-K', '2018-12-31'):
        raise ValueError('FY2018 archive metadata mismatch')
    if (unavailable['form'], unavailable['reportDate']) != ('10-Q', '2019-03-31'):
        raise ValueError('Missing Q1 archive metadata mismatch')
    if available_after_close(year_end, days) != '2019-02-27':
        raise ValueError('Unexpected effective date of FY2018 complete table')
    if available_after_close(unavailable, days) != '2019-04-29' or days[bisect_right(days, END)] != '2019-04-29':
        raise ValueError('The bridge must end before the first unavailable quarterly table becomes public')


def add_earnings(facts, exhibit, call, call_date):
    if hashlib.sha256(exhibit.read_bytes()).hexdigest() != Q4_EXHIBIT_SHA256:
        raise ValueError('FY2018 exhibit does not match the pinned original excerpt')
    primary = exhibit.read_text(encoding='utf-8')
    annual_eps_row = 'Diluted earnings 2.61 1.56 0.70 0.66 0.20'
    verify_quote(annual_eps_row, primary, exhibit)
    verify_quote('Total loans and leases 933,049 918,731 934,721 930,736 927,790', primary, exhibit)
    verify_quote('Total nonperforming loans, leases and foreclosed properties (4) $ 5,244 $ 5,449 $ 6,758', primary, exhibit)
    facts['sources']['BAC8K20190116'] = {
        'published': '2019-01-16', 'title': 'BAC Form 8-K earnings exhibit of 2019-01-16', 'url': Q4_EXHIBIT_URL,
        'supports': 'Original FY2018 and Q4 EPS and published operating disclosures; accession 0000070858-19-000003 accepted 06:46:08 Eastern',
    }
    facts['release_evidence'].append({'fy': 2018, 'q': 4, 'quarter': 'Q4 FY18', 'eps': 0.70, 'annual_eps': 2.61,
                                     'source': 'BAC8K20190116', 'source_kind': '8-K', 'published': '2019-01-16',
                                     'filed': '2019-01-16', 'row': annual_eps_row})
    text = call.read_text(encoding='utf-8')
    quote = 'We reported diluted EPS of $0.70, which grew 13% from the first quarter'
    verify_quote(call_date['transcript_header'], text, call)
    verify_quote(quote, text, call)
    if (call_date['call_date'], call_date['call_time_et']) != ('2019-04-16', '08:30'):
        raise ValueError('2019 Q1 earnings call timestamp mismatch')
    facts['sources']['BACCALL20190416'] = {
        'published': '2019-04-16', 'title': 'BAC earnings call of 2019-04-16', 'url': call_date['pinned_source'],
        'supports': 'Management reported diluted EPS of $0.70 during the public 08:30 Eastern earnings call',
    }
    facts['release_evidence'].append({'fy': 2019, 'q': 1, 'quarter': 'Q1 FY19', 'eps': 0.70,
                                     'source': 'BACCALL20190416', 'source_kind': 'earnings call', 'published': '2019-04-16',
                                     'filed': '2019-04-16', 'row': quote})


def read_rows(path, key, *, delimiter=',', ticker=None):
    with path.open(encoding='utf-8', newline='') as f:
        return {r[key]: r for r in csv.DictReader(f, delimiter=delimiter) if ticker is None or r.get('ticker') == ticker}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base-facts', 'financial-rows', 'filing-manifest', 'acceptance-index', 'call-calendar', 'call', 'exhibit', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    a = parser.parse_args()
    facts = json.loads(a.base_facts.read_text(encoding='utf-8'))
    financials = json.loads(a.financial_rows.read_text(encoding='utf-8'))
    days = sorted(load_series('BAC'))
    acceptances = read_rows(a.acceptance_index, 'accn', delimiter='\t')
    verify_boundary(acceptances, days)
    manifest = read_rows(a.filing_manifest, 'filing_date', ticker='BAC')
    call = read_rows(a.call_calendar, 'call_date', ticker='BAC')['2019-04-16']
    extend_filings(facts, financials, manifest, days, fiscal_base='FY17', start=START, end=END, expected_filings=1)
    key = 'BAC10K20190226'
    facts['sources'][key]['acceptance_evidence_url'] = SEC_INDEX
    facts['sources'][key]['supports'] += '; archive SEC acceptance 16:38:01 Eastern, effective next trading session'
    add_earnings(facts, a.exhibit, a.call, call)
    facts['provisional_through'] = END
    a.output.write_text(json.dumps(facts, indent=2) + '\n', encoding='utf-8')
    print('Extended BAC through April 26, 2019 with one complete 10-K vintage and two dated EPS observations.')


if __name__ == '__main__':
    main()
