"""Convert only the primary filing and Exhibit 99 documents to text for review."""
from pathlib import Path
import json
import re
import subprocess
import sys


def prepare(root):
    out = root / 'rows'
    out.mkdir(exist_ok=True)
    for date, _, form, acc, primary, items, _ in json.loads((root / 'allrows.json').read_text()):
        path = root / ('tenk' if form.startswith('10-K') else 'tenq' if form.startswith('10-Q') else 'eightk') / f'{acc}.txt'
        if path.exists():
            docs = path.read_bytes().split(b'<DOCUMENT>')[1:]
        elif path.with_suffix('.htm').exists():
            # One accession only returned the primary filing. Use its own
            # name so the row references and citation match the EDGAR URL.
            hdr = f'<TYPE>{form}\n<FILENAME>{primary}\n<TEXT>'.encode()
            docs = [hdr + path.with_suffix('.htm').read_bytes()]
        else:
            continue
        for seq, doc in enumerate(docs):
            doc = doc.split(b'</DOCUMENT>')[0]
            hdr, _, body = doc.partition(b'<TEXT>')
            kind = re.search(rb'<TYPE>([^\r\n<]+)', hdr)[1].decode().strip()
            if seq and not kind.startswith(('EX-99', 'EX-13')):
                continue
            match = re.search(rb'<FILENAME>([^\r\n<]+)', hdr)
            name = Path(match[1].decode().strip()).name if match else primary or f'seq{seq}.txt'
            body = body.split(b'</TEXT>')[0]
            target = out / f'{date}_{acc}_{seq}_{name}'
            dest = target.with_suffix('.rows.txt')
            if dest.exists() and dest.with_suffix('.meta').exists():
                continue
            if re.search(rb'<(html|table|TABLE|HTML)', body[:5000]) or name.endswith(('.html', '.htm')):
                target.write_bytes(body)
                subprocess.run([sys.executable, '-I', str(Path(__file__).resolve().parents[2] / 'tools' / 'html2rows.py'),
                                str(target)], check=True)
            elif name.endswith('.txt') or b'<PAGE>' in body:
                dest.write_text(body.decode('latin-1'))
            else:
                print('NON-HTML:', target)
            if dest.exists():
                dest.with_suffix('.meta').write_text(name)


if __name__ == '__main__':
    prepare(Path(sys.argv[1]))
