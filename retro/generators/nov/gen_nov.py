#!/usr/bin/env python3
"""
Generate retro/facts/NOV.json (Novo Nordisk A/S, B shares, Copenhagen; Yahoo NOVO-B.CO, Danish kroner) from the company's 6-K filings
at the SEC (CIK 353278; retro/README.md, "NOV"). NOV is the series key (the Xetra symbol): not NOV Inc., whose Yahoo symbol is never used.

    python3 retro/tools/edgar.py index 353278 DIR
    python3 retro/tools/edgar.py fetch 353278 DIR --from 2007-01-01 --to 2009-12-31 --forms 6-K
    python3 retro/tools/edgar.py fetch 353278 DIR --acc 0001156973-03-000205 0001156973-03-000290 0000891092-04-000644 \\
        0001156973-04-000211 0001208646-05-000043 0001208646-05-000095 0001208646-06-000066 0001208646-06-000090
    python3 -I retro/generators/nov/gen_nov.py DIR          # -> retro/facts/NOV.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own row of the filing by label (row()), and the generator asserts: the two segments add to total sales;
each printed margin and growth rate follows from its figures; each year-ago quarter equals that quarter's own announcement; the four
quarters add to the year; each year agrees between the documents that report it on one basis; Yahoo's year-end closes equal the annual
reports' quoted prices.

Dates. A company announcement (a 6-K 'Financial statement' or 'Interim financial report') counts from the date it prints: each announces
an investor conference call at 13.00 CET the same day, so it was public before that day's 17:00 Copenhagen close; the 6-K that carries it
was often filed a day or more later. An annual report counts from its 6-K's acceptance (EDGAR's UTC time, converted): before the close,
that day; after it, the next trading day.

Prices. Yahoo's NOVO-B.CO rows with no volume carry the last close forward, many at twice their level (they miss a split), and its 2001
rows hold copies with day and month exchanged; both are listed in 'price_exclusions' by the rule in bad_rows(), and the builder drops them.

Extending: append the later filings to SRC, PRINTS, GUIDES and VINTAGES, move RANGE_END, and keep every earlier entry as it is.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

SYMBOL = "NOVO-B.CO"
RANGE_END = "2009-12-31"          # price_exclusions run to here; move it with the range
FIRST_CLEAN = "2001-04-05"        # the first day after Yahoo's block of exchanged and carried-forward rows (bad_rows asserts it)
OUT = os.path.join(ROOT, "retro", "facts", "NOV.json")
DIR = sys.argv[1]
CPH = ZoneInfo("Europe/Copenhagen")
CALL = "the announcement's investor conference call is at 13.00 CET the same day, so it was public before the 17:00 Copenhagen close"

# ── sources: accession, printed date of the announcement (None: an annual report, dated by its 6-K's acceptance), title, supports ──
SRC = {
    "NN1": ("0001156973-03-000205", "2003-02-06", "Financial statement for 2002", "gross profit 1998-1999 (rule T's 1999 gross margin change)"),
    "NN2": ("0001156973-03-000290", None, "Annual Financial Report 2002", "the summary 1997-2002: turnover, the therapy areas, operating profit, diluted EPS and shares of 1997 and 1998; rule T's 1998 and 1999 changes"),
    "NN3": ("0000891092-04-000644", "2004-02-05", "Financial statement for 2003", "gross profit 1999-2000 (rule T's 2000 gross margin change)"),
    "NN4": ("0001156973-04-000211", None, "Annual Financial Report 2003", "the summary 1999-2003: turnover, the segments, operating profit, diluted EPS and shares of 1999; rule T's 2000 changes"),
    "NN5": ("0001208646-05-000043", "2005-01-28", "Financial statement 2004", "gross profit 2000-2001 under IFRS (rule T's 2001 gross margin change)"),
    "NN6": ("0001208646-05-000095", None, "Annual Report 2004", "the summary 2000-2004 under IFRS: sales, the segments, operating profit, diluted EPS and shares of 2000; rule T's 2001 changes"),
    "NN7": ("0001208646-06-000066", "2006-01-27", "Financial statement for 2005", "gross profit 2001-2002 (rule T's 2002 gross margin change)"),
    "NN8": ("0001208646-06-000090", None, "Annual Report 2005", "the summary 2001-2005: sales, the segments, operating profit, diluted EPS and shares of 2001; rule T's 2002 changes"),
    "NN9": ("0001208646-07-000081", "2007-01-31", "Financial statement for 2006", "gross profit 2002-2006 (rule T's 2003-2006 gross margin changes); the 2006 dividend of DKK 7.00 per share of DKK 2"),
    "NN10": ("0001208646-07-000097", None, "Annual Report 2006", "the FY2006 history vintage: the summary 2002-2006 (sales, the segments, operating profit, profit before income taxes, diluted EPS and shares); rule T's 2003-2006 changes; the business and patent sentences"),
    "NN11": ("0001208646-07-000411", "2007-08-03", "Financial statement for the first six months of 2007", "the Q2 2007 print and the 2007 outlook"),
    "NN12": ("0001208646-07-000525", "2007-10-31", "Financial statement for the first nine months of 2007", "the Q3 2007 print and the 2007 outlook"),
    "NN13": ("0001208646-07-000555", "2007-11-26", "Novo Nordisk stock split information", "the split of each B share of DKK 2 into two of DKK 1 on 3 December 2007"),
    "NN14": ("0001208646-08-000019", "2008-01-15", "Novo Nordisk refocuses its activities within inhaled insulin and discontinues the development of AERx", "the cost of discontinuing AERx in 2007 and the 2007 sales outlook restated in words"),
    "NN15": ("0001208646-08-000031", "2008-01-31", "Financial statement for 2007", "the Q4 2007 print, the 2007 figures, the 2008 outlook, the proposed dividend of DKK 4.50"),
    "NN16": ("0001208646-08-000040", None, "Annual Report 2007", "the FY2007 history vintage: the summary 2003-2007 on the split basis; the business and patent sentences"),
    "NN17": ("0001208646-08-000113", "2008-04-30", "Financial statement for the first three months of 2008", "the Q1 2008 print and the 2008 outlook"),
    "NN18": ("0001208646-08-000218", "2008-08-07", "Financial statement for the first six months of 2008", "the Q2 2008 print and the 2008 outlook"),
    "NN19": ("0001208646-08-000283", "2008-10-30", "Financial statement for the first nine months of 2008", "the Q3 2008 print and the 2008 outlook"),
    "NN20": ("0001208646-09-000006", "2009-01-29", "Financial statement for 2008", "the Q4 2008 print, the 2008 figures, the 2009 outlook, the proposed dividend of DKK 6.00"),
    "NN21": ("0001208646-09-000021", None, "Annual Report 2008", "the FY2008 history vintage: the summary 2004-2008; the business and patent sentences"),
    "NN22": ("0001208646-09-000113", "2009-04-30", "Interim financial report for the first three months of 2009", "the Q1 2009 print and the 2009 outlook"),
    "NN23": ("0001208646-09-000194", "2009-08-06", "Interim financial report for the first six months of 2009", "the Q2 2009 print and the 2009 outlook"),
    "NN24": ("0001208646-09-000291", "2009-10-29", "Interim financial report for the first nine months of 2009", "the Q3 2009 print and the 2009 outlook"),
}
ROWS_FILE, TXT, ROWS, CHECK = {}, {}, {}, {}
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def load(sid):
    """A filing's text and its rows (cells): the HTML documents' converted rows, or a text document's lines split at two spaces."""
    if sid in TXT:
        return
    d = os.path.join(DIR, "other", SRC[sid][0])
    html = [f for f in glob.glob(d + "/6-K__*.rows.txt") if os.path.exists(f.replace(".rows.txt", ".htm"))]
    raw = [f for f in glob.glob(d + "/6-K__*.txt") if not f.endswith(".rows.txt")]
    assert len(html or raw) == 1, (sid, html, raw)
    f = (html or raw)[0]
    t = open(f, encoding="utf-8", errors="replace").read()
    ROWS_FILE[sid], TXT[sid] = f, norm(t)
    cells = [re.split(r" \| ", l) if html else re.split(r"\s{2,}", l.strip()) for l in t.splitlines()]
    ROWS[sid] = [[norm(c) for c in r if norm(c)] for r in cells]


def need(sid, s):
    """The string must be in the filing, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    CHECK.setdefault(ROWS_FILE[sid], [])
    if s not in CHECK[ROWS_FILE[sid]]:
        CHECK[ROWS_FILE[sid]].append(s)
    return s


def num(c, euro=False):
    """A printed number; euro: the Q4 2008 announcement's quarterly table writes 12.583 and 3,80."""
    c = c.replace("%", "").strip()
    if c in ("-", "–", "—"):
        return 0.0
    neg = c.startswith("(")
    c = c.strip("()").strip()
    c = c.replace(".", "").replace(",", ".") if euro else c.replace(",", "")
    return -float(c) if neg else float(c)


is_num = lambda c: re.fullmatch(r"\(?-?[\d.,]+\s*%?\)?%?", c) or c in ("-", "–", "—")


def row(sid, label, n, after=None, before=None, euro=False, skip=0):
    """The first n numbers of the first row whose label matches, between the rows matching 'after' and 'before'."""
    load(sid)
    on, seen = after is None, 0
    for r in ROWS[sid]:
        if not r:
            continue
        line = " ".join(r)
        if not on:
            on = re.search(after, line, re.I) is not None and "...." not in line
            continue
        if before and re.search(before, line, re.I):
            on = False
            continue
        if re.fullmatch(label, r[0], re.I):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                seen += 1
                if seen > skip:
                    need(sid, " | ".join(r) if ".rows.txt" in ROWS_FILE[sid] else " ".join(r))
                    return [num(c, euro) for c in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


def published(sid):
    acc, day = SRC[sid][:2]
    acceptance = ACC[acc][1]
    t = dt.datetime.fromisoformat(acceptance.replace("Z", "+00:00")).astimezone(CPH)
    if day:
        assert day <= t.date().isoformat(), (sid, "the 6-K precedes its announcement")
        return day, None, t
    if acceptance.endswith("T05:00:00.000Z"):
        raise SystemExit(f"{sid}: EDGAR gives no time")
    d = t.date().isoformat()
    if (t.hour, t.minute) >= (17, 0):
        d = min(x for x in DAYS if x > d)
        return d, f"its 6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time, after the 17:00 close: counted from the next trading day", t
    return d, f"its 6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time, before the 17:00 close", t


# ── Yahoo's rows ──
def series():
    c = retro_tool.chart(SYMBOL)
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    out = {}
    for i, t in enumerate(c["timestamp"]):
        if q["close"][i] is not None:
            out[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = tuple(q[k][i] for k in ("open", "high", "low", "close", "volume"))
    return out


def bad_rows(s):
    """{date: reason} for the rows to drop, to RANGE_END: no volume (a close carried forward); every row before FIRST_CLEAN; and, of two
    2001 rows equal in all five fields whose dates exchange day and month, the one farther from its neighbours' closes."""
    out = {d: "no volume: the last close carried forward" for d, r in s.items() if d <= RANGE_END and not r[4]}
    def swap(d):
        y, m, a = d.split("-")
        return f"{y}-{a}-{m}" if a <= "12" and a != m else None
    pairs = {d: swap(d) for d in s if d < "2002" and swap(d) in s and s[swap(d)] == s[d] and s[d][4]}
    live = sorted(d for d in s if d not in out and d not in pairs and d >= FIRST_CLEAN)
    for d in sorted(s):
        if d < FIRST_CLEAN and d not in out:
            assert d in pairs, (d, "a row before the clean start that is no exchanged copy")
            out[d] = "a copy of another day's row, day and month exchanged"
    gap = lambda d: abs(s[d][3] / ((s[max(x for x in live if x < d)][3] + s[min(x for x in live if x > d)][3]) / 2) - 1)
    for d, e in pairs.items():
        if d not in out and e not in out and d < e:
            worse = max((d, e), key=gap)
            assert gap(worse) > 2 * gap(min((d, e), key=gap)), (d, e, gap(d), gap(e), "undecided")
            out[worse] = "a copy of another day's row, day and month exchanged"
    return dict(sorted(out.items()))


S = series()
BAD = bad_rows(S)
DAYS = sorted(d for d in S if d not in BAD)

SOURCES = {}
for sid, (acc, day, title, supports) in SRC.items():
    load(sid)
    d, how, t = published(sid)
    if sid == "NN14":
        need(sid, "At 10 am CET tomorrow (15 January)")
        how = "the announcement of 14 January 2008 prints no time and calls investors for the next morning: counted from 15 January, before the open"
    elif sid == "NN13":
        need(sid, "will take effect as of 3 December 2007 for the Novo Nordisk B")
        how = f"its 6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time, before the 17:00 close"
        assert t.date().isoformat() == d and t.hour < 17
    elif day and day >= "2007-08":
        call = [x for x in ("At 13.00 CET today", "At 1.00 pm CET today") if x in TXT[sid]]
        assert call, (sid, "no conference call time")
        need(sid, call[0])
        how = CALL
    elif day:
        how = "the date of the announcement"
    SOURCES[sid] = {"published": d, "release_time": how, "filed": f"6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time",
                    "title": f"Novo Nordisk A/S, {title} (6-K, accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/353278/{acc.replace('-', '')}/{ACC[acc][4]}", "supports": supports}
    if day and sid not in ("NN13", "NN14"):       # the printed date, in either case
        y, m, a = d.split("-")
        assert re.search(rf"{int(a)} {dt.date.fromisoformat(d):%B} {y}", TXT[sid], re.I), (sid, d, "the printed date")
pub = lambda sid: SOURCES[sid]["published"]

# ── annual figures: each document's own summary ──
IFRS5 = dict(sales="Sales", dc="Diabetes care total", bio="Biopharmaceuticals total", op="Operating profit", pbt="Profit before income taxes",
             tax="Income taxes", np="Net profit", eps=r"Diluted earnings per share in DKK .*", sh="Average number of shares outstanding incl.*")
SUMMARY = {   # sid: (years, first row of the summary, its end, labels)
    "NN2": (range(1997, 2003), r"^Key figures in DKK \(million\) 1997", r"^Key figures in EUR",
            dict(sales="Net turnover", dc="Diabetes care", op=r"Operating profit \(EBIT\)", pbt="Profit before taxation", tax="Income taxes", np="Net profit",
                 b1=r"Haemostasis management \(NovoSeven®\)", b2="Growth hormone therapy", b3="Hormone replacement therapy", b4="Other")),
    "NN4": (range(1999, 2004), r"^Key figures in DKK \(million\) 1999", r"^Key figures in EUR",
            dict(sales="Net turnover", dc="Diabetes care total", bio="Biopharmaceuticals total", op=r"Operating profit \(EBIT\)",
                 pbt="Profit before taxation", tax="Income taxes", np="Net profit")),
    "NN6": (range(2000, 2005), r"^DKK million 2000 2001 2002 2003 2004", r"^EUR million", IFRS5),
    "NN8": (range(2001, 2006), r"^DKK million 2001 2002 2003 2004 2005", r"^EUR million", IFRS5),
    "NN10": (range(2002, 2007), r"^DKK million 2002 2003 2004 2005 2006", r"^EUR million", IFRS5),
    "NN16": (range(2003, 2008), r"^DKK million 2003 2004 2005 2006 2007", r"^EUR million", IFRS5),
    "NN21": (range(2004, 2009), r"^DKK million 2004 2005 2006 2007 2008", r"^EUR million",
             {**IFRS5, "sh": r"of options ‘in the money’ \(million\)"}),
}
A = {}
for sid, (years, start, end, labels) in SUMMARY.items():
    a = {}
    for k, lab in labels.items():
        # the per-share rows follow the EUR translation of the summary
        a[k] = dict(zip(years, row(sid, lab, len(years), after=start, before=None if k in ("eps", "sh") else end)))
    if sid in ("NN2", "NN4"):
        a["eps"] = dict(zip(years, row(sid, r"Earnings per share diluted in DKK .*", len(years))))
        a["sh"] = dict(zip(years, row(sid, r"Average number of shares outstanding incl share options.*", len(years))))
    if "b1" in a:
        a["bio"] = {y: sum(a[b][y] for b in ("b1", "b2", "b3", "b4")) for y in years}
    for y in years:
        assert abs(a["dc"][y] + a["bio"][y] - a["sales"][y]) <= 1, (sid, y, "the segments and total sales")
        assert abs(a["pbt"][y] - a["tax"][y] - a["np"][y]) <= 1, (sid, y, "tax and net profit")
        assert abs(a["np"][y] / a["sh"][y] - a["eps"][y]) < 0.03, (sid, y, a["np"][y] / a["sh"][y], a["eps"][y])
    A[sid] = a
for x, y in (("NN6", "NN8"), ("NN8", "NN10"), ("NN10", "NN16"), ("NN16", "NN21")):      # one basis: each year agrees between reports
    for yr in set(A[x]["sales"]) & set(A[y]["sales"]):
        for k in ("sales", "dc", "bio", "op", "pbt", "np"):
            assert A[x][k][yr] == A[y][k][yr], (x, y, yr, k)
for yr in range(1999, 2003):
    assert A["NN2"]["sales"][yr] == A["NN4"]["sales"][yr] and A["NN2"]["eps"][yr] == A["NN4"]["eps"][yr]
GP = {"NN1": range(1998, 2003), "NN3": range(1999, 2004), "NN5": range(2000, 2005), "NN7": range(2001, 2006), "NN9": range(2002, 2007)}
gp = {}
for sid, years in GP.items():
    gp[sid] = dict(zip(years, reversed(row(sid, "Gross profit", 5))))
    s5 = dict(zip(years, reversed(row(sid, r"(Sales|Net turnover)\**", 5))))
    m5 = dict(zip(years, reversed(row(sid, "Gross margin", 5))))
    for y in years:
        assert abs(gp[sid][y] / s5[y] * 100 - m5[y]) < 0.06, (sid, y, "gross margin")
    gp[sid] = {y: (gp[sid][y], s5[y]) for y in years}
YE = {2001: ("NN8", 342), 2002: ("NN10", 205), 2003: ("NN10", 241), 2004: ("NN10", 299), 2005: ("NN10", 355), 2006: ("NN10", 471)}
row("NN10", "Quoted price at year-end for B shares", 5)
for y, (_, q) in YE.items():
    last = max(d for d in DAYS if d < f"{y + 1}")
    assert abs(S[last][3] * 20 - q) <= 0.51, (y, last, S[last][3] * 20, q)          # Yahoo's series is on a 1:20 basis before December 2007

# ── rule T: each annual change from the latest document public on 2008-01-04 that reports both of its years ──
r1 = lambda x, d: round(x + 0.0, d)
CH = {1998: "NN2", 1999: "NN2", 2000: "NN4", 2001: "NN6", 2002: "NN8", 2003: "NN10", 2004: "NN10", 2005: "NN10", 2006: "NN10"}
GCH = {1999: "NN1", 2000: "NN3", 2001: "NN5", 2002: "NN7", 2003: "NN9", 2004: "NN9", 2005: "NN9", 2006: "NN9"}
RT = {}


def thresholds(vals, unit):
    v = sorted(vals)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(BEAR=f(v[0] + v[0] - med), BASE=f(v[0]), BULL=f(med), XBULL=f(v[-1]))


for k in ("dc", "bio", "sales"):
    raw = {str(y): {"x": [A[s][k][y - 1], A[s][k][y]], "source": s} for y, s in CH.items()}
    val = {y: r1((r["x"][1] / r["x"][0] - 1) * 100, 2) for y, r in raw.items()}
    RT[k] = dict(unit=1, lower_is_better=False, values=val, raw=raw, thresholds=thresholds(val.values(), 1))
raw = {str(y): {"x": [gp[s][y - 1][0], gp[s][y][0]], "s": [gp[s][y - 1][1], gp[s][y][1]], "source": s} for y, s in GCH.items()}
RT["gm"] = dict(raw=raw)
RT["opm"] = dict(raw={str(y): {"x": [A[s]["op"][y - 1], A[s]["op"][y]], "s": [A[s]["sales"][y - 1], A[s]["sales"][y]], "source": s} for y, s in CH.items()})
for k in ("gm", "opm"):
    val = {y: r1((r["x"][1] / r["s"][1] - r["x"][0] / r["s"][0]) * 1e4, 1) for y, r in RT[k]["raw"].items()}
    RT[k].update(unit=10, lower_is_better=False, values=val, thresholds=thresholds(val.values(), 10))

# ── quarterly prints: the quarterly table in DKK of each announcement; column 0 is the quarter, column 4 the year-ago quarter ──
PRINTS = [("Q2 2007", "NN11", 6), ("Q3 2007", "NN12", 7), ("Q4 2007", "NN15", 8), ("Q1 2008", "NN17", 5), ("Q2 2008", "NN18", 6), ("Q3 2008", "NN19", 7),
          ("Q4 2008", "NN20", 8), ("Q1 2009", "NN22", 5), ("Q2 2009", "NN23", 6), ("Q3 2009", "NN24", 7)]
NEXT = {"Q2 2007": ("Financial statement for the first nine months of 2007", "31 October 2007"),
        "Q3 2007": ("the full-year 2007 results", "31 January 2008"),
        "Q4 2007": ("Financial statement for the first three months of 2008", "30 April 2008"),
        "Q1 2008": ("Financial statement for the first six months of 2008", "7 August 2008"),
        "Q2 2008": ("Financial statement for the first nine months of 2008", "30 October 2008"),
        "Q3 2008": ("the full-year 2008 results", "29 January 2009"),
        "Q4 2008": ("Financial statement for the first three months of 2009", "30 April 2009"),
        "Q1 2009": ("Financial statement for the first six months of 2009", "6 August 2009"),
        "Q2 2009": ("Financial statement for the first nine months of 2009", "29 October 2009"),
        "Q3 2009": ("the full-year 2009 results", "2 February 2010")}
Q_LAB = dict(sales="Sales", gp="Gross profit", gm="Gross margin", op="Operating profit", opm="Operating margin", pbt="Profit before income taxes", np="Net profit",
             dc="Diabetes care total", bio="Biopharmaceuticals total", eps=r"Diluted earnings per share \(in DKK\)")
prints, QV = [], {}
START, END = r"^((Appendix|Encl) 1: )?Quarterly numbers in DKK$", r"^((Appendix|Encl) \d: )?Quarterly numbers in EUR"
for q, sid, ncol in PRINTS:
    euro = sid == "NN20"
    v = {k: row(sid, lab, ncol, after=START, before=END, euro=euro) for k, lab in Q_LAB.items()}
    try:
        v["opx"] = row(sid, r"Operating profit \(excl\.? AERx.*", 5 if ncol >= 5 and sid != "NN15" else 1, after=START, before=END, euro=euro)
        ox = row(sid, r"Operating margin \(excl\.? AERx.*", 5 if sid != "NN15" else 1, after=START, before=END, euro=euro)
    except SystemExit:
        assert sid in ("NN11", "NN12"), sid           # before the AERx discontinuation
        v["opx"] = v["op"]
        ox = v["opm"]
    if sid == "NN15":                                  # the Q4 2007 table prints the year-ago column only for the reported figure
        v["opx"] = [v["opx"][0]] + v["op"][1:]
        ox = [ox[0]] + v["opm"][1:]
    for i in (0, 4):
        assert abs(v["dc"][i] + v["bio"][i] - v["sales"][i]) <= 1, (q, i, "segments")
        for x, m in (("gp", v["gm"]), ("op", v["opm"]), ("opx", ox)):
            assert abs(v[x][i] / v["sales"][i] * 100 - m[i]) < 0.06, (q, i, x)
    yq = lambda s, n: f"{s[:2]} {int(s[3:]) - n}"
    QV[q] = v
    if yq(q, 1) in QV:
        for k in ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio"):
            assert QV[yq(q, 1)][k][0] == v[k][4], (q, k, "the year-ago quarter's own announcement")
    raw = {f"{k}_m": v[k][0] for k in ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio")}
    raw.update({f"{k}_prior_m": v[k][4] for k in ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio")})
    raw.update(eps_q=v["eps"][0], eps_q_prior=v["eps"][4])
    g = lambda k: r1((v[k][0] / v[k][4] - 1) * 100, 1)
    m = lambda k, i: v[k][i] / v["sales"][i] * 100
    yr, qn = int(q[3:]), int(q[1])
    np_, day = NEXT[q]
    stated = [x for x in SOURCES if pub(x) <= pub(sid) and x != "NN14" and day in TXT[x]]      # the calendar of this or an earlier announcement
    assert stated, (q, day, "the next announcement's date")
    need(stated[-1], day)
    p = dict(quarter=q, fy=yr, q=qn, published=pub(sid), source=sid, release=pub(sid), release_time=SOURCES[sid]["release_time"], raw=raw,
             sales_b=round(v["sales"][0] / 1000, 4), sales_pct=g("sales"), dc_pct=g("dc"), bio_pct=g("bio"),
             gross_margin=r1(m("gp", 0), 2), gross_margin_bp=r1((m("gp", 0) - m("gp", 4)) * 100, 1),
             op_margin=r1(m("opx", 0), 2), op_margin_bp=r1((m("opx", 0) - m("opx", 4)) * 100, 1),
             op_note=("operating profit excluding the costs of discontinuing AERx, as the announcement prints it (reported: "
                      f"DKK {v['op'][0]:,.0f}M vs DKK {v['op'][4]:,.0f}M)" if (v["op"][0], v["op"][4]) != (v["opx"][0], v["opx"][4]) else "operating profit as reported"),
             next_print=f"{'Q%d' % (qn % 4 + 1)} results: {np_}, {day}")
    if qn == 4:
        a = A["NN16" if yr == 2007 else "NN21"]
        four = [v[k][:4] for k in ("sales", "np", "op")]
        sales5, np5 = row(sid, "Sales", 5)[0], row(sid, "Net profit", 5)[0]
        eps5 = row(sid, r"Diluted earnings per share \(in DKK\)", 5)[0]
        assert abs(sum(four[0]) - sales5) <= 1 and abs(sum(four[1]) - np5) <= 1, (q, "the quarters add to the year")
        sh = row(sid, r".*the money['’] \(million\)\**", 4, after=START, before=END, euro=euro)
        sh = round(sum(sh) / 4, 1)
        assert abs(np5 / sh - eps5) < 0.01, (q, np5 / sh, eps5, sh)
        assert (sales5, np5, eps5) == (a["sales"][yr], a["np"][yr], a["eps"][yr]), (q, "the annual report that follows")
        p["fy_actual"] = dict(fy=yr, fy_label=f"FY{yr % 100:02d}", eps_normalized=eps5, revenue_dkk_b=sales5 / 1000, diluted_shares_m=sh,
                              sales_growth=r1((sales5 / row(sid, "Sales", 5)[1] - 1) * 100, 1), net_profit_m=np5,
                              normalization_note=f"diluted EPS DKK {eps5:.2f} as reported; shares: the mean of the four quarters' diluted averages")
    prints.append(p)

# ── the outlook: sales growth in local currencies (BASE), the reported figure (the revenue bridge) and the components (shown only) ──
def G(fy, sid, lc, dkk, quote, comp, kind="range", when=None, note=""):
    for s in [quote] + [c for c in comp]:
        need(sid, s)
    return dict(fy=fy, published=when or pub(sid), source=sid, doc=SRC[sid][2], sales_lc=lc, sales_dkk=dkk, kind=kind, quote=quote, components="; ".join(comp), note=note)


GUIDES = [
    G(2007, "NN11", [11.0, 14.0], [7.0, 10.0], "Novo Nordisk expects 11-14% growth in SALES measured in local currencies for 2007.",
      ["OPERATING PROFIT as reported is now expected to grow by around 10%"]),
    G(2007, "NN12", [11.0, 14.0], [6.0, 9.0], "Novo Nordisk still expects 11–14% growth in sales for 2007, measured in local currencies.",
      ["The expectation for operating profit growth as reported is now close to 10%", "a net financial income of around DKK 1,950 million for 2007",
       "an effective tax rate of around 22%"]),
    G(2007, "NN14", [11.0, 14.0], [6.0, 9.0], "sales growth measured in local currencies is now expected to be realised in the middle of the 11-14% range indicated",
      ["a non-recurring cost of around DKK 1.3 billion"], kind="words", note="the range restated in words: the last numeric range stands (the ACN rule)"),
    G(2008, "NN15", [10.0, 10.0], [6.5, 6.5], "Novo Nordisk expects slightly more than 10% growth in SALES measured in local currencies for 2008.",
      ["reported OPERATING PROFIT is expected to increase by at least 25%", "a NET FINANCIAL INCOME of DKK 450 million", "is expected to be approximately 24%",
       "around 3.5 percentage points lower than the growth rate measured in local currencies"], kind="point",
      note="'slightly more than 10%' is read as the point 10%"),
    G(2008, "NN17", [10.0, 13.0], [4.0, 7.0], "Novo Nordisk now expects a sales growth of 10-13% measured in local currencies for 2008",
      ["growth in reported operating profit for 2008 is now slightly more than 20%", "a net financial income of DKK 600 million", "still expected to be approximately 24%",
       "around 6 percentage points lower than the growth rate measured in local currencies"]),
    G(2008, "NN18", [11.0, 13.0], [5.0, 7.0], "- in local currencies | 11–13% | 10–13%",
      ["- as reported | 22–25% | Slightly more than 20%", "Net financial income | DKK 800 million | DKK 600 million", "Effective tax rate | Approximately 24% | Approximately 24%",
       "- as reported | Around 6 percentage points | Around 6 percentage points"]),
    G(2008, "NN19", [11.0, 13.0], [8.0, 10.0], "- in local currencies | 11–13% | 11–13%",
      ["- as reported | 32–35% | 22–25%", "Net financial income | DKK 350 million | DKK 800 million", "Effective tax rate | Approximately 24% | Approximately 24%",
       "- as reported | Around 3 percentage points | Around 6 percentage points"]),
    G(2009, "NN20", [10.0, 10.0], [15.0, 15.0], "- in local currencies | At the level of 10%",
      ["- as reported | Around 5 percentage points higher", "- as reported | Around 9 percentage points higher", "Net financial expense | Around DKK 1.6 billion",
       "Effective tax rate | Around 24%"], kind="point", note="'at the level of 10%' is the point 10%"),
    G(2009, "NN22", [10.0, 10.0], [14.5, 14.5], "- in local currencies | At the level of 10% | At the level of 10%",
      ["- as reported | Around 4.5 percentage | Around 5 percentage", "- underlying | At least 10% | At the level of 10%", "- as reported | Around 8 percentage | Around 9 percentage",
       "Net financial expense | Around DKK 1.5 billion | Around DKK 1.6 billion", "Effective tax rate | Approximately 23% | Approximately 24%"], kind="point",
      note="'at the level of 10%' is the point 10%"),
    G(2009, "NN23", [10.0, 10.0], [12.0, 12.0], "- in local currencies | At the level of 10% | At the level of 10%",
      ["- as reported | Around 2 percentage points | Around 4.5 percentage points", "- in local currencies | 12–14% | At least 10%",
       "- as reported | Around 4 percentage points | Around 8 percentage points", "Net financial expense | Around DKK 900 million | Around DKK 1.5 billion",
       "Effective tax rate | Approximately 23% | Approximately 23%"], kind="point", note="'at the level of 10%' is the point 10%"),
    G(2009, "NN24", [10.0, 10.0], [11.5, 11.5], "- in local currencies | At the level of 10% | At the level of 10%",
      ["- as reported | Around 1.5 percentage | Around 2 percentage points", "- in local currencies | Around 15% | 12–14%",
       "- as reported | Around 3 percentage points | Around 4 percentage points", "Net financial expense | Around DKK 750 million | Around DKK 900 million",
       "Effective tax rate | Approximately 23% | Approximately 23%"], kind="point", note="'at the level of 10%' is the point 10%"),
]
# the operating profit, financial and tax guides as numbers, for the sensitivity test only (sens_nov.py); no model reads them
DERIVED = {"NN12": (10, 1950, 22), "NN14": (10, 1950, 22), "NN15": (25, 450, 24), "NN17": (20, 600, 24), "NN18": (23.5, 800, 24), "NN19": (33.5, 350, 24),
           "NN20": (19, -1600, 24), "NN22": (18, -1500, 23), "NN23": (17, -900, 23), "NN24": (18, -750, 23)}
for g in GUIDES:
    if g["source"] in DERIVED:
        g["sens_components"] = dict(zip(("op_growth_pct", "net_financials_m", "tax_pct"), DERIVED[g["source"]]))

# ── history vintages: the ten fiscal years to the latest one, each from the latest report that covers it ──
WHY = {
    "NN10": ["Novo Nordisk is a focused healthcare company headquartered in Denmark. The company is the world leader in diabetes care and has the broadest diabetes product portfolio in the industry, including advanced insulin delivery systems.",
             "The main NovoSeven® patents expire in November 2010 (in the US) and February 2011 (in the EU)."],
    "NN16": ["Novo Nordisk is a focused healthcare company headquartered in Denmark.", "Novo Nordisk is a world leader in diabetes care.",
             "Novo Nordisk has a generally low short-term exposure to patent expiration, but, like other branded products, is exposed to competition."],
    "NN21": ["Novo Nordisk is a focused healthcare company and a world leader in diabetes care.",
             "Biosimilar competition The market for therapeutic proteins is becoming more attractive to biosimilar producers"],
}
ORDER = ["NN2", "NN4", "NN6", "NN8", "NN10", "NN16", "NN21"]
vintages = []
for sid in ("NN10", "NN16", "NN21"):
    docs = ORDER[:ORDER.index(sid) + 1]
    last = max(A[sid]["sales"])
    src = {y: [d for d in docs if y in A[d]["sales"]][-1] for y in range(last - 9, last + 1)}
    a = A[sid]
    for s in docs:
        assert "cyclical" not in TXT[s].lower(), (s, "a 'cyclical' business reading")
    for w in WHY[sid]:
        need(sid, w)
    op = a["op"][last]
    if sid == "NN16":
        op = row(sid, r"Operating profit excl AERx® \*\)", 1, skip=0)[0] if False else float(re.search(r"Operating profit excl AERx® \*\) \| DKK million \| ([\d,]+)", TXT[sid]).group(1).replace(",", ""))
        need(sid, "Operating profit excl AERx® *) | DKK million | 10,267")
    if sid == "NN21":
        assert row("NN20", r"Operating profit \(excl AERx®\)1\)", 2)[1] == 10267
        op = row("NN20", r"Operating profit \(excl AERx®\)1\)", 2)[0]
    g = lambda k: r1((a[k][last] / a[k][last - 1] - 1) * 100, 1)
    quotes = "; ".join(f"'{w}'" for w in WHY[sid])
    vintages.append(dict(
        published=pub(sid), source=sid, sources=list(dict.fromkeys(src.values())) + (["NN20"] if sid == "NN21" else []), fy_label=f"FY{last % 100:02d}",
        eps_normalized={str(y): A[s]["eps"][y] for y, s in src.items()}, eps_published={str(y): pub(s) for y, s in src.items()}, eps_source={str(y): s for y, s in src.items()},
        revenue_dkk_b={str(y): A[s]["sales"][y] / 1000 for y, s in src.items()},
        diluted_shares_m={str(y): A[s]["sh"][y] for y, s in src.items()}, shares_published={str(y): pub(s) for y, s in src.items()},
        net_profit_m={str(y): A[s]["np"][y] for y, s in src.items()},
        eps_basis="diluted earnings per share as reported, each year from the latest annual report that covers it (before 2000 under Danish GAAP, from 2000 under IFRS)",
        prev_fy_op_margin=r1(op / a["sales"][last] * 100, 2), op_margin_note="excluding the costs of discontinuing AERx, as the company prints it" if op != a["op"][last] else "as reported",
        check_pretax_margin=r1(a["pbt"][last] / a["sales"][last] * 100, 2), tax_rate=round(a["tax"][last] / a["pbt"][last], 4), prev_fy_sales_growth=g("sales"),
        groups=[["Diabetes care", a["dc"][last] / 1000, g("dc")], ["Biopharmaceuticals", a["bio"][last] / 1000, g("bio")]],
        why=f"the {SRC[sid][2]}: {quotes}; diabetes care {a['dc'][last] / a['sales'][last] * 100:.0f}% of {last} sales"))

# ── dividends, buybacks, the split ──
assert row("NN9", r"Dividend per share.*", 5)[0] == 7.0 and row("NN15", r"Dividend per share \(in DKK\)2\)", 5)[0] == 4.5
need("NN20", "will propose a 33% increase in dividend to DKK 6.00 per share of DKK 1")
need("NN15", "a 29% increase in dividend to DKK 4.50 per share of DKK 1")
DIV = [dict(year=2006, annual=7.0, published=pub("NN9"), source="NN9", note="the 2006 dividend, DKK 7.00 per share of DKK 2"),
       dict(year=2007, annual=4.5, published=pub("NN15"), source="NN15", note="the 2007 dividend proposed, DKK 4.50 per share of DKK 1"),
       dict(year=2008, annual=6.0, published=pub("NN20"), source="NN20", note="the 2008 dividend proposed, DKK 6.00 per share of DKK 1")]
need("NN12", "Novo Nordisk now expects to repurchase B shares equal to a cash value of around DKK 4.5 billion")
need("NN15", "ongoing share repurchase programme has been increased to DKK 16.5 billion")
need("NN20", "share repurchase programme has been increased by DKK 1 billion to DKK 18.5 billion")
BUY = [dict(published=pub("NN12"), source="NN12", note="B shares worth around DKK 4.5 billion to be repurchased in 2007"),
       dict(published=pub("NN15"), source="NN15", note="the share repurchase programme increased to DKK 16.5 billion"),
       dict(published=pub("NN20"), source="NN20", note="the share repurchase programme increased by DKK 1 billion to DKK 18.5 billion")]

sheet = dict(
    _doc="Novo Nordisk A/S, B shares, Copenhagen (Yahoo NOVO-B.CO, Danish kroner): dated facts from its 6-K filings, generated by retro/generators/nov/gen_nov.py "
         "(retro/README.md, 'NOV'). Never type a number here by hand.",
    ticker="NOV", yahoo_symbol=SYMBOL, listed_symbol="NOVO B", company="Novo Nordisk A/S", currency="DKK", sources=SOURCES, history_vintages=vintages, prints=prints,
    guides=GUIDES, dividends=DIV, buybacks=BUY,
    splits=[dict(effective="2007-12-03", ratio=2.0, published=pub("NN13"), source="NN13", note="each B share of DKK 2 split into two of DKK 1, first traded 3 December 2007")],
    events=[], company_names=[],
    listings=[dict(published=FIRST_CLEAN, effective=FIRST_CLEAN, exchange="Copenhagen", symbol="NOVO B", note="Novo Nordisk's B shares on the Copenhagen exchange")],
    rule_t=RT, price_window_start=FIRST_CLEAN,
    price_exclusions=BAD,
    kind_reading="no annual report read for these dates calls the business cyclical")
sheet["_price_doc"] = ("price_exclusions: Yahoo rows of NOVO-B.CO dropped by gen_nov.py's bad_rows() (no volume, or a 2001 copy with day and month exchanged); "
                       f"the P/E window starts at {FIRST_CLEAN}, the first day after them")
text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet unchanged" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(text)
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{OUT}: {len(prints)} prints, {len(vintages)} vintages, {len(GUIDES)} guides, {len(BAD)} price rows excluded; {sum(map(len, CHECK.values()))} strings to check")
for k, r in RT.items():
    print(k, list(r["values"].values()), list(r["thresholds"].values()))
