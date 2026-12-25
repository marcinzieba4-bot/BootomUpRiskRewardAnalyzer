#!/usr/bin/env python3
"""
Extend retro/facts/GE.json with 2022-2026 (retro/README.md, "GE 2022-2026"). It runs gen_ge_2018.py first (which runs the three before it),
appends the filings accepted from 2022-01-25 to 2026-12-18, and asserts that each earlier fact is unchanged.

    the downloads of the four earlier generators, then
    python3 retro/tools/edgar.py fetch 40545 DIR --from 2022-01-01 --to 2026-12-24 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/ge/gen_ge_2022.py DIR       # -> retro/facts/GE.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Do not run the four earlier generators by themselves any more: each writes its own shorter sheet.

What changes in these filings, each read from its own document:
- the Q4 2021 release gives up the columns for the industrial side and GE Capital. The statement of earnings then prints two kinds of
  revenue: sales of equipment and services, and the revenues of the run-off insurance business, what is left of GE Capital. They are the
  two sides from there on ('fin_name' Insurance);
- 2021, 2022 and 2023 are excluded, each tested on every filing that prints it: a loss, a year whose listed charges are larger than what it
  earned, and a year whose listed gains are larger than the rest of its earnings. 2024 and 2025 are used as reported. The ranges for
  Adjusted EPS are shown, not used ('eps_other');
- two distributions that Yahoo books as splits: GE HealthCare (2023-01-04) and GE Vernova (2024-04-02);
- four 8-Ks print past years without a spun-off business: the furnished ones of 2023-02-15 and 2024-04-11, in billions and for one year,
  and the full recast of the FY2022 report of 2023-04-25 are vintages; the one of 2024-06-21 covers a single quarter and is not used;
- most releases leave the statement of earnings to the 10-Q of the same morning ('detail_source'); the releases of Q4 2024, Q2 2025 and
  Q4 2025 print it without a share count, which is derived from the earnings and the EPS they print;
- the company operates as GE Aerospace from 2024-04-02 ('company_names'); its legal name stays.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[:]
DIR = ARGS[1]
_src = open(os.path.join(HERE, "gen_ge_2018.py"), encoding="utf-8").read()
_out = 'OUT = os.path.join(G["ROOT"], "retro", "facts", "GE.json")\n'
assert _src.count("\n" + _out) == 1
K = {"__file__": os.path.join(HERE, "gen_ge_2018.py"), "__name__": "gen_ge_2018"}
sys.argv = [ARGS[0], DIR]
exec(compile(_src.replace("\n" + _out, '\nOUT = os.path.join(DIR, "GE_2008_2021.json")\n'), "gen_ge_2018.py", "exec"), K)
sys.argv = ARGS
print("--- 2008-2021 regenerated; 2022-2026 follows")
G = K["G"]
old = json.loads(json.dumps(K["facts"]))
OUT = os.path.join(G["ROOT"], "retro", "facts", "GE.json")
SRC, ROWS, TXT, SOURCES, DAYS, PX, YSPLIT, ACC = (G[k] for k in ("SRC", "ROWS", "TXT", "SOURCES", "DAYS", "PX", "YSPLIT", "ACC"))
load, need, cells, find, at, norm, pub, pct, mg, r4 = (G[k] for k in ("load", "need", "cells", "find", "at", "norm", "pub", "pct", "mg", "r4"))
FIVE, SHARES, ST, SG, E_ORDER, S_ORDER, by, MON, QEND = (G[k] for k in ("FIVE", "SHARES", "ST", "SG", "E_ORDER", "S_ORDER", "by", "MON", "QEND"))
dt, ET, COMPANY, NORM = G["dt"], G["ET"], G["COMPANY"], G["NORM"]
m_, e_, when, printed_growth, real, M = (K[k] for k in ("m_", "e_", "when", "printed_growth", "real", "M"))
R = "results (8-K exhibit 99)"
Q10 = lambda q: (f"{q} Form 10-Q", f"the statement of earnings and the segments of the {q} print")
MORE = {
    "GE116": ("0000040545-22-000002", "eightk", "EX-99", f"Q4 and full-year 2021 {R}", "the Q4 2021 print, the 2021 figures, 2020 without GECAS and the 2022 range on its own basis"),
    "GE117": ("0000040545-22-000004", "eightk", "8-K", "impairment at GE Steam Power (8-K, item 7.01)", "the charge announced on February 10, 2022"),
    "GE118": ("0000040545-22-000008", "tenk", "10-K", "FY2021 Form 10-K", "the FY2021 history vintage: 2019-2021; the business and risk-factor sentences"),
    "GE119": ("0000040545-22-000026", "eightk", "EX-99", f"Q1 2022 {R}", "the Q1 2022 print"),
    "GE120": ("0000040545-22-000027", "tenq", "10-Q", *Q10("Q1 2022")),
    "GE121": ("0000040545-22-000048", "eightk", "EX-99", f"Q2 2022 {R}", "the Q2 2022 print"),
    "GE122": ("0000040545-22-000050", "tenq", "10-Q", *Q10("Q2 2022")),
    "GE123": ("0000040545-22-000059", "eightk", "EX-99", f"Q3 2022 {R}", "the Q3 2022 print and the lowered 2022 range on its own basis"),
    "GE124": ("0000040545-22-000060", "tenq", "10-Q", *Q10("Q3 2022")),
    "GE125": ("0001193125-22-295436", "eightk", "8-K", "approval of the GE HealthCare spin-off (8-K, item 8.01)", "the terms of the distribution announced on November 30, 2022"),
    "GE126": ("0001193125-23-001157", "eightk", "8-K", "completed spin-off of GE HealthCare (8-K, item 2.01)", "the distribution of one GE HealthCare share for every three GE shares"),
    "GE127": ("0000040545-23-000019", "eightk", "EX-99", f"Q4 and full-year 2022 {R}", "the Q4 2022 print, the 2022 figures and the 2023 range on its own basis"),
    "GE128": ("0000040545-23-000023", "tenk", "10-K", "FY2022 Form 10-K", "the FY2022 history vintage: 2020-2022; the business and risk-factor sentences"),
    "GE129": ("0000040545-23-000030", "eightk", "EX-99.1", "2022 without GE HealthCare, preliminary (8-K exhibit 99.1)", "2022 without GE HealthCare, in billions"),
    "GE130": ("0000040545-23-000135", "eightk", "EX-99", f"Q1 2023 {R}", "the Q1 2023 print and the 2023 range on its own basis"),
    "GE131": ("0000040545-23-000136", "tenq", "10-Q", *Q10("Q1 2023")),
    "GE132": ("0000040545-23-000137", "eightk", "EX-99.A", "FY2022 report recast without GE HealthCare (8-K exhibit 99(a))", "2020-2022 without GE HealthCare and under the new insurance accounting"),
    "GE133": ("0000040545-23-000196", "eightk", "EX-99", f"Q2 2023 {R}", "the Q2 2023 print and the raised 2023 range on its own basis"),
    "GE134": ("0000040545-23-000198", "tenq", "10-Q", *Q10("Q2 2023")),
    "GE135": ("0000040545-23-000240", "eightk", "EX-99", f"Q3 2023 {R}", "the Q3 2023 print and the raised 2023 range on its own basis"),
    "GE136": ("0000040545-23-000238", "tenq", "10-Q", *Q10("Q3 2023")),
    "GE137": ("0000040545-24-000024", "eightk", "EX-99", f"Q4 and full-year 2023 {R}", "the Q4 2023 print, the 2023 figures and the words on 2024"),
    "GE138": ("0000040545-24-000027", "tenk", "10-K", "FY2023 Form 10-K", "the FY2023 history vintage: 2021-2023; the business and risk-factor sentences"),
    "GE139": ("0000040545-24-000040", "eightk", "8-K", "approval of the GE Vernova spin-off (8-K, item 8.01)", "the terms of the distribution announced on February 29, 2024"),
    "GE140": ("0001193125-24-084038", "eightk", "8-K", "completed spin-off of GE Vernova (8-K, item 2.01)", "the distribution of one GE Vernova share for every four GE shares; the name GE Aerospace"),
    "GE141": ("0000040545-24-000097", "eightk", "EX-99.1", "2023 without GE Vernova, preliminary (8-K exhibit 99.1)", "2023 without GE Vernova, in billions, and its two new segments"),
    "GE142": ("0000040545-24-000112", "eightk", "EX-99", f"Q1 2024 {R}", "the Q1 2024 print and the 2024 range on its own basis"),
    "GE143": ("0000040545-24-000113", "tenq", "10-Q", *Q10("Q1 2024")),
    "GE144": ("0000040545-24-000174", "eightk", "EX-99", f"Q2 2024 {R}", "the Q2 2024 print, the raised 2024 range on its own basis and the $0.28 quarterly dividend"),
    "GE145": ("0000040545-24-000176", "tenq", "10-Q", *Q10("Q2 2024")),
    "GE146": ("0000040545-24-000199", "eightk", "EX-99", f"Q3 2024 {R}", "the Q3 2024 print and the raised 2024 range on its own basis"),
    "GE147": ("0000040545-24-000200", "tenq", "10-Q", *Q10("Q3 2024")),
    "GE148": ("0000040545-25-000009", "eightk", "EX-99", f"Q4 and full-year 2024 {R}", "the Q4 2024 print, the 2024 figures, 2023 without GE Vernova and the 2025 range on its own basis"),
    "GE149": ("0000040545-25-000015", "tenk", "10-K", "FY2024 Form 10-K", "the FY2024 history vintage: 2022-2024; the business and risk-factor sentences"),
    "GE150": ("0000040545-25-000061", "eightk", "EX-99", f"Q1 2025 {R}", "the Q1 2025 print and the 2025 range on its own basis"),
    "GE151": ("0000040545-25-000062", "tenq", "10-Q", "Q1 2025 Form 10-Q", "the statement of operations and the segments of the Q1 2025 print; the $0.36 quarterly dividend"),
    "GE152": ("0000040545-25-000108", "eightk", "EX-99", f"Q2 2025 {R}", "the Q2 2025 print and the raised 2025 range on its own basis"),
    "GE153": ("0000040545-25-000131", "eightk", "EX-99", f"Q3 2025 {R}", "the Q3 2025 print and the raised 2025 range on its own basis"),
    "GE154": ("0000040545-25-000132", "tenq", "10-Q", *Q10("Q3 2025")),
    "GE155": ("0000040545-26-000005", "eightk", "EX-99", f"Q4 and full-year 2025 {R}", "the Q4 2025 print, the 2025 figures and the 2026 range on its own basis"),
    "GE156": ("0000040545-26-000008", "tenk", "10-K", "FY2025 Form 10-K", "the FY2025 history vintage: 2023-2025; the business and risk-factor sentences"),
    "GE157": ("0000040545-26-000026", "eightk", "EX-99", f"Q1 2026 {R}", "the Q1 2026 print and the 2026 range on its own basis"),
    "GE158": ("0000040545-26-000027", "tenq", "10-Q", "Q1 2026 Form 10-Q", "the statement of operations and the segments of the Q1 2026 print; the $0.47 quarterly dividend"),
    "GE159": ("0000040545-26-000047", "eightk", "EX-99", f"Q2 2026 {R}", "the Q2 2026 print and the raised 2026 range on its own basis"),
    "GE160": ("0000040545-26-000049", "tenq", "10-Q", *Q10("Q2 2026")),
    "GE161": ("0000950142-26-002501", "eightk", "8-K", "agreement to acquire Consolidated Precision Products (8-K, item 8.01)", "the purchase announced on September 8, 2026"),
    "GE162": ("0000040545-26-000063", "eightk", "EX-99", f"Q3 2026 {R}", "the Q3 2026 print and the raised 2026 range on its own basis"),
    "GE163": ("0000040545-26-000064", "tenq", "10-Q", *Q10("Q3 2026")),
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

# ── the 10-Ks and the 8-Ks that print past years again ──
TENK = {"GE118": 2021, "GE128": 2022, "GE132": 2022, "GE138": 2023, "GE149": 2024, "GE156": 2025}      # GE132: the FY2022 report recast
S21 = ["Aviation", "Healthcare", "Renewable Energy", "Power"]
S22 = ["Aerospace", "Renewable Energy", "Power", "HealthCare"]
S23 = ["Aerospace", "Renewable Energy", "Power"]
S24 = ["Commercial Engines & Services", "Defense & Propulsion Technologies"]
SEGS = {"GE118": S21, "GE128": S22, "GE132": S23, "GE138": S23, "GE149": S24, "GE156": S24}
PTI = r"(?:Earnings|(?:Net )?[Ii]ncome) \(loss\) from continuing operations before income taxes"
TAX = r"Benefit \(provision\) for income taxes(?: \(Note \d+\))?"
EQ, SV, INS = r"Sales of equipment", r"Sales of services", r"Insurance revenues?(?: \(Note \d+\))?"
REV = r"Total revenues?(?: \(Note \d+\))?"
SP = r"Total segment profit(?: \(loss\))?(?:\([a-z]\))?"
EPS = r"Diluted earnings \(loss\) per share"
TAXP, CFOA, GROUPS = {}, {}, {}


def growth_lines(pairs):
    return [[x, round(a / 1000, 3), pct(b, a)] for x, (a, b) in pairs.items()]


for sid, y in TENK.items():
    a = next(i for i in range(len(load(sid) and ROWS[sid])) if re.match(EQ + r" \|", ROWS[sid][i]) and f"| {y} | {y - 1} | {y - 2}" in " ".join(ROWS[sid][i - 3:i]))
    i, rev = find(sid, REV, 3, a, a + 5)
    j, pti = find(sid, PTI, 3, i, i + 20)
    k, tax = find(sid, TAX, 3, j, j + 3)
    n, eps = find(sid, EPS, 3, k, k + 30)
    assert "continuing" in ROWS[sid][n - 1], (sid, ROWS[sid][n - 1])
    ST[sid] = {y - q: {"rev": rev[q], "pti": pti[q]} for q in range(3)}
    FIVE[sid] = {y - q: {"rev": rev[q], "eps": eps[q]} for q in range(3)}
    TAXP[sid] = (tax[0], pti[0])
    v = find(sid, "Total average equivalent shares", 6)[1]
    SHARES[sid] = {y - q: v[2 * q] for q in range(3)}
    sp = find(sid, SP, 3)[1]
    SG[sid] = {y - q: {"sp": sp[q], "rev": rev[q]} for q in range(3)}
    b = at(sid, r"^SUMMARY OF REPORTABLE SEGMENTS") if y < 2024 else 0
    if y < 2024:
        g = {x: find(sid, re.escape(x), 3, b, b + 12)[1][:2] for x in SEGS[sid]}
        t = find(sid, "Total segment revenues", 3, b, b + 12)[1]
    else:                                       # two tables of their own, then the note that adds them
        c, one = find(sid, "Total segment revenue", 3)
        two = find(sid, "Total segment revenue", 3, c + 1)[1]
        g, t = dict(zip(S24, (one[:2], two[:2]))), find(sid, "Total segment revenue", 9)[1][2::3]
    assert all(abs(sum(x[c] for x in g.values()) - t[c]) <= 1 for c in (0, 1)), (sid, g, t)
    GROUPS[sid] = growth_lines(g)
    CFOA[sid] = round(find(sid, r"Cash from \(used for\) operating activities – continuing operations", 3)[1][0] / 1000, 1)
need("GE118", "Item 6.")
# 2022 without GE HealthCare, furnished in billions on 2023-02-15: one year; its segments are the 10-K's other three
b = at("GE129", r"^For the year ended December 31, 2022\(In billions; per-share amounts in dollars\)")
last = lambda sid, label, a, b_: cells(ROWS[sid][find(sid, label, 1, a, b_)[0]])[-1]
FIVE["GE129"] = {2022: {"rev": round(last("GE129", "Total revenues", b, b + 6) * 1000, 1), "eps": last("GE129", EPS, b, b + 34)}}
ST["GE129"] = {2022: {"rev": FIVE["GE129"][2022]["rev"], "pti": round(last("GE129", PTI, b, b + 22) * 1000, 1)}}
SHARES["GE129"] = {2022: last("GE129", r"Diluted(?= \|)", b, b + 34)}
TAXP["GE129"] = (last("GE129", TAX, b, b + 22) * 1000, ST["GE129"][2022]["pti"])
b28 = at("GE128", r"^SUMMARY OF REPORTABLE SEGMENTS")
c28 = find("GE128", "Total segment revenues", 3, b28)[0]
hc = find("GE128", "HealthCare", 3, c28)[1][0]
SG["GE129"] = {2022: {"sp": SG["GE128"][2022]["sp"] - hc, "rev": FIVE["GE129"][2022]["rev"]}}
GROUPS["GE129"] = [g for g in GROUPS["GE128"] if g[0] != "HealthCare"]
CFOA["GE129"] = round(last("GE129", r"Cash from \(used for\) operating activities – continuing operations", 0, None), 1)
assert (FIVE["GE129"][2022], SHARES["GE129"][2022]) == ({"rev": 58100.0, "eps": -1.11}, 1096), (FIVE["GE129"], SHARES["GE129"])
assert SG["GE129"][2022]["sp"] == SG["GE132"][2022]["sp"] and [g[:2] for g in GROUPS["GE129"]] == [g[:2] for g in GROUPS["GE132"]], "the recast of April 2023 agrees"
# 2023 without GE Vernova, furnished in billions on 2024-04-11: one year on two new segments
b = at("GE141", r"^For the year ended December 31, 2023\(In billions; per-share amounts in dollars\)")
FIVE["GE141"] = {2023: {"rev": round(last("GE141", "Total revenues", b, b + 6) * 1000, 1), "eps": last("GE141", EPS, b, b + 34)}}
ST["GE141"] = {2023: {"rev": FIVE["GE141"][2023]["rev"], "pti": round(last("GE141", PTI, b, b + 22) * 1000, 1)}}
SHARES["GE141"] = {2023: last("GE141", r"Diluted(?= \|)", b, b + 34)}
TAXP["GE141"] = (last("GE141", TAX, b, b + 22) * 1000, ST["GE141"][2023]["pti"])
s = at("GE141", r"^SUPPLEMENTAL SEGMENT INFORMATION", b)
g = [(x, find("GE141", x, 1, s, s + 4)[1][0]) for x in ("Commercial Engines and Services", "Defense and Propulsion Technologies")]
assert abs(sum(v for _, v in g) - find("GE141", "Total segment revenues", 1, s, s + 5)[1][0]) < 0.11
GROUPS["GE141"] = [[x.replace(" and ", " & "), v, None] for x, v in g]
SG["GE141"] = {2023: {"sp": round(find("GE141", SP, 1, s, s + 8)[1][0] * 1000, 1), "rev": FIVE["GE141"][2023]["rev"]}}
CFOA["GE141"] = round(last("GE141", r"Cash from \(used for\) operating activities – continuing operations", 0, None), 1)
assert FIVE["GE141"][2023] == {"rev": 35300.0, "eps": 8.33} and SHARES["GE141"][2023] == 1099
E_ORDER[:0] = ["GE156", "GE149", "GE141", "GE138", "GE132", "GE129", "GE128", "GE118"]
S_ORDER[:0] = ["GE156", "GE149", "GE141", "GE138", "GE132", "GE129", "GE128", "GE118"]
f8 = lambda sid: 0.125 if pub(sid) < "2021-08-02" else 1       # a figure printed before the reverse split

# ── the excluded years, each tested on the filings of its own date ──
for sid, t in (
        ("GE116", "Continuing EPS | (3.24) | 2.05 | U | (3.25) | 5.46 | U"), ("GE116", "Adjusted EPS-b) | 0.82 | 0.49 | 67% | 1.71 | (0.07) | F"),
        ("GE116", "•Continuing EPS (GAAP) $(3.25), unfavorable; adjusted EPS* $2.12, +$2.07"),
        ("GE116", "(b- Excludes Insurance, non-operating benefit costs, gains (losses), restructuring & other charges, and debt extinguishment costs"),
        ("GE116", "Debt extinguishment costs | 5,108 | 95 | 6,524 | 301"), ("GE116", "Non-operating benefit costs | 408 | 610 | 1,782 | 2,430"),
        ("GE116", "Gains (losses) on purchases and sales of business interests (pre-tax) | 115 | 21 | (44) | 12,452"),
        ("GE118", "Less: non-operating benefit costs | (1,408) | (1.28) | (1,920) | (1.75) | (2,243) | (2.06)"), ("GE118", "Less: Insurance earnings | 444 | 0.40 | 143 | 0.13 | (663) | (0.61)"),
        ("GE118", "Less: debt extinguishment costs | (6,094) | (5.55) | (244) | (0.22) | (201) | (0.18)"),
        ("GE118", "Less: gains (losses) on purchases and sales of business interests | (37) | (0.03) | 11,195 | 10.22 | (162) | (0.15)"),
        ("GE118", "Adjusted earnings (loss) (Non-GAAP) | 1,876 | 1.71 | (81) | (0.07) | 4,204 | 3.86"),
        ("GE127", "Less: Restructuring & other (net of tax) | (0.47) | 0.01 | (0.65) | (0.31)"), ("GE127", "Less: Debt extinguishment costs (net of tax) | (0.36) | (4.53) | (0.36) | (5.55)"),
        ("GE127", "Less: Separation costs (net of tax) | (0.37) | — | (0.81) | —"), ("GE127", "Less: Steam asset sale impairment (net of tax) | — | — | (0.67) | —"),
        ("GE127", "Less: Russia and Ukraine charges (net of tax) | — | — | (0.23) | —"), ("GE127", "Less: Non-operating benefit (cost) income (net of tax) | 0.10 | (0.29) | 0.38 | (1.28)"),
        ("GE127", "Adjusted earnings (loss) per share (Non-GAAP) | 1.24 | 0.82 | 51% | 2.62 | 1.71 | 53%"),
        ("GE137", "Less: Gains (losses) on retained and sold ownership interests and other equity securities (net of tax) | 621 | 0.56 | 1,933 | 1.76 | 5,774 | 5.26 | 58 | 0.05"),
        ("GE137", "Less: Non-operating benefit (cost) income (net of tax) | 317 | 0.29 | 85 | 0.08 | 1,252 | 1.14 | 323 | 0.30"),
        ("GE137", "Adjusted earnings (loss) (Non-GAAP) | 1,138 | 1.03 | 725 | 0.66 | 3,085 | 2.81 | 839 | 0.77"),
        ("GE148", "Less: Gains (losses) on retained and sold ownership interests and other equity securities (net of tax) | (68) | (0.06) | 621 | 0.56 | 529 | 0.48 | 5,776 | 5.26"),
        ("GE148", "Less: Gains (losses) on purchases and sales of business interests (net of tax) | 25 | 0.02 | 3 | — | 396 | 0.36 | (108) | (0.10)"),
        ("GE148", "Less: Restructuring & other (net of tax) | — | — | (92) | (0.08) | (415) | (0.38) | (194) | (0.18)"),
        ("GE148", "Adjusted earnings (loss) (Non-GAAP) | 1,433 | 1.32 | 718 | 0.65 | 5,035 | 4.60 | 3,241 | 2.95"),
        ("GE149", "Less: Restructuring & other (net of tax) | (415) | (0.38) | (194) | (0.18) | (406) | (0.37)"), ("GE149", "Less: Separation costs (net of tax) | (143) | (0.13) | (579) | (0.53) | (621) | (0.56)"),
        ("GE149", "Less: Russia & Ukraine charges (net of tax) | — | — | — | — | (59) | (0.05)"), ("GE149", "Less: debt extinguishment costs (net of tax) | — | — | — | — | (397) | (0.36)"),
        ("GE149", "Adjusted earnings (loss) (Non-GAAP) | 5,035 | 4.60 | 3,241 | 2.95 | 2,112 | 1.92"),
        ("GE155", "Less: Gains (losses) on retained and sold ownership interests and other equity securities (net of tax) | 232 | 0.22 | (68) | (0.06) | 251 | 0.23 | 529 | 0.48"),
        ("GE155", "Less: Separation costs (net of tax) | 41 | 0.04 | (46) | (0.04) | (79) | (0.07) | (143) | (0.13)")):
    need(sid, t)
half = lambda x, items: x < 0.5 * (x + items)                  # reported EPS under half of the year without its listed charges (method r2)
mirror = lambda x, gains: gains > x - gains                    # listed gains larger than the rest of the year (method r2, AVGO FY2018)
C22, C22B = round(0.65 + 0.36 + 0.81 + 0.67 + 0.23, 2), round(0.37 + 0.56 + 0.05 + 0.36, 2)
assert half(0.53, C22) and half(0.97, C22B) and half(0.97, C22B - 0.09 - 0.07) and half(0.53, C22 - 0.11 - 0.05 - 0.05) and (C22, C22B) == (2.72, 1.34)
assert mirror(7.98, 5.26) and mirror(8.33, 5.26) and not mirror(6.09, 0.48 + 0.36) and not mirror(8.05, 0.23 + 0.01)
assert not half(6.09, 0.38 + 0.23 + 0.13) and not half(8.05, 0.07)
AD = "GE's Adjusted EPS of {a} also leaves out {w}, which recur, so no figure without the one-offs alone is published"
PRE = " (a share before the 1-for-8 reverse split of 2021)"
OLD = {y: t + PRE for y, t in K["EXC"]["GE101"].items() if y < 2019}
BI = "non-operating benefit costs ({p} a share) and the earnings of the run-off insurance business ({i})"
E19 = "$(0.98) as restated without GECAS is a loss; " + AD.format(a="$3.86", w="non-operating benefit costs ($2.06 a share) and a loss of the run-off insurance business ($0.61)")
E20 = "$5.46 as restated without GECAS holds $10.22 a share of net gains on businesses sold, above all BioPharma, and without its one-offs the year is a loss; GE's own Adjusted EPS is a loss too, $(0.07)"
E20B = "$(6.16) as restated without GE HealthCare is a loss"
E20A = "$5.46 as restated without GECAS holds $12,452M of pre-tax gains on businesses sold, above all BioPharma, and without its one-offs the year is a loss; GE's own Adjusted EPS is a loss too, $(0.07)"
E21A = "$(3.25) as reported, with $6,524M of pre-tax debt extinguishment costs, is a loss; GE's Adjusted EPS ($1.71, or $2.12 on the format before) also leaves out non-operating benefit costs ($1,782M before tax) and, in the first, the " \
       "run-off insurance business, which recur, so no figure without the one-offs alone is published"
E21 = "$(3.25) as reported, with $5.55 a share of debt extinguishment costs, is a loss; " + AD.format(a="$1.71", w=BI.format(p="$1.28", i="$0.40"))
E21B = "$(4.62) as restated without GE HealthCare is a loss"
E22 = "$0.53 as reported is under half of what the year earned without the $2.72 a share of charges GE lists (restructuring $0.65, debt extinguishment $0.36, separation $0.81, the Steam Power impairment $0.67, Russia and Ukraine $0.23); " \
      + AD.format(a="$2.62", w="non-operating benefit income ($0.38 a share) and the earnings of the run-off insurance business ($0.04)")
E22B = "$(1.11) as restated without GE HealthCare is a loss; " + AD.format(a="$0.77", w="non-operating benefit income ($0.30 a share) and the earnings of the run-off insurance business ($0.04)")
E22C = "$(1.00) as restated without GE HealthCare and under the new insurance accounting is a loss; GE's Adjusted EPS of $0.77 (Q4 2022 release) also leaves out non-operating benefit income and the earnings of the run-off insurance business, " \
       "which recur, so no figure without the one-offs alone is published"
E22D = "$0.97 as restated without GE Vernova is under half of what the year earned without the $1.34 a share of charges GE lists (restructuring $0.37, separation $0.56, Russia and Ukraine $0.05, debt extinguishment $0.36); " \
       + AD.format(a="$1.92", w="non-operating benefit income ($0.04 a share) and the earnings of the run-off insurance business ($0.14)")
E23 = "$7.98 as reported holds $5.26 a share of gains on ownership interests kept and sold (GE HealthCare, AerCap), more than the rest of the year earned; " \
      + AD.format(a="$2.81", w="non-operating benefit income ($1.14 a share) and the earnings of the run-off insurance business ($0.24)")
E23B = "$8.33 as restated without GE Vernova holds $5.26 a share of gains on ownership interests kept and sold (GE HealthCare, AerCap), more than the rest of the year earned"
E23C = E23B + "; " + AD.format(a="$2.95", w="non-operating benefit income ($0.70 a share) and the earnings of the run-off insurance business ($0.24)")
E23F = "$8.33 as restated without GE Vernova holds $5.26 a share of gains on ownership interests kept and sold (GE HealthCare, AerCap; Q4 2023 release), more than the rest of the year earned, and no figure without the gains alone is published"
need("GE129", "Diluted earnings (loss) per share | 0.53 | (1.11)")
need("GE127", "Less: Non-operating benefit (cost) income (net of tax) | 323 | 0.30"), need("GE127", "Adjusted earnings (loss) per share excluding GE HealthCare (Non-GAAP) | 839 | 0.77")
need("GE149", "Less: Insurance earnings (loss) (net of tax) (Note 12) | 806 | 0.74 | 260 | 0.24 | 159 | 0.14"), need("GE149", "Less: Non-operating benefit (cost) income (net of tax) | 665 | 0.61 | 772 | 0.70 | 47 | 0.04")
EXC = {"GE118": {**OLD, 2019: E19, 2020: E20, 2021: E21}, "GE128": {**OLD, 2019: E19, 2020: E20, 2021: E21, 2022: E22}, "GE129": {**OLD, 2019: E19, 2020: E20, 2021: E21, 2022: E22B},
       "GE132": {**OLD, 2019: E19, 2020: E20B, 2021: E21B, 2022: E22C}, "GE138": {**OLD, 2019: E19, 2020: E20B, 2021: E21B, 2022: E22C, 2023: E23},
       "GE141": {**OLD, 2019: E19, 2020: E20B, 2021: E21B, 2022: E22C, 2023: E23F}, "GE149": {**OLD, 2019: E19, 2020: E20B, 2021: E21B, 2022: E22D, 2023: E23C},
       "GE156": {**OLD, 2019: E19, 2020: E20B, 2021: E21B, 2022: E22D, 2023: E23C}}
PRINTED = {("GE118", 2019): -0.98, ("GE118", 2020): 5.46, ("GE118", 2021): -3.25, ("GE128", 2022): 0.53, ("GE132", 2020): -6.16, ("GE132", 2021): -4.62, ("GE132", 2022): -1.00,
           ("GE138", 2022): -1.00, ("GE138", 2023): 7.98, ("GE149", 2022): 0.97, ("GE149", 2023): 8.33, ("GE149", 2024): 6.09, ("GE156", 2023): 8.33, ("GE156", 2024): 6.09, ("GE156", 2025): 8.05}
assert all(FIVE[s_][y]["eps"] == v for (s_, y), v in PRINTED.items())


def history(first, lastfy):
    """Ten years, each from the latest filing public that day; figures printed before the reverse split are converted (EPS times 8, shares over 8)."""
    eps, rev, sh, de, ds, src, exc = {}, {}, {}, {}, {}, [first], {}
    day = pub(first)
    for y in range(lastfy - 9, lastfy + 1):
        k = next(s for s in E_ORDER if pub(s) <= day and y in FIVE[s])
        n = next(s for s in S_ORDER if pub(s) <= day and y in SHARES[s])
        d, y_ = FIVE[k][y], str(y)
        rev[y_], sh[y_], ds[y_] = r4(d["rev"] / 1000), round(SHARES[n][y] * f8(n), 1), {"printed_m": SHARES[n][y], "source": n, "times": f8(n)}
        if y in EXC[first]:
            exc[y_] = EXC[first][y]
        else:
            assert d["eps"] > 0, (first, y)
            eps[y_], de[y_] = r4(d["eps"] / f8(k)), {"printed": d["eps"], "source": k, "divided_by": f8(k)}
        src += [k, n]
    print("  ", first, "usable", eps, "revenue changes", [(y, round((rev[y] / rev[str(int(y) - 1)] - 1) * 100, 1)) for y in sorted(rev)[1:]])
    return eps, rev, sh, de, ds, sorted(dict.fromkeys(src), key=lambda s: (s != first, -int(s[2:]))), exc


# ── prints ──
PRINTS = [("Q4 2021", "GE116", None), ("Q1 2022", "GE119", "GE120"), ("Q2 2022", "GE121", "GE122"), ("Q3 2022", "GE123", "GE124"), ("Q4 2022", "GE127", None), ("Q1 2023", "GE130", "GE131"),
          ("Q2 2023", "GE133", "GE134"), ("Q3 2023", "GE135", "GE136"), ("Q4 2023", "GE137", None), ("Q1 2024", "GE142", "GE143"), ("Q2 2024", "GE144", "GE145"), ("Q3 2024", "GE146", "GE147"),
          ("Q4 2024", "GE148", None), ("Q1 2025", "GE150", "GE151"), ("Q2 2025", "GE152", None), ("Q3 2025", "GE153", "GE154"), ("Q4 2025", "GE155", None), ("Q1 2026", "GE157", "GE158"),
          ("Q2 2026", "GE159", "GE160"), ("Q3 2026", "GE162", "GE163")]
XY = {2021: E21A, 2022: E22, 2023: E23}                        # as the Q4 release alone gives it
XKEY = {2021: "GE118", 2022: "GE128", 2023: "GE138", 2024: "GE149", 2025: "GE156"}
prints = []
for qn, sid, ds in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    det, rows = ds or sid, {}
    load(sid), load(det)
    assert pub(det) == pub(sid) and "before the open" in SOURCES[det]["filed"], sid

    def g(label, n, a, key, b=None, s=det):
        i, v = find(s, label, n, a, b)
        rows[key] = norm(ROWS[s][i])
        return i, v

    n = 4 if not ds else 2                     # a release: the quarter and the year, each beside the year before
    a = next(i for i, l in enumerate(ROWS[det]) if re.match(r"Sales of equipment(?: and services)? \|", l) and re.search(rf"\| {fy} \| {fy - 1}|^{fy} \| {fy - 1}", " ".join(ROWS[det][i - 3:i])) and
             any(re.match(PTI, x) for x in ROWS[det][i:i + 28]))
    both = ROWS[det][a].startswith("Sales of equipment and services")
    if both:
        ind = g(r"Sales of equipment and services", n, a, "sales of equipment and services", a + 1)[1]
    else:
        x, y = g(EQ, n, a, "sales of equipment", a + 1)[1], g(SV, n, a, "sales of services", a + 2)[1]
        ind = [u + w for u, w in zip(x, y)]
    fin = g(INS, n, a, "insurance revenues", a + 3)[1]
    i, rev = g(REV, n, a, "total revenues", a + 5)
    assert all(abs(ind[z] + fin[z] - rev[z]) <= 1 for z in range(n)), (sid, ind, fin, rev)
    j, pti = g(PTI, n, i, "earnings before income taxes", i + 24)
    _, tax = g(TAX, n, j, "income taxes", j + 3)
    k, eps = g(EPS, n, j, "diluted eps from continuing operations", j + 32)
    assert "continuing" in ROWS[det][k - 1], (sid, ROWS[det][k - 1])
    need(sid, next(l for l in ROWS[sid] if re.match(r"Continuing EPS \|", l) and cells(l)[:2] == eps[:2]))      # the release's own table
    if ds:
        s = at(det, r"^NOTE \d+\. EARNINGS PER SHARE")
        assert "Diluted | Basic" in " ".join(ROWS[det][s:s + 5]) and f"| {fy} | {fy - 1}" in ROWS[det][s + 1], ROWS[det][s:s + 5]
        sh = g("Total average equivalent shares", 4, s, "diluted shares", s + 16)[1][::2]
    elif fy <= 2023:
        sh = g("Diluted", 4, at(sid, r"^Total average equivalent shares"), "diluted shares")[1]
    else:                                        # derived: the release prints earnings and EPS, no share count
        v = find(sid, r"(?:Earnings|Net income) \(loss\) from continuing operations \(GAAP\)", 8)[1]
        rows["diluted shares"] = norm(ROWS[sid][find(sid, r"(?:Earnings|Net income) \(loss\) from continuing operations \(GAAP\)", 8)[0]])
        sh = [float(round(v[z] / v[z + 1])) for z in (0, 2, 4, 6)]
    if fy < 2024 or qn == "Q1 2024" or ds:
        sm = at(det, r"^SUMMARY OF REPORTABLE SEGMENTS") if fy < 2025 else 0
        _, sp = g(SP, 4 if q == 4 else 2, sm, "total segment profit")
    else:                                        # the two segments' own tables
        i1, one = g(r"Operating profit/\(loss\)", 4, 0, "Commercial Engines & Services operating profit")
        _, two = g(r"Operating profit/\(loss\)", 4, i1 + 1, "Defense & Propulsion Technologies operating profit")
        sp = [u + w for u, w in zip(one, two)]
    cash = round(g(r"Cash, cash equivalents and restricted cash(?:\([a-z]\))*", 2, at(det, r"^(?:GENERAL ELECTRIC COMPANY )?STATEMENT OF FINANCIAL POSITION"), "cash")[1][0] / 1000, 1)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "ind_m": ind[0], "ind_prior_m": ind[1], "fin_m": fin[0], "fin_prior_m": fin[1], "sp_m": sp[0], "sp_prior_m": sp[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0]}
    lines_ = [re.sub(r"^•", "", l).strip().rstrip(";") for l in ROWS[sid]]
    word_rev = next(l for l in lines_ if re.match(r"(?:Total revenues? \(GAAP\)|GE Aerospace delivered second quarter total revenue)", l))
    if qn == "Q2 2025":
        word_rev = re.search(r"total revenue \(GAAP\) of \$11\.0B, \+21%", word_rev)[0]
        assert not any(re.match(r"Total orders", l) for l in lines_)
        orders = "more than 20% growth in orders, revenue, operating profit, and EPS"
    else:
        orders = next(l for l in lines_ if re.match(r"Total orders", l))
    need(sid, word_rev), need(sid, orders)
    pw = re.search(r"([+(]?)(\d+)\)?%|flat", word_rev)
    pg = 0 if pw[0] == "flat" else -int(pw[2]) if pw[1] == "(" else int(pw[2])
    assert abs(pct(rev[1], rev[0]) - pg) <= 0.55, (sid, word_rev, rev)
    segm, ptm = mg(sp[0], rev[0]), mg(pti[0], rev[0])
    d = dt.date.fromisoformat(pub(sid))
    der = ", derived from the earnings and the EPS the release prints" if not ds and fy >= 2024 else ""
    SE = "sales of equipment and services"
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]) + 0.0, "ind_pct": pct(ind[1], ind[0]), "fin_pct": pct(fin[1], fin[0]),
         "segm": segm, "segm_bp": round((segm - mg(sp[1], rev[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0] + 0.0, "eps_q_prior": eps[1] + 0.0, "diluted_shares_m": sh[0],
         "sales_note": f"revenues {m_(rev[0])} vs {m_(rev[1])} a year earlier ('{word_rev}')",
         "seg_note": f"industrial sales ({SE}) {m_(ind[0])} vs {m_(ind[1])}, insurance revenues (the run-off business) {m_(fin[0])} vs {m_(fin[1])}",
         "margin_note": f"total segment profit {m_(sp[0])} vs {m_(sp[1])}, earnings from continuing operations before income taxes {m_(pti[0])} vs {m_(pti[1])}",
         "eps_note": f"diluted, continuing operations, {e_(eps[0] + 0.0)} vs {e_(eps[1] + 0.0)}" + (f" ({sh[0]:,.0f}M diluted shares{der})" if der else ""),
         "orders_note": f"'{orders}'", "cash_note": f"cash and restricted cash ${cash:g}B at {QEND[q]}, {fy}", "next_print": when(qn), "source_title": SRC[sid][3], "fin_name": "Insurance"}
    if ds:
        P["detail_source"] = ds
    ago = by[f"Q{q} {fy - 1}"]
    moved = {k_: round(raw[k_[:-2] + "_prior_m"] / ago["raw"][k_] - 1, 4) for k_ in ("rev_m", "ind_m", "fin_m")}
    print(qn, "year-ago quarter against its own release:", moved, "segment profit", raw["sp_prior_m"], ago["raw"]["sp_m"], "EPS", raw["eps_q_prior"], ago["raw"]["eps_q"])
    lo = -0.27 if fy == 2023 else -0.55 if (fy, q) in ((2024, 2), (2024, 3), (2024, 4), (2025, 1)) else -0.055 if (fy, q) == (2021, 4) else -0.013
    if fy <= 2022 and (fy, q) != (2022, 4):
        moved.pop("fin_m")                       # the year-ago quarter's own release still printed GE Capital's column
        moved.pop("ind_m")
    assert all(lo <= x < 0.013 for x in moved.values()), (qn, moved)
    if q == 4:
        k, tx, yp = f"FY{fy % 100:02d}", -tax[2], pti[2]
        xk = XKEY[fy]
        if fy <= 2023:
            names = {2021: S21, 2022: ["Aerospace", "HealthCare", "Renewable Energy", "Power"], 2023: S23}[fy]
            gr = {x: find(sid, re.escape(x), 4, sm, sm + 12)[1][2:4] for x in names}
            t = find(sid, r"Total segment revenues(?:\(a\))?", 4, sm, sm + 12)[1][2:4]
            assert all(abs(sum(x[c] for x in gr.values()) - t[c]) <= 1 for c in (0, 1)), (sid, gr, t)
        else:
            i1, one = find(sid, "Revenue", 4)
            gr = dict(zip(S24, (one[2:4], find(sid, "Revenue", 4, i1 + 1)[1][2:4])))
        used = fy >= 2024
        P["fy_actual"] = {"fy": fy, "fy_label": k, "eps_normalized": eps[2] if used else None, "revenue_usd_b": r4(rev[2] / 1000), "diluted_shares_m": sh[2],
                          "op_margin": mg(sp[2], rev[2]), "op_margin_note": f"{k} total segment profit {m_(sp[2])} / revenues ${rev[2]:,.0f}M ({qn} release)",
                          "pretax_margin": mg(yp, rev[2]), "pretax_margin_note": f"{k} earnings from continuing operations before income taxes {m_(yp)} / revenues ${rev[2]:,.0f}M ({qn} release)",
                          "tax_rate": r4(tx / yp), "tax_note": f"{k} {'provision for' if tx > 0 else 'benefit from'} income taxes ${abs(tx):,.0f}M / earnings before income taxes {m_(yp)}",
                          "sales_growth": pct(rev[3], rev[2]), "groups": growth_lines(gr), "groups_basis": f"{k} segment revenues ({qn} release)"}
        if used:
            P["fy_actual"]["normalization_note"] = f"{k} {e_(eps[2])} as reported ({qn} release)"
        else:
            P["fy_actual"].update(normalization_note=f"{fy} is excluded: {XY[fy]}", excluded_note=XY[fy], excluded_source=sid)
        assert eps[2] == FIVE[xk][fy]["eps"], (qn, eps)
        kid = next(s_ for s_ in E_ORDER if pub(s_) < pub(sid) and fy - 1 in FIVE[s_])
        was = FIVE[kid][fy - 1]
        if (was["eps"], was["rev"]) != (eps[3], rev[3]):
            assert fy in (2021, 2024) and eps[3] in (5.46, 8.33), (qn, was, eps, rev)
            why, w2 = (E20A, "2020 as that release restates it without GECAS") if fy == 2021 else (E23C, "2023's revenues as that release prints them")
            P["fy_actual"]["restates"] = {str(fy - 1): {"eps_normalized": None, "revenue_usd_b": r4(rev[3] / 1000), "diluted_shares_m": sh[3], "excluded_note": why}}
            P["fy_actual"]["normalization_note"] += "; " + w2
            print("  restates", fy - 1, was, "->", eps[3], rev[3])
    by[qn] = P
    prints.append(P)

# ── guides: words, and ranges on a basis of their own ──
W = "words: no figure for the company"
N = "a range on a basis of its own, not reported EPS"
CANT = "We cannot provide a reconciliation of the differences between the non-GAAP expectations and corresponding GAAP measure for Adjusted EPS* in {y} without unreasonable effort"
B4 = "before Insurance, non-operating benefit costs or income, gains, separation costs and restructuring"
O = lambda rng: f"{rng} for 'Adjusted EPS', {B4}; the company gives no equivalent GAAP range"
Y4 = "the reported margin of the whole company"
OP = "operating profit before Insurance and one-offs '{x}'"
GUIDES = [
    dict(fy=2022, sid="GE116", doc="Q4 2021 release", quote="•Adjusted earnings per share* of $2.80 to $3.50", note=N, other=O("$2.80-3.50").replace("separation costs and ", ""), margin="adjusted organic profit margin 'to expand by 150+ basis points'",
         mq="•Adjusted organic profit margin* to expand by 150+ basis points", more=["•Organic revenues* to grow in the high-single-digit range"]),
    dict(fy=2022, sid="GE117", doc="8-K of February 10, 2022", note="a charge for the first quarter, no range for the year",
         quote="A non-cash, pretax impairment charge will be taken related to the remaining business intangible and fixed assets of approximately $0.7 to $0.8 billion."),
    dict(fy=2022, sid="GE119", doc="Q1 2022 release", note="words on the range of January 2022", quote="we're currently trending toward the low end of the range"),
    dict(fy=2022, sid="GE121", doc="Q2 2022 release", note="words on the range of January 2022", quote="GE continues to trend toward the low end of its 2022 outlook on all metrics except free cash flow*."),
    dict(fy=2022, sid="GE123", doc="Q3 2022 release", note=N, quote="The company now expects 125 to 150 basis points of adjusted organic profit margin* expansion and an adjusted earnings per share* range of $2.40 to $2.80", other=O("$2.40-2.80"),
         more=[CANT.format(y=2022)], margin="adjusted organic profit margin up '125 to 150 basis points'", mq="The company now expects 125 to 150 basis points of adjusted organic profit margin* expansion"),
    dict(fy=2022, sid="GE125", doc="8-K of November 30, 2022", note=W, quote="Holders of GE common stock will be entitled to receive one share of GE HealthCare common stock for every three shares of GE common stock held on December 16, 2022"),
    dict(fy=2023, sid="GE127", doc="Q4 2022 release", note=N, quote="Continuing EPS | $(1.11) | Adjusted EPS* | $0.77 | $1.60 - $2.00", other=O("$1.60-2.00"), more=[CANT.format(y=2023)]),
    dict(fy=2023, sid="GE130", doc="Q1 2023 release", note=N, quote="The company now expects adjusted EPS* of $1.70 to $2.00", other=O("$1.70-2.00"), more=[CANT.format(y=2023)]),
    dict(fy=2023, sid="GE133", doc="Q2 2023 release", note=N, quote="•Adjusted EPS* of $2.10 to $2.30, up from $1.70 to $2.00", other=O("$2.10-2.30"), more=[CANT.format(y=2023)]),
    dict(fy=2023, sid="GE135", doc="Q3 2023 release", note=N, quote="Adjusted EPS* | $2.55 to $2.65 | $2.10 to $2.30 | $1.70 to $2.00 | $1.60 to $2.00", other=O("$2.55-2.65"), more=[CANT.format(y=2023)]),
    dict(fy=2024, sid="GE137", doc="Q4 2023 release", note="a figure for one quarter on a basis of its own, none for the year",
         quote="For the first quarter of 2024, GE expects to deliver high-single-digit revenue growth, adjusted EPS* of $0.60 to $0.65, and free cash flow* in line with net income growth."),
    dict(fy=2024, sid="GE139", doc="8-K of February 29, 2024", note=W, quote="Holders of GE common stock will be entitled to receive one share of GE Vernova Common Stock for every four shares of GE common stock held on March 19, 2024"),
    dict(fy=2024, sid="GE142", doc="Q1 2024 release", note=N, quote="Adjusted EPS* | $3.80 to $4.05 | N/A", other=O("$3.80-4.05"), margin=OP.format(x="$6.2B-$6.6B"), mq="Operating Profit* | $6.2B-$6.6B | $6.0B-$6.5B"),
    dict(fy=2024, sid="GE144", doc="Q2 2024 release", note=N, quote="Adjusted EPS* | $2.95 | $3.80 to $4.05 | $3.95-$4.20", other=O("$3.95-4.20"), more=[CANT.format(y=2024)]),
    dict(fy=2024, sid="GE146", doc="Q3 2024 release", note=N, quote="Adjusted EPS* | $2.95 | $3.95-$4.20 | $4.20-$4.35", other=O("$4.20-4.35"), more=[CANT.format(y=2024)]),
    dict(fy=2025, sid="GE148", doc="Q4 2024 release", note=N, quote="Adjusted EPS* | $4.60 | $5.10 - $5.45", other=O("$5.10-5.45"), margin=OP.format(x="$7.8 - $8.2B"), mq="$7.8 - $8.2B", more=[CANT.format(y=2025)]),
    dict(fy=2025, sid="GE150", doc="Q1 2025 release", note=N, quote="Adjusted EPS* | $4.60 | $5.10 - $5.45", other=O("$5.10-5.45"), more=[CANT.format(y=2025)]),
    dict(fy=2025, sid="GE152", doc="Q2 2025 release", note=N, quote="Adjusted EPS* | $5.10 - $5.45 | $5.60 - $5.80 | Not given | ~$8.40", other=O("$5.60-5.80"), more=[CANT.format(y="2025 and 2028")], margin=OP.format(x="$8.2 - $8.5 billion"),
         mq="Operating profit* | $7.8 - $8.2 billion | $8.2 - $8.5 billion | ~$10 billion | ~$11.5 billion"),
    dict(fy=2025, sid="GE153", doc="Q3 2025 release", note=N, quote="Adjusted EPS* | $4.60 | $5.60 - $5.80 | $6.00 - $6.20", other=O("$6.00-6.20"), more=[CANT.format(y=2025)]),
    dict(fy=2026, sid="GE155", doc="Q4 2025 release", note=N, quote="Adjusted EPS* | $6.37 | $7.10 - $7.40", other=O("$7.10-7.40"), more=[CANT.format(y=2026)], margin=OP.format(x="$9.85B - $10.25B"), mq="$9.85B - $10.25B"),
    dict(fy=2026, sid="GE157", doc="Q1 2026 release", note=N, quote="Adjusted EPS* | $6.37 | $7.10 - $7.40", other=O("$7.10-7.40"), more=[CANT.format(y=2026)]),
    dict(fy=2026, sid="GE159", doc="Q2 2026 release", note=N, quote="Adjusted EPS* | $6.37 | $7.10 - $7.40 | $7.65 - $7.85", other=O("$7.65-7.85"), more=[CANT.format(y=2026)]),
    dict(fy=2026, sid="GE161", doc="8-K of September 8, 2026", note="an agreement; the purchase closes later and changes no figure",
         quote="an agreement to acquire Consolidated Precision Products (“CPP”), a leading manufacturer of highly engineered castings, for a cash purchase price of $11.75 billion", more=["The transaction is expected to close in the second half of 2027"]),
    dict(fy=2026, sid="GE162", doc="Q3 2026 release", note=N, quote="Adjusted EPS* | $6.37 | $7.65 - $7.85 | $8.00 - $8.10", other=O("$8.00-8.10"), more=[CANT.format(y=2026)]),
]
guides = []
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []) + ([x["mq"]] if "mq" in x else []):
        need(x["sid"], t)
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"].lstrip("•").rstrip("."), "more_quotes": x.get("more", []), "eps_guide": None,
                   "eps_guide_note": None, "eps_bound": None, "rev_guide_usd_b": None, "note": x["note"]})
    for k, f in (("other", "eps_other"), ("margin", "margin_words")):
        if x.get(k):
            guides[-1][f] = x[k]
    if "margin" in x:
        guides[-1]["margin_scope"] = "a measure of its own"
# no other filing of the range holds an EPS range of any kind (exhibits of agreements left out)
known = {MORE[x["sid"]][0] for x in GUIDES}
stray = []
for f in sorted(glob.glob(os.path.join(DIR, "*", "*-2[2-6]-*", "*.rows.txt"))):
    acc, name = f.split(os.sep)[-2:]
    if acc in known or not re.match(r"(8-K|8-K_A|10-Q|10-K|EX-99)", name):
        continue
    t = norm(open(f, encoding="utf-8", errors="replace").read())
    stray += [(acc, name[:20], m[0][:120]) for m in re.finditer(r"(?i)(?:earnings per share|EPS)\*?[^.|]{0,60}(?:of|range|to be|between) \$\d+\.\d\d ?(?:[-–]|to) ?\$?\d", t)]
print("EPS ranges in the range's other filings:", stray)
assert not stray

# ── dividends: each rate from the first GE filing that states it in numbers ──
DIV = [{"published": pub("GE144"), "source": "GE144", "quarterly": 0.28, "note": f"$0.28 a quarter: '{need('GE144', 'initiating a quarterly dividend of $0.28 in April')}' (Q2 2024 release)"},
       {"published": pub("GE151"), "source": "GE151", "quarterly": 0.36, "note": f"$0.36 a quarter: '{need('GE151', 'Dividends declared per common share | 0.36 | —')}' (Q1 2025 10-Q)"},
       {"published": pub("GE158"), "source": "GE158", "quarterly": 0.47, "note": f"$0.47 a quarter: '{need('GE158', 'Dividends declared per common share | 0.47 | 0.36')}' (Q1 2026 10-Q)"}]
for f in glob.glob(os.path.join(DIR, "*", "*-2[2-6]-*", "*.rows.txt")):      # no earlier filing names the new rate
    acc, name = f.split(os.sep)[-2:]
    if re.match(r"(8-K|10-Q|10-K|EX-99)", name):
        t = open(f, encoding="utf-8", errors="replace").read()
        for d in DIV:
            if ACC[acc][0] < d["published"] and re.search(rf"dividend[^.|]{{0,80}}\${d['quarterly']:.2f}\b", t):
                raise SystemExit((acc, name, d["quarterly"], "an earlier filing states the rate"))

# ── vintages ──
L21 = "aircraft engines, medical imaging, wind turbines, gas and steam turbines, run-off insurance"
L22 = "aircraft engines, wind turbines, gas and steam turbines, 19.9% of a health-care equipment company, run-off insurance"
L23 = L22.replace("19.9%", "13.5%")
L24 = "commercial and military aircraft engines and their services, run-off insurance"
B21 = "a high-tech industrial company that operates worldwide through its four segments, Aviation, Healthcare, Renewable Energy, and Power."
B22 = "a high-tech industrial company that today operates worldwide through three segments: Aerospace, Renewable Energy, and Power."
B24 = "GE Aerospace is a global aerospace leader with the industry's largest and growing commercial propulsion fleet."
AIR21 = "The airline industry, for example, is highly cyclical"
CY23 = "Our Aerospace business constitutes a substantial portion of our financial results, and the majority of that business is directly tied to economic conditions in the commercial aviation sector, which is cyclical in nature."
CY24 = "A substantial portion of our business is directly tied to economic conditions in the commercial aviation sector, which has historically been cyclical in nature."
D8, YD = "Dividends declared per common share | 0.32 | 0.32 | 0.32", "Dividends declared per common share | "
K_IND, K_AERO = "a diversified industrial company", "an aerospace company"
TAIL_IND = "Long-term service agreements and\n  the equipment backlog carry the base; air traffic, energy projects and supply chains move it."
TAIL_AERO = "Services on a large installed\n  engine fleet carry the base; departures, shop visits and supply chains move it."
INFO = {   # the 10-K's header line, its sentence on the business, yearly dividend and its words, what the company is, its words on cycles
    "GE118": (L21, B21, 0.32, D8, K_IND, TAIL_IND, None), "GE128": (L22, B22, 0.32, D8, K_IND, TAIL_IND, None), "GE138": (L23, B22, 0.32, D8, K_IND, TAIL_IND, CY23),
    "GE149": (L24, B24, 1.12, YD + "1.12 | 0.32 | 0.32", K_AERO, TAIL_AERO, CY24), "GE156": (L24, B24, 1.44, YD + "1.44 | 1.12 | 0.32", K_AERO, TAIL_AERO, CY24)}
DOC = {"GE118": "FY2021 10-K", "GE128": "FY2022 10-K", "GE129": "8-K of February 15, 2023", "GE132": "8-K of April 25, 2023", "GE138": "FY2023 10-K", "GE141": "8-K of April 11, 2024", "GE149": "FY2024 10-K", "GE156": "FY2025 10-K"}
KQ = {**{s_: s_ for s_ in INFO}, "GE129": "GE128", "GE132": "GE128", "GE141": "GE138"}
AI23 = "our use of emerging and evolving technologies such as artificial intelligence and machine learning, which we expect to increase over time, presents business, reputational, legal and compliance risks"
AI25 = "our use of emerging and evolving technologies such as artificial intelligence and machine learning, which we expect to continue to increase over time, presents business"
AIUSE = "GE sells engines, turbines and their services, no software product or information service of its own as a main line"
WORDS = {}
for sid in INFO:
    load(sid)
    n = lambda w: len(re.findall(rf"(?i)\b{w}", TXT[sid]))
    k, energy = DOC[sid], sid in ("GE118", "GE128", "GE138")
    assert n(r"cloud\b") == n("e-commerce") == n("electronic commerce") == n("streaming") == n("electric vehicle") == n("electric car") == n("cryptocurrenc") == n("bitcoin") == n("digital currenc") == 0, sid
    assert n("generative") == n("GLP") == n("weight loss") == n("weight-loss") == n("obesity") == n("large language") == 0, sid
    assert (n("artificial intelligence") > 0) == (sid != "GE128") and (n("fossil fuel") > 0) == energy, sid
    if sid == "GE118":
        ai = f"the {k} names artificial intelligence twice, in GE's own health-care software; {AIUSE}"
    elif sid == "GE128":
        ai = f"the {k} does not use the words artificial intelligence; {AIUSE}"
    else:
        ai = f"the {k} names artificial intelligence as a tool GE uses and as a risk of cyberattacks ('{need(sid, AI25 if sid == 'GE156' else AI23)}'), not as a substitute; " + (AIUSE if energy else "GE sells engines and their services")
    WORDS[sid] = {"CLOUD": f"the {k} does not use the word cloud", "ECOMMERCE": f"the {k} does not use the word e-commerce",
                  "STREAMING": f"the {k} does not use the word streaming, and GE sold its last interest in NBCUniversal in 2013",
                  "ENERGY_TRANSITION": (f"GE sells gas, steam and wind turbines and owns no reserves or refinery; the {k} speaks of 'the energy transition' as a market for them" if energy else
                                        f"GE sells aircraft engines and owns no reserves or refinery; the {k} does not use the words energy transition"),
                  "EV": f"the {k} does not use the words electric vehicle", "CRYPTO": f"the {k} does not use the word cryptocurrency, and GE runs no payment network, deposit bank or exchange",
                  "GENAI": ai,
                  "GLP1": f"the {k} does not name GLP-1 or weight-loss drugs, and GE sells no food, drink or medical device" if sid != "GE118" else f"the {k} does not name GLP-1 or weight-loss drugs"}
    if energy:
        need(sid, "the energy transition")
    else:
        assert n("energy transition") == 0, sid
# the two furnished 8-Ks print one year alone: its growth is from the filing that shows both years on one basis
x29 = find("GE127", r"Total revenues excluding GE Healthcare \(GAAP\)", 2)[1]
GROWTH = {"GE129": pct(x29[1], x29[0]), "GE141": pct(FIVE["GE138"][2022]["rev"], FIVE["GE138"][2023]["rev"])}
assert GROWTH == {"GE129": 2.9, "GE141": 17.0}, GROWTH
VINT = []
for sid, y in {"GE118": 2021, "GE128": 2022, "GE129": 2022, "GE132": 2022, "GE138": 2023, "GE141": 2023, "GE149": 2024, "GE156": 2025}.items():
    doc, k, kq = DOC[sid], f"FY{y % 100:02d}", KQ[sid]
    line, biz, dv, dq, what, tail, cyc = INFO[kq]
    if sid == "GE141":                           # after the spin-off the same day's header and words are the new company's
        line, what, tail = L24, K_AERO, TAIL_AERO
        WORDS["GE141"] = {**WORDS["GE138"], "ENERGY_TRANSITION": "GE sells aircraft engines and owns no reserves or refinery; the FY2023 10-K speaks of 'the energy transition' as a market for the turbines that left with GE Vernova",
                          "GENAI": WORDS["GE138"]["GENAI"].replace(AIUSE, "GE sells engines and their services")}
    eps, rev, sh, de, ds_, srcs, exc = history(sid, y)
    econ = need(kq, re.search(r"[^.]* (?:have been|has been), and will continue to be, affected by worldwide economic conditions, including [^.]*\.", TXT[kq])[0].strip())
    need(kq, dq), need(kq, biz)
    if cyc:
        need(kq, cyc)
        cy_text = f"'{cyc}' ({DOC[kq]}), so CYCLICAL (the kind changes the class label only)"
    else:
        need(kq, AIR21)
        cy_text = f"The {DOC[kq]} calls the airline industry, a customer, 'highly cyclical' but not the business as a whole, so DURABLE (the kind changes the class label only)"
    sp, own, (tx, ptx) = SG[sid][y], ST[sid][y], TAXP[sid]
    if kq == "GE118":
        t = "we repurchased shares of 0.5 million and 0.1 million, for a total of $35.8 million and $15.3 million for the years ended December 31, 2021 and 2020, respectively"
        need(kq, t)
        ret = "purchases of GE shares $35.8M in 2021"
    else:
        ret = f"purchases of GE shares ${-find(kq, r'Purchases of (?:GE )?common stock for treasury', 3)[1][0]:,.0f}M in {y}"
    unit = ", figures in billions" if sid in ("GE129", "GE141") else ""
    VINT.append({
        "published": pub(sid), "doc": doc, "sources": list(dict.fromkeys(srcs + [kq])), "company": COMPANY, "exchange": "NYSE", "symbol": "GE", "business_line": line, "fy_label": k,
        "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in rev}, "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds_, "eps_excluded": exc,
        "shares_note": "average diluted shares, millions; those printed before the 1-for-8 reverse split of 2021 divided by 8",
        "normalization": NORM + ", those printed before the 1-for-8 reverse split of 2021 times 8" + "".join(f"; {yy} is excluded: {t}" for yy, t in exc.items()), "pe_window_start": f"{y - 9}-01-01",
        "prev_fy_op_margin": mg(sp["sp"], sp["rev"]), "prev_fy_op_margin_note": f"{k} total segment profit ${sp['sp']:,.0f}M / revenues ${sp['rev']:,.0f}M ({doc}{unit})",
        "check_pretax_margin": mg(own["pti"], own["rev"]), "check_pretax_note": f"{k} earnings from continuing operations before income taxes {m_(own['pti'])} / revenues ${own['rev']:,.0f}M ({doc}{unit})",
        "tax_rate": r4(-tx / ptx) + 0.0, "tax_note": f"{k} {'income taxes' if tx < 0 else 'income tax benefit'} ${abs(tx):,.0f}M / earnings before income taxes {m_(ptx)} ({doc}{unit})", "prev_fy_sales_growth": GROWTH.get(sid) or pct(rev[str(y - 1)], rev[str(y)]),
        "dividend_annual": dv if y < 2024 else {2024: 0.28, 2025: 0.36}[y] * 4, "dividend_note": f"{'$0.08' if y < 2024 else {2024: '$0.28', 2025: '$0.36'}[y]} a quarter: '{dq}' ({DOC[kq]})", "cash_label": k, "cash_flow_b": CFOA[sid],
        "cash_note": f"cash from operating activities, continuing operations ({doc})", "cash_return_text": ret, "groups": GROUPS[sid], "groups_basis": f"{k} segment revenues ({doc if sid != 'GE129' else 'FY2022 10-K, without HealthCare'})",
        "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL" if cyc else "DURABLE", "kind_text": what[0].upper() + what[1:], "company_kind": what, "key_tail": tail,
        "why": f"'{biz}' '{econ}' ({DOC[kq]}{', before the spin-off of GE Vernova' if sid == 'GE141' else ''}). {cy_text}", "cloud_words": WORDS[kq]["CLOUD"], "theme_words": {t: w for t, w in WORDS.get(sid, WORDS[kq]).items() if t != "CLOUD"}})
need("GE138", "GE currently holds a 13.5% equity interest in GE HealthCare.")
need("GE149", "In June 2024, the Board of Directors declared a dividend of $0.28 per share")
for p in prints:                                # the full year of a Q4 release is the 10-K's that follows
    x = p.get("fy_actual")
    if x:
        v, y = next(v for v in VINT if v["doc"] == f"FY{x['fy']} 10-K"), str(x["fy"])
        assert v["revenue_usd_b"][y] == x["revenue_usd_b"] and abs(v["diluted_shares_m"][y] - x["diluted_shares_m"]) <= (1 if x["fy"] >= 2024 else 0) and v["eps_normalized"].get(y) == x["eps_normalized"], p["quarter"]
        assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], sorted(v["groups"])) == (x["op_margin"], x["pretax_margin"], x["tax_rate"], sorted(x["groups"])), (p["quarter"], v["groups"], x["groups"])

# ── the two distributions, the name, the header after each ──
HC3 = "Each holder of record of GE common stock received one share of GE HealthCare common stock for every three shares of GE common stock held on December 16, 2022, the record date for the distribution."
GV4 = "Each holder of record of the Company’s common stock received one share of GE Vernova common stock for every four shares of the Company’s common stock held on March 19, 2024, the record date for the distribution."
need("GE126", HC3), need("GE140", GV4)
assert (pub("GE126"), pub("GE140")) == ("2023-01-04", "2024-04-02") and (round(YSPLIT["2023-01-04"], 4), round(YSPLIT["2024-04-02"], 4)) == (1.281, 1.253)
assert all("before the open" in SOURCES[s_]["filed"] for s_ in ("GE126", "GE140"))
DIST = [{"kind": "spin-off", "name": "GE HealthCare", "effective": "2023-01-04", "published": pub("GE126"), "source": "GE126", "yahoo_numerator": 1281, "yahoo_denominator": 1000,
         "note": "one GE HealthCare share for every three GE shares; Yahoo books it as a split of 1281:1000, which is undone for the days before it"},
        {"kind": "spin-off", "name": "GE Vernova", "effective": "2024-04-02", "published": pub("GE140"), "source": "GE140", "yahoo_numerator": 1253, "yahoo_denominator": 1000,
         "note": "one GE Vernova share for every four GE shares; Yahoo books it as a split of 1253:1000, which is undone for the days before it"}]
NAMES = [{"name": "General Electric Company, operating as GE Aerospace", "published": pub("GE140"), "effective": "2024-04-02", "source": "GE140",
          "note": f"'{need('GE140', 'General Electric Company now operates as GE Aerospace')}'; the legal name is unchanged"}]
LINES_BIZ = [{"published": pub("GE126"), "source": "GE126", "business_line": L22, "note": "one GE HealthCare share for every three GE shares; GE kept about 19.9%"},
             {"published": pub("GE140"), "source": "GE140", "business_line": L24, "company_kind": K_AERO, "kind_text": "An aerospace company", "key_tail": TAIL_AERO, "note": "one GE Vernova share for every four GE shares"}]
need("GE126", "pro-rata distribution of approximately 80.1% of the outstanding shares of GE HealthCare common stock")

# ── prices as traded: the monthly average prices GE paid for its shares, and the June 30 market values the 10-Ks print ──
n_, bad = 0, []
for a, r in sorted(ACC.items(), key=lambda x: x[1][0]):
    if r[2] == "10-Q" and "2022-01-01" <= r[0] <= "2026-12-31":
        SRC["GE_Q"] = (a, "tenq", "10-Q", "", "")
        TXT.pop("GE_Q", None)
        load("GE_Q")
        for l in ROWS["GE_Q"]:
            m = re.match(rf"({M}) \|(.*)", l)
            v = cells(l) if m else []
            if len(v) >= 3 and v[0] >= v[2] and 40 < v[1] < 500 and v[0] > 1:
                mon = f"{r[0][:4]}-{M.split('|').index(m[1]) + 1:02d}"
                dd = [d for d in DAYS if d.startswith(mon)]
                lo, hi = min(PX[d][1] * real(d) for d in dd), max(PX[d][0] * real(d) for d in dd)
                n_ += 1
                if not lo * 0.988 <= v[1] <= hi * 1.012:
                    bad.append((r[0], l[:80], round(lo, 2), round(hi, 2)))
SRC.pop("GE_Q", None)
print("2022-2026 prices:", n_, "monthly average prices paid for shares, outside the month's trading range:", bad)
assert n_ >= 25 and not bad
for sid, day, val, out_ in (("GE118", "2021-06-30", 116.5, 1099.321882 * 8), ("GE128", "2022-06-30", 68.8, 1089.286553), ("GE138", "2023-06-30", 117.9, 1088.334304), ("GE149", "2024-06-28", 170.0, 1073.290505), ("GE156", "2025-06-30", 270.2, 1048.813612)):
    need(sid, f"was at least ${val} billion."), need(sid, f"There were {round((out_ / 8 if sid == 'GE118' else out_) * 1e6):,} shares")
    got = val * 1000 / out_
    print("  market value of June 30 over the shares of January:", sid, round(got, 2), "close", round(PX[day][2] * real(day), 2))
    assert 0.955 < got / (PX[day][2] * real(day)) < 1.03, sid

facts = {**old, "_doc": old["_doc"].replace("gen_ge_2018.py (", "gen_ge_2022.py (").replace("2014-2017: gen_ge_2014.py)", "2014-2017: gen_ge_2014.py; 2018-2021: gen_ge_2018.py)"), "sources": SOURCES,
         "history_vintages": old["history_vintages"] + VINT, "prints": old["prints"] + prints, "guides": old["guides"] + guides, "dividends": old["dividends"] + DIV,
         "business_lines": old["business_lines"] + LINES_BIZ, "distributions": old["distributions"] + DIST, "company_names": NAMES}
assert "gen_ge_2022.py" in facts["_doc"] and "gen_ge_2018.py)" in facts["_doc"]
facts = json.loads(json.dumps(facts))
for k in old:                                    # every earlier fact unchanged, in place
    if k in ("history_vintages", "prints", "guides", "dividends", "business_lines", "distributions", "company_names"):
        assert facts[k][:len(old[k])] == old[k] and [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
    elif k == "sources":
        assert all(facts[k][s_] == x for s_, x in old[k].items())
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
    print(v["published"], v["doc"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["cash_flow_b"], v["cash_return_text"], v["groups"], v["kind"])
for p in prints:
    print(p["published"], p["quarter"], {k: p[k] for k in ("sales_b", "sales_pct", "ind_pct", "fin_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "cash_note", "next_print", "orders_note")})
