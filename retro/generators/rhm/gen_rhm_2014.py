#!/usr/bin/env python3
"""
Extend retro/facts/RHM.json (Rheinmetall AG; Xetra: RHM) with 2014-2017, from Rheinmetall's own reports.

    python3 -I retro/generators/rhm/gen_rhm_2014.py DIR [--check]

DIR holds the documents and their text (fetch_rhm.py). gen_rhm_2010.py is run first, in memory, and its 2008-2013 facts must be byte for byte
the committed ones (BASE_SHA); this file only appends to them. Every figure is read from its own labelled row, every rate is computed, every
quotation is asserted in its own document. Writes DIR/checklist_rhm.json for all three parts. Later ranges append to this sheet (a
gen_rhm_2018.py): keep it byte-stable.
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
BASE_SHA = "1759ef62964e97b7b6133c5db25e75ca8c347e412462076d5bdb674fae66516c"      # sha256 of the sheet gen_rhm_2010.py writes
g = {"__name__": "gen_rhm_2010", "__file__": os.path.join(HERE, "gen_rhm_2010.py")}
CHECK, argv = "--check" in sys.argv, sys.argv
sys.argv = [g["__file__"], argv[1], "--check"]                       # the base generator, writing nothing
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "the 2008-2013 facts differ from the committed ones"
F = json.loads(g["out"])
g0 = g["g"]                                                          # gen_rhm.py's own names
quote, said, text, pct, yy, next_day, one, URLS, CLOSES, PUB, FLOW, DOCS = (g0[k] for k in (
    "quote", "said", "text", "pct", "yy", "next_day", "one", "URLS", "CLOSES", "PUB", "FLOW", "DOCS"))
swap = g["swap"]

own = "This report was published on {}."
ADD = {     # id: (file, title, day, (file, words that give the day), supports)
    "RM39": ("ar2013", "Rheinmetall Annual Report 2013", "2014-03-19", ("ar2013", own.format("March 19, 2014")),
             "the year 2013, group and sectors; the seven-year table 2007-2013 with 2012 restated; the special items; the proposed dividend; the 2014 forecast"),
    "RM40": ("q1-2014", "Rheinmetall report on Q1/2014", "2014-05-08", ("q3-2013", "May 8, 2014 Report on Q1/2014"),
             "three months of 2014 and 2013, group and sectors; the 2014 forecast"),
    "RM41": ("adhoc_1047845", "Rheinmetall ad hoc release of 2014-08-07: the outlook for 2014 updated", "2014-08-07", ("adhoc_1047845", "07.08.2014 07:14 Dissemination"),
             "the lowered 2014 forecast; the joint venture for the Aluminium-Technologie business unit; the export permit for Russia"),
    "RM42": ("q2-2014", "Rheinmetall report on H1/2014", "2014-08-07", ("q1-2014", "August 7, 2014 Report on Q2/2014"),
             "six months of 2014 and 2013, group and sectors, continuing operations; the 2014 forecast"),
    "RM43": ("adhoc_1047842", "Rheinmetall ad hoc release of 2014-11-03: the group forecasts adjusted", "2014-11-03", ("adhoc_1047842", "03.11.2014 15:42 Dissemination"),
             "the lowered 2014 forecast"),
    "RM44": ("q3-2014", "Rheinmetall report on 3Q/2014", "2014-11-06", ("q2-2014", "November 6, 2014 Report on Q3/2014"),
             "nine months of 2014 and 2013, group and sectors, continuing operations; the 2014 forecast"),
    "RM45": ("adhoc_1047839", "Rheinmetall ad hoc release of 2014-12-10: a subsidiary accepts a fine", "2014-12-10", ("adhoc_1047839", "10.12.2014 17:01 Dissemination"),
             "the fine of EUR 37.07 million"),
    "RM46": ("ar2014", "Rheinmetall Annual Report 2014", "2015-03-19", ("ar2014", own.format("March 19, 2015")),
             "the year 2014, group and sectors; the seven-year table 2008-2014; the special items; the proposed dividend; the 2015 forecast"),
    "RM47": ("q1-2015", "Rheinmetall report on Q1/2015", "2015-05-07", ("q3-2014", "May 7, 2015 Report on Q1/2015"),
             "three months of 2015 and 2014, group and sectors; the 2015 forecast"),
    "RM48": ("q2-2015", "Rheinmetall report on H1/2015", "2015-08-06", ("q1-2015", "August 6, 2015 Report on Q2/2015"),
             "six months of 2015 and 2014, group and sectors; the 2015 forecast"),
    "RM49": ("q3-2015", "Rheinmetall report on 3Q/2015", "2015-11-05", ("q2-2015", "November 5, 2015 Report on Q3/2015"),
             "nine months of 2015 and 2014, group and sectors; the raised 2015 forecast"),
    "RM50": ("adhoc_1047836", "Rheinmetall ad hoc release of 2015-11-10: capital increase resolved", "2015-11-10", ("adhoc_1047836", "10.11.2015 18:42 Dissemination"),
             "up to 3,959,850 new shares"),
    "RM51": ("adhoc_1047833", "Rheinmetall ad hoc release of 2015-11-11: capital increase placed", "2015-11-11", ("adhoc_1047833", "11.11.2015 10:05 Dissemination"),
             "the 3,959,850 new shares and the gross proceeds"),
    "RM52": ("ar2015", "Rheinmetall Annual Report 2015", "2016-03-17", ("ar2015", own.format("March 17, 2016")),
             "the year 2015, group and sectors; the seven-year table 2009-2015; the proposed dividend; the 2016 forecast"),
    "RM53": ("q1-2016", "Rheinmetall report on Q1/2016", "2016-05-12", ("q3-2015", "May 12, 2016 Report on Q1/2016"),
             "three months of 2016 and 2015, group and sectors; the 2016 forecast"),
    "RM54": ("q2-2016", "Rheinmetall report on H1/2016", "2016-08-04", ("q1-2016", "August 4, 2016 Report on Q2/2016"),
             "six months of 2016 and 2015, group and sectors; the 2016 forecast"),
    "RM55": ("q3-2016", "Rheinmetall report on 3Q/2016", "2016-11-03", ("q2-2016", "November 3, 2016 Report on Q3/2016"),
             "nine months of 2016 and 2015, group and sectors; the raised 2016 forecast"),
    "RM56": ("ar2016", "Rheinmetall Annual Report 2016", "2017-03-23", ("ar2016", own.format("March 23, 2017")),
             "the year 2016, group and sectors; the seven-year table 2010-2016; the proposed dividend; the 2017 forecast"),
    "RM57": ("q1-2017", "Rheinmetall report on Q1/2017", "2017-05-04", ("q3-2016", "May 4, 2017 Report on Q1/2017"),
             "three months of 2017 and 2016, group and sectors; the 2017 forecast"),
    "RM58": ("q2-2017", "Rheinmetall report on H1/2017", "2017-08-03", ("q1-2017", "August 3, 2017 Report on Q2/2017"),
             "six months of 2017 and 2016, group and sectors; the raised 2017 forecast"),
    "RM59": ("q3-2017", "Rheinmetall report on 3Q/2017", "2017-11-07", ("q2-2017", "November 7, 2017 Report on Q3/2017"),
             "nine months of 2017 and 2016, group and sectors; the 2017 forecast"),
}
DOCS.update(ADD)
SAME_DAY = []
for sid, (f, title, day, ev, sup) in ADD.items():
    quote(*ev)
    how = "its own date" if f == ev[0] else f"as the report {ev[0][:2].upper()}/{ev[0][3:]} says"
    hour, pub, counts = "no hour is stated", next_day(day), "it counts from the next Xetra trading day"
    if f.startswith("adhoc"):
        hhmm = re.search(r"\d\d\.\d\d\.20\d\d (\d\d:\d\d) Dissemination", text(sid)).group(1)
        quote(sid, f"{hhmm} Dissemination of an Ad hoc announcement")
        assert not "17:20" < hhmm < "17:45" and day in CLOSES
        if hhmm < "17:30":                             # r2: a release before the open or in trading hours is public by that day's close
            pub, hour, counts = day, f"sent at {hhmm}, before the close", "public by that day's Xetra close, so it counts from that day"
            SAME_DAY.append(sid)
        else:
            hour = f"sent at {hhmm}, after the close"
    F["sources"][sid] = {"published": pub, "release_time": f"released {day} ({how}); {hour}; {counts}",
                         "title": title, "url": URLS[next(k for k in URLS if k.startswith(f + "."))], "supports": sup, "file": f + ".txt"}
    PUB[sid] = pub
assert SAME_DAY == ["RM41", "RM43", "RM45", "RM51"]

# ══ reading: a line that starts with a label, and its numbers. Three reports print German figures ('1.080', '0,19'): a point before three
# digits groups thousands in every report of this range (no figure has three decimals), a comma before one or two digits is a decimal comma ══
TOK = r"(?<!\S)-?\(?[-–]?\d[\d.,]*\)?%?(?!\S)"


def val(t):
    neg = t.lstrip("(")[0] in "-–" or t[0] == "("
    v = t.strip("()-–%")
    v = re.sub(r"\.(\d{3})(?!\d)", r"\1", v)
    v = re.sub(r",(\d{1,2})$", r".\1", v).replace(",", "")
    return -float(v) if neg else float(v)


def nums(s):
    s = re.sub(r"(?<=\s)[1-6]\)(?=\s)", "  ", s)                       # footnote marks
    return [val(t) for t in re.findall(TOK, re.sub(r"€ ?(?=[\d(-])", "", s))]


def lines(sid, label, first=0, last=None):
    out = []
    for i, l in enumerate(text(sid).splitlines()[first:last], first):
        m = re.match(rf"\s*(?:{label})(?=\s)", l)
        if m:
            v = nums(l[m.end():])
            if v:
                out.append((i, l, v))
    return out


def take(sid, label, n, k=0, **kw):
    """The numbers of the k-th line that starts with label and holds n of them; the line is recorded."""
    l, v = [(l, v) for _, l, v in lines(sid, label, **kw) if len(v) == n][k]
    quote(sid, l.strip())
    return v


# ══ the four annual reports: the seven-year table and the segment report, the latest year first ══
YEAR = {"RM39": 2013, "RM46": 2014, "RM52": 2015, "RM56": 2016}
T, ANN = {}, {}
for sid, y in YEAR.items():
    ys = [str(k) for k in range(y, y - 7, -1)]
    r = {}
    for k, lab in (("sales", "Sales"), ("op", "Operating result"), ("op_margin", "Operating result margin"), ("ebit", r"EBIT(?: 1)?"), ("ebt", r"EBT(?: 1)?"),
                   ("eps", "Earnings per share"), ("dps", "Dividend per share")):
        unit = {"op_margin": r"\s+%", "eps": r"\s+€", "dps": r"\s+€"}.get(k, r"\s+€ million")
        r[k] = dict(zip(ys, take(sid, lab + unit, 7, last=56)))
    i0 = lines(sid, "External sales")
    i0 = next(i for i, l, v in i0 if len(v) == 6 and v[-2:] == [r["sales"][str(y)], r["sales"][str(y - 1)]])
    pair = {}
    for k, lab, m in (("sales", "External sales", 6), ("ebit", "EBIT", 8), ("bl", "Order backlog December 31", 6)):
        i, l, v = lines(sid, lab, first=i0, last=i0 + 40)[0]
        quote(sid, l.strip())
        assert len(v) in (m, m + 1), (sid, k, v)                       # EBIT carries its note's number first
        v = v[-m:]
        pair[k] = (v[0:2], v[2:4], v[-2:])
    i, l, v = lines(sid, "EBT", first=i0, last=i0 + 40)[0]
    quote(sid, l.strip())
    y1, y0 = str(y), str(y - 1)
    assert pair["ebit"][2] == [r["ebit"][y1], r["ebit"][y0]] and v[-2:] == [r["ebt"][y1], r["ebt"][y0]], sid
    assert all(abs(pair["bl"][0][i] + pair["bl"][1][i] - pair["bl"][2][i]) <= 1 for i in (0, 1)) and min(pair["bl"][0]) > 3000, sid
    net = [take(sid, r"Net income|Earnings after taxes", 2)[i] for i in (0, 1)]
    r["net"] = {y1: net[0], y0: net[1]}
    T[sid] = r
    ANN[sid] = {**{k + "_m": [r[k][y1], r[k][y0]] for k in ("sales", "ebit", "ebt", "net")}, "eps": [r["eps"][y1], r["eps"][y0]],
                "df_sales_m": pair["sales"][0], "df_ebit_m": pair["ebit"][0], "au_sales_m": pair["sales"][1], "au_ebit_m": pair["ebit"][1],
                "backlog_m": pair["bl"][0], "au_backlog_m": pair["bl"][1]}
# what a report restates of an earlier one
RESTATED = {}
allT = {**g["allT"], **T}
LINE = list(allT)
for a, b in zip(LINE[LINE.index("RM34"):], LINE[LINE.index("RM34") + 1:]):
    for k in ("sales", "ebit", "ebt", "net", "eps", "dps", "op", "op_margin"):
        for y in set(allT[a].get(k, {})) & set(allT[b][k]):
            if allT[a][k][y] != allT[b][k][y]:
                RESTATED[f"{b} {k} {y}"] = [allT[a][k][y], allT[b][k][y]]
assert RESTATED == {"RM39 ebit 2012": [301.0, 296.0], "RM39 ebt 2012": [239.0, 216.0], "RM39 net 2012": [190.0, 173.0], "RM39 eps 2012": [5.0, 4.55],
                    "RM46 sales 2013": [4613.0, 4417.0], "RM46 op 2013": [213.0, 211.0], "RM46 op_margin 2013": [4.6, 4.8], "RM46 ebit 2013": [112.0, 121.0],
                    "RM46 ebt 2013": [35.0, 45.0]}, RESTATED
quote("RM39", "IAS 19: 2007 to 2011 not adjusted retroactively")
quote("RM46", "Adjusted 2013 figures on the basis of IFRS 11")

# ══ the twelve interim reports ══
# 2014's interim reports give EPS from continuing operations, so the fourth quarter of 2014 (and the same quarter a year earlier) takes the year's on that basis too
CONT = {"RM46": take("RM46", "Earnings per share from continuing operations", 3)[1:], "RM52": take("RM52", "Earnings per share from continuing operations", 3)[1:]}
for sid, v in CONT.items():
    ANN[sid]["eps"] = v
assert CONT == {"RM46": [0.34, 1.02], "RM52": [3.88, 0.34]}
P_ = {**g["P_"], **ANN}
WORDS = {"RM40": ("Q1 2014", 2014, 1), "RM42": ("Q2 2014", 2014, 2), "RM44": ("Q3 2014", 2014, 3), "RM47": ("Q1 2015", 2015, 1), "RM48": ("Q2 2015", 2015, 2),
         "RM49": ("Q3 2015", 2015, 3), "RM53": ("Q1 2016", 2016, 1), "RM54": ("Q2 2016", 2016, 2), "RM55": ("Q3 2016", 2016, 3), "RM57": ("Q1 2017", 2017, 1),
         "RM58": ("Q2 2017", 2017, 2), "RM59": ("Q3 2017", 2017, 3)}
AUTO_FIRST = {"RM59"}                                 # the report on 3Q/2017 prints Automotive before Defence
QCOL, OTHERS = {}, {}
EPS_LAB = r"Earnings per share(?: from continuing operations)?(?: \(€\))?"
for sid, (q, fy, n) in WORDS.items():
    four = fy >= 2016 and n > 1                       # the key figures print the quarter and the period: quarter, year ago, period, year ago
    head = {}
    for k, lab in (("sales_m", r"Sales\s+€ million"), ("ebit_m", r"EBIT\s+€ million"), ("ebt_m", r"EBT\s+€ million"), ("eps", r"Earnings per share(?: from continuing operations)?\s+€")):
        i, l, v = lines(sid, lab.replace(r"Sales\s", r"Sales(?: ?1\))?\s"), last=72)[0]
        quote(sid, l.strip())
        assert len(v) == (4 if four else 2 if fy >= 2016 else 3), (sid, k, v)
        head[k] = v
    tot = {k: (v[2:4] if four else v[0:2]) for k, v in head.items()}
    net = take(sid, "Earnings after taxes", 4 if four else 2)
    tot["net_m"] = net[2:4] if four else net
    if four:
        QCOL[sid] = {**{k: v[0:2] for k, v in head.items()}, "net_m": net[0:2]}
    elif n > 1:                                       # the statement of income for the quarter: its sales, EBIT, EBT, net and EPS
        i = next(i for i, l in enumerate(text(sid).splitlines()) if re.match(rf"\s*(?:Income statement for Q{n} {fy}|Q{n} {fy}\s*$)", l) and i > 700)
        qc = {}
        for k, lab in (("sales_m", r"Sales(?: 1\))?"), ("ebit_m", "EBIT"), ("ebt_m", r"Earnings before taxes(?: from continuing operations)?(?: \(EBT\))?|EBT"), ("net_m", "Earnings after taxes"),
                       ("eps", r"(?:Earnings per share from )?continuing operations \(€\)")):
            j, l, v = next(x for x in lines(sid, lab, first=i, last=i + 56) if len(x[2]) == 2)
            quote(sid, l.strip())
            qc[k] = v
        QCOL[sid] = qc
    i0, l, s = next(x for x in reversed(lines(sid, "External sales")) if len(x[2]) == 6)
    quote(sid, l.strip())
    i, l, v = lines(sid, "EBIT", first=i0, last=i0 + 14)[0]
    quote(sid, l.strip())
    if sid == "RM42":                                 # H1/2014: the others' EBIT of the year before is a dash (the sum holds)
        assert len(v) == 7 and v[4] == -9.0
        v = v[:5] + [0.0] + v[5:]
    assert len(v) == 8 and v[6:8] == tot["ebit_m"] and s[4:6] == tot["sales_m"], (sid, s, v, tot)
    assert abs(s[0] + s[2] - s[4]) <= 1 and abs(s[1] + s[3] - s[5]) <= 1, (sid, s)
    assert abs(v[0] + v[2] + v[4] - v[6]) <= 1 and abs(v[1] + v[3] + v[5] - v[7]) <= 1, (sid, v)
    if fy == 2014:                                    # each sector's own table; the group's row stands first
        bl = [(l, x[:2]) for _, l, x in lines(sid, r"Order backlog \([A-Z][a-z]+ \d\d\)")]
        assert len(bl) == 3, (sid, bl)
        for l, _ in bl:
            quote(sid, l.strip())
        assert all(abs(bl[1][1][i] + bl[2][1][i] - bl[0][1][i]) <= 1 for i in (0, 1)), (sid, bl)
        b = bl[1][1] + bl[2][1]
    else:
        i, l, b = lines(sid, r"Order backlog (?:March 31|June 30|September 30|Sept\. 30)", first=i0, last=i0 + 24)[0]
        quote(sid, l.strip())
        assert len(b) == 6 and all(abs(b[i] + b[2 + i] - b[4 + i]) <= 1 for i in (0, 1)), (sid, b)
    d, a = (2, 0) if sid in AUTO_FIRST else (0, 2)
    assert min(b[d:d + 2]) > 3000 > 600 > max(b[a:a + 2]), (sid, b)
    P_[sid] = {**tot, "df_sales_m": s[d:d + 2], "df_ebit_m": v[d:d + 2], "au_sales_m": s[a:a + 2], "au_ebit_m": v[a:a + 2], "backlog_m": b[d:d + 2]}
    OTHERS[sid] = v[4:6]

NEXT = {"RM39": ("Q1 2014 print (May 8, 2014)", "q3-2013", "May 8, 2014 Report on Q1/2014"), "RM40": ("Q2 2014 print (August 7, 2014)", "q1-2014", "August 7, 2014 Report on Q2/2014"),
        # the 3Q/2014 report's diary leaves the annual report's day out: the month is the year before's
        "RM42": ("Q3 2014 print (November 6, 2014)", "q2-2014", "November 6, 2014 Report on Q3/2014"), "RM44": ("Q4 2014 print (March 2015)", "ar2013", "This report was published on March 19, 2014."),
        "RM46": ("Q1 2015 print (May 7, 2015)", "q3-2014", "May 7, 2015 Report on Q1/2015"), "RM47": ("Q2 2015 print (August 6, 2015)", "q1-2015", "August 6, 2015 Report on Q2/2015"),
        "RM48": ("Q3 2015 print (November 5, 2015)", "q2-2015", "November 5, 2015 Report on Q3/2015"), "RM49": ("Q4 2015 print (March 17, 2016)", "q3-2015", "March 17, 2016 Annual Report 2015"),
        "RM52": ("Q1 2016 print (May 12, 2016)", "q3-2015", "May 12, 2016 Report on Q1/2016"), "RM53": ("Q2 2016 print (August 4, 2016)", "q1-2016", "August 4, 2016 Report on Q2/2016"),
        "RM54": ("Q3 2016 print (November 3, 2016)", "q2-2016", "November 3, 2016 Report on Q3/2016"), "RM55": ("Q4 2016 print (March 16, 2017)", "q3-2016", "March 16, 2017 Annual Report 2016"),
        "RM56": ("Q1 2017 print (May 4, 2017)", "q3-2016", "May 4, 2017 Report on Q1/2017"), "RM57": ("Q2 2017 print (August 3, 2017)", "q1-2017", "August 3, 2017 Report on Q2/2017"),
        "RM58": ("Q3 2017 print (November 7, 2017)", "q2-2017", "November 7, 2017 Report on Q3/2017"), "RM59": ("Q4 2017 print (March 15, 2018)", "q3-2017", "March 15, 2018")}
LESS = {"RM39": "RM38", "RM42": "RM40", "RM44": "RM42", "RM46": "RM44", "RM48": "RM47", "RM49": "RM48", "RM52": "RM49", "RM54": "RM53", "RM55": "RM54", "RM56": "RM55",
        "RM58": "RM57", "RM59": "RM58"}
PER = {2: "six months", 3: "nine months", 4: "year"}
# shares: the weighted average where the report prints it (to 2015 and in every annual report), else the shares outstanding at the last count a report gives
quote("RM52", "therefore numbered 43,558,850 on December 31, 2015.")
ISSUED = 43.558850
COUNT = {"RM53": (1.035785, "RM52", "1,035,785 shares or 2.4 % on the balance sheet", "at the end of 2015"),
         "RM54": (0.961421, "RM54", "the portfolio of treasury shares amounted to 961,421", "at June 30, 2016"),
         "RM55": (0.961421, "RM54", "the portfolio of treasury shares amounted to 961,421", "at June 30, 2016"),
         "RM57": (0.870788, "RM56", "as treasury stock (as at December 31, 2016: 870,788; previous year:", "at the end of 2016"),
         "RM58": (0.772687, "RM58", "the portfolio of treasury shares amounted to 772,687", "at June 30, 2017"),
         "RM59": (0.772687, "RM58", "the portfolio of treasury shares amounted to 772,687", "at June 30, 2017")}
NEW = {}
for sid in NEXT:
    q, fy, n = WORDS.get(sid) or (f"Q4 {YEAR[sid]}", YEAR[sid], 4)
    less, (nxt, nf, nw) = LESS.get(sid), NEXT[sid]
    quote(nf, nw)
    c, l = P_[sid], P_[less] if less else None
    note = ""
    if sid == "RM42":
        # the H1/2014 report leaves the Aluminium-Technologie business unit out (discontinued), the report on Q1/2014 holds it: the first quarter on the
        # same basis is the six months less the quarter's own column; it differs from the Q1 report only in Automotive
        qc, o1 = QCOL[sid], OTHERS["RM40"]
        l = {k: [c[k][i] - qc[k][i] for i in (0, 1)] for k in ("sales_m", "ebit_m", "ebt_m", "net_m", "eps")}
        l["df_sales_m"], l["df_ebit_m"] = P_["RM40"]["df_sales_m"], P_["RM40"]["df_ebit_m"]
        l["au_sales_m"] = [l["sales_m"][i] - l["df_sales_m"][i] for i in (0, 1)]
        l["au_ebit_m"] = [l["ebit_m"][i] - l["df_ebit_m"][i] - o1[i] for i in (0, 1)]
        assert all(0 <= P_["RM40"][k][i] - l[k][i] <= lim for k, lim in (("au_sales_m", 60), ("au_ebit_m", 2)) for i in (0, 1)), l
        note = "; the first quarter is taken without the Aluminium-Technologie business unit, as the H1 report's own quarter column implies"
    raw = {k: [c[k][i] - (l[k][i] if l else 0.0) for i in (0, 1)] for k in FLOW}
    raw["backlog_m"] = c["backlog_m"]
    raw["period"] = {k: c[k] for k in FLOW}
    raw["less"] = {k: l[k] for k in FLOW} if l else None
    eps, how = [round(c["eps"][i] - (l["eps"][i] if l else 0.0), 2) for i in (0, 1)], "as printed"
    if n in (2, 3):                                    # the report's own column for the quarter: every flow agrees to EUR 1M, EPS is taken from it
        qc = QCOL[sid]
        for k in ("sales_m", "ebit_m", "ebt_m", "net_m"):
            assert all(abs(qc[k][i] - raw[k][i]) <= 1 for i in (0, 1)), (q, k, qc[k], raw[k])
        assert all(abs(qc["eps"][i] - eps[i]) <= 0.021 for i in (0, 1)), (q, qc["eps"], eps)
        eps = qc["eps"]
    elif n == 4:
        how = "the year less nine months"
    if sid in COUNT:
        tr, src_, words, when = COUNT[sid]
        quote(src_, words)
        shares, basis = ISSUED - tr, f"shares outstanding {when} (43,558,850 less {round(tr * 1e6):,} treasury shares)"
    elif n == 4:
        shares, basis = take(sid, "Weighted number of shares million", 2)[0], "weighted average of the year"
    else:
        shares, basis = take(sid, "Weighted number of shares in million", 4 if n in (2, 3) else 2)[0], "weighted average of the quarter"
    m = [raw["ebit_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    t = [raw["ebt_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    gr = pct(*raw["sales_m"])
    NEW[sid] = {
        "quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "less_source": less, "release": f"released {ADD[sid][2]}",
        "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw,
        "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": gr, "df_pct": pct(*raw["df_ebit_m"]), "au_pct": pct(*raw["au_ebit_m"]),
        "bl_pct": pct(*raw["backlog_m"]), "ebit_margin": round(m[0], 2), "ebit_margin_bp": round((m[0] - m[1]) * 100, 1),
        "pretax_margin": round(t[0], 2), "pretax_margin_bp": round((t[0] - t[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_how": how,
        "shares_m": round(shares, 3), "shares_basis": basis, "lc_pct": gr, "lc_note": f"sales {gr:+.1f}% as reported",
        "factors_note": (f"Defence sales {pct(*raw['df_sales_m']):+.1f}%, Automotive {pct(*raw['au_sales_m']):+.1f}%"
                         + (f"; the quarter is the {PER[n]} less the {'nine' if n == 4 else 'six' if n == 3 else 'three'} months before" if less else "") + note),
        "next_print": nxt}
F["prints"] += list(NEW.values())

# ══ FY2013 and FY2014: distorted years (the AAPL FY2002 test), no figure per share without the special items ══
quote("RM39", "After including negative non-recurring effects of €101 million")
quote("RM46", "After including negative non-recurring effects of €58 million")
quote("RM52", "No non-recurring effects were taken into account in fiscal 2015")
quote("RM56", "Once again, no non-recurring effects were recognized in fiscal 2016.")
SH = {**g["SH"], **{str(y): take(sid, "Weighted number of shares million", 2)[0] for sid, y in YEAR.items()}}
assert take("RM39", "Weighted number of shares million", 2)[1] == g["SH"]["2012"]
F["one_off_tests_2013_2016"] = {}
for y, sid, items in (("2013", "RM39", -101.0), ("2014", "RM46", -58.0), ("2015", "RM52", 0.0), ("2016", "RM56", 0.0)):
    t = T[sid]
    assert t["ebit"][y] - t["op"][y] == items, (y, t["ebit"][y], t["op"][y])
    adj = take(sid, r"EBIT \(adjusted\)", 2)[0]
    without = round(t["eps"][y] - items * 0.7 / SH[y], 2)              # the special items after 30% tax: a test only, never an input
    out = t["eps"][y] < 0.5 * without
    F["one_off_tests_2013_2016"][y] = {"ebit_m": t["ebit"][y], "special_items_m": items, "operating_result_m": t["op"][y], "adjusted_ebit_m": adj,
                                       "net_income_m": t["net"][y], "eps": t["eps"][y], "eps_without_items_30pct_tax": without, "source": sid, "kept": not out}
    assert out == (y in ("2013", "2014")) and (not out or -items > 2 * t["net"][y]) and abs(t["ebit"][y] - adj) < (99 if out else 0.5 * t["net"][y])
DIST = {"2013": {"source": "RM39", "kind": "distorted", "note": (
            "€0.75 as reported, on net income of €22 million after €101 million of special items (restructuring and impairment); the company's figure without them is an "
            "operating result of €213 million before interest and tax, and none is given per share or after tax, so the year has no usable EPS")},
        "2014": {"source": "RM46", "kind": "distorted", "note": (
            "€0.47 as reported, on net income of €21 million after €58 million of special items (a subsidiary's fine and restructuring among them); the company's figure without them is an "
            "operating result of €160 million before interest and tax, and none is given per share or after tax, so the year has no usable EPS")}}
LOSS = {"2009": {"source": "RM20", "note": g["LOSS"]}}

# ══ the annual vintages ══
CYC = {s: len(re.findall(r"cyclic", text(s), re.I)) for s in YEAR}
assert CYC == {"RM39": 1, "RM46": 0, "RM52": 0, "RM56": 0}, CYC
DEF = {s: "'" + said(s, "Defence’s business areas are not directly dependent on the state of the economy.") + "'" for s in YEAR}
WHY = {
    "RM39": DEF["RM39"] + " '" + said("RM39", "The Automotive sector operates in an industry that is subject to sharp cyclical fluctuations.") + "' (Annual Report 2013); DURABLE: the report says "
    "cyclical of the market of one sector, about half of the group's sales, and not of the group or of Defence (CYCLICAL needs the company's own word for its own business), so the kind is the label only",
    "RM46": DEF["RM46"] + " '" + said("RM46", "The economic environment in which the Automotive sector operates is largely determined by the|development of worldwide production of passenger cars and light commercial vehicles up to 3.5 t.")
    + "' (Annual Report 2014)" + g0["DUR"],
    "RM52": DEF["RM52"] + " For Automotive, '" + said("RM52", "development of business in the Automotive sector is largely determined by the development of|worldwide production of passenger cars and light commercial vehicles up to 6.0 t.")
    + "' (Annual Report 2015)" + g0["DUR"],
    "RM56": DEF["RM56"] + " '" + said("RM56", "Rheinmetall Automotive’s business performance is largely dependent on the development of our cus=|tomers’ production and sales figures.").replace("cus-tomers", "customers")
    + "' (Annual Report 2016)" + g0["DUR"]}
ABSENT = "read as out of scope: its registered scope names no defence or automotive supply business, and the Annual Report {} nowhere contains the word {}"
SEEN = {"CLOUD": (r"\bcloud\b", "cloud"), "ECOMMERCE": (r"\be-?commerce\b|\bonline (?:retail|trade|shop)", "e-commerce"), "STREAMING": (r"\bstreaming\b|cord-cutting", "streaming")}
for sid in YEAR:
    for k, (rx, _) in SEEN.items():
        assert not re.search(rx, text(sid), re.I), (sid, k)
ENERGY = {
    "RM46": "read as out of scope: its registered scope is oil, gas and coal reserves and refining, and the Annual Report 2014 names no such business of Rheinmetall's; it says of its own market that '"
    + said("RM46", "the combustion engine is – and looks set to remain well into the future – the central component") + "'",
    "RM52": "read as out of scope: its registered scope is oil, gas and coal reserves and refining, and the Annual Report 2015 names no such business of Rheinmetall's; it says of its own market that '"
    + said("RM52", "The proportion of vehicles that rely solely|on a combustion engine will decline in the medium to long term") + "'",
    "RM56": "read as out of scope: its registered scope is oil, gas and coal reserves and refining, and the Annual Report 2016 names no such business of Rheinmetall's; it says that '"
    + said("RM56", "Electromobility is gaining importance as a result of decarbonization") + "'"}
quote("RM39", "date for 2013. The Company did not purchase any shares in 2013. Of its treasury stock, 214,557 shares")
quote("RM39", "The proportion of own shares held as treasury stock was 3.9 % or 1,524,233 shares on the balance sheet")
quote("RM46", "date for 2014 (previous year: 1,524,233 shares or 3.9 %). The Company did not purchase any shares in")
quote("RM46", "The proportion of own shares held as treasury stock was 1,225,511 shares or 3.1 % on the balance sheet")
quote("RM52", "The proportion of own shares held as treasury stock was 1,035,785 shares or 2.4 % on the balance sheet")
quote("RM52", "Rheinmetall AG did not exercise this")
quote("RM51", "Rheinmetall will receive gross proceeds of approx. EUR 230 million from the capital increase.")
quote("RM56", "Once again, Rheinmetall AG did not")
CASH = {"RM39": "Rheinmetall bought none of its own shares in 2013 and held 1,524,233 at the end of the year",
        "RM46": "Rheinmetall bought none of its own shares in 2014 and held 1,225,511 at the end of the year",
        "RM52": "Rheinmetall raised about €230 million with 3,959,850 new shares in November 2015, bought none of its own and held 1,035,785 at the end of the year",
        "RM56": "Rheinmetall bought none of its own shares in 2016 and held 870,788 at the end of the year"}
DIV = {"RM39": (0.40, "that the net earnings be used to pay a dividend of €0.40 per share"), "RM46": (0.30, "that the net earnings be used to pay a dividend of €0.30 per share"),
       "RM52": (1.10, "that the net earnings be used to pay a dividend of €1.10 per share"), "RM56": (1.45, "that the net earnings be used to pay a dividend of €1.45 per share")}
SHARE_SRC = {2004: "RM3"}                              # 2004's share count; every later one is in a report of LINE
FY_OF = {"RM5": 2006, "RM9": 2007, "RM14": 2008, "RM20": 2009, "RM24": 2010, "RM29": 2011, "RM34": 2012, **YEAR}
for sid, y in YEAR.items():
    t, y1, y0, c = T[sid], str(y), str(y - 1), ANN[sid]
    ys = [str(k) for k in range(y - 9, y + 1)]
    upto = LINE[:LINE.index(sid) + 1]
    pick = lambda k: {q: next(allT[s][k][q] for s in reversed(upto) if q in allT[s][k]) for q in ys}      # from the latest report that prints the year
    i, l, v = next(x for x in lines(sid, "Cash flows from operating activities") if len(x[2]) == 2)
    quote(sid, l.strip())
    ocf = v[0]
    assert ocf == take(sid, r"Cash flow from operating activities(?: 2)?\s+€ million", 7, last=56)[0]
    j, l, v = next(x for x in lines(sid, "and investment property", first=i, last=i + 8) if len(x[2]) == 2)
    quote(sid, l.strip())
    add = v[0]
    cash = take(sid, r"Cash and cash equivalents\s+€ million", 7, last=56)[0]
    j, l, v = next(x for x in lines(sid, "Income taxes", first=5000) if len(x[2]) in (2, 3) and x[2][-2] < 0 and x[2][-2:] != [2.0, 3.0])
    quote(sid, l.strip())
    tax = -v[-2]
    assert abs(t["ebt"][y1] - tax - t["net"][y1]) <= (6 if y == 2014 else 1), (sid, tax, t["ebt"][y1], t["net"][y1])      # 2014: plus the discontinued unit's 5
    assert add < 0 and quote(sid, DIV[sid][1]) and t["dps"][y1] == DIV[sid][0]
    n = f"Annual Report {y}"
    exc = {k: x for k, x in {**LOSS, **DIST}.items() if int(k) <= y}
    eps = {k: x for k, x in pick("eps").items() if k not in exc}
    assert all(x > 0 for x in eps.values())
    d, a, ds, as_ = c["df_ebit_m"], c["au_ebit_m"], c["df_sales_m"], c["au_sales_m"]
    srcs = [SHARE_SRC[k] for k in SHARE_SRC if k >= y - 9] + [s for s in upto if FY_OF[s] >= y - 9]
    norm = ("reported earnings per share of the ordinary share, undiluted equals diluted, IFRS, continuing and discontinued operations; the ten fiscal years to the latest one; 2009 is excluded with its own "
            "days: " + g["LOSS"])
    for k in ("2013", "2014"):
        if k in exc:
            norm += f"; {k} is excluded with its own days: " + exc[k]["note"]
    norm += "; 2012 is €4.55 as the Annual Report 2013 restates it for the revised pension standard, €5.00 before"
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
         "cash_m": cash, "dividend_annual": DIV[sid][0], "dividend_note": f"the FY{y} dividend proposed to the annual general meeting ({n})", "cash_return_text": CASH[sid],
         "groups": sorted([["Automotive", as_[0] / 1000, pct(*as_)], ["Defence", ds[0] / 1000, pct(*ds)]], key=lambda x: -x[1]),
         "groups_basis": f"FY{yy(y)} sales by sector ({n})", "why": WHY[sid], "pe_window_start": "2003-01-01", "normalization": norm}
    reads = {k: ABSENT.format(y, w) for k, (_, w) in SEEN.items()}
    if sid in ENERGY:
        reads["ENERGY_TRANSITION"] = ENERGY[sid]
    v["theme_reads"] = reads
    if y >= 2014:                                      # the company's operating margin (before special items), which its outlooks guide from this report on
        v["operating_margin"] = {"by_year": {k: t["op_margin"][k] for k in ys if k in t["op_margin"]}, "note": f"operating result margin, before special items ({n})"}
    F["history_vintages"].append(v)

# ══ outlooks: group sales, a point, a range or (2017) a growth rate; from the Annual Report 2014 on an operating margin in percent as well ══
base = {2014: T["RM39"]["sales"]["2013"], 2015: T["RM46"]["sales"]["2014"], 2016: T["RM52"]["sales"]["2015"], 2017: T["RM56"]["sales"]["2016"]}


def G(fy, sid, doc, sales, lo, hi, word, words, margin=None, growth=False):
    b = base[fy]
    if growth:                                         # stated as growth: the sales it implies, on the year before as reported
        rate = [float(lo), float(hi)]
        for x in {lo, hi}:
            assert re.search(rf"(?<![\d.]){x:g} ?%", sales), (sid, x, sales)
        lo, hi = (round(b * (1 + x / 100) / 1000, 3) for x in rate)
    else:
        for x in {lo, hi}:
            assert re.search(rf"(?:€|EUR ?){x:.1f} billion", sales), (sid, x, sales)
    k = {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "words": words, "sales_b": round((lo + hi) / 2, 3),
         "sales_growth": pct((lo + hi) / 2 * 1000, b), "sales_quote": sales, "sales_word": word}
    if hi > lo:
        k["sales_range_b"] = [lo, hi]
        k["sales_growth_range"] = [pct(lo * 1000, b), pct(hi * 1000, b)]
    if growth:
        k["sales_growth_stated"] = rate
        assert (k.get("sales_growth_range") or [k["sales_growth"]] * 2) == rate, k
    if margin:
        x, q_ = margin
        assert re.search(rf"(?<![\d.]){x:g} ?%", q_), (sid, q_)
        k["op_margin"], k["op_margin_quote"] = float(x), q_
    return k


S = said
M15 = "this results in a margin|expectation for the current fiscal year of around 5 %."
F["guides"] += [
    G(2014, "RM39", "Annual Report 2013", S("RM39", "In 2014, we expect the Group to achieve sales of between €4.8 billion and €4.9 billion, following|€4.6 billion in the previous fiscal year."), 4.8, 4.9, "between",
      S("RM39", "We expect the Group to achieve an operating result of between €230 million and €250 million in fiscal|2014.") + " " + S("RM39", "Group EBIT of between €220 million and €240 million is forecast.")),
    G(2014, "RM40", "report on Q1/2014", S("RM40", "In 2014, we still expect the Group to achieve sales of between €4.8 billion and €4.9 billion."), 4.8, 4.9, "between",
      S("RM40", "We expect the Group to achieve an operating result of between €230 million and €250 million in fiscal|2014.") + " " + S("RM40", "Group EBIT of between €220 million and €240 million is forecast.")),
    G(2014, "RM41", "ad hoc release of 2014-08-07", S("RM41", "Rheinmetall now expects the Group to achieve sales of between EUR4.6 billion and EUR4.7 billion in the current fiscal year (previously: EUR4.8 billion to EUR4.9 billion)"),
      4.6, 4.7, "between", S("RM41", "Rheinmetall expects the Group to achieve an operating result (EBIT) of between EUR200 million and EUR220 million in fiscal 2014 (previously: EUR230 million to EUR250 million).")),
    G(2014, "RM42", "report on H1/2014", S("RM42", "Rheinmetall now expects the Group to achieve sales of between €4.6 billion and €4.7 billion|in the current fiscal year (previously: €4.8 billion to €4.9 billion)"), 4.6, 4.7, "between",
      S("RM42", "Rheinmetall expects the Group to achieve an operating result (EBIT) of between|€200 million and €220 million in fiscal 2014 (previously: €230 million to €250 million).")),
    {"fy": 2014, "published": PUB["RM43"], "source": "RM43", "doc": "ad hoc release of 2014-11-03", "words": S("RM43", "Rheinmetall AG is lowering its 2014 forecast for the Group operating result (EBIT before special items) to EUR150 million.")
     + " " + S("RM43", "Rheinmetall is now anticipating a moderate loss of EUR-10 million before special items.") + " (Defence)"},
    G(2014, "RM44", "report on 3Q/2014", S("RM44", "Rheinmetall is now anticipating consolidated sales of around €4.6 billion for the current fiscal|year (previously between €4.6 billion and €4.7 billion)."), 4.6, 4.6, "around",
      S("RM44", "Rheinmetall expects the Group to achieve an operating result (EBIT before special|items) of €150 million in fiscal 2014 (previously: €200 million to €220 million).")),
    G(2015, "RM46", "Annual Report 2014", S("RM46", "In 2015, we expect the Rheinmetall Group to achieve sales of between €4.8|billion and €5.0 billion, following €4.7 billion in 2014."), 4.8, 5.0, "between",
      S("RM46", "On the basis of the forecast sales growth, we expect the Group to|achieve higher profits in fiscal year 2015."), (5, S("RM46", M15))),
    G(2015, "RM47", "report on Q1/2015", S("RM47", "Rheinmetall continues to expect consolidated sales of between|€4.8 billion and €5.0 billion."), 4.8, 5.0, "between",
      S("RM47", "Rheinmetall anticipates a correspond=|ing rise of the EBT margin across the Group.").replace("correspond-ing", "corresponding"), (5, S("RM47", "this results in a margin|expectation for the current fiscal year of around 5%."))),
    G(2015, "RM48", "report on H1/2015", S("RM48", "Rheinmetall is now anticipating consolidated sales of around €5.0 billion for the current fiscal|year, at the upper end of the range of €4.8 billion to €5.0 billion that was previously forecast."), 5.0, 5.0, "around",
      S("RM48", "Rheinmetall anticipates a correspond=|ing rise in the EBT margin across the Group.").replace("correspond-ing", "corresponding"), (5, S("RM48", "this results in a margin|expectation for the Group for the current fiscal year of around 5 %."))),
    G(2015, "RM49", "report on 3Q/2015", S("RM49", "Rheinmetall now expects consolidated sales of approximately €5.1 billion|and is therefore slightly increasing its forecast"), 5.1, 5.1, "approximately",
      S("RM49", "this results in a margin expectation for the Group of slightly above 5 % for the|current fiscal year. The Group forecast for the margin was previously around 5 %.")),
    G(2016, "RM52", "Annual Report 2015", S("RM52", "We anticipate an increase in sales of more than 5 % to around €5.5 billion, compared with|about €5.2 billion in 2015."), 5.5, 5.5, "around",
      S("RM52", "We anticipate further|improvements in earnings in the Group for fiscal 2016."), (6, S("RM52", "this results in an expected return of about 6 % for the Rheinmetall Group."))),
    G(2016, "RM53", "report on Q1/2016", S("RM53", "Rheinmetall expects the growth to continue and sales to rise by more than 5 % to|around €5.5 billion, compared with about €5.2 billion in 2015."), 5.5, 5.5, "around",
      S("RM53", "Rheinmetall anticipates further improvements in Group earnings in fiscal 2016."), (6, S("RM53", "this|results in an expected return of about 6 % for the Rheinmetall Group."))),
    G(2016, "RM54", "report on H1/2016", S("RM54", "Rheinmetall expects the growth to continue and sales to rise by more than 5 % to around|€5.5 billion, compared with about €5.2 billion in 2015."), 5.5, 5.5, "around",
      S("RM54", "Rheinmetall anticipates further improvements in Group earnings in fiscal 2016."), (6, S("RM54", "this results in an expected return|of about 6 % for the Rheinmetall Group."))),
    G(2016, "RM55", "report on 3Q/2016", S("RM55", "The former|annual forecast of around €5.5 billion is now being adjusted to around €5.6 billion."), 5.6, 5.6, "around",
      S("RM55", "Rheinmetall anticipates further improvements in Group earnings in fiscal 2016."), (6, S("RM55", "this results in an|expected return of about 6 % for the Rheinmetall Group."))),
    G(2017, "RM56", "Annual Report 2016", S("RM56", "Annual Group sales are expected to grow organically by 4% to 5% in the current fiscal|year, based on €5.6 billion in 2016."), 4, 5, "between",
      S("RM56", "we anticipate a corresponding rise in the EBT margin across|the Group."), (6.3, S("RM56", "this results in a return of 6.3% for the|Rheinmetall Group, as in the previous year.")), growth=True),
    G(2017, "RM57", "report on Q1/2017", S("RM57", "Annual Group sales are|expected to grow organically by 4% to 5% in the current fiscal year, based on €5.6 billion in 2016."), 4, 5, "between",
      S("RM57", "We also|anticipate that earnings will continue to improve in the Defence sector in 2017 and expect an operating|EBIT margin of between 5.0% and 5.5%."), (6.3, S("RM57", "this results in a return of 6.3% for the|Rheinmetall Group, as in the previous year.")), growth=True),
    G(2017, "RM58", "report on H1/2017", S("RM58", "organic growth of around 6% is anticipated for the current fiscal year. We had previously|anticipated growth of between 4% and 5% for the Group."), 6, 6, "around",
      S("RM58", "We anticipate that|earnings will continue to improve in the Defence sector in 2017 and expect an operating earnings margin|of between 5.0% and 5.5%."), (6.5, S("RM58", "this results in a slight increase in the|operating margin of around 6.5% for the Rheinmetall Group.")), growth=True),
    G(2017, "RM59", "report on 3Q/2017", S("RM59", "we are still anticipating organic growth of around 6 % for the Rheinmetall|Group in the current fiscal year."), 6, 6, "around",
      S("RM59", "this results in an operating return of|slightly more than 6.5 % for the Rheinmetall Group."), growth=True),
]

# ══ company news between the reports: text only, from each release until the next annual report ══
quote("RM41", "Due to the contribution of the Aluminium-Technologie business unit to a joint venture with the Chinese company HUAYU Automotive Systems Co. Ltd (HASCO), sales of approximately EUR200 million")
quote("RM41", "the export license for the Mulino combat training center in Russia has been withdrawn")
quote("RM45", "The total fine amounts to EUR 37.07 million.")
F["strategy_events"] += [
    {"published": PUB["RM41"], "source": "RM41", "text": ("said on August 7, 2014 that its Aluminium-Technologie business unit goes into a joint venture with the Chinese company HASCO, which takes about "
                                                          "€200 million out of the year's sales forecast, and that the export license for a combat training center in Russia has been withdrawn")},
    {"published": PUB["RM45"], "source": "RM45", "text": ("said on December 10, 2014 that its Bremen subsidiary Rheinmetall Defence Electronics accepts a fine of €37.07 million over payments made in "
                                                          "arms deals in Greece")}]
quote("RM50", "by issuing up to 3.959.850 new ordinary bearer shares")
quote("RM51", "The transaction relating to 3,959,850 new ordinary bearer shares")
F["capital_events"] += [
    {"published": PUB["RM50"], "source": "RM50", "text": "resolved on November 10, 2015 to issue up to 3,959,850 new shares for cash"},
    {"published": PUB["RM51"], "source": "RM51", "text": "placed 3,959,850 new shares in November 2015, for about €230 million"}]
for k in ("strategy_events", "capital_events"):
    F[k].sort(key=lambda x: x["published"])

# ══ prices: each report's yearly high, low and last close are Yahoo's ══
PX_RAW = {str(y): (lambda c: [max(c), min(c), c[-1]])([c for d, c in CLOSES.items() if d[:4] == str(y)]) for y in range(2007, 2017)}
PX = {y: [math.floor(x * 100 + 0.5001) / 100 for x in c] for y, c in PX_RAW.items()}
for sid, y in YEAR.items():
    v = [take(sid, rf"Stock price, annual {k}\s+€", 7) for k in ("high", "low", "closing")]
    for i, q in enumerate(range(y, y - 7, -1)):
        assert all(abs(a - b) < 0.0051 for a, b in zip(PX_RAW[str(q)], [x[i] for x in v])), (sid, q, PX_RAW[str(q)], [x[i] for x in v])
F["price_basis_2014_2017"] = {"sources": {sid: [str(q) for q in range(y - 6, y + 1)] for sid, y in YEAR.items()}, "yearly_close_high_low_last": PX,
                              "note": "each year's highest, lowest and last Xetra close as the annual reports 2013 to 2016 print them; Yahoo's closes on the days with volume give them to the cent (rounded half up)"}

DOC = ("Rheinmetall (Xetra: RHM) 2014-2017, appended by retro/generators/rhm/gen_rhm_2014.py from Rheinmetall's own reports (retro/README.md, 'RHM 2014-2017'). "
       "Method r2. The 2008-2013 facts are unchanged. Do not edit by hand.")
docs = {k: F.pop(k) for k in ("_doc_2008_2009", "_doc_2010_2013")}
F = {**docs, "_doc_2014_2017": DOC, **F}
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
        print(p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "df_pct", "au_pct", "bl_pct", "ebit_margin", "ebit_margin_bp", "pretax_margin", "eps_q", "eps_q_prior", "shares_m")))
    for v in F["history_vintages"][7:]:
        print(v["published"], v["sources"], v["eps_normalized"], list(v["excluded_years"]), v["fcf_m"], v["cash_m"], v["tax_rate"], v["prev_fy_df_pct"], v["prev_fy_au_pct"], v["groups"], v.get("operating_margin"))
    for x in F["guides"][-18:]:
        print(x["published"], x["fy"], x.get("sales_b"), x.get("sales_growth"), x.get("sales_growth_range"), x.get("op_margin"), "|", x.get("op_margin_quote"), "|", x.get("sales_quote"), "|", x["words"])
    print({k: (v["eps"], v["eps_without_items_30pct_tax"], v["kept"]) for k, v in F["one_off_tests_2013_2016"].items()})
