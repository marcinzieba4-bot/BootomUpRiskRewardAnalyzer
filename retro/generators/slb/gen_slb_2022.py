#!/usr/bin/env python3
"""
Extend retro/facts/SLB.json (Schlumberger Limited, SLB Limited from October 2025, NYSE: SLB, CIK 87347) with 2022-2026, asserting every
2008-2021 fact unchanged (retro/README.md, "SLB 2022-2026"). The readers (row(), need(), num(), prices()) are gen_slb.py's own and the
functions between them and the prints gen_slb_2018.py's, each taken from its source.

    python3 retro/tools/edgar.py index 87347 DIR
    python3 retro/tools/edgar.py fetch 87347 DIR --from 2022-01-01 --to 2026-12-22 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/slb/gen_slb_2022.py DIR       # -> retro/facts/SLB.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_slb_2018.py writes. To rebuild
from nothing, run gen_slb.py, gen_slb_2010.py, gen_slb_2014.py, gen_slb_2018.py, then this file. Every figure is read from its own row by label.
Asserted: in each reconciliation reported income plus the listed items is income before charges, and the reported side is the statement's; the
charges and gains named in a print's note add to that difference; each year-ago quarter equals that quarter's own release; the Divisions and the
areas add to revenue and to the pretax segment operating income the release states; the quarters add to the year; each full year agrees between
the release and the 10-K. Only filings dated to 2026-12-22 are read.

Segments. Four Divisions to the Q2 2025 release. From the Q3 2025 one Digital stands alone and 'All Other' holds the asset performance contracts,
the data center business and the carbon capture venture. Both sets add to revenue and to one pretax segment operating income, so the signals keep
their meaning; each release restates its own year-ago side. The FY2021 10-K is the first without the five-year table: each 10-K gives the three
years of its income statement, and earlier years keep the last 10-K that reported them.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_slb.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_slb.py (constants)", "exec"))
RANGE_START, RANGE_END = "2022-01-01", "2026-12-22"
BASE_SHA = "1ac6d259c9244f55327bac62fd582707ab040accf46dfbb98b500c0bf24d6084"

R1 = "results (8-K, exhibit 99)"
HIST = "history vintage: the three years of its income statement; the business and risk sentences"
SRC = {
    "SL109": ("0001193125-22-014338", "eightk", f"Q4 and full-year 2021 {R1}", "the Q4 2021 print and the 2021 figures"),
    "SL110": ("0001564590-22-002421", "tenk", "FY2021 Form 10-K", f"the FY2021 {HIST}"),
    "SL111": ("0001193125-22-068948", "eightk", "Update on the first quarter of 2022 at a conference (8-K)", "the outlook for the first quarter of 2022, in words"),
    "SL112": ("0001193125-22-114105", "eightk", f"Q1 2022 {R1}", "the Q1 2022 print and the $0.175 dividend"),
    "SL113": ("0001193125-22-199614", "eightk", f"Q2 2022 {R1}", "the Q2 2022 print"),
    "SL114": ("0001193125-22-266331", "eightk", f"Q3 2022 {R1}", "the Q3 2022 print"),
    "SL115": ("0001193125-22-276963", "eightk", "Capital allocation plans announced at the investor conference (8-K)", "the intended dividend increase and repurchases, in words"),
    "SL116": ("0001193125-23-011445", "eightk", f"Q4 and full-year 2022 {R1}", "the Q4 2022 print, the 2022 figures and the $0.25 dividend"),
    "SL117": ("0001564590-23-000762", "tenk", "FY2022 Form 10-K", f"the FY2022 {HIST}"),
    "SL118": ("0001193125-23-109226", "eightk", f"Q1 2023 {R1}", "the Q1 2023 print"),
    "SL119": ("0001193125-23-190924", "eightk", f"Q2 2023 {R1}", "the Q2 2023 print"),
    "SL120": ("0001193125-23-259572", "eightk", f"Q3 2023 {R1}", "the Q3 2023 print"),
    "SL121": ("0001193125-24-010748", "eightk", f"Q4 and full-year 2023 {R1}", "the Q4 2023 print, the 2023 figures and the $0.275 dividend"),
    "SL122": ("0000950170-24-006884", "tenk", "FY2023 Form 10-K", f"the FY2023 {HIST}"),
    "SL123": ("0001193125-24-019756", "eightk", "Statement on Saudi Aramco's production capacity decision (8-K)", "the statement on Saudi Arabia, in words"),
    "SL124": ("0001193125-24-084191", "eightk", "Agreement to acquire ChampionX (8-K)", "the terms of the ChampionX agreement, in words"),
    "SL125": ("0001193125-24-101633", "eightk", f"Q1 2024 {R1}", "the Q1 2024 print"),
    "SL126": ("0001193125-24-181280", "eightk", f"Q2 2024 {R1}", "the Q2 2024 print"),
    "SL127": ("0001193125-24-239201", "eightk", f"Q3 2024 {R1}", "the Q3 2024 print"),
    "SL128": ("0001193125-25-008046", "eightk", f"Q4 and full-year 2024 {R1}", "the Q4 2024 print, the 2024 figures and the $0.285 dividend"),
    "SL129": ("0000950170-25-007638", "tenk", "FY2024 Form 10-K", f"the FY2024 {HIST}"),
    "SL130": ("0001193125-25-094916", "eightk", f"Q1 2025 {R1}", "the Q1 2025 print"),
    "SL131": ("0001193125-25-145388", "eightk", "Update on the second quarter of 2025 at a conference (8-K)", "the outlook for the second quarter of 2025, in words"),
    "SL132": ("0001193125-25-160817", "eightk", f"Q2 2025 {R1}", "the Q2 2025 print and the closing of the ChampionX acquisition"),
    "SL133": ("0001193125-25-233662", "eightk", "Amendment of the Articles of Incorporation (8-K)", "the change of name to SLB Limited (SLB N.V.)"),
    "SL134": ("0001193125-25-241946", "eightk", f"Q3 2025 {R1}", "the Q3 2025 print, with Digital reported apart"),
    "SL135": ("0001193125-26-020133", "eightk", f"Q4 and full-year 2025 {R1}", "the Q4 2025 print, the 2025 figures and the $0.295 dividend"),
    "SL136": ("0001193125-26-021017", "tenk", "FY2025 Form 10-K", f"the FY2025 {HIST}"),
    "SL137": ("0001193125-26-101131", "eightk", "Update on Middle East operations and the first quarter of 2026 (8-K)", "the outlook for the first quarter of 2026, in words"),
    "SL138": ("0001193125-26-174940", "eightk", f"Q1 2026 {R1}", "the Q1 2026 print"),
    "SL139": ("0001193125-26-315068", "eightk", f"Q2 2026 {R1}", "the Q2 2026 print"),
    "SL140": ("0001193125-26-375358", "eightk", "Agreement to acquire Kelvion (8-K)", "the terms of the Kelvion agreement, in words"),
    "SL141": ("0001193125-26-429435", "eightk", f"Q3 2026 {R1}", "the Q3 2026 print"),
}
_readers = _part("FILE, TXT, ROWS, CHECK", "PX = prices()")
_readers = _readers.replace('"eightk": "EX-99.1__*" if doc == "main"', '"eightk": "8-K__*" if doc == "8k" else "EX-99__*" if doc == "main"')
exec(compile(_readers, "gen_slb.py (readers)", "exec"))
_num, _is = num, is_num
tidy = lambda c: re.sub(r"(?<=\d) (?=\.\d)", "", c)      # '2 .93': a number the filing's own markup splits before the decimal point
is_num = lambda c: _is(tidy(c))
num = lambda c: -_num(tidy(c).replace(")", "")) if ")" in c and "(" not in c else _num(tidy(c))      # '($ | 10)': the sign's cell is split from the number's
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_slb_2018.py's sheet"

RENAMED = "SL133"
ACCEPTED, NAME = {}, "Schlumberger Limited"
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    ACCEPTED[sid] = t.date()
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END
    NAME = "SLB Limited" if sid == RENAMED else NAME
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"{NAME}, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/87347/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
whole = lambda v: float(math.floor(v + 0.5))

# sentence(), allrows(), before() and nrows() are gen_slb_2018.py's, with the labels of the new name
_s18 = open(os.path.join(HERE, "gen_slb_2018.py"), encoding="utf-8").read()
exec(compile(_part("def sentence(sid, start", "WHO = r", _s18), "gen_slb_2018.py (sentence, allrows)", "exec"))
WHO = r"(?i)(?:(?:Schlumberger|SLB) net (?:income|loss)|Net income attributable to SLB)"
BEFORE = WHO + r", excluding charges & credits"
REPORTED = WHO + r" \(GAAP basis\)"
exec(compile(_part("def before(sid, reported", "# ── prints ──", _s18), "gen_slb_2018.py (before, nrows)", "exec"))

# ── prints ──
PD = r"^Periods Ended|^Condensed Consolidated Statement of Income$"      # the 2026 releases head the statement with years only
REV, SHR = "Revenue", "Average shares outstanding assuming dilution"
PTX = r"(?i)(?:Income|Income \(loss\)) before taxes ?(?:\(\d ?\))?"
GEPS = r"(?i)Diluted (?:earnings|earnings \(loss\)) per ?share of (?:Schlumberger|SLB) ?(?:\(\d ?\))?"
AREA_ROWS = (r"Latin America", r"Europe/CIS/Africa|Europe & Africa\*?", r"Middle East & Asia", r"Other|Eliminations & other")
DIVISIONS = ("Digital & Integration", "Reservoir Performance", "Well Construction", "Production Systems")      # to the Q2 2025 release
DIVISIONS_25 = ("Digital", "Reservoir Performance", "Well Construction", "Production Systems", "All Other")      # from the Q3 2025 release
REST = "Eliminations & other"
LABEL = {"Production Systems": r"Production(?: Systems)?", "All Other": r"All [Oo]ther"}      # the Q3 2025 release's segment table prints 'Production' and 'All other'
lab = lambda n: LABEL.get(n, re.escape(n))
EPS_ROW = r"Diluted EPS, excluding charges (?:and|&) credits\*{0,2}"
LIB = "a ${}M pretax gain on the sale of Liberty shares"
MI = "${}M of pretax merger and integration costs"
Q320 = "$350M of pretax charges (facility exits, workforce reductions and other items)"
Q420 = "a $104M pretax gain on the sale of OneStim, a $39M pretax gain on marketable securities and $62M of other pretax charges"
Q321 = "a $47M pretax gain on marketable securities"
Q421 = LIB.format(28) + " and $10M of pretax costs on the early repayment of bonds"
Q122 = LIB.format(26)
Q222 = LIB.format(216) + " and a $43M pretax gain on the sale of real estate"
Q422 = "a $107M pretax gain on the investment in ADC, " + LIB.format(84) + ", a $11M pretax gain on the repurchase of bonds and a $139M pretax loss on Blue Chip Swap transactions"
Q123 = LIB.format(36)
Q423 = MI.format(56) + " and a $90M pretax loss on the devaluation in Argentina"
Q124 = MI.format(25)
Q224 = "$111M of pretax charges for a cost-out program and " + MI.format(31)
Q324 = "$65M of pretax restructuring charges and " + MI.format(47)
Q424 = "$162M of pretax asset impairments, " + MI.format(63) + ", $61M of pretax charges for workforce reductions and a $24M pretax gain on the sale of an investment"
Q125 = "$158M of pretax restructuring charges and " + MI.format(48)
Q225 = "a $69M pretax impairment of an equity method investment, $66M of pretax charges for workforce reductions, " + MI.format(35) + " and a $149M pretax gain on the sale of the Palliser project"
Q325 = ("$318M of pretax charges (the inventory step-up, professional fees, employee benefits and other costs of the ChampionX acquisition, workforce reductions and an impairment of an "
        "equity-method investment)")
Q425 = ("$561M of pretax charges (a goodwill impairment, workforce reductions, the ChampionX inventory step-up, merger and integration, restructuring) and the reversal of a valuation allowance on "
        "deferred taxes")
Q126 = MI.format(41)
Q226 = MI.format(69)
Q326 = "a $187M pretax pension settlement charge and " + MI.format(55)
B = lambda q, note: f"{q}before {note}"
# quarter: source, items in the quarter, items a year before, the outlook sentence's first words
PRINTS = [
    ("Q4 2021", "SL109", B("", Q421), B("Q4 2020 ", Q420), "We believe this will result in a material step up in industry capital spending"),
    ("Q1 2022", "SL112", B("", Q122), "", "With this backdrop and despite the uncertainty linked to Russia"),
    ("Q2 2022", "SL113", B("", Q222), "", "As a result of this performance and based on our updated outlook for the remainder of the year"),
    ("Q3 2022", "SL114", "", B("Q3 2021 ", Q321), "As we close the year, we expect"),
    ("Q4 2022", "SL116", B("", Q422), B("Q4 2021 ", Q421), "We expect another year of very strong growth and margin expansion"),
    ("Q1 2023", "SL118", B("", Q123), B("Q1 2022 ", Q122), "Looking ahead to the second quarter, we expect strong growth"),
    ("Q2 2023", "SL119", "", B("Q2 2022 ", Q222), "As international spending builds further momentum in the second half of 2023"),
    ("Q3 2023", "SL120", "", "", "In the fourth quarter, we expect continued sequential revenue growth"),
    ("Q4 2023", "SL121", B("", Q423), B("Q4 2022 ", Q422), "In 2024, we will experience another year of strong growth"),
    ("Q1 2024", "SL125", B("", Q124), B("Q1 2023 ", Q123), "As a result, we affirm our previous guidance"),
    ("Q2 2024", "SL126", B("", Q224), "", "Looking ahead to the second half of the year, we expect"),
    ("Q3 2024", "SL127", B("", Q324), "", "In this context, we anticipate delivering strong cash flows"),
    ("Q4 2024", "SL128", B("", Q424), B("Q4 2023 ", Q423), "While upstream investment growth will remain subdued in the short term"),
    ("Q1 2025", "SL130", B("", Q125), B("Q1 2024 ", Q124), "The industry may experience a potential shift of priorities"),
    ("Q2 2025", "SL132", B("", Q225), B("Q2 2024 ", Q224), "Looking ahead, assuming commodity prices stay range bound"),
    ("Q3 2025", "SL134", B("", Q325), B("Q3 2024 ", Q324), "In the near term, we foresee revenue growth in the fourth quarter"),
    ("Q4 2025", "SL135", B("", Q425), B("Q4 2024 ", Q424), "As we move through the year, we anticipate that activity will gradually improve"),
    ("Q1 2026", "SL138", B("", Q126), B("Q1 2025 ", Q125), "Absent a prolonged conflict leading to an economic slowdown"),
    ("Q2 2026", "SL139", B("", Q226), B("Q2 2025 ", Q225), "Looking ahead, the combination of improving activity in the Middle East"),
    ("Q3 2026", "SL141", B("", Q326), B("Q3 2025 ", Q325), "Combined with significant activity increases in Venezuela"),
]
DEAL = {"SL109": "Excluding the impact of these divestitures, global fourth-quarter 2021 revenue",
        "SL112": "In addition to ensuring that our operations are compliant with developing sanctions",
        "SL114": "On August 30, 2022, Schlumberger, Aker Solutions, and Subsea 7 announced",
        "SL116": "On October 26, 2022, SLB announced it entered into an agreement to acquire Gyrodata",
        "SL118": "On February 3, 2023, SLB completed the acquisition of Gyrodata",
        "SL120": "On October 2, 2023, SLB, Aker Solutions, and Subsea7 closed",
        "SL121": "Excluding the acquired Aker subsea business, international revenue grew",
        "SL125": "On April 2, 2024, SLB and ChampionX Corporation (NASDAQ: CHX) announced",
        "SL126": "Excluding the impact of this accquisition, SLB’s global second-quarter 2024 revenue",      # the release's own spelling
        "SL127": "Excluding the impact of this acquisition, SLB’s global third-quarter 2024 revenue",
        "SL128": "Excluding the impact of this acquisition, SLB’s full–year 2024 revenue",
        "SL130": "On April 10, 2025, SLB announced that the United Kingdom Competition and Markets Authority",
        "SL132": "On July 16, 2025, SLB completed its acquisition of ChampionX",
        "SL134": "Excluding the impact of this acquisition, SLB’s third-quarter 2025 global revenue",
        "SL135": "Excluding the impact of this acquisition, SLB’s fourth-quarter 2025 global revenue",
        "SL138": "Excluding the impact of this acquisition, SLB’s first-quarter 2026 global revenue",
        "SL139": "Excluding the impact of this acquisition, SLB’s second-quarter 2026 global revenue",
        "SL141": "Excluding the impact of this acquisition, SLB’s third-quarter 2026 global revenue"}
# figures in an outlook that set no field: one-sided bounds (the PEP, UNP, LOW and CAT rule)
EBITDA = "is a one-sided bound on another margin (adjusted EBITDA)"
BOUND = {"SL112": f"'at least 200 basis points higher' {EBITDA}", "SL113": "'full-year revenue of at least $27 billion' is a one-sided bound", "SL127": f"'adjusted EBITDA margin at or above 25%' {EBITDA}"}
amount = lambda s: sum(float(x.replace(",", "")) * (-1 if g else 1) for x, g in re.findall(r"\$([\d,]+)M( pretax gain)?", s))
exec(compile(_part("def deal(sid, start)", "def areas(sid, revs)", _s18), "gen_slb_2018.py (deal)", "exec"))


def areas(sid, revs):
    """The area table whose first and third columns add to the quarter's and the year-ago quarter's revenue: names, [quarter], [year-ago]."""
    R = [[norm(c) for c in l.split(" | ")] for l in ROWS[load(sid)]]
    for i, r in enumerate(R):
        t = R[i - 1:i + 4]
        if i and len(t) == 5 and re.fullmatch(r"North America\*?", t[0][0]) and all(re.fullmatch(p, x[0]) for p, x in zip(AREA_ROWS, t[1:])):
            v = [[num(c) for c in x[1:] if is_num(c)] for x in t]
            if all(len(x) >= 3 for x in v) and abs(sum(x[0] for x in v) - revs[0]) < 2.01 and abs(sum(x[2] for x in v) - revs[1]) < 2.01:
                for l in ROWS[load(sid)][i - 1:i + 4]:
                    need(sid, l)
                return [x[0].rstrip("*") for x in t], [x[0] for x in v], [x[2] for x in v]
    raise SystemExit((sid, "no area table adds to revenue"))


by = {p["quarter"]: p for p in sheet["prints"]}
out = []
for qn, sid, now, ago, outlook in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    names = DIVISIONS_25 if pub(sid) > "2025-10-01" else DIVISIONS
    rev, cg, pt = row(sid, REV, 2, PD), row(sid, r"Cost of revenue ?(?:\(\d\))*", 2, PD), row(sid, PTX, 2, PD)
    e, _, e0 = row(sid, EPS_ROW, 3, r"^Three Months Ended")[:3]
    ge = row(sid, GEPS, 2, PD)
    ptx = [pt[0], pt[1]]
    for i, (note, x) in enumerate(((now, e), (ago, e0))):
        if not note:
            if i:                                    # the year-ago items, if any, must be named; the quarter's own release names them
                assert not by[f"Q{q} {fy - 1}"]["charges_note"].startswith("before"), qn
            assert ge[i] == x, (qn, i, ge, x, "no charges noted, and the reported EPS differs")
            continue
        b = before(sid, pt[i], x)
        assert b[3] == ge[i], (qn, i, "reported EPS", b, ge)
        assert abs((b[0] - pt[i]) - amount(note)) <= 1.51, (qn, "the note's charges", b[0] - pt[i], amount(note))
        ptx[i] = b[0]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cg[0], "cogs_prior_m": cg[1], "ptx_m": ptx[0], "ptx_prior_m": ptx[1], "pt_gaap_m": pt[0], "pt_gaap_prior_m": pt[1]}
    seg = []
    for n in names + (REST,):                        # this quarter, the quarter before and the year-ago one: revenue and pretax income of each
        i, line, v = nrows(sid, lab(n), 6)[0]
        need(sid, line)
        seg.append(v)
    i0 = i
    ofs, ofi = [sum(v[c] for v in seg) for c in (0, 4)], [sum(v[c] for v in seg) for c in (1, 5)]
    po = next(v for j, line, v in allrows(sid, r"Pretax segment operating income", 3) if j > i0)      # the release's own total
    assert abs(po[0] - ofi[0]) < 2.01 and abs(po[2] - ofi[1]) < 2.01, (qn, "pretax operating income", po, ofi)
    assert abs(ofs[0] - rev[0]) < 2.01 and abs(ofs[1] - rev[1]) < 2.01, (qn, "the groups and revenue", ofs, rev)
    an, a_, a0 = areas(sid, rev)
    na, nap_, inp_ = a_[0], a0[0], ofs[1] - a0[0]
    y = by[f"Q{q} {fy - 1}"]                         # each year-ago quarter is that quarter's own release
    assert abs(y["raw"]["rev_m"] - rev[1]) <= 1.01 and abs(y["raw"]["ptx_m"] - ptx[1]) <= 1.51 and y["eps_q"] == e0, (qn, y["raw"]["ptx_m"], ptx[1], y["eps_q"], e0)
    if abs(y["raw"]["na_m"] - nap_) > 1.01 or abs(y["raw"]["ofs_inc_m"] - ofi[1]) > 2.01:
        print(qn, "year-ago North America or operating income differs from its own release:", y["raw"]["na_m"], nap_, y["raw"]["ofs_inc_m"], ofi[1])
    raw.update({"ofs_m": ofs[0], "ofs_prior_m": ofs[1], "ofs_inc_m": ofi[0], "ofs_inc_prior_m": ofi[1], "na_m": na, "na_prior_m": nap_, "intl_prior_m": round(inp_, 1)})
    nap, intl = whole((na / nap_ - 1) * 100), ((ofs[0] - na) / inp_ - 1) * 100
    areas_note = ", ".join(f"{n} ${x:,.0f}M" for n, x in zip(an[1:4], a_[1:]))
    seg_note = ", ".join(f"{n} ${v[0]:,.0f}M" for n, v in zip(names, seg))
    gm = lambda r_, c_: (r_ - c_) / r_ * 100
    qe = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}[q]
    i, ndl, nd = allrows(sid, r"Net Debt ?\(1\)", 1)[0]
    need(sid, ndl)
    cx = [l for l in ROWS[load(sid)] if re.match(r"Capital investment \(", l) and re.search(r"\$[\d.]+ (?:to \$[\d.]+ )?billion", l)]
    capex = need(sid, re.match(r".*?\.(?= [A-Z]|$)", norm(cx[0]))[0])
    buy = [m[0] for l in ROWS[load(sid)] for m in [re.search(r"(?:During the quarter|For the full year of \d{4}), SLB repurchased .{0,60}?shares of its common stock.{0,60}? for a total purchase price of \$[\d.,]+ (?:million|billion)", norm(l))] if m]
    if sid == "SL130":                               # the accelerated program: no sentence of the usual form
        buy = [re.search(r"The ASR was completed on April 7, 2025, and SLB received a total of 56\.8 million shares of its common stock", TXT[load(sid)])[0]]
    buy = need(sid, buy[0]) if buy else ""
    if not buy:
        print(qn, "no share repurchase named")
        assert not re.search(r"repurchased (?:approximately )?[\d.]+ million shares", TXT[load(sid)]), qn
    d_ = ACCEPTED[sid]
    need(sid, f"{d_:%B} {d_.day}, {d_.year}")
    assert "before the open" in SOURCES[sid]["filed"]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SOURCES[sid]["filed"],
         "raw": raw, "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), "na_pct": nap, "intl_pct": whole(intl),
         "gross_margin": round(gm(rev[0], cg[0]), 2), "gross_margin_bp": round((gm(rev[0], cg[0]) - gm(rev[1], cg[1])) * 100 + 0.0, 1),
         "pretax_margin": round(ptx[0] / rev[0] * 100, 2), "pretax_margin_bp": round((ptx[0] / rev[0] - ptx[1] / rev[1]) * 1e4 + 0.0, 1),
         "ofs_margin": round(ofi[0] / ofs[0] * 100, 2), "ofs_margin_bp": round((ofi[0] / ofs[0] - ofi[1] / ofs[1]) * 1e4 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "charges_note": "; ".join(x for x in (now, ago) if x) or "no charges or credits in either quarter",
         "na_quote": "", "areas_note": areas_note, "diluted_shares_m": row(sid, SHR, 1, PD)[0], "net_debt_m": -nd[0], "net_debt_date": f"{qe}, {fy}",
         "capex_quote": capex, "outlook": need(sid, re.split(r",?”", sentence(sid, outlook))[0]), "buyback_quote": buy, "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)",
         "segments_note": seg_note}
    if sid in BOUND:
        need(sid, BOUND[sid].split("'")[1])
        p["bound_note"] = BOUND[sid]
    if sid in DEAL:
        p["deal_note"] = deal(sid, DEAL[sid])
    if q == 4:
        y1, y0 = row(sid, REV, 4, PD)[2:]
        gy, eg = row(sid, PTX, 4, PD)[2:], row(sid, GEPS, 4, PD)[2:]
        en, ep = row(sid, EPS_ROW, 2, "^Twelve Months Ended")
        bp, bt, be, br = before(sid, gy[0], en)
        assert (be, br) == (en, eg[0]) and before(sid, gy[1], ep)[2:] == (ep, eg[1]), (qn, be, br, eg)
        ytd = [x for x in list(by.values()) + [p] if x["fy"] == fy]
        assert len(ytd) == 4 and abs(sum(x["raw"]["rev_m"] for x in ytd) - y1) <= 2.01 and abs(sum(x["raw"]["ptx_m"] for x in ytd) - bp) <= 3.01, (qn, "quarters")
        ya = by[f"Q4 {fy - 1}"]["fy_actual"]
        assert ep == ya["eps_normalized"] and abs(y0 / 1000 - ya["revenue_usd_b"]) < 0.0011, (qn, "the year before")
        # a table for each year, the second and third with six figures to a row
        full = [(t[1][1], [t[1][2][0], t[1][2][1], t[2][2][0], t[2][2][1]], t[2][1]) for t in (nrows(sid, lab(n), 6) for n in names + (REST,))]
        assert abs(sum(v[0] for _, v, _ in full) - y1) < 2.01 and abs(sum(v[2] for _, v, _ in full) - y0) < 2.01, (qn, "the groups and the year")
        for l1, _, l2 in full:
            need(sid, l1), need(sid, l2)
        grp = [[n, v[0], pct(v[2], v[0])] for n, (_, v, _) in zip(names, full)]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en, "eps_gaap": eg[0], "revenue_usd_b": r4(y1 / 1000), "diluted_shares_m": round(row(sid, SHR, 4, PD)[2]),
                          "sales_growth": pct(y0, y1), "pretax_margin": round(bp / y1 * 100, 2),
                          "pretax_margin_note": f"income from continuing operations before taxes, charges and credits, ${bp:,.1f}M on ${y1:,.1f}M of revenue",
                          "tax_rate": r4(bt / bp), "tax_note": f"${bt:,.1f}M on the same income", "groups": grp,
                          "groups_basis": f"FY{fy % 100} revenue by Division, $M ({sid})"}
    by[qn] = p
    out.append(p)
sheet["prints"] += out

# ── dividends: each rate from the release that states the board has approved it (the intention of 2022-11-03 is words) ──
RATES = {"SL112": (0.175, "$0.175 a quarter, approved in April 2022 (it was $0.125)",
                   "On April 21, 2022, Schlumberger’s Board of Directors approved a 40% increase in the quarterly cash dividend from $0.125 per share of outstanding common stock to $0.175 per share"),
         "SL116": (0.25, "$0.25 a quarter, approved in January 2023 (it was $0.175)",
                   "On January 19, 2023, SLB’s Board of Directors approved a 43% increase in SLB’s quarterly cash dividend from $0.175 per share of outstanding common stock to $0.25 per share"),
         "SL121": (0.275, "$0.275 a quarter, approved in January 2024 (it was $0.25)", None),
         "SL128": (0.285, "$0.285 a quarter, approved in January 2025 (it was $0.275)", None),
         "SL135": (0.295, "$0.295 a quarter, approved in January 2026 (it was $0.285)", None)}
rate = sheet["dividends"][-1]["quarterly"]
for _, sid, *_ in PRINTS:
    was = rate
    if sid in RATES:
        rate, note, quote = RATES[sid]
        quote = quote or re.search(r"On January \d+, \d{4}, SLB’s Board of Directors approved a [\d.]+% increase in (?:SLB’s )?quarterly cash dividend from \$[\d.]+ per share of outstanding common stock to \$[\d.]+ per share", TXT[load(sid)])[0]
        assert re.search(rf"from \${was:g}0? per share", quote) and quote.endswith(f"to ${rate:g} per share"), (sid, quote)
        sheet["dividends"].append({"published": pub(sid), "source": sid, "quarterly": rate, "quote": need(sid, quote), "note": note})
    else:
        assert re.search(rf"approved a quarterly cash dividend of \${rate:g} per share".replace("0.", r"0\."), TXT[load(sid)]), (sid, "the dividend")

# ── the change of name: the first filing that says it has taken effect ──
NAMED = "to change the Company’s name from Schlumberger N.V. to “SLB N.V.”, and to permit that “SLB Limited” and “SLB Ltd.” may be used abroad and in transactions with foreign entities, persons or organizations"
need(RENAMED, NAMED, "8k"), need(RENAMED, "became effective on October 7, 2025", "8k"), need(RENAMED, "SLB Limited (SLB N.V.), a Curaçao corporation", "8k")
sheet["company_names"].append({"published": pub(RENAMED), "name": "SLB Limited", "source": RENAMED})

# ── statements between two releases: words, display only ──
for fy, sid, doc, disp in (
        (2022, "SL111", "8-K of 2022-03-08", "Despite these challenges, we expect our first-quarter year-on-year global revenue growth to be in the low-to-mid-teens and our first-quarter pretax segment operating margin "
                                             "to expand by approximately 150 to 200 basis points year-on-year"),
        (2022, "SL115", "8-K of 2022-11-03", "increase SLB’s quarterly cash dividend by 43% to $0.25 per share of outstanding common stock, beginning with the dividend payment in April 2023, as and when declared by SLB’s board of directors"),
        (2024, "SL123", "8-K of 2024-01-31", "Our forecast for significant growth for 2024 in the Kingdom remains intact"),
        (2024, "SL124", "8-K of 2024-04-02", "pursuant to which SLB will acquire ChampionX in an all-stock transaction"),
        (2025, "SL131", "8-K of 2025-06-24", "Barring any impact to activity in the Persian Gulf from the conflict, we still expect second-quarter revenue to be flattish sequentially"),
        (2026, "SL137", "8-K of 2026-03-11", "SLB revenue for the first quarter will be lower than expected, and the company expects to incur additional costs resulting in an impact of approximately 6-9 cents of earnings per diluted share for the first quarter"),
        (2026, "SL140", "8-K of 2026-08-31", "SLB will acquire Kelvion from Apollo-managed funds – the majority owner – and funds advised by Triton, which holds a minority interest, for approximately $3.4 billion in cash and will assume "
                                             "approximately $0.7 billion of debt")):
    sheet["guides"].append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "display": need(sid, disp, "8k")})
    if sid == "SL111":
        sheet["guides"][-1]["bound_note"] = "the margin range is for one quarter's segment margin, not the year's margin"

# ── history vintages: each year from the latest filing that reports it ──
DEMAND = "Demand for our products and services is substantially dependent on the levels of expenditures by our customers"
DOWN = "The oil and gas industry has historically experienced periodic downturns, which have been characterized by diminished demand for our products and services and downward pressure on the prices that we are able to charge."
RESERVES = "Demand for our products and services depends substantially on expenditures by our customers for the exploration, development and production of oil and gas reserves"
GHG = "to limit greenhouse gas emissions or relating to climate change may reduce demand for our products and services"
US = "ur non-US operations accounted for approximately {}% of our consolidated revenue in {}"
RUS = "Russia represented approximately {}% of our worldwide revenue during {}"
GLOBAL = "a global technology company driving energy innovation for a balanced planet"
FOUR = "Digital & Integration, Reservoir Performance, Well Construction and Production Systems"
TRANSITION = "Failure to effectively and timely address the energy transition could adversely affect our"
K = {"SL110": dict(year=2021, rel="SL109", abroad=85, who="Schlumberger", line=FOUR, comp="The principal methods of competition within the energy services industry are technological innovation, quality of service and price differentiation",
                   lead="Schlumberger is a technology company that partners with customers to access energy by providing leading digital solutions and deploying innovative technologies to enable performance and sustainability for the global energy industry.",
                   cloud="Digital technology can move technical workflows from the desktop to the cloud", ai="embedded artificial intelligence or machine learning readily accessible to customers"),
     "SL117": dict(year=2022, rel="SL116", abroad=84, russia=6, who="SLB", line=FOUR, cloud="the adoption of our proprietary cloud offering DELFI", ai="domain-specific application of innovative digital capabilities such as artificial intelligence and machine learning"),
     "SL122": dict(year=2023, rel="SL121", abroad=84, russia=5, who="SLB", line=FOUR, cloud="the adoption of our proprietary cloud offering Delfi™", ai="domain-specific application of innovative digital capabilities, such as artificial intelligence and machine learning"),
     "SL129": dict(year=2024, rel="SL128", abroad=85, russia=4, who="SLB", line=FOUR, cloud="an open, scalable, and secure cloud-based software environment", ai="Many of these services use embedded AI to automate insights and differentiate our service delivery offering"),
     "SL136": dict(year=2025, rel="SL135", abroad=82, russia=4, who="SLB", company="SLB Limited", line="Digital, Reservoir Performance, Well Construction and Production Systems",
                   cloud="SLB’s cloud technologies such as the Delfi™ and Lumi™ platforms", ai="Many of these services use embedded AI to automate insights and differentiate our service delivery offering")}
COMP = "The principal methods of competition within the energy services industry are technological innovation, quality of service, and price differentiation"
fya = {p["fy"]: p["fy_actual"] for p in sheet["prints"] if "fy_actual" in p}
REL = {2019: "SL96", 2020: "SL104", 2021: "SL109", 2022: "SL116", 2023: "SL121", 2024: "SL128", 2025: "SL135"}
ADJ = "before charges and credits, as the company published it"
for sid, c in K.items():
    y, v0, who = c["year"], sheet["history_vintages"][-1], c["who"]
    three = [y - i for i in range(3)]
    ST = r"(?i)^CONSOLIDATED STATEMENT OF INCOME(?: \(LOSS\))?$"
    need(sid, "Item 6. [Reserved].")                 # no five-year table: the income statement's three years
    rv = dict(zip(three, row(sid, "Total Revenue", 3, ST)))
    ge = dict(zip(three, row(sid, r"(?i)Diluted earnings (?:\(loss\) )?per share of (?:Schlumberger|SLB)", 3, ST)))
    shr = dict(zip(three, row(sid, "Assuming dilution", 3, ST)))
    de, ds, eps, rev, sh = {}, {}, {}, {}, {}
    for x in range(y - 9, y + 1):
        s = str(x)
        de[s] = dict(v0["eps_detail"][s]) if s in v0["eps_detail"] else {}
        rev[s] = r4(rv[x] / 1000) if x in rv else v0["revenue_usd_b"][s]
        ds[s] = {"printed_m": shr[x], "source": sid, "times": 1} if x in shr else v0["shares_detail"][s]
        sh[s] = ds[s]["printed_m"] * ds[s]["times"]
        if x in ge:                                  # the latest release that publishes the year before charges and credits
            a = fya[x]
            de[s] = {"printed": a["eps_normalized"], "source": REL[x], "divided_by": 1, "gaap": ge[x], "gaap_source": sid, "basis": ADJ}
            assert abs(a["eps_gaap"] - ge[x]) < 0.0051 and abs(a["revenue_usd_b"] - rev[s]) < 0.0011, (x, y, a["eps_gaap"], ge[x])
        eps[s] = r4(de[s]["printed"] / de[s]["divided_by"])
    a = fya[y]
    assert eps[str(y)] == a["eps_normalized"] and sh[str(y)] == a["diluted_shares_m"], (sid, "the release and the 10-K")
    grp = []
    for n, x, g in a["groups"]:
        need(sid, next(z for z in allrows(sid, lab(n), 2) if z[2][0] == x)[1])
        grp.append([n, x, g])
    lead = c.get("lead") or ("We are SLB, " if y in (2023, 2024) else "SLB is ") + GLOBAL
    q = [need(sid, s) for s in (lead, DOWN, DEMAND, c.get("comp", COMP), US.format(c["abroad"], y if y != 2023 else "2023 and 2022"), GHG)]
    need(sid, RESERVES)
    why = ("CYCLICAL, on the 10-K's own words: '" + q[1].rstrip(".") + "'; '" + q[2] + "'. The business: '" + q[0].rstrip(".") + "'; '" + q[3] + "'; 'O" + q[4] + "'"
           + (f"; '{need(sid, RUS.format(c['russia'], y))}'" if "russia" in c else "") + ". On greenhouse gas rules: '" + q[5] + "'")
    if "O" + q[4] not in TXT[load(sid)]:             # 'We are a global technology company, and our non-US operations ...'
        why = why.replace("'O" + q[4], "'o" + q[4])
        need(sid, "o" + q[4])
    srcs = [sid] + sorted({x["source"] for x in list(de.values()) + list(ds.values())} | {x["gaap_source"] for x in de.values()} | {c["rel"]}, key=lambda s: int(s[2:]), reverse=True)
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": list(dict.fromkeys(srcs)), "fy_label": f"FY{y % 100:02d}", "company": c.get("company", "Schlumberger Limited"), "exchange": "NYSE", "symbol": "SLB",
           "business_line": c["line"], "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
           "normalization": f"diluted EPS from continuing operations: before charges and credits as the company published it for {y - 9}-{y}",
           "pe_window_start": None, "one_off_test": {}, "prev_fy_sales_growth": pct(rv[y - 1], rv[y]), "prev_fy_pretax_margin": a["pretax_margin"],
           "prev_fy_pretax_margin_note": a["pretax_margin_note"], "tax_rate": a["tax_rate"], "tax_note": f"{a['tax_note']} ({c['rel']})", "groups": grp,
           "groups_basis": re.sub(r"\(.*\)$", f"({sid})", a["groups_basis"]), "why": why}
    name = f"the {SRC[sid][2].replace(' Form', '')}"
    for w in (r"(?i)e-commerce", r"(?i)\bstreaming\b", r"(?i)crypto|blockchain|digital currenc", r"(?i)electric vehicle|\bEVs?\b", r"(?i)\bgenerative\b", r"(?i)\bGLP\b|obesity"):
        assert not re.search(w, TXT[load(sid)]), (sid, w)
    vin["theme_reads"] = {
        "CLOUD": f"does not apply: {name} names the cloud as a platform for {who}'s own software ('{need(sid, c['cloud'])}'), and {who} sells no hardware, storage, databases or data-center outsourcing that it displaces",
        "ECOMMERCE": f"does not apply: {name} does not contain the word 'e-commerce', and {who} has no retail or distribution business",
        "STREAMING": f"does not apply: {name} does not contain the word 'streaming', and {who} has no television business",
        "ENERGY_TRANSITION": f"does not apply: {who} owns no reserves or refineries as its business ('{RESERVES}'); {name} names greenhouse gas rules as a risk to that demand, in the words quoted above",
        "EV": f"does not apply: {name} does not name electric vehicles, and {who} makes no powertrains or auto parts and sells no fuel",
        "CRYPTO": f"does not apply: {name} does not name crypto-assets, and {who} has no payments or banking business",
        "GENAI": f"does not apply: {who}'s core products are oilfield services and equipment; {name} does not name generative artificial intelligence, and names artificial intelligence as a feature of what it sells ('{need(sid, c['ai'])}'), not as a substitute for it"}
    if TRANSITION in TXT[load(sid)]:                 # the 10-K's own risk factor, from the first one that has it
        vin["theme_reads"]["ENERGY_TRANSITION"] += ", and says '" + need(sid, re.search(re.escape(TRANSITION) + r"[^.]*", TXT[load(sid)])[0]) + "'"
    print(sid, "energy transition risk factor:", TRANSITION in TXT[load(sid)])
    if y >= 2022:                                    # GLP1 goes live on 2023-08-08, when the FY2022 10-K is the current one
        vin["theme_reads"]["GLP1"] = f"does not apply: {name} names no obesity drug, and {who} sells no food, drink or medical devices"
    sheet["history_vintages"].append(vin)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

CHECK = {f: s for f, s in CHECK.items() if s}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
