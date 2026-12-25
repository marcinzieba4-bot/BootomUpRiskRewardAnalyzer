#!/usr/bin/env python3
"""
Extend retro/facts/GE.json with 2018-2021 (retro/README.md, "GE 2018-2021"). It runs gen_ge_2014.py first (which runs the two before it),
appends the filings accepted from 2018-01-16 to 2021-12-31, and asserts that each earlier fact is unchanged.

    the downloads of gen_ge.py, gen_ge_2010.py and gen_ge_2014.py, then
    python3 retro/tools/edgar.py fetch 40545 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/ge/gen_ge_2018.py DIR       # -> retro/facts/GE.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Do not run the three earlier generators by themselves any more: each writes its own shorter sheet.

What changes in these filings, each read from its own document:
- 2017, 2018 and 2019 are losses as reported and 2020 is a profit only through the gain on BioPharma. GE's Adjusted EPS also leaves out
  non-operating benefit costs, which recur, so it is no figure without the one-offs alone (the reading of 2015 in gen_ge_2014.py, BA 2019):
  the four years are excluded ('eps_excluded') and 2016 stands. The ranges for Adjusted EPS are shown, not used ('eps_other');
- the 8-K of April 13, 2018 restates 2016 and 2017 for the new revenue standard: a vintage. Each 10-K restates more years;
- the FY2020 10-K has no five-year table: its statement of earnings supplies 2018-2020 (method r2, Item 6);
- the Q4 2019 release prints 2018 without Baker Hughes: 'restates' on an excluded year moves its revenues only;
- the releases of Q2 and Q3 2021 leave the statement of earnings to the 10-Q filed minutes later ('detail_source');
- the spin-off of the transportation business into Wabtec (2019-02-26) is a distribution that Yahoo books as a split of 104:100;
- the 1-for-8 reverse split of 2021-08-02: every figure is stored as printed, and the builder converts what was printed before it.

Extending: write the next range's generator the same way, on top of this one.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[:]
DIR = ARGS[1]
_src = open(os.path.join(HERE, "gen_ge_2014.py"), encoding="utf-8").read()
_src, _n = re.subn(r'(?m)^OUT = os\.path\.join\(G\["ROOT"\], "retro", "facts", "GE\.json"\)$', 'OUT = os.path.join(DIR, "GE_2008_2017.json")', _src)
assert _n == 1
J = {"__file__": os.path.join(HERE, "gen_ge_2014.py"), "__name__": "gen_ge_2014"}
sys.argv = [ARGS[0], DIR]
exec(compile(_src, "gen_ge_2014.py", "exec"), J)
sys.argv = ARGS
print("--- 2008-2017 regenerated; 2018-2021 follows")
G, H = J["G"], J["H"]
old = json.loads(json.dumps(J["facts"]))
OUT = os.path.join(G["ROOT"], "retro", "facts", "GE.json")
SRC, ROWS, TXT, SOURCES, DAYS, PX, YSPLIT, ACC = (G[k] for k in ("SRC", "ROWS", "TXT", "SOURCES", "DAYS", "PX", "YSPLIT", "ACC"))
load, need, cells, find, at, norm, pub, pct, mg, r4 = (G[k] for k in ("load", "need", "cells", "find", "at", "norm", "pub", "pct", "mg", "r4"))
FIVE, SHARES, ST, SG, E_ORDER, S_ORDER, by, MON, QEND = (G[k] for k in ("FIVE", "SHARES", "ST", "SG", "E_ORDER", "S_ORDER", "by", "MON", "QEND"))
dt, ET, COMPANY, NORM = G["dt"], G["ET"], G["COMPANY"], G["NORM"]
lines, QREV, printed_growth = H["lines"], H["QREV"], J["printed_growth"]
m_ = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
e_ = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

R = "results (8-K exhibit 99)"
MORE = {
    "GE83": ("0000040545-18-000003", "eightk", "8-K", "insurance reserves and GE Capital actions (8-K, item 8.01)", "the charges of the fourth quarter of 2017 announced on January 16, 2018"),
    "GE84": ("0000040545-18-000006", "eightk", "EX-99", f"Q4 and full-year 2017 {R}", "the Q4 2017 print, the 2017 figures and the $0.12 quarterly dividend"),
    "GE85": ("0000040545-18-000014", "tenk", "10-K", "FY2017 Form 10-K", "the FY2017 history vintage: 2013-2017; the 2018 target on its own basis; the business and risk-factor sentences"),
    "GE86": ("0000040545-18-000021", "eightk", "8-K", "new accounting standards from January 1, 2018 (8-K, item 8.01)", "the effect of the new standards on 2016 and 2017"),
    "GE87": ("0000040545-18-000021", "eightk", "EX-99", "2016 and 2017 restated for the new accounting standards (8-K exhibit 99)", "2016 and 2017 as restated on April 13, 2018"),
    "GE88": ("0000040545-18-000025", "eightk", "EX-99", f"Q1 2018 {R}", "the Q1 2018 print"),
    "GE89": ("0000040545-18-000053", "eightk", "EX-99.1", "results of the strategic review (8-K exhibit 99.1)", "the plans of June 26, 2018 for Healthcare, Baker Hughes and the dividend"),
    "GE90": ("0000040545-18-000056", "eightk", "EX-99", f"Q2 2018 {R}", "the Q2 2018 print"),
    "GE91": ("0000040545-18-000079", "eightk", "EX-99", f"Q3 2018 {R}", "the Q3 2018 print"),
    "GE92": ("0000040545-18-000081", "tenq", "10-Q", "Q3 2018 Form 10-Q", "the plan of October 30, 2018 for a $0.01 quarterly dividend"),
    "GE93": ("0000040545-19-000006", "eightk", "EX-99", f"Q4 and full-year 2018 {R}", "the Q4 2018 print and the 2018 figures"),
    "GE94": ("0001206774-19-000569", "eightk", "EX-99.1", "completed spin-off and merger of GE Transportation with Wabtec (8-K exhibit 99.1)", "the distribution of 0.005371 of a Wabtec share for each GE share"),
    "GE95": ("0000040545-19-000014", "tenk", "10-K", "FY2018 Form 10-K", "the FY2018 history vintage: 2014-2018; the business and risk-factor sentences"),
    "GE96": ("0000040545-19-000026", "eightk", "EX-99", f"Q1 2019 {R}", "the Q1 2019 print and the words on 2019"),
    "GE97": ("0000040545-19-000055", "eightk", "EX-99", f"Q2 2019 {R}", "the Q2 2019 print and the 2019 range on its own basis"),
    "GE98": ("0000040545-19-000064", "eightk", "8-K", "sale of Baker Hughes shares and loss of control (8-K, item 2.01)", "GE's 36.8% interest in Baker Hughes from September 16, 2019"),
    "GE99": ("0000040545-19-000067", "eightk", "EX-99", f"Q3 2019 {R}", "the Q3 2019 print and the 2019 range on its own basis"),
    "GE100": ("0000040545-20-000002", "eightk", "EX-99", f"Q4 and full-year 2019 {R}", "the Q4 2019 print, the 2019 figures, 2018 without Baker Hughes and the 2020 range on its own basis"),
    "GE101": ("0000040545-20-000009", "tenk", "10-K", "FY2019 Form 10-K", "the FY2019 history vintage: 2015-2019; the business and risk-factor sentences"),
    "GE102": ("0000040545-20-000016", "eightk", "EX-99", "update on guidance and the first quarter (8-K exhibit 99)", "the withdrawal of the 2020 guidance on April 9, 2020"),
    "GE103": ("0000040545-20-000019", "eightk", "EX-99", f"Q1 2020 {R}", "the Q1 2020 print"),
    "GE104": ("0000040545-20-000045", "eightk", "EX-99", f"Q2 2020 {R}", "the Q2 2020 print"),
    "GE105": ("0000040545-20-000057", "eightk", "EX-99", f"Q3 2020 {R}", "the Q3 2020 print"),
    "GE106": ("0000040545-21-000002", "eightk", "EX-99", f"Q4 and full-year 2020 {R}", "the Q4 2020 print, the 2020 figures and the 2021 range on its own basis"),
    "GE107": ("0000040545-21-000011", "tenk", "10-K", "FY2020 Form 10-K", "the FY2020 history vintage: 2018-2020; the business and risk-factor sentences"),
    "GE108": ("0000040545-21-000025", "eightk", "EX-99", f"Q1 2021 {R}", "the Q1 2021 print and the 2021 range on its own basis"),
    "GE109": ("0000040545-21-000040", "eightk", "8-K", "1-for-8 reverse stock split (8-K, item 8.01)", "the reverse split of August 2, 2021"),
    "GE110": ("0000040545-21-000051", "eightk", "EX-99", f"Q2 2021 {R}", "the Q2 2021 print and the 2021 range on its own basis"),
    "GE111": ("0000040545-21-000052", "tenq", "10-Q", "Q2 2021 Form 10-Q", "the statement of earnings and the segments of the Q2 2021 print"),
    "GE112": ("0000040545-21-000063", "eightk", "EX-99", f"Q3 2021 {R}", "the Q3 2021 print and the raised 2021 range on its own basis"),
    "GE113": ("0000040545-21-000064", "tenq", "10-Q", "Q3 2021 Form 10-Q", "the statement of earnings and the segments of the Q3 2021 print; the $0.08 quarterly dividend"),
    "GE114": ("0000040545-21-000069", "eightk", "8-K", "completed combination of GECAS with AerCap (8-K, item 2.01)", "the end of aircraft leasing on November 1, 2021"),
    "GE115": ("0000950142-21-003661", "eightk", "8-K", "plan to form three public companies (8-K, item 8.01)", "the plan of November 9, 2021"),
}
SRC.update(MORE)
for sid, (acc, folder, typ, title, supports) in MORE.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{COMPANY}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/40545/{acc.replace('-', '')}/{r[4]}", "supports": supports}

# ── the four 10-Ks and the 8-K of April 13, 2018 ──
TENK = {"GE85": 2017, "GE95": 2018, "GE101": 2019, "GE107": 2020}
S17 = ["Power", "Renewable Energy", "Oil & Gas", "Aviation", "Healthcare", "Transportation", "Lighting", "Capital"]
S19 = ["Power", "Renewable Energy", "Aviation", "Healthcare", "Capital"]
LINES = {2017: S17, 2018: S17, 2019: S19, 2020: S19}
PTI = r"(?:Earnings \(loss\) from continuing operations ?)?before income taxes"
TAX = r"Benefit \(provision\) for income taxes(?: \(Note \d+\))?"
SUM = r"(?i)^Summary of (?:Operating|Reportable) Segments"
TAXP, CFOA = {}, {}
for sid, y in TENK.items():
    a = at(sid, rf"\(In millions; per-share amounts in dollars\) \| {y} \| {y - 1} \| {y - 2}$")
    i, rev = find(sid, QREV, 3, a, a + 30)
    j, pti = find(sid, PTI, 3, i, i + 35)
    assert "continuing" in (ROWS[sid][j - 1] + ROWS[sid][j]).lower(), sid
    k, tax = find(sid, TAX, 3, j, j + 4)
    n, eps = find(sid, r"Diluted earnings \(loss\) per share", 3, k, k + 40)
    ST[sid] = {y - q: {"rev": rev[q], "pti": pti[q]} for q in range(3)}
    TAXP[sid] = (tax[0], pti[0])
    if y == 2020:                              # Item 6 is "Not applicable": the statement's three years (method r2)
        need(sid, "Item 6. | Selected Financial Data | Not applicable")
        FIVE[sid] = {y - q: {"rev": rev[q], "eps": eps[q]} for q in range(3)}
    else:
        b = at(sid, rf"per-share amounts in dollars\) \| {y} \| {y - 1} \| {y - 2} \| {y - 3} \| {y - 4}$")
        q5, r5 = find(sid, r"Revenues(?: and other income)?", 5, b, b + 4)
        e5 = find(sid, r"Earnings \(loss\) from continuing operations – diluted", 5, q5, q5 + 14)[1]
        FIVE[sid] = {y - q: {"rev": r5[q], "eps": e5[q]} for q in range(5)}
        assert all((FIVE[sid][y - q]["rev"], FIVE[sid][y - q]["eps"]) == (rev[q], eps[q]) for q in range(3)), sid
    v = find(sid, "Total average equivalent shares", 6)[1]
    SHARES[sid] = {y - q: v[2 * q] for q in range(3)}
    s = at(sid, SUM)
    sp, rv = find(sid, "Total segment profit", 3, s, s + 50)[1], find(sid, "Consolidated revenues", 3, s, s + 30)[1]
    SG[sid] = {y - q: {"sp": sp[q], "rev": rv[q]} for q in range(3)}
    assert all(rv[q] == rev[q] for q in range(3)), sid
    CFOA[sid] = round(find(sid, r"Cash from \(used for\) operating activities – continuing operations", 6)[1][0] / 1000, 1)


def last(sid, label, a, b=None):
    """The last figure (the restated one) of a row 'Reported | ASC 606 | Other Changes | Restated'."""
    i, _ = find(sid, label, 1, a, b)
    return i, cells(re.split(label, norm(ROWS[sid][i]), maxsplit=1)[1])[-1]


FIVE["GE87"], ST["GE87"], SG["GE87"], g87 = {}, {}, {}, {}
for y in (2017, 2016):
    a = at("GE87", rf"^For the year ended December 31 \(In millions; per-share amounts in dollars\) \| Reported {y} \| ASC 606 \| Other Changes \| Restated {y}")
    i, rev = last("GE87", "Total revenues", a)
    j, pti = last("GE87", PTI, i)
    k, tax = last("GE87", TAX, j, j + 2)
    n, eps = last("GE87", r"Diluted earnings \(loss\) per share", k)
    FIVE["GE87"][y], ST["GE87"][y] = {"rev": rev, "eps": eps}, {"rev": rev, "pti": pti}
    if y == 2017:
        TAXP["GE87"] = (tax, pti)
    s = next(q for q in range(a, len(ROWS["GE87"])) if re.search(SUM, norm(ROWS["GE87"][q])) and
             re.search(rf"Reported {y}", " ".join(ROWS["GE87"][q:q + 5])) and "year ended" in " ".join(ROWS["GE87"][q:q + 5]))
    g87[y] = {x: last("GE87", re.escape(x) + r"(?: ?\([a-z]\))?", s, s + 16)[1] for x in S17}
    t = last("GE87", "Total segment revenues", s, s + 18)[1]
    assert abs(sum(g87[y].values()) - t) <= 1 and last("GE87", "Consolidated revenues", s, s + 20)[1] == rev, y
    SG["GE87"][y] = {"sp": last("GE87", r"Total segment profit \(loss\)", s, s + 36)[1], "rev": rev}
need("GE86", "As Restated (Unaudited) | (0.99) | 0.85 | 118,243 | 119,469 | (8,540) | 8,165")
assert [(FIVE["GE87"][y]["eps"], FIVE["GE87"][y]["rev"]) for y in (2017, 2016)] == [(-0.99, 118243), (0.85, 119469)] == [(FIVE["GE95"][y]["eps"], FIVE["GE95"][y]["rev"]) for y in (2017, 2016)]
assert [SG["GE87"][y] for y in (2017, 2016)] == [SG["GE95"][y] for y in (2017, 2016)]
E_ORDER[:0] = ["GE107", "GE101", "GE95", "GE87", "GE85"]
S_ORDER[:0] = ["GE107", "GE101", "GE95", "GE85"]
CFOA["GE87"] = CFOA["GE85"]


def report_groups(sid, y):
    if sid == "GE87":
        return [[x, round(v / 1000, 3), pct(g87[2016][x], v)] for x, v in g87[2017].items()]
    return lines(sid, LINES[y], 3 if y > 2017 else 5, 0, at(sid, SUM))


# ── the excluded years, each tested on the filings of its own date ──
AD = "GE's Adjusted EPS of {a} also leaves out non-operating benefit costs ({p} a share), which recur, so no figure without the one-offs alone is published"
for sid, t in (("GE84", "Industrial operating + Verticals EPS (excluding 4Q charges not included in November 13, 2017 guidance) (Non-GAAP) | 0.27 | 0.46 | (41 | )% | 1.05 | 1.49 | (30 | )%"),
               ("GE84", "Operating EPS (Non-GAAP) | (1.11) | 0.43 | U | (0.51) | 1.14 | U"), ("GE84", "Less: GE Capital other continuing EPS (Other Capital EPS) | 0.12 | (0.03) | (0.06) | (0.34)"),
               ("GE84", "Less: non-operating pension cost (net of tax) | 0.04 | 0.04 | 0.17 | 0.15"),
               ("GE93", "Adjusted EPS (Non-GAAP)(c) | 0.17 | 0.43 | (60 | )% | 0.65 | 1.00 | (35 | )%"), ("GE93", "Less: non-operating benefit costs (net of tax) | (0.05) | (0.04) | (0.25) | (0.18)"),
               ("GE93", "Less: goodwill impairments (net of tax) | (0.02) | (0.02) | (2.57) | (0.13)"),
               ("GE100", "Adjusted EPS (Non-GAAP) | 0.21 | 0.14 | 50% | 0.65 | 0.57 | 14%"), ("GE100", "Less: non-operating benefit costs (net of tax) | (0.10) | (0.06) | (0.26) | (0.25)"),
               ("GE106", "Adjusted EPS (Non-GAAP) | 0.08 | 0.20 | (60)% | 0.01 | 0.61 | (98)%"), ("GE106", "Less: non-operating benefit costs (net of tax) | (0.05) | (0.10) | (0.22) | (0.26)"),
               ("GE106", "Less: gains (losses) and impairments for disposed or held for sale businesses (net of tax) | — | (0.01) | 1.30 | —")):
    need(sid, t)
# 2020 as a year distorted by a benefit (method r2, AVGO FY2018): Adjusted EPS less the recurring benefit costs it adds back is a loss
assert round(0.01 - 0.22, 2) < 0 < FIVE["GE107"][2020]["eps"] == 0.59 < 1.30
X17 = "is a loss; the $1.05 the Q4 2017 release gives without its charges for insurance, impairments, businesses held for sale and tax reform also leaves out part of the pension cost and the rest of GE Capital, " \
      "so no figure without the one-offs alone is published"
K15 = "the $7.7 billion of after-tax GE Capital exit charges in continuing operations ($0.77 a share, FY2015 10-K)"
E17 = f"$(0.68) as reported {X17}"
E18 = "$(2.43) as reported, with $2.57 a share of goodwill impairments, is a loss; " + AD.format(a="$0.65", p="$0.25")
E18B = "$(2.47) as restated without Baker Hughes is a loss; " + AD.format(a="$0.57", p="$0.25")
E19 = "$(0.01) as reported is a loss; " + AD.format(a="$0.65", p="$0.26")
E20 = "$0.59 as reported holds $1.30 a share of net gains on businesses sold, above all BioPharma, and without its one-offs the year is a loss; " + AD.format(a="$0.01", p="$0.22")
EXC = {
    "GE85": {2015: J["EXC"]["GE70"], 2017: E17},
    "GE87": {2015: J["EXC"]["GE70"], 2017: f"$(0.99) as restated for the new accounting standards {X17}"},
    "GE95": {2015: f"$0.15 as restated is under half of what the year earned without {K15}, and no figure without the charges alone is published",
             2017: "$(0.99) as restated is a loss; " + AD.format(a="$1.00", p="$0.18"), 2018: E18},
    "GE101": {2015: f"$(0.13) as restated without Baker Hughes is a loss, with {K15} in it, and no figure without the charges alone is published",
              2017: "$(1.00) as restated without Baker Hughes is a loss; " + AD.format(a="$1.00", p="$0.18"), 2018: E18B, 2019: E19},
}
EXC["GE107"] = {**EXC["GE101"], 2020: E20}
PRE_EPS = {("GE85", 2017): -0.68, ("GE85", 2015): 0.17, ("GE87", 2017): -0.99, ("GE95", 2015): 0.15, ("GE95", 2017): -0.99, ("GE95", 2018): -2.43,
           ("GE101", 2015): -0.13, ("GE101", 2017): -1.0, ("GE101", 2018): -2.47, ("GE101", 2019): -0.01, ("GE107", 2018): -2.47, ("GE107", 2019): -0.01, ("GE107", 2020): 0.59}
assert all(FIVE[s][y]["eps"] == v for (s, y), v in PRE_EPS.items())
# 2016 stays in: its $1.8 billion gain on Appliances and $3.6 billion of pre-tax restructuring against each restated figure
for v in (0.85, 0.74):
    assert 1.8 / 9.130 < 0.5 * (v - 1.8 / 9.130) and 3.6 / 9.130 < 0.5 * (v + 3.6 / 9.130)


def history(first, lastfy):
    """As in gen_ge_2014.py: each of the ten years from the latest filing public that day; an excluded year keeps its revenues and shares."""
    eps, rev, sh, de, ds, src, exc = {}, {}, {}, {}, {}, [first], {}
    day = pub(first)
    for y in range(lastfy - 9, lastfy + 1):
        k = next(s for s in E_ORDER if pub(s) <= day and y in FIVE[s])
        n = next(s for s in S_ORDER if pub(s) <= day and y in SHARES[s])
        assert G["f_"](k) == G["f_"](n) == 1
        d, y_ = FIVE[k][y], str(y)
        rev[y_], sh[y_], ds[y_] = r4(d["rev"] / 1000), round(SHARES[n][y], 1), {"printed_m": SHARES[n][y], "source": n, "times": 1}
        if y in EXC[first]:
            exc[y_] = EXC[first][y]
        else:
            assert d["eps"] > 0, (first, y)
            eps[y_], de[y_] = d["eps"], {"printed": d["eps"], "source": k, "divided_by": 1}
        src += [k, n]
    v = [(y, round((rev[y] / rev[str(int(y) - 1)] - 1) * 100, 1)) for y in sorted(rev)[1:]]
    print("  ", first, "revenue changes", v)
    return eps, rev, sh, de, ds, sorted(dict.fromkeys(src), key=lambda s: (s != first, -int(s[2:]))), exc


# ── prints ──
PRINTS = [("Q4 2017", "GE84"), ("Q1 2018", "GE88"), ("Q2 2018", "GE90"), ("Q3 2018", "GE91"), ("Q4 2018", "GE93"), ("Q1 2019", "GE96"), ("Q2 2019", "GE97"), ("Q3 2019", "GE99"),
          ("Q4 2019", "GE100"), ("Q1 2020", "GE103"), ("Q2 2020", "GE104"), ("Q3 2020", "GE105"), ("Q4 2020", "GE106"), ("Q1 2021", "GE108"), ("Q2 2021", "GE110"), ("Q3 2021", "GE112")]
DETAIL = {"GE110": "GE111", "GE112": "GE113"}      # the 10-Q of the same morning
REVW = {"GE96": "Total revenues (GAAP) of $27.3 billion, down 2%", "GE97": "total revenues (GAAP) of $28.8 billion, down 1%", "GE99": "Total revenues (GAAP) $23.4B, flat",
        "GE100": "Total revenues (GAAP) $26.2B, (1.0)%", "GE103": "Total revenues (GAAP) $20.5B, (8)%", "GE104": "Total revenues (GAAP) $17.7B, (24)%", "GE105": "Total revenues (GAAP) $19.4B, (17)%",
        "GE106": "Total revenues (GAAP) $21.9B, (16)%", "GE108": "Total revenues (GAAP) $17.1B, (12)%", "GE110": "Total revenues (GAAP) $18.3B, +9%", "GE112": "Total revenues (GAAP) $18.4B, (1)%"}
ORDERS = {"GE97": "Total orders of $28.7 billion, down 4%; organic orders up 4%", "GE99": "Total orders $22.5B, (5)%; organic orders (1)%; backlog $386B, +14%", "GE100": "Total orders $24.9B, (5)%; organic orders (3)%",
          "GE103": "Total orders $19.5B, (5)%; organic orders (3)%", "GE104": "Total orders $13.8B, (38)%; organic orders (35)%", "GE105": "Total orders $15.5B, (31)%; organic orders (28)%",
          "GE106": "Total orders $23.2B, (7)%; organic orders (3)%", "GE108": "Total orders $17.0B, (13)%; organic orders (8)%", "GE110": "Total orders $18.3B, +33%; organic orders +30%",
          "GE112": "Total orders $22.1B, +42%; organic orders +42%"}
SEGORD = {"GE84": "Orders of $10.2 billion were down 25% with equipment down 24% and services down 26%.", "GE96": "Orders of $4.8 billion were down 14% reported but up 14% organically"}
CASH = {**{s: (r"Cash, cash equivalents and restricted cash and marketable securities", 1, "cash, restricted cash and marketable securities") for _, s in PRINTS},
        "GE84": (r"Cash and marketable securities", 1, "cash and marketable securities"),
        **{s: (r"Cash, cash equivalents and restricted cash", 1000, "cash and restricted cash") for s in ("GE106", "GE108", "GE110", "GE112")}}
QHEAD, YHEAD = J["QHEAD"], J["YHEAD"]
prints = []


def when(qn):
    """The next print, dated by the same quarter's release a year before: known on the day."""
    q, fy = int(qn[1]), int(qn[-4:])
    nq, ny = (q + 1, fy) if q < 4 else (1, fy + 1)
    d = by[f"Q{nq} {ny - 1}"]["published"]
    n = int(d[8:])
    part = "early" if n <= 10 else "mid" if n <= 20 else "late"
    return f"Q{nq} print ({part} {dt.date.fromisoformat(d):%B}, as a year before)"


for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    fin_name, ds = "GE Capital", DETAIL.get(sid, sid)
    rows = {}
    load(sid), load(ds)
    assert pub(ds) == pub(sid) and "before the open" in SOURCES[ds]["filed"], sid

    def g(label, n, a, key, b=None, s=ds):
        i, v = find(s, label, n, a, b)
        rows[key] = norm(ROWS[s][i])
        return i, v

    def block(a, tag=""):
        i, rev = g(QREV, 6, a, tag + "total revenues", a + 12)
        _, ind = g("Sales of goods and services", 6, a, tag + "sales of goods and services", i)
        j, pti = g(PTI, 6, i, tag + "earnings before income taxes", i + 18)
        assert "continuing" in (ROWS[ds][j - 1] + ROWS[ds][j]).lower(), (sid, ROWS[ds][j - 1])
        _, tax = g(TAX, 6, j, tag + "income taxes", j + 2)
        k, eps = g(r"Diluted earnings \(loss\) per share", 2, j, tag + "diluted eps from continuing operations", j + 40)
        head = " ".join(ROWS[ds][k - 2:k]).lower()
        assert "per-share amounts" in head and "continuing" in head.split("per-share amounts")[1], (sid, head)
        s = at(ds, r"^Total average equivalent shares", k)
        _, sh = g("Diluted", 2, s, tag + "diluted shares", s + 3)
        growth = printed_growth(rows[tag + "total revenues"])
        assert growth is None or abs(pct(rev[1], rev[0]) - growth) <= 0.55, (sid, growth, rev)
        return dict(rev=rev[:2], ind=ind[2:4], fin=rev[4:6], pti=pti, tax=tax, eps=eps, sh=sh)

    def block10q():
        a = at(ds, r"^STATEMENT OF EARNINGS \(LOSS\) \| Three months ended (?:June|September) 30$")
        assert ROWS[ds][a + 2].strip().endswith(f"| {fy} | {fy - 1}"), ROWS[ds][a + 2]
        i, rev = g(r"Total revenues \(Note 9\)", 2, a, "total revenues", a + 10)
        j, pti = g(PTI, 2, i, "earnings before income taxes", i + 22)
        k, tax = g(TAX, 2, j, "income taxes", j + 2)
        n, eps = g(r"Diluted earnings \(loss\) per share", 2, k, "diluted eps from continuing operations", k + 40)
        assert "from continuing operations" in ROWS[ds][n - 1]
        b = at(ds, r"^STATEMENT OF EARNINGS \(LOSS\) \(CONTINUED\) \| Three months ended (?:June|September) 30$", n)
        assert "GE Industrial | GE Capital" in ROWS[ds][b + 1]
        _, x = g("Sales of goods", 4, b, "GE Industrial sales of goods", b + 6)
        _, y = g("Sales of services", 4, b, "GE Industrial sales of services", b + 6)
        _, t = g("Total revenues", 4, b, "GE Industrial and GE Capital revenues", b + 8)
        ind = [x[z] + y[z] for z in (0, 1)]
        assert all(abs(ind[z] - t[z]) <= 1 for z in (0, 1)), (sid, ind, t)
        s = at(ds, r"(?i)^NOTE 18\. EARNINGS PER SHARE INFORMATION")
        _, sh = g(r"Total average equivalent shares", 4, s, "diluted shares", s + 30)
        assert f"| {fy} | {fy - 1}" in " ".join(ROWS[ds][s:s + 8]) and "Diluted | Basic" in " ".join(ROWS[ds][s:s + 8]), ROWS[ds][s:s + 8]
        return dict(rev=rev, ind=ind, fin=t[2:4], pti=pti, tax=tax, eps=eps, sh=[sh[0], sh[2]])

    if ds != sid:
        B = block10q()
        find(sid, "Total Revenues", 2), need(sid, f"Total Revenues | {B['rev'][0]:,.0f} | {B['rev'][1]:,.0f}")
    else:
        a = at(sid, QHEAD)
        assert QEND[q] in ROWS[sid][a] and f"| {fy} | {fy - 1} |" in ROWS[sid][a], (sid, ROWS[sid][a])
        B = block(a)
    sm = at(ds, SUM)
    isp, sp = g(r"Total segment profit(?: \(loss\))?(?:\(a\))?", 2, sm, "total segment profit", sm + 40)
    ic, fe = g("Capital", 2, isp - 1, "GE Capital earnings from continuing operations", isp)
    if ds == sid and any(re.match(r"GE Capital earnings \(loss\) from continuing operations", l) for l in ROWS[sid][a:a + 30]):
        assert find(sid, r"GE Capital earnings \(loss\) from continuing operations", 4, a, a + 30)[1][2:4] == fe, sid
    lab, unit, words = CASH[sid]
    cash = round(g(lab, 1, at(ds, r"(?i)^(?:CONDENSED )?STATEMENT OF FINANCIAL POSITION|STATEMENT OF FINANCIAL POSITION \(UNAUDITED\)"), "cash")[1][0] / unit, 1)
    rev, ind, fin, pti, eps = B["rev"], B["ind"], B["fin"], B["pti"], B["eps"]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "ind_m": ind[0], "ind_prior_m": ind[1], "fin_m": fin[0], "fin_prior_m": fin[1], "sp_m": sp[0], "sp_prior_m": sp[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": B["sh"][0]}
    segm, ptm = mg(sp[0], rev[0]), mg(pti[0], rev[0])
    d = dt.date.fromisoformat(pub(sid))
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]) + 0.0, "ind_pct": pct(ind[1], ind[0]), "fin_pct": pct(fin[1], fin[0]),
         "segm": segm, "segm_bp": round((segm - mg(sp[1], rev[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0] + 0.0, "eps_q_prior": eps[1] + 0.0, "diluted_shares_m": B["sh"][0],
         "sales_note": f"revenues {m_(rev[0])} vs {m_(rev[1])} a year earlier" + (f" ('{need(sid, REVW[sid])}')" if sid in REVW else ""),
         "seg_note": f"industrial sales {m_(ind[0])} vs {m_(ind[1])}, {fin_name} revenues {m_(fin[0])} vs {m_(fin[1])}; {fin_name} earnings from continuing operations {m_(fe[0])} vs {m_(fe[1])}",
         "margin_note": f"total segment profit {m_(sp[0])} vs {m_(sp[1])}, earnings from continuing operations before income taxes {m_(pti[0])} vs {m_(pti[1])}",
         "eps_note": f"diluted, continuing operations, {e_(eps[0] + 0.0)} vs {e_(eps[1] + 0.0)}",
         "orders_note": f"'{need(sid, ORDERS[sid])}'" if sid in ORDERS else f"by segment only; Power: '{need(sid, SEGORD[sid]).rstrip('.')}'" if sid in SEGORD else "no figure on orders (the exhibit filed is the tables alone)",
         "cash_note": f"{words} ${cash:g}B at {QEND[q]}, {fy}", "next_print": when(qn), "source_title": SRC[sid][3], "fin_name": fin_name}
    if ds != sid:
        P["detail_source"] = ds
    if "tables alone" in P["orders_note"]:
        assert not re.search(r"(?i)\borders of\b|\btotal orders\b|\bbacklog\b", TXT[sid].split("Financial Measures That Supplement GAAP")[0]), sid
    ago = by[f"Q{q} {fy - 1}"]
    moved = {k: round(raw[k[:-2] + "_prior_m"] / ago["raw"][k] - 1, 4) for k in ("rev_m", "ind_m", "fin_m")}
    print(qn, "year-ago quarter against its own release:", moved, "segment profit", raw["sp_prior_m"], ago["raw"]["sp_m"], "EPS", raw["eps_q_prior"], ago["raw"]["eps_q"])
    lo = {"rev_m": -0.23, "ind_m": -0.25, "fin_m": -0.57}      # Baker Hughes left from Q3 2019 (industrial), GECAS from Q1 2021 (financial)
    assert all(lo[k] < x < 0.01 for k, x in moved.items()), (qn, moved)
    if fy == 2018:                               # the year-ago quarters are those the 8-K of April 13, 2018 restates
        need("GE87", next(l for l in ROWS["GE87"] if re.match("Total revenues", l) and cells(l)[-1] == rev[1]))
    if q == 4:
        Y = block(at(sid, YHEAD), "year: ")
        spy = find(sid, r"Total segment profit \(loss\)", 4, sm, sm + 40)[1][2:4]
        k, tx, yp = f"FY{fy % 100:02d}", -Y["tax"][0], Y["pti"][0]
        xk = next(s for s, y in TENK.items() if y == fy)
        P["fy_actual"] = {"fy": fy, "fy_label": k, "eps_normalized": None, "revenue_usd_b": r4(Y["rev"][0] / 1000), "diluted_shares_m": Y["sh"][0],
                          "op_margin": mg(spy[0], Y["rev"][0]), "op_margin_note": f"{k} total segment profit {m_(spy[0])} / revenues ${Y['rev'][0]:,.0f}M ({qn} release)",
                          "pretax_margin": mg(yp, Y["rev"][0]), "pretax_margin_note": f"{k} earnings from continuing operations before income taxes {m_(yp)} / revenues ${Y['rev'][0]:,.0f}M ({qn} release)",
                          "tax_rate": r4(tx / yp), "tax_note": f"{k} {'provision for' if tx > 0 else 'benefit from'} income taxes ${abs(tx):,.0f}M / earnings before income taxes {m_(yp)}",
                          "sales_growth": pct(Y["rev"][1], Y["rev"][0]), "groups": lines(sid, LINES[fy], 4, 2, sm), "groups_basis": f"{k} segment revenues ({qn} release)",
                          "normalization_note": f"{k} is excluded: {EXC[xk][fy]}", "excluded_note": EXC[xk][fy], "excluded_source": sid}
        assert Y["eps"][0] == FIVE[xk][fy]["eps"], (qn, Y["eps"])
        kid = next(s for s in E_ORDER if pub(s) < pub(sid) and fy - 1 in FIVE[s])
        was = FIVE[kid][fy - 1]
        if (was["eps"], was["rev"]) != (Y["eps"][1], Y["rev"][1]):
            assert fy == 2019 and Y["eps"][1] == -2.47, (qn, was, Y["eps"], Y["rev"])
            P["fy_actual"]["restates"] = {"2018": {"eps_normalized": None, "revenue_usd_b": r4(Y["rev"][1] / 1000), "diluted_shares_m": Y["sh"][1], "excluded_note": E18B}}
            P["fy_actual"]["normalization_note"] += "; 2018's revenues as that release restates them without Baker Hughes"
            print("  restates", fy - 1, was, "->", Y["eps"][1], Y["rev"][1])
    by[qn] = P
    prints.append(P)

# ── guides: words, and ranges on a basis of their own ──
W = "words: no figure for the company"
NOG = "the company gives no equivalent GAAP range"
O = lambda rng, more="": f"{rng} for 'Adjusted EPS', before non-operating benefit costs, gains and restructuring; {NOG}{more}"
N = "a range on a basis of its own, not reported EPS"
MW = "adjusted profit margin "
CANT = "We cannot provide a reconciliation of the differences between the non{h}GAAP expectations and corresponding GAAP measure for Adjusted EPS* in {y} without unreasonable effort"
GUIDES = [
    dict(fy=2017, sid="GE83", doc="8-K of January 16, 2018", note="charges for the fourth quarter of 2017, no range for the year",
         quote="This will result in a $6.2 billion charge ($7.5 billion upon remeasurement under tax reform) on an after-tax GAAP basis to GE’s earnings in the fourth quarter of 2017.",
         more=["Those actions are estimated to result in goodwill and other asset impairment charges of approximately $1.8 billion on an after-tax basis in the fourth quarter of 2017."]),
    dict(fy=2018, sid="GE85", doc="FY2017 10-K", quote="2018 Adjusted EPS Target* $1.00-1.07", note=N, other=f"$1.00-1.07 for 'Adjusted EPS', before non-operating pension cost, gains and restructuring; {NOG}",
         more=["1) | Non-operating pension cost*.", "2) | Gains and restructuring net income/(loss).", "The company cannot provide an equivalent GAAP guidance range without unreasonable effort"]),
    dict(fy=2018, sid="GE89", doc="8-K of June 26, 2018", note=W, quote="GE plans to separate GE Healthcare into a standalone company, pursue an orderly separation from BHGE over the next two to three years"),
    dict(fy=2019, sid="GE96", doc="Q1 2019 release", quote="2019 guidance remains unchanged", note="words: the filing gives no figure"),
    dict(fy=2019, sid="GE97", doc="Q2 2019 release", quote="adjusted EPS to $0.55 - $0.65", note=N, other=O("$0.55-0.65"), more=[CANT.format(h="-", y=2019)], margin=MW + "'~Flat to up ~100 basis points'",
         mq="Adjusted GE Industrial Margin* Expansion | ~Flat to up ~100 basis points | ~Flat to up ~100 basis points"),
    dict(fy=2019, sid="GE99", doc="Q3 2019 release", quote="Adjusted EPS* | $0.50 - $0.60 | $0.55 - $0.65 | $0.50 - $0.60 | $0.55 - $0.65", note=N, other=O("$0.55-0.65"), more=[CANT.format(h=" ", y=2019)],
         margin=MW + "'~Flat to up ~100 bps'", mq="Adjusted GE Industrial Margin* Expansion | ~Flat to up ~100 bps | ~Flat to up ~100 bps | ~Flat to up ~100 bps | ~Flat to up ~100 bps"),
    dict(fy=2020, sid="GE100", doc="Q4 2019 release", quote="Adjusted earnings per share* of $0.50 to $0.60.", note=N, other=O("$0.50-0.60"), more=[CANT.format(h="-", y=2020)],
         margin=MW + "'to expand organically in a range from 0 to 75 basis points'", mq="Adjusted GE Industrial profit margin* to expand organically in a range from 0 to 75 basis points."),
    dict(fy=2020, sid="GE102", doc="8-K of April 9, 2020", quote="GE withdraws financial guidance due to uncertainty associated with COVID-19", note="the range of January 2020 no longer stands", withdrawn=True),
    dict(fy=2020, sid="GE103", doc="Q1 2020 release", quote="As a result, on April 9, 2020, GE withdrew its guidance for 2020.", note="no range stands"),
    dict(fy=2021, sid="GE106", doc="Q4 2020 release", quote="Adjusted earnings per share* of $0.15 to $0.25.", note=N, other=O("$0.15-0.25"), more=[CANT.format(h="-", y=2021)],
         margin=MW + "'to expand organically by 250-plus basis points'", mq="Adjusted GE Industrial profit margin* to expand organically by 250-plus basis points."),
    dict(fy=2021, sid="GE108", doc="Q1 2021 release", quote="Adjusted earnings per share* of $0.15 to $0.25.", note=N, other=O("$0.15-0.25"), more=[CANT.format(h="-", y=2021)],
         margin=MW + "'to expand organically by 250-plus basis points'", mq="Adjusted GE Industrial profit margin* to expand organically by 250-plus basis points."),
    dict(fy=2021, sid="GE110", doc="Q2 2021 release", quote="Adjusted earnings per share* of $0.15 to $0.25.", note=N, other=O("$0.15-0.25"), more=[CANT.format(h="-", y=2021)],
         margin=MW + "'to expand organically by 250-plus basis points'", mq="Adjusted GE Industrial profit margin* to expand organically by 250-plus basis points."),
    dict(fy=2021, sid="GE112", doc="Q3 2021 release", quote="Adjusted earnings per share* | $1.20–$2.00-a) | $1.20–$2.00-a) | $1.80–$2.10", note=N, other=O("$1.80-2.10"), more=[CANT.format(h="-", y=2021)],
         margin=MW + "'350+ bps expansion'", mq="Adjusted GE Industrial profit margin* | 250+ bps expansion | 250+ bps expansion | 350+ bps expansion"),
    dict(fy=2021, sid="GE115", doc="8-K of November 9, 2021", note=W, quote="it plans to form three industry-leading, global, investment-grade public companies from GE’s (i) Aviation business, (ii) Healthcare business and (iii) combined Renewable Energy, Power and Digital businesses",
         more=["GE intends to pursue a tax-free spin-off of GE Healthcare in early 2023"]),
]
for sid in ("GE88", "GE90", "GE91", "GE93"):     # the exhibits of 2018 are tables with their notes: no range of any kind
    assert not re.search(r"(?i)EPS[^.|]{0,40}\$\d\.\d\d ?[-–] ?\$?\d", (load(sid), TXT[sid])[1]), sid
guides = []
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []) + ([x["mq"]] if "mq" in x else []):
        need(x["sid"], t)
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"].rstrip("."), "more_quotes": x.get("more", []), "eps_guide": None,
                   "eps_guide_note": None, "eps_bound": None, "rev_guide_usd_b": None, "note": x["note"]})
    for k, f in (("other", "eps_other"), ("margin", "margin_words"), ("withdrawn", "withdrawn")):
        if x.get(k):
            guides[-1][f] = x[k]

# ── dividends: each rate from the first GE filing that states it in numbers ──
D1 = "On October 30, 2018 we announced plans to reduce our quarterly dividend from $0.12 cents to $0.01 cent per share beginning with the Board’s next dividend declaration, which is expected to occur in December 2018."
DIV = [{"published": pub("GE84"), "source": "GE84", "quarterly": 0.12, "note": f"$0.12 a quarter: '{need('GE84', 'Dividends declared per common share | 0.12 | 0.24 | (50 | )%')}' (Q4 2017 release)"},
       {"published": pub("GE92"), "source": "GE92", "quarterly": 0.01, "note": f"$0.01 a quarter: '{need('GE92', D1).rstrip('.')}' (Q3 2018 10-Q)"},
       {"published": pub("GE113"), "source": "GE113", "quarterly": 0.08, "note": f"$0.08 a quarter: '{need('GE113', 'Dividends declared per common share | 0.08 | 0.08 | 0.24 | 0.24')}' (Q3 2021 10-Q)"}]

# ── vintages ──
L17 = "aircraft engines, power generation, oil and gas production equipment, medical imaging, financing and industrial products"
L19 = "gas and steam turbines, wind turbines, aircraft engines, medical imaging, financial services"
B17 = "We are a global digital industrial company, transforming industry with software-defined machines and solutions that are connected, responsive and predictive."
B18 = "We are a leading global high-tech industrial company."
B19 = "high-tech industrial company that operates worldwide through its four industrial segments, Power, Renewable Energy, Aviation and Healthcare, and its financial services segment, Capital."
AIR = "The airline industry, for example, is highly cyclical"
CY = "secular, cyclical and competitive pressures in our Power business"
DVT = "On February {d}, {y}, our Board of Directors approved a quarterly dividend of ${r:.2f} per share of common stock"
INFO = {   # the 10-K's header line, its sentence on the business, quarterly dividend and its words, its words on cycles in one business
    "GE85": (L17, B17, 0.12, DVT.format(d=9, y=2018, r=0.12), None),
    "GE95": (L17, B18, 0.01, DVT.format(d=15, y=2019, r=0.01), "secular and cyclical pressures in our Power business"),
    "GE101": (L19, B19, 0.01, "Dividends declared per common share | 0.04 | 0.37 | 0.84", CY),
    "GE107": (L19, B19, 0.01, "Dividends declared per common share | 0.04 | 0.04 | 0.37", CY)}
DOC = {"GE85": "FY2017 10-K", "GE87": "8-K of April 13, 2018", "GE95": "FY2018 10-K", "GE101": "FY2019 10-K", "GE107": "FY2020 10-K"}
KQ = {**{s: s for s in TENK}, "GE87": "GE85"}
FOSSIL = "renewable energy is increasingly able to compete with fossil fuels"
WORDS = {}
for sid in TENK:
    load(sid)
    n = lambda w: len(re.findall(rf"(?i)\b{w}", TXT[sid]))
    k, early = DOC[sid], sid in ("GE85", "GE95")
    assert n("e-commerce") == n("electronic commerce") == n("streaming") == n("electric vehicle") == n("electric car") == n("cryptocurrenc") == n("bitcoin") == n("digital currenc") == 0, sid
    assert (n(r"cloud\b") > 0) == early and (n("decarboni") > 0) == (sid == "GE107"), sid
    need(sid, FOSSIL)
    if early:
        need(sid, "reduced demand in our Power business as a result of increased market penetration by renewables")
    if sid == "GE107":
        need(sid, "major trends in our industries, such as decarbonization and digitization")
    WORDS[sid] = {"CLOUD": f"the {k} uses the word cloud for GE's own offerings only" if early else f"the {k} does not use the word cloud",
                  "ECOMMERCE": f"the {k} does not use the word e-commerce", "STREAMING": f"the {k} does not use the word streaming, and GE sold its last interest in NBCUniversal in 2013",
                  "ENERGY_TRANSITION": (f"GE sells equipment and services to oil and gas producers and utilities and owns no reserves; the {k} says '{FOSSIL}' of a market GE sells to, and names 'reduced demand in our Power business as a "
                                        "result of increased market penetration by renewables' among its risks" if early else
                                        f"GE sells gas, steam and wind turbines and owns no reserves or refinery; the {k} says '{FOSSIL}' of a market GE sells to"
                                        + (", and names 'major trends in our industries, such as decarbonization'" if sid == "GE107" else "")),
                  "EV": f"the {k} does not use the words electric vehicle", "CRYPTO": f"the {k} does not use the word cryptocurrency, and GE Capital leases, lends and insures but runs no payment network, deposit bank or exchange"}
VINT = []
for sid, y in {"GE85": 2017, "GE87": 2017, "GE95": 2018, "GE101": 2019, "GE107": 2020}.items():
    doc, k, kq = DOC[sid], f"FY{y % 100:02d}", KQ[sid]
    line, biz, dq, dt_, cyc = INFO[kq]
    eps, rev, sh, de, ds, srcs, exc = history(sid, y)
    econ = need(kq, re.search(r"They are also affected by local and regional economic environments, including [^.]*\." if y <= 2018 else
                              r"The business and operating results of our industrial businesses have been, and will continue to be, affected by worldwide economic conditions, including [^.]*\.", TXT[kq])[0])
    need(kq, AIR), need(kq, dt_), need(kq, biz)
    assert (cyc is None) == (len(re.findall(r"(?i)\bcyclical\b", TXT[kq])) == 1), sid
    cyc and need(kq, cyc)
    sp, own, (tx, ptx) = SG[sid][y], ST[sid][y], TAXP[sid]
    if y < 2020:
        tr = find(kq, r"Net dispositions \(purchases\) of GE shares for treasury", 3)[1][0]
        ret = f"net {'purchases' if tr < 0 else 'dispositions'} of GE shares ${abs(tr):,.0f}M in {y}"
    else:
        need(kq, "GE did not repurchase any equity securities during the three months ended December 31, 2020.")
        ret = "no purchase of GE shares in the fourth quarter of 2020"
    VINT.append({
        "published": pub(sid), "doc": doc, "sources": list(dict.fromkeys(srcs + [kq] + (["GE86"] if sid == "GE87" else []))), "company": COMPANY, "exchange": "NYSE", "symbol": "GE", "business_line": line, "fy_label": k,
        "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in rev}, "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds, "eps_excluded": exc,
        "shares_note": "average diluted shares, millions", "normalization": NORM + "".join(f"; {yy} is excluded: {t}" for yy, t in exc.items()), "pe_window_start": f"{y - 9}-01-01",
        "prev_fy_op_margin": mg(sp["sp"], sp["rev"]), "prev_fy_op_margin_note": f"{k} total segment profit ${sp['sp']:,.0f}M / revenues ${sp['rev']:,.0f}M ({doc})",
        "check_pretax_margin": mg(own["pti"], own["rev"]), "check_pretax_note": f"{k} earnings from continuing operations before income taxes {m_(own['pti'])} / revenues ${own['rev']:,.0f}M ({doc})",
        "tax_rate": r4(-tx / ptx), "tax_note": f"{k} {'income taxes' if tx < 0 else 'income tax benefit'} ${abs(tx):,.0f}M / earnings before income taxes {m_(ptx)} ({doc})", "prev_fy_sales_growth": pct(rev[str(y - 1)], rev[str(y)]),
        "dividend_annual": round(dq * 4, 4), "dividend_note": f"${dq:.2f} a quarter: '{dt_}' ({DOC[kq]})", "cash_label": k, "cash_flow_b": CFOA[sid],
        "cash_note": f"cash from GE's operating activities, dividends from GE Capital included ({DOC[kq]})", "cash_return_text": ret, "groups": report_groups(sid, y), "groups_basis": f"{k} segment revenues ({doc})",
        "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE", "kind_text": "A diversified industrial and financial company",
        "why": f"'{biz}' '{econ}' ({DOC[kq]}). The {DOC[kq]} calls the airline industry, a customer, 'highly cyclical'" + (f" and speaks of '{cyc}', one segment," if cyc else "")
               + " but not the business as a whole, so DURABLE (the kind changes the class label only)",
        "cloud_words": WORDS[kq]["CLOUD"], "theme_words": {t: w for t, w in WORDS[kq].items() if t != "CLOUD"}})
for p in prints:                                # the full year of a Q4 release is the 10-K's that follows
    x = p.get("fy_actual")
    if x:
        v, y = next(v for v in VINT if v["doc"] == f"FY{x['fy']} 10-K"), str(x["fy"])
        assert (v["revenue_usd_b"][y], v["diluted_shares_m"][y], v["eps_excluded"][y]) == (x["revenue_usd_b"], x["diluted_shares_m"], x["excluded_note"]), p["quarter"]
        assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["groups"]) == (x["op_margin"], x["pretax_margin"], x["tax_rate"], x["groups"]), (p["quarter"], v["groups"], x["groups"])

# ── the distribution, the reverse split and the header after a sale ──
need("GE94", "The exchange ratio for the combined Spin-off/merger transaction is 0.005371, meaning participating GE shareholders will receive 0.005371 shares of Wabtec common stock for each outstanding share of GE common stock held.")
assert pub("GE94") == "2019-02-26" and YSPLIT["2019-02-26"] == 1.04 and YSPLIT["2021-08-02"] == 0.125
DIST = [{"kind": "spin-off", "name": "Transportation business, merged with Wabtec", "effective": "2019-02-26", "published": pub("GE94"), "source": "GE94", "yahoo_numerator": 104, "yahoo_denominator": 100,
         "note": "0.005371 of a Wabtec share for each GE share; Yahoo books it as a split of 104:100, which is undone for the days before it"}]
need("GE109", "GE common stock is expected to begin trading on a split-adjusted basis on August 2, 2021")
SPLIT = {"effective": "2021-08-02", "ratio": 0.125, "published": pub("GE109"), "source": "GE109",
         "note": need("GE109", "it will proceed with the 1-for-8 reverse stock split")}
need("GE98", "reduced GE’s ownership interest in BHGE from 50.2% to 36.8%, resulting in GE no longer controlling BHGE")
need("GE114", "completed the previously announced combination of its GE Capital Aviation Services (“GECAS”) business in its Capital segment with AerCap Holdings N.V.")
LINES_BIZ = [{"published": pub("GE98"), "source": "GE98", "business_line": "aircraft engines, power generation, medical imaging, financing and industrial products, 36.8% of an oil and gas services company",
              "note": "'reduced GE’s ownership interest in BHGE from 50.2% to 36.8%' on September 16, 2019"},
             {"published": pub("GE114"), "source": "GE114", "business_line": "gas and steam turbines, wind turbines, aircraft engines, medical imaging, run-off insurance",
              "note": "'completed the previously announced combination of its GE Capital Aviation Services' with AerCap on November 1, 2021"}]

# ── prices as traded: the monthly average prices GE paid for its shares, and the June 30 market values the 10-Ks print ──
real = lambda d: math.prod(r for x, r in YSPLIT.items() if x > d)
M = J["M"]
n_, bad = 0, []
for a, r in sorted(ACC.items(), key=lambda x: x[1][0]):
    if r[2] == "10-Q" and "2018-01-01" <= r[0] <= "2021-12-31":
        SRC["GE_Q"] = (a, "tenq", "10-Q", "", "")
        TXT.pop("GE_Q", None)
        load("GE_Q")
        for l in ROWS["GE_Q"]:
            m = re.match(rf"({M}) \|(.*)", l)
            v = cells(l) if m else []
            if len(v) == 3 and v[0] == v[2] > 10 and 5 < v[1] < 40:
                mon = f"{r[0][:4]}-{M.split('|').index(m[1]) + 1:02d}"
                ds_ = [d for d in DAYS if d.startswith(mon)]
                lo, hi = min(PX[d][1] * real(d) for d in ds_), max(PX[d][0] * real(d) for d in ds_)
                n_ += 1
                if not lo * 0.988 <= v[1] <= hi * 1.012:
                    bad.append((r[0], l[:80], round(lo, 2), round(hi, 2)))
SRC.pop("GE_Q", None)
print("2018-2021 prices:", n_, "monthly average prices paid for shares, outside the month's trading range:", bad)
assert n_ == 11 and not bad
for sid, day, val, out_ in (("GE95", "2018-06-29", 116.2, 8705.0801), ("GE101", "2019-06-28", 90.1, 8740.232), ("GE107", "2020-06-30", 58.9, 8767.942)):
    need(sid, f"was at least ${val} billion."), need(sid, f"There were {round(out_ * 1e6):,} shares")
    got = val * 1000 / out_
    print("  market value of June 30 over the shares of January:", sid, round(got, 2), "close", round(PX[day][2] * real(day), 2))
    assert 0.97 < got / (PX[day][2] * real(day)) < 1.005, sid

facts = {**old, "_doc": old["_doc"].replace("gen_ge_2014.py (2008-2009: gen_ge.py; 2010-2013: gen_ge_2010.py)", "gen_ge_2018.py (2008-2009: gen_ge.py; 2010-2013: gen_ge_2010.py; 2014-2017: gen_ge_2014.py)"), "sources": SOURCES,
         "history_vintages": old["history_vintages"] + VINT, "prints": old["prints"] + prints, "guides": old["guides"] + guides, "dividends": old["dividends"] + DIV,
         "business_lines": old["business_lines"] + LINES_BIZ, "splits": old["splits"] + [SPLIT], "distributions": DIST}
assert "gen_ge_2018.py" in facts["_doc"]
facts = json.loads(json.dumps(facts))
for k in old:                                    # every earlier fact unchanged, in place
    if k in ("history_vintages", "prints", "guides", "dividends", "business_lines", "splits", "distributions"):
        assert facts[k][:len(old[k])] == old[k] and [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
    elif k == "sources":
        assert all(facts[k][s] == x for s, x in old[k].items())
    elif k != "_doc":
        assert facts[k] == old[k], k
if "--check" in ARGS:
    same = json.load(open(OUT, encoding="utf-8")) == facts
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump({f: c for f, c in G["CHECK"].items()}, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints, {len(facts['guides'])} guides, {sum(map(len, G['CHECK'].values()))} strings on the checklist")
for v in VINT:
    print(v["published"], v["doc"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["cash_flow_b"], v["cash_return_text"], v["groups"])
for p in prints:
    print(p["published"], p["quarter"], {k: p[k] for k in ("sales_b", "sales_pct", "ind_pct", "fin_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "cash_note", "next_print")})
