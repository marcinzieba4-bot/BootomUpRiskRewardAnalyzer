"""Extract exact evidence from the original issuer prose in the Stanford 8-K corpus.

The corpus does not preserve the exhibit tables. Accordingly these events are
restricted to corporate and per-share fields that appear explicitly in prose.
"""

from bisect import bisect_right
from datetime import datetime
import re
from pathlib import Path


CORPUS = 'https://github.com/bloopton/8k-Topic-Modelling/blob/06509efe16a16ff6d03868ddff6e8679a60c0695/Data/BAC'
PERIODS = {
    '20071018072752': (2007, 3), '20080122094849': (2007, 4),
    '20080421090242': (2008, 1), '20080721093527': (2008, 2),
    '20081006171015': (2008, 3), '20090116070618': (2008, 4),
    '20090420093816': (2009, 1), '20090717093655': (2009, 2),
    '20091016093710': (2009, 3),
}
DIVIDENDS = {
    '20080724114816': (0.64, 'declared a regular quarterly dividend on common stock of $0.64 per share'),
    '20081006171015': (0.32, 'has declared a quarterly dividend on common stock of $0.32'),
    '20090116070618': (0.01, 'has declared a first quarter dividend of $.01 per share'),
}


def releases(corpus: Path, trading_days: list[str], sources: dict, *, periods=PERIODS, dividend_events=DIVIDENDS):
    wanted = periods.keys() | dividend_events.keys()
    docs = {}
    for section in re.split(r'^</?DOCUMENT>$', corpus.read_text(encoding='ascii'), flags=re.M):
        match = re.search(r'^TIME:(\d{14})$', section, re.M)
        if match and match[1] in wanted:
            if match[1] in docs:
                raise ValueError(f'Duplicate 8-K timestamp {match[1]}')
            docs[match[1]] = section.strip('\n')
    if docs.keys() != wanted:
        raise ValueError(f'Missing 8-K documents {sorted(wanted - docs.keys())}')
    drawn, dividends = [], []
    for stamp, text in sorted(docs.items()):
        lines = text.splitlines()
        assert lines[1] == f'TIME:{stamp}'
        filed = datetime.strptime(stamp, '%Y%m%d%H%M%S').date().isoformat()
        effective = trading_days[bisect_right(trading_days, filed)] if stamp[8:12] >= '1600' or filed not in trading_days else filed
        key = 'BAC8K' + stamp[:8]
        pieces = []
        if stamp in periods:
            year, quarter = periods[stamp]
            item_offset = next(i for i, line in enumerate(lines) if line.startswith('ITEM 2.02.'))
            if periods is PERIODS:
                info = next(line for line in lines[item_offset+1:item_offset+6] if 'announced financial results' in line)
            else:
                info = ' '.join(' '.join(lines[item_offset + 1:]).split())
            line = info.split('A copy of the press release', 1)[0].strip()
            eps = re.findall(r'diluted (earnings|loss) per common share of \$(\d+(?:\.\d+)?)', line)
            if not eps:
                eps = re.findall(r'net (income|loss)(?: for the year)? of \$[\d.]+ (?:million|billion)\s*, or \$(\d+(?:\.\d+)?) per diluted share', line)
            assert len(eps) == (2 if quarter == 4 else 1), (stamp, eps, line)
            numbers = [float(n) * (-1 if kind == 'loss' else 1) for kind, n in eps]
            record = {'fy': year, 'q': quarter, 'quarter': f'Q{quarter} FY{year % 100:02d}', 'eps': numbers[0],
                      'source': key, 'published': effective, 'filed': filed, 'row': line}
            if quarter == 4:
                record['annual_eps'] = numbers[1]
            tier = re.search(r'Tier 1 [Cc]apital ratio (?:was |estimate is |of )(\d+[.]\d+) percent', text)
            if stamp == '20091016093710':
                tier = re.search(r'^Tier 1 total [\d,]+ (\d+[.]\d+)% ', text, re.M)
            if tier:
                record['tier1'] = float(tier[1])
                record['tier1_row'] = tier[0]
                pieces.append('contemporaneous Tier 1 ratio, including estimates where stated')
            drawn.append(record)
            pieces.append('quarterly diluted EPS and annual diluted EPS if Q4, original Item 2.02')
        if stamp in dividend_events:
            value, quote = dividend_events[stamp]
            assert quote in text, (stamp, quote)
            dividends.append({'published': effective, 'quarterly': value, 'note': f'Board declared {value:g} per common share; {key}', 'source': key})
            pieces.append('board declaration of common dividend')
        sources[key] = {'published': effective, 'title': f'BAC Form 8-K dated {filed}',
                        'url': CORPUS, 'supports': f'TIME {stamp} in Stanford corpus. ' + '; '.join(pieces)}
    return drawn, dividends
