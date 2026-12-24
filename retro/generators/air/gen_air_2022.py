#!/usr/bin/env python3
"""
Extend retro/facts/AIR.json (Airbus SE; Euronext Paris: AIR) with 2022-2026: the facts public from 2022-01-01 to 2026-12-18, from two public
registers: the CNMV's (Spain, to the first half of 2022) and the AFM's (the Netherlands, Airbus's home supervisor). The company's site is closed
by its terms and not used.

    python3 retro/generators/air/fetch_air.py DIR
    python3 -I retro/generators/air/gen_air_2022.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_air_2022.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2021 sheet): this script only appends. Every figure is read from its own
document by a pattern around its label, every rate is computed, every quotation is asserted in its document. A document counts from its own day
when its register shows it before the 17:30 close on a trading day, else from the next trading day. A year-ago figure is the one the same document
prints. Neither register holds the results releases of the full year 2021 (its annual report came six days later), the nine months and the full
year 2022, any quarter of 2023 or the first three of 2024: 'refused' holds the stretches these leave without a model. --check compares the output
with the committed sheet (cut back to its base first). Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, RETRO]
import retro_tool  # noqa: E402
from fetch_air import AFM, AFM_URLS, CNMV, URLS  # noqa: E402

D, CHECK = os.path.abspath(sys.argv[1]), "--check" in sys.argv
OUT = os.path.join(RETRO, "facts", "AIR.json")
FIRST, CUT = "2022-01-01", "2026-12-18"
BASE_SHA = "c8de1d09519a8b4ba4c27c001e02e98815a80355518c68d991521d51620a52a4"
CHECKLIST, _TXT = {}, {}
_c = retro_tool.chart("AIR.PA")
_q = _c["indicators"]["quote"][0]
CLOSE = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): c for t, c in zip(_c["timestamp"], _q["close"]) if c is not None}
DAYS = sorted(CLOSE)
nxt = lambda day: next(d for d in DAYS if d > day)
norm = lambda s: re.sub(r"\s+", " ", s)
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ── the base: the 2008-2021 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads", "business_lines", "kind_reads")
NEW_KEYS = ("_doc_2022_2026", "refused", "price_points_2022_2026", "record_2022_2026")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < FIRST}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2021 facts differ from the committed sheet"
F = copy.deepcopy(BASE)


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = norm(fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s is in document f (white space collapsed) and record it for verbatim.py."""
    assert norm(s) in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if norm(s) not in lst:
        lst.append(norm(s))
    return s


def rex(f, pattern, after=None):
    """The groups of the first match of a pattern in document f (after an anchor); the matched text goes into the checklist."""
    t = text(f)
    a = None if after is None else re.search(after, t)
    assert after is None or a, (f, after)
    m = re.search(pattern, t[a.start() if a else 0:])
    assert m, (f, pattern)
    quote(f, m[0].strip())
    return m.groups()


def num(s):
    s = s.strip().replace("–", "-").replace(" ", "")
    neg = s.startswith(("(", "-"))
    s = re.sub(r"[.,](?=\d{3}(?:\D|$))", "", s.strip("()-+")).replace(",", ".")
    return (-1 if neg else 1) * float(s)


nums = lambda f, pattern, after=None: [num(x) for x in rex(f, pattern, after)]


# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
def add(sid, day, t, where, title, supports, f, url, spoken, own_hour=None):
    """own_hour: the evening hour the release itself gives, where the register's own hour can't be right."""
    late = day not in DAYS or (own_hour or t) >= "17:30"      # Paris, Madrid and Amsterdam keep the same time
    F["sources"][sid] = {"published": nxt(day) if late else day,
                         "filed": where + (f" (an evening release: its analyst call was at {own_hour})" if own_hour else "") + (", after the Paris close, so used from the next trading day" if late else ", before the Paris close"),
                         "title": title, "url": "https://www.cnmv.es/" if f[0] == "R" else "https://www.afm.nl/", "supports": supports, "file": f"{f}.txt", "document_url": url, "original_url": url, "language": spoken}
    return f


def cnmv(sid, n, title, supports, spoken="Spanish"):
    day, t = CNMV[n][0].split(" ")
    return add(sid, day, t, f"registered with the CNMV (Spain) as no. {n[3:]} (other relevant information) on {day} at {t}", title, supports, f"R{n}", URLS[f"R{n}"], spoken)


def afm(sid, i, title, supports, own_hour=None):
    day, t = AFM[i].split(" ")
    return add(sid, day, t, f"registered with the AFM (Netherlands) as no. {i} on {day} at {t}", title, supports, f"F{i}", AFM_URLS[f"F{i}"], "English", own_hour)


AR21 = afm("NL1", "68858", "Airbus annual report 2021", "FY2021 accounts and figures by division, order book, adjustments, share count, dividend, 2022 targets, market cycle")
C122 = cnmv("ES125", "OIR16082", "Airbus first-quarter 2022 results release", "Q1 2022 figures, 2022 outlook, A320 output")
C222 = cnmv("ES126", "OIR17684", "Airbus first-half 2022 results release", "Q2 2022 and first-half figures, 2022 deliveries outlook lowered")
AR22 = afm("NL2", "A2204-02164", "Airbus annual report 2022", "FY2022 accounts and figures by division, share count, dividend, market cycle")
AR23 = afm("NL3", "A2304-04043", "Airbus annual report 2023", "FY2023 accounts and figures by division, share count, dividend, market cycle")
C424 = afm("NL4", "C2502-04216", "Airbus full-year 2024 results release", "Q4 and FY2024 figures by division, adjustments, dividend, 2025 outlook")
AR24 = afm("NL5", "A2402-07201", "Airbus annual report 2024", "FY2024 accounts, share count, tax, Spirit AeroSystems, market cycle, wording on artificial intelligence")
C125 = afm("NL6", "C2505-09934", "Airbus first-quarter 2025 results release", "Q1 2025 figures, 2025 outlook", own_hour="18:30")
C225 = afm("NL7", "C2507-02103", "Airbus first-half 2025 results release", "Q2 2025 and first-half figures, 2025 outlook")
HR25 = afm("NL8", "A2412-00268", "Airbus half-year financial report 2025", "agreement with Spirit AeroSystems")
CB25 = cnmv("ES127", "OIR36570", "Airbus release on a share buyback for employee plans", "purchase of up to 4.14 million shares", "English")
C325 = afm("NL9", "C2510-01615", "Airbus nine-month 2025 results release", "Q3 2025 and nine-month figures, 2025 outlook with tariffs, space venture")
DEL = afm("NL10", "C2512-00279", "Airbus release on its delivery target for 2025", "2025 deliveries outlook lowered")
C425 = afm("NL11", "C2602-01215", "Airbus full-year 2025 results release", "Q4 and FY2025 figures by division, adjustments, dividend, 2026 outlook")
AR25 = afm("NL12", "A2510-03552", "Airbus annual report 2025", "FY2025 accounts, share count, tax, Spirit AeroSystems, market cycle, wording on artificial intelligence")
AGM = afm("NL13", "C2604-01079", "Airbus release on its annual general meeting of 2026", "chair of the board from October 2026")
C126 = afm("NL14", "C2604-02021", "Airbus first-quarter 2026 results release", "Q1 2026 figures, 2026 outlook")
MID = afm("NL15", "C2607-01423", "Airbus release on its mid-term outlook", "EBIT target for 2029, share buyback of €5 billion")
C226 = afm("NL16", "C2607-01824", "Airbus first-half 2026 results release", "Q2 2026 and first-half figures, 2026 outlook")
CB26 = cnmv("ES128", "OIR42747", "Airbus release on a share buyback for employee plans", "purchase of up to 4.1 million shares", "English")
C326 = afm("NL17", "C2610-01548", "Airbus nine-month 2026 results release", "Q3 2026 and nine-month figures, 2026 outlook")
BUY = cnmv("ES129", "OIR43593", "Airbus release on the start of its share buyback programme", "first tranche of the buyback of up to €5 billion", "English")
SID = {s["file"][:-4]: k for k, s in F["sources"].items()}
PUB = {f: F["sources"][k]["published"] for f, k in SID.items()}
quote(C125, "At 18:30 CEST on 30 April 2025, you can follow the Q1 2025 Results Analyst Conference Call")
DOCS = [AR21, C122, C222, AR22, AR23, C424, AR24, C125, C225, HR25, CB25, C325, DEL, C425, AR25, AGM, C126, MID, C226, CB26, C326, BUY]

# ══════════════════════════════════════════════════════════════════
# 2. The years: each annual report is the vintage of its own year
# ══════════════════════════════════════════════════════════════════
N = r"(\(?-?\d[\d,]*(?:\.\d+)?\)?)"                         # a figure of an English table
YF = {2021: AR21, 2022: AR22, 2023: AR23, 2024: AR24, 2025: AR25}
# revenues and EBIT by division; the 2021 report's table lost its order in the text layer, so its figures come from its sentences and notes
DIV = {y: rf"Airbus {N} {N} \S+ {N} {N} \S+ Airbus Helicopters {N} {N} \S+ {N} {N} \S+ Airbus Defence and Space {N} {N} \S+ {N} {N} \S+ Eliminations {N} {N} \S+ {N} {N} \S+ Total {N} {N} \S+ {N} {N}" for y in (2022, 2023, 2024, 2025)}
T_ = {y: nums(YF[y], p) for y, p in DIV.items()}
REV, EBITS, ROWS = {}, {}, {}
for y, v in T_.items():
    ROWS[y] = [("Airbus (aircraft)", v[0], v[1]), ("Airbus Helicopters", v[4], v[5]), ("Airbus Defence and Space", v[8], v[9])]
    REV[y], EBITS[y] = v[16:18], v[18:20]
    assert abs(sum(r[1] for r in ROWS[y]) + v[12] - v[16]) <= 1 and abs(sum(r[2] for r in ROWS[y]) + v[13] - v[17]) <= 1, y
B20 = next(p["fy_actual"] for p in BASE["prints"] if p["quarter"] == "Q4 2020")
rex(AR21, r"Airbus 34,250 6,251 - \+18% \+39% - Airbus Helicopters Airbus Defence and Space Eliminations Total 10,186 \(710\) 10,446 \(1,035\) 49,912 568 408 64 \(43\) 52,149 \+4%")
rex(AR21, r"2021 36,164 6,509")
EBITS[2021] = nums(AR21, r"EBIT \(reported\) amounted to € (5,342) million \(2020: € (-510) million\)")
REV[2021] = [52149.0, 49912.0]
ROWS[2021] = [("Airbus (aircraft)", 36164.0, 34250.0), ("Airbus Helicopters", 6509.0, 6251.0), ("Airbus Defence and Space", 10186.0, 10446.0)]
assert sum(r[1] for r in ROWS[2021]) - 710 == REV[2021][0] and sum(r[2] for r in ROWS[2021]) - 1035 == REV[2021][1]
assert ROWS[2021] == [(n, a, b) for (n, _, b), (_, a, _) in zip([(r[0], r[1], r[2]) for r in ROWS[2021]], [(r[0], r[2], 0) for r in ROWS[2022]])], "the 2022 report repeats 2021's revenues"
assert REV[2021][1] / 1000 == B20["revenue_eur_b"] and [round(r[2] / 1000, 3) for r in ROWS[2021]] == [g[1] for g in B20["groups"]]
NET = r"[Nn]et [Ii]ncome was € ([\d,]+) million \(20\d\d(?: net loss)?: € (-?[\d,]+) million\) with reported earnings per share of € (\d\.\d\d) \(20\d\d(?: loss per share)?: € (-?\d\.\d\d)\)"
NI, EPS, ADJ, NETADJ, CNT, TAX, PBT, CASH, FCF = {}, {}, {}, {}, {}, {}, {}, {}, {}
for y, f in YF.items():
    a, b, e, e0 = nums(f, NET)
    NI[y], EPS[y] = [a, b], [e, e0]
    ADJ[y] = nums(f, r"€ ([\d,]+) million \(20\d\d: € [\d,]+ million\)", r"capital gains/losses from the disposal and acquisition of businesses – (?:was|increased to)")[0]
    NETADJ[y] = nums(f, r"including net Adjustments of € ([-+]?[\d,]+) million")[0]
    assert NETADJ[y] == EBITS[y][0] - ADJ[y], (y, NETADJ[y], EBITS[y][0] - ADJ[y])
    if y > 2021:
        n1, n0 = nums(f, r"Weighted average number of ordinary shares ([\d,]+) ([\d,]+) Basic earnings per share")
        PBT[y] = nums(f, rf"Profit before income taxes {N} {N} Corporate income tax rate")[0]
        TAX[y] = nums(f, r"The income tax expense amounts to € -([\d,]+) million")[0]
        FCF[y] = nums(f, r"[Ff]ree cash flow before (?:M&A and )?[Cc]ustomer [Ff]inancing(?: – an alternative .{0,200}?activities –)? was € ([\d,]+) million \(20\d\d: € ([\d,]+) million\)" if y != 2024 else r"FCF before Customer Financing \(1\) ([\d,]+) ([\d,]+)")
    else:
        n1 = nums(f, r"Weighted average number of ordinary shares € 4,213 million (785,326,074) € 5\.36")[0]
        n0 = nums(f, r"€ \(1,133\) million (783,178,191) € \(1\.45\)")[0]
        PBT[y] = nums(f, r"2021 (5,027) 25\.0%")[0]
        TAX[y] = nums(f, r"The income tax expense amounts to € -([\d,]+) million")[0]
        FCF[y] = nums(f, r"Free cash flow before M&A and customer financing was € ([\d,]+) million \(2020: € (-[\d,]+) million\)")
    CNT[y] = [round(n1 / 1e6, 3), round(n0 / 1e6, 3)]
    assert abs(a / (n1 / 1e6) - e) < 0.0051, (y, "net income over the average count is not the EPS")
    CASH[y] = nums(f, r"[Tt]he net cash position on 31 December 20\d\d amounted to € ([\d,]+) million")[0]
assert {y: v[0] for y, v in EPS.items()} == {2021: 5.36, 2022: 5.40, 2023: 4.80, 2024: 5.36, 2025: 6.61}
for y in range(2022, 2026):                                 # no year is restated by the next report
    assert (EPS[y][1], REV[y][1], EBITS[y][1], NI[y][1], CNT[y][1]) == (EPS[y - 1][0], REV[y - 1][0], EBITS[y - 1][0], NI[y - 1][0], CNT[y - 1][0]), y
# one-offs of each year on its own report (the AAPL FY2002 test and its AVGO FY2018 mirror, on the net figure as for 2014 to 2018)
for y in YF:
    assert abs(NETADJ[y]) < NI[y][0] / 2, (y, "adjustments over half the net income")
SPACE24 = nums(C424, r"reflecting charges of € (1\.3) billion in Space programmes, including € 0\.3 billion in the fourth quarter")[0]      # inside the company's own adjusted EBIT: no one-off by its words
assert abs(NETADJ[2024]) + SPACE24 * 1000 < NI[2024][0]
for f in (C424, C125, C225, C325, C425, C126, C226, C326):  # the adjusted EPS is defined, never given a figure
    quote(f, "EPS Adjusted is an alternative performance measure of a basic earnings per share as reported whereby the net income as the numerator does include Adjustments. For reconciliation, see the Analyst presentation.")
    assert text(f).count("EPS Adjusted") == 2 and not re.search(r"EPS Adjusted (?:of|was|at|totalled|amounted)", text(f)), f

# the earlier years as the committed sheet leaves them (its last ten years, 2011 to 2020), rebuilt from its own facts and checked against its figures
P_ACT = {p["fy_actual"]["fy"]: p["fy_actual"] for p in BASE["prints"] if p.get("fy_actual")}
P_RES = {p["eps_restated"]["fy"]: p["eps_restated"] for p in BASE["prints"] if p.get("eps_restated")}
OLD = {y: {"eps": P_RES[y]["eps"] if y in P_RES and y != 2010 else a["eps_normalized"], "rev": P_RES.get(y, {}).get("revenue_eur_b", a["revenue_eur_b"]),
           "note": P_RES[y]["note"] if y in P_RES and y != 2010 else a["normalization_note"], "why": a.get("excluded_note")} for y, a in P_ACT.items() if y >= 2012}
assert {y: o["eps"] for y, o in OLD.items()} == {2012: 2.24, 2013: 1.86, 2014: 2.99, 2015: 3.43, 2016: None, 2017: 3.05, 2018: 3.94, 2019: None, 2020: None}
assert {y: o["rev"] for y, o in OLD.items()} == {2012: 56.48, 2013: 57.567, 2014: 60.713, 2015: 64.45, 2016: 66.581, 2017: 59.022, 2018: 63.707, 2019: 70.478, 2020: 49.912}
ES_OF = {p["fy_actual"]["fy"]: p["source"] for p in BASE["prints"] if p.get("fy_actual")}
ES_RES = {p["eps_restated"]["fy"]: p["source"] for p in BASE["prints"] if p.get("eps_restated")}
CYC = {2021: "Historically, the Company has experienced that order intake for commercial aircraft has shown cyclical trends, due in part to changes in passenger demand for air travel and the air cargo share of freight activity"}
CYC[2022] = CYC[2023] = CYC[2021]
CYC[2024] = CYC[2025] = "Historically, the commercial aircraft market has experienced cyclical trends (including as expressed by order intake), reflecting changes in demand for passenger air travel and air freight."
DIVS = {2021: (1.50, "a dividend of € 1.50 per share", ""), 2022: (1.80, "a dividend of € 1.80 per share (FY 2021: € 1.50)", ""), 2023: (1.80, "a dividend of € 1.80 per share and a special dividend of € 1.00 per share", ""),
        2024: (2.00, "The Board of Directors will propose the payment of a 2024 dividend of € 2.00 per share (2023: € 1.80 per share) and a special dividend of € 1.00 per share", ""),
        2025: (3.20, "The Board of Directors will propose the payment of a 2025 dividend of € 3.20 per share", "")}
SPECIAL = {2023: "; a special dividend of €1.00 comes on top and is no rate", 2024: "; a special dividend of €1.00 comes on top and is no rate"}
for y, f in YF.items():
    ten = range(y - 9, y + 1)
    old = [t for t in ten if t < 2021]
    new = [t for t in ten if t >= 2021]
    rn = lambda t: "FY21 as reported, no adjusted figure in the report" if t == 2021 else f"FY{t % 100} as reported, no adjusted figure in the report"
    notes = [OLD[t]["note"] for t in old] + [rn(t) for t in new]
    df = f if y < 2024 else {2024: C424, 2025: C425}[y]
    quote(df, DIVS[y][1])
    counts = {}
    for t in range(2021, y + 1):                            # each average count from the latest report that prints it
        counts[t - 1], counts[t] = CNT[t][1], CNT[t][0]
    src = list(dict.fromkeys([ES_RES.get(t, ES_OF[t]) for t in old] + [SID[YF[t]] for t in new]))
    F["history_vintages"].append({
        "published": PUB[f], "sources": [SID[f]] + [s for s in src if s != SID[f]], "company": "Airbus SE", "exchange": "Euronext Paris", "listed_symbol": "AIR", "fy_label": f"FY{y % 100}",
        "business_line": BASE["business_lines"][-1]["text"],
        "eps_normalized": {str(t): (OLD[t]["eps"] if t < 2021 else EPS[t][0]) for t in ten if t >= 2021 or OLD[t]["eps"] is not None},
        "eps_excluded": {str(t): OLD[t]["why"] for t in old if OLD[t]["eps"] is None},
        "revenue_eur_b": {str(t): (OLD[t]["rev"] if t < 2021 else REV[t][0] / 1000) for t in ten}, "revenue_label": "revenues",
        "shares_m": {str(t): c for t, c in sorted(counts.items()) if t in ten}, "pe_window_start": "2001-09-03",
        "normalization": "EPS as reported unless a year's note below says otherwise; on the average share count; " + "; ".join(notes),
        "kind": "CYCLICAL", "why": f"its own {y} report says: '{quote(f, CYC[y])}'", "dividend_annual": DIVS[y][0], "dividend_note": f"the dividend for {y}, proposed {PUB[df]}" + SPECIAL.get(y, ""),
        "prev_fy_ebit_margin": round(EBITS[y][0] / REV[y][0] * 100, 2), "prev_fy_ebit_margin_note": f"FY{y % 100} EBIT as reported €{EBITS[y][0]:,.0f}M / revenues €{REV[y][0]:,.0f}M", "prev_fy_sales_growth": pct(*REV[y]),
        "prev_fy_ebit_m": EBITS[y][0], "prev_fy_ebit_prior_m": EBITS[y][1], "check_net_margin": round(NI[y][0] / REV[y][0] * 100, 2), "check_net_margin_note": f"FY{y % 100} net income €{NI[y][0]:,.0f}M / revenues",
        "tax_rate": round(TAX[y] / PBT[y], 3), "tax_note": f"FY{y % 100} income tax €{TAX[y]:,.0f}M / profit before tax €{PBT[y]:,.0f}M", "cash_label": f"FY{y % 100}", "net_cash_b": CASH[y] / 1000, "fcf_b": FCF[y][0] / 1000,
        "groups": [[n, a / 1000, pct(a, b)] for n, a, b in ROWS[y]], "groups_basis": f"FY{y % 100} revenues by division before consolidation"})
    F["dividends"].append({"published": PUB[df], "source": SID[df], "annual": DIVS[y][0], "note": f"the dividend for {y}, proposed {PUB[df]}" + SPECIAL.get(y, "")})
    F["kind_reads"].append({"published": PUB[f], "source": SID[f], "why": f"its own {y} report says: '{CYC[y]}'"})

# ══════════════════════════════════════════════════════════════════
# 3. The prints
# ══════════════════════════════════════════════════════════════════
QF = {(2021, 4): AR21, (2022, 1): C122, (2022, 2): C222, (2024, 4): C424, (2025, 1): C125, (2025, 2): C225, (2025, 3): C325, (2025, 4): C425, (2026, 1): C126, (2026, 2): C226, (2026, 3): C326}
S = r"(-?\d[\d.]*(?:,\d+)?)"                                # a figure of a Spanish table
ES_P = dict(rev=rf"Ingresos, en millones {S} {S}", ebit=rf"EBIT \(reportado\), en millones {S} {S}", ni=rf"Beneficio neto ?(?:\(\d\))?(?: \(\d\))? ?, en millones {S} {S}", eps=rf"Beneficio por acción {S} {S}",
            fcf=rf"Flujo de caja libre antes de fusiones y adquisiciones y financiación a {S} {S} \S+ clientes", units=r"Airbus, en unidades -?\d+ -?\d+ \S+ (\d\.\d{3}) (\d\.\d{3})")
EN_P = dict(rev=rf"Revenues, in millions {N} {N}", ebit=rf"EBIT \(reported\), in millions {N} {N}", ni=rf"Net Income ?(?:\(\d\))? ?, in millions {N} {N}", eps=rf"Earnings Per Share {N} {N}",
            fcf=rf"Free Cash Flow before Customer {N} {N} \S+ Financing, in millions", units=r"Airbus, in units [\d,]+ [\d,]+ \S+ (\d,\d{3})(?:\(1\))? (\d,\d{3})")
BOOKS = {(2021, 4): nums(AR21, r"Total (398,439) 100 (373,127) 100"), (2024, 4): nums(C424, r"Order book, in millions of Euros ([\d,]+) ([\d,]+)"), (2025, 4): nums(C425, r"Order book, in millions of Euros ([\d,]+) ([\d,]+)")}
assert BOOKS[2021, 4][1] == next(p["raw"]["book_m"] for p in BASE["prints"] if p["quarter"] == "Q4 2020")
# aircraft physically delivered since January, with the year before
CUM = {tuple(int(x) for x in re.findall(r"\d+", k)): float(v) for k, v in BASE["record_2018_2021"]["deliveries_cumulative"].items()}
for yq, p in (((2021, 4), r"A total of (611) commercial aircraft were delivered \(2020: (566) aircraft\)"), ((2022, 1), r"Se entregaron un total de (142)\(1\) aviones comerciales \(1T 2021: (125) aviones\)"),
              ((2022, 2), r"Se entregaron un total de (297)\(1\) aviones comerciales \(1S 2021: (297) aviones\)"), ((2024, 4), r"A total of (766) commercial aircraft were delivered \(2023: (735) aircraft\)"),
              ((2025, 1), r"A total of (136) commercial aircraft were delivered \(Q1 2024: (142) aircraft\)"), ((2025, 2), r"A total of (306) commercial aircraft were delivered \(H1 2024: (323) aircraft\)"),
              ((2025, 3), r"A total of (507) commercial aircraft were delivered \(9m 2024: (497) aircraft\)"), ((2025, 4), r"A total of (793) commercial aircraft were delivered \(2024: (766) aircraft\)"),
              ((2026, 1), r"A total of (114) commercial aircraft were delivered \(Q1 2025: (136) aircraft\)"), ((2026, 2), r"A total of (351) commercial aircraft were delivered \(H1 2025: (306) aircraft\)"),
              ((2026, 3), r"A total of (547) commercial aircraft were delivered \(9m 2025: (507) aircraft\)")):
    CUM[yq], before = nums(QF[yq], p)
    assert CUM.setdefault((yq[0] - 1, yq[1]), before) == before, (yq, before)
quote(C122, "Los resultados financieros reflejan 140 entregas de aviones comerciales tras la deducción de dos aviones previamente contabilizados como vendidos en diciembre de 2021")
END = {1: "31 March", 2: "30 June", 3: "30 September", 4: "31 December"}
span = {1: "Q1", 2: "first half", 3: "nine months", 4: "full year"}
Q3_21 = {p["quarter"]: p for p in BASE["prints"]}["Q3 2021"]
Q4_20 = {p["quarter"]: p for p in BASE["prints"]}["Q4 2020"]
TABLE = {}
YTD = {(2021, 3): [Q3_21["raw"]["ytd_rev_m"], None]}
for (y, q), f in QF.items():
    P = ES_P if f[0] == "R" else EN_P
    note, extra = "", {}
    if (y, q) == (2021, 4):                                 # no quarter in the annual report: the year less the nine months of the releases
        ry, fy_ = REV[2021], FCF[2021]
        rev = [ry[0] - Q3_21["raw"]["ytd_rev_m"], Q4_20["raw"]["rev_m"]]
        e9 = sum(p["raw"]["ebit_m"] for p in BASE["prints"] if p["fy"] == 2021)
        n9 = sum(p["raw"]["net_income_m"] for p in BASE["prints"] if p["fy"] == 2021)
        ebit, ni = [EBITS[2021][0] - e9, Q4_20["raw"]["ebit_m"]], [NI[2021][0] - n9, Q4_20["raw"]["net_income_m"]]
        eps = [round(EPS[2021][0] - sum(p["eps_q"] for p in BASE["prints"] if p["fy"] == 2021), 2), Q4_20["eps_q"]]
        note = "the annual report prints no quarter: revenues, EBIT, net income and EPS of Q4 2021 are the year less its first three quarters as released"
        a, b = nums(AR21, r"The order backlog was (7,082) commercial aircraft on 31 December 2021 \(end 2020: (7,184) aircraft\)")
    else:
        anchor = rf"{q}T {y} {q}T {y - 1} Variación" if f[0] == "R" else rf"Consolidated Airbus Q{q} {y} Q{q} {y - 1} Change"
        rev, ebit, ni, eps = [nums(f, P[k], anchor) for k in ("rev", "ebit", "ni", "eps")]
        ry, fy_ = nums(f, P["rev"]), nums(f, P["fcf"])
        a, b = nums(f, P["units"])
        if (y, q - 1) in YTD:                               # the quarters add up to the release's year to date
            assert abs(YTD[y, q - 1][0] + rev[0] - ry[0]) <= 1, (y, q)
    YTD[y, q] = ry
    assert abs(abs(ni[0]) / abs(eps[0]) - 788) < (788 * 0.006 / abs(eps[0])) + 8, (y, q, ni, eps)      # net income over EPS: one steady share count
    if (y, q) != (2024, 4):
        dn = int(CUM[y, q] - (CUM[y, q - 1] if q > 1 else 0))
        dp = int(CUM[y - 1, q] - (CUM[y - 1, q - 1] if q > 1 else 0))
    else:                                                   # neither this release nor the report gives the quarter or the nine months; the 497 of a later release is no fact of this one
        dn = dp = None
        extra["deliv_note"] = f"{CUM[y, q]:.0f} aircraft in the year against {CUM[y - 1, q]:.0f}; the release gives no figure for the quarter"
    bn, bp = BOOKS.get((y, q), [None, None])
    m, m0 = ebit[0] / rev[0] * 100, ebit[1] / rev[1] * 100
    fm, fm0 = fy_[0] / ry[0] * 100, fy_[1] / ry[1] * 100
    reg = re.search(r"on (\S+) at (\d\d:\d\d)", F["sources"][SID[f]]["filed"])
    where = "Madrid" if f[0] == "R" else "Amsterdam"
    late = PUB[f] != reg[1]
    if (y, q) == (2024, 4):                                 # the quarter before is not public here: the year less Q4, both printed in this release
        n24, n23 = ry[0] - rev[0], ry[1] - rev[1]
        extra["prev_sales"] = [pct(n24, n23), "nine months of 2024"]
    p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": PUB[f], "source": SID[f], "release": f"{PUB[f]}, before the Paris close" if not late else f"{reg[1]}, after the Paris close",
         "release_time": f"registered in {where} at {reg[2]}, so public by that day's Paris close" if not late else f"released on {reg[1]} after the Paris close; used from {PUB[f]}, so public by that day's Paris close",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "ebit_m": ebit[0], "ebit_prior_m": ebit[1], "book_m": bn, "book_prior_m": bp, "deliv": dn, "deliv_prior": dp, "ytd_rev_m": ry[0], "ytd_rev_prior_m": ry[1],
                 "ytd_fcf_m": fy_[0], "ytd_fcf_prior_m": fy_[1], "net_income_m": ni[0], "net_income_prior_m": ni[1]},
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(*rev), "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1), "book_b": round(bn / 1000, 3) if bn else None, "book_pct": pct(bn, bp) if bp else None,
         "deliv_pct": pct(dn, dp) if dn else None, "fcf_margin": round(fm, 2), "fcf_margin_bp": round((fm - fm0) * 100, 1), "ytd": span[q], "eps_q": eps[0], "eps_q_prior": eps[1],
         "next_print": f"Q{q % 4 + 1} {y + (q == 4)} print", "ebit_note": note,
         "book_note": f"{a:,.0f} aircraft on order at {END[q]} {y} against {b:,.0f} a year before" + ("" if bp else "; the release gives no value in euros"), **extra}
    F["prints"].append(p)
    TABLE[p["quarter"]] = (rev, ebit, ni, eps, ry, fy_, dn, dp, p["book_pct"], p["sales_pct"], p["ebit_margin_bp"], p["fcf_margin_bp"])
    if q == 4 and y > 2021:
        assert ry == REV[y] and fy_ == FCF[y] and nums(f, EN_P["eps"])[0] == EPS[y][0], y

# ══════════════════════════════════════════════════════════════════
# 4. Outlooks: deliveries, adjusted EBIT and cash only; none gives an EPS or a revenue growth figure
# ══════════════════════════════════════════════════════════════════
def G(fy, f, doc, words, translation=""):
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": doc, "words": " (...) ".join(quote(f, w) for w in words), "translation": translation})


G(2022, AR21, "annual report 2021", ("the Company targets to achieve in 2022 around:", "720 commercial aircraft deliveries;", "EBIT Adjusted of € 5.5 billion;", "Free Cash Flow before M&A and Customer Financing of € 3.5 billion."))
G(2022, C122, "first-quarter 2022 release", ("La entrega de 720 aviones comerciales;", "Un EBIT ajustado de 5.5 mil millones de euros;"),
  "about 720 deliveries in 2022, adjusted EBIT of about €5.5 billion and free cash flow of about €3.5 billion")
G(2022, C222, "first-half 2022 release", ("El objetivo actual de la compañía es entregar en torno a 700 aviones comerciales en 2022.", "La compañía mantiene su objetivo de alcanzar aproximadamente 5.5 mil millones de euros de EBIT ajustado"),
  "about 700 deliveries in 2022 instead of 720; adjusted EBIT of about €5.5 billion and free cash flow of about €3.5 billion maintained")
W25 = ("Around 820 commercial aircraft deliveries;", "EBIT Adjusted of around € 7.0 billion;", "Free Cash Flow before Customer Financing of around € 4.5 billion.")
W26 = ("Around 870 commercial aircraft deliveries;", "EBIT Adjusted of around € 7.5 billion;", "Free Cash Flow before Customer Financing of around € 4.5 billion.")
for f, doc in ((C424, "full-year 2024 release"), (C125, "first-quarter 2025 release"), (C225, "first-half 2025 release"), (C325, "nine-month 2025 release")):
    G(2025, f, doc, W25)
G(2025, DEL, "release of 2025-12-03", ("The Company now targets around 790 commercial aircraft deliveries in 2025.", "The Company still targets an EBIT Adjusted of around € 7.0 billion and Free Cash Flow before Customer Financing of around € 4.5 billion."))
for f, doc in ((C425, "full-year 2025 release"), (C126, "first-quarter 2026 release"), (C226, "first-half 2026 release"), (C326, "nine-month 2026 release")):
    G(2026, f, doc, W26)

# ══════════════════════════════════════════════════════════════════
# 5. Dated notes (display only), the themes
# ══════════════════════════════════════════════════════════════════
def note(kind, f, t, *quotes, **more):
    for q_ in quotes:
        quote(f, q_)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": t, **more})


note("a400m", AR21, "A400M: €212 million of net charges in 2021, €209 million of them in Q4, on the delivery pattern of the launch contract (annual report 2021).", "€ -212 million related to the A400M, of which € -209 million were in Q4;")
note("a380", AR21, "A380: €274 million of net gain in 2021; the last aircraft is delivered (annual report 2021).", "€ +274 million related to the A380 programme", "the delivery of the last A380 aircraft")
note("a320", AR21, "A320 family: 65 aircraft a month are planned by the summer of 2023; higher rates are being assessed with suppliers (annual report 2021).", "the ramp-up is on trajectory to achieve rate 65 by summer 2023")
note("a350", AR21, "A350: the first orders for the freighter version were booked in 2021 (annual report 2021).", "Included were the first A350 freighter orders")
note("restructuring", AR21, "Restructuring: about €0.2 billion of the provision was released in 2021 (annual report 2021).", "around € 0.2 billion of provision release related to the restructuring plan")
note("sanctions", C122, "Sanctions on Russia: €0.2 billion charged in Q1 2022; two aircraft booked as sold in December 2021 could not be handed over (first-quarter 2022 release).",
     "se registraron -0.2 mil millones de euros derivados del impacto de las sanciones internacionales contra Rusia", "cuya transferencia no fue posible debido a las sanciones internacionales en vigor")
note("a320", C122, "A320 family: 75 aircraft a month are planned for 2025, after 65 in the summer of 2023; the A321XLR is to enter service in early 2024 instead of the end of 2023 (first-quarter 2022 release).",
     "conseguir una tasa mensual de producción de 75 aviones en 2025", "inicialmente planificada para finales de 2023, está prevista ahora para principios de 2024")
note("a400m", C222, "A400M: €218 million charged in the first half of 2022, mainly for inflation in the launch contract (first-half 2022 release).", "-218 millones de euros relacionados con el programa A400M", "la proyección actualizada porla inflación en el contrato de lanzamiento")
note("a320", C222, "A320 family: 65 aircraft a month are now planned for early 2024, about six months later than before, because of the supply chain; 75 in 2025 stays the aim (first-half 2022 release).",
     "apunta ahora a una tasa mensual de 65 a principios de 2024, unos seis meses más tarde de lo que se había planificado")
note("space", C222, "Space: the delay of the Ariane 6 launcher led to an impairment in the first half of 2022 (first-half 2022 release).", "el deterioro asociado al retraso del lanzador Ariane 6")
note("a320", C424, "A320 family: 75 aircraft a month are planned for 2027 (full-year 2024 release).", "The A320 Family programme continues to ramp up towards a rate of 75 aircraft per month in 2027.")
note("a350", C424, "A350: 12 aircraft a month are planned for 2028; the freighter is now expected in the second half of 2027, and supplies, notably from Spirit AeroSystems, hold back the A350 and A220 (full-year 2024 release).",
     "the Company continues to target rate 12 in 2028 and is adjusting the entry-into-service of the A350 freighter variant which is now expected in H2 2027", "Specific supply chain challenges, notably with Spirit AeroSystems")
note("space", C424, "Space: €1.3 billion charged on space programmes in 2024, €0.3 billion of it in Q4, inside adjusted EBIT (full-year 2024 release).", "reflecting charges of € 1.3 billion in Space programmes, including € 0.3 billion in the fourth quarter")
note("a400m", C424, "A400M: €121 million charged in 2024 (full-year 2024 release).", "a net charge of € 121 million recorded")
note("suppliers", AR24, "Spirit AeroSystems: under a binding term sheet of 30 June 2024 Airbus may take over the plants that work for it, for a nominal US$1.00 and a payment to it of US$559 million (annual report 2024).",
     "On 30 June 2024, the Company entered into a binding term sheet agreement with Spirit AeroSystems", "The Company will be compensated by payment of US$ 559 million from Spirit AeroSystems, for a nominal consideration of US$ 1.00")
note("accounting", AR24, "Accounting: from 2024 free cash flow leaves out mergers and acquisitions, so 2023's figure before customer financing is €4,532 million (annual report 2024).",
     "Going forward, Mergers and Acquisitions transactions will be excluded from this definition. This applies from 1 January 2024 onwards.", "FCF before Customer Financing (1) 4,463 4,532")
note("restructuring", C125, "Restructuring: €105 million charged in Q1 2025 for job cuts at Airbus Defence and Space (first-quarter 2025 release).", "€ -105 million related to the Airbus Defence and Space workforce adaptation plan")
note("tariffs", C125, "Tariffs: the 2025 outlook leaves out their effect (first-quarter 2025 release).", "the Company excludes the impact of tariffs on its business")
note("suppliers", HR25, "Spirit AeroSystems: the definitive agreement of 28 April 2025 gives Airbus the plants that work for it and a payment of US$439 million; closing is planned for Q4 2025 (half-year report 2025).",
     "On 28 April 2025, the Company entered into a definitive agreement with Spirit AeroSystems", "Airbus will be compensated by payment of US$ 439 million from Spirit AeroSystems", "planned in the fourth quarter 2025")
note("tariffs", C225, "Tariffs: the European Union and the United States have agreed to return to zero tariffs for civil aircraft; the 2025 outlook still leaves tariffs out (first-half 2025 release).",
     "political agreement between the EU and the US to revert to a zero-tariff approach for civil aircraft")
note("a330", C225, "A330: five aircraft a month are planned for 2029, after four now (first-half 2025 release).", "the Company now targets rate 5 in 2029")
note("a320", C225, "A320 family: 75 aircraft a month are planned for 2027; missing engines hold back deliveries (first-half 2025 release).", "ramp up towards a rate of 75 aircraft per month in 2027", "deliveries are backloaded as we face persistent engine supply issues on the A320 programme")
note("buyback", CB25, "Share buyback: up to 4,140,000 shares by 16 January 2026 for employee plans (release of 2025-09-08).", "ending 16 January 2026 for up to a maximum number of 4,140,000 shares")
note("tariffs", C325, "Tariffs: the 2025 outlook now takes in the tariffs that apply (nine-month 2025 release).", "The Company’s 2025 guidance now includes the impact of currently applicable tariffs.")
note("portfolio", C325, "Portfolio: Airbus, Leonardo and Thales plan to put their space activities into one company, which could start in 2027 (nine-month 2025 release).",
     "Memorandum of Understanding aimed at combining their respective space activities into a new company", "It could be operational in 2027")
note("a320", DEL, "A320 family: a supplier's quality problem with fuselage panels delays deliveries (release of 2025-12-03).", "a recent supplier quality issue on fuselage panels impacting its A320 Family delivery flow")
note("a320", C425, "A320 family: 70 to 75 aircraft a month are now expected by the end of 2027, as Pratt & Whitney does not commit to the engines ordered (full-year 2025 release).",
     "the Company now expects to reach a rate of between 70 and 75 aircraft a month by the end of 2027", "failure to commit to the number of engines ordered by Airbus")
note("a400m", C425, "A400M: €73 million charged in Q4 2025; a contract amendment advances seven deliveries for France and Spain (full-year 2025 release).", "€ -73 million related to the A400M, recorded in Q4;", "to advance seven deliveries for France and Spain")
note("suppliers", AR25, "Spirit AeroSystems: Airbus completed the purchase of the plants that work for it on 8 December 2025 (annual report 2025).", "On 8 December 2025, after having received all required regulatory approvals, the Company completed the acquisition of certain Spirit AeroSystems, Inc. businesses")
note("management", AGM, "Management: Amparo Moraleda is to follow René Obermann as chair of the board on 1 October 2026 (release of 2026-04-14).", "Effective 1 October 2026, René Obermann will step down from his position as Chair of the Board.", "Amparo Moraleda has been designated by the Board to succeed him")
note("targets", MID, "Targets: adjusted EBIT of €12 billion to €13 billion in 2029, at US$1.22 to the euro (release of 2026-07-21, after the close).", "it targets between € 12 billion and 13 billion of EBIT Adjusted in 2029. This assumes a €/$ exchange rate of 1.22 Euro / USD.")
note("buyback", MID, "Share buyback: the board has approved up to €5 billion over three years (release of 2026-07-21, after the close).", "The Airbus Board of Directors has approved a share buyback programme of € 5 billion over three years.", capital="a share buyback of up to €5 billion over three years approved")
note("restructuring", C226, "Restructuring: €60 million of the provision for job cuts at Airbus Defence and Space was released in the first half of 2026 (first-half 2026 release).", "€ +60 million related to the Airbus Defence and Space workforce adaptation plan")
note("suppliers", C326, "Spirit AeroSystems: taking in the plants bought cost €235 million in the nine months of 2026, outside adjusted EBIT (nine-month 2026 release).", "€ -235 million related to the integration of the former Spirit AeroSystems work packages")
note("buyback", BUY, "Share buyback: up to €5 billion by 31 July 2029, the shares to be cancelled; a first tranche of up to €800 million runs from 9 November to 23 December 2026 (release of 2026-11-09, registered 2026-11-10).",
     "for a total amount of up to € 5 billion", "Airbus intends to cancel the shares acquired through the programme.", "up to a maximum amount of € 800 million", capital="a share buyback of up to €5 billion by July 2029 under way")
quote(CB26, "up to a maximum number of 4,100,000 shares")         # for employee plans, beside the programme of €5 billion: no note of its own
F["notes"] = BASE["notes"] + sorted((n for n in F["notes"] if n["published"] >= FIRST), key=lambda n: n["published"])      # the builder takes the last of each kind

# every document of the range is searched for the words of each theme; the hits allowed are the ones read below
WORDS = {"CLOUD": r"\bcloud\b|\bnubes?\b", "ECOMMERCE": r"e-commerce|comercio electr", "STREAMING": r"streaming|cord.cutting", "EV": r"electric (?:vehicle|car)s?|vehículos? eléctric|coches? eléctric|\bEVs?\b", "CRYPTO": r"crypto(?!graph)|cripto|bitcoin|blockchain",
         "GENAI": r"generative|artificial intelligence|inteligencia artificial|language model|ChatGPT", "GLP1": r"\bGLP|obesity|semaglutide|weight.loss"}
ANNUAL = tuple(YF.values())
HITS = {th: {f for f in DOCS if re.search(p, text(f), re.I)} for th, p in WORDS.items()}
assert HITS["STREAMING"] == HITS["GLP1"] == set() and HITS["CLOUD"] <= set(ANNUAL) and HITS["ECOMMERCE"] <= set(ANNUAL) and HITS["GENAI"] <= set(ANNUAL), HITS
assert HITS["EV"] == {AR21, AR22, AR23} and HITS["CRYPTO"] == {AR24, AR25}, HITS
quote(AR21, "greater use of cloud services, mobile devices")
quote(AR21, "the impact of e-commerce on air cargo volumes")
quote(AR21, "It aims to lead the way in the decarbonisation of the aerospace industry")
quote(AR21, "the fully electric vehicle is equipped with fixed wings")
quote(AR22, "to encourage the use of electric cars, and Company car policy has evolved")
quote(AR24, "including crypto and key management systems")
quote(AR24, "The Company has made AI a central focus. The initial success of the Company’s generative AI initiatives has spurred exploration across all businesses")
quote(AR25, "The Company has made Artificial Intelligence (AI) a central focus. The initial success of the Company’s generative AI initiatives has spurred exploration across all businesses")
quote(AR23, "With the emergence of generative AI and the rapid growth of potential use cases across the Company, a dedicated task force has been launched")
quote(AR24, "E-commerce growth is expected to continue to be a strong driving force and to take an increasing share of the air cargo market.")
quote(AR24, "orchestrated by a multi-domain combat cloud")
CLO, ECO = "CLOUD to on-premise hardware, storage and databases, and its {} report names cloud {}", "ECOMMERCE to physical retail, malls and distribution, and its {} report names e-commerce only {}"
for th, f, t in (("CLOUD", AR21, CLO.format(2021, "services only as a risk to its own IT systems")), ("ECOMMERCE", AR21, ECO.format(2021, "for its effect on air cargo volumes")),
                 ("ENERGY_TRANSITION", AR21, "ENERGY_TRANSITION to oil, gas and coal reserves and refining; its 2021 report names the decarbonisation of aviation as its own purpose, not as a loss of demand"),
                 ("EV", AR21, "EV to makers of combustion-engine vehicles, their suppliers and fuel retail, and its 2021 report uses the words electric vehicle only for an aircraft of its own"),
                 ("CLOUD", AR24, CLO.format(2024, "computing only as a skill of its staff and as part of its defence systems")), ("ECOMMERCE", AR24, ECO.format(2024, "as a source of demand for air cargo")),
                 ("CRYPTO", AR24, "CRYPTO to payment networks, banks and exchanges, and its 2024 report uses the word only for encryption in its defence products"),
                 ("GENAI", AR23, "GENAI to software, IT services, information and education, and its 2023 report names generative AI only as a tool for its own work"),
                 ("GENAI", AR24, "GENAI to software, IT services, information and education, and its 2024 report names generative AI only as a tool for its own work"),
                 ("GENAI", AR25, "GENAI to software, IT services, information and education, and its 2025 report names generative AI only as a tool for its own work"),
                 ("GLP1", AR23, "GLP1 to food, beverages and medical devices, and its 2023 report names no such drug"),
                 ("GLP1", AR24, "GLP1 to food, beverages and medical devices, and its 2024 report names no such drug"),
                 ("GLP1", AR25, "GLP1 to food, beverages and medical devices, and its 2025 report names no such drug"),
                 ("CLOUD", AR25, CLO.format(2025, "computing only as a skill of its staff and as part of its defence systems")), ("ECOMMERCE", AR25, ECO.format(2025, "as a source of demand for air cargo")),
                 ("CRYPTO", AR25, "CRYPTO to payment networks, banks and exchanges, and its 2025 report uses the word only for encryption in its defence products")):
    F["theme_reads"].append({"theme": th, "published": PUB[f], "source": SID[f], "applies": False, "text": t})

# ══════════════════════════════════════════════════════════════════
# 6. The price basis: closing prices the annual reports print
# ══════════════════════════════════════════════════════════════════
POINTS, NEAR = [], []
for f, day, v, q_ in ((AR21, "2021-12-31", 112.36, "to close at € 112.36, up +25%."), (AR21, "2021-09-01", 118.00, "its highest closing point for 2021 at € 118.00 on the 1st September"),
                      (AR22, "2022-12-30", 111.02, "closed at € 111.02, down -1.2%."), (AR23, "2023-12-29", 139.78, "€ 139.78 as of 29 December 2023"), (AR24, "2024-12-31", 154.78, "€ 154.78 as of 31 December 2024"),
                      (AR25, "2025-12-31", 198.40, "closing the year at €198.40"), (AR25, "2025-11-03", 214.15, "a new record high on 3 November (closing price €214.15)")):
    quote(f, q_)
    assert abs(CLOSE[day] - v) < 0.0051, (day, v, CLOSE[day])
    POINTS.append({"day": day, "field": "close", "value": v, "published": PUB[f]})
quote(AR24, "a new record high recorded on March 27th (closing price €170.55)")      # neither that day's close in the series nor its low
NEAR.append({"day": "2024-03-27", "printed": 170.55, "series": round(CLOSE["2024-03-27"], 2)})

# ══════════════════════════════════════════════════════════════════
# 7. The stretches without a model: a release was out, and no permitted source holds it
# ══════════════════════════════════════════════════════════════════
F["refused"] = [
    {"from": "2022-02-17", "before": "2022-02-23", "why": "the full-year 2021 results were released on 2022-02-17; the AFM's register gives their title and hour but no file, the CNMV's does not list them, and the annual report was registered on 2022-02-23",
     "reopens": "the full-year 2021 results release"},
    {"from": "2022-10-28", "before": "2023-02-28", "why": "the nine-month 2022 results were released on 2022-10-28; the AFM's register gives their title and hour but no file, and the CNMV's does not list them", "reopens": "the nine-month 2022 results release"},
    {"from": "2023-02-28", "before": "2024-02-15", "why": "the annual report 2022 gives the year but not its last quarter, which needs the nine-month 2022 or the full-year 2022 release; from May 2023 on the releases of 2023 are missing too "
     "(accounts for the first quarter of 2023 were registered on 2023-07-05, without deliveries or free cash flow before customer financing)", "reopens": "the full-year 2022 results release, and the releases for the first quarter, first half and nine months of 2023"},
    {"from": "2024-02-15", "before": "2025-02-20", "why": "the annual report 2023 gives the year but not its last quarter, which needs the nine-month 2023 or the full-year 2023 release; from April 2024 on the releases of 2024 are missing too "
     "(the half-year report 2024 gives no second quarter)", "reopens": "the full-year 2023 results release, and the releases for the first quarter, first half and nine months of 2024"}]

for k in LISTS:
    assert [x for x in F[k] if x["published"] < FIRST] == BASE[k], (k, "an earlier fact changed")
    assert all(x["published"] <= CUT for x in F[k]), k
    F[k] = BASE[k] + sorted(F[k][len(BASE[k]):], key=lambda x: x["published"])
assert {k: v for k, v in F["sources"].items() if k in BASE["sources"]} == BASE["sources"]
F["price_points_2022_2026"] = POINTS
F["record_2022_2026"] = {"deliveries_cumulative": {f"{y}-Q{q}": int(v) for (y, q), v in sorted(CUM.items()) if (y, q) > (2021, 3)}, "price_points_near": NEAR, "eps_as_reported": {str(y): v[0] for y, v in EPS.items()},
                         "ebit_adjusted_m": {str(y): v for y, v in ADJ.items()}, "net_adjustments_m": {str(y): v for y, v in NETADJ.items()}, "average_shares_m": {str(y): v[0] for y, v in CNT.items()}}
F["_doc_2022_2026"] = "2022-2026 appended by retro/generators/air/gen_air_2022.py (retro/README.md, 'AIR 2022-2026'). Do not edit by hand."
out = dump(F)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_air_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if os.environ.get("TABLE"):
    for k, v in TABLE.items():
        print(k, *v)
print(OUT, len(F["prints"]), "prints", len(F["guides"]), "outlooks", len(F["notes"]), "notes", n, "strings")
