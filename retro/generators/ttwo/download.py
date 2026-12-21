"""Obtain the original submissions in filings.csv after 'edgar.py index 946581 DIR'."""
import csv
import hashlib
from pathlib import Path
import re
import sys
import time
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
import edgar


def fetch(root):
    index = {x[3]: x for x in edgar.load_rows(root)}
    failures = []
    with Path(__file__).with_name('filings.csv').open() as manifest:
        entries = list(csv.DictReader(manifest))
    for entry in entries:
        acc = entry['accession']
        url = entry['original_file']
        date, accepted, form = index[acc][:3]
        if (date, accepted, form) != (entry['filed'], entry['accepted_utc'], entry['form']):
            raise ValueError(f'Check submission index for {acc}')
        path = root / edgar.sub(form) / (acc + Path(url).suffix)
        path.parent.mkdir(exist_ok=True)
        try:
            data = path.read_bytes() if path.exists() else edgar.get(url, edgar.UA, .86)
            if hashlib.sha256(data).hexdigest() != entry['sha256']:
                raise ValueError(f'Check raw file bytes for {acc}')
            stamp = re.search(rb'<ACCEPTANCE-DATETIME>(\d+)', data[:5000])
            if stamp:
                local = datetime.fromisoformat(accepted.replace('Z','+00:00')).astimezone(edgar.ET)
                if stamp[1].decode() != local.strftime('%Y%m%d%H%M%S'):
                    raise ValueError(f'Check acceptance time for {acc}')
            if not path.exists():
                path.write_bytes(data)
                print(date, form, acc, len(data), flush=True)
        except Exception as exc:
            print(date, form, acc, 'error', exc, flush=True)
            failures.append(acc)
            time.sleep(2)
    if failures:
        raise SystemExit(f'Review {failures}. Reruns check and reuse successful downloads.')
    print(f'{len(entries)} original files match the manifest.')


if __name__ == '__main__':
    fetch(Path(sys.argv[1]))
