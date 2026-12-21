"""Reconcile the Take-Two ledger with itself and its weekly literal inputs.

No execution of staged models, network calls, market prices or outcome access.
Pass the directory of weekly TTWO folders to use a private build.
"""
import csv
import json
from collections import Counter
from math import isclose
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RETRO = HERE.parents[1]
sys.path.insert(0, str(RETRO / "tools"))
from check_financial_vintages import constants


def require(ok, where):
    if not ok:
        raise ValueError(f'Check {where}')


def public(rows, day):
    return next(x for x in reversed(rows) if x['published'] <= day)


def reconcile(facts):
    sources = facts['sources']
    with (HERE / 'filings.csv').open() as manifest:
        entries = [x for x in csv.DictReader(manifest) if x['source']]
    require(len(entries) == len(sources) == 188, 'filing manifest')
    for x in entries:
        s = sources[x['source']]
        require(x['accession'] in s['title'] and x['accession'].replace('-', '') in s['url'], x)
        require(s['published'] == facts['evidence'][x['source']]['published'], x)
    for section in ('prints', 'guides', 'events', 'profiles', 'history_vintages'):
        rows = facts[section]
        require(rows == sorted(rows, key=lambda x: x['published']), section)
        for row in rows:
            require(row['published'] == sources[row['source']]['published'], row['source'])
    prints = facts['prints']
    require(len(prints) == 78 and sum('filed_comparison' in p for p in prints) == 58, 'release coverage')
    differences = {}
    for p in prints:
        for i, line in enumerate(('actual', 'year_ago')):
            total = sum(v[i] for v in p['geography'].values())
            require(abs(total - p[line]['revenue']) < .11, p['quarter'])
        if p['q'] != 4:
            comp = p['filed_comparison']
            require(sources[comp['source']]['published'] == comp['published'], comp)
            continue
        qs = [x for x in prints if x['fy'] == p['fy']]
        if len(qs) < 4:
            require(p['fy'] in (2007, 2011), 'partial fiscal year')
            continue
        for line in ('revenue', 'gross', 'marketing', 'research', 'operating', 'net'):
            diff = sum(q['actual'][line] for q in qs) - p['twelve_months'][line]
            if abs(diff) > .11:
                differences[p['fy'], line] = round(diff, 3)
    require(differences == {(2008,'operating'): -.757, (2023,'research'): -1.2,
                            (2024,'marketing'): 1.7, (2024,'research'): 8.0}, differences)
    for v in facts['history_vintages']:
        hist = v['fiscal_years']
        for key, row in hist.items():
            require(all(sources[x]['published'] <= v['published'] for x in row['sources']), key)
        if v['basis'] == '10-KT':
            require(max(hist) == '2009' and v['stub']['revenue'] == 359.231, 'transition period')
            continue
        q4 = next(p for p in prints if p['fy'] == int(max(hist)) and p['q'] == 4)
        for key in ('revenue', 'eps', 'net', 'shares'):
            require(hist[max(hist)][key] == q4['twelve_months'][key], (q4['quarter'], key))
    require(public(facts['history_vintages'], '2010-12-17')['fiscal_years']['2008']['eps'] == 1.28,
            'October 2010 overlap')
    require(public(facts['history_vintages'], '2010-12-20')['fiscal_years']['2008']['eps'] == 1.22,
            'discontinued distribution')
    require(public(facts['history_vintages'], '2011-05-25')['fiscal_years']['2010']['eps'] == -1.39,
            'first full March comparative')
    for g in facts['guides']:
        for k in ('base_source', 'scope_source', 'initial_source'):
            require(k not in g or sources[g[k]]['published'] <= g['published'], g['source'])
        require(g['annual'][0] > g['quarter'][1] and g['annual'] == sorted(g['annual']), g['source'])
        if g['basis'] == 'Non-GAAP':
            require('annual_eps' not in g and 'operational' not in g, g['source'])
    # The December 2009 table reprints the ranges that include distribution, like the year-ago base, beside the update.
    sale = public(facts['guides'], '2009-12-22')
    require(sale['quarter'] == [210,260] and sale['annual'] == [1000,1200] and sale['base'] == 256.81
            and sale['continuing']['quarter'] == [90,140] and sale['continuing']['annual'] == [710,910], 'distribution sale')
    # No range is derived from the Max Payne 3 cut: the November range stays beside the stated reduction.
    delay = public(facts['guides'], '2012-01-17')
    require(delay['annual'] == [1000,1100] and delay['cut'] == [210,230], 'delayed release')
    # Rule T: every change pairs two years from one filing published by the calibration date.
    cal = facts['calibration']
    require(sorted(cal['changes']) == [str(y) for y in range(1998, 2008)], 'rule T years')
    for c in cal['changes'].values():
        require(len(c['sources']) == 1 and sources[c['sources'][0]]['published'] <= cal['published'], c['sources'])
    require(public(facts['guides'], '2022-05-26')['annual_eps'] == [1.90,2.15], 'standalone guidance')
    require(public(facts['guides'], '2022-08-09')['annual_eps'] == [-2.75,-2.5], 'combined guidance')
    print(f"Matched {len(entries)} accessions. Quarterly sum minus annual release above $0.11m", differences)


RULE_T = {'sales_pct': (-49, -14, 21, 99), 'gross_bp': (-3110, -1410, 300, 770), 'marketing_pp': (63, 33, 3, -29),
          'research_pp': (298, 152, 5, -107), 'margin_bp': (-4320, -2120, 80, 920)}


def check_model(facts, path):
    day = path.parent.name
    model = constants(path.read_text(encoding='utf-8'))
    p = public(facts['prints'], day)
    g = public(facts['guides'], day)
    v = public(facts['history_vintages'], day)
    profile = public(facts['profiles'], day)
    require(model['LATEST']['quarter'] == p['quarter'] and model['AS_OF'] == day, day)
    require(model['HISTORY_PUBLISHED'] == v['published'], day)
    require(model['PIT_PROFILE']['evidence'] == [profile['source']], day)
    require(model['GTA_PROFILE'] == (profile['fiscal_year'], profile['franchise_share']), day)
    require(model['QUARTER_METRIC'] == p['metric'], day)
    update = p.get('correction')
    recurrent = update if update and update['published'] <= day else p
    require(model['RECURRENT_REVENUE_PCT'] == recurrent['recurrent_pct'], day)
    # GENAI's taxonomy scope does not cover game publishing: no theme is on watch on any date.
    require(model['PIT_PROFILE']['theme_watch'] == [] and model['THEME_FACTORS'] == [], day)
    require(model['RULE_T'] == RULE_T, day)
    a = p.get('filed_comparison', {})
    for line, name in (('actual','LATEST_USD_M'), ('year_ago','YEAR_AGO_USD_M')):
        expected = dict(p[line])
        if a and a['published'] <= day:
            expected.update(a.get(line, {}))
            require(a['source'] in model['SIGNAL_SOURCES'], day)
        require(model[name] == expected, (day, line))
    if p['quarter'] == 'Q1 FY2021':
        require(model['YEAR_AGO_USD_M']['marketing'] == 91.821, day)
    if p['quarter'] == 'Q4 FY2017':
        require(model['RECURRENT_REVENUE_PCT'] == (24 if day >= '2017-05-24' else 26), day)
    h = v['fiscal_years']
    require(model['EPS_NORM'] == {int(y): row['eps'] for y,row in h.items() if row['eps']>0}, day)
    for k,target in (('shares','SHARES_HIST'),('revenue','REVENUE_HIST')):
        require(model[target] == {int(y): row[k] / 1000 for y,row in h.items()}, (day,k))
    anchor = sum(g.get('annual_eps', [0,0])) / 2
    anchor_year = g['fy']
    if anchor <= 0:
        anchor_year = max(model['EPS_NORM'])
        anchor = model['EPS_NORM'][anchor_year]
    require(isclose(model['EPP_TODAY_EPS'], anchor), day)
    # Method r4: no staged week carries an anchor more than two fiscal years old.
    require(g['fy'] - anchor_year <= 2, day)
    require(model['MARCH_YEAR_END'] == (day >= '2010-12-17'), day)
    require(isclose(model['FY_REVENUE_B'], sum(g['annual']) / 2000), day)
    if 'base' in g:
        quarter = tuple(round((z/g['base']-1)*100,1) for z in g['quarter'])
    else:
        require(g['fy'] == 2011, day)
        quarter = (round((p['actual']['revenue']/p['year_ago']['revenue']-1)*100,1),)*2
    require(tuple(model['QUARTER_GUIDE_PCT']) == quarter, day)
    # The r3 rule: the full-year range over the latest full year on the same measure, where it precedes the guided year.
    year, prior = int(max(h)), None
    if g['fy'] == year + 1 and 'cut' not in g:
        if g['basis'] == 'GAAP':
            prior = h[max(h)]['revenue']
        else:
            q4 = [x for x in facts['prints'] if x['fy'] == year and x['q'] == 4 and x['published'] <= day
                  and x['metric'] and x['metric']['label'] == 'Non-GAAP revenue' and x['metric'].get('annual')]
            prior = q4[0]['metric']['annual'] if q4 else None
    growth = tuple(round((z/prior-1)*100,1) for z in g['annual']) if prior else quarter
    require(model['BASE_FROM_ANNUAL'] == bool(prior) and model['FWD_GUIDE'] == growth, day)
    require(model['CONS_DIVIDEND'] == model['VOL_DIVIDEND'] == 0, day)
    return ('annual ' if prior else 'quarter ') + (g['basis'] if 'base' in g else 'fallback')


if __name__ == '__main__':
    facts = json.loads((RETRO / 'facts' / 'TTWO.json').read_bytes())
    reconcile(facts)
    path = Path(sys.argv[1]) if len(sys.argv)>1 else RETRO.parent / 'staging' / 'retrospective' / 'TTWO'
    models = sorted(path.glob('????-??-??/model.py'))
    # 989 weekly dates; method r4 skips the 241 whose EPS anchor is over two fiscal years old.
    require(len(models)==748, path)
    print(f'Checked {len(models)} weekly inputs', Counter(check_model(facts, f) for f in models))
