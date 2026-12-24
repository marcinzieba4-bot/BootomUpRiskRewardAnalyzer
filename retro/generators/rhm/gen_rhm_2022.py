#!/usr/bin/env python3
"""
Extend retro/facts/RHM.json (Rheinmetall AG; Xetra: RHM) with 2022-2026, from Rheinmetall's own reports and releases.

    python3 -I retro/generators/rhm/gen_rhm_2022.py DIR [--check]

DIR holds the documents and their text (fetch_rhm.py; from the Annual Report 2021 on each text holds the pages in layout, then in reading order).
gen_rhm_2018.py is run first, in memory (it runs the three before it), and its 2008-2021 facts must be byte for byte the committed ones (BASE_SHA);
this file only appends to them. Every figure is read from its own labelled row, every rate is computed, every quotation is asserted in its own
document. Writes DIR/checklist_rhm.json for all five parts.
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
BASE_SHA = "6aff0b1e69573290c593227ee8ecb1bd6cdf5e721592d75974e9096af0415efb"      # sha256 of the sheet gen_rhm_2018.py writes
g = {"__name__": "gen_rhm_2018", "__file__": os.path.join(HERE, "gen_rhm_2018.py")}
CHECK, argv = "--check" in sys.argv, sys.argv
sys.argv = [g["__file__"], argv[1], "--check"]                       # the base generator, writing nothing
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "the 2008-2021 facts differ from the committed ones"
F = json.loads(g["out"])
g0 = g["g0"]                                                         # gen_rhm.py's own names
quote, text, pct, yy, next_day, one, URLS, CLOSES, PUB, FLOW, DOCS = (g0[k] for k in (
    "quote", "text", "pct", "yy", "next_day", "one", "URLS", "CLOSES", "PUB", "FLOW", "DOCS"))
Q = quote
READING = "== the same report in reading order =="
layout = lambda sid: text(sid).split(READING)[0]

# ══ the sources: (file, title, day, words that give the day, supports) ══
AR = "This annual report was published on {}"
QS = "This quarterly statement was published on {}"
HY = "This half-yearly financial report was published on {}"
P_DAY = "{} | Press release"
ADD = {
    "RM88": ("adhoc_1047809", "ad hoc release of 2022-02-11: preliminary figures for 2021", "2022-02-11", "11-Feb-2022 / 12:30 CET/CEST",
             "preliminary sales and operating result of 2021; no earnings per share"),
    "RM89": ("adhoc_1047806", "ad hoc release of 2022-02-25: the dividend planned for 2021", "2022-02-25", "25-Feb-2022 / 11:51 CET/CEST", "a dividend of EUR 3.30 planned, before the supervisory board's approval"),
    "RM90": ("ar2021", "Annual Report 2021", "2022-03-17", AR.format("March 17, 2022."),
             "the year 2021, continuing operations, group and divisions; 2020 restated without the pistons business; the proposed dividend; the 2022 forecast"),
    "RM91": ("pr_2022-03-17", "press release of 2022-03-17: the year 2021", "2022-03-17", P_DAY.format("17/03/2022"), "the 2022 forecast raised against the annual report of the same day"),
    "RM92": ("q1-2022", "statement on Q1/2022", "2022-05-06", QS.format("May 6, 2022."), "three months of 2022 and 2021, group and divisions; the 2022 forecast"),
    "RM93": ("adhoc_1047803", "ad hoc release of 2022-07-27: the 2022 sales forecast updated", "2022-07-27", "27-Jul-2022 / 12:07 CET/CEST", "organic growth of around 15%, the lower end of the range"),
    "RM94": ("q2-2022", "report on H1/2022", "2022-08-05", HY.format("August 5, 2022."), "six months of 2022 and 2021, group and divisions; the 2022 forecast"),
    "RM95": ("q3-2022", "statement on 3Q/2022", "2022-11-10", QS.format("November 10, 2022."), "nine months of 2022 and 2021, group and divisions; the 2022 forecast"),
    "RM96": ("adhoc_1047800", "ad hoc release of 2022-11-13: the purchase of Expal Systems agreed", "2022-11-13", "13-Nov-2022 / 20:25 CET/CEST", "an enterprise value of EUR 1.2 billion"),
    "RM97": ("adhoc_1047797", "ad hoc release of 2023-01-06: sales and margin of 2022 on preliminary figures", "2023-01-06", "06-Jan-2023 / 14:06 CET/CEST",
             "the 2022 sales forecast replaced by a preliminary figure, the margin guidance raised; no earnings per share"),
    "RM98": ("adhoc_1047794", "ad hoc release of 2023-01-31: convertible bonds offered", "2023-01-31", "31-Jan-2023 / 07:45 CET/CEST", "two series, EUR 1 billion, convertible into up to about 3.14 million shares"),
    "RM99": ("adhoc_1047791", "ad hoc release of 2023-01-31: convertible bonds placed", "2023-01-31", "31-Jan-2023 / 18:11 CET/CEST", "the conversion price, EUR 309.90"),
    "RM100": ("ar2022", "Annual Report 2022", "2023-03-16", AR.format("March 16, 2023."), "the year 2022, continuing operations, group and divisions; the proposed dividend; the 2023 forecast"),
    "RM101": ("q1-2023", "statement on Q1/2023", "2023-05-04", QS.format("May 4, 2023."), "three months of 2023 and 2022, group and divisions; the 2023 forecast"),
    "RM102": ("pr_2023-08-01", "press release of 2023-08-01: the purchase of Expal Systems completed", "2023-08-01", P_DAY.format("01/08/2023"), "a purchase price of about EUR 1.2 billion"),
    "RM103": ("q2-2023", "report on H1/2023", "2023-08-10", HY.format("August 10, 2023."), "six months of 2023 and 2022, group and divisions; the 2023 forecast"),
    "RM104": ("adhoc_1047788", "ad hoc release of 2023-10-25: preliminary figures for Q3/2023", "2023-10-25", "25-Oct-2023 / 19:54 CET/CEST", "preliminary sales and operating profit of the quarter; the 2023 forecast"),
    "RM105": ("q3-2023", "statement on 3Q/2023", "2023-11-09", QS.format("November 9, 2023."), "nine months of 2023 and 2022, group and divisions; the 2023 forecast on a new definition of the operating result"),
    "RM106": ("pr_2023-12-20", "press release of 2023-12-20: the small-bore pistons business sold", "2023-12-20", P_DAY.format("20/12/2023"), "the last pistons business sold to Comitans Capital"),
    "RM107": ("ar2023", "Annual Report 2023", "2024-03-14", AR.format("March 14, 2024."), "the year 2023, continuing operations, group and divisions; 2022 restated; the proposed dividend; the 2024 forecast"),
    "RM108": ("q1-2024", "statement on Q1/2024", "2024-05-14", QS.format("May 14, 2024."), "three months of 2024 and 2023, group and segments; the 2024 forecast"),
    "RM109": ("adhoc_1047785", "ad hoc release of 2024-07-24: preliminary figures for Q2/2024", "2024-07-24", "24-Jul-2024 / 09:01 CET/CEST", "preliminary sales and operating result of the quarter; the 2024 forecast"),
    "RM110": ("q2-2024", "report on H1/2024", "2024-08-08", HY.format("August 8, 2024."), "six months of 2024 and 2023, group and segments; the 2024 forecast"),
    "RM111": ("adhoc_1047782", "ad hoc release of 2024-08-13: the purchase of Loc Performance agreed", "2024-08-13", "13-Aug-2024 / 21:06 CET/CEST", "an enterprise value of USD 950 million"),
    "RM112": ("q3-2024", "statement on 3Q/2024", "2024-11-07", QS.format("November 7, 2024."), "nine months of 2024 and 2023, group and segments; the 2024 forecast"),
    "RM113": ("pr_2024-12-02", "press release of 2024-12-02: the purchase of Loc Performance completed", "2024-12-02", P_DAY.format("02/12/2024"), "the purchase completed"),
    "RM114": ("ar2024", "Annual Report 2024", "2025-03-12", AR.format("March 12, 2025."), "the year 2024, group and segments; the proposed dividend; the 2025 forecast"),
    "RM115": ("adhoc_1047779", "ad hoc release of 2025-04-28: preliminary figures for Q1/2025", "2025-04-28", "28-Apr-2025 / 17:45 CET/CEST", "preliminary sales and operating result of the quarter; the 2025 forecast"),
    "RM116": ("q1-2025", "statement on Q1/2025", "2025-05-08", QS.format("May 8, 2025."), "three months of 2025 and 2024, group and segments; the 2025 forecast"),
    "RM117": ("q2-2025", "report on H1/2025", "2025-08-07", HY.format("August 7, 2025."), "six months of 2025 and 2024, group and segments; the 2025 forecast"),
    "RM118": ("adhoc_1047776", "ad hoc release of 2025-09-14: the purchase of Naval Vessels Lürssen agreed", "2025-09-14", "14-Sep-2025 / 22:45 CET/CEST", "the key terms agreed; the price not disclosed"),
    "RM119": ("q3-2025", "statement on 3Q/2025", "2025-11-06", QS.format("November 6, 2025."), "nine months of 2025 and 2024, group and segments; the 2025 forecast"),
    "RM120": ("adhoc_1047773", "ad hoc release of 2025-12-17: the civil division to be sold", "2025-12-17", "17-Dec-2025 / 20:12 CET/CEST",
              "the Power Systems division a discontinued operation; the 2025 forecast for continuing operations on a pro forma 2024"),
    "RM121": ("pr_2026-03-02", "press release of 2026-03-02: Naval Vessels Lürssen taken over", "2026-03-02", P_DAY.format("02/03/2026"), "the purchase completed"),
    "RM122": ("ar2025", "Annual Report 2025", "2026-03-11", "This report was published on March 11, 2026.",
              "the year 2025, continuing operations without the civil business, group and segments; 2024 restated; the proposed dividend; the 2026 forecast"),
    "RM123": ("adhoc_1047770", "ad hoc release of 2026-05-04: preliminary figures for Q1/2026", "2026-05-04", "04-May-2026 / 20:02 CET/CEST", "preliminary sales and operating result of the quarter; the 2026 forecast"),
    "RM124": ("q1-2026", "statement on Q1/2026", "2026-05-07", QS.format("7 May 2026"), "three months of 2026 and 2025, group and segments; the 2026 forecast"),
    "RM125": ("adhoc_1062413", "ad hoc release of 2026-06-03: the civil business sold", "2026-06-03", "03-Jun-2026 / 15:03 CET/CEST", "the sale to AEQUITA agreed; a further impairment"),
    "RM126": ("adhoc_1088612", "ad hoc release of 2026-07-02: the F126 programme cancelled", "2026-07-02", "02-Jul-2026 / 17:40 CET/CEST", "up to EUR 300 million of 2026 sales at risk"),
    "RM127": ("adhoc_1113596", "ad hoc release of 2026-07-29: preliminary figures for Q2/2026", "2026-07-29", "29-Jul-2026 / 12:39 CET/CEST", "preliminary sales and operating profit of the quarter"),
    "RM128": ("q2-2026", "report on H1/2026", "2026-08-06", "This financial report was published on 6 August 2026.", "six months of 2026 and 2025, group and segments; the lowered 2026 forecast"),
    "RM129": ("adhoc_1209979", "ad hoc release of 2026-11-04: the 2026 forecast lowered", "2026-11-04", "04-Nov-2026 / 17:38 CET/CEST", "sales of around EUR 13.2 billion, a margin of about 18.5%; figures of Q3"),
    "RM130": ("q3-2026", "statement on 3Q/2026", "2026-11-05", QS.format("5 November 2026"), "nine months of 2026 and 2025, group and segments; the lowered 2026 forecast"),
}
DOCS.update({s: (f, "Rheinmetall " + t, d, (f, w), sup) for s, (f, t, d, w, sup) in ADD.items()})
SAME_DAY = []
for sid, (f, title, day, w, sup) in ADD.items():
    quote(sid, w)
    hour, pub, counts = "no hour is stated", next_day(day), "it counts from the next Xetra trading day"
    if f.startswith("adhoc"):
        hhmm = re.search(r"/ (\d\d:\d\d) CET/CEST Disclosure of an inside information", text(sid)).group(1)
        quote(sid, f"{hhmm} CET/CEST Disclosure of an inside information")
        if day not in CLOSES:
            hour = f"sent at {hhmm} on a Sunday"
        elif hhmm < "17:20":                           # r2: a release before the open or in trading hours is public by that day's close
            pub, hour, counts = day, f"sent at {hhmm}, before the close", "public by that day's Xetra close, so it counts from that day"
            SAME_DAY.append(sid)
        else:
            hour = f"sent at {hhmm}, " + ("as Xetra trading ends" if hhmm < "17:40" else "after the close")
    F["sources"][sid] = {"published": pub, "release_time": f"released {day} (its own date); {hour}; {counts}", "title": "Rheinmetall " + title,
                         "url": URLS[next(k for k in URLS if k.startswith(f + "."))], "supports": sup, "file": f + ".txt"}
    PUB[sid] = pub
assert SAME_DAY == ["RM88", "RM89", "RM93", "RM97", "RM98", "RM109", "RM125", "RM127"], SAME_DAY
assert list(ADD) == sorted(ADD, key=lambda s: int(s[2:])) and [PUB[s] for s in ADD] == sorted(PUB[s] for s in ADD)

# ══ reading: a label anywhere in a line of the layout (two tables can stand side by side, a menu before them) and the n figures after it; a dash is None ══
TOKEN = r"\(?-?\d[\d,]*(?:\.\d+)?\)?|-"
FIG = lambda t: None if t == "-" else -float(t.strip("()-").replace(",", "")) if t[0] in "(-" else float(t.replace(",", ""))


def after(sid, l, m, n):
    """The n figures that follow the match m in line l; None if something else stands before the n-th."""
    out, pos = [], m.end()
    for _ in range(n):
        t = re.match(rf"\s*({TOKEN})(?=\s|$)", l[pos:])
        if not t:
            return None
        out.append(FIG(t.group(1)))
        pos += t.end()
    quote(sid, l[m.start():pos].strip())
    return out


def rows(sid, label, n, first=0, last=None):
    out = []
    for i, l in enumerate(layout(sid).splitlines()[first:last], first):
        m = re.search(rf"(?<![A-Za-z0-9])(?:{label})", l)
        if m:
            v = after(sid, l, m, n)
            if v:
                out.append((i, v))
    return out


NOTE = r"(?: ?\d(?:, ?\d)*)?"                                        # footnote marks behind a label
MIO = NOTE + r"\s+€ million(?=\s)"
key = lambda sid, label, n, last=140, unit=MIO: rows(sid, label + unit, n, last=last)[0][1]


def eps_row(sid, n, k):
    """The k-th row of earnings per share from continuing operations in the key figures: basic, then diluted (one row alone while both are the same)."""
    hits = [v for _, v in rows(sid, r"operations" + NOTE + r"\s+(?:€|EUR)?(?=\s)", n, last=140)]      # the Annual Report 2023 leaves the diluted row's € out
    assert len(hits) > k and all(v[0] < 40 for v in hits), (sid, hits)
    return hits[k]


# ══ the five annual reports ══
YEAR = {"RM90": 2021, "RM100": 2022, "RM107": 2023, "RM114": 2024, "RM122": 2025}
T, SPECIAL, DILUTED, BASIC = {}, {}, {}, {}
for sid, y in YEAR.items():
    ys = [str(k) for k in range(y, y - 7, -1)]
    r = {k: dict(zip(ys, key(sid, lab, 7))) for k, lab in (("sales", "Sales"), ("op", "Operating result"), ("ebit", "EBIT"), ("ebt", "EBT"), ("net", "Earnings from continuing operations"))}
    r["op_margin"] = dict(zip(ys, rows(sid, r"Operating margin" + NOTE + r"\s+%(?=\s)", 7, last=140)[0][1])) if sid != "RM122" else None
    if sid == "RM122":                                 # the label stands one line above its figures
        i = next(i for i, l in enumerate(layout(sid).splitlines()) if re.search(r"Operating margin   ?2, 5", l))
        r["op_margin"] = dict(zip(ys, rows(sid, r"%(?=\s)", 7, first=i + 1, last=i + 2)[0][1]))
    basic, dil = eps_row(sid, 7, 0), eps_row(sid, 7, 0 if y < 2023 else 1)
    total = rows(sid, r"(?:Earnings|Diluted earnings) per share" + NOTE + r"\s+€(?=\s)", 7, last=140)[0][1]
    # each year from continuing operations where the report prints the line (from 2020), diluted; the years before as they were reported
    r["eps"] = {q: d if d is not None else t for q, d, t in zip(ys, dil, total)}
    assert [q for q, d in zip(ys, dil) if d is None] == [q for q in ys if q < "2020"] and all(d is None or d <= b for d, b in zip(dil, basic)), (sid, dil, basic)
    r["dps"] = dict(zip(ys, rows(sid, r"Dividend per share\s+€(?=\s)", 7, last=140)[0][1]))
    r["close"] = dict(zip(ys, rows(sid, r"Stock price \((?:12/31|Dec\. 31)\)\s+€(?=\s)", 7, last=140)[0][1]))
    r["ocf"], r["ofcf"] = key(sid, "Cash flow from operating activities", 7)[0], key(sid, "Operating free cash flow", 7)[0]
    r["cash"] = key(sid, "Cash and cash equivalents", 7)[0]
    r["shares"] = rows(sid, r"Weighted number of shares in millions" + (r" [-–] diluted" if y > 2022 else ""), 2)[0][1]
    r["shares_basic"] = rows(sid, r"Weighted number of shares in millions" + (r" [-–] basic" if y > 2022 else ""), 2)[0][1]
    T[sid] = r
    DILUTED[str(y)], BASIC[str(y)] = dil[0], basic[0]
allT = {**g["allT"], **T}
LINE = list(allT)
RESTATED = {}
for a, b in zip(LINE[LINE.index("RM81"):], LINE[LINE.index("RM81") + 1:]):
    for k in ("sales", "ebit", "ebt", "eps", "dps", "op", "op_margin"):
        for q in set(allT[a].get(k, {})) & set(allT[b][k]):
            if allT[a][k][q] != allT[b][k][q]:
                RESTATED[f"{b} {k} {q}"] = [allT[a][k][q], allT[b][k][q]]
assert {k.split()[0] + k.split()[-1] for k in RESTATED} == {"RM902020", "RM1072022", "RM1222024"}, RESTATED      # pistons out; a holding at equity; the civil business out

# ══ segment tables: one table a period to 2024 (five divisions, then four segments), both years side by side from 2025 ══
TWO = {"RM116", "RM117", "RM119", "RM122", "RM124", "RM128", "RM130"}


def table(sid, start, n):
    """External sales, EBIT, EBT and special items of the segment table that starts at line `start`: n figures a row."""
    r = {k: rows(sid, lab + r"(?=\s)", n, start, start + 48) for k, lab in (("sales", "External sales"), ("ebit", "EBIT"), ("ebt", "EBT"), ("special", "Special items"))}
    return {k: [x or 0.0 for x in v[0][1]] for k, v in r.items()}


def split(cols, others):
    """[first ... last business, others, group] -> (Defence, Automotive, group); Defence is every business but the civil ones."""
    biz = cols[:-2]
    assert abs(sum(cols[:-1]) - cols[-1]) <= 3.01, cols
    return sum(biz[:len(biz) - others]), (sum(biz[len(biz) - others:]) if others else None), cols[-1]


def segments(sid, group, heads):
    """Defence and Automotive (this period, the year before) from the segment table(s); the group column must be the key figures'."""
    ls = layout(sid).splitlines()
    n_biz, civil = SHAPE[sid]
    if sid in TWO:
        i = next(i for i, l in enumerate(ls) if re.search(rf"{heads[0]}\s*$", l) and rows(sid, r"External sales(?=\s)", 2 * (n_biz + 2), i, i + 14)) if heads else rows(sid, r"External sales(?=\s)", 2 * (n_biz + 2))[0][0] - 1
        t = table(sid, i, 2 * (n_biz + 2))
        per = [{k: v[j::2] for k, v in t.items()} for j in (0, 1)]
    else:
        per = [table(sid, next(i for i, l in enumerate(ls) if re.match(rf"\s*{h}\s*$", l)), n_biz + 2) for h in heads]
    out = {f"{s}_{k}_m": [] for s in ("df", "au") for k in ("sales", "ebit", "ebt")}
    for j, p in enumerate(per):
        for k in ("sales", "ebit", "ebt"):
            d, a, tot = split(p[k], civil)
            assert abs(tot - group[k + "_m"][j]) <= 0.01, (sid, k, j, tot, group[k + "_m"])
            out[f"df_{k}_m"].append(d)
            out[f"au_{k}_m"].append(a)
    if not civil:
        out.update({k: None for k in out if k.startswith("au")})
    out["special"] = [p["special"][-1] for p in per]
    out["segments"] = per
    return out


SHAPE = {**{s: (5, 2) for s in ("RM90", "RM92", "RM94", "RM95", "RM100", "RM101", "RM103", "RM105", "RM107")}, **{s: (4, 1) for s in ("RM108", "RM110", "RM112", "RM114", "RM116", "RM117", "RM119")},
         "RM122": (3, 0), "RM124": (5, 0), "RM128": (5, 0), "RM130": (5, 0)}
D_ = r"\s*[-–]\s*"
SEG = "Segment report "


def backlog(sid):
    """The order backlog of the defence businesses, one row in each one's own section (the civil ones have none); this year and last."""
    got = []
    for i, l in enumerate(layout(sid).splitlines()):
        m = re.search(r"Order [Bb]acklog(?: \((?:March 31|June 30|September 30|December 31|31/3|30/6|30/9)\))?(?:\s+€ million)?(?=\s{2,})(?:\s+-(?=\s)){0,3}", l)
        v = m and after(sid, l, m, 2)
        if v and v[0] and v[0] > 500 and i > 150:
            got.append([v[0], v[1] or 0.0])
    n = SHAPE[sid][0] - SHAPE[sid][1]
    group = [v for v in got if v[0] > 1.5 * max(w[0] for w in got[-n:])]
    biz = [v for v in got if v not in group]
    assert len(biz) == n, (sid, got)
    for v in group:                                    # the group's own row leaves out what the segments order from each other
        assert all(0 <= sum(w[j] for w in biz) / v[j] - 1 <= 0.16 for j in (0, 1)), (sid, biz, v)
    return [sum(w[j] for w in biz) for j in (0, 1)]


WORDS = {"RM92": ("Q1 2022", 2022, 1), "RM94": ("Q2 2022", 2022, 2), "RM95": ("Q3 2022", 2022, 3), "RM101": ("Q1 2023", 2023, 1), "RM103": ("Q2 2023", 2023, 2), "RM105": ("Q3 2023", 2023, 3),
         "RM108": ("Q1 2024", 2024, 1), "RM110": ("Q2 2024", 2024, 2), "RM112": ("Q3 2024", 2024, 3), "RM116": ("Q1 2025", 2025, 1), "RM117": ("Q2 2025", 2025, 2), "RM119": ("Q3 2025", 2025, 3),
         "RM124": ("Q1 2026", 2026, 1), "RM128": ("Q2 2026", 2026, 2), "RM130": ("Q3 2026", 2026, 3)}
P_, QCOL = dict(g["P_"]), {}
for sid, y in YEAR.items():
    t = T[sid]
    grp = {k + "_m": [t[k][str(y)], t[k][str(y - 1)]] for k in ("sales", "ebit", "ebt", "net")}
    heads = None if sid in TWO else [SEG + str(y), SEG + str(y - 1) + r"\d?"]
    P_[sid] = {**grp, "eps": [t["eps"][str(y)], t["eps"][str(y - 1)]], **segments(sid, grp, heads), "backlog_m": backlog(sid)}
for sid, (q, fy, n) in WORDS.items():
    m = 4 if n > 1 else 2
    head = {k + "_m": key(sid, lab, m) for k, lab in (("sales", "Sales"), ("ebit", "EBIT"), ("ebt", "EBT"), ("net", "Earnings from continuing operations"))}
    head["eps"] = eps_row(sid, m, 0 if fy < 2023 else 1)
    tot = {k: v[-2:] for k, v in head.items()}
    if n > 1:
        QCOL[sid] = {k: v[:2] for k, v in head.items()}
    span = {1: "Q1", 2: "H1", 3: "Q1" + D_ + "Q3"}[n]
    heads = [SEG + span] if sid in TWO else [SEG + span + f" {fy}", SEG + span + f" {fy - 1}" + r"(?:\d(?:, \d)?)?"]
    P_[sid] = {**tot, **segments(sid, tot, None if sid == "RM124" else heads), "backlog_m": backlog(sid)}

NEXT = {"RM90": ("Q1 2022 print (May 5, 2022)", "RM90", "May 5, 2022 Statement on the 1st quarter 2022"), "RM92": ("Q2 2022 print (August 5, 2022)", "RM92", "August 5, 2022 Report on the 1st half-year 2022"),
        "RM94": ("Q3 2022 print (November 10, 2022)", "RM94", "November 10, 2022 Statement on the third quarter of 2022"),
        "RM95": ("Q4 2022 print (March 16, 2023)", "RM95", "March 16, 2023 Publication of the 2022 annual report"), "RM100": ("Q1 2023 print (May 4, 2023)", "RM100", "May 4, 2023 Statement on the 1st quarter 2023"),
        "RM101": ("Q2 2023 print (August 10, 2023)", "RM101", "August 10, 2023 Report on the 1st half-year 2023"), "RM103": ("Q3 2023 print (November 9, 2023)", "RM103", "November 09, 2023 Statement on the 3rd quarter 2023"),
        "RM105": ("Q4 2023 print (March 14, 2024)", "RM105", "March 14, 2024 Publication of the 2023 annual report"), "RM107": ("Q1 2024 print (May 14, 2024)", "RM107", "May 14, 2024 Statement on the 1st quarter 2024"),
        "RM108": ("Q2 2024 print (August 8, 2024)", "RM108", "August 8, 2024 Report on H1 / 2024"), "RM110": ("Q3 2024 print (November 7, 2024)", "RM110", "November 7, 2024 Statement on the 3rd quarter 2024"),
        "RM112": ("Q4 2024 print (March 12, 2025)", "RM112", "March 12, 2025 Publication of the 2024 annual report"), "RM114": ("Q1 2025 print (May 8, 2025)", "RM114", "May 8, 2025 Statement on the 1st quarter 2025"),
        "RM116": ("Q2 2025 print (August 7, 2025)", "RM114", "August 7, 2025 Report on the 1st half-year 2025"), "RM117": ("Q3 2025 print (November 6, 2025)", "RM117", "November 6, 2025 Statement on the 3rd quarter 2025"),
        "RM119": ("Q4 2025 print (March 11, 2026)", "RM119", "March 11, 2026 Publication of the 2025 annual report"), "RM122": ("Q1 2026 print (May 7, 2026)", "RM119", "May 7, 2026 Quarterly Statement on Q1 / 2026"),
        "RM124": ("Q2 2026 print (August 6, 2026)", "RM119", "August 6, 2026 Report on H1 / 2026"), "RM128": ("Q3 2026 print (November 5, 2026)", "RM124", "5 November 2026"), "RM130": ("Q4 2026 print (March 11, 2027)", "RM130", "11 March 2027")}
LESS = {"RM90": "RM87", "RM94": "RM92", "RM95": "RM94", "RM100": "RM95", "RM103": "RM101", "RM105": "RM103", "RM107": "RM105", "RM110": "RM108", "RM112": "RM110", "RM114": "RM112",
        "RM117": "RM116", "RM119": "RM117", "RM122": "RM119", "RM128": "RM124", "RM130": "RM128"}
PER = {2: "six months", 3: "nine months", 4: "year"}
quote("RM90", "43,558,850 no-par value shares (shares with no nominal value).")
C21 = (255_201, "RM90", "As of December 31, 2021, the portfolio of treasury shares amounted to 255,201 shares", "at the end of 2021")
C22 = (177_184, "RM100", "As of December 31, 2022, the portfolio of treasury shares amounted to 177,184 shares", "at the end of 2022")

SECTOR_OF = {5: "the report has divisions in place of the two sectors: Defence is Vehicle Systems, Weapon and Ammunition and Electronic Solutions, Automotive is Sensors and Actuators and Materials and Trade",
             4: "Defence is Vehicle Systems, Weapon and Ammunition and Electronic Solutions, Automotive is Power Systems"}
NEW, IMPLIED = {}, []
for sid in NEXT:
    q, fy, n = WORDS.get(sid) or (f"Q4 {YEAR[sid]}", YEAR[sid], 4)
    less, (nxt, nf, nw) = LESS.get(sid), NEXT[sid]
    quote(nf, nw)
    c, l = P_[sid], P_[less] if less else None
    civil = SHAPE[sid][1]
    note, how = "", "as printed"
    if n in (2, 3):
        qc = QCOL[sid]
        off = {k: [c[k][i] - l[k][i] - qc[k][i] for i in (0, 1)] for k in ("sales_m", "ebit_m", "ebt_m", "net_m")}
        if any(abs(x) > 1.01 for v in off.values() for x in v):      # the report restates the months before: they are the ones its own quarter column implies
            IMPLIED.append((sid, off))
            l = {**l, **{k: [c[k][i] - qc[k][i] for i in (0, 1)] for k in off}}
            note = "; the months before are those the report's own quarter column implies"
    if sid == "RM122":
        # the annual report leaves the civil business out (discontinued since December 17, 2025), the nine-month statement holds it: the nine months are taken
        # without the Power Systems segment, as that statement prints it. The same step on the year 2024 gives the annual report's own restated figures
        for k in ("sales_m", "ebit_m", "ebt_m"):
            whole = P_["RM114"][k][0] - P_["RM114"]["au_" + k][0]
            assert abs(whole - c[k][1]) <= 14.01, (k, whole, c[k])
        l = {**l, **{k: [l[k][i] - l["au_" + k][i] for i in (0, 1)] for k in ("sales_m", "ebit_m", "ebt_m")}}
        note = "; the nine months are taken without the Power Systems segment, as the statement on 3Q/2025 prints it, since the annual report leaves the civil business out"
    note += f"; {SECTOR_OF[SHAPE[sid][0]]}" if civil else ("; Defence is all the segments; the civil business is held for sale and the report gives no Automotive figure")
    gone = () if civil else ("au_sales_m", "au_ebit_m")
    sub = lambda k, i: c[k][i] - (l[k][i] if l else 0.0)
    raw = {k: None if k in gone else [sub(k, i) for i in (0, 1)] for k in FLOW}
    raw["backlog_m"] = c["backlog_m"]
    raw["period"] = {k: None if k in gone else c[k] for k in FLOW}
    raw["less"] = {k: None if k in gone else l[k] for k in FLOW} if l else None
    eps = [round(c["eps"][i] - (P_[less]["eps"][i] if l else 0.0), 2) for i in (0, 1)]
    if n in (2, 3):
        eps = QCOL[sid]["eps"]
    elif n == 4:
        how = "the year less nine months" + (" that still hold the civil business" if sid == "RM122" else "")
    printed = rows(sid, r"Weighted number of shares in millions [-–] diluted" + NOTE + r"(?=\s{2})", 2) if n < 4 else None
    if n == 4:
        shares, basis = T[sid]["shares"][0], "weighted average of the year" + (", diluted" if fy > 2022 else "")
    elif printed:
        shares, basis = printed[0][1][0], "weighted average, diluted"
    else:
        tr, src_, words, when = C21 if fy == 2022 else C22
        quote(src_, words)
        shares, basis = (43_558_850 - tr) / 1e6, f"shares outstanding {when} (43,558,850 less {tr:,} treasury shares)"
    assert 43 < shares < 47, (sid, shares)
    m = [raw["ebit_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    t = [raw["ebt_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    gr = pct(*raw["sales_m"])
    p = {"quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "less_source": less, "release": f"released {ADD[sid][2]}",
         "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw,
         "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": gr, "df_pct": pct(*raw["df_ebit_m"]), "au_pct": pct(*raw["au_ebit_m"]) if civil else None,
         "bl_pct": pct(*raw["backlog_m"]), "ebit_margin": round(m[0], 2), "ebit_margin_bp": round((m[0] - m[1]) * 100, 1), "pretax_margin": round(t[0], 2),
         "pretax_margin_bp": round((t[0] - t[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_how": how, "shares_m": round(shares, 3), "shares_basis": basis,
         "lc_pct": gr, "lc_note": f"sales {gr:+.1f}% as reported",
         "factors_note": (f"Defence sales {pct(*raw['df_sales_m']):+.1f}%" + (f", Automotive {pct(*raw['au_sales_m']):+.1f}%" if civil else "")
                          + (f"; the quarter is the {PER[n]} less the {'nine' if n == 4 else 'six' if n == 3 else 'three'} months before" if less else "") + note),
         "next_print": nxt}
    if not civil:
        p["no_automotive"] = "held for sale since December 17, 2025: the reports give continuing operations only"
    NEW[sid] = p
F["prints"] += list(NEW.values())

# ══ special items of 2020 (restated) to 2025: small in every year. The company's EPS before purchase price effects leaves out a recurring amortization ══
SH = {**g["SH"], **{str(y): T[sid]["shares"][0] for sid, y in YEAR.items()}}
SPECIAL = {"2020": ("RM90", P_["RM90"]["special"][1]), **{str(y): (sid, P_[sid]["special"][0]) for sid, y in YEAR.items()}}
F["one_off_tests_2020_2025"] = {}
for y, (sid, items) in SPECIAL.items():
    e = T[sid]["eps"][y]
    without = round(e - items * 0.7 / (SH[y] if y != "2020" else T["RM90"]["shares"][1]), 2)      # the special items after 30% tax: a test only, never an input
    F["one_off_tests_2020_2025"][y] = {"special_items_m": items, "net_income_continuing_m": T[sid]["net"][y], "eps": e, "eps_basic": BASIC.get(y, e), "eps_without_items_30pct_tax": without,
                                       "source": sid, "kept": "as reported, continuing operations"}
    assert abs(items) < 0.2 * T[sid]["net"][y] and 0.85 < e / without < 1.1, (y, items, without)
PPA = {"2022": ("RM107", 1), "2023": ("RM107", 0), "2024": ("RM114", 0)}
PRE = {}
for y, (sid, k) in PPA.items():
    v = eps_row(sid, 7, 2)
    PRE[y] = v[k]
    F["one_off_tests_2020_2025"][y]["company_eps_pre_ppa_basic"] = v[k]
adj = eps_row("RM122", 7, 2)
F["one_off_tests_2020_2025"]["2025"]["company_adjusted_eps_basic"] = adj[0]
Q("RM122", "Adjusted for PPA effects and special items.")

# ══ the annual vintages ══
CYC = {s: len(re.findall(r"cyclic(?!\s+aromatic)", re.sub(r"polycyclic", "", layout(s)), re.I)) for s in YEAR}
assert CYC == {"RM90": 0, "RM100": 0, "RM107": 0, "RM114": 0, "RM122": 1}, CYC
FLUCT = "national defence budgets fluctuate to varying degrees, depending on the security situation and political circumstances."
DEF = {**{s: FLUCT for s in ("RM90", "RM100", "RM107")},
       "RM114": "These segments benefited from rising demand as a result of the turning point in security policy ushered in by the Ukraine war.",
       "RM122": "Germany's efforts to strengthen national security are likely to lead to a further increase in defence spending, from which Rheinmetall should benefit substantially."}
AUT = {s: "largely determined by the production trends of international customers in the automotive industry" for s in YEAR}
WHY = {}
for s, y in YEAR.items():
    Q(s, DEF[s]), Q(s, AUT[s])
    WHY[s] = f"Of defence: '{DEF[s]}' Of the civil business: '{AUT[s]}' (Annual Report {y})" + g0["DUR"]
Q("RM122", "The ongoing general, structural and cyclical market weakness in the automotive industry")
WHY["RM122"] = WHY["RM122"].replace(g0["DUR"], "; DURABLE: the report says cyclical of the market weakness in the automotive industry, whose business is for sale, not of the defence business (CYCLICAL needs the company's own "
                                    "word for it), so the kind is the label only")
OUT_ = "read as out of scope: its registered scope names no defence or automotive supply business, and the Annual Report {} nowhere contains the word {}"
SEEN = {**g["SEEN"], "GLP1": (r"\bGLP-?1|\bobesity\b|semaglutide", "GLP-1 or obesity")}
FOUND = {("RM90", "CLOUD"): "cloud technology, software-defined networks) entails additional risks.", ("RM100", "CLOUD"): "cloud technology, software-defined networks) entails additional risks.",
         ("RM107", "CLOUD"): "cloud technology, software-defined networks) presents opportunities that entail further risks.",
         ("RM114", "CLOUD"): "cloud technology, software-defined networks) presents opportunities that entail further risks.",
         ("RM122", "CLOUD"): "cloud technologies, software-defined networks) opens up both opportunities and risks.",
         ("RM100", "ECOMMERCE"): "increasing e-commerce trade may lead to an increase in commercial vehicle production in the coming years.",
         ("RM107", "ECOMMERCE"): "increasing e-commerce trade may lead to an increase in commercial vehicle production in the coming years."}
ABOUT = {"CLOUD": "names cloud technology only for its own IT and projects", "ECOMMERCE": "names e-commerce only as a help to truck demand"}
AI = {"RM90": "technology leaps in the areas of automation, robotics, artificial intelligence, miniaturization, cyber security and digitalization at our customers in the security services area.",
      "RM100": "technology leaps in the areas of automation, robotics, artificial intelligence, networking, miniaturization, cybersecurity and digitalization at our customers in the security services area.",
      "RM107": "technology leaps in the areas of automation, robotics, artificial intelligence, networking, miniaturization, cybersecurity and digitalization at our customers in the security services area.",
      "RM114": "technology leaps in the areas of automation, robotics, AI, networking, miniaturization, cybersecurity and digitalization at our customers in the security services area.",
      "RM122": "technology leaps in the divisions of automation, robotics, AI, networking, miniaturisation, cybersecurity and digitalisation at the customers in the security services area."}
DECL = "lead to a significant structural decline in the number of conventional combustion engines"
ENERGY = {"RM90": "structural decline in the number of conventional combustion engines", **{s: DECL for s in ("RM100", "RM107", "RM114", "RM122")}}
EN = "read as out of scope: its registered scope is oil, gas and coal reserves and refining, and the Annual Report {} names no such business of Rheinmetall's; it speaks of developments that will bring a '{}'"
SHIFT = "As part of the energy transition, the shift in the vehicle drive mix toward electromobility has also advanced."
EV = {"RM90": ("The consequence of the corollary decline in vehicles with a combustion engine drive system is the declining market for classical products in the drive area for combustion engines, such as pistons, engine blocks, coolant pumps and also for components such as exhaust gas cleaning and aftertreatment.",
               "Sales performance in the civilian divisions is strongly influenced by production trends in the automotive markets in Europe, North America and Asia, in particular in the world’s biggest automotive market of China."),
      "RM100": ("The transformation of the automotive industry also poses a risk. " + SHIFT, "Rheinmetall has strategically prepared for these developments – developments that will lead to a significant structural decline in the number of conventional combustion engines."),
      "RM107": ("The transformation of the automotive industry also poses a risk. " + SHIFT, "Rheinmetall has strategically prepared for these developments – developments that will lead to a significant structural decline in the number of conventional combustion engines."),
      "RM114": ("The transformation of the automotive industry poses a further risk. " + SHIFT, "This separation is part of Rheinmetall's strategic realignment launched in 2021, which aims to reduce Rheinmetall's dependence on combustion engine-related products."),
      "RM122": ("The transformation of the automotive industry poses a further risk. " + SHIFT,
                "Despite the planned sale, a decline in demand or loss of these customers could have an adverse effect on the business activities and results of the Rheinmetall Group.")}
NO_BUY = "no treasury shares were acquired in the reporting year."
HELD = {"RM90": "255,201", "RM100": "177,184", "RM107": "141,356", "RM114": "121,504", "RM122": "121,504"}
DIV = {"RM90": 3.30, "RM100": 4.30, "RM107": 5.70, "RM114": 8.10, "RM122": 11.50}
FY_OF = {**g["FY_OF"], **YEAR}
for sid, y in YEAR.items():
    t, y1, y0, c = T[sid], str(y), str(y - 1), P_[sid]
    ys = [str(k) for k in range(y - 9, y + 1)]
    upto = LINE[:LINE.index(sid) + 1]
    pick = lambda k: {q: next(allT[s][k][q] for s in reversed(upto) if q in allT[s][k]) for q in ys}      # from the latest annual report that prints the year
    tax = next(-v[0] for _, v in rows(sid, r"Income taxes(?:\s+\(\d\d\))?(?=\s)", 2, 2000) if v[0] and abs(t["ebt"][y1] + v[0] - t["net"][y1]) <= 1.01)
    quote(sid, NO_BUY), quote(sid, HELD[sid])
    quote(sid, f"will propose that the net earnings be used to pay a dividend of €{DIV[sid]:.2f} per share")
    assert t["dps"][y1] == DIV[sid]
    n = f"Annual Report {y}"
    exc = {k: x for k, x in {**g["LOSS"], **g["g"]["DIST"]}.items() if int(k) > y - 10}
    eps = {k: x for k, x in pick("eps").items() if k not in exc}
    assert all(x > 0 for x in eps.values()) and len(eps) == {2021: 8, 2022: 8, 2023: 9, 2024: 10, 2025: 10}[y], eps
    srcs = [s for s in upto if FY_OF[s] >= y - 9]
    norm = ("reported IFRS earnings per share of the ordinary share, " + ("diluted, " if y > 2022 else "undiluted equals diluted, ") + "each year from the latest annual report that prints it: from continuing operations from 2020 on "
            "(without the pistons business), continuing and discontinued operations before; the ten fiscal years to the latest one")
    for k in ("2013", "2014"):
        if k in exc:
            norm += f"; {k} is excluded with its own days: " + exc[k]["note"]
    if "2012" in eps:
        norm += "; 2012 is €4.55 as the Annual Report 2013 restates it for the revised pension standard, €5.00 before"
    norm += "; 2020 is €5.93 as the Annual Report 2021 restates it, €-0.62 with the discontinued pistons business"
    if y >= 2023:
        norm += "; 2022 is €10.80 as the Annual Report 2023 restates it, €10.64 before"
        assert eps["2022"] == 10.80
    if y >= 2025:
        norm += "; 2024 is €16.60 as the Annual Report 2025 restates it without the civil business, €17.83 with it, and 2023 and before hold that business"
        assert eps["2024"] == 16.60
    d, ds, a_, as_ = c["df_ebit_m"], c["df_sales_m"], c["au_ebit_m"], c["au_sales_m"]
    if as_:
        groups = sorted([["Automotive", as_[0] / 1000, pct(*as_)], ["Defence", ds[0] / 1000, pct(*ds)]], key=lambda x: -x[1])
    else:
        s1, s0 = (c["segments"][j]["sales"][:3] for j in (0, 1))
        groups = [[k, u / 1000, pct(u, w)] for k, u, w in zip(("Vehicle Systems", "Weapon and Ammunition", "Electronic Solutions"), s1, s0)]
    v = {"published": PUB[sid], "sources": srcs, "company": "Rheinmetall Aktiengesellschaft", "exchange": "Xetra", "listed_symbol": "RHM", "fy_label": f"FY{yy(y)}",
         "business_line": "defence technology and automotive components" if as_ else "defence technology; the automotive business is for sale",
         "eps_normalized": eps, "excluded_years": exc, "history_start": ys[0], "excluded_before_start": {},
         "revenue_eur_b": {k: round(x / 1000, 3) for k, x in pick("sales").items()}, "revenue_label": "sales", "shares_m": {k: SH[k] for k in ys},
         "prev_fy_pretax_margin": round(t["ebt"][y1] / t["sales"][y1] * 100, 2), "prev_fy_pretax_margin_note": f"FY{yy(y)} EBT €{t['ebt'][y1]:,.0f}M / sales €{t['sales'][y1]:,.0f}M ({n})",
         "prev_fy_ebit_margin": round(t["ebit"][y1] / t["sales"][y1] * 100, 2), "prev_fy_sales_growth": pct(t["sales"][y1], t["sales"][y0]),
         "prev_fy_df_pct": pct(*d), "prev_fy_au_pct": pct(*a_) if a_ else None, "prev_fy_bl_pct": pct(*c["backlog_m"]),
         "tax_rate": round(tax / t["ebt"][y1], 4), "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / EBT €{t['ebt'][y1]:,.0f}M ({n})",
         "fcf_label": f"FY{yy(y)}", "fcf_m": t["ofcf"], "fcf_note": f"operating free cash flow as the report states it (cash flow from operating activities €{t['ocf']:,.0f}M less investments)",
         "cash_m": t["cash"], "dividend_annual": DIV[sid], "dividend_note": f"the FY{y} dividend proposed to the annual general meeting ({n})",
         "cash_return_text": f"Rheinmetall bought none of its own shares in {y} and held {HELD[sid]} at the end of the year",
         "groups": groups, "groups_basis": f"FY{yy(y)} sales by {'sector' if as_ else 'segment'} ({n})", "why": WHY[sid], "pe_window_start": "2003-01-01", "normalization": norm,
         "shares_note": "weighted average, millions" + ("; diluted from 2023, when convertible bonds were issued" if y > 2022 else "")}
    reads = {}
    for k, (rx, w) in SEEN.items():
        if (sid, k) in FOUND:
            reads[k] = f"read as out of scope: its registered scope names no defence or automotive supply business, and the Annual Report {y} {ABOUT[k]} ('{Q(sid, FOUND[sid, k])}')"
        else:
            assert not re.search(rx, layout(sid), re.I), (sid, k)
            reads[k] = OUT_.format(y, w)
    assert not re.search(r"generative|ChatGPT|large language model", re.sub(r"(?i)regenerative", "", layout(sid)), re.I), sid
    reads["GENAI"] = (f"read as out of scope: its registered scope is software, IT services, information and education, and the Annual Report {y} names artificial intelligence only as a chance for its own products, "
                      f"'{Q(sid, AI[sid])}'")
    reads["ENERGY_TRANSITION"] = EN.format(y, Q(sid, ENERGY[sid]))
    risk, view = EV[sid]
    Q(sid, risk), Q(sid, view)
    reads["EV"] = f"names auto parts suppliers, so it is in scope: the {n} says '{risk}'"
    v["ev_watch"] = {"doc": n, "quote": risk, "view": view}
    v["theme_reads"] = reads
    v["operating_margin"] = {"by_year": {k: t["op_margin"][k] for k in ys if k in t["op_margin"]}, "note": f"operating margin, before special items ({n})"}
    if not as_:
        v["civil_out"] = True
    F["history_vintages"].append(v)

# ══ outlooks: growth in percent or sales in euros, and the group's operating margin ══
base = {2022: T["RM90"]["sales"]["2021"], 2023: T["RM100"]["sales"]["2022"], 2024: T["RM107"]["sales"]["2023"], 2025: T["RM114"]["sales"]["2024"], 2026: T["RM122"]["sales"]["2025"]}


def G(fy, sid, doc, words, sales, lo, hi, word, eur=False, margin=None, pro_forma=None, withdrawn=None, withdrawn_quote=None):
    k = {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "words": Q(sid, words)}
    if withdrawn:
        k["withdrawn"], k["withdrawn_quote"] = withdrawn, Q(sid, withdrawn_quote)
    b = base[fy]
    if pro_forma:
        if pro_forma[0]:
            b = pro_forma[0]
            k["sales_base_b"] = b / 1000
        k["base_note"] = pro_forma[2]
    Q(sid, sales)
    for x in {lo, hi}:
        assert re.search(rf"(?<![\d.]){x:g}(?:\.0)?(?![\d.]*\d)", sales), (sid, x, sales)
    if eur:
        lo_b, hi_b = float(lo), float(hi)
        k.update(sales_b=round((lo_b + hi_b) / 2, 4), sales_quote=sales, sales_word=word)
    else:
        lo_b, hi_b = (round(b * (1 + x / 100) / 1000, 3) for x in (lo, hi))
        k.update(sales_b=round((lo_b + hi_b) / 2, 4), sales_quote=sales, sales_word=word, sales_growth_stated=[float(lo), float(hi)])
    k["sales_growth"] = pct(k["sales_b"] * 1000, b)
    if hi_b > lo_b:
        k["sales_range_b"], k["sales_growth_range"] = [lo_b, hi_b], [pct(lo_b * 1000, b), pct(hi_b * 1000, b)]
    assert eur or (k.get("sales_growth_range") or [k["sales_growth"]] * 2) == [float(lo), float(hi)], k
    if margin:
        lo_m, hi_m, q_ = margin
        Q(sid, q_)
        for x in {lo_m, hi_m}:
            assert re.search(rf"(?<![\d.]){x:g}(?:\.0)?(?![\d.]*\d)", q_), (sid, x, q_)
        k["op_margin"], k["op_margin_quote"] = (lo_m + hi_m) / 2, q_
        if hi_m > lo_m:
            k["op_margin_range"] = [float(lo_m), float(hi_m)]
        if pro_forma:
            k["op_margin_base"] = pro_forma[1]
    return k


Q("RM100", "(margin fiscal year 2022: 11.8%)")
PF23 = (None, 11.9, "the 2022 sales of €6,410 million and margin of 11.9% that the statement on 3Q/2023 gives as pro forma on the group's new structure and definition of the operating result (11.8% before)")
assert rows("RM105", r"Group\s+%(?=\s)", 2)[0][1] == [11.8, 11.9]
PF25 = (7712.0, 18.0, "the pro forma sales of €7,712 million and pro forma operating margin of 18.0% for 2024 that the ad hoc release of December 17, 2025 states, without the civil business")
Q("RM120", "(pro forma sales in 2024: €7,712 million)"), Q("RM120", "(pro forma operating margin 2024: 18.0%)")
E15 = "expect organic sales growth of around 15% in the current fiscal year"
M12, M155 = (12, 12, "operating result margin around 12%"), (15.5, 15.5, "operating result margin around 15.5%")
T2530 = ("sales growth 25% - 30%", 25, 30, "between")
F["guides"] += [
    G(2022, "RM90", "Annual Report 2021", "This growth forecast does not include the currently unquantifiable short-term effects from the intended increase in German defence spending or other business-relevant consequences from the Ukraine conflict.",
      "The Rheinmetall Group’s annual sales are expected to increase organically by between 8% and 10% against the previous year’s level in fiscal 2022 (previous year’s sales: €5,658 million).", 8, 10, "between",
      margin=(10, 11, "a Group operating margin of between 10% and 11% (previous year’s margin: 10.5%)")),
    G(2022, "RM91", "press release of 2022-03-17", "the growth forecast (8% to 10%) stated in the 2021 annual report could be adjusted to the current situation for the first time.",
      "The Rheinmetall Group’s annual sales are expected to increase organically by between 15% and 20% against the previous year’s level in fiscal 2022 (previous year’s sales: €5,658 million).", 15, 20, "between",
      withdrawn=["op_margin"], withdrawn_quote="Group’s operating margin currently expected to be over 11%"),
    G(2022, "RM92", "statement on Q1/2022", "Rheinmetall is expecting to see an improvement in the Group operating result and a Group operating margin of more than 11% in fiscal 2022",
      "The Rheinmetall Group’s annual sales are expected to increase organically by between 15% and 20% against the previous year’s level in fiscal 2022 (previous year’s sales: €5,658 million).", 15, 20, "between"),
    G(2022, "RM93", "ad hoc release of 2022-07-27", "Rheinmetall expects an improvement in operating result and an operating margin of over 11% in 2022.",
      "The company now expects organic sales growth in the current fiscal year of around 15% to be at the lower end of the previous guidance range", 15, 15, "around"),
    G(2022, "RM94", "report on H1/2022", "Rheinmetall expects an improvement in operating result and an operating margin of over 11% in 2022.",
      "The company now expects organic sales growth in the current fiscal year of around 15% to be at the lower end of the previous guidance range", 15, 15, "around"),
    G(2022, "RM95", "statement on 3Q/2022", "anticipates an improvement in the operating result and an operating margin of over 11%.", E15, 15, 15, "around"),
    G(2022, "RM97", "ad hoc release of 2023-01-06", "Rheinmetall therefore increases the previous operating margin guidance of >11 percent to at least 11.5 percent.",
      "Measured against the previous year’s sales of €5.658 billion (adjusted for discontinued activities in accordance with IFRS 5) this represents an increase of around 13 percent.", 13, 13, "around"),
    G(2023, "RM100", "Annual Report 2022", "the acquisition of the munitions manufacturer Expal Systems, as the transaction has not yet closed.",
      "The Rheinmetall Group’s annual sales are expected to rise to between €7.4 billion and €7.6 billion in fiscal 2023 (sales in fiscal 2022: €6.4 billion).", 7.4, 7.6, "between", eur=True,
      margin=(12, 12, "the Group operating margin of around 12% for fiscal 2023 (margin fiscal year 2022: 11.8%)")),
    G(2023, "RM101", "statement on Q1/2023", "The forecast made in the 2022 Annual Report remains unchanged at Group and segment level.", "Sales growth to €7.4 bn to €7.6 bn", 7.4, 7.6, "between", eur=True,
      margin=(12, 12, "Operating result margin around 12%")),
    G(2023, "RM103", "report on H1/2023", "a sales contribution of €150 million to €190 million and an operating result margin of around 25% are expected in the period from August to December 2023.",
      "achieving sales growth to between €7.4 billion and €7.6 billion in fiscal 2023.", 7.4, 7.6, "between", eur=True, margin=(12, 12, "an operating result margin of around 12%.")),
    G(2023, "RM104", "ad hoc release of 2023-10-25", "The separately communicated sales forecast for Rheinmetall Expal Munitions S.A.U. will be slightly above 150 to 190 Mio EUR.",
      "consolidated sales in a range of EUR 7.4 to 7.6 bn (excluding acquisitions)", 7.4, 7.6, "between", eur=True, margin=(12, 12, "an operating profit margin of around 12%")),
    G(2023, "RM105", "statement on 3Q/2023", "the separately communicated sales forecast for Rheinmetall Expal Munitions S.A.U. will be slightly above the previous expectations of €150 million to €190 million.",
      "consolidated sales of between €7.4 billion and €7.6 billion", 7.4, 7.6, "between", eur=True, margin=(12, 12, "an operating margin of around 12%"), pro_forma=PF23),
    G(2024, "RM107", "Annual Report 2023", "we anticipate considerable sales growth of between 55% and 65% in the Weapon and Ammunition segment in fiscal 2024",
      "The Rheinmetall Group’s annual sales are expected to rise to a level of around €10 billion in fiscal 2024 (sales in fiscal 2023: €7.2 billion).", 10, 10, "around", eur=True, margin=(14, 15, "operating result margin 14% to 15%")),
    G(2024, "RM108", "statement on Q1/2024", "Rheinmetall is confirming its current annual forecast for the year after the first three months of fiscal 2024.", "sales growth to around €10 bn", 10, 10, "around", eur=True,
      margin=(14, 15, "operating result margin 14% to 15%")),
    G(2024, "RM109", "ad hoc release of 2024-07-24", "a significant year-over-year increase in sales of around 49% to €2,234 million and in operating earnings of around 111% to €271 million is expected for the second quarter.",
      "at least consolidated sales of around €10 billion", 10, 10, "around", eur=True, margin=(14, 15, "an operating earnings margin of between 14-15% (including acquisitions)")),
    G(2024, "RM110", "report on H1/2024", "Rheinmetall is confirming at least the sales and earnings forecast for 2024", "consolidated sales of around €10 billion", 10, 10, "around", eur=True,
      margin=(14, 15, "an operating result margin of between 14-15% (including acquisitions in each case)")),
    G(2024, "RM112", "statement on 3Q/2024", "earnings are now expected to reach the upper end of the existing guidance (in each case including acquisitions).", "consolidated sales of around €10 billion", 10, 10, "around",
      eur=True, margin=(15, 15, "an operating margin of around 15%")),
    G(2025, "RM114", "Annual Report 2024", "Rheinmetall anticipates an improvement in the Group’s operating result", "we expect sales to increase by 25% to 30% in fiscal 2025 (fiscal 2024: €9.8 billion).", 25, 30, "between", margin=M155),
    G(2025, "RM115", "ad hoc release of 2025-04-28", "Rheinmetall will therefore adjust its forecasts as necessary in line with the increasing clarity of its military customers' requirements in the further course of the year.",
      "an increase in Group revenue of 25% to 30%", 25, 30, "between", margin=(15.5, 15.5, "an operating margin of around 15.5%")),
    G(2025, "RM116", "statement on Q1/2025", "Rheinmetall confirms at least the current annual forecast for fiscal 2025.", *T2530, margin=M155),
    G(2025, "RM117", "report on H1/2025", "Rheinmetall confirms at least the current annual forecast for fiscal year 2025.", *T2530, margin=M155),
    G(2025, "RM119", "statement on 3Q/2025", "Rheinmetall confirms at least the current annual forecast for the 2025 fiscal year.", *T2530, margin=M155),
    G(2025, "RM120", "ad hoc release of 2025-12-17", "the key performance indicators for the Rheinmetall Group will be reported exclusively for continuing operations from the fourth quarter of 2025 onwards.",
      "Rheinmetall expects sales growth of between 30% and 35% for the 2025 financial year (pro forma sales in 2024: €7,712 million)", 30, 35, "between",
      margin=(18.5, 19, "an operating margin of between 18.5% and 19.0% (pro forma operating margin 2024: 18.0%)"), pro_forma=PF25),
    G(2026, "RM122", "Annual Report 2025", "Rheinmetall expects sales in a range of €1.3 billion to €1.5 billion in fiscal year 2026 (segment Naval Systems previous year: n.a.).",
      "an increase in Group sales to a range between €14.0 billion to €14.5 billion (previous year €9,935 million) is expected for the 2026 fiscal year.", 14, 14.5, "between", eur=True,
      margin=(19, 19, "The operating result margin is expected at around 19% (previous year: 18.5%).")),
    G(2026, "RM123", "ad hoc release of 2026-05-04", "The market expectation of EUR 2.3 billion was not met.", "its full-year 2026 guidance for revenue growth of 40–45%", 40, 45, "between", margin=(19, 19, "an operating margin of around 19%")),
    G(2026, "RM124", "statement on Q1/2026", "organic sales growth 28% to 31%", "€14.0 billion to €14.5 billion", 14, 14.5, "between", eur=True, margin=(19, 19, "around 19%")),
    G(2026, "RM128", "report on H1/2026", "Sales forecasts for Naval Systems, and consequently for the Group as a whole, are being reduced by €300 million for the current fiscal year 2026.", "€13.7 billion to €14.2 billion", 13.7, 14.2,
      "between", eur=True, margin=(19, 19, "around 19%")),
    G(2026, "RM129", "ad hoc release of 2026-11-04", "Given the likely delay in the award of the Arminius contract, Rheinmetall no longer expects to book the order this year.",
      "Rheinmetall now expects full-year sales of around €13.2 billion, compared with its previous guidance of €13.7 billion to €14.2 billion.", 13.2, 13.2, "around", eur=True,
      margin=(18.5, 18.5, "The Group now expects an operating margin of approx. 18.5%, slightly below its previous guidance of around 19%")),
    G(2026, "RM130", "statement on 3Q/2026", "As advance payments in connection with the Arminius project are no longer expected in the current financial year, a lower cash conversion rate of just over 0% is anticipated.",
      "The Rheinmetall Group now expects sales of around €13.2 billion", 13.2, 13.2, "around", eur=True, margin=(18.5, 18.5, "The operating result margin is falling slightly from around 19% to around 18.5%")),
]

# ══ company news between the reports: text only, from each release until the next annual report ══
for s, q_ in (("RM88", "Rheinmetall AG achieved an operating result of €595 million"), ("RM88", "€253 million to €5.658 billion"), ("RM89", "the distribution of a dividend for fiscal 2021 of EUR 3.30 per share"),
              ("RM96", "is based on an enterprise value of €1.2 billion."), ("RM98", "up to approximately 3.14 million new and/or existing no-par value ordinary bearer shares"),
              ("RM99", "The initial conversion price amounts to EUR 309.90 (Series A) and EUR 309.90 (Series B)"), ("RM102", "Purchase price about €1.2 billion"),
              ("RM102", "Rheinmetall AG has completed its takeover of all shares in Expal Systems S.A.U. of Madrid."), ("RM104", "operating profit for the reporting period is expected to reach 191 million euros"),
              ("RM106", "Rheinmetall sells its small-bore pistons business to Comitans Capital AG of Munich"), ("RM111", "is based on an enterprise value of USD 950 million."),
              ("RM113", "Rheinmetall AG has now completed the takeover of the U.S. company Loc Performance Products, LLC."), ("RM118", "generated sales of around €1 billion in the 2024 financial year"),
              ("RM118", "Both parties have agreed not to disclose the purchase price."), ("RM120", "a non-cash impairment loss in the amount of EUR 350 million is to be recognised for the discontinued operations."),
              ("RM120", "is seeking to sell its civil business activities."), ("RM121", "Rheinmetall has completed the company take-over of NVL"), ("RM123", "revenue of EUR 1.938 billion was achieved for the first quarter of 2026"),
              ("RM125", "The provisional purchase price for 100% of the shares is 350 MioEUR"), ("RM125", "an additional non-cash impairment loss of around 200 MioEUR is to be recognized for the discontinued operation."),
              ("RM126", "the 2026 revenue impact could reach a level of up to €300 million."), ("RM127", "revenue in the second quarter rose to around 3.289 bnEUR"), ("RM127", "at 562 mEUR")):
    quote(s, q_)
for s in ("RM88", "RM97"):
    assert not re.search(r"earnings per share|\bEPS\b", text(s), re.I), s
F["strategy_events"] += [{"published": PUB[s], "source": s, "text": t} for s, t in (
    ("RM88", "gave preliminary figures for 2021 on February 11, 2022: sales of €5,658 million and an operating result of €595 million, without earnings per share"),
    ("RM89", "said on February 25, 2022 that it plans a dividend of €3.30 for 2021, subject to the supervisory board's approval"),
    ("RM96", "said on November 13, 2022 that it buys the Spanish ammunition maker Expal Systems at an enterprise value of €1.2 billion, to close in summer 2023"),
    ("RM102", "said on August 1, 2023 that it has completed the purchase of Expal Systems for about €1.2 billion"),
    ("RM106", "said on December 20, 2023 that it sells the small-bore pistons business, the last of its pistons, to Comitans Capital"),
    ("RM111", "said on August 13, 2024 that it buys the U.S. vehicle specialist Loc Performance at an enterprise value of $950 million"),
    ("RM113", "said on December 2, 2024 that it has completed the purchase of Loc Performance"),
    ("RM118", "said on September 14, 2025 that it has agreed the key terms of buying the shipyard group Naval Vessels Lürssen, with sales of about €1 billion in 2024; the price is not disclosed"),
    ("RM120", "said on December 17, 2025 that it seeks to sell the civil division Power Systems, now a discontinued operation, and books an impairment of €350 million on it"),
    ("RM121", "said on March 2, 2026 that it has completed the purchase of Naval Vessels Lürssen"),
    ("RM125", "said on June 3, 2026 that it sells the civil business to AEQUITA for a provisional €350 million, to close in the fourth quarter, with a further impairment of about €200 million on the discontinued operation"),
    ("RM126", "said on July 2, 2026 that the cancelled F126 frigate programme could cost up to €300 million of sales in 2026, and that it will say more with the half-year report"),
    ("RM127", "gave preliminary figures for the second quarter on July 29, 2026: sales of about €3.289 billion and an operating profit of €562 million"))]
for s, by in (("RM126", "RM128"), ("RM127", "RM128")):                # said to be, or by its nature, replaced by the half-year report
    next(x for x in F["strategy_events"] if x["source"] == s)["until"] = PUB[by]
F["capital_events"] += [{"published": PUB[s], "source": s, "text": t} for s, t in (
    ("RM98", "launched convertible bonds of €1 billion on January 31, 2023, convertible into up to about 3.14 million shares"),
    ("RM99", "placed convertible bonds of €1 billion on January 31, 2023, due 2028 and 2030, with a conversion price of €309.90"))]
for k in ("strategy_events", "capital_events", "guides", "prints"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k

# ══ prices: each report's last closes, and the highs and lows it names, are Yahoo's ══
PX_RAW = {str(y): (lambda c: [max(c), min(c), c[-1]])([c for d, c in CLOSES.items() if d[:4] == str(y)]) for y in range(2015, 2026)}
PX = {y: [math.floor(x * 100 + 0.5001) / 100 for x in c] for y, c in PX_RAW.items()}
for sid, y in YEAR.items():
    for q, x in T[sid]["close"].items():
        assert abs(PX_RAW[q][2] - x) < 0.0051, (sid, q, x)
Q("RM100", "reached its highest share price in the Group’s history at €224"), Q("RM107", "the all-time high of €289.80"), Q("RM107", "at a price of €196.95")
assert (PX["2022"][0], PX["2023"][0], PX["2023"][1]) == (224.0, 289.8, 196.95)
F["price_basis_2022_2026"] = {"sources": {sid: [str(q) for q in range(y - 6, y + 1)] for sid, y in YEAR.items()}, "yearly_close_high_low_last": PX,
                              "note": "each year's last Xetra close as the annual reports 2021 to 2025 print it for seven years, 2022's and 2023's high and 2023's low as the reports name them; the other highs and lows are Yahoo's "
                                      "own (the reports print none); Yahoo's closes on the days with volume give the printed ones to the cent"}

DOC = ("Rheinmetall (Xetra: RHM) 2022-2026, appended by retro/generators/rhm/gen_rhm_2022.py from Rheinmetall's own reports and releases (retro/README.md, 'RHM 2022-2026'). "
       "Method r2. The 2008-2021 facts are unchanged. Do not edit by hand.")
docs = {k: F.pop(k) for k in ("_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021")}
F = {**docs, "_doc_2022_2026": DOC, **F}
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
    print("months before as the quarter column implies:", IMPLIED)
    for p in NEW.values():
        print(p["source"], p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "df_pct", "au_pct", "bl_pct", "ebit_margin", "ebit_margin_bp", "pretax_margin", "eps_q", "eps_q_prior", "shares_m")))
    for v in F["history_vintages"][15:]:
        print(v["published"], v["eps_normalized"], list(v["excluded_years"]), v["fcf_m"], v["cash_m"], v["tax_rate"], v["prev_fy_df_pct"], v["prev_fy_au_pct"], v["groups"], v["operating_margin"]["by_year"])
    for x in F["guides"][len(B["guides"]):]:
        print(x["published"], x["fy"], x.get("sales_b"), x.get("sales_growth"), x.get("sales_growth_range"), x.get("op_margin"), x.get("op_margin_base"), x.get("withdrawn"))
    print({k: (v["eps"], v["eps_basic"], v["special_items_m"], v["eps_without_items_30pct_tax"]) for k, v in F["one_off_tests_2020_2025"].items()})
