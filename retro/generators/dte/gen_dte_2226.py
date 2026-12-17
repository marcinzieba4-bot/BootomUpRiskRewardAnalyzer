#!/usr/bin/env python3
"""Extend retro/facts/DTE.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is unchanged.

The discipline of the 2008-2021 sheet (gen_dte.py, gen_dte_1013.py, gen_dte_1417.py, gen_dte_1821.py; retro/README.md, "DTE" to "DTE
2022-2026"): every raw figure from its own row by label (a segment row carrying adjustment letters is parsed by its cells and its reported
columns asserted), every growth rate, margin and margin change computed, every quoted sentence asserted present in its own filing, and a
verbatim checklist written. The downloads (CIK 936340; only the 2021-2026 filings: each vintage's years before its own statements are
carried from the latest earlier vintage of the input sheet):

    python3 retro/tools/edgar.py index 936340 <dir>
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 2021-12-01 --to 2026-12-16 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 2021-10-27 --to 2021-10-27 --forms 10-Q     # the Q3 2021 10-Q (Q4 2021's nine months)
    python3 -I retro/generators/dte/gen_dte_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/DTE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dte_2226.json

--facts-in is the 2008-2021 sheet (default retro/facts/DTE.json, which must then hold no fact published in 2022 or later). What it
appends (sources DT115 on): five history vintages (the FY2021-FY2025 10-Ks, Item 6 no longer required, so each takes its statement of
operations' three years and carries the rest from the latest earlier vintage; the FY2021 10-K restates 2019-2021 from continuing
operations, DT Midstream discontinued, while 2018 and before keep it, a seam as published); the twenty earnings releases of Q4 2021 to Q3
2026 (each a print: the release's reported EPS and Electric segment earnings, the revenue, operating income, diluted shares and electric
sales of the 10-Q accepted the same day, a Q4 from the 10-K accepted the same day, its year less the Q3 10-Q's nine months); every operating
EPS range of the releases (no 8-K of the range changes a current one); a basis statement for each of 2022-2026 (the year's first
reconciliation, its Q1 release, lists the recurring mark-to-market adjustment); the dividend rates each filing first states (the Q1
10-Qs' quarter and the Q4 earnings presentations' annualized rates); the pending DTE Vantage sale as text; and each vintage's reading of
every live theme on the 10-K's own words (GENAI and GLP1 added). This is the series' last range.
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-11"
CIK = 936340
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("DTE")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "DTE.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))


def _dates(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "published":
                yield v
            else:
                yield from _dates(v)
    elif isinstance(o, list):
        for v in o:
            yield from _dates(v)


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2022 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT = [max(int(k[2:]) for k in SOURCES) + 1]          # DT115 on
assert NEXT[0] == 115, NEXT


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def sent(p, start):
    """The sentence of the filing that begins with `start` (a decimal point does not end it), quoted."""
    m = re.search(re.escape(start) + r"(?:[^.]|\.(?=\d))*\.", text(p)[0])
    assert m, (os.path.basename(p), start)
    return quote(p, m.group(0))


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")


def row(p, label, start=0, n=None, first=None):
    """The first row at or after line `start` whose first cell matches `label` (a regex) and whose other cells are all numbers
    (`n` of them if given; the first equal to `first` if given); returns (numbers, the row's text, its line index)."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        rest = [c for c in cells[1:] if c]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if (n is None or len(vals) == n) and (first is None or vals[0] == first):
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, start, n, first))


def lead_row(p, label, start, n):
    """A row whose first `n` cells after the label are numbers (a side-by-side table: the electric and gas sales analyses of 2012 on);
    returns those numbers and the row's text."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > n and all(NUMCELL.match(c) for c in cells[1:n + 1]):
            CHECK.setdefault(p, []).append(lines[k])
            return [num(c) for c in cells[1:n + 1]], lines[k]
    raise AssertionError((os.path.basename(p), label, start))


def eps_cells(line):
    """The figures of a segment EPS row (a dash is zero; a negative split across cells, '(0.08 | )', is negative)."""
    toks = re.findall(r"\(?\d*\.\d+\)?|—", line.split("|", 1)[1])
    return [0.0 if t == "—" else (-float(t.strip("()")) if t.startswith("(") else float(t)) for t in toks]


def line_at(p, pat, start=0):
    lines = text(p)[1]
    return next(k for k in range(start, len(lines)) if re.search(pat, lines[k]))


def typed_row(p, label, start, *vals):
    """A row whose cells carry adjustment letters: its label and the typed figures, in order, are asserted present; returns them."""
    lines = text(p)[1]
    k = next(k for k in range(start, len(lines)) if re.fullmatch(label, lines[k].split("|")[0].strip()))
    toks = re.findall(r"[\d,]*\.?\d+", lines[k].split("|", 1)[1])
    got = [float(t.replace(",", "")) for t in toks]
    j = 0
    for v in vals:
        while j < len(got) and got[j] != v:
            j += 1
        assert j < len(got), (os.path.basename(p), label, vals, lines[k])
        j += 1
    assert got[0] == vals[0], (label, vals, lines[k])
    CHECK.setdefault(p, []).append(lines[k])
    return list(vals), lines[k]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    before 2003 EDGAR records the filing date only (counted as before the open)."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1].endswith("T05:00:00.000Z"):
        return r[0], f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    return day, when


def src(acc, title, supports, check=True):
    sid = f"DT{NEXT[0]}"
    NEXT[0] += 1
    day, when = pub(acc)
    if check:
        assert START <= day <= CUT, (acc, day)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round(round((b / a - 1) * 100, 2), 1) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)   # CAT rule
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round(round((b / a - 1) * 100, 2), 1) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)   # CAT rule
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
usd_m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


def rev_row(p, start=0, n=None):
    """The consolidated operating revenues: the labelled row, or (from the Q4 2015 release and the FY2015 10-K) the unlabelled total under
    'Operating Revenues' after its utility and non-utility rows, asserted to be their sum."""
    lines = text(p)[1]
    k = line_at(p, r"^Operating Revenues( \||$)", start)
    if lines[k].strip() != "Operating Revenues":
        return row(p, r"Operating Revenues", start=k, n=n)
    u, ru, ku = row(p, r"Utility operations", start=k, n=n)
    nu, rnu, kn = row(p, r"Non-utility operations", start=ku, n=n)
    cells = [c.strip() for c in lines[kn + 1].split("|")]
    assert all(NUMCELL.match(c) for c in cells), lines[kn + 1]
    tot = [num(c) for c in cells]
    assert [a + b for a, b in zip(u, nu)] == tot, (os.path.basename(p), u, nu, tot)
    CHECK[p].append(lines[kn + 1])
    return tot, " / ".join([ru, rnu, lines[kn + 1]]), kn + 1






# ── the 10-Ks of FY2021-FY2025 (Item 6 no longer required: the statement of operations' three years) ─────────────────────────────────
NEWK = {2021: "0000936340-22-000077", 2022: "0000936340-23-000073", 2023: "0000936340-24-000076", 2024: "0000936340-25-000065",
        2025: "0000936340-26-000054"}
K, KSID = {}, {}
for fy, acc in NEWK.items():
    K[fy] = path(acc, "10-K__*.rows.txt")
    KSID[fy] = src(acc, f"DTE Energy FY{fy} 10-K", f"history vintage FY{fy}; the 'why' and the reading of every live theme")
for fy in NEWK:                                      # Item 6: no five-year selected data in any 10-K of the range
    k6 = line_at(K[fy], r"^Item 6\. (Selected Financial Data|\[Reserved\])$", 300)
    nxt = text(K[fy])[1][k6 + 1]
    assert fy > 2021 or nxt.startswith("Information is no longer required"), (fy, nxt)
    CHECK.setdefault(K[fy], []).append(text(K[fy])[1][k6])


def statement(fy):
    """The consolidated statement of operations (three years): revenue, operating income, pre-tax income, tax, diluted EPS from continuing
    operations (the 'Continuing operations' row while a year has discontinued operations, else the one row), diluted shares; and the
    statement of changes in equity's dividends declared per share (three years, the latest last)."""
    p = K[fy]
    k8 = line_at(p, r"^Consolidated Statements of Operations$", line_at(p, r"^Item 8\. ?(\||Financial Statements and Supplementary Data)", 100))
    rv, rrv, k = rev_row(p, k8, n=3)
    oi, roi, _ = row(p, r"Operating Income", start=k, n=3)
    pt, rpt, _ = row(p, r"Income Before Income Taxes", start=k, n=3)
    tx, rtx, _ = row(p, r"Income Tax (Expense|Benefit)( \(Benefit\))?( \(Note \d+\))?", start=k, n=3)
    kd = line_at(p, r"^Diluted Earnings per Common Share$", k)
    ep, rep, _ = row(p, r"(Continuing operations|Net Income Attributable to DTE Energy Company)", start=kd, n=3)
    assert kd < _ < kd + 3, (fy, "the diluted EPS row follows its heading")
    sh, rsh, _ = row(p, r"Diluted", start=line_at(p, r"^Weighted Average Common Shares Outstanding$", k), n=3)
    dvs = re.findall(r"Dividends declared on common stock \(\$([\d.]+) per Common Share\)", text(p)[0])
    assert len(dvs) == 3, (fy, dvs)
    dvq = quote(p, f"Dividends declared on common stock (${dvs[-1]} per Common Share)")
    return {"rev": rv, "oi": oi, "pt": pt, "tx": tx, "eps": ep, "sh": sh, "div": float(dvs[-1]), "div_q": dvq,
            "rows": [rrv, roi, rpt, rtx, rep, rsh]}


def mdna_electric(fy):
    """The Electric segment's utility operating revenues and net income and the electric utility's total sales and deliveries (three
    years), from the MD&A (the segment table after 'The Electric segment consists principally of DTE Electric')."""
    p = K[fy]
    gw, rgw, _ = row(p, r"Total DTE Electric Sales and Deliveries", n=3)
    ks = line_at(p, r"^The Electric segment consists principally of DTE Electric")
    rv, rrv, kr = row(p, r"(Operating Revenues — )?Utility operations", start=ks, n=3)
    assert kr < ks + 6, (fy, "the Electric segment's revenue row")
    ni, rni, kn = row(p, r"(Electric Segment |Segment )?Net Income Attributable to DTE Energy Company", start=kr, n=3)
    assert kn < kr + 25, fy
    return {"gwh": gw, "rev": rv, "ni": ni, "rows": [rgw, rrv, rni]}


STM = {fy: statement(fy) for fy in NEWK}
MDA = {fy: mdna_electric(fy) for fy in NEWK}
_v20 = old["history_vintages"][-1]
assert _v20["fy_label"] == "FY20"
for fy in range(2022, 2026):                         # each 10-K's two earlier years equal the previous 10-K's (no restatement after FY2021)
    assert MDA[fy]["ni"][1:] == MDA[fy - 1]["ni"][:2] and MDA[fy]["gwh"][1:] == MDA[fy - 1]["gwh"][:2], (fy, MDA[fy], MDA[fy - 1])
    for key in ("rev", "eps", "sh"):
        assert STM[fy][key][1:] == STM[fy - 1][key][:2], (fy, key, STM[fy][key], STM[fy - 1][key])
# the FY2021 10-K's Electric segment and electric sales for 2019-2020 equal the FY2020 vintage's (DTE Electric was never part of DT Midstream)
assert MDA[2021]["ni"][1] == _v20["prev_fy_elec_m"] and MDA[2021]["gwh"][1] == _v20["prev_fy_gwh"], (MDA[2021], _v20["prev_fy_elec_m"])
# ... while its consolidated 2019-2020 are restated from continuing operations (DT Midstream discontinued): a seam with 2018 and before
assert STM[2021]["eps"][1:] == [5.45, 5.15] and [_v20["eps_normalized"][y] for y in ("2020", "2019")] == [7.08, 6.31], STM[2021]["eps"]
DTM_SEAM = (f"the FY2021 10-K restates 2019-2020 from continuing operations (DT Midstream, spun off on 2021-07-01, discontinued: 2020 "
            f"${STM[2021]['eps'][1]:.2f} and 2019 ${STM[2021]['eps'][2]:.2f} against the FY2020 10-K's $7.08 and $6.31, revenue "
            f"${STM[2021]['rev'][1]:,.0f}M and ${STM[2021]['rev'][2]:,.0f}M); 2018 and before keep DT Midstream as the earlier 10-Ks report "
            "them (no filing restates them), a seam as published")


def stmt_years(upto):
    """{year: (eps, revenue $M, shares M, source)} from the FY2021-FY`upto` statements (the latest that reports each)."""
    out = {}
    for fy in range(2021, upto + 1):
        s = STM[fy]
        for i, y in enumerate(range(fy, fy - 3, -1)):
            out[y] = (s["eps"][i], s["rev"][i], s["sh"][i], KSID[fy])
    return out


def seg_cells(line):
    """A segment row's figures: (reported, operating) for the current and the year-ago block; a block is reported, pre-tax adjustment,
    income taxes and operating earnings, an adjustment letter after either adjustment cell (continuation lines carry further adjustments)."""
    cells = [c.strip() for c in line.split("|")[1:] if c.strip()]
    isl = lambda c: re.fullmatch(r"[A-Z]", c) is not None
    out, i = [], 0
    for _ in range(2):
        rep = num(cells[i]); i += 1
        i += 1                                      # the pre-tax adjustment
        if isl(cells[i]):
            i += 1
        i += 1                                      # the income taxes
        if isl(cells[i]):
            i += 1
        op = num(cells[i]); i += 1
        out.append((rep, op))
    assert i == len(cells) and not any(isl(c) for c in cells[:1]), (line, cells)
    return out


# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────────
# (release acc, quarter, fy, q, release label, next print, the 10-Q accepted the same day ("K": a Q4, the 10-K accepted the same day))
REL = [("0000936340-22-000075", "Q4 2021", 2021, 4, "Feb 10", "Q1 print (late April)", "K"),
       ("0000936340-22-000122", "Q1 2022", 2022, 1, "Apr 28", "Q2 print (late July)", "0000936340-22-000123"),
       ("0000936340-22-000175", "Q2 2022", 2022, 2, "Jul 28", "Q3 print (late October)", "0000936340-22-000177"),
       ("0000936340-22-000204", "Q3 2022", 2022, 3, "Oct 27", "Q4 print (February)", "0000936340-22-000205"),
       ("0000936340-23-000072", "Q4 2022", 2022, 4, "Feb 23", "Q1 print (late April)", "K"),
       ("0000936340-23-000100", "Q1 2023", 2023, 1, "Apr 27", "Q2 print (late July)", "0000936340-23-000101"),
       ("0000936340-23-000168", "Q2 2023", 2023, 2, "Jul 27", "Q3 print (late October)", "0000936340-23-000169"),
       ("0000936340-23-000187", "Q3 2023", 2023, 3, "Nov 1", "Q4 print (February)", "0000936340-23-000189"),
       ("0000936340-24-000074", "Q4 2023", 2023, 4, "Feb 8", "Q1 print (late April)", "K"),
       ("0000936340-24-000115", "Q1 2024", 2024, 1, "Apr 25", "Q2 print (late July)", "0000936340-24-000116"),
       ("0000936340-24-000176", "Q2 2024", 2024, 2, "Jul 25", "Q3 print (late October)", "0000936340-24-000178"),
       ("0000936340-24-000196", "Q3 2024", 2024, 3, "Oct 24", "Q4 print (February)", "0000936340-24-000198"),
       ("0000936340-25-000063", "Q4 2024", 2024, 4, "Feb 13", "Q1 print (late April)", "K"),
       ("0000936340-25-000095", "Q1 2025", 2025, 1, "May 1", "Q2 print (late July)", "0000936340-25-000097"),
       ("0000936340-25-000181", "Q2 2025", 2025, 2, "Jul 29", "Q3 print (late October)", "0000936340-25-000182"),
       ("0000936340-25-000219", "Q3 2025", 2025, 3, "Oct 30", "Q4 print (February)", "0000936340-25-000223"),
       ("0000936340-26-000051", "Q4 2025", 2025, 4, "Feb 17", "Q1 print (late April)", "K"),
       ("0000936340-26-000079", "Q1 2026", 2026, 1, "Apr 30", "Q2 print (late July)", "0000936340-26-000081"),
       ("0000936340-26-000144", "Q2 2026", 2026, 2, "Jul 28", "Q3 print (late October)", "0000936340-26-000146"),
       ("0000936340-26-000166", "Q3 2026", 2026, 3, "Nov 5", "Q4 print (February)", "0000936340-26-000169")]
RSID, QSID = {}, {}
for acc, qtr, fy, qn, rel, nxt, tq in REL:
    RSID[qtr] = src(acc, f"DTE Energy {qtr} earnings release (8-K Item 2.02, exhibit 99.1; the earnings presentation, exhibit 99.2)",
                    f"the {qtr} print's reported EPS, Electric segment earnings and operating EPS guidance")
for acc, qtr, fy, qn, rel, nxt, tq in REL:
    if tq != "K":
        QSID[qtr] = src(tq, f"DTE Energy {qtr} 10-Q", f"the {qtr} print's operating revenues, operating income, diluted shares and electric "
                                                    "sales and deliveries (the consolidated statement of operations; the MD&A's DTE Electric table)")
MTM_RE = r"mark(-| )to(-| )market|marked-to-market"


def seg_table(p, title, start=0):
    """The first segment table titled `title` ('Segment Net Income' or 'Segment Diluted Earnings Per Share') at or after `start`: the DTE
    Electric row (labelled 'DTE Electric segment' from the Q4 2024 release), the total row ('Continuing Operations' while the year-ago
    period has discontinued operations, else 'Net Income Attributable to DTE Energy Company') and the Energy Trading row."""
    kt = line_at(p, r"^" + title, start)
    lines = text(p)[1]
    ke = line_at(p, r"^DTE Electric( segment)? \|", kt)
    kc = next((k for k in range(kt, min(kt + 25, len(lines))) if lines[k].startswith("Continuing Operations |")), None)
    kn = line_at(p, r"^Net Income Attributable to DTE Energy Company \|", kt)
    ktr = line_at(p, r"^Energy Trading( segment)? \|", kt)
    assert kt < ke < ktr < kn < kt + 30, (os.path.basename(p), title, kt, ke, ktr, kn)
    tot = kc if kc is not None and kc < kn else kn
    for k in (ke, tot, ktr):
        CHECK.setdefault(p, []).append(lines[k])
    return {"elec": seg_cells(lines[ke]), "elec_row": lines[ke], "tot": seg_cells(lines[tot]), "tot_row": lines[tot],
            "cont": tot == kc, "et_row": lines[ktr], "k": kt}


def tenq(acc, qtr, qn):
    """The 10-Q's consolidated statement of operations (the quarter and the year-ago quarter; Q2 and Q3 also year to date) and the MD&A's
    'Total DTE Electric Sales and Deliveries'."""
    p = path(acc, "10-Q__*.rows.txt")
    kst = line_at(p, r"^Consolidated Statements of Operations( \(Unaudited\))?$")
    rv, rrv, k = rev_row(p, kst)
    oi, roi, _ = row(p, r"Operating Income", start=k)
    kd = line_at(p, r"^Diluted Earnings per Common Share$", k)
    ep, rep, ke = row(p, r"(Net Income Attributable to DTE Energy Company|Continuing operations)", start=kd)
    assert ke == kd + 1, (qtr, "the diluted EPS row follows its heading")
    sh, rsh, _ = row(p, r"Diluted", start=line_at(p, r"^Weighted Average Common Shares Outstanding$", kd))
    gw, rgw, _ = row(p, r"Total DTE Electric Sales and Deliveries")
    n = 2 if qn == 1 else 4
    assert len(rv) == len(oi) == len(ep) == len(sh) == len(gw) == n, (qtr, rv, oi, ep, sh, gw)
    return {"rev": rv, "oi": oi, "eps": ep, "sh": sh, "gwh": gw, "rows": {"revenue": rrv, "op_income": roi, "eps_10q": rep,
                                                                              "shares": rsh, "gwh": rgw}, "p": p}


def same_day(acc_a, acc_b, what):
    """Two filings counted from the same day, the second public before that day's close (before the open or during the session)."""
    da, wa = pub(acc_a)
    db, wb = pub(acc_b)
    assert da == db and ("during the session" in wb or "before the open" in wb), (what, da, wa, db, wb)
    return wb


PRINTS, KEYS, Q3, FYT = [], {}, {}, {}
prior_elec = {p["quarter"]: p["raw"]["elec_m"] for p in old["prints"]}
for acc, qtr, fy, qn, rel, nxt, tq in REL:
    sid = RSID[qtr]
    p = path(acc, "EX-99.1__*.rows.txt")
    day, when = pub(acc)
    assert "before the open" in when, (qtr, when)
    sn = seg_table(p, "Segment Net Income")
    se = seg_table(p, r"Segment Diluted Earnings Per Share", sn["k"])
    (el0, _), (el1, _) = sn["elec"]
    (ep0, op0), (ep1, op1) = se["tot"]
    yago = f"Q{qn} {fy - 1}"
    if yago in prior_elec:                          # the year-ago reported Electric earnings equal the year-ago print's (no restatement)
        assert prior_elec[yago] == el1, (qtr, yago, prior_elec[yago], el1)
    prior_elec[qtr] = el0
    KEYS[qtr] = [k for k in text(p)[1][sn["k"]:se["k"]] if re.match(r"^[A-Z]\) ", k)]
    # the recurring mark-to-market adjustment, listed in every release of the range (the operating measure's basis: display only)
    assert any(re.search(MTM_RE, k, re.I) for k in KEYS[qtr]), (qtr, KEYS[qtr])
    rows = {"elec": sn["elec_row"], "eps": se["tot_row"]}
    if tq != "K":                                   # the 10-Q accepted the same day (after the release before the open)
        q = tenq(tq, qtr, qn)
        qwhen = same_day(acc, tq, qtr)
        assert q["eps"][0] == ep0 and q["eps"][1] == ep1, (qtr, "the release's reported EPS equals the 10-Q's", q["eps"], ep0, ep1)
        rv, oi, gw, shq = q["rev"][:2], q["oi"][:2], q["gwh"][:2], q["sh"][0]
        rows.update(q["rows"])
        fsrc = QSID[qtr]
        qw = qwhen.split(", ", 1)[1] if ", " in qwhen else qwhen
        fnote = (f"operating revenues, operating income and diluted shares from the {qtr} 10-Q (accepted the same day, {qw}; the release "
                 "prints no consolidated statements)")
        gnote = (f"the {qtr} 10-Q's 'Total DTE Electric Sales and Deliveries' (accepted the same day, {qw}), the line the releases' sales "
                 "analysis's TOTAL SALES was")
        if qn == 3:
            Q3[fy] = q
    else:                                           # a Q4: the 10-K's year less the Q3 10-Q's nine months (the 10-K the same day)
        kwhen = same_day(acc, NEWK[fy], qtr)
        s, m, q3 = STM[fy], MDA[fy], Q3.get(fy)
        if q3 is None:                              # Q4 2021: the Q3 2021 10-Q (DT113 of the 2018-2021 batch), downloaded with this batch
            q3 = tenq("0000936340-21-000235", "Q3 2021", 3)
        rv = [s["rev"][0] - q3["rev"][2], s["rev"][1] - q3["rev"][3]]
        oi = [s["oi"][0] - q3["oi"][2], s["oi"][1] - q3["oi"][3]]
        gw = [m["gwh"][0] - q3["gwh"][2], m["gwh"][1] - q3["gwh"][3]]
        shq = s["sh"][0]
        rows.update(revenue=s["rows"][0] + " / " + q3["rows"]["revenue"], op_income=s["rows"][1] + " / " + q3["rows"]["op_income"],
                    shares=s["rows"][5], gwh=m["rows"][0] + " / " + q3["rows"]["gwh"])
        fsrc = KSID[fy]
        kw = kwhen.split(", ", 1)[1]
        fnote = (f"operating revenues and operating income from the FY{fy} 10-K (accepted the same day, {kw}; the release prints no "
                 f"consolidated statements) less the Q3 {fy} 10-Q's nine months (${s['rev'][0]:,.0f}M less ${q3['rev'][2]:,.0f}M, "
                 f"${s['oi'][0]:,.0f}M less ${q3['oi'][2]:,.0f}M); diluted shares the year's (the statement prints no quarter; display only)")
        gnote = (f"the FY{fy} 10-K's 'Total DTE Electric Sales and Deliveries' ({m['gwh'][0]:,.0f} and {m['gwh'][1]:,.0f} GWh; accepted the "
                 f"same day, {kw}) less the Q3 {fy} 10-Q's nine months ({q3['gwh'][2]:,.0f} and {q3['gwh'][3]:,.0f} GWh)")
    cont = se["cont"]
    seglab = "DTE Electric segment" if sn["elec_row"].startswith("DTE Electric segment") else "DTE Electric"
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "elec_m": el0, "elec_prior_m": el1,
           "eps_gaap": ep0, "eps_gaap_prior": ep1, "eps_op": op0, "eps_op_prior": op1, "dil_sh_m": shq, "gwh": gw[0], "gwh_prior": gw[1]}
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": day, "source": sid, "release": rel, "release_time": when, "raw": raw,
          "rows": rows, "sales_b": round(rv[0] / 1000, 3), "sales_pct": g1(rv[1], rv[0]), "elec_pct": g1(el1, el0),
          "margin": round(oi[0] / rv[0] * 100, 2), "margin_prior": round(oi[1] / rv[1] * 100, 2),
          "margin_bp": round((oi[0] / rv[0] - oi[1] / rv[1]) * 10000, 1),
          "eps_q": ep0, "eps_q_prior": ep1, "eps_pct": g1(ep1, ep0), "eps_basis": "as reported",
          "eps_note": (f"diluted EPS {'from continuing operations ' if cont else ''}{usd(ep0)} vs {usd(ep1)} (operating {usd(op0)} vs "
                       f"{usd(op1)}, which also excludes 'certain mark-to-market adjustments')"
                       + ("; the year-ago quarter from continuing operations, DT Midstream discontinued from the 2021-07-01 spin-off"
                          if cont else "")),
          "diluted_shares_m": shq, "next_print": nxt, "source_title": SOURCES[sid]["title"], "supplement": sid,
          "segment_label": seglab, "utility_name": "DTE Electric",
          "gwh_pct": g1(gw[1], gw[0]), "gwh_source": fsrc, "gwh_note": "the release prints no sales analysis: " + gnote,
          "figures_source": fsrc, "figures_note": fnote}
    if qn == 4:
        k12 = line_at(p, r"^(Twelve Months|Year) Ended December 31,?$", sn["k"] + 5)
        sn12 = seg_table(p, "Segment Net Income", k12 - 3)
        se12 = seg_table(p, r"Segment Diluted Earnings Per Share", sn12["k"])
        assert sn12["k"] > sn["k"] and se12["k"] > se["k"], qtr
        assert [sn12["elec"][0][0], sn12["elec"][1][0]] == list(MDA[fy]["ni"][:2]), (qtr, sn12["elec"], MDA[fy]["ni"])
        rows["fy_elec"] = sn12["elec_row"]
        tot = [num(c) for c in [c.strip() for c in sn12["tot_row"].split("|")][1:] if c]
        assert len(tot) == 8, (qtr, tot)
        adj = tot[1] + tot[2]
        assert tot[3] == tot[0] + adj, (qtr, tot)
        # the mark-to-market part: the Energy Trading row's adjustment under the letter the twelve-month key gives the mark-to-market item
        keys12 = [k for k in text(p)[1][sn12["k"]:se12["k"]] if re.match(r"^[A-Z]\) ", k)]
        letter = next(re.match(r"^([A-Z])\) ", k).group(1) for k in keys12 if re.search(MTM_RE, k, re.I))
        etc = [c.strip() for c in sn12["et_row"].split("|")[1:] if c.strip()]
        if etc[2] == letter:
            mtm = num(etc[1]) + num(etc[3])
        else:
            assert etc[1] in ("—", "-") and etc[2] in ("—", "-"), (qtr, etc)
            mtm = 0.0
        (e12, o12), (e12p, o12p) = se12["tot"]
        assert e12 == STM[fy]["eps"][0] and e12p == STM[fy]["eps"][1], (qtr, se12["tot"], STM[fy]["eps"])
        rows["fy_eps_operating"] = se12["tot_row"]
        opq = sent(p, f"{fy} operating earnings for the year were" if fy <= 2022 else f"Operating earnings for {fy} were")
        assert f"{o12:.2f} per diluted share" in opq, (fy, opq, o12)
        income = tot[0]
        oneoff = adj - mtm                          # the non-mark items' net effect (a charge if positive), $M after tax
        FYT[fy] = {"income": income, "adj": adj, "mtm": mtm, "oneoff": oneoff, "op": o12, "keys": keys12, "letter": letter,
                   "et": sn12["et_row"], "tot": sn12["tot_row"]}
        PRINTS.append(pr)
        continue
    PRINTS.append(pr)
for fy, t in FYT.items():
    print(f"FY{fy}: income ${t['income']:,.0f}M, adjustments ${t['adj']:,.0f}M, of which mark-to-market ${t['mtm']:,.0f}M, one-offs "
          f"${t['oneoff']:,.0f}M; operating ${t['op']:.2f}")
    for k in t["keys"]:
        print("    ", k[:150])

# ── the one-off tests on each Q4 release's twelve-month adjustments (the mark-to-market part left in, as recurring) ───────────────────
FY_ONEOFF = {2021: ("the coal facility closure impairment, the reversal of deferred revenue on a terminated steel customer contract, a West "
                    "Virginia tax law change, and the DT Midstream separation's one-time expenses, debt retirement premiums and state deferred "
                    "tax remeasurement"),
             2022: "the MPSC capital project disallowance, the net loss on sale of assets and one-time benefit expenses",
             2023: "the MPSC capital project disallowance and the West Virginia and Massachusetts tax law changes",
             2024: ("the voluntary separation incentive program's one-time costs, the MPSC capital project disallowance, a gain on sale of "
                    "an equity investment, a renewable facility's equity investment impairment and two state tax law changes"),
             2025: ("the MPSC power supply cost disallowance, the Fermi 1 asset retirement obligation revision, the EES Coke Battery "
                    "litigation estimate, the Illinois tax law change and the One Big Beautiful Bill Act's tax adjustments")}
for fy, t in FYT.items():
    pr = next(p for p in PRINTS if p["fy"] == fy and p["q"] == 4)
    inc, oneoff, mtm = t["income"], t["oneoff"], t["mtm"]
    sign = "net charges" if oneoff >= 0 else "net benefits"
    assert abs(oneoff) < (inc + oneoff) / 2, (fy, oneoff, inc)
    pr["fy_test"] = (f"FY{fy % 100:02d} GAAP (continuing operations); its listed one-off items ({FY_ONEOFF[fy]}: ${abs(oneoff):,.0f}M of {sign} "
                     f"after tax) are under half of the year's ${inc + oneoff:,.0f}M without them (the AAPL FY2002 test and its mirror not met); "
                     f"the release's operating figure ${t['op']:.2f} also removes {usd_m(-mtm)} of 'certain adjustments resulting from "
                     "derivatives being marked-to-market', a recurring mark, so it is unused")
    pr["_prior"] = (STM[fy]["eps"][1], STM[fy]["rev"][1], fy - 1)
    CHECK.setdefault(path(next(r[0] for r in REL if r[1] == pr["quarter"]), "EX-99.1__*.rows.txt"), []).append(t["et"])

# ── dividends: the regular quarterly rate each filing first states (the releases print none) ──────────────────────────────────────────
# the Q1 10-Qs' statement of changes in equity for the quarter (one declaration a quarter, as printed to the cent), and the Q4 earnings
# presentations' stated annualized rates (exhibit 99.2 of the Q4 2021, Q4 2022 and Q4 2023 releases; the Q4 2024 and Q4 2025 ones state
# none); the vintage's annual figure on each 10-K's day where no rate is stated that day (the builder's rule)
DIV = []
ANN = {"Q4 2021": "Increased 2022 annualized dividend 7% to $3.54 per share", "Q4 2022": "Increased 2023 annualized dividend 7.6% to $3.81 per share",
       "Q4 2023": "2024 annualized dividend of $4.08 per share is in line with operating EPS growth"}
for acc, qtr, fy, qn, rel, nxt, tq in REL:
    if qn == 1:
        pq = path(tq, "10-Q__*.rows.txt")
        rates = re.findall(r"Dividends declared on common stock \(\$([\d.]+) per Common Share\)", text(pq)[0])
        assert len(rates) == 2, (qtr, rates)
        rate = float(rates[0])
        s = quote(pq, f"Dividends declared on common stock (${rates[0]} per Common Share)")
        DIV.append({"published": SOURCES[QSID[qtr]]["published"], "quarterly": rate, "source": QSID[qtr],
                    "note": f"${rate:g} a quarter, ${rate * 4:.2f} a year: the {qtr} 10-Q's statement of changes in equity for the quarter "
                            f"('{s}'; one declaration in the quarter, as printed)"})
    if qtr in ANN:
        pp = path(acc, "EX-99.2__*.rows.txt")
        s = quote(pp, ANN[qtr])
        ann = float(re.search(r"\$([\d.]+) per share", s).group(1))
        DIV.append({"published": SOURCES[RSID[qtr]]["published"], "quarterly": round(ann / 4, 4), "source": RSID[qtr],
                    "note": f"${ann:.2f} a year (${ann / 4:g} a quarter): the {qtr} earnings presentation (exhibit 99.2: '{s}')"})

# ── history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
BUS21 = ("the holding company of DTE Electric (an electric utility in southeastern Michigan) and DTE Gas (a gas utility in Michigan) with "
         "non-utility businesses: DTE Vantage (energy projects for industrial, commercial and institutional customers, reduced emissions "
         "fuel, renewable gas and electricity) and energy trading (DT Midstream, its gas storage, pipelines and gathering, spun off on "
         "2021-07-01)")
V = f["history_vintages"]
GEN_WORDS = ("generative", "artificial intelligence", "chatgpt", "large language model")
GLP_WORDS = ("glp-1", "glp1", "semaglutide", "tirzepatide", "weight-loss", "weight loss", "obesity")


def around(t, kw, stop=".|"):
    """Each stretch of text `t` around a match of `kw` (a regex, case-insensitive), cut at the nearest `stop` characters (linear time)."""
    out = []
    for m in re.finditer(kw, t, re.I):
        a = max(t.rfind(c, 0, m.start()) for c in stop) + 1
        bs = [t.find(c, m.end()) for c in stop]
        b = min([x for x in bs if x >= 0] or [len(t)])
        out.append(t[a:b])
    return list(dict.fromkeys(out))


def theme_reads(fy, p):
    """The vintage's reading of every theme live in the range, on its 10-K's own words (the D and ETR 2014-2017 encoding; GENAI from its
    2022-11-30 and GLP1 from its 2023-08-08 live dates, read on every vintage of the range)."""
    low = text(p)[0].lower()
    for w in ("e-commerce", "ecommerce", "online retail", "streaming", "cord-cutting", "crypto", "bitcoin", "blockchain",
              "digital currenc") + GLP_WORDS + ("generative", "chatgpt", "large language model"):
        assert w not in low, (fy, w)
    for w in ("proved reserves", "coal reserves", "oil reserves", "coal mine", "lignite", "refiner", "natural gas reserves"):
        assert w not in low, (fy, w)
    ghg = sent(p, "If increased regulations of GHG emissions are implemented")
    clouds = around(text(p)[0], r"\bcloud")
    assert clouds and all(re.search(r"cloud computing arrangement|cloud-based solutions|cloud computing costs|cloud security|Cloud Computing "
                                    r"Arrangements", c, re.I) for c in clouds), (fy, clouds)
    cq = quote(p, re.search(r"Contracts primarily involve the implementation or upgrade of cloud-based solutions for generation and "
                            r"distribution operations and customer service support", text(p)[0]).group(0))
    evq = quote(p, re.search(r"(An i|I)ncreas(ing|e in) [^.]*?electric vehicle adoption[^.]*?, will drive a continued need for substantial "
                             r"grid investment over the long-term", text(p)[0]).group(0))
    ais = [a + "." for a in around(text(p)[0], r"artificial intelligence", ".")]
    dcs = around(text(p)[0], r"data center", ".")
    if ais:                                         # the FY2025 10-K: AI only among cybersecurity threats
        assert len(ais) == 1 and "vulnerability to these threats" in ais[0], (fy, ais)
        aiq = quote(p, ais[0].strip())
        genai = (f"the FY{fy} 10-K names artificial intelligence only among cybersecurity threats ('{aiq}')"
                 + ("" if not dcs else ", and data centers only as electric load it would serve ('" + quote(p, evq) + "')")
                 + ": no software seat, IT service, BPO, information or search business of its own, so out of scope (the AEP, D and EIX reading)")
    else:
        genai = (f"no DTE Energy 10-K of FY{fy} contains 'artificial intelligence' or 'generative'"
                 + (" (data centers named only as electric load it would serve: '" + evq + "')" if dcs else "")
                 + ": an electric and gas utility, no software seat, IT service, BPO, information or search business of its own, so out of "
                   "scope (the AEP, D and EIX reading)")
    r = {"CLOUD": (f"the FY{fy} 10-K's 'cloud' words are its own information technology (cloud computing arrangements it buys: '{cq}') "
                   "and cybersecurity: no cloud product or data-center outsourcing business is named, so out of scope"),
         "ECOMMERCE": f"no DTE Energy 10-K of FY{fy} contains 'e-commerce' or online retail (an electric and gas utility, no retail goods)",
         "STREAMING": f"no DTE Energy 10-K of FY{fy} contains 'streaming' or cord-cutting (no television or media business)",
         "EV": (f"the FY{fy} 10-K names electric vehicles only as electric load DTE Electric serves ('{evq}'); an electric utility has no ICE "
                "powertrain, auto parts or fuel retail business of its own: out of scope (the AEP, D and EIX reading)"),
         "CRYPTO": (f"no DTE Energy 10-K of FY{fy} contains 'crypto', 'bitcoin' or 'blockchain' (no payments network, bank, exchange or "
                    "remittance business): out of scope"),
         "GENAI": genai,
         "GLP1": (f"no DTE Energy 10-K of FY{fy} contains GLP-1, weight-loss or obesity words (no snacks, beverages or medical devices): "
                  "out of scope")}
    r["ENERGY_TRANSITION"] = (
        f"DTE Energy holds no oil, gas or coal reserves of its own and no refinery (its unconventional gas production business was sold in "
        f"2012 and its gathering systems left with DT Midstream in 2021; no FY{fy} 10-K names proved reserves, coal reserves or a mine of its "
        f"own), so decarbonisation strands no reserve of the company's: out of scope (the ETR, EIX and TRGP reading); the 10-K's greenhouse "
        f"gas words, on its fossil-fuelled generation, are quoted here: '{ghg}'")
    return r


def cash_row(p, pat, k0):
    """A cash-flow row, or 0 where the statement prints none."""
    try:
        return row(p, pat, start=k0, n=3)
    except AssertionError:
        return [0.0, 0.0, 0.0], f"(no '{pat}' row)", None


def vintage(fy):
    p = K[fy]
    sid = KSID[fy]
    prev = V[-1]
    sy = stmt_years(fy)
    years = list(range(fy - 9, fy + 1))
    eps, esrc, gaap, rev, rsrc, shs, ssrc = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        k = str(y)
        if y in sy:                                 # GAAP from continuing operations, the latest statement that prints the year
            eps[k] = gaap[k] = sy[y][0]
            esrc[k] = rsrc[k] = ssrc[k] = sy[y][3]
            rev[k], shs[k] = round(sy[y][1] / 1000, 3), sy[y][2]
        else:                                       # as the earlier vintage holds it (2018 and before with DT Midstream)
            eps[k], esrc[k], gaap[k] = prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_gaap"][k]
            rev[k], rsrc[k] = prev["revenue_usd_b"][k], prev["revenue_sources"][k]
            shs[k], ssrc[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k]
            assert eps[k] == gaap[k] or y <= 2012, (fy, y)
    s = STM[fy]
    k0 = line_at(p, r"Consolidated Statements of Cash Flows$", line_at(p, r"^Consolidated Statements of Operations$", 900))
    ocf, rocf, _ = row(p, r"Net cash from operating activities", start=k0, n=3)
    cu, rcu, _ = row(p, r"Plant and equipment expenditures (–|—) utility", start=k0, n=3)
    cn, rcn, _ = row(p, r"Plant and equipment expenditures (–|—) non-utility", start=k0, n=3)
    rp, rrp, _ = cash_row(p, r"Repurchase of common stock", k0)
    dvp, rdvp, _ = row(p, r"Dividends (paid )?on common stock( and other)?", start=k0, n=3)
    cash, rcash, kc = row(p, r"Cash, Cash Equivalents,? and Restricted Cash at End of (the )?(Period|Year)", start=k0, n=3)
    assert kc < k0 + 80, (fy, "DTE Energy's own statement of cash flows, not a subsidiary's")
    m = MDA[fy]
    why_div = sent(p, "DTE Energy is a diversified energy company with")
    why_wx = sent(p, "Given the seasonal nature of")
    assert "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    other_now, other_prev = s["rev"][0] - m["rev"][0], s["rev"][1] - m["rev"][1]
    capex = f"plant and equipment expenditures ${-cu[0]:,.0f}M utility and ${-cn[0]:,.0f}M non-utility"
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({x for x in list(esrc.values()) + list(rsrc.values()) + list(ssrc.values()) if x != sid},
                                   key=lambda x: (x[:2], int(re.sub(r"\D", "", x)))),
         "company": "DTE Energy Company", "exchange": "NYSE", "symbol": "DTE", "business_line": BUS21,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
         "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc,
         "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": shs, "shares_sources": ssrc,
         "shares_note": ("weighted average diluted shares, millions, from each 10-K's consolidated statement of operations (Item 6 is no "
                         "longer required: each 10-K prints three years, the earlier years carried from the latest earlier vintage)"),
         "prev_fy_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_margin_note": f"FY{fy % 100:02d} operating income ${s['oi'][0]:,.0f}M / operating revenues ${s['rev'][0]:,.0f}M",
         "check_pretax_margin": mg(s["pt"][0], s["rev"][0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${s['pt'][0]:,.0f}M / operating revenues ${s['rev'][0]:,.0f}M",
         "tax_rate": round(s["tx"][0] / s["pt"][0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax ${s['tx'][0]:,.0f}M / pre-tax income ${s['pt'][0]:,.0f}M",
         "prev_fy_sales_growth": round((s["rev"][0] / s["rev"][1] - 1) * 100, 1),
         "prev_fy_elec_pct": g1(m["ni"][1], m["ni"][0]), "prev_fy_elec_m": m["ni"][0],
         "prev_fy_gwh_pct": g1(m["gwh"][1], m["gwh"][0]), "prev_fy_gwh": m["gwh"][0],
         "cash_b": round(cash[0] / 1000, 3), "cash_note": "cash, cash equivalents and restricted cash (DTE Energy's consolidated statement of cash flows)",
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + cu[0] + cn[0]) / 1000, 2),
         "fcf_note": f"net cash from operating activities ${ocf[0]:,.0f}M less {capex}",
         "cash_return_text": (f"dividends on common stock ${-dvp[0] + 0.0:,.0f}M and repurchases of common stock ${-rp[0] + 0.0:,.0f}M in {fy} "
                              "(the statement of cash flows)"),
         "dividend_annual": s["div"],
         "dividend_note": f"${s['div']:.2f} a share declared in {fy} (the FY{fy % 100:02d} 10-K's statement of changes in equity: '{s['div_q']}')",
         "groups": [["Electric Utility (DTE Electric)", round(m["rev"][0] / 1000, 3), round((m["rev"][0] / m["rev"][1] - 1) * 100, 1)],
                    ["Gas Utility, non-utility and other (the rest of the total)", round(other_now / 1000, 3),
                     round((other_now / other_prev - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues: the Electric segment's utility operations (MD&A) and the rest of the consolidated total",
         "margin_signal_name": "Operating margin change",
         "why": (f"'{why_div}' '{why_wx}' (the FY{fy} 10-K's own words; no DTE 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "rows": [rocf, rcu, rcn, rrp, rdvp, rcash] + s["rows"] + m["rows"],
         "utility_name": "DTE Electric",
         "theme_reads": theme_reads(fy, p)}
    v["theme_note"] = v["theme_reads"]["CLOUD"]
    ops = ", ".join(f"{y} ${eps[str(y)]:.2f}" for y in years if y <= 2012)
    gps = ", ".join(f"{y} ${eps[str(y)]:.2f}" for y in years if y >= 2013)
    v["normalization"] = (
        f"GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it ({gps})"
        + (f", except {ops} at the company's operating EPS as the earlier vintages hold it (every item excluded a one-off)" if ops else "")
        + "; from 2013 the company's operating earnings also exclude 'certain mark-to-market adjustments' (the Energy Trading accounting "
          "timing of mark to market, a recurring mark: the D, AEP and PEG reading), so 2013 on are GAAP; " + DTM_SEAM)
    return v


q4p = [p for p in PRINTS if p["q"] == 4]
for p in q4p:
    eprior, rev_prior, y = p.pop("_prior")
    V.append(vintage(p["fy"]))
    # the Q4 release's prior-year figures equal the vintage published the same day (each 10-K came the release's own day)
    assert V[-1]["eps_normalized"][str(y)] == eprior and round(rev_prior / 1000, 3) == V[-1]["revenue_usd_b"][str(y)], (p["quarter"], eprior)
    kday, kwhen = pub(NEWK[p["fy"]])
    assert kday == p["published"] and V[-1]["published"] == p["published"], (p["quarter"], kday, kwhen)
    p["fy_note"] = (f"no full year in the print: the FY{p['fy']} 10-K was {kwhen} (the release's own counted day), so the vintage holds "
                    "the year on every weekly date")
assert [v["fy_label"] for v in V[-5:]] == ["FY21", "FY22", "FY23", "FY24", "FY25"]
for v in V[-5:]:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])

# ── EPS guides: every operating EPS range of the releases (no 8-K of the range changes a current one) ──────────────────────────────────
GUIDE_REL = {"Q4 2021": (2022, [5.80, 6.00], "DTE increases 2022 operating EPS guidance range from $5.70 - $5.97 to $5.80 - $6.00."),
             "Q1 2022": (2022, [5.80, 6.00], "DTE Energy reaffirms 2022 operating EPS guidance of $5.80 - $6.00."),
             "Q2 2022": (2022, [5.90, 6.10], "DTE Energy increases 2022 operating EPS guidance from $5.80 - $6.00 to $5.90 - $6.10."),
             "Q3 2022": (2022, [5.90, 6.10], "DTE Energy reaffirms 2022 operating EPS guidance of $5.90 - $6.10."),
             "Q4 2022": (2023, [6.09, 6.40], "DTE Energy confirms 2023 operating EPS guidance of $6.09 - $6.40."),
             "Q1 2023": (2023, [6.09, 6.40], "DTE Energy reaffirms 2023 operating EPS guidance of $6.09 - $6.40."),
             "Q2 2023": (2023, [6.09, 6.40], "DTE Energy reaffirms 2023 operating EPS guidance of $6.09 - $6.40."),
             "Q3 2023": (2023, [5.65, 5.85], "DTE Energy is revising 2023 operating EPS guidance from $6.09 - $6.40 to $5.65 - $5.85."),
             "Q4 2023": (2024, [6.54, 6.83], "DTE Energy confirms its 2024 operating EPS guidance of $6.54 - $6.83."),
             "Q1 2024": (2024, [6.54, 6.83], "DTE Energy confirms 2024 operating EPS guidance of $6.54 - $6.83."),
             "Q2 2024": (2024, [6.54, 6.83], "DTE Energy confirms 2024 operating EPS guidance of $6.54 - $6.83."),
             "Q3 2024": (2024, [6.54, 6.83], "DTE Energy confirms 2024 operating EPS guidance of $6.54 - $6.83."),
             "Q4 2024": (2025, [7.09, 7.23], "DTE Energy announces its 2025 operating EPS guidance of $7.09 - $7.23."),
             "Q1 2025": (2025, [7.09, 7.23], "DTE Energy confirms 2025 operating EPS guidance of $7.09 - $7.23."),
             "Q2 2025": (2025, [7.09, 7.23], "DTE Energy confirms 2025 operating EPS guidance of $7.09 - $7.23."),
             "Q3 2025": (2025, [7.09, 7.23], "DTE Energy confirms 2025 operating EPS guidance of $7.09 - $7.23."),
             "Q4 2025": (2026, [7.59, 7.73], "DTE Energy confirms its 2026 operating EPS guidance of $7.59 - $7.73."),
             "Q1 2026": (2026, [7.59, 7.73], "DTE Energy confirms 2026 operating EPS guidance of $7.59 - $7.73."),
             "Q2 2026": (2026, [7.59, 7.73], "DTE Energy confirms 2026 operating EPS guidance of $7.59 to $7.73."),
             "Q3 2026": (2026, [7.59, 7.73], "DTE Energy confirms 2026 operating EPS guidance of $7.59 to $7.73.")}
G = f["guides"]
for acc, qtr, *_ in REL:
    gfy, rng, q_ = GUIDE_REL[qtr]
    G.append({"fy": gfy, "published": SOURCES[RSID[qtr]]["published"], "source": RSID[qtr], "doc": f"{qtr} release", "eps_lo": rng[0],
              "eps_hi": rng[1], "display": quote(path(acc, "EX-99.1__*.rows.txt"), q_), "basis": "operating EPS"})
    assert f"{rng[0]:.2f}" in q_ and f"{rng[1]:.2f}" in q_, (qtr, q_)
G.sort(key=lambda g: (g["published"], int(g["source"][2:])))
# every Item 7.01 8-K of the range restates the range in force in its slides (read by its text layer's guidance lines); the early outlooks
# and baselines for the following year (the Q3 2025 and Q3 2026 releases, the November and December investor 8-Ks) are never the current
# year before that year's Q4 release gives its own range: read, quoted here, not encoded; so is the 8-K of 2023-02-02, which reaffirms the
# 2023 range before the 2022 year is in any vintage
EARLY = [(REL[15][0], "DTE Energy also provided a 2026 operating EPS early outlook guidance range of $7.59 - $7.73.", "EX-99.1"),
         (REL[19][0], "DTE Energy also provided a 2027 operating EPS pro forma baseline2 range of $7.59 - $7.73, which reflects the DTE Vantage "
                      "asset sale.", "EX-99.1"),
         ("0000936340-23-000049", "Accordingly, DTE Energy has developed a plan which includes a series of one-time operations and maintenance "
                                  "actions to address this challenge and is reaffirming its 2023 operating EPS guidance range of $6.09 - $6.40 "
                                  "with plans supporting the midpoint of the range.", "8-K")]
for eacc, q_, doc in EARLY:
    quote(path(eacc, f"{doc}__*.rows.txt"), q_)

# ── basis statements: each year's operating range is usable until the year's first reconciliation lists the recurring mark-to-market
# adjustment (its Q1 release; the D 2014-2017 computed rule), then display only and the last full year's EPS stands ────────────────────
BS = f["basis_statements"]
for acc, qtr, fy, qn, *_ in REL:
    if qn != 1:
        continue
    mk = next(k for k in KEYS[qtr] if re.search(MTM_RE, k, re.I))
    BS.append({"fy": fy, "published": SOURCES[RSID[qtr]]["published"], "source": RSID[qtr], "what": "a recurring mark-to-market adjustment",
               "note": (f"the {qtr} release, the first to reconcile {fy}'s results, lists '{mk.split(' — ')[0][3:].strip()}' among the items "
                        f"its operating earnings exclude (a recurring mark: the Energy Trading accounting timing of mark to market, listed in "
                        f"every release since the Q4 2013 one), so the {fy} operating range leaves a recurring item out and is not the "
                        "company's figure excluding only one-offs (the D, AEP and PEG reading); no reported (GAAP) range is published "
                        "('Reconciliations to the comparable reported earnings guidance are not provided')")})
NOGAAP = sent(path(REL[0][0], "EX-99.1__*.rows.txt"), "Reconciliations to the comparable 2021 and 2022 reported earnings guidance are not provided")
for qtr, ks in KEYS.items():                         # every adjustment the releases list (the README summarizes them)
    pp = path(next(r[0] for r in REL if r[1] == qtr), "EX-99.1__*.rows.txt")
    CHECK.setdefault(pp, []).extend(ks)

# ── the pending sale of DTE Vantage: text until it closes (the pending-deal rule); not closed by the last date ──────────────────────────
VACC = "0001193125-26-448536"
vsid = src(VACC, "DTE Energy 8-K of 2026-11-05 (Item 1.01: the DTE Vantage Purchase and Sale Agreement)",
           "the pending sale of DTE Vantage to Velocity BidCo LLC (text only: not closed by 2026-12-11)")
vq = quote(path(VACC, "8-K__*.rows.txt"), "Pursuant to the Purchase Agreement, Buyer has agreed to acquire from DTE all of the issued and "
                                          "outstanding equity interests in DTE Energy Resources, LLC (d/b/a DTE Vantage), a Delaware limited "
                                          "liability company and wholly owned subsidiary of DTE (“DTE Vantage”), for a purchase price of "
                                          "$2,970,672,573, subject to certain adjustments")
f.setdefault("pending_deals", []).append({
    "published": SOURCES[vsid]["published"], "source": vsid, "kind": "divestiture", "closed": None,
    "note": (f"'{vq}' (8-K {SOURCES[vsid]['filed']}); pending on every later built date, so text only: DTE Vantage stays in the figures as "
             "published, and the release's next-year 'pro forma baseline' that reflects the sale is never the current year")})

f["prints"] += PRINTS
f["dividends"] += DIV
assert max(_dates(f)) <= CUT
# every earlier fact unchanged (the earlier lists are prefixes of the new ones)
for k in ("prints", "dividends", "history_vintages", "basis_statements", "distributions"):
    assert f[k][:len(old[k])] == old[k], k
assert [g for g in f["guides"] if g["published"] < START] == old["guides"]
for k in old:
    if k not in ("prints", "guides", "dividends", "history_vintages", "basis_statements", "distributions", "sources", "_doc"):
        assert f[k] == old[k], k
assert all(SOURCES[k] == old["sources"][k] for k in old["sources"])
f["_doc"] = old["_doc"].replace("gen_dte_1417.py (2014-2017) and gen_dte_1821.py (2018-2021)",
                                "gen_dte_1417.py (2014-2017), gen_dte_1821.py (2018-2021) and gen_dte_2226.py (2022-2026)")
assert "gen_dte_2226.py" in f["_doc"]
out = A.out or os.path.join(REPO, "retro", "facts", "DTE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_dte_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['guides'])} guides, "
      f"{len(f['dividends'])} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
