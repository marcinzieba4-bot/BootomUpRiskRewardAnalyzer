#!/usr/bin/env python3
"""
Extend retro/facts/RTX.json with 2018-2021 (retro/README.md, "RTX 2018-2021"). It runs gen_rtx_2014.py first (which runs the two older
generators), appends the filings accepted from 2018-01-24 to 2021-12-31, and asserts that each earlier fact is unchanged.

    the downloads of gen_rtx_2014.py, then
    python3 retro/tools/edgar.py fetch 101829 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/rtx/gen_rtx_2018.py DIR     # -> retro/facts/RTX.json, DIR/checklist.json, DIR/adjusted_margins_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Do not run an older gen_rtx*.py by itself any more: each writes its own shorter sheet.

What changes in these filings, each read from its own document:
- two segments are renamed in the Q4 2018 release: UTC Climate, Controls & Security is Carrier again, UTC Aerospace Systems with Rockwell Collins
  is Collins Aerospace Systems;
- on 2020-04-03 Carrier and Otis are distributed, Raytheon Company is bought with shares, and the name and the symbol change: two
  'distributions' records, a 'company_names' record and a 'listings' record;
- the Q2 2020 release is the first with the two businesses in discontinued operations. No print from it on has the segment that holds Carrier
  (carrier_pct None: not reported);
- the 8-K of 2020-10-27 is the first filing with full years on that basis (2015-2019), and a vintage of that basis ('basis'). The one-off test
  runs on each basis by itself: 2015 and 2018 fail it without the two businesses and leave the history on that basis only ('eps_excluded', the
  MDLZ FY2010 encoding). The builder completes the ten years from the FY2019 10-K, scaled in the first common year, and refuses the dates
  between the distributions and this filing;
- from the Q2 2020 release the company's adjusted EPS also leaves out acquisition accounting adjustments, amortization included, which recur.
  So the years on the new basis are as reported, 2020 (a reported loss with no figure without only its one-offs) is excluded, and the adjusted
  ranges of 2021 are text ('adj_only').

Extending: write the next range's generator the same way, on top of this one.
"""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[:]
DIR = ARGS[1]
_src = open(os.path.join(HERE, "gen_rtx_2014.py"), encoding="utf-8").read()
_out = 'OUT = os.path.join(G["ROOT"], "retro", "facts", "RTX.json")'
assert _src.count("\n" + _out) == 1
P1 = {"__file__": os.path.join(HERE, "gen_rtx_2014.py"), "__name__": "gen_rtx_2014"}
sys.argv = [ARGS[0], DIR]
exec(compile(_src.replace("\n" + _out, '\nOUT = os.path.join(DIR, "RTX_2008_2017.json")'), "gen_rtx_2014.py", "exec"), P1)
sys.argv = ARGS
old = json.loads(json.dumps(P1["facts"]))
G = P1["G"]
OUT = os.path.join(G["ROOT"], "retro", "facts", "RTX.json")
SRC, ROWS, TXT, SOURCES, DAYS, PX, LATER = (G[k] for k in ("SRC", "ROWS", "TXT", "SOURCES", "DAYS", "PX", "LATER"))
load, need, row, num, norm, pub, pct, mg, r4 = (G[k] for k in ("load", "need", "row", "num", "norm", "pub", "pct", "mg", "r4"))
NUM, FIVE, OWN, SEG, TEN_K, MON, NEXT, QEND, BIZ = (G[k] for k in ("NUM", "FIVE", "OWN", "SEG", "TEN_K", "MON", "NEXT", "QEND", "BIZ"))
CCS, CYC, AT, CONT, ADJ, ADJ_FOR, ORDER, history = (P1[k] for k in ("CCS", "CYC", "AT", "CONT", "ADJ", "ADJ_FOR", "ORDER", "history"))
CLOUD_ATK = P1["CLOUD_ATK"]
dt, ET = G["dt"], G["ET"]
UTC, RTC = "United Technologies Corporation", "Raytheon Technologies Corporation"

U = "0000101829-"
NEW = {
    "UT81": (U + "18-000002", "eightk", "EX-99", "Q4 and full-year 2017 results (8-K exhibit 99)", "the Q4 2017 print, the 2017 figures and the 2018 guide"),
    "UT82": (U + "18-000005", "tenk", "EX-13", "FY2017 Form 10-K (annual report, exhibit 13)", "the FY2017 history vintage: 2013-2017"),
    "UT82K": (U + "18-000005", "tenk", "10-K", "FY2017 Form 10-K", "the business and risk-factor sentences"),
    "UT83": (U + "18-000007", "eightk", "EX-99", "Q1 2018 results (8-K exhibit 99)", "the Q1 2018 print and the 2018 guide"),
    "UT84": (U + "18-000025", "eightk", "EX-99", "Q2 2018 results (8-K exhibit 99)", "the Q2 2018 print and the 2018 guide"),
    "UT85": (U + "18-000029", "eightk", "8-K", "2018 expectations of September 4, 2018 (8-K, item 7.01)", "the 2018 guide, reaffirmed"),
    "UT86": (U + "18-000038", "eightk", "EX-99", "Q3 2018 results (8-K exhibit 99)", "the Q3 2018 print and the 2018 guide"),
    "UT87": (U + "18-000043", "tenq", "10-Q", "Q3 2018 Form 10-Q", "the $0.735 quarterly dividend"),
    "UT88": ("0001193125-18-334171", "eightk", "EX-99.1", "closing of the Rockwell Collins purchase and the intended separation (8-K exhibit 99.1)", "the 2018 guide with Rockwell Collins"),
    "UT89": (U + "19-000002", "eightk", "EX-99", "Q4 and full-year 2018 results (8-K exhibit 99)", "the Q4 2018 print, the 2018 figures and the 2019 guide"),
    "UT90": (U + "19-000007", "tenk", "EX-13", "FY2018 Form 10-K (annual report, exhibit 13)", "the FY2018 history vintage: 2014-2018"),
    "UT90K": (U + "19-000007", "tenk", "10-K", "FY2018 Form 10-K", "the business and risk-factor sentences"),
    "UT91": (U + "19-000012", "eightk", "EX-99", "Q1 2019 results (8-K exhibit 99)", "the Q1 2019 print and the 2019 guide"),
    "UT92": (U + "19-000035", "eightk", "EX-99", "Q2 2019 results (8-K exhibit 99)", "the Q2 2019 print and the 2019 guide"),
    "UT93": ("0001140361-19-016185", "eightk", "8-K", "2019 expectations of September 5, 2019 (8-K, item 7.01)", "the 2019 guide, reaffirmed"),
    "UT94": (U + "19-000045", "eightk", "EX-99.1", "Q3 2019 results (8-K exhibit 99.1)", "the Q3 2019 print and the 2019 guide"),
    "UT95": (U + "20-000005", "eightk", "EX-99", "Q4 and full-year 2019 results (8-K exhibit 99)", "the Q4 2019 print and the 2019 figures; no 2020 guide for the company"),
    "UT96": (U + "20-000013", "tenk", "EX-13", "FY2019 Form 10-K (annual report, exhibit 13)", "the FY2019 history vintage: 2015-2019"),
    "UT96K": (U + "20-000013", "tenk", "10-K", "FY2019 Form 10-K", "the business and risk-factor sentences"),
    "UT97": ("0001140361-20-005675", "eightk", "EX-99.1", "board approval of the separations (8-K exhibit 99.1)", "the distributions of Carrier and Otis: ratios, record date and effective time"),
    "UT98": ("0001140361-20-007906", "eightk", "8-K", "completion of the Raytheon merger (8-K, item 7.01)", "the new name and symbol; the outlooks of two segments withdrawn"),
    "UT98P": ("0001140361-20-007906", "eightk", "EX-99.1", "completion of the Raytheon merger (8-K exhibit 99.1)", "the merger ratio, the spin-offs completed"),
    "UT99": (U + "20-000029", "eightk", "EX-99", "Q1 2020 results (8-K exhibit 99)", "the Q1 2020 print; no outlook"),
    "UT100": (U + "20-000034", "tenq", "10-Q", "Q1 2020 Form 10-Q", "the $0.475 quarterly dividend"),
    "UT101": (U + "20-000051", "eightk", "EX-99", "Q2 2020 results (8-K exhibit 99)", "the Q2 2020 print, Carrier and Otis discontinued"),
    "UT102": (U + "20-000066", "eightk", "EX-99", "Q3 2020 results (8-K exhibit 99)", "the Q3 2020 print"),
    "UT103": (U + "20-000071", "tenq", "10-Q", "Q3 2020 Form 10-Q", "the $0.475 quarterly dividend, again"),
    "UT104": (U + "20-000072", "eightk", "EX-99.2", "2019 annual report recast without Carrier and Otis (8-K exhibit 99.2)", "2019 from continuing operations; the one-off effects of 2017-2019 on that basis"),
    "UT105": (U + "21-000004", "eightk", "EX-99", "Q4 and full-year 2020 results (8-K exhibit 99)", "the Q4 2020 print, the 2020 figures and the 2021 guide"),
    "UT106": (U + "21-000008", "tenk", "10-K", "FY2020 Form 10-K", "the FY2020 history vintage; the business and risk-factor sentences"),
    "UT107": (U + "21-000021", "eightk", "EX-99", "Q1 2021 results (8-K exhibit 99)", "the Q1 2021 print and the 2021 guide"),
    "UT108": (U + "21-000024", "tenq", "10-Q", "Q1 2021 Form 10-Q", "the $0.51 quarterly dividend"),
    "UT109": (U + "21-000032", "eightk", "EX-99.1", "investor meeting of May 18, 2021 (8-K exhibit 99.1)", "the 2021 guide, reaffirmed"),
    "UT110": (U + "21-000045", "eightk", "EX-99", "Q2 2021 results (8-K exhibit 99)", "the Q2 2021 print and the 2021 guide"),
    "UT111": (U + "21-000054", "eightk", "EX-99", "Q3 2021 results (8-K exhibit 99)", "the Q3 2021 print and the 2021 guide"),
}
assert not set(NEW) & set(SRC)
SRC.update(NEW)
late = []
for sid, (acc, folder, typ, title, supports) in NEW.items():
    r = G["ACC"][acc]
    assert not re.search(r"T0[45]:00:00", r[1]), (sid, "no acceptance time")
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
        late.append(sid)
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert "2018-01-24" <= day <= "2021-12-31", (sid, day)
    who = UTC if day < "2020-04-03" else RTC
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{who}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/101829/{acc.replace('-', '')}/{r[4]}", "supports": supports}
assert late == ["UT82", "UT82K", "UT85", "UT88", "UT93", "UT100", "UT103", "UT104", "UT106", "UT108"], late

# ── the annual reports: five-year summaries, the year's own figures and the segment note ──
TK = {"UT82": 2017, "UT90": 2018, "UT96": 2019}
TEN_K.update({**TK, "UT104": 2019, "UT106": 2020})
DILC = "Diluted earnings per share—Net income from continuing operations attributable to common shareowners"
PT_L = r"Income (?:\(loss\) )?from (?:continuing )?operations before income taxes"
NOTE = r"(?: \(?\d\)?(?:, \(?\d\)?)*)?"
for sid, last in TK.items():
    d = {"rev": row(sid, "Net sales", 5, AT), "cfo": row(sid, "Cash flows provided by operating activities of continuing operations", 5, AT),
         "sh": row(sid, "Diluted" + NOTE, 5, r"^Average number of shares of Common Stock outstanding:$"), "eps": row(sid, DILC, 5, AT)}
    FIVE[sid] = {last - i: {k: v[i] for k, v in d.items()} for i in range(5)}
    pt, tx = row(sid, PT_L, 3), row(sid, "Income tax expense", 3, "^" + PT_L)
    OWN[sid] = dict(capex=row(sid, "Capital expenditures" + NOTE, 5, AT)[0], rep=row(sid, "Repurchases of Common Stock" + NOTE, 5, AT)[0], pt=pt[0], tx=tx[0])


def seg_note(sid, names, total=r"Total segment"):
    """The segment note: sales then operating profits of three years, from the first 'Total segment' row with six figures and the rows above it."""
    vals = lambda l: [num(x) for x in re.findall(NUM, l.split("|", 1)[1].replace("|", " "))] if "|" in l else []
    load(sid)
    out = {}
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(total + r" \|", l) and len(vals(l)) >= 6)
    for nm in names + ["Total segment"]:
        l = next(ROWS[sid][k] for k in range(i, i - 8, -1) if ROWS[sid][k].startswith(nm + " |"))
        v = vals(need(sid, l))
        out[nm] = (v[:3], v[3:6])
    for k in range(3):
        for s in (0, 1):
            assert abs(sum(out[n][s][k] for n in names) - out["Total segment"][s][k]) <= 1, (sid, "segments do not add", k, s)
    return out


COL, PW = "Collins Aerospace Systems", "Pratt & Whitney"
RIS, RMD = "Raytheon Intelligence & Space", "Raytheon Missiles & Defense"
S17, S18, S20 = ["Otis", CCS, PW, "UTC Aerospace Systems"], ["Otis", "Carrier", PW, COL], [COL, PW, RIS, RMD]
SEG["UT82"], SEG["UT90"], SEG["UT96"] = seg_note("UT82", S17), seg_note("UT90", S18), seg_note("UT96", S18)
SEG["UT104"] = seg_note("UT104", [PW, COL])
assert "formerly known as UTC Climate, Controls & Security" in TXT[load("UT90K")]
ORDER[:0] = ["UT96", "UT90", "UT82"]

# ── the recast year: the 8-K of 2020-10-27, then the FY2020 10-K (three-year statements; shares from the statement, to a decimal) ──
REC = {2019 - i: dict(rev=a, eps=b) for i, (a, b) in enumerate(zip(row("UT104", "Net sales", 5, AT), row("UT104", DILC, 5, AT)))}
for y, x in zip(range(2019, 2014, -1), row("UT104", r"Diluted \(2\)", 5, r"^Average number of shares of Common Stock outstanding:$")):
    REC[y]["sh"] = x                             # five years, in whole millions
for y, x in zip((2019, 2018, 2017), row("UT104", "Diluted shares", 3)):
    REC[y]["sh"] = x                             # three years, to a decimal
assert [REC[y]["eps"] for y in (2015, 2016, 2017, 2018, 2019)] == [1.02, 2.43, 1.64, 1.50, 4.06]
K20 = dict(rev=row("UT106", r"Net sales \(1\), \(3\), \(4\)", 5), eps=row("UT106",
           r"Diluted earnings \(loss\) per share—Net income \(loss\) from continuing operations attributable to common shareowners \(1\), \(3\), \(4\)", 5), sh=row("UT106", "Diluted shares", 3))
assert K20["eps"] == [-2.29, 4.06, 1.50, 1.64, 2.43] and K20["rev"][1] == REC[2019]["rev"] and K20["sh"][1] == REC[2019]["sh"]
assert K20["rev"][1:] == [REC[y]["rev"] for y in (2019, 2018, 2017, 2016)]

WO = "without_carrier_otis"

# ── adjusted EPS: 2017-2019 on the definition of the earlier years (amortization of acquired intangibles left in) ──
for sid, fy, tail in (("UT81", 2017, " from Continuing Operations"), ("UT89", 2018, ""), ("UT95", 2019, "")):
    v, rp = row(sid, "Adjusted Diluted Earnings Per Share" + tail, 4), row(sid, "Diluted Earnings Per Share" + tail, 4)
    ADJ[sid] = {fy: (v[2], rp[2]), fy - 1: (v[3], rp[3])}
assert (ADJ["UT81"][2017], ADJ["UT89"][2018], ADJ["UT95"][2019]) == ((6.65, 5.70), (7.61, 6.50), (8.26, 6.41))
assert ADJ["UT81"][2016] == ADJ["UT74"][2016] and ADJ["UT89"][2017] == ADJ["UT81"][2017] and ADJ["UT95"][2018] == ADJ["UT89"][2018]
ADJ_FOR.update({"UT82": {2014: "UT66", 2015: "UT74", 2016: "UT81", 2017: "UT81"}, "UT90": {2014: "UT66", 2015: "UT74", 2016: "UT81", 2017: "UT89", 2018: "UT89"},
                "UT96": {2014: "UT66", 2015: "UT74", 2016: "UT81", 2017: "UT89", 2018: "UT95", 2019: "UT95"}})
NEWDEF = "In conjunction with the Raytheon Merger, we have revised our definition of Adjusted operating profit, Adjusted net income, and Adjusted EPS to exclude the impact of Acquisition accounting adjustments"
for sid in ("UT101", "UT102", "UT105"):
    need(sid, NEWDEF)
for sid in ("UT81", "UT83", "UT84", "UT86", "UT89", "UT91", "UT92", "UT94", "UT95", "UT99"):
    assert "cquisition accounting adjustments" not in TXT[load(sid)], (sid, "leaves out acquisition accounting")

# ── one-off tests: each year on its own Q4 release, then 2017-2019 again on the recast basis, which the 8-K gives effects per share for ──
one_off = dict(P1["one_off"])
for y, sid in ((2017, "UT81"), (2018, "UT89"), (2019, "UT95")):
    lab = "Impact on Diluted Earnings Per Share" + (" from Continuing Operations" if y == 2017 else "")
    e, amt = FIVE[{2017: "UT82", 2018: "UT90", 2019: "UT96"}[y]][y]["eps"], row(sid, lab, 4)[2]
    l = next(l for l in ROWS[sid] if l.startswith(lab + " |"))
    ratio = round(e / (e - amt), 3)
    assert 0.5 < ratio < 2 and round(e - amt, 2) == ADJ[sid][y][0], (y, ratio)
    one_off[str(y)] = {"source": sid, "eps_effect": amt, "eps": e, "ratio": ratio,
                       "note": f"'{norm(l)}': reported EPS over EPS without them {ratio:.2f}, not a distorted year; the company publishes the figure without them, which is used"}
recast_off = {}
for y, c in ((2017, 1.11), (2018, 1.66), (2019, 0.06)):
    q = next(m[0] for m in [re.search(rf"The effect of restructuring charges and nonrecurring items on diluted earnings per share for (?:the year ended December 31, )?{y} was a charge of \$\d*\.\d+ per share\.", TXT["UT104"])])
    assert float(re.search(r"\$(\d*\.\d+)", need("UT104", q))[1]) == c
    e = REC[y]["eps"]
    ratio = round(e / (e + c), 3)
    recast_off[y] = {"source": "UT104", "eps_effect": -c, "eps": e, "ratio": ratio, "note": f"'{q}' ${e:.2f} is {ratio:.2f} of the EPS without them: " + (
        "under one half, so a distorted year" if ratio < 0.5 else "not a distorted year") + "; no filing to date prints an EPS without them on this basis, so none is derived"}
assert recast_off[2018]["ratio"] < 0.5 < min(recast_off[2017]["ratio"], recast_off[2019]["ratio"])
# 2015 and 2016: the 8-K lists the pre-tax charges and no effect per share. After tax at the rate the year's own Q4 release gives for its items (2015), or at none (2016, an upper bound)
N1 = TXT["UT104"]
q15 = need("UT104", "2015 amounts include pre-tax charges of: $867 million as a result of a settlement with the Canadian government and $295 million from customer contract negotiations at Collins Aerospace Systems.")
q16 = need("UT104", "2016 amounts include a $423 million pre-tax pension settlement charge resulting from defined benefit plan de-risking actions.")
rs_, ni_ = row("UT104", "Restructuring costs", 5, AT), row("UT104", r"Net income from continuing operations attributable to common shareowners \(1\)", 5, AT)
tax15 = -row("UT66", "Tax effect of restructuring and significant non-recurring and non-operational items above", 4)[2] / row("UT66", "Total impact on Consolidated Operating Profit", 4)[2]
it15, it16 = (867 + 295 + rs_[4]) * (1 - tax15), 423 + rs_[3]
for y, it, ni, q, how in ((2015, it15, ni_[4], q15, f"with ${rs_[4]:,.0f}M of restructuring, ${it15:,.0f}M after tax at the {tax15 * 100:.1f}% the Q4 2015 release gives for the year's items"),
                          (2016, it16, ni_[3], q16, f"with ${rs_[3]:,.0f}M of restructuring, ${it16:,.0f}M before any tax")):
    ratio = round(ni / (ni + it), 3)
    recast_off[y] = {"source": "UT104", "items_m": round(it), "eps": REC[y]["eps"], "ratio": ratio, "note": f"'{q}' That is, {how}, against ${ni:,.0f}M of income: ${REC[y]['eps']:.2f} is {ratio:.2f} of the EPS without them, "
                     + ("under one half, so a distorted year" if ratio < 0.5 else "not a distorted year") + "; no filing to date prints an EPS without them on this basis, so none is derived"}
assert recast_off[2015]["ratio"] < 0.5 < recast_off[2016]["ratio"], recast_off
recast_off = dict(sorted(recast_off.items()))
OUT_WO = {str(y): f"${REC[y]['eps']:.2f}: {recast_off[y]['note']}" for y in (2015, 2018)}
OWN_WO = (2016, 2017, 2019)

# ── prints ──
PRINTS = [("Q4 2017", "UT81"), ("Q1 2018", "UT83"), ("Q2 2018", "UT84"), ("Q3 2018", "UT86"), ("Q4 2018", "UT89"), ("Q1 2019", "UT91"), ("Q2 2019", "UT92"), ("Q3 2019", "UT94"), ("Q4 2019", "UT95"),
          ("Q1 2020", "UT99"), ("Q2 2020", "UT101"), ("Q3 2020", "UT102"), ("Q4 2020", "UT105"), ("Q1 2021", "UT107"), ("Q2 2021", "UT110"), ("Q3 2021", "UT111")]
ITEMS = {     # the release's own words on EPS without its items
    "UT81": "Adjusted EPS of $1.60 was up 3 percent versus the prior year.", "UT83": "Adjusted EPS of $1.77 was up 20 percent with adjusted operating profit growth at all four segments.",
    "UT84": "Adjusted EPS of $1.97 was up 6 percent.", "UT86": "Adjusted EPS of $1.93 was up 12 percent.", "UT89": "Adjusted EPS of $1.95 was up 22 percent.", "UT91": "Adjusted EPS of $1.91 was up 8 percent.",
    "UT92": "Adjusted EPS of $2.20 was up 12 percent.", "UT94": "Adjusted EPS of $2.21 was up 15 percent.", "UT95": "Adjusted EPS of $1.94 was down 1 percent versus the prior year.",
    "UT99": "Adjusted EPS of $1.78 was down 7 percent versus the prior year.",
    "UT101": "GAAP EPS from continuing operations was a loss of $2.56 and included $2.96 of net significant and/or non-recurring charges and acquisition accounting adjustments,",
    "UT102": "GAAP EPS from continuing operations was $0.10 and included $0.48 of net significant and/or non-recurring charges and acquisition accounting adjustments.",
    "UT105": "GAAP EPS from continuing operations was $0.10 and included $0.64 of net significant and/or non-recurring charges and acquisition accounting adjustments.",
    "UT107": "GAAP EPS from continuing operations was $0.51 and included $0.39 of net significant and/or non-recurring charges and acquisition accounting adjustments.",
    "UT110": "GAAP EPS from continuing operations was $0.69 and included $0.34 of acquisition accounting adjustments and net significant and/or non-recurring charges.",
    "UT111": "GAAP EPS from continuing operations was $0.93 and included $0.33 of acquisition accounting adjustments and net significant and/or non-recurring charges."}
SALES = {     # the release's own sentence on sales, and the growth it states (None: a level only)
    "UT81": ("Fourth quarter sales of $15.7 billion were up 7 percent over the prior year including 5 points of organic sales growth and 2 points of foreign exchange.", 7),
    "UT83": ("First quarter sales of $15.2 billion were up 10 percent over the prior year, including 6 points of organic sales growth and 3 points of foreign exchange.", 10),
    "UT84": ("Second quarter sales of $16.7 billion were up 9 percent over the prior year, including 6 points of organic sales growth and 2 points of foreign exchange benefit.", 9),
    "UT86": ("Third quarter sales of $16.5 billion were up 10 percent over the prior year, including 8 points of organic sales growth, 3 points from the absence of the nonrecurring charge incurred at Pratt & Whitney in Q3 2017 "
             "and 1 point of foreign exchange headwind.", 10),
    "UT89": ("Fourth quarter sales of $18.0 billion were up 15 percent over the prior year, including 11 points of organic sales growth, 4 points of acquisition benefit and 1 point of foreign exchange headwind.", 15),
    "UT91": ("First quarter sales of $18.4 billion were up 20 percent over the prior year, including 8 points of organic sales growth and 15 points of acquisition benefit offset by 3 points of foreign exchange headwind.", 20),
    "UT92": ("Second quarter sales of $19.6 billion were up 18 percent over the prior year, including 6 points of organic sales growth and 13 points of acquisition benefit offset by 1 point of foreign exchange headwind.", 18),
    "UT94": ("Third quarter sales of $19.5 billion were up 18 percent over the prior year, including 5 points of organic sales growth and 14 points of acquisition benefit offset by 1 point of foreign exchange headwind.", 18),
    "UT95": ("Fourth quarter sales of $19.6 billion were up 8 percent over the prior year, including 1 point of organic sales growth and 8 points of net acquisition benefit, offset by 1 point of foreign exchange headwind.", 8),
    "UT99": ("Raytheon Technologies first quarter net sales of $18.2 billion were down 1 percent over the prior year, including flat organic sales and 1 point of foreign exchange headwind.", -1),
    "UT101": ("Raytheon Technologies reported second quarter sales of $14.1 billion and adjusted sales of $14.3 billion.", None),
    "UT102": ("Raytheon Technologies reported third quarter sales of $14.7 billion and adjusted sales of $15.0 billion.", None),
    "UT105": ("Raytheon Technologies reported fourth quarter sales of $16.4 billion and adjusted sales of $16.6 billion.", None),
    "UT107": ("Raytheon Technologies reported first quarter sales of $15.3 billion.", None),
    "UT110": ("Raytheon Technologies reported second quarter sales of $15.9 billion.", None),
    "UT111": ("Raytheon Technologies reported third quarter sales of $16.2 billion.", None)}
ORDERS = {    # the first sentence of each release on how orders moved; from Q1 2020 on none gives that, so its first sentence with the backlog's level at the quarter's end
    "UT81": "Otis new equipment orders increased 1 percent versus the prior year at constant currency, with solid growth in the U.S. and Europe and continued pricing pressure in China.",
    "UT83": "Otis new equipment orders were down 4 percent organically versus the prior year.", "UT84": "Otis new equipment orders were up 10 percent organically versus the prior year.",
    "UT86": "Otis new equipment orders were up 9 percent organically versus the prior year.", "UT89": "Otis new equipment orders were flat organically versus the prior year.",
    "UT91": None, "UT92": "Equipment orders at Carrier were down 12 percent organically.", "UT94": "Equipment orders at Carrier were down 11 percent organically.",
    "UT95": "Equipment orders at Carrier were down 4 percent organically.",
    "UT99": "Backlog at the end of the first quarter 2020 was a record $51.3 billion, an increase of $10.2 billion or up 25 percent compared to the end of the first quarter 2019.",
    "UT101": "Backlog at the end of the second quarter was $158.7 billion, of which $85.6 billion was from commercial aerospace and a record $73.1 billion was from defense.",
    "UT102": "Backlog at the end of the third quarter was $152.3 billion, of which $82.1 billion was from commercial aerospace and $70.2 billion was from defense.",
    "UT105": "Backlog at the end of the fourth quarter was $150.1 billion, of which $82.8 billion was from commercial aerospace and $67.3 billion was from defense.",
    "UT107": "Backlog at the end of the first quarter was $147.4 billion, of which $82.2 billion was from commercial aerospace and $65.2 billion was from defense.",
    "UT110": "Backlog at the end of the second quarter was $151.8 billion, of which $85.7 billion was from commercial aerospace and $66.1 billion was from defense.",
    "UT111": "Backlog at the end of the third quarter was $156.1 billion, of which $91.1 billion was from commercial aerospace and $65.0 billion was from defense."}
ORDERS["UT91"] = re.search(r"Equipment orders at Carrier were [^.]*\.", TXT[load("UT91")])[0]
RAY_Q1 = need("UT99", "Raytheon Company, which was not included in Raytheon Technologies’ first quarter results, had first quarter net sales of $7.2 billion, up 6.5 percent over the prior year.")
need("UT99", "Bookings were $10.3 billion, resulting in a book-to-bill ratio of 1.44.")
prints, by = copy.deepcopy(old["prints"]), {p["quarter"]: p for p in old["prints"]}
ST, SG = r"^Condensed Consolidated Statement of Operations$", r"^Segment Net Sales and Operating Profit$"
ADJM, DIFF = {}, []
nine = P1["nine"]                                # nine months of 2017, from the Q3 2017 release
for qn, sid in PRINTS:
    q, fy, n = int(qn[1]), int(qn[-4:]), 2 if qn[1] == "1" else 4
    rows = {}
    load(sid)

    def g(label, after, key=None, ops=False, nth=0, col=0, optional=False):
        """n figures of the first matching row after 'after'; a table with a reported and an adjusted column per period gives every second one (col 1: adjusted)."""
        a = next(i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l)))
        if ops:
            a = next(i for i in range(a, len(ROWS[sid])) if re.fullmatch(r"Operating Profit(?: \(Loss\))?", norm(ROWS[sid][i])))
        for l in ROWS[sid][a + 1:]:
            m = re.match(rf"(?:{label}) \|", l)
            if m:
                if nth:
                    nth -= 1
                    continue
                v = [num(c) for c in l[m.end():].split("|")]
                if key != "":
                    rows[key or norm(m[0]).rstrip(" |").lower()] = need(sid, l)
                if len(v) == 2 * n:
                    v = v[col::2]
                assert len(v) == n, (sid, l)
                return v
        raise SystemExit(f"{sid}: no row {label!r} after {after!r}")

    apart = (fy, q) >= (2020, 2)                     # Carrier and Otis in discontinued operations
    disc = apart or qn == "Q4 2017"                  # a release that prints continuing and discontinued operations
    names = S17 if (fy, q) <= (2018, 3) else S18 if not apart else S20
    ccs = None if apart else names[1]
    rev = g("Net [Ss]ales", ST)
    pti = g(PT_L, ST, "pretax")
    if disc:
        eps = g(r"From continuing operations attributable to common shareowners|Income (?:\(loss\) )?from continuing operations(?: attributable to common shareowners)?",
                r"(?i)Per Share .*[-–—] ?Diluted:$", "diluted eps, continuing operations")
    else:
        assert "iscontinued operations" not in "".join(ROWS[sid][next(i for i, l in enumerate(ROWS[sid]) if re.search(ST, norm(l))):][:32]), sid
        eps = g("Diluted", r"^(?:\(Loss\) )?Earnings Per Share of Common Stock:$", "diluted eps")
    sh = g("Diluted shares", r"(?i)^weighted average (?:number of )?shares", "diluted shares")
    seg = {nm: g(re.escape(nm), SG, "sales: " + nm) for nm in names}
    so = {nm: g(re.escape(nm), SG, "operating profit: " + nm, ops=True) for nm in names}
    TS, TP = r"Segment Sales|Total segments?", r"Segment Operating Profit|Total segments?"
    st, sop = g(TS, SG, "segment sales"), g(TP, SG, "segment operating profit", ops=True)
    assert g(r"Consolidated Net Sales|Consolidated", SG)[0] == rev[0]
    for k in range(n):
        assert abs(sum(v[k] for v in seg.values()) - st[k]) <= 1 and abs(sum(v[k] for v in so.values()) - sop[k]) <= 1, (sid, "segments", k)
    paired = (fy, q) >= (2019, 3)
    as_, ao = (g(TS, SG, "", col=1), g(TP, SG, "", ops=True, col=1)) if paired else \
        (st if qn in ("Q1 2019", "Q2 2019") else g("Segment Sales", SG, "", nth=1), g("Segment Operating Profit", SG, "", nth=1))      # those two print adjusted profits only
    ADJM[qn] = {"sales": as_[:2], "profit": ao[:2], "bp": round((mg(ao[0], as_[0]) - mg(ao[1], as_[1])) * 100 + 0.0, 1)}      # the company's adjusted table, for the sensitivity only
    c, p = (seg[ccs] if ccs else [None] * n), seg[PW]
    cash = row(sid, r"Cash and cash equivalents", 2, r"^Condensed Consolidated Balance Sheet$")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "carrier_m": c[0], "carrier_prior_m": c[1], "pw_m": p[0], "pw_prior_m": p[1], "segrev_m": st[0], "segrev_prior_m": st[1],
           "sp_m": sop[0], "sp_prior_m": sop[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0]}
    segm, ptm = mg(sop[0], st[0]), mg(pti[0], rev[0])
    org, stated = SALES[sid]
    for t in (ITEMS[sid], org, ORDERS[sid]):
        need(sid, t)
    if fy < 2020:                                    # the release's first sentence on how orders moved
        first = re.search(r"(?i)(?:new )?equipment orders [^.]*?(?:increased|decreased|were)", TXT[sid]).start()
        at = TXT[sid].index(norm(ORDERS[sid]))
        assert at <= first < at + len(ORDERS[sid]), (sid, TXT[sid][first - 40:first + 80])
    sg = {nm: pct(v[1], v[0]) if v[1] else None for nm, v in seg.items()}
    d = dt.date.fromisoformat(pub(sid))
    eps_t = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    usd = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    why_ = "; Carrier and Otis are in discontinued operations in both quarters, and Raytheon Company is in from April 3, 2020" if apart and qn != "Q1 2021" and fy < 2021 else \
        "; Raytheon Company is not in the year-ago quarter" if qn == "Q1 2021" else ""
    ptl = "income from continuing operations before income taxes" if disc else "income before income taxes"
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "carrier_pct": pct(c[1], c[0]) if ccs else None, "pw_pct": pct(p[1], p[0]),
         "segm": segm, "segm_bp": round((segm - mg(sop[1], st[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
         "sales_note": f"net sales ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier ('{org.rstrip('.')}')" + (f"; {CONT}" if disc else "") + why_ + ("; '" + RAY_Q1.rstrip(".") + "'" if qn == "Q1 2020" else ""),
         "seg_note": ", ".join(f"{nm} {sg[nm]:+.1f}%" if sg[nm] is not None else f"{nm} ${seg[nm][0]:,.0f}M (new)" for nm in names if nm not in (ccs, PW)),
         "margin_note": f"segment operating profit {usd(sop[0])} vs {usd(sop[1])}, {ptl} {usd(pti[0])} vs {usd(pti[1])}",
         "eps_note": f"diluted{', continuing operations,' if disc else ''} {eps_t(eps[0])} vs {eps_t(eps[1])} as reported ('{ITEMS[sid].rstrip('.,')}')", "orders_note": f"'{ORDERS[sid].rstrip('.,')}'",
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at {QEND[q]}, {fy}", "next_print": NEXT[q], "source_title": SRC[sid][3], "carrier_name": ccs or "Carrier"}
    if apart:
        P["carrier_gone"] = "distributed to the shareowners on 2020-04-03, so no longer reported here"
    assert stated is None or abs(P["sales_pct"] - stated) <= 0.6, (sid, stated, P["sales_pct"])
    ago = by[f"Q{q} {fy - 1}"]
    for k in ("rev_m", "carrier_m", "pw_m", "segrev_m", "sp_m", "pti_m", "eps_q"):
        x = raw[k + "_prior" if k == "eps_q" else k[:-2] + "_prior_m"]
        if ago["raw"][k] != x:
            DIFF.append((qn, k, ago["raw"][k], x))
    if q == 3:
        nine = (rev[2], sop[2], pti[2])
    if q == 4:
        tx = row(sid, r"Income tax(?:es| expense)(?: \(benefit\))?", 4, "^" + PT_L)
        gap = (nine[0] + rev[0] - rev[2], nine[1] + sop[0] - sop[2], nine[2] + pti[0] - pti[2])
        assert max(map(abs, gap)) <= 1, (qn, gap)
        L = f"FY{fy % 100:02d}"
        a = ADJ.get(sid)
        e1, e0 = (a[fy][0], a[fy - 1][0]) if a else (eps[2], eps[3])
        assert not a or (a[fy][1], a[fy - 1][1]) == (eps[2], eps[3])
        P["fy_actual"] = {"fy": fy, "fy_label": L, "eps_normalized": e1, "revenue_usd_b": round(rev[2] / 1000, 4), "diluted_shares_m": sh[2],
                          "op_margin": mg(sop[2], st[2]), "op_margin_note": f"{L} segment operating profit ${sop[2]:,.0f}M / segment sales ${st[2]:,.0f}M, as reported ({qn} release)",
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{L} {ptl} {usd(pti[2])} / net sales ${rev[2]:,.0f}M, as reported ({qn} release)",
                          "tax_rate": r4(tx[2] / pti[2]), "tax_note": f"{L} income taxes ${abs(tx[2]):,.0f}M / {ptl} {usd(pti[2])}", "sales_growth": pct(rev[3], rev[2]),
                          "groups": [[nm, round(seg[nm][2] / 1000, 3), pct(seg[nm][3], seg[nm][2]) if seg[nm][3] else None] for nm in names], "groups_basis": f"{L} segment sales ({qn} release)",
                          "normalization_note": f"{L} ${e1:.2f}, the company's adjusted EPS{' from continuing operations' if disc else ''} (${eps[2]:.2f} as reported), from the {qn} release, until the 10-K" if a else None}
        if not a:
            assert (fy, eps[2], eps[3]) == (2020, -2.29, 4.06)
            q1 = need(sid, next(l for l in ROWS[sid] if l.startswith("Impact on Diluted Earnings Per Share |")))
            q2 = need(sid, next(l for l in ROWS[sid] if l.startswith("Adjusted Diluted Earnings Per Share |")))
            OUT20 = (f"$(2.29) a diluted share from continuing operations, a loss. The company's adjusted figure ('{norm(q2)}') leaves out '{norm(q1)}', and in that '{NEWDEF}', "
                     "amortization of acquired intangibles among them, which recurs. No filing to date prints the year without only its one-offs")
            P["fy_actual"].update(eps_normalized=None, excluded_note=OUT20,
                                  normalization_note=f"FY20 excluded: {OUT20}. The year and its days leave the EPS history and the P/E window; its sales and shares stay")
        P["_prior"] = (e0, round(rev[3] / 1000, 4))
    by[qn] = P
    prints.append(P)
for x in DIFF:
    print("  the year-ago quarter differs from its own release:", x)
KNOWN = {("Q1 2018", "sp_m"), ("Q2 2018", "sp_m"), ("Q3 2018", "sp_m"), ("Q4 2018", "sp_m")} | {(f"Q{q} 2020", k) for q in (2, 3, 4) for k in ("rev_m", "carrier_m", "pw_m", "segrev_m", "sp_m", "pti_m", "eps_q")} \
    | {("Q1 2021", k) for k in ("rev_m", "carrier_m", "pw_m", "segrev_m", "sp_m", "pti_m", "eps_q")} | {(f"Q{q} 2021", k) for q in (2, 3) for k in ("segrev_m", "sp_m")}
assert {x[:2] for x in DIFF} <= KNOWN, sorted({x[:2] for x in DIFF} - KNOWN)

# ── vintages ──
CLIM_K = {"UT82K": None, "UT90K": None, "UT96K": None, "UT106": None}
for k in CLIM_K:
    m = re.search(r"Changes in (?:environmental and )?climate[- ][^.]*greenhouse gas emissions,[^.]*\.", TXT[load(k)])
    CLIM_K[k] = need(k, m[0])
ELEC = r"electric vehicle|electrification|hybrid[- ]electric|\bEVs\b"
CRYP = r"(?i)crypto(?!graph)|blockchain|bitcoin|digital currenc"


def themes(doc, texts, clim):
    both = " ".join(texts)
    assert not re.search(r"(?i)e-commerce|ecommerce|\bonline\b|streaming|cable television|pay-?tv", both), (doc, "names retail or television themes")
    assert not re.search(ELEC, both) and not re.search(CRYP, both), (doc, "names electric vehicles or crypto")
    return {"ECOMMERCE": f"the {doc} does not mention e-commerce", "STREAMING": f"the {doc} does not mention streaming",
            "ENERGY_TRANSITION": f"the company holds no oil, gas or coal reserves, and of climate rules the {doc} says '{clim.rstrip('.')}'",
            "EV": f"the company makes no road vehicles or parts for them, and the {doc} does not mention electric vehicles",
            "CRYPTO": f"the {doc} does not mention cryptocurrencies or blockchain"}


SHARE = {"UT82": 50, "UT90": 53, "UT96": 59}
DIVQ = {"UT82": (0.70, "Fourth quarter | 128.12 | 116.38 | 0.70 | 110.98 | 98.67 | 0.66"),
        "UT90": (0.735, "declared a dividend of $0.735 per share payable March 10, 2019 to shareowners of record at the close of business on February 15, 2019"),
        "UT96": (0.735, "declared a dividend of $0.735 per share payable March 10, 2020 to shareowners of record at the close of business on February 14, 2020")}
LINE = {"UT82": "elevators, heating and cooling, fire and security, aircraft engines, aerospace systems"}
AERO = "aircraft engines, aerospace systems, defense sensors, missiles"


def vintage(sid):
    y, k, kid = TK[sid], f"FY{TK[sid] % 100:02d}", sid + "K"
    share = f"which generated approximately {SHARE[sid]} percent of our consolidated sales in {y}"
    for t in (BIZ, CYC, share):
        need(kid, t)
    dq, dq_row = DIVQ[sid]
    need(sid, dq_row)
    eps, rev, sh, de, ds, srcs = history(ORDER[ORDER.index(sid):])
    s, o, d = SEG[sid], OWN[sid], FIVE[sid][y]
    names = [x for x in s if x != "Total segment"]
    t, doc = s["Total segment"], f"FY{y} 10-K"
    assert all(x["divided_by"] == 1 for x in de.values())
    ay = sorted(ADJ_FOR[sid])
    sik = {"UT82": "2011-2013 without Sikorsky, earlier years with it", "UT90": "2011-2013 without Sikorsky, 2009 and 2010 with it", "UT96": "2011-2013 without Sikorsky, 2010 with it"}[sid]
    seam = {"UT82": "2008-2010 with it", "UT90": "2009 and 2010 with it", "UT96": "2010 with it"}[sid]
    norm_ = ("diluted EPS from continuing operations before the cumulative effect of accounting changes, as reported, each year from the latest filing that reports it"
             f"; from {ay[0]}, the first year a filing gives it for, the company's adjusted EPS from continuing operations, without restructuring costs and significant "
             "non-recurring and non-operational items (" + ", ".join(f"{x} ${de[str(x)]['printed']:.2f}, reported ${de[str(x)]['reported']:.2f}" for x in ay) + f"); {sik}")
    v = {"published": pub(sid), "doc": doc, "sources": srcs + [kid], "company": UTC, "exchange": "NYSE", "symbol": "UTX", "business_line": LINE["UT82"],
         "fy_label": k, "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in eps}, "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
         "eps_excluded": {}, "shares_note": "average diluted shares, millions", "normalization": norm_,
         "one_off_test": {yy: x for yy, x in one_off.items() if int(yy) <= y}, "pe_window_start": f"{y - 9}-01-01",
         "prev_fy_op_margin": mg(t[1][0], t[0][0]), "prev_fy_op_margin_note": f"{k} segment operating profit ${t[1][0]:,.0f}M / segment sales ${t[0][0]:,.0f}M, as reported ({doc})",
         "check_pretax_margin": mg(o["pt"], d["rev"]), "check_pretax_note": f"{k} income before income taxes ${o['pt']:,.0f}M / net sales ${d['rev']:,.0f}M, as reported ({doc})",
         "tax_rate": r4(o["tx"] / o["pt"]), "tax_note": f"{k} income taxes ${o['tx']:,.0f}M / income before income taxes ${o['pt']:,.0f}M ({doc})",
         "prev_fy_sales_growth": pct(FIVE[sid][y - 1]["rev"], d["rev"]), "dividend_annual": round(dq * 4, 4),
         "dividend_note": f"${dq if dq * 100 % 1 else format(dq, '.2f')} a quarter: '{dq_row}'" + (f" (high, low and dividend, the FY{y} annual report)" if sid == "UT82" else f" (the FY{y} annual report)"),
         "fcf_label": k, "fcf_b": round((d["cfo"] - abs(o["capex"])) / 1000, 3), "fcf_note": f"cash flow from operations ${d['cfo']:,.0f}M less capital expenditures ${abs(o['capex']):,.0f}M ({doc})",
         "cash_return_text": f"share repurchase ${o['rep']:,.0f}M in {y}", "groups": [[x, round(s[x][0][0] / 1000, 3), pct(s[x][0][1], s[x][0][0])] for x in names], "groups_basis": f"{k} segment sales ({doc})",
         "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL", "kind_text": "A building systems and aerospace company",
         "why": f"'{BIZ}' The aerospace businesses, '{share}': '{CYC}' (the {doc}'s own word, so CYCLICAL; the kind changes the class label only)",
         "revenue_note": f"net sales, USD bn; from 2011 on without Sikorsky, {seam}"}
    cl = [x for x in re.findall(r"(?i)\bcloud\b", TXT[load(kid)])]
    acc = re.findall(r"(?i)\bcloud\b", TXT[sid])
    assert len(cl) == 1 and len(acc) == (0 if sid == "UT82" else 2)
    v["cloud_reading"] = f"the {doc} names the cloud only as a place of cyber attacks, '{need(kid, CLOUD_ATK)}'" + (
        f", and in the title of an accounting standard, '{need(sid, 'Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service Contract')}'" if acc else "")
    v["theme_readings"] = themes(doc, [TXT[sid], TXT[kid]], CLIM_K[kid])
    return v


FOCUS = need("UT104", "As a result of the Separation Transactions, we are now a focused aerospace and defense company with a defined operating cycle.")
R19 = REC[2019]
t19 = SEG["UT104"]["Total segment"]
pt19, tx19 = row("UT104", "Income from continuing operations before income taxes", 1)[0], row("UT104", "Income tax expense", 1)[0]
cf19, cx19 = row("UT104", "Net cash flows provided by operating activities from continuing operations", 1)[0], abs(row("UT104", "Capital expenditures", 1, r"(?i)^investing activities")[0])
NORM19 = ("diluted EPS from continuing operations, without Carrier and Otis, as reported: " + ", ".join(f"{y} ${REC[y]['eps']:.2f}" for y in OWN_WO)
          + "".join(f"; FY{y % 100:02d} (${REC[y]['eps']:.2f}) is left out, distorted on this basis: {recast_off[y]['note']}" for y in (2015, 2018))
          + ". The company's adjusted EPS of 2014-2019 is on the accounts with Carrier and Otis")
ONE19 = {**{yy: x for yy, x in one_off.items()}, **{f"{y} without Carrier and Otis": x for y, x in recast_off.items()}}
V104 = {"published": pub("UT104"), "doc": "8-K of October 27, 2020", "sources": ["UT104", "UT96K", "UT103"], "company": RTC, "exchange": "NYSE", "symbol": "RTX", "business_line": AERO,
        "fy_label": "FY19", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(2015, 2020)}, "eps_normalized": {str(y): REC[y]["eps"] for y in OWN_WO}, "basis": WO,
        "revenue_usd_b": {str(y): r4(REC[y]["rev"] / 1000) for y in range(2015, 2020)}, "diluted_shares_m": {str(y): REC[y]["sh"] for y in range(2015, 2020)},
        "eps_detail": {str(y): {"printed": REC[y]["eps"], "source": "UT104", "divided_by": 1} for y in OWN_WO},
        "shares_detail": {str(y): {"printed_m": REC[y]["sh"], "source": "UT104", "times": 1} for y in range(2015, 2020)}, "eps_excluded": OUT_WO, "shares_note": "average diluted shares, millions", "normalization": NORM19, "one_off_test": ONE19, "pe_window_start": "2010-01-01",
        "prev_fy_op_margin": mg(t19[1][0], t19[0][0]), "prev_fy_op_margin_note": f"FY19 segment operating profit ${t19[1][0]:,.0f}M / segment sales ${t19[0][0]:,.0f}M, as reported (8-K of October 27, 2020)",
        "check_pretax_margin": mg(pt19, R19["rev"]), "check_pretax_note": f"FY19 income from continuing operations before income taxes ${pt19:,.0f}M / net sales ${R19['rev']:,.0f}M, as reported (8-K of October 27, 2020)",
        "tax_rate": r4(tx19 / pt19), "tax_note": f"FY19 income taxes ${tx19:,.0f}M / income from continuing operations before income taxes ${pt19:,.0f}M (8-K of October 27, 2020)",
        "prev_fy_sales_growth": pct(REC[2018]["rev"], R19["rev"]), "dividend_annual": 1.9,
        "dividend_note": f"$0.475 a quarter: '{need('UT103', 'the Board of Directors declared a dividend of $0.475 per share payable December 17, 2020 to shareowners of record at the close of business on November 13, 2020')}' (Q3 2020 10-Q)",
        "fcf_label": "FY19", "fcf_b": round((cf19 - cx19) / 1000, 3), "fcf_note": f"cash flow from continuing operations ${cf19:,.0f}M less capital expenditures ${cx19:,.0f}M (8-K of October 27, 2020)",
        "cash_return_text": f"share repurchase ${OWN['UT96']['rep']:,.0f}M in 2019", "groups": [[x, round(SEG['UT104'][x][0][0] / 1000, 3), pct(SEG['UT104'][x][0][1], SEG['UT104'][x][0][0])] for x in (PW, COL)],
        "groups_basis": "FY19 segment sales (8-K of October 27, 2020, without Raytheon Company)", "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL", "kind_text": "An aerospace and defense company",
        "why": f"'{FOCUS}' The FY2019 10-K, whose risk factors the 8-K leaves as they are, says that the results of the commercial and military aerospace businesses '{CYC}' (its own word, so CYCLICAL; the kind changes the class label only)",
        "revenue_note": "net sales, USD bn, without Carrier and Otis; Raytheon Company is in from April 3, 2020",
        "cloud_reading": f"the FY2019 10-K names the cloud only as a place of cyber attacks, '{CLOUD_ATK}'",
        "theme_readings": themes("FY2019 10-K", [TXT["UT96"], TXT["UT96K"], TXT["UT104"]], CLIM_K["UT96K"])}
assert row("UT104", r"Repurchases of Common Stock \(3\)", 5)[0] == OWN["UT96"]["rep"]

CYC20 = "the performance of those businesses is directly tied to the economic conditions in the commercial aerospace industry, which is cyclical in nature"
BIZ20 = need("UT106", "Raytheon Technologies Corporation is an aerospace and defense company that provides advanced systems and services for commercial, military and government customers worldwide.")
CLOUD20 = "attacks on the IT infrastructure of our customers, suppliers, subcontractors and other third parties with whom we do business routinely, both on premises and in the cloud"
need("UT106", CYC20)
assert len(re.findall(r"(?i)\bcloud\b", TXT["UT106"])) == 1
s20 = {nm: (row("UT106", re.escape(nm), 3, r"(?i)^segment review$")) for nm in S20}
q20 = next(p for p in prints if p["quarter"] == "Q4 2020")["fy_actual"]
assert [round(s20[nm][0] / 1000, 3) for nm in S20] == [x[1] for x in q20["groups"]]
i = next(i for i, l in enumerate(ROWS["UT106"]) if l.startswith("Total segment | 58,588 | 46,930"))
j = next(i for i, l in enumerate(ROWS["UT106"]) if l.startswith("Total segment | 2,806 | 6,309"))
need("UT106", ROWS["UT106"][i]), need("UT106", ROWS["UT106"][j])
pt20, tx20 = row("UT106", PT_L, 3)[0], row("UT106", r"Income tax expense(?: \(benefit\))?", 3, "^" + PT_L)[0]
cf20 = row("UT106", r"Cash flows provided by operating activities of continuing operations \(3\), \(4\)", 5)[0]
cx20, rp20 = row("UT106", r"Capital expenditures \(3\), \(4\)", 5)[0], row("UT106", "Repurchases of Common Stock", 5)[0]
V106 = {**V104, "published": pub("UT106"), "doc": "FY2020 10-K", "sources": ["UT106", "UT104", "UT105"], "fy_label": "FY20", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(2015, 2021)}, "pe_window_start": "2011-01-01",
        "revenue_usd_b": {"2015": V104["revenue_usd_b"]["2015"], **{str(2020 - i): r4(K20["rev"][i] / 1000) for i in (4, 3, 2, 1, 0)}}, "diluted_shares_m": {**{str(y): REC[y]["sh"] for y in (2015, 2016, 2017)}, **{str(2020 - i): K20["sh"][i] for i in (2, 1, 0)}},
        "eps_detail": {str(y): {"printed": K20["eps"][2020 - y], "source": "UT106", "divided_by": 1} for y in OWN_WO},
        "shares_detail": {**{str(y): V104["shares_detail"][str(y)] for y in (2015, 2016, 2017)}, **{str(2020 - i): {"printed_m": K20["sh"][i], "source": "UT106", "times": 1} for i in (2, 1, 0)}}, "eps_excluded": {**OUT_WO, "2020": OUT20}, "normalization": NORM19 + f"; FY20 excluded: {OUT20}. The year and its days leave the EPS history and the P/E window; its sales and shares stay",
        "prev_fy_op_margin": mg(2806, 58588), "prev_fy_op_margin_note": "FY20 segment operating profit $2,806M / segment sales $58,588M, as reported (FY2020 10-K)",
        "check_pretax_margin": mg(pt20, K20["rev"][0]), "check_pretax_note": f"FY20 loss from continuing operations before income taxes $({-pt20:,.0f})M / net sales ${K20['rev'][0]:,.0f}M, as reported (FY2020 10-K)",
        "tax_rate": r4(tx20 / pt20), "tax_note": f"FY20 income taxes ${tx20:,.0f}M / loss from continuing operations before income taxes $({-pt20:,.0f})M (FY2020 10-K)",
        "prev_fy_sales_growth": pct(K20["rev"][1], K20["rev"][0]),
        "dividend_note": f"$0.475 a quarter: '{need('UT106', 'declared a dividend of $0.475 per share payable March 25, 2021 to shareowners of record at the close of business on February 26, 2021')}' (FY2020 10-K)",
        "fcf_label": "FY20", "fcf_b": round((cf20 - cx20) / 1000, 3), "fcf_note": f"cash flow from continuing operations ${cf20:,.0f}M less capital expenditures ${cx20:,.0f}M (FY2020 10-K)",
        "cash_return_text": f"share repurchase ${rp20:,.0f}M in 2020", "groups": [[nm, round(v[0] / 1000, 3), pct(v[1], v[0]) if v[1] else None] for nm, v in s20.items()], "groups_basis": "FY20 segment sales (FY2020 10-K)",
        "why": f"'{BIZ20}' '{CYC20}' (the FY2020 10-K's own word, so CYCLICAL; the kind changes the class label only)",
        "revenue_note": "net sales, USD bn, without Carrier and Otis; Raytheon Company is in from April 3, 2020, so in nine months of 2020",
        "cloud_reading": f"the FY2020 10-K names the cloud only as a place of cyber attacks, '{need('UT106', CLOUD20)}'", "theme_readings": themes("FY2020 10-K", [TXT["UT106"]], CLIM_K["UT106"])}
VINT = copy.deepcopy(old["history_vintages"]) + [vintage(s) for s in TK] + [V104, V106]
assert [x["published"] for x in VINT] == sorted(x["published"] for x in VINT)
for p in prints:                                # each Q4 release: its year is the 10-K's that follows, and it leaves the year before as the vintage in force has it
    prior = p.pop("_prior", None)
    if not prior:
        continue
    a, y, y0 = p["fy_actual"], str(p["fy"]), str(p["fy"] - 1)
    v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
    assert v["eps_normalized"].get(y) == a["eps_normalized"] and v["revenue_usd_b"][y] == a["revenue_usd_b"] and v["diluted_shares_m"][y] == a["diluted_shares_m"], p["quarter"]
    assert v["prev_fy_op_margin"] == a["op_margin"] and v["check_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], (p["quarter"], v["groups"], a["groups"])
    h = [x for x in VINT if x["published"] < p["published"]][-1]
    assert (h["eps_normalized"][y0], h["revenue_usd_b"][y0]) == prior, (p["quarter"], prior, h["eps_normalized"][y0], h["revenue_usd_b"][y0])

# ── guides ──
AD = ", the company's adjusted figure from continuing operations"
EXR = AD + ", without the purchase of Rockwell Collins"
NEW21 = "the company's adjusted EPS range is on the definition that also leaves out acquisition accounting adjustments, so it is text and no EPS figure"
GUIDES = [
    dict(fy=2018, sid="UT81", doc="Q4 2017 release", eps=[6.85, 7.10], rev=[62.5, 64], ex=AD, quote="Adjusted EPS of $6.85 to $7.10*;", more=["Total sales of $62.5 to $64.0 billion, including organic sales growth of 4 to 6 percent*;"]),
    dict(fy=2018, sid="UT83", doc="Q1 2018 release", eps=[6.95, 7.15], rev=[63, 64.5], ex=AD, quote="Adjusted EPS of $6.95 to $7.15, up from $6.85 to $7.10*;", more=["Sales of $63.0 to $64.5 billion, up from $62.5 to $64.0 billion;"]),
    dict(fy=2018, sid="UT84", doc="Q2 2018 release", eps=[7.10, 7.25], rev=[63.5, 64.5], ex=EXR, quote="Adjusted EPS of $7.10 to $7.25,* excluding Rockwell Collins, up from $6.95 to $7.15;",
         more=["Adjusted EPS dilution of $0.10 to $0.15 from the pending acquisition of Rockwell Collins, assuming a third quarter close;", "Sales of $63.5 to $64.5 billion, up from $63.0 to $64.5 billion;"],
         note="the pending purchase of Rockwell Collins is outside the figures"),
    dict(fy=2018, sid="UT85", doc="8-K of September 4, 2018", eps=[7.10, 7.25], rev=[63.5, 64.5], ex=EXR, quote="Adjusted EPS of $7.10 to $7.25,* excluding Rockwell Collins;", more=["Sales of $63.5 to $64.5 billion;"],
         note="the pending purchase of Rockwell Collins is outside the figures"),
    dict(fy=2018, sid="UT86", doc="Q3 2018 release", eps=[7.20, 7.30], rev=[64, 64.5], ex=AD, quote="Adjusted EPS of $7.20 to $7.30, up from $7.10 to $7.25;", more=["Sales of $64.0 to $64.5 billion, up from $63.5 to $64.5 billion;"]),
    dict(fy=2018, sid="UT88", doc="8-K of November 26, 2018", eps=[7.10, 7.20], rev=[64.5, 65], ex=AD + ", with Rockwell Collins",
         quote="Adjusted EPS dilution of approximately $0.10 from the acquisition, resulting in adjusted EPS of $7.10 to $7.20, down from $7.20 to $7.30*;", more=["Sales of $64.5 to $65.0 billion, up from $64.0 to $64.5 billion;"],
         note="with Rockwell Collins from the closing of the purchase"),
    dict(fy=2019, sid="UT89", doc="Q4 2018 release", eps=[7.70, 8.00], rev=[75.5, 77], ex=AD, quote="Adjusted EPS of $7.70 to $8.00, including headwinds from a higher adjusted effective tax rate ($0.15 headwind) and a stronger U.S. dollar ($0.07 headwind);",
         more=["Sales of $75.5 to $77.0 billion"], note="a full year of Rockwell Collins, purchased in November 2018, against about one month in 2018"),
    dict(fy=2019, sid="UT91", doc="Q1 2019 release", eps=[7.80, 8.00], rev=[75.5, 77], ex=AD, quote="Adjusted EPS of $7.80 to $8.00, up from $7.70 to $8.00;*",
         more=["There is no change in the Company’s previously provided 2019 expectations for sales of $75.5 to $77.0 billion,"]),
    dict(fy=2019, sid="UT92", doc="Q2 2019 release", eps=[7.90, 8.05], rev=[75.5, 77], ex=AD, quote="Adjusted EPS of $7.90 to $8.05, up from $7.80 to $8.00;*",
         more=["There is no change in the Company’s previously provided 2019 expectations for sales of $75.5 to $77.0 billion"]),
    dict(fy=2019, sid="UT93", doc="8-K of September 5, 2019", eps=[7.90, 8.05], rev=[75.5, 77], ex=AD, quote="Adjusted EPS of $7.90 to $8.05;*", more=["Sales of $75.5 to $77.0 billion, including organic sales growth of 4 to 5 percent,*"]),
    dict(fy=2019, sid="UT94", doc="Q3 2019 release", eps=[8.05, 8.15], rev=[76, 76.5], ex=AD, quote="Adjusted EPS of $8.05 to $8.15, up from $7.90 to $8.05;", more=["Sales of $76.0 to $76.5 billion versus the prior outlook of $75.5 to $77.0 billion;"]),
    dict(fy=2020, sid="UT95", doc="Q4 2019 release", eps=None, rev=None, quote="Given the upcoming portfolio actions, the outlook for sales, adjusted EPS and free cash flow for Raytheon Technologies will be provided after the merger closes.",
         note="no 2020 figure for the company; the release's outlooks for two segments give no field"),
    dict(fy=2020, sid="UT98", doc="8-K of April 3, 2020", eps=None, rev=None, quote="RTC is withdrawing the Collins Aerospace and Pratt & Whitney financial outlooks for 2020 provided in the press release furnished as Exhibit 99.1 to its Current Report on Form 8-K filed on January 28, 2020.",
         note="outlooks for two segments, which gave no field, so nothing is voided"),
    dict(fy=2020, sid="UT99", doc="Q1 2020 release", eps=None, rev=None, quote="RTC is not providing an outlook at this time and will revisit providing a 2020 outlook at our next earnings release.", note="no 2020 figure"),
    dict(fy=2021, sid="UT105", doc="Q4 2020 release", eps=None, rev=[63.4, 65.4], adj=[3.40, 3.70], quote="Sales of $63.4 - $65.4 billion", more=["Adjusted EPS of $3.40 - $3.70"], note=NEW21),
    dict(fy=2021, sid="UT107", doc="Q1 2021 release", eps=None, rev=[63.9, 65.4], adj=[3.50, 3.70], quote="Sales of $63.9 - $65.4 billion, up from $63.4 - $65.4 billion", more=["Adjusted EPS of $3.50 - $3.70, up from $3.40 - $3.70"], note=NEW21),
    dict(fy=2021, sid="UT109", doc="8-K of May 18, 2021", eps=None, rev=[63.9, 65.4], adj=[3.50, 3.70], quote="Sales of $63.9 - $65.4 billion", more=["Raytheon Technologies reaffirms its 2021 outlook:", "Adjusted EPS of $3.50 - $3.70"], note=NEW21),
    dict(fy=2021, sid="UT110", doc="Q2 2021 release", eps=None, rev=[64.4, 65.4], adj=[3.85, 4.00], quote="Sales of $64.4 - $65.4 billion, up from $63.9 - $65.4 billion", more=["Adjusted EPS of $3.85 - $4.00, up from $3.50 - $3.70"], note=NEW21),
    dict(fy=2021, sid="UT111", doc="Q3 2021 release", eps=None, rev=[64.5, 64.5], adj=[4.10, 4.20], quote="Sales of ~$64.5 billion, from $64.4 - $65.4 billion", more=["Adjusted EPS of $4.10 - $4.20, from $3.85 - $4.00"], note=NEW21),
]
guides = copy.deepcopy(old["guides"])
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []):
        need(x["sid"], t)
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"], "more_quotes": x.get("more", []), "eps_guide": x["eps"],
                   "eps_guide_note": "diluted EPS range" + x.get("ex", "") if x["eps"] else None, "rev_guide_usd_b": x["rev"], "note": x.get("note"), **({"adj_only": x["adj"]} if x.get("adj") else {})})
assert [g["published"] for g in guides] == sorted(g["published"] for g in guides)

# ── dividends: each rate from the first filing found that states it in numbers ──
DIV = copy.deepcopy(old["dividends"])
NEWDIV = (("UT87", 0.735, "declared a dividend of $0.735 per share payable December 10, 2018 to shareowners of record at the close of business on November 16, 2018"),
          ("UT100", 0.475, "declared a dividend of $0.475 per share payable June 18, 2020 to shareowners of record at the close of business on May 15, 2020"),
          ("UT108", 0.51, "declared a dividend of $0.51 per share payable June 17, 2021 to shareowners of record at the close of business on May 21, 2021"))
for sid, r, t in NEWDIV:
    DIV.append({"published": pub(sid), "source": sid, "quarterly": r, "note": f"${r:g} a quarter: '{need(sid, t)}'"})
    for s in NEW:                                # no earlier document of the range states the new rate as a dividend of the company
        if pub(s) < pub(sid) and pub(s) >= (DIV[-2]["published"] if len(DIV) > 1 else ""):
            assert not re.search(rf"(?i)declared a dividend of \${re.escape(f'{r:g}')} per share", TXT[load(s)]), (s, r)

# ── 2020-04-03: the distributions, the name and the symbol ──
Q_D = need("UT97", "Each UTC shareowner will receive one (1) share of Carrier common stock and one-half (0.5) share of Otis common stock for every one (1) share of UTC common stock")
Q_E = need("UT97", "to be made effective at 12:01 a.m. EDT on April 3, 2020 to UTC’s shareowners of record as of 5:00 p.m. EDT on March 19, 2020, the record date for the distribution")
EFF = "2020-04-03"
DIST = [{"kind": "spin-off", "name": nm, "effective": EFF, "published": pub("UT97"), "source": "UT97", "shares_per_share": k, "basis_after": WO, "note": f"'{Q_D}', '{Q_E}'"}
        for nm, k in (("Carrier Global Corporation", 1.0), ("Otis Worldwide Corporation", 0.5))]
Q_N = need("UT98", "In connection with the Merger, the Company’s name was changed to Raytheon Technologies Corporation and its common stock is listed on the New York Stock Exchange under the symbol “RTX.”")
Q_M = need("UT98P", "each share of Raytheon common stock has been converted in the merger into the right to receive 2.3348 shares of United Technologies common stock")
NAMES = [{"effective": EFF, "published": pub("UT98"), "source": "UT98", "company": RTC, "note": f"'{Q_N}'; '{Q_M}' (its press release)"}]
LIST = copy.deepcopy(old["listings"]) + [{"symbol": "RTX", "exchange": "NYSE", "published": pub("UT98"), "effective": EFF, "source": "UT98", "note": f"'{Q_N}'"}]
assert pub("UT98") == EFF and G["YSPLIT"][EFF] == 1.6954         # as retro_tool.restate_factor sets it

# ── prices: 2016-2017 to the cent against the FY2017 annual report; then the company's own total returns, which cross the distributions ──
off_ = []
qs = [l for l in ROWS["UT82"][max(i for i, l in enumerate(ROWS["UT82"]) if re.search(r"(?i)comparative stock data", l)):] if re.match(r"(?:First|Second|Third|Fourth) quarter \|", l)][:4]
for i, l in enumerate(qs):
    need("UT82", l)
    v = [float(x) for x in re.findall(r"\d*\.\d+", l)]
    for y, hi, lo in ((2017, v[0], v[1]), (2016, v[3], v[4])):
        c_ = [PX[d][2] * LATER for d in DAYS if f"{y}-{G['Q_'][i][0]}" <= d <= f"{y}-{G['Q_'][i][1]}"]
        off_ += [(y, i + 1, x, round(z, 2)) for x, z in ((hi, max(c_)), (lo, min(c_))) if abs(x - z) > 0.0051]
assert not off_, off_
tsr = need("UT106", "Raytheon Technologies Common Stock | 100.00 | 117.14 | 139.55 | 119.10 | 171.29 | 142.64")
need("UT106", "Historical stock prices presented in the chart have been adjusted to reflect the impact of the Distributions on April 3, 2020.")
ch = G["retro_tool"].chart("RTX")
day = lambda t: dt.datetime.fromtimestamp(t + ch["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
divs = sorted((day(v["date"]), v["amount"]) for v in ch["events"]["dividends"].values())
idx, val = {}, 100.0
ds_ = [d for d in DAYS if "2015-12-31" <= d <= "2020-12-31"]
dv = dict(divs)
for a, b in zip(ds_, ds_[1:]):
    val *= (PX[b][2] + dv.get(b, 0)) / PX[a][2]
    if b[:4] != (ds_[ds_.index(b) + 1][:4] if b != ds_[-1] else "x"):
        idx[b[:4]] = round(val, 2)
print("total return index, base 2015, the 10-K's:", tsr.split("|")[2:], "Yahoo's series:", idx)
assert all(abs(a - idx[y]) < 0.4 for y, a in (("2016", 117.14), ("2017", 139.55), ("2018", 119.10), ("2019", 171.29), ("2020", 142.64)))

facts = {**old, "_doc": old["_doc"].replace("(United Technologies Corporation in this range)", "(United Technologies Corporation to 2020-04-02, Raytheon Technologies Corporation after)").replace(
             "gen_rtx_2014.py (2008-2009: gen_rtx.py, 2010-2013: gen_rtx_2010.py)", "gen_rtx_2018.py (2008-2009: gen_rtx.py, 2010-2013: gen_rtx_2010.py, 2014-2017: gen_rtx_2014.py)"),
         "sources": json.loads(json.dumps(SOURCES)), "history_vintages": VINT, "prints": prints, "guides": guides, "dividends": DIV, "listings": LIST, "company_names": NAMES, "distributions": DIST}
assert "gen_rtx_2018" in facts["_doc"]
for k in old:                                    # every earlier fact unchanged, in place
    if isinstance(old[k], list):
        assert json.loads(json.dumps(facts[k]))[:len(old[k])] == old[k], k
    elif k == "sources":
        assert all(facts[k][s] == x for s, x in old[k].items())
    elif k != "_doc":
        assert facts[k] == old[k], k
if "--check" in ARGS:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
for path, x in ((OUT, facts), (os.path.join(DIR, "checklist.json"), G["CHECK"]), (os.path.join(DIR, "adjusted_margins_2018.json"), ADJM)):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(x, fh, ensure_ascii=False, indent=1)
        if path == OUT:
            fh.write("\n")
print(f"{len(facts['sources'])} sources, {len(VINT)} vintages, {len(prints)} prints, {len(guides)} guides, {sum(map(len, G['CHECK'].values()))} strings on the checklist")
