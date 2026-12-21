"""Read the issuer's original EDGAR complete submissions without executing their contents."""

import json
import re
from pathlib import Path
from lxml import html


def clean(text):
    return ' '.join(text.split())


def normalize(node):
    return clean(''.join(node.itertext()))


def lines(body):
    if not re.search('<html|<td', body, re.I):
        return [clean(row) for row in body.splitlines() if clean(row)]
    doc = html.fromstring(body)
    for node in doc.xpath('//script|//style|//*[local-name()="ix:hidden"]'):
        node.drop_tree()
    for tr in doc.xpath('//tr'):
        cells = [normalize(td) for td in tr.xpath('td|th')]
        tr.clear()
        tr.text = '\n' + ' | '.join(x for x in cells if x and x not in ('$', ')', '%')) + '\n'
    for node in doc.xpath('//p|//div|//br|//h1|//h2|//li|//table|//hr'):
        node.text = '\n' + (node.text or '')
        node.tail = '\n' + (node.tail or '')
    return [clean(row) for row in doc.text_content().split('\n') if clean(row)]


def read(file):
    raw = file.read_bytes().decode('latin-1')
    docs = {}
    for chunk in raw.split('<DOCUMENT>')[1:]:
        kind = re.search('<TYPE>([^\n<]+)', chunk)[1].strip()
        if not kind.startswith(('10-', '8-K', 'EX-13', 'EX-99')):
            continue
        chunk = chunk.split('</DOCUMENT>')[0]
        if '<PDF>' in chunk:
            continue
        name = re.search('<FILENAME>([^\n<]+)', chunk)
        docs[(name[1].strip() if name else kind)] = lines(chunk.split('<TEXT>')[-1])
    return docs


def catalog(root):
    for date, accepted, form, acc, doc, items, title in json.loads((root / 'allrows.json').read_text()):
        sub = {'10-K': 'tenk', '10-K405': 'tenk', '10-Q': 'tenq', '8-K': 'eightk', '8-K/A': 'eightk'}.get(form)
        if sub:
            file = root / sub / (acc + '.txt')
            if file.exists():
                yield date, accepted, form, acc, items, file


if __name__ == '__main__':
    import sys

    root = Path(sys.argv[1])
    (root / 'text').mkdir(exist_ok=True)
    for date, accepted, form, acc, items, file in catalog(root):
        cache = root / 'text' / (acc + '.json')
        if not cache.exists():
            print(date, form, acc, file.stat().st_size, flush=True)
            cache.write_text(json.dumps(read(file)))
