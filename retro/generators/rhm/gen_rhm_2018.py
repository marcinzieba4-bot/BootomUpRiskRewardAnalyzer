#!/usr/bin/env python3
"""
Extend retro/facts/RHM.json (Rheinmetall AG; Xetra: RHM) with 2018-2021, from Rheinmetall's own reports and releases.

    python3 -I retro/generators/rhm/gen_rhm_2018.py DIR [--check]

DIR holds the documents and their text (fetch_rhm.py). gen_rhm_2014.py is run first, in memory (it runs the two before it), and its 2008-2017
facts must be byte for byte the committed ones (BASE_SHA); this file only appends to them. Every figure is read from its own labelled row, every
rate is computed, every quotation is asserted in its own document. Writes DIR/checklist_rhm.json for all four parts. A later range appends to
this sheet (a gen_rhm_2022.py): keep it byte-stable.
"""
import contextlib
import hashlib
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "2cc2cc5aa19f6dbdf7a37f800047fdaf85a2383fa5a35e736679b72183c9beaa"      # sha256 of the sheet gen_rhm_2014.py writes
g = {"__name__": "gen_rhm_2014", "__file__": os.path.join(HERE, "gen_rhm_2014.py")}
CHECK, argv = "--check" in sys.argv, sys.argv
sys.argv = [g["__file__"], argv[1], "--check"]                       # the base generator, writing nothing
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "the 2008-2017 facts differ from the committed ones"
F = json.loads(g["out"])
g0 = g["g0"]                                                         # gen_rhm.py's own names
quote, said, text, pct, yy, next_day, one, URLS, CLOSES, PUB, FLOW, DOCS = (g0[k] for k in (
    "quote", "said", "text", "pct", "yy", "next_day", "one", "URLS", "CLOSES", "PUB", "FLOW", "DOCS"))
take, lines, nums = g["take"], g["lines"], g["nums"]
S = said

own = "This report was published on {}"
PRESS = "press release; the page prints its day and no hour"
ADD = {     # id: (file, title, day, (file, words that give the day), supports)
    "RM60": ("pr_2018-03-01", "Rheinmetall press release of 2018-03-01: preliminary figures for 2017", "2018-03-01", ("pr_2018-03-01", "01/03/2018 | Press release"),
             "preliminary sales, operating result and EBIT of 2017; no earnings per share"),
    "RM61": ("adhoc_1047830", "Rheinmetall ad hoc release of 2018-03-14: preferred supplier for Australia's Land 400 project", "2018-03-14", ("adhoc_1047830", "14-March-2018 / 07:27 CET/CEST"),
             "exclusive final negotiations over more than 200 Boxer vehicles, about EUR 2 billion"),
    "RM62": ("ar2017", "Rheinmetall Annual Report 2017", "2018-03-15", ("ar2017", own.format("March 15, 2018.")),
             "the year 2017, group and sectors; the seven-year table 2011-2017; the proposed dividend; the 2018 forecast"),
    "RM63": ("q1-2018", "Rheinmetall report on Q1/2018", "2018-05-04", ("q3-2017", "May 4, 2018 Report on Q1/2018"),
             "three months of 2018 and 2017, group and sectors; the 2018 forecast"),
    "RM64": ("q2-2018", "Rheinmetall report on H1/2018", "2018-08-02", ("q1-2018", "August 2, 2018 Report on Q2/2018"),
             "six months of 2018 and 2017, group and sectors; the narrowed 2018 forecast"),
    "RM65": ("q3-2018", "Rheinmetall report on 3Q/2018", "2018-11-08", ("q2-2018", "November 8, 2018 Report on Q3/2018"),
             "nine months of 2018 and 2017, group and sectors; the lowered 2018 sales forecast"),
    "RM66": ("adhoc_1047827", "Rheinmetall ad hoc release of 2018-11-26: talks about a stake in KNDS", "2018-11-26", ("adhoc_1047827", "26-Nov-2018 / 16:07 CET/CEST"),
             "talks with Wegmann about its stake in KNDS, the parent of Krauss-Maffei Wegmann"),
    "RM67": ("pr_2019-03-01", "Rheinmetall press release of 2019-03-01: provisional figures for 2018", "2019-03-01", ("pr_2019-03-01", "01/03/2019 | Press release"),
             "provisional sales, operating result and EBIT of 2018; no earnings per share"),
    "RM68": ("ar2018", "Rheinmetall Annual Report 2018", "2019-03-13", ("ar2018", own.format("March 13, 2019.")),
             "the year 2018, group and sectors; the seven-year table 2012-2018; the proposed dividend; the 2019 forecast"),
    "RM69": ("q1-2019", "Rheinmetall report on Q1/2019", "2019-05-09", ("q3-2018", "May 9, 2019 Report on Q1/2019"),
             "three months of 2019 and 2018, group and sectors; the 2019 forecast"),
    "RM70": ("q2-2019", "Rheinmetall report on H1/2019", "2019-08-01", ("q1-2019", "August 1, 2019 Report on Q2/2019"),
             "six months of 2019 and 2018, group and sectors; the narrowed 2019 forecast"),
    "RM71": ("adhoc_1047824", "Rheinmetall ad hoc release of 2019-09-26: malware at Rheinmetall Automotive", "2019-09-26", ("adhoc_1047824", "26-Sep-2019 / 18:23 CET/CEST"),
             "disrupted production in Brazil, Mexico and the USA, EUR 3 to 4 million a week"),
    "RM72": ("q3-2019", "Rheinmetall report on 3Q/2019", "2019-11-07", ("q2-2019", "November 7, 2019 Report on Q3/2019"),
             "nine months of 2019 and 2018, group and sectors; the lowered 2019 sales forecast"),
    "RM73": ("pr_2020-03-02", "Rheinmetall press release of 2020-03-02: provisional figures for 2019", "2020-03-02", ("pr_2020-03-02", "02/03/2020 | Press release"),
             "the year 2019: sales, operating result, EBIT, earnings after taxes and earnings per share, sales by sector, the Defence order backlog"),
    "RM74": ("ar2019", "Rheinmetall Annual Report 2019", "2020-03-18", ("ar2019", own.format("March 18, 2020.")),
             "the year 2019, group and sectors; the seven-year table 2013-2019; the proposed dividend; the 2020 forecast"),
    "RM75": ("q1-2020", "Rheinmetall report on Q1/2020", "2020-05-08", ("pr_2020-05-08", "08/05/2020 | Press release Rheinmetall in the first quarter of 2020"),
             "three months of 2020 and 2019, group and sectors; the outlook given up for the group"),
    "RM76": ("adhoc_1047821", "Rheinmetall ad hoc release of 2020-07-27: impairment charges for Automotive", "2020-07-27", ("adhoc_1047821", "27-Jul-2020 / 16:10 CET/CEST"),
             "impairment charges of EUR 300 million in Q2 2020 and restructuring provisions of EUR 40 million"),
    "RM77": ("q2-2020", "Rheinmetall report on H1/2020", "2020-08-06", ("q1-2020", "August 6, 2020 Report on H1/2020"),
             "six months of 2020 and 2019, group and sectors; no outlook for the group"),
    "RM78": ("q3-2020", "Rheinmetall report on 3Q/2020", "2020-11-06", ("q2-2020", "November 6, 2020 Report on Q3/2020"),
             "nine months of 2020 and 2019, group and sectors; a new 2020 forecast"),
    "RM79": ("pr_2021-02-05", "Rheinmetall press release of 2021-02-05: strategy update", "2021-02-05", ("pr_2021-02-05", "05/02/2021 | Press release Strategy update"),
             "five divisions in place of the two sectors; the pistons unit a non-core business; financial targets for 2025"),
    "RM80": ("pr_2021-03-18", "Rheinmetall press release of 2021-03-18: the year 2020", "2021-03-18", ("pr_2021-03-18", "18/03/2021 | Press release"),
             "earnings per share of 2020 adjusted for special items, and the special items"),
    "RM81": ("ar2020", "Rheinmetall Annual Report 2020", "2021-03-18", ("ar2020", own.format("March 18, 2021.")),
             "the year 2020, group and sectors; the seven-year table 2014-2020; the proposed dividend; the 2021 forecast"),
    "RM82": ("adhoc_1047818", "Rheinmetall ad hoc release of 2021-04-20: preliminary figures for Q1/2021", "2021-04-20", ("adhoc_1047818", "20-Apr-2021 / 15:19 CET/CEST"),
             "preliminary sales and operating result of the quarter; the 2021 forecast repeated"),
    "RM83": ("q1-2021", "Rheinmetall report on Q1/2021", "2021-05-06", ("q1-2021", "This quarterly report was published on May 6, 2021."),
             "three months of 2021 and 2020, group and divisions; the 2021 forecast without the pistons business"),
    "RM84": ("adhoc_1047815", "Rheinmetall ad hoc release of 2021-08-03: first half and a value adjustment", "2021-08-03", ("adhoc_1047815", "03-Aug-2021 / 17:29 CET/CEST"),
             "a further value adjustment of EUR 110 million on the pistons business; the annual forecast unaffected"),
    "RM85": ("q2-2021", "Rheinmetall report on H1/2021", "2021-08-05", ("q2-2021", "This half-yearly financial report was published on August 5, 2021."),
             "six months of 2021 and 2020, continuing operations, group and divisions; the 2021 forecast"),
    "RM86": ("adhoc_1047812", "Rheinmetall ad hoc release of 2021-10-28: the 2021 forecast changed", "2021-10-28", ("adhoc_1047812", "28-Oct-2021 / 13:26 CET/CEST"),
             "the lowered 2021 sales forecast and the margin at the upper end; preliminary sales and operating result of Q3"),
    "RM87": ("q3-2021", "Rheinmetall statement on 3Q/2021", "2021-11-05", ("q3-2021", "This quarterly statement was published on November 5, 2021."),
             "nine months of 2021 and 2020, continuing operations, group and divisions; the 2021 forecast"),
}
DOCS.update(ADD)
SAME_DAY = []
for sid, (f, title, day, ev, sup) in ADD.items():
    quote(*ev)
    how = "its own date" if f == ev[0] else "as the press release of that day says" if ev[0].startswith("pr_") else f"as the report {ev[0][:2].upper()}/{ev[0][3:]} says"
    hour, pub, counts = "no hour is stated", next_day(day), "it counts from the next Xetra trading day"
    if f.startswith("adhoc"):
        hhmm = re.search(r"/ (\d\d:\d\d) CET/CEST Disclosure of an inside information", text(sid)).group(1)
        quote(sid, f"{hhmm} CET/CEST Disclosure of an inside information")
        assert day in CLOSES
        if hhmm < "17:20":                             # r2: a release before the open or in trading hours is public by that day's close
            pub, hour, counts = day, f"sent at {hhmm}, before the close", "public by that day's Xetra close, so it counts from that day"
            SAME_DAY.append(sid)
        elif hhmm < "17:40":                           # within minutes of the close: it can only lag
            hour = f"sent at {hhmm}, as Xetra trading ends"
        else:
            hour = f"sent at {hhmm}, after the close"
    F["sources"][sid] = {"published": pub, "release_time": f"released {day} ({how}); {hour}; {counts}",
                         "title": title, "url": URLS[next(k for k in URLS if k.startswith(f + "."))], "supports": sup, "file": f + ".txt"}
    PUB[sid] = pub
assert SAME_DAY == ["RM61", "RM66", "RM76", "RM82", "RM86"], SAME_DAY


# ══ reading: rows of the segment tables, where a dash alone is a zero ══
def cells(s):
    return nums(re.sub(r"(?<=\s)[-–](?=\s|$)", "0", s))


def row(sid, label, n, first=0, last=None, k=0):
    """The last n numbers of the k-th line that starts with label (a dash is zero); a note's number may stand first."""
    hits = []
    for i, l in enumerate(text(sid).splitlines()[first:last], first):
        m = re.match(rf"\s*(?:{label})(?=\s)", l)
        if m:
            v = cells(l[m.end():])
            if len(v) in (n, n + 1):
                hits.append((i, l, v[-n:]))
    i, l, v = hits[k]
    quote(sid, l.strip())
    return i, v


def sectors(sid, group, sales_label):
    """Sales, EBIT, EBT and order backlog by sector: Automotive, Defence, others, group; this year and last. Defence is the one with the larger backlog."""
    ls = text(sid).splitlines()
    i0 = next(i for i, l in enumerate(ls) if re.match(rf"\s*{sales_label}\s", l) and len(cells(l[l.index("ales") + 4:])) == 8
              and all(abs(a - b) <= 1 for a, b in zip(cells(l[l.index("ales") + 4:])[-2:], group["sales_m"])))
    r = {"sales": row(sid, sales_label, 8, i0, i0 + 1)[1]}
    for k, lab in (("ebit", "EBIT"), ("ebt", "EBT"), ("bl", r"Order backlog (?:March 31|June 30|September 30|Sept\. 30|December 31|Dec\. 31)")):
        r[k] = row(sid, lab, 8, i0, i0 + 34)[1]
    for k, v in r.items():
        assert all(abs(v[i] + v[2 + i] + v[4 + i] - v[6 + i]) <= 1.01 for i in (0, 1)), (sid, k, v)
    assert r["ebit"][6:] == group["ebit_m"] and r["ebt"][6:] == group["ebt_m"], (sid, r, group)
    a, d = (0, 2) if r["bl"][2] > r["bl"][0] else (2, 0)
    assert min(r["bl"][d:d + 2]) > 6000 > 600 > max(r["bl"][a:a + 2]), (sid, r["bl"])
    return {"df_sales_m": r["sales"][d:d + 2], "df_ebit_m": r["ebit"][d:d + 2], "au_sales_m": r["sales"][a:a + 2], "au_ebit_m": r["ebit"][a:a + 2],
            "backlog_m": r["bl"][d:d + 2]}


# ══ the four annual reports: the seven-year table and the segment report ══
YEAR = {"RM62": 2017, "RM68": 2018, "RM74": 2019, "RM81": 2020}
T, ANN = {}, {}
for sid, y in YEAR.items():
    ys = [str(k) for k in range(y, y - 7, -1)]
    r = {}
    for k, lab in (("sales", r"Sales\s+€ million"), ("op", r"Operating result\s+€ million"), ("op_margin", r"Operating result margin\s+%"), ("ebit", r"EBIT\s+€ million"),
                   ("ebt", r"EBT\s+€ million"), ("net", r"Net income\s+€ million"), ("eps", r"Earnings per share\s+€"), ("dps", r"Dividend per share\s+€"),
                   ("close", r"Stock price \(Dec\. 31\)\s+€")):
        r[k] = dict(zip(ys, take(sid, lab, 7, last=60)))
    y1, y0 = str(y), str(y - 1)
    T[sid] = r
    grp = {k + "_m": [r[k][y1], r[k][y0]] for k in ("sales", "ebit", "ebt", "net")}
    ANN[sid] = {**grp, "eps": [r["eps"][y1], r["eps"][y0]], **sectors(sid, grp, "External sales")}
RESTATED = {}
allT = {**g["allT"], **T}
LINE = list(allT)
for a, b in zip(LINE[LINE.index("RM56"):], LINE[LINE.index("RM56") + 1:]):
    for k in ("sales", "ebit", "ebt", "net", "eps", "dps", "op", "op_margin"):
        for y in set(allT[a].get(k, {})) & set(allT[b][k]):
            if allT[a][k][y] != allT[b][k][y]:
                RESTATED[f"{b} {k} {y}"] = [allT[a][k][y], allT[b][k][y]]
assert RESTATED == {"RM74 op 2018": [492.0, 491.0]}, RESTATED

# ══ the twelve interim reports ══
P_ = {**g["P_"], **ANN}
WORDS = {"RM63": ("Q1 2018", 2018, 1), "RM64": ("Q2 2018", 2018, 2), "RM65": ("Q3 2018", 2018, 3), "RM69": ("Q1 2019", 2019, 1), "RM70": ("Q2 2019", 2019, 2),
         "RM72": ("Q3 2019", 2019, 3), "RM75": ("Q1 2020", 2020, 1), "RM77": ("Q2 2020", 2020, 2), "RM78": ("Q3 2020", 2020, 3), "RM83": ("Q1 2021", 2021, 1),
         "RM85": ("Q2 2021", 2021, 2), "RM87": ("Q3 2021", 2021, 3)}
DIVISIONS = ("Vehicle Systems", "Weapon and Ammunition", "Electronic Solutions", "Sensors and Actuators", "Materials and Trade")
QCOL = {}


def divisions(sid, group, head, sales_label, last_col):
    """2021: five divisions in place of the two sectors, one table for this period and one for the year before. Defence is the first three (the Defence
    segment 'was divided into the three'), Automotive the other two, and the pistons business where the table still holds it."""
    out = {"df_sales_m": [], "df_ebit_m": [], "au_sales_m": [], "au_ebit_m": []}
    n = 7 + last_col
    for j, h in enumerate(head):
        i0 = next(i for i, l in enumerate(text(sid).splitlines()) if re.match(rf"\s*{h}\s*$", l) and i > 600)
        quote(sid, h)
        s, e = row(sid, sales_label, n, i0, i0 + 14)[1], row(sid, "EBIT", n, i0, i0 + 18)[1]
        assert (s[-1], e[-1]) == (group["sales_m"][j], group["ebit_m"][j]) and abs(sum(s[:-1]) - s[-1]) <= 2 and abs(sum(e[:-1]) - e[-1]) <= 2, (sid, h, s, e)
        for k, v in (("sales", s), ("ebit", e)):
            out[f"df_{k}_m"].append(sum(v[:3]))
            out[f"au_{k}_m"].append(sum(v[3:-2]))
    return out


NET = r"Earnings after tax(?:es)?|Earnings from continuing operations"
for sid, (q, fy, n) in WORDS.items():
    four = n > 1
    head = {}
    for k, lab in (("sales_m", r"Sales\s+€ million"), ("ebit_m", r"EBIT\s+€ million"), ("ebt_m", r"EBT\s+€ million"), ("net_m", rf"(?:{NET})\s+€ million"),
                   ("eps", r"Earnings per share(?: from continuing operations)?\s+(?:€|EUR)")):
        i, l, v = lines(sid, lab, last=96)[0]
        quote(sid, l.strip())
        assert len(v) == (4 if four else 2), (sid, k, v)
        head[k] = v
    if fy == 2021 and four:
        quote(sid, next(l for l in text(sid).splitlines() if re.match(r"\s*Earnings per share from continuing operations\s+EUR", l)).strip())
    tot = {k: (v[2:4] if four else v[0:2]) for k, v in head.items()}
    if four:
        QCOL[sid] = {k: v[0:2] for k, v in head.items()}
    if fy < 2021:
        sec = sectors(sid, tot, "Sales" if sid in ("RM77", "RM78") else "External sales")
    else:
        heads = {"RM83": ("Segment report for Q1/2021", r"Segment report for Q1/20201\)"), "RM85": ("Segment report H1 2021", "Segment report H1 2020"),
                 "RM87": ("Segment report Q1 - Q3 2021", "Segment report Q1 - Q3 2020")}[sid]
        if sid == "RM83":                              # the first quarter still holds the pistons business and prints segment sales
            t = text(sid)
            i1, i2 = (next(i for i, l in enumerate(t.splitlines()) if re.match(rf"\s*{h}\s*$", l)) for h in heads)
            quote(sid, "Segment report for Q1/2021"), quote(sid, "Segment report for Q1/2020")
            quote(sid, "The former Pistons unit will be continued as a non-core business.")
            s = [row(sid, "Sales", 8, i, i + 12)[1] for i in (i1, i2)]
            e = [row(sid, "EBIT", 8, i, i + 16)[1] for i in (i1, i2)]
            assert all((s[j][-1], e[j][-1]) == (tot["sales_m"][j], tot["ebit_m"][j]) and abs(sum(s[j][:-1]) - s[j][-1]) <= 2 and abs(sum(e[j][:-1]) - e[j][-1]) <= 2 for j in (0, 1)), (s, e)
            sec = {"df_sales_m": [sum(x[:3]) for x in s], "df_ebit_m": [sum(x[:3]) for x in e], "au_sales_m": [sum(x[3:6]) for x in s], "au_ebit_m": [sum(x[3:6]) for x in e]}
        else:
            sec = divisions(sid, tot, heads, "External sales", 0)
            QCOL[sid].update(divisions(sid, QCOL[sid], [h.replace("H1", "Q2").replace("Q1 - Q3", "Q3") for h in heads], "External sales", 0))
        bl = [(l, v) for _, l, v in lines(sid, r"Order backlog \((?:March 31|June 30|September 30)\)(?:\s+€ million)?") if len(v) == 3]
        assert len(bl) == 3 and all(abs(v[0] - v[1] - v[2]) <= 1 for _, v in bl), (sid, bl)
        for l, _ in bl:
            quote(sid, l.strip())
        sec["backlog_m"] = [sum(v[j] for _, v in bl) for j in (0, 1)]
    P_[sid] = {**tot, **sec}
quote("RM85", "The Defence segment, which had been reportable until December 31, 2020, was divided into the three")
quote("RM85", "reportable Vehicle Systems, Weapon and Ammunition, and Electronic Solutions segments.")
quote("RM85", "restated accordingly, applying IFRS 5.")

NEXT = {"RM62": ("Q1 2018 print (May 4, 2018)", "q3-2017", "May 4, 2018 Report on Q1/2018"), "RM63": ("Q2 2018 print (August 2, 2018)", "q1-2018", "August 2, 2018 Report on Q2/2018"),
        "RM64": ("Q3 2018 print (November 8, 2018)", "q2-2018", "November 8, 2018 Report on Q3/2018"),
        "RM65": ("Q4 2018 print (March 13, 2019)", "q3-2018", "March 13, 2019 Publication of the 2018 annual report"),
        "RM68": ("Q1 2019 print (May 9, 2019)", "q3-2018", "May 9, 2019 Report on Q1/2019"), "RM69": ("Q2 2019 print (August 1, 2019)", "q1-2019", "August 1, 2019 Report on Q2/2019"),
        "RM70": ("Q3 2019 print (November 7, 2019)", "q2-2019", "November 7, 2019 Report on Q3/2019"),
        "RM72": ("Q4 2019 print (March 18, 2020)", "q3-2019", "March 18, 2020 Publication of the 2019 annual report"),
        "RM73": ("Q1 2020 print (April 30, 2020)", "q3-2019", "April 30, 2020 Report on Q1/2020"), "RM74": ("Q1 2020 print (April 30, 2020)", "q3-2019", "April 30, 2020 Report on Q1/2020"),
        "RM75": ("Q2 2020 print (August 6, 2020)", "q1-2020", "August 6, 2020 Report on H1/2020"), "RM77": ("Q3 2020 print (November 6, 2020)", "q2-2020", "November 6, 2020 Report on Q3/2020"),
        "RM78": ("Q4 2020 print (March 18, 2021)", "q3-2020", "March 18, 2021 Publication of the 2020 annual report"),
        "RM81": ("Q1 2021 print (May 6, 2021)", "q3-2020", "May 6, 2021 Report on Q1/2021"), "RM83": ("Q2 2021 print (August 5, 2021)", "q1-2021", "August 5, 2021 Report on H1/2021"),
        "RM85": ("Q3 2021 print (November 5, 2021)", "q2-2021", "November 5, 2021 Report on Q3 2021"),
        "RM87": ("Q4 2021 print (March 17, 2022)", "q3-2021", "March 17, 2022 Publication of the 2021 annual report")}
LESS = {"RM62": "RM59", "RM64": "RM63", "RM65": "RM64", "RM68": "RM65", "RM70": "RM69", "RM72": "RM70", "RM73": "RM72", "RM74": "RM72", "RM77": "RM75", "RM78": "RM77",
        "RM81": "RM78", "RM85": "RM83", "RM87": "RM85"}
PER = {2: "six months", 3: "nine months", 4: "year"}
# no interim report of the range prints a share count: a quarter takes the shares outstanding at the last count an annual report gives
quote("RM62", "divided into 43,558,850 no-par value shares (shares with no nominal value).")
ISSUED = 43.558850
C17 = (0.679709, "RM62", "either, the holding amounted to 679,709 shares or 1.6% at the end of the 2017 reporting period.", "at the end of 2017")
C18 = (0.577056, "RM68", "purposes. As of December 31, 2018, the portfolio of treasury shares amounted to 577,056 shares", "at the end of 2018")
C19 = (0.475608, "RM74", "purposes. As of December 31, 2019, the portfolio of treasury shares amounted to 475,608 shares", "at the end of 2019")
C20 = (0.361392, "RM81", "treasury shares amounted to 361,392 shares with acquisition costs of €13 million.", "at the end of 2020")
COUNT = {"RM63": C17, "RM64": C17, "RM65": C17, "RM69": C18, "RM70": C18, "RM72": C18, "RM73": C18, "RM75": C19, "RM77": C19, "RM78": C19, "RM83": C20, "RM85": C20, "RM87": C20}

# the press release of 2020-03-02 gives 2019's sales, EBIT, net income and EPS, sales by sector and the Defence backlog; neither EBT nor a sector's EBIT
R = "RM73"
quote(R, "Rheinmetall generated consolidated sales of €6,255 million in 2019. This is growth of €107 million or 1.7% compared to the previous year’s figure of €6,148 million.")
quote(R, "Including positive special items of €7 million net, reported EBIT amounts to €512 million.")
quote(R, "Reported EBIT amounted to €518 million in 2018")
quote(R, "earnings after taxes amounted to €354 million in the past fiscal year and were therefore unchanged year on year")
quote(R, "earnings per share for 2019 amounted to €7.77 (2018: €7.10)")
quote(R, "The sector’s sales sank from €2,930 million to €2,736 million")
quote(R, "In 2019, the sector generated sales of €3,522 million. This equates to growth of 9.4% or €301 million compared to the previous year (€3,221 million).")
quote(R, "increased to a new record of €10,399 million as of December 31, 2019, which equates to growth of 21% after €8,577 million at the end of the previous year")
quote(R, "The Rheinmetall Group increased its operating margin slightly to 8.1% in fiscal 2019, compared to 8.0% in the previous year.")
quote(R, "Rheinmetall will release the final business figures and the outlook for fiscal 2020 on March 18, 2020.")
MISSING = ("ebt_m", "df_ebit_m", "au_ebit_m")
P_[R] = {"sales_m": [6255.0, 6148.0], "ebit_m": [512.0, 518.0], "net_m": [354.0, 354.0], "eps": [7.77, 7.10], "df_sales_m": [3522.0, 3221.0], "au_sales_m": [2736.0, 2930.0],
         "backlog_m": [10399.0, 8577.0], **{k: None for k in MISSING}}
assert all(P_[R][k] == ANN["RM74"][k] for k in P_[R] if P_[R][k] and k != "eps") and P_[R]["eps"] == ANN["RM74"]["eps"]

NEW = {}
for sid in NEXT:
    q, fy, n = WORDS.get(sid) or (f"Q4 {YEAR.get(sid, 2019)}", YEAR.get(sid, 2019), 4)
    less, (nxt, nf, nw) = LESS.get(sid), NEXT[sid]
    quote(nf, nw)
    c, l = P_[sid], P_[less] if less else None
    note = ""
    if sid == "RM85":
        # the H1/2021 report leaves the pistons business out (discontinued), the report on Q1/2021 holds it: the first quarter on the same basis is the
        # six months less the quarter's own column (the H1/2014 encoding)
        l = {k: [c[k][i] - QCOL[sid][k][i] for i in (0, 1)] for k in [*FLOW, "eps"]}
        assert all(0 <= P_["RM83"]["sales_m"][i] - l["sales_m"][i] <= 160 for i in (0, 1)), l
        note = "; the first quarter is taken without the pistons business, as the H1 report's own quarter column implies"
    if fy == 2021:
        note += ("; the report has divisions in place of the two sectors: Defence is Vehicle Systems, Weapon and Ammunition and Electronic Solutions, Automotive is Sensors and Actuators, "
                 "Materials and Trade" + (" and the pistons business" if n == 1 else ", continuing operations only"))
    gone = MISSING if sid == "RM73" else ()
    sub = lambda k, i: None if k in gone else c[k][i] - (l[k][i] if l else 0.0)
    raw = {k: None if k in gone else [sub(k, i) for i in (0, 1)] for k in FLOW}
    raw["backlog_m"] = c["backlog_m"]
    raw["period"] = {k: c[k] for k in FLOW}
    raw["less"] = {k: None if k in gone else l[k] for k in FLOW} if l else None
    eps, how = [round(c["eps"][i] - (l["eps"][i] if l else 0.0), 2) for i in (0, 1)], "as printed"
    if n in (2, 3):                                    # the report's own column for the quarter: every flow agrees to EUR 1M, EPS is taken from it
        qc = QCOL[sid]
        for k in ("sales_m", "ebit_m", "ebt_m", "net_m"):
            assert all(abs(qc[k][i] - raw[k][i]) <= 1.01 for i in (0, 1)), (q, k, qc[k], raw[k])
        assert all(abs(qc["eps"][i] - eps[i]) <= 0.021 for i in (0, 1)), (q, qc["eps"], eps)
        eps = qc["eps"]
    elif n == 4:
        how = "the year less nine months"
    if sid in COUNT:
        tr, src_, words, when = COUNT[sid]
        quote(src_, words)
        shares, basis = ISSUED - tr, f"shares outstanding {when} (43,558,850 less {round(tr * 1e6):,} treasury shares)"
    else:
        shares, basis = take(sid, r"Weighted number of shares (?:in millions|million)", 2)[0], "weighted average of the year"
    m = [raw["ebit_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    t = [raw["ebt_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)] if raw["ebt_m"] else None
    gr = pct(*raw["sales_m"])
    opt = lambda k: pct(*raw[k]) if raw[k] else None
    NEW[sid] = {
        "quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "less_source": less, "release": f"released {ADD[sid][2]}",
        "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw,
        "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": gr, "df_pct": opt("df_ebit_m"), "au_pct": opt("au_ebit_m"),
        "bl_pct": pct(*raw["backlog_m"]), "ebit_margin": round(m[0], 2), "ebit_margin_bp": round((m[0] - m[1]) * 100, 1),
        "pretax_margin": round(t[0], 2) if t else None, "pretax_margin_bp": round((t[0] - t[1]) * 100, 1) if t else None, "eps_q": eps[0], "eps_q_prior": eps[1], "eps_how": how,
        "shares_m": round(shares, 3), "shares_basis": basis, "lc_pct": gr, "lc_note": f"sales {gr:+.1f}% as reported",
        "factors_note": (f"Defence sales {pct(*raw['df_sales_m']):+.1f}%, Automotive {pct(*raw['au_sales_m']):+.1f}%"
                         + (f"; the quarter is the {PER[n]} less the {'nine' if n == 4 else 'six' if n == 3 else 'three'} months before" if less else "") + note),
        "next_print": nxt}
    if sid == R:
        p = NEW[sid]
        p["factors_note"] += "; the release gives neither pre-tax earnings nor a sector's EBIT"
        p["fy_actual"] = {"fy": 2019, "fy_label": "FY19", "eps_normalized": 7.77, "revenue_eur_b": 6.255, "sales_growth": 1.7, "ebit_margin": 8.19, "op_margin": 8.1,
                          "groups": [["Defence", 3.522, 9.3], ["Automotive", 2.736, -6.6]], "groups_basis": "FY19 sales by sector (press release of March 2, 2020)",
                          "normalization_note": "2019 is €7.77 as the press release of March 2, 2020 gives it"}
        a = p["fy_actual"]
        assert (a["sales_growth"], a["ebit_margin"]) == (pct(6255, 6148), round(512 / 6255 * 100, 2)) and [x[2] for x in a["groups"]] == [pct(3522, 3221), pct(2736, 2930)], a
F["prints"] += list(NEW.values())

# ══ special items: 2017 to 2019 are small; 2020 has a company figure per share without them ══
SH = {**g["SH"], **{str(y): take(sid, r"Weighted number of shares (?:in millions|million)", 2)[0] for sid, y in YEAR.items()}}
quote("RM80", "The operating result in fiscal 2020 was adjusted for special items totaling €337 million.")
quote("RM80", "non-cash impairment of €300 million that was incurred in the Automotive sector")
quote("RM80", "This results in earnings per share of €-0.62, compared with €7.77 in the previous year. In fiscal year 2020, earnings per share adjusted for special items amounted to €5.88.")
ADJ20 = 5.88
F["one_off_tests_2017_2020"] = {}
for y, sid in (("2017", "RM62"), ("2018", "RM68"), ("2019", "RM74"), ("2020", "RM81")):
    t = T[sid]
    items = t["ebit"][y] - t["op"][y]
    without = round(t["eps"][y] - items * 0.7 / SH[y], 2)              # the special items after 30% tax: a test only, never an input
    F["one_off_tests_2017_2020"][y] = {"ebit_m": t["ebit"][y], "special_items_m": items, "operating_result_m": t["op"][y], "net_income_m": t["net"][y], "eps": t["eps"][y],
                                       "eps_without_items_30pct_tax": without, "source": sid, "kept": "as the company adjusts it" if y == "2020" else "as reported"}
    assert (abs(items) < 0.1 * t["net"][y] and 0.9 < t["eps"][y] / without < 1.1) or y == "2020", (y, items, without)
F["one_off_tests_2017_2020"]["2020"].update(company_adjusted_eps=ADJ20, company_adjusted_source="RM80")
assert T["RM81"]["eps"]["2020"] == -0.62 and abs(F["one_off_tests_2017_2020"]["2020"]["eps_without_items_30pct_tax"] - ADJ20) < 1.1

# ══ the annual vintages ══
CYC = {s: len(re.findall(r"cyclic", text(s), re.I)) for s in YEAR}
assert CYC == {"RM62": 0, "RM68": 0, "RM74": 0, "RM81": 2}, CYC
quote("RM81", "was extremely sluggish in 2020 for cyclical reasons,"), quote("RM81", "mand for industrial metals as a cyclical raw material.")
DEF = {s: "'" + said(s, "Defence’s business areas are not directly dependent on the state of the economy.") + "'" for s in YEAR}
AUT = {"RM62": S("RM62", "Rheinmetall Automotive’s business performance is largely determined by the development of our inter=|national customers’ production and sales figures."),
       "RM68": S("RM68", "Rheinmetall Automotive’s business performance is largely determined by the development of our|international customers’ production and sales figures."),
       "RM74": S("RM74", "Sales performance in the Automotive sector is strongly influenced by production trends in the automo=|tive markets in Europe, North America and Asia"),
       "RM81": S("RM81", "Sales performance in the Automotive sector is strongly influenced by production trends in the automo=|tive markets in Europe, North America and Asia")}
fix = lambda s: s.replace("inter-national", "international").replace("automo-tive", "automotive")
WHY = {s: f"{DEF[s]} '{fix(AUT[s])}' (Annual Report {YEAR[s]})" + g0["DUR"] for s in YEAR}
WHY["RM81"] = (f"{DEF['RM81']} '{fix(AUT['RM81'])}' (Annual Report 2020); DURABLE: the report says cyclical of the car industry's production in 2020 and of metals, not of Rheinmetall's own "
               "business (CYCLICAL needs the company's own word for it), so the kind is the label only")
OUT_ = "read as out of scope: its registered scope names no defence or automotive supply business, and the Annual Report {} nowhere contains the word {}"
SEEN = {**g["SEEN"], "CRYPTO": (r"\bcrypto|\bbitcoin|\bblockchain", "crypto, bitcoin or blockchain")}
CLOUDY = "read as out of scope: its registered scope names no defence or automotive supply business, and the Annual Report {} names cloud technology only among the risks of its own IT ('{}')"
for sid in ("RM74", "RM81"):
    assert len(re.findall(r"\bcloud\b", text(sid), re.I)) == 1
CLOUD_Q = {"RM74": S("RM74", "the use of|new forms of technology (e.g. cloud technology, software-defined networks) entails new risks."),
           "RM81": S("RM81", "the use of new forms|of technology (e.g. cloud technology, software-defined networks) entails new risks.")}
EN = "read as out of scope: its registered scope is oil, gas and coal reserves and refining, and the Annual Report {} names no such business of Rheinmetall's; it says of its own market that '{}'"
ENERGY = {"RM62": S("RM62", "The proportion of vehicles that rely solely on a combustion engine will decline in the medium to"),
          "RM68": S("RM68", "The proportion of vehicles that rely solely on a combustion engine will decline in the medium to|long term"),
          "RM74": S("RM74", "proportion of vehicles that rely solely on a combustion engine will decline in the medium to long|term"),
          "RM81": S("RM81", "All-electric mobility will also become increasingly wide=|spread.").replace("wide-spread", "widespread")}
ENERGY["RM62"] += " " + S("RM62", "long term")
# EV names auto parts suppliers, so it is in scope: each report's own risk report on the change of drive systems
EV = {"RM68": ("Annual Report 2018", S("RM68", "Upheaval is expected|in the automotive and automotive supply industries due, among other things, to new drive concepts.") + " "
               + S("RM68", "Hybridization and electromobility require new vehicle components, making it necessary to redefine the|classic technology and supply chain relationships between manufacturers and suppliers."),
               S("RM68", "As a specialist in the field of drive systems we see far more opportunities than risks in any extended|portfolio.")),
      "RM74": ("Annual Report 2019", S("RM74", "Upheaval is expected in the automotive and automotive supply industries|due, among other things, to new drive concepts.") + " "
               + S("RM74", "Hybridization and electromobility require new vehicle|components, making it necessary to redefine the classic technology and supply chain relationships be=|tween manufacturers and suppliers.").replace("be-tween", "between"),
               S("RM74", "As a specialist in the field of drive systems we see far more opportunities than risks in any extended|portfolio.")),
      "RM81": ("Annual Report 2020", S("RM81", "Upheaval is coming in the automotive and automotive supply industries due, among other things, to|new drive concepts.") + " "
               + S("RM81", "Hybridization and electromobility require new vehicle components, making it nec=|essary to redefine the classic technology and supply chain relationships between manufacturers and|suppliers.").replace("nec-essary", "necessary"),
               S("RM81", "Depend=|ence on the combustion engine is being further reduced and, from the current level of nearly 30% of|consolidated sales, is expected to be scaled down to below 20% by 2025.").replace("Depend-ence", "Dependence"))}
quote("RM62", "fiscal 2017. As Rheinmetall AG did not use this authorization to purchase treasury shares in fiscal 2017")
quote("RM68", "Once again, Rheinmetall AG did not exercise the aforementioned authorization to purchase treasury")
quote("RM74", "Rheinmetall AG did not exercise the aforementioned authorization to purchase treasury shares in fiscal")
quote("RM81", "As in the previous year, no treasury shares were acquired in the reporting year.")
CASH = {s: f"Rheinmetall bought none of its own shares in {YEAR[s]} and held {n} at the end of the year" for s, n in (("RM62", "679,709"), ("RM68", "577,056"), ("RM74", "475,608"), ("RM81", "361,392"))}
DIV = {"RM62": 1.70, "RM68": 2.10, "RM74": 2.40, "RM81": 2.00}
FY_OF = {**g["FY_OF"], **YEAR}
LOSS = g["LOSS"]
for sid, y in YEAR.items():
    t, y1, y0, c = T[sid], str(y), str(y - 1), ANN[sid]
    ys = [str(k) for k in range(y - 9, y + 1)]
    upto = LINE[:LINE.index(sid) + 1]
    pick = lambda k: {q: next(allT[s][k][q] for s in reversed(upto) if q in allT[s][k]) for q in ys}      # from the latest report that prints the year
    i, l, v = next(x for x in lines(sid, "Cash flows from operating activities", first=7000) if len(x[2]) == 2)
    quote(sid, l.strip())
    ocf = v[0]
    assert ocf == take(sid, r"Cash flow from operating activities\s+€ million", 7, last=56)[0]
    j, l, v = next(x for x in lines(sid, "(?:Investments in property, plant and equipment, intangible assets )?and investment property", first=i, last=i + 8) if len(x[2]) == 2)
    quote(sid, l.strip())
    add = v[0]
    cash = take(sid, r"Cash and cash equivalents\s+€ million", 7, last=56)[0]
    j, l, v = next(x for x in lines(sid, "Income taxes", first=5000) if len(x[2]) in (2, 3) and x[2][-2] < 0 and x[2][-1] < 0)
    quote(sid, l.strip())
    tax = -v[-2]
    assert abs(t["ebt"][y1] - tax - t["net"][y1]) <= 1, (sid, tax)
    assert add < 0 and quote(sid, f"Rheinmetall AG will propose that the net earnings be used to pay a dividend of €{DIV[sid]:.2f} per share") and t["dps"][y1] == DIV[sid]
    n = f"Annual Report {y}"
    exc = {k: x for k, x in {**LOSS, **g["DIST"]}.items() if int(k) > y - 10}
    eps = {k: x for k, x in pick("eps").items() if k not in exc}
    if y == 2020:
        eps["2020"] = ADJ20
    assert all(x > 0 for x in eps.values())
    d, a, ds, as_ = c["df_ebit_m"], c["au_ebit_m"], c["df_sales_m"], c["au_sales_m"]
    srcs = [s for s in upto if FY_OF[s] >= y - 9] + (["RM80"] if y == 2020 else [])
    norm = "reported earnings per share of the ordinary share, undiluted equals diluted, IFRS, continuing and discontinued operations; the ten fiscal years to the latest one"
    for k in ("2009", "2013", "2014"):
        if k in exc:
            norm += f"; {k} is excluded with its own days: " + exc[k]["note"]
    norm += "; 2012 is €4.55 as the Annual Report 2013 restates it for the revised pension standard, €5.00 before"
    if y == 2020:
        norm += "; 2020 is €5.88, the company's own figure adjusted for special items of €337 million, most of them impairments in Automotive (press release of March 18, 2021), €-0.62 as reported"
    v = {"published": PUB[sid], "sources": srcs, "company": "Rheinmetall Aktiengesellschaft",
         "exchange": "Xetra", "listed_symbol": "RHM", "fy_label": f"FY{yy(y)}", "business_line": "defence technology and automotive components",
         "eps_normalized": eps, "excluded_years": exc, "history_start": ys[0], "excluded_before_start": {},
         "revenue_eur_b": {k: round(x / 1000, 3) for k, x in pick("sales").items()}, "revenue_label": "sales", "shares_m": {k: SH[k] for k in ys},
         "prev_fy_pretax_margin": round(t["ebt"][y1] / t["sales"][y1] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{yy(y)} EBT €{t['ebt'][y1]:,.0f}M / sales €{t['sales'][y1]:,.0f}M ({n})",
         "prev_fy_ebit_margin": round(t["ebit"][y1] / t["sales"][y1] * 100, 2), "prev_fy_sales_growth": pct(t["sales"][y1], t["sales"][y0]),
         "prev_fy_df_pct": pct(*d), "prev_fy_au_pct": pct(*a), "prev_fy_bl_pct": pct(*c["backlog_m"]),
         "tax_rate": round(tax / t["ebt"][y1], 4), "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / EBT €{t['ebt'][y1]:,.0f}M ({n})",
         "fcf_label": f"FY{yy(y)}", "fcf_m": ocf + add,
         "fcf_note": f"cash flows from operating activities €{ocf:,.0f}M less investments in property, plant and equipment, intangible assets and investment property €{-add:,.0f}M",
         "cash_m": cash, "dividend_annual": DIV[sid], "dividend_note": f"the FY{y} dividend proposed to the annual general meeting ({n})", "cash_return_text": CASH[sid],
         "groups": sorted([["Automotive", as_[0] / 1000, pct(*as_)], ["Defence", ds[0] / 1000, pct(*ds)]], key=lambda x: -x[1]),
         "groups_basis": f"FY{yy(y)} sales by sector ({n})", "why": WHY[sid], "pe_window_start": "2003-01-01", "normalization": norm}
    reads = {}
    for k, (rx, w) in SEEN.items():
        if k == "CLOUD" and sid in CLOUD_Q:
            reads[k] = CLOUDY.format(y, CLOUD_Q[sid])
        else:
            assert not re.search(rx, text(sid), re.I), (sid, k)
            reads[k] = OUT_.format(y, w)
    reads["ENERGY_TRANSITION"] = EN.format(y, ENERGY[sid])
    if sid in EV:
        doc, risk, view = EV[sid]
        reads["EV"] = f"names auto parts suppliers, so it is in scope: the {doc} says '{risk}'"
        v["ev_watch"] = {"doc": doc, "quote": risk, "view": view}
    v["theme_reads"] = reads
    v["operating_margin"] = {"by_year": {k: t["op_margin"][k] for k in ys if k in t["op_margin"]}, "note": f"operating result margin, before special items ({n})"}
    F["history_vintages"].append(v)

# ══ outlooks: growth of group sales and the group's operating margin; a withdrawal voids the fields it names; from May 2021 on a stated pro forma base ══
base = {2018: T["RM62"]["sales"]["2017"], 2019: T["RM68"]["sales"]["2018"], 2020: T["RM74"]["sales"]["2019"], 2021: T["RM81"]["sales"]["2020"]}


def G(fy, sid, doc, words, sales=None, lo=None, hi=None, word=None, margin=None, sign=1, pro_forma=None, withdrawn=None, withdrawn_quote=None):
    k = {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "words": words}
    if withdrawn:
        k["withdrawn"], k["withdrawn_quote"] = withdrawn, withdrawn_quote
    b = base[fy]
    if pro_forma:                                      # the year before without the pistons business, as the company states it
        b, b_margin, where = pro_forma
        k["sales_base_b"], k["base_note"] = b / 1000, where
    if sales:
        for x in {lo, hi}:
            assert re.search(rf"(?<![\d.]){x:g} ?(?:%|percent|and)", sales), (sid, x, sales)
        rate = sorted([sign * float(lo), sign * float(hi)])
        lo_b, hi_b = (round(b * (1 + x / 100) / 1000, 3) for x in rate)
        k.update(sales_b=round((lo_b + hi_b) / 2, 4), sales_quote=sales, sales_word=word, sales_growth_stated=rate)
        k["sales_growth"] = pct(k["sales_b"] * 1000, b)
        if hi_b > lo_b:
            k["sales_range_b"], k["sales_growth_range"] = [lo_b, hi_b], [pct(lo_b * 1000, b), pct(hi_b * 1000, b)]
        assert (k.get("sales_growth_range") or [k["sales_growth"]] * 2) == rate, k
    if margin:
        lo_m, hi_m, q_ = margin
        for x in {lo_m, hi_m}:
            assert re.search(rf"(?<![\d.]){x:g} ?(?:%|percent|and)", q_), (sid, x, q_)
        k["op_margin"], k["op_margin_quote"] = (lo_m + hi_m) / 2, q_
        if hi_m > lo_m:
            k["op_margin_range"] = [float(lo_m), float(hi_m)]
        if pro_forma:
            k["op_margin_base"] = b_margin
    return k


quote("RM83", "sales growth of between 7% and 9% (pro forma sales in 2020: €5,406 million) and an operating margin")
quote("RM83", "of between 9% and 10% (pro forma margin in 2020: 8.4%) for fiscal 2021.")
PF83 = (5406.0, 8.4, "the pro forma sales of €5,406 million and pro forma margin of 8.4% for 2020 that the report on Q1/2021 states, without the pistons business")
quote("RM85", "between 7% and 9% (pro forma sales in 2020: €5,406 million). Rheinmetall forecasts an operating"), quote("RM85", "margin for continuing operations of between 9% and 10% (pro forma margin in 2020: 8.4%).")
PF85 = (5406.0, 8.4, PF83[2].replace("Q1/2021", "H1/2021"))
quote("RM87", "2021, measured against the pro forma sales of €5,406 million in 2020."), quote("RM86", "slightly lower than the previous forecast of 7 percent to 9 percent")
M7 = "the Rheinmetall Group’s margin comes to around 7 %."
DEF18 = S("RM62", "In the Defence Sector, we also expect an improvement in the op=|erating result in 2018 and currently anticipate an operating margin between 6.0% and 6.5%.").replace("op-erating", "operating")
F["guides"] += [
    G(2018, "RM62", "Annual Report 2017", DEF18, S("RM62", "Measured against the previous year’s figure of €5.9 billion, consolidat=|ed annual sales are set to rise organically by between 8% and 9% in 2018.").replace("consolidat-ed", "consolidated"),
      8, 9, "between", (7, 7, S("RM62", "we forecast a margin of around 7%."))),
    G(2018, "RM63", "report on Q1/2018", S("RM63", "Rheinmetall|also anticipates a further improvement in operating earnings in the Defence sector in 2018 and expects|an operating earnings margin of between 6.0 % and 6.5 %."),
      S("RM63", "Rheinmetall AG’s annual|sales are expected to grow organically by 8 % to 9 % in the current fiscal year, based on €5.9 billion in|2017."), 8, 9, "between", (7, 7, S("RM63", M7))),
    G(2018, "RM64", "report on H1/2018", S("RM64", "Rheinmetall projects double-digit|sales growth of around 12 % for the Defence sector in fiscal 2018."),
      S("RM64", "Rheinmetall AG’s annual|sales are expected to grow organically by around 8% in the current fiscal year, based on €5.9 billion in|2017."), 8, 8, "around", (7, 7, S("RM64", M7))),
    G(2018, "RM65", "report on 3Q/2018", S("RM65", "the Rheinmetall Group’s margin comes to over 7 %.") + " " + S("RM65", "Rheinmetall projects sales growth of|6 % to 7% for the Defence sector in fiscal 2018."),
      S("RM65", "Rheinmetall AG’s annual|sales are expected to grow organically by around 5% in the current fiscal year, based on €5.9 billion in|2017."), 5, 5, "around"),
    G(2019, "RM68", "Annual Report 2018", S("RM68", "Rheinmetall anticipates a further improvement in|operating earnings in the Defence sector in 2019 and forecasts an operating earnings margin of between|8.0% and 8.5%."),
      S("RM68", "Starting from around €6.1 billion in fiscal 2018,|Rheinmetall AG’s annual sales are expected to grow organically and before currency effects by 4% to|6% in the current fiscal year."), 4, 6, "between",
      (8, 8, S("RM68", "Taking into account holding costs, the Rheinmetall Group’s margin comes to around 8%."))),
    G(2019, "RM69", "report on Q1/2019", S("RM69", "Noticeable contributions to growth from the Automotive|sector cannot be expected in fiscal 2019, on the other hand, on account of the general development of|the market."),
      S("RM69", "Starting from €6.1 billion in fiscal 2018, Rheinmetall AG’s annual sales are expected to grow organically|and before currency effects by 4% to 6% in the current fiscal year."), 4, 6, "between",
      (8, 8, S("RM69", "Taking into account holding costs, the Rheinmetall Group’s projected operating earnings margin comes|to around 8%."))),
    G(2019, "RM70", "report on H1/2019", S("RM70", "Rheinmetall anticipates an operating earnings margin of around 7% in the Automotive sector|in 2019."),
      S("RM70", "Starting from €6.1 billion in fiscal 2018, the Rheinmetall Group’s annual sales are expected to grow|organically and before currency effects by around 4% in the current fiscal year."), 4, 4, "around",
      (8, 8, S("RM70", "Taking into account holding costs, the Rheinmetall Group’s expected operating margin for 2019 as a|whole comes to around 8%"))),
    # "slightly more than 1%" is a one-sided bound, no field; the sentence after it says that the 4% no longer holds
    G(2019, "RM72", "report on 3Q/2019", S("RM72", "the Rheinmetall Group’s annual sales are expected to grow|– organically and before currency effects – by slightly more than 1% in the current fiscal year.")
      + " " + S("RM72", "The Group|had previously been forecasting sales growth of 4%."),
      margin=(8, 8, S("RM72", "the Rheinmetall Group’s forecast for the consolidated operating|margin for 2019 as a whole is unchanged at around 8%.")),
      withdrawn=["sales"], withdrawn_quote=S("RM72", "the Rheinmetall Group currently expects that sales|growth in fiscal 2019 will be weaker than previously anticipated.")),
    G(2020, "RM74", "Annual Report 2019", S("RM74", "It should be noted here that this forecast did not take full|account of the currently incalculable impact of any potential production downtime"),
      S("RM74", "Annual sales in the Rheinmetall Group are expected to grow organically and before cur=|rency effects in fiscal 2020 by 1% to 3%.").replace("cur-rency", "currency"), 1, 3, "between",
      (7, 7, S("RM74", "Taking into account holding costs, the Rheinmetall Group’s operating margin amounts to|around 7%."))),
    G(2020, "RM75", "report on Q1/2020", S("RM75", "An adjusted outlook for the Automotive sector for 2020 as a whole that reflects the changed market|situation therefore is not yet possible under the circumstances due to the high level of|uncertainty."),
      withdrawn=["sales", "op_margin"], withdrawn_quote=S("RM75", "Rheinmetall expects that sales and operating earnings in the Automotive sector and the Group will be|significantly lower than in previous forecasts, which did not yet account for the effects of the coronavirus|crisis.")),
    G(2020, "RM77", "report on H1/2020", S("RM77", "An|adjusted sales and earnings outlook for 2020 as a whole that reflects the changed market situation is|still not possible given the existing uncertainties.")),
    G(2020, "RM78", "report on 3Q/2020", S("RM78", "Currently, positive operating net income of between €10 million and €20 million is anticipated|for the Automotive sector."),
      S("RM78", "For the Group, Rheinmetall is forecasting a decline in sales, adjusted for currency effects, between 6%|and 7%"), 6, 7, "between",
      (6, 6.5, S("RM78", "a positive operating margin between 6% and 6.5%.")), sign=-1),
    G(2021, "RM81", "Annual Report 2020", S("RM81", "in fiscal 2021 Rheinmetall is expect=|ing to see an improvement in the Group operating result").replace("expect-ing", "expecting"),
      S("RM81", "The Rheinmetall Group’s annual sales are|expected to increase against the previous year’s level in fiscal 2021 – by between 7% and 9% (previous|year: €5,875 million)."), 7, 9, "between",
      (8, 9, S("RM81", "an increase in the Group operating margin|to between 8% and 9% (previous year: 7.3%)."))),
    G(2021, "RM82", "ad hoc release of 2021-04-20", S("RM82", "Rheinmetall is sticking to the full-year forecast it published last month."),
      S("RM82", "the forecast envisages operating sales growth of between 7% and 9% (2020 sales: €5,875 million)"), 7, 9, "between",
      (8, 9, S("RM82", "an operating margin of between 8% and 9% (2020 operating margin: 7.3%)"))),
    G(2021, "RM83", "report on Q1/2021", S("RM83", "Rheinmetall is keeping to the forecast for sales growth and the|operating margin for the year as a whole that was published in March 2021."),
      S("RM83", "Rheinmetall anticipates operating|sales growth of between 7% and 9% (pro forma sales in 2020: €5,406 million)"), 7, 9, "between",
      (9, 10, S("RM83", "an operating margin|of between 9% and 10% (pro forma margin in 2020: 8.4%) for fiscal 2021.")), pro_forma=PF83),
    G(2021, "RM85", "report on H1/2021", S("RM85", "Rheinmetall confirms the forecast for fiscal 2021 adjusted to the new reporting|structure in the quarterly report for the first quarter of 2021."),
      S("RM85", "Rheinmetall therefore expects operating sales growth for continuing operations of|between 7% and 9% (pro forma sales in 2020: €5,406 million)."), 7, 9, "between",
      (9, 10, S("RM85", "Rheinmetall forecasts an operating|margin for continuing operations of between 9% and 10% (pro forma margin in 2020: 8.4%).")), pro_forma=PF85),
    G(2021, "RM86", "ad hoc release of 2021-10-28", S("RM86", "the operating result for the third quarter of the 2021 financial year will be around €106 million, about the same as last year's figure (Q3 2020: €109 million)."),
      S("RM86", "Rheinmetall has now scaled back its forecast for sales growth for the entire year to around 6 percent, slightly lower than the previous forecast of 7 percent to 9 percent."), 6, 6, "around",
      (10, 10, S("RM86", "now expects its operating profit margin to be around of 10 percent for 2021.")), pro_forma=PF85),
    G(2021, "RM87", "statement on 3Q/2021", S("RM87", "Chiefly due to the still limited availability of raw materials and semiconductor components, which has led to lower|delivery call-offs by major customers"),
      S("RM87", "Rheinmetall is forecasting slightly lower sales growth of around 6% for fiscal|2021, measured against the pro forma sales of €5,406 million in 2020."), 6, 6, "around",
      (10, 10, S("RM87", "Rheinmetall now anticipates an operating margin of around 10%.")), pro_forma=PF85),
]

# ══ company news between the reports: text only, from each release until the next annual report ══
quote("RM60", "consolidated sales of €5,896 million in fiscal 2017"), quote("RM60", "to €400 million in fiscal 2017"), quote("RM60", "outlook for fiscal 2018 on March 15, 2018")
quote("RM61", "to enter into exclusive final contract negotiations with Rheinmetall AG about the purchase of the Combat Reconnaissance Vehicle Boxer"), quote("RM61", "(EUR 2 bn) and more than 200 vehicles")
quote("RM66", "Rheinmetall AG confirms talks with Wegmann Unternehmens-Holding GmbH & Co. KG regarding the possible acquisition of Wegmann Unternehmens-Holding GmbH & Co. KG's stake")
quote("RM67", "consolidated sales of €6,148 million for the past fiscal year"), quote("RM67", "reached a new high in fiscal 2018 at €492 million"), quote("RM67", "the outlook for fiscal 2019 on March 13, 2019")
assert not re.search(r"earnings per share|\bEPS\b", text("RM60") + text("RM67"), re.I)
quote("RM71", "plants in Brazil, Mexico and the USA has been affected by malware attacks"), quote("RM71", "between EUR3 million and EUR4 million per week")
quote("RM76", "Rheinmetall AG will recognize non-cash impairment charges of €300 million for the Group's Automotive sector."), quote("RM76", "Restructuring provisions of €40 million are anticipated in the third quarter of 2020")
quote("RM79", "Rheinmetall’s new structure encompasses five divisions"), quote("RM79", "The former pistons unit will be run as a non-core business")
quote("RM79", "are to increase to about €8.5 billion in 2025. In future, the operating margin is to be at least 10%")
quote("RM84", "Rheinmetall has taken another value adjustment of €110 million for its discontinued pistons segment."), quote("RM84", "Nor will it affect the annual forecast updated in May 2021")
F["strategy_events"] += [{"published": PUB[s], "source": s, "text": t} for s, t in (
    ("RM60", "gave preliminary figures for 2017 on March 1, 2018: sales of €5,896 million and an operating result of €400 million, without earnings per share"),
    ("RM61", "said on March 14, 2018 that Australia's government had chosen it for exclusive final negotiations over more than 200 Boxer vehicles, about €2 billion"),
    ("RM66", "confirmed on November 26, 2018 talks about a stake in KNDS, the parent of Krauss-Maffei Wegmann"),
    ("RM67", "gave provisional figures for 2018 on March 1, 2019: sales of €6,148 million and an operating result of €492 million, without earnings per share"),
    ("RM71", "said on September 26, 2019 that malware disrupts production at Automotive plants in Brazil, Mexico and the USA, at a cost of €3 million to €4 million a week"),
    ("RM76", "said on July 27, 2020 that it books non-cash impairment charges of €300 million in Automotive in the second quarter and expects restructuring provisions of €40 million in the third"),
    ("RM79", "said on February 5, 2021 that five divisions replace the two sectors, that the pistons unit becomes a non-core business, and that sales should reach about €8.5 billion in 2025 "
             "with an operating margin of at least 10%"),
    ("RM84", "said on August 3, 2021 that it takes another value adjustment of €110 million on its discontinued pistons business, which leaves the annual forecast as it is"))]
assert F["strategy_events"] == sorted(F["strategy_events"], key=lambda x: x["published"])

# ══ prices: each report's yearly high, low and last close are Yahoo's ══
PX_RAW = {str(y): (lambda c: [max(c), min(c), c[-1]])([c for d, c in CLOSES.items() if d[:4] == str(y)]) for y in range(2013, 2021)}
PX = {y: [math.floor(x * 100 + 0.5001) / 100 for x in c] for y, c in PX_RAW.items()}
for sid, y in YEAR.items():
    for q, x in T[sid]["close"].items():
        assert q < "2013" or abs(PX_RAW[q][2] - x) < 0.0051, (sid, q, x)
    if y < 2020:
        hi, lo = take(sid, r"Highest closing price \(Xetra\)\s+€", 5), take(sid, r"Lowest closing price \(Xetra\)\s+€", 5)
        for i, q in enumerate(range(y, y - 5, -1)):
            assert abs(PX_RAW[str(q)][0] - hi[i]) < 0.0051 and abs(PX_RAW[str(q)][1] - lo[i]) < 0.0051, (sid, q, PX_RAW[str(q)], hi[i], lo[i])
quote("RM81", "global automotive industry, the Rheinmetall share too temporarily fell to a low of €44.46 during the")
assert PX["2020"][1:] == [44.46, 86.58]
F["price_basis_2018_2021"] = {"sources": {sid: [str(q) for q in range(y - 4, y + 1)] for sid, y in YEAR.items()}, "yearly_close_high_low_last": PX,
                              "note": "each year's highest, lowest and last Xetra close as the annual reports 2017 to 2019 print them, and 2020's low and last close as the Annual Report 2020 does "
                                      "(it prints no high: Yahoo's); Yahoo's closes on the days with volume give them to the cent (rounded half up)"}

DOC = ("Rheinmetall (Xetra: RHM) 2018-2021, appended by retro/generators/rhm/gen_rhm_2018.py from Rheinmetall's own reports and releases (retro/README.md, 'RHM 2018-2021'). "
       "Method r2. The 2008-2017 facts are unchanged. Do not edit by hand.")
docs = {k: F.pop(k) for k in ("_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017")}
F = {**docs, "_doc_2018_2021": DOC, **F}
B = json.loads(g["out"])                               # nothing before this range changed
for k, v in B.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, k
    elif k == "sources":
        assert {s: F[k][s] for s in v} == v, k
    else:
        assert F[k] == v, k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in g0["CHECKLIST"].values())
if CHECK:
    print("identical" if open(g0["OUT"], encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(g0["OUT"], "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(os.path.join(argv[1], "checklist_rhm.json"), "w", encoding="utf-8") as fh:
        json.dump(g0["CHECKLIST"], fh, ensure_ascii=False, indent=1)
    print(g0["OUT"], len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings; restated:", RESTATED)
    for p in NEW.values():
        print(p["source"], p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "df_pct", "au_pct", "bl_pct", "ebit_margin", "ebit_margin_bp", "pretax_margin", "eps_q", "eps_q_prior", "shares_m")))
    for v in F["history_vintages"][11:]:
        print(v["published"], v["sources"], v["eps_normalized"], list(v["excluded_years"]), v["fcf_m"], v["cash_m"], v["tax_rate"], v["prev_fy_df_pct"], v["prev_fy_au_pct"], v["groups"], v["operating_margin"]["by_year"])
    for x in F["guides"][-18:]:
        print(x["published"], x["fy"], x.get("sales_b"), x.get("sales_growth"), x.get("sales_growth_range"), x.get("op_margin"), x.get("op_margin_base"), x.get("withdrawn"))
    print({k: (v["eps"], v["special_items_m"], v["eps_without_items_30pct_tax"], v["kept"]) for k, v in F["one_off_tests_2017_2020"].items()})
