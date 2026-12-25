#!/usr/bin/env python3
"""Generate retro/facts/FDX.json (2008-2009) from FedEx Corporation's own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings from its labelled row of a named table (the row text is kept in the fact
and written to the verbatim checklist); in the plain-text 10-Ks of fiscal 1999-2001 it is typed once with the snippet of the filing that
holds it, and the script asserts the snippet is there (whitespace, dot leaders, '|' and '$' flattened on both sides) and that the typed
figures are consecutive numbers in it. Every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is
asserted word for word in its own filing and written to the checklist (retro/tools/verbatim.py). Only filings accepted on or before
2009-12-31 are read. The quarterly high and low prices the 10-Ks print are compared with the price series. The downloads (keep them
outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1048911 <dir>
    python3 retro/tools/edgar.py fetch 1048911 <dir> --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 1048911 <dir> --from 2007-01-01 --to 2009-12-31 --forms 8-K 10-Q
    python3 retro/tools/edgar.py fetch 1048911 <dir> --from 2003-06-01 --to 2006-12-31 --forms 8-K

    python3 -I retro/generators/fdx/gen_fdx.py --filings <dir> [--out retro/facts/FDX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fdx.json

Extending: append the later filings (10-Ks to TENK and the vintages, releases to the prt() calls, ranges to eguide()), raise CUT and keep
every earlier entry as it is.
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1048911
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("FDX")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK, TEXT, SOURCES = {}, {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"</?(S|C|TABLE|CAPTION|PAGE)>", " ", s)
    return " ".join(t for t in s.split() if not re.fullmatch(r"[-=_.]+", t) or t in ("-", "--"))


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def S(p, snippet, *toks):
    """The snippet is in the filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words = f.split()
    n = len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    return [num(t) for t in toks]


NUMCELL = re.compile(r"^\(?\$?\(?-?[\d,]*\.?\d+\)?$|^[—–-]$")


def cells_of(line):
    """The cells of a converted row; a negative figure or change the converter split over two cells is joined first."""
    line = re.sub(r"\((\$?[\d.,]+) \| (%?)\)", r"(\1\2)", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, until=None, k=None):
    """The first row whose label matches `label` (a regex on the first cell, case-insensitive), at or after the first line matching `anchor`
    (and then `after`) and before the next line matching `until`; returns its first k figures (percent columns, 'NM' and footnote marks
    '(1)' left out) and the row's text. The row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        hits = [j for j in range(i, len(lines)) if re.search(a, lines[j])]
        i = hits[-1] if a in SEL.values() else hits[0]      # the selected data's heading row: its last match (the MD&A prints a like one)
    end = next((j for j in range(i + 1, len(lines)) if until and re.search(until, lines[j])), len(lines))
    for j in range(i, end):
        cells = cells_of(lines[j])
        if re.fullmatch(label, cells[0], re.I) and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if NUMCELL.match(c) and not re.fullmatch(r"\(\d\)", c)]
            if len(vals) >= (k or 1):
                CHECK.setdefault(p, []).append(lines[j])
                return vals[:k] if k else vals, lines[j]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day; a time
    of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0) or day not in PX:
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {r[0]} (EDGAR gives the date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── the 10-Ks: fiscal year -> (source id, accession, document, what it supports) ──
TENK = {
    1999: ("FX1", "0001047469-99-032609", "EX-13__3", "EPS of fiscal 1998 and 1999 excluding non-recurring items (the financial highlights); rule T: package volumes "
           "and yields, fiscal 1998 against 1997"),
    2000: ("FX2", "0000912057-00-034322", "10-K405__a10-k405.txt", "rule T: package volumes and yields, fiscal 1999 against 1998"),
    2001: ("FX3", "0000950144-01-504782", "10-K405__g70602e10-k405.txt", "rule T: revenues and operating income, fiscal 1998 against 1997 (Item 6); package volumes "
           "and yields, fiscal 2000 against 1999"),
    2002: ("FX4", "0000931763-02-002489", "10-K__d10k.rows.txt", "fiscal 1998 revenues and diluted shares; rule T: fiscal 1999 against 1998 (Item 6); package volumes "
           "and yields, fiscal 2001 against 2000"),
    2003: ("FX5", "0001047469-03-024446", "10-K__a2114486z10-k.rows.txt", "fiscal 1999 revenues and diluted shares; rule T: fiscal 2000 against 1999 (Item 6); package "
           "volumes and yields, fiscal 2002 against 2001"),
    2004: ("FX6", "0001047469-04-023480", "10-K__a2140026z10-k.rows.txt", "fiscal 2000 EPS, revenues and diluted shares; rule T: fiscal 2001 against 2000 (Item 6); "
           "package volumes and yields, fiscal 2003 against 2002"),
    2005: ("FX7", "0001104659-05-032464", "10-K__a05-11806_110k.rows.txt", "fiscal 2001 EPS, revenues and diluted shares; rule T: fiscal 2002 against 2001 (selected "
           "data); package volumes and yields, fiscal 2004 against 2003"),
    2006: ("FX8", "0001104659-06-046980", "10-K__a06-14845_110k.rows.txt", "fiscal 2002 EPS, revenues and diluted shares; rule T: fiscal 2003 against 2002 (selected "
           "data); package volumes and yields, fiscal 2005 against 2004"),
    2007: ("FX9", "0000950144-07-006556", "10-K__g08210e10vk.rows.txt", "history vintage FY2007; rule T: fiscal 2004-2007 (selected data), package volumes and yields of "
           "fiscal 2006 and 2007; segments, cash flow, dividend; the 'why'"),
    2008: ("FX10", "0001362310-08-003669", "10-K__c73820e10vk.rows.txt", "history vintage FY2008; segments, cash flow, dividend; the 'why'"),
    2009: ("FX11", "0000950123-09-022417", "10-K__c87681e10vk.rows.txt", "history vintage FY2009; segments, cash flow, dividend; the 'why'"),
}
D, SID = {}, {}
for y, (sid, acc, doc, sup) in TENK.items():
    form = "10-K405" if y in (2000, 2001) else "10-K"
    SID[y], D[y] = src(sid, acc, f"{'FDX' if y == 1999 else 'FedEx'} Corporation {form} for fiscal {y}", sup), path(acc, doc)

# ── the ten-year price check: each fiscal quarter's high and low as the 10-Ks print them against the price series as traded ──
fx_after = retro_tool.split_factor(chart, "2009-12-31")
QEND = {1: (6, 8), 2: (9, 11), 3: (12, 2), 4: (3, 5)}


def quarter_days(fy, q):
    a, b = QEND[q]
    lo = f"{fy - 1 if a >= 6 else fy}-{a:02d}-01"
    hi = f"{fy - 1 if b >= 6 else fy}-{b:02d}-31"
    return [d for d in TDAYS if lo <= d <= hi]


PRICE_N = 0
for y in (2002, 2004, 2006, 2007, 2008, 2009):
    lines = text(D[y])[2]
    yr = None
    for l in lines:
        m = re.search(r"Fiscal Year Ended May 31, (\d{4})", l, re.I)
        yr = int(m.group(1)) if m else yr
        c = cells_of(l)
        m = re.fullmatch(r"(First|Second|Third|Fourth) Quarter", c[0], re.I)
        nums = [num(x) for x in c[1:] if NUMCELL.match(x)]
        if m and yr and len(nums) >= 2 and 20 < nums[1] < nums[0] < 200:
            days = quarter_days(yr, ["first", "second", "third", "fourth"].index(m.group(1).lower()) + 1)
            hi, lo = max(PX[d][0] for d in days) * fx_after, min(PX[d][1] for d in days) * fx_after
            if max(abs(hi / nums[0] - 1), abs(lo / nums[1] - 1)) > 0.012:
                print("price check:", y, yr, c[0], nums[:2], round(hi, 2), round(lo, 2))
            else:
                PRICE_N += 1
# fiscal 1998 (closing prices, before the May 1999 split) and fiscal 1999-2000 (sale prices, adjusted for it) from the plain-text reports; fractions of a dollar
_e98 = path("0000899243-98-001610", "EX-13__4")
quote(_e98, "High $70 $82 9/16 $69 11/16 $74 1/4 Low 53 61 1/16 56 3/8 61 1/4")
quote(D[2000], "First Quarter $33-29/32 $24-11/32 Second Quarter 33-23/32 21-13/16 Third Quarter 49 32-9/32 Fourth Quarter 61-7/8 44-9/16")
quote(D[2000], "First Quarter 57-1/8 38-1/2 Second Quarter 47-5/16 34-7/8 Third Quarter 47-15/16 33-3/16 Fourth Quarter 42-7/16 30-9/16")
OLD = {1998: [(70, 53), (82.5625, 61.0625), (69.6875, 56.375), (74.25, 61.25)],
       1999: [(33.90625, 24.34375), (33.71875, 21.8125), (49, 32.28125), (61.875, 44.5625)],
       2000: [(57.125, 38.5), (47.3125, 34.875), (47.9375, 33.1875), (42.4375, 30.5625)]}
for yr, qs in OLD.items():
    for i, (h_, l_) in enumerate(qs, 1):
        days = quarter_days(yr, i)
        k = fx_after * (2 if yr == 1998 else 1)
        hi, lo = (max(PX[d][2] for d in days) * k, min(PX[d][2] for d in days) * k) if yr == 1998 else (max(PX[d][0] for d in days) * k, min(PX[d][1] for d in days) * k)
        if max(abs(hi / h_ - 1), abs(lo / l_ - 1)) > 0.012:
            print("price check:", yr, i, (h_, l_), round(hi, 3), round(lo, 3))
        else:
            PRICE_N += 1
print(f"price check: {PRICE_N} quarterly high and low pairs of the 10-Ks match the series as traded")

# ── selected financial data: revenues, operating income, pre-tax income, diluted EPS from continuing operations before accounting changes,
# diluted shares; five years, newest first ──
SEL = {2002: r"^2002 \| 2001\(1\) \| 2000 \| 1999 \| 1998", 2003: r"^2003 \| 2002 \| 2001\(1\) \| 2000 \| 1999", 2004: r"^2004\(1\)\(2\)\(3\) \| 2003",
       2005: r"^2005\(1\)\(2\) \| 2004", 2006: r"^2006\(1\) \| 2005\(2\) \| 2004", 2007: r"^2007\(1\) \| 2006\(2\)", 2008: r"^2008 \(1\) \| 2007 \(2\)",
       2009: r"^2009 \(1\) \| 2008 \(2\)"}


def selected(y):
    p, a = D[y], SEL[y]
    out, rows = {}, []
    dil = r"^Assuming dilution" if y <= 2006 else r"^Earnings per share"
    lab = (r"Continuing operations" if y == 2002 else r"Income before cumulative effect of change in accounting principle" if y <= 2006 else "Diluted")
    for key, l, af in (("rev", "Revenues", None), ("oi", "Operating income", None), ("eps", lab, dil),
                       ("sh", "Average common and common equivalent shares outstanding", None)):
        out[key], t = row(p, l, a, af, k=5)
        assert len(out[key]) == 5, (y, key, t)
        rows.append(t)
    out["rows"] = rows
    return out


IT = {y: selected(y) for y in SEL}
col = lambda f, y: f - y

# ── rule T over fiscal 1998-2007 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then that
# tabulates both years, as tabulated ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("dom", 1), ("ip", 1), ("revenue", 1), ("yield", 1), ("op_margin", 10))}
_r98 = S(D[2001], "Revenues $19,629,040 $18,256,945 $16,773,470 $15,872,810 $14,237,892", "15,872,810", "14,237,892")
_o98 = S(D[2001], "Operating income (1) 1,070,890 1,221,074 1,163,086 1,010,660 507,002", "1,010,660", "507,002")
SEL_FOR = {1999: 2002, 2000: 2003, 2001: 2004, 2002: 2005, 2003: 2006, 2004: 2007, 2005: 2007, 2006: 2007, 2007: 2007}
for y in range(1998, 2008):
    if y == 1998:
        s, rev, oi, rows = SID[2001], [_r98[1] / 1000, _r98[0] / 1000], [_o98[1] / 1000, _o98[0] / 1000], ["Revenues ... 15,872,810 14,237,892", "Operating income ... 1,010,660 507,002"]
    else:
        f = SEL_FOR[y]
        s, rows = SID[f], IT[f]["rows"][:2]
        rev, oi = ([IT[f][k][col(f, y - 1)], IT[f][k][col(f, y)]] for k in ("rev", "oi"))
    RT["revenue"]["raw"][str(y)] = {"source": s, "revenue_m": rev, "rows": rows[:1]}
    RT["revenue"]["values"][str(y)] = pct(*rev)
    RT["op_margin"]["raw"][str(y)] = {"source": s, "oi_m": oi, "revenue_m": rev, "rows": rows}
    RT["op_margin"]["values"][str(y)] = round((oi[1] / rev[1] - oi[0] / rev[0]) * 10000 + 0.0, 1)

# package volumes (thousands a day) and the U.S. domestic yield at FedEx Express, FedEx Ground's volume. The 10-Ks of fiscal 1999 and 2000 print
# U.S. overnight and U.S. deferred only: their sum is the U.S. domestic volume, and the yield is their volume-weighted average (the fiscal 2001
# 10-K prints fiscal 1999's total as 2,851 at $12.96, the same as the sum and the average of the fiscal 2000 10-K's lines)
VOL = {}      # y -> (source year, express [prior, cur], ip, ground, yield, rows)


def lines_two(f, ov, de, ip, gr, yo, yd):
    """overnight, deferred, IP, ground, overnight yield, deferred yield: each (snippet, current, prior)"""
    v = [S(D[f], *x) for x in (ov, de, ip, gr, yo, yd)]
    tot = [v[0][i] + v[1][i] for i in (1, 0)]
    yl = [round((v[0][i] * v[4][i] + v[1][i] * v[5][i]) / (v[0][i] + v[1][i]), 2) for i in (1, 0)]
    return f, tot, [v[2][1], v[2][0]], [v[3][1], v[3][0]], yl, [x[0] for x in (ov, de, ip, gr, yo, yd)]


VOL[1998] = lines_two(1999, ("U.S. overnight 1,957 1,886 1,809", "1,886", "1,809"), ("U.S. deferred 894 872 675", "872", "675"), ("IP 282 259 226", "259", "226"),
                      ("Average daily packages 1,385 1,326 1,067", "1,326", "1,067"), ("U.S. overnight $ 14.34 $ 14.22 $ 13.59", "14.22", "13.59"),
                      ("U.S. deferred 9.93 9.84 9.45", "9.84", "9.45"))
VOL[1999] = lines_two(2000, ("U.S. overnight 2,020 1,957 1,886", "1,957", "1,886"), ("U.S. deferred 916 894 872", "894", "872"), ("IP 319 282 259", "282", "259"),
                      ("Average daily packages 1,442 1,385 1,326", "1,385", "1,326"), ("U.S. overnight $ 14.52 $ 14.34 $ 14.22", "14.34", "14.22"),
                      ("U.S. deferred 10.31 9.93 9.84", "9.93", "9.84"))
_v = [S(D[2001], *x) for x in (("Total domestic packages 2,920 2,936 2,851", "2,936", "2,851"), ("IP 346 319 282", "319", "282"),
                               ("Average daily packages 1,520 1,442 1,385", "1,442", "1,385"), ("Domestic composite 13.69 13.21 12.96", "13.21", "12.96"))]
VOL[2000] = (2001, _v[0][::-1], _v[1][::-1], _v[2][::-1], _v[3][::-1], ["Total domestic packages 2,920 2,936 2,851", "IP 346 319 282", "Average daily packages 1,520 1,442 1,385",
                                                                    "Domestic composite 13.69 13.21 12.96"])
assert VOL[1999][1][1] == VOL[2000][1][0] and VOL[1999][4][1] == VOL[2000][4][0], "the derived fiscal 1999 total and yield equal the fiscal 2001 10-K's printed ones"


def vol_html(y, f):
    """Fiscal y against y - 1 from the fiscal-f 10-K's package statistics (three years, newest first)."""
    p, c = D[f], f - y
    a = r"^Package Statistics|^Package statistics"
    dom, t1 = row(p, r"Total U\.S\. domestic ADV|Total domestic packages", a, k=3)
    ip, t2 = row(p, r"IP(\(\d\))?", a, k=3)
    yl, t3 = row(p, r"U\.S\. domestic composite|Domestic composite", a, k=3)
    g, t4 = row(p, r"Average daily package volume(\(1\))?|Average daily packages", a, k=3)
    return f, [dom[c + 1], dom[c]], [ip[c + 1], ip[c]], [g[c + 1], g[c]], [yl[c + 1], yl[c]], [t1, t2, t4, t3]


for y, f in ((2001, 2002), (2002, 2003), (2003, 2004), (2004, 2005), (2005, 2006), (2006, 2007), (2007, 2007)):
    VOL[y] = vol_html(y, f)
for y in range(1998, 2008):
    f, ex, ip, gr, yl, rows = VOL[y]
    RT["dom"]["raw"][str(y)] = {"source": SID[f], "express_k": ex, "ground_k": gr, "rows": rows[:3] if len(rows) == 4 else rows[:4]}
    RT["dom"]["values"][str(y)] = pct(ex[0] + gr[0], ex[1] + gr[1])
    RT["ip"]["raw"][str(y)] = {"source": SID[f], "ip_k": ip, "rows": [rows[1] if len(rows) == 4 else rows[2]]}
    RT["ip"]["values"][str(y)] = pct(*ip)
    RT["yield"]["raw"][str(y)] = {"source": SID[f], "yield_usd": yl, "rows": rows[-1:] if len(rows) == 4 else rows[:2] + rows[4:]}
    RT["yield"]["values"][str(y)] = pct(*yl)

# ── EPS: diluted, continuing operations before accounting changes, at the company's figure without one-off items where a filing prints it ──
S(D[1999], "Earnings per share, excluding non-recurring items, assuming dilution (1)(2) $2.28 $1.95", "2.28", "1.95")
X9899 = ("Non-recurring items include a charge of $91 million ($54 million net of tax or $.18 per share, assuming dilution) in 1999 related to strike contingency "
         "planning, a charge of $88 million ($80 million net of tax or $.26 per share, assuming dilution) in 1998 related to the acquisition of Caliber System, Inc.,")
quote(D[1999], X9899)
REL04, REL07Q3 = "0001104659-04-017592", "0001362310-07-000308"
src("FX12", REL04, "FedEx Q4 FY04 results (8-K exhibit 99.1, the press release of June 23, 2004)", "fiscal 2004 EPS excluding business realignment costs and tax benefits")
X04 = quote(path(REL04, "EX-99.1__*.rows.txt"), "Excluding these costs and tax benefits, earnings for the full year were $3.52 per diluted share.")
src("FX13", REL07Q3, "FedEx Q3 FY07 results (8-K exhibit 99.1, the press release of March 21, 2007)", "fiscal 2006 EPS excluding the lease accounting charge")
_p073 = path(REL07Q3, "EX-99.1__*.rows.txt")
_l06, _ = next(((l, 0) for l in text(_p073)[2] if l.startswith("Non-GAAP measures | 6.70")), (None, 0))
assert _l06 == "Non-GAAP measures | 6.70 – $6.85 | 5.98 | 12% – 15%", _l06
quote(_p073, _l06)
quote(_p073, "Lease accounting charge, net of variable compensation and income taxes | (0.15)")
NORM = ("diluted EPS from continuing operations before accounting changes, each year from the latest filing that reports it, at the company's figure without one-off items "
        "where a filing prints it (the ACN rule)")
# one note per year (None: the years without one); the builder drops the notes of years outside its ten
N98 = "1998 $1.95 without the Caliber acquisition charge (GAAP $1.67; the figure includes $0.02 of discontinued operations)"
N99 = "1999 $2.28 without the strike contingency costs (GAAP $2.10), from the fiscal 1999 annual report's highlights"
N04 = "2004 $3.52 without the business realignment costs and two tax benefits (GAAP $2.76; '" + X04 + "')"
N06 = "2006 $5.98 without the lease accounting charge (GAAP $5.83), from the Q3 FY07 release's table"
N_G = "the other years GAAP: the filings list items in 2001 ($0.27 of charges), 2002 (airline compensation) and 2005 (a net $0.06) but print no EPS without them"
N07G = "2007 GAAP $6.48 (the pilot contract's $0.25 is listed, but no filing to date prints the year without it)"
N07 = "2007 $6.67 without the pilot contract's up-front costs and the Airbus A380 settlement (GAAP $6.48)"
N08 = "2008 $5.83 without the Kinko's charges (GAAP $3.60)"
N09 = "2009 $3.76 without the fourth quarter's impairment and other charges (GAAP $0.31)"

EPS_OWN = {1998: (1.95, "FX1"), 1999: (2.28, "FX1"), 2004: (3.52, "FX12"), 2006: (5.98, "FX13")}
OPER = {}          # vintage fiscal year -> company figures printed by its release


def why(y):
    """The 10-K's own words: its overview sentence and the risk factor on the economy (CYCLICAL, the CB and UPS rule)."""
    lead = quote(D[y], "FedEx Corporation (“FedEx”) provides a broad portfolio of transportation, e-commerce and business services through companies"
                 + (" that compete collectively, operate independently and manage collaboratively, under the respected FedEx brand." if y == 2007 else
                    " competing collectively, operating independently and managed collaboratively, under the respected FedEx brand."))
    c = quote(D[y], "The transportation industry is highly cyclical and especially susceptible to trends in economic activity" + ("." if y < 2009 else ", such as the current "
              "global recession."))
    return f"'{lead}' '{c}' (the FY{y} 10-K's own words: its risk factors call the industry highly cyclical, so CYCLICAL, the CB rule)"


SEGROW = {2007: ("FedEx Express segment", "FedEx Ground segment", "FedEx Freight segment", "FedEx Kinko’s segment", "Other and eliminations"),
          2008: ("FedEx Express segment", "FedEx Ground segment", "FedEx Freight segment", "FedEx Services segment", "Other and eliminations"),
          2009: ("FedEx Express segment", "FedEx Ground segment", "FedEx Freight segment", "FedEx Services segment", "Other and eliminations")}


def vintage(fy, eps_note, eps07, charges=None):
    """History vintage of the fiscal-fy 10-K. charges: (pre-tax $M, after-tax $M, EPS source, words) of the year's listed one-off charges, added back in the display-only EPS check."""
    p = D[fy]
    eps, eps_src, rev, rev_src, sh, sh_src = {}, {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        f = min(max(y + 4, 2002), fy)         # the latest 10-K whose five-year table reports the year
        rev[y], rev_src[y] = IT[f]["rev"][col(f, y)], SID[f]
        sh[y], sh_src[y] = IT[f]["sh"][col(f, y)], SID[f]
        eps[y], eps_src[y] = (EPS_OWN[y] if y in EPS_OWN else (IT[f]["eps"][col(f, y)], SID[f]))
    if eps07:
        eps[2007], eps_src[2007] = eps07
    for y, v in OPER.items():
        if y in eps:
            eps[y], eps_src[y] = v
    it, lab = IT[fy], f"FY{fy % 100:02d}"
    rv, op = it["rev"][0], it["oi"][0]
    pt, _ = row(p, r"Income before income taxes", SEL[fy], k=5)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    inc = r"^CONSOLIDATED STATEMENTS OF INCOME"
    tax, _ = row(p, r"Provision for income taxes", inc, k=3)
    CF = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"
    cfo, _ = row(p, r"Cash provided by operating activities", CF, k=3)
    cx, _ = row(p, r"Capital expenditures", CF, k=3)
    dv, _ = row(p, r"Dividends paid", CF, k=3)
    segs = []
    for name in SEGROW[fy]:
        c, t = SEGTAB[fy][name]
        segs.append([name.replace(" segment", "").replace("’", "'"), round(c[0] / 1000, 3), pct1(c[1], c[0]) if c[1] > 0 else None])
    assert abs(sum(SEGTAB[fy][n][0][0] for n in SEGROW[fy]) - rv) < 1.5, (fy, "segments add to revenues", SEGTAB[fy], rv)
    ptc, tc, cw = pt[0], tax[0], ""
    if charges:
        ptc, tc, cw = pt[0] + charges[0], tax[0] + charges[0] - charges[1], f" + the charges of ${charges[0]:,.0f}M ({charges[2]})"
    div = {2007: 0.10, 2008: 0.11, 2009: 0.11}[fy]
    dq = quote(p, {2007: "On May 25, 2007, our Board of Directors declared a dividend of $0.10 per share of common stock, an increase of $0.01 per share.",
                   2008: "On June 2, 2008, our Board of Directors declared a dividend of $0.11 per share of common stock, an increase of $0.01 per share.",
                   2009: "On June 8, 2009, our Board of Directors declared a dividend of $0.11 per share of common stock."}[fy])
    keep = lambda d: {str(y): v for y, v in sorted(d.items())}
    return {
        "published": SOURCES[SID[fy]]["published"],
        "sources": list(dict.fromkeys([SID[fy]] + sorted({*eps_src.values(), *rev_src.values(), *sh_src.values()} - {SID[fy]}, key=lambda s: -int(s[2:])))),
        "company": "FedEx Corporation", "exchange": "NYSE", "symbol": "FDX",
        "business_line": "express and ground package delivery, less-than-truckload freight, and " + ("document solutions and business services" if fy == 2007 else "office, print and support services"),
        "fy_label": lab, "fiscal_year_ends": {str(y): f"{y}-05-31" for y in eps},
        "eps_normalized": keep(eps), "eps_sources": keep(eps_src), "eps_excluded": {},
        "revenue_usd_b": {k: round(v / 1000, 3) for k, v in keep(rev).items()}, "revenue_sources": keep(rev_src),
        "diluted_shares_m": keep(sh), "shares_sources": keep(sh_src),
        "shares_note": "average common and common equivalent shares outstanding, millions (each 10-K's selected financial data)",
        "normalization": NORM, "eps_notes": [[int(n[:4]) if n[:4].isdigit() else None, n] for n in eps_note], "pe_window_start": None,
        "prev_fy_op_margin": m(op, rv), "prev_fy_op_margin_note": f"{lab} operating income ${op:,.0f}M / revenues ${rv:,.0f}M, as reported (FY{fy} 10-K)",
        "check_pretax_margin": m(ptc, rv), "check_pretax_note": f"{lab} income before income taxes ${pt[0]:,.0f}M{cw} / revenues ${rv:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(tc / ptc, 4), "tax_note": (f"{lab} provision for income taxes ${tax[0]:,.0f}M / income before income taxes ${pt[0]:,.0f}M" if not charges else
                                                     f"{lab} provision for income taxes and income before income taxes, both without the charges (${charges[0]:,.0f}M, ${charges[1]:,.0f}M "
                                                     "net of tax)") + f" (FY{fy} 10-K)",
        "prev_fy_sales_growth": pct1(it["rev"][1], rv),
        "dividend_annual": round(div * 4, 2), "dividend_note": f"${div:.2f} a quarter, ${div * 4:.2f} a year: '{dq}' (FY{fy} 10-K)",
        "fcf_label": lab, "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
        "fcf_note": f"cash provided by operating activities ${cfo[0]:,.0f}M less capital expenditures ${-cx[0]:,.0f}M (FY{fy} 10-K)",
        "cash_return_text": f"dividends paid ${-dv[0]:,.0f}M in {lab} (FY{fy} 10-K's statement of cash flows)",
        "groups": segs, "groups_basis": f"{lab} segment revenues, eliminations as their own line ({SEGSRC[fy]})",
        "margin_signal_name": "Operating margin change",
        "kind": "CYCLICAL", "kind_text": "A package and freight network whose volumes follow the economy", "why": why(fy),
    }


# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it; EPS without the
# listed items where the release prints it (the ACN rule); operating income as reported (no release prints it without the charges) ──
PR, REL = [], {}
NEXT = {1: "Q2 print (December)", 2: "Q3 print (March)", 3: "Q4 and full-year print (June)", 4: "Q1 print (September)"}
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def prt(sid, acc, fy, q, release, eps_own=None):
    p = path(acc, "EX-99.1__*.rows.txt")
    quarter = f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"FedEx {quarter} results (8-K exhibit 99.1, the press release of {release})", f"{quarter}: revenues, operating income, diluted EPS and shares, average daily "
        "package volumes at FedEx Express and FedEx Ground, the U.S. domestic package yield; the outlook")
    REL[(fy, q)] = p
    head, ex, gr, fr = r"^FEDEX CORP\. FINANCIAL HIGHLIGHTS", r"^FEDEX EXPRESS SEGMENT FINANCIAL", r"^FEDEX GROUND SEGMENT FINANCIAL", r"^FEDEX FREIGHT SEGMENT FINANCIAL"
    rv, t1 = row(p, r"Total Revenue", head, until=ex, k=2)
    oi, t2 = row(p, r"Total Operating (\(Loss\) )?Income", head, until=ex, k=2)
    eps, t3 = row(p, r"Diluted (\(Loss\) )?Earnings (\(Loss\) )?Per Share", head, until=ex, k=2)
    sh, t4 = row(p, r"Weighted Average Common and Common Equivalent Shares", head, until=ex, k=1)
    dom, t5 = row(p, r"Total U\.S\. Domestic Package", ex, r"^Average Daily Package Volume", until=r"^YIELD", k=2)
    ip, t6 = row(p, r"International Priority", ex, r"^Average Daily Package Volume", until=r"^YIELD", k=2)
    yl, t7 = row(p, r"Total U\.S\. Domestic Package", ex, r"^YIELD", until=gr, k=2)
    gv, t8 = row(p, r"Average Daily Package Volume \(000s\)|FedEx Ground", gr, r"^OPERATING STATISTICS", until=fr, k=2)
    assert gv[0] > 2500 and dom[0] > 2000 and ip[0] < 700, (quarter, t5, t6, t8)
    rows = {"revenue": t1, "operating_income": t2, "eps": t3, "shares": t4, "express_domestic": t5, "ip": t6, "yield": t7, "ground": t8}
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    f2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    own = ""
    e = list(eps)
    if eps_own:
        t9 = next(l for l in text(p)[2] if l.startswith("Non-GAAP Measure"))
        v = [num(c) for c in cells_of(t9)[1:] if NUMCELL.match(c)]
        assert v[2:4] == list(eps_own), (quarter, v)
        rows["eps_own"] = quote(p, t9)
        own, e = f" without the listed items, the release's non-GAAP measure (reported {f2(eps[0])} vs {f2(eps[1])})", list(eps_own)
    r = {"rev_m": rv[0], "rev_prior_m": rv[1], "express_k": dom[0], "express_prior_k": dom[1], "ground_k": gv[0], "ground_prior_k": gv[1], "ip_k": ip[0],
         "ip_prior_k": ip[1], "yield_usd": yl[0], "yield_prior_usd": yl[1], "oi_m": oi[0], "oi_prior_m": oi[1], "eps_q": e[0], "eps_q_prior": e[1], "dil_sh_m": sh[0]}
    mg = lambda x, n: round(x / n * 100 + 0.0, 2)
    fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    a, b = dom[0] + gv[0], dom[1] + gv[1]
    ch = {(2008, 4): " after $891M of charges the release lists", (2009, 4): " after charges in both quarters ($1,204M and, a year earlier, $891M)"}.get((fy, q), "")
    if ch:
        rows["charges"] = [row(p, r"Impairment (and other )?charges", head, until=ex, k=1)[1]]
        if (fy, q) == (2008, 4):
            quote(p, "charge of $891 million ($696 million, net of tax, or $2.22 per diluted share)")
    PR.append({"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when, "raw": r, "rows": rows,
               "sales_b": round(rv[0] / 1000, 3), "sales_pct": pct1(rv[1], rv[0]), "dom_pct": pct1(b, a), "ip_pct": pct1(ip[1], ip[0]), "yield_pct": pct1(yl[1], yl[0]),
               "opm": mg(oi[0], rv[0]), "opm_bp": round((mg(oi[0], rv[0]) - mg(oi[1], rv[1])) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0],
               "sales_note": f"revenues ${rv[0]:,.0f}M vs ${rv[1]:,.0f}M a year earlier",
               "dom_note": f"U.S. domestic packages a day {a:,.0f}K vs {b:,.0f}K (FedEx Express {dom[0]:,.0f}K vs {dom[1]:,.0f}K, FedEx Ground {gv[0]:,.0f}K vs {gv[1]:,.0f}K)",
               "ip_note": f"International Priority packages a day {ip[0]:,.0f}K vs {ip[1]:,.0f}K",
               "yield_note": f"FedEx Express U.S. domestic revenue per package ${yl[0]:.2f} vs ${yl[1]:.2f}",
               "margin_note": f"operating income {fm(oi[0])} vs {fm(oi[1])}{ch}", "eps_note": f"diluted {f2(e[0])} vs {f2(e[1])}{own}",
               "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    return p


prt("FX14", "0001362310-07-001087", 2007, 4, "June 20, 2007")
prt("FX15", "0001362310-07-002264", 2008, 1, "September 20, 2007")
prt("FX16", "0001362310-07-003460", 2008, 2, "December 20, 2007")
prt("FX17", "0001362310-08-001528", 2008, 3, "March 20, 2008")
prt("FX18", "0001362310-08-003275", 2008, 4, "June 18, 2008", eps_own=(1.45, 1.90))
prt("FX19", "0001362310-08-005222", 2009, 1, "September 18, 2008")
prt("FX20", "0001362310-08-008313", 2009, 2, "December 18, 2008")
prt("FX21", "0001362310-09-004035", 2009, 3, "March 19, 2009")
prt("FX22", "0000950123-09-014534", 2009, 4, "June 17, 2009", eps_own=(0.64, 1.45))
prt("FX23", "0000950123-09-043732", 2010, 1, "September 17, 2009")
prt("FX24", "0000950123-09-071425", 2010, 2, "December 17, 2009")
# each year-ago quarter's revenues equal that quarter's own release, and the quarters add to the year
byq = {(p["fy"], p["q"]): p for p in PR}
for (fy, q), p in byq.items():
    if (fy - 1, q) in byq:
        assert p["raw"]["rev_prior_m"] == byq[(fy - 1, q)]["raw"]["rev_m"], (fy, q)

# segment revenues of the year and the year before: the Q4 release's table (the 10-K's segments; each 10-K's MD&A prints changes only)
SEGTAB, SEGSRC = {}, {}
for fy in (2007, 2008, 2009):
    p = REL[(fy, 4)]
    SEGTAB[fy], SEGSRC[fy] = {}, f"the Q4 FY{fy % 100:02d} release's table, {SOURCES[byq[(fy, 4)]['source']]['published']}"
    for name in SEGROW[fy]:
        lab = "Other & eliminations" if name.startswith("Other") else name
        v, t = row(p, re.escape(lab), r"^FEDEX CORP\. FINANCIAL HIGHLIGHTS", r"^Revenue:", until=r"^Total Revenue", k=4)
        SEGTAB[fy][name] = (v[2:4], t)


def fy_actual(q4, fy, eps, note, charges, prior=None):
    """A Q4 release's full year, which extends the history from the release until the 10-K vintage (the NEM 2022-2026 encoding)."""
    p, h = REL[(fy, 4)], r"^FEDEX CORP\. FINANCIAL HIGHLIGHTS"
    z = r"^FEDEX EXPRESS SEGMENT FINANCIAL"
    g = lambda l: row(p, l, h, until=z, k=4)[0][2:4]
    rv, oi, pt, tx = g("Total Revenue"), g(r"Total Operating (\(Loss\) )?Income"), g(r"Pretax (\(Loss\) )?Income"), g("Provision for Income Taxes")
    sh = g("Weighted Average Common and Common Equivalent Shares")
    t = next(l for l in text(p)[2] if l.startswith("Non-GAAP Measure"))
    v = [num(c) for c in cells_of(t)[1:] if NUMCELL.match(c)]
    assert v[0] == eps and (not prior or v[1] == prior["eps"]), (fy, v)
    m, lab, s = (lambda a, b: round(a / b * 100 + 0.0, 2)), f"FY{fy % 100:02d}", q4["source"]
    pre, net = charges
    q4["fy_actual"] = {"fy": fy, "fy_label": lab, "eps": eps, "revenue_usd_b": round(rv[0] / 1000, 3), "diluted_shares_m": sh[0], "sales_growth": pct1(rv[1], rv[0]),
                       "margin": m(oi[0], rv[0]), "margin_note": f"{lab} operating income ${oi[0]:,.0f}M / revenues ${rv[0]:,.0f}M, as reported ({s}, the Q4 {lab} release)",
                       "pretax_margin": m(pt[0] + pre, rv[0]), "pretax_note": f"{lab} pre-tax income ${pt[0]:,.0f}M + the charges of ${pre:,.0f}M / revenues ${rv[0]:,.0f}M ({s})",
                       "tax_rate": round((tx[0] + pre - net) / (pt[0] + pre), 4),
                       "tax_note": f"{lab} provision for income taxes and pre-tax income, both without the charges (${pre:,.0f}M, ${net:,.0f}M net of tax; {s})", "note": note}
    if prior:
        q4["fy_actual"]["prior_eps"] = prior


X08 = quote(REL[(2008, 4)], "Excluding the above items, earnings were $5.83 per diluted share for the year compared to $6.67 per diluted share a year ago.")
X09 = quote(REL[(2009, 4)], "Excluding the impact of fourth quarter impairment and other charges from both years, earnings per share were $3.76, compared to $5.83 a year ago")
# the fiscal 2009 charges: $1,204M pre-tax (the release's income statement line); net of tax $3.45 a share on 312 million shares (the release's table)
C08, C09 = (891, 696), (1204, round(3.45 * 312))
fy_actual(byq[(2008, 4)], 2008, 5.83, f"2008 $5.83, the release's non-GAAP measure without the Kinko's charges (GAAP $3.60; '{X08}')", C08,
          {"fy": 2007, "eps": 6.67, "was": 6.48, "note": "2007 $6.67, the release's non-GAAP measure without the pilot contract's up-front costs and the Airbus A380 settlement (GAAP $6.48)"})
fy_actual(byq[(2009, 4)], 2009, 3.76, f"2009 $3.76, the release's non-GAAP measure without the fourth quarter's impairment and other charges (GAAP $0.31; '{X09}')", C09)

V = [vintage(2007, [N98, N99, N04, N06, N07G, N_G], None)]
assert IT[2008]["eps"][0] == 3.60 and IT[2009]["eps"][0] == 0.31 and IT[2007]["eps"][0] == 6.48
OPER[2008] = (5.83, "FX18")
V.append(vintage(2008, [N99, N04, N06, N07 + ", from the Q4 FY08 release", N08 + ", from the Q4 FY08 release", N_G], (6.67, "FX18"), (*C08, "the Q4 FY08 release")))
OPER[2008], OPER[2009] = (5.83, "FX22"), (3.76, "FX22")
V.append(vintage(2009, [N04, N06, N07 + ", from the Q4 FY08 release", N08 + ", from the Q4 FY09 release", N09 + ", from the Q4 FY09 release", N_G], (6.67, "FX18"), (*C09, "the Q4 FY09 release")))
assert [v["eps_normalized"]["2002"] for v in V] == [2.39] * 3 and V[0]["eps_normalized"]["2003"] == 2.74 and V[1]["eps_normalized"]["2005"] == 4.72
for v in V:
    assert len(v["eps_normalized"]) == len(v["revenue_usd_b"]) == len(v["diluted_shares_m"]) == 10

# ── EPS guides: the releases' fiscal-year range of diluted EPS; the latest range stands until a later filing states another ──
EG, QG = [], []


def eguide(fy, sid, acc, doc, s, lo, hi, title=None):
    if sid not in SOURCES:
        src(sid, acc, title, f"the FY{fy} EPS range")
    qt = quote(path(acc, "EX-99.1__*.rows.txt"), s)
    assert f"{lo:.2f}" in qt and f"{hi:.2f}" in qt, (doc, lo, hi)
    EG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quote": qt, "eps_guide": [lo, hi]})


def qguide(sid, fy, s, p=None):
    """A guide of the coming quarter only (no fiscal-year range in the release): text beside the standing figure; feeds nothing (the UPS rule)."""
    QG.append({"published": SOURCES[sid]["published"], "source": sid, "fy": fy, "doc": SOURCES[sid]["title"].split(" results")[0].replace("FedEx ", "") + " release" if "results" in SOURCES[sid]["title"]
               else SOURCES[sid]["title"], "quote": quote(p or next(REL[k] for k, x in byq.items() if x["source"] == sid), s)})


eguide(2008, "FX14", "0001362310-07-001087", "Q4 FY07 release", "FedEx expects earnings to be $1.45 to $1.60 per diluted share in the first quarter of fiscal 2008 and $7.00 to $7.40 per "
       "diluted share for the full year, assuming an improvement in the U.S. economy beginning in the late summer or early fall.", 7.00, 7.40)
eguide(2008, "FX15", "0001362310-07-002264", "Q1 FY08 release", "For the full year, the company now expects earnings of $6.70 to $7.10 per diluted share.", 6.70, 7.10)
eguide(2008, "FX16", "0001362310-07-003460", "Q2 FY08 release", "For the full year, the company expects earnings of $6.40 to $6.70 per diluted share.", 6.40, 6.70)
eguide(2009, "FX18", "0001362310-08-003275", "Q4 FY08 release", "The company is currently targeting fiscal 2009 earnings of $4.75 to $5.25 per diluted share.", 4.75, 5.25)
eguide(2009, "FX25", "0001362310-08-005074", "8-K of 2008-09-09", "For fiscal 2009, the company reaffirmed its earnings guidance of $4.75 to $5.25 per diluted share, as weaker macroeconomic "
       "conditions offset better-than-expected first quarter results.", 4.75, 5.25, title="FedEx 8-K: first quarter earnings above guidance (exhibit 99.1, the press release of September 9, 2008)")
eguide(2009, "FX19", "0001362310-08-005222", "Q1 FY09 release", "For the full year, the company reaffirms its earnings estimate of $4.75 to $5.25 per diluted share, which reflects weaker global "
       "macroeconomic conditions.", 4.75, 5.25)
eguide(2009, "FX26", "0001362310-08-007995", "8-K of 2008-12-09", "For fiscal 2009, the company has reduced its earnings guidance to $3.50 to $4.75 per diluted share from the previous guidance "
       "of $4.75 to $5.25,", 3.50, 4.75, title="FedEx 8-K: second quarter earnings and a lower full year outlook (exhibit 99.1, the press release of December 8, 2008)")
eguide(2009, "FX20", "0001362310-08-008313", "Q2 FY09 release", "FedEx reaffirms last week’s earnings estimate of $3.50 to $4.75 per diluted share for fiscal 2009, which assumes weak global "
       "macroeconomic conditions, anticipated volume gains from DHL and stable fuel prices.", 3.50, 4.75)
eguide(2010, "FX24", "0000950123-09-071425", "Q2 FY10 release", "FedEx expects earnings per share of $0.50 to $0.70 per diluted share in the third quarter, and $3.45 to $3.75 for fiscal 2010, "
       "which reflects the current market outlook for fuel prices and a continued modest recovery in the global economy.", 3.45, 3.75)
EG.sort(key=lambda g: (g["published"], g["fy"]))
qguide("FX17", 2008, "FedEx expects earnings to be $1.60 to $1.80 per diluted share in the fourth quarter compared to $1.96 a year ago.")
qguide("FX21", 2009, "FedEx expects earnings to be $0.45 to $0.70 per diluted share in the fourth quarter, excluding any one-time charges.")
qguide("FX22", 2010, "FedEx projects earnings to be $0.30 to $0.45 per diluted share in the first quarter, compared to $1.23 per diluted share a year ago.")
src("FX27", "0000950123-09-042585", "8-K of 2009-09-11 (exhibit 99.1, the press release of September 11, 2009)", "the second quarter FY10 EPS range")
qguide("FX27", 2010, "FedEx expects earnings to be $0.65 to $0.95 per diluted share in the second quarter,", path("0000950123-09-042585", "EX-99.1__*.rows.txt"))
QG[-1]["doc"] = "8-K of 2009-09-11"
qguide("FX23", 2010, "FedEx reiterates its earnings expectation of $0.65 to $0.95 per diluted share in the second quarter,")
for k in ((2008, 3), (2009, 3), (2009, 4), (2010, 1)):        # these releases state no fiscal-year figure
    lo = text(REL[k])[0].lower()
    assert "for the full year, the company" not in lo and f"for fiscal {k[0] + (k[1] == 4)}, the company" not in lo, k

# ── the dividend: each 10-K states the last declaration; the increase of June 2, 2008 came by 8-K six weeks before the 10-K ──
_a = "0001362310-08-003100"
src("FX28", _a, "FedEx 8-K: the FedEx Office name, impairment charges and the dividend (exhibit 99.1, the press release of June 2, 2008)", "the quarterly dividend of $0.11")
_dq = quote(path(_a, "EX-99.1__*.rows.txt"), "the FedEx Board of Directors declared a quarterly cash dividend of $0.11 per share on FedEx Corporation common stock, an increase of $0.01, or 10 "
            "percent, per share over the previous dividend payment.")
DIV = [{"published": SOURCES["FX28"]["published"], "quarterly": 0.11, "source": "FX28", "note": f"$0.11 a quarter, $0.44 a year: '{_dq}' (8-K of 2008-06-02)"}]
# the holding company: one Federal Express share became one FDX share on January 27, 1998 (the fiscal 1998 10-K); the fiscal 1998 figures pool both companies
quote(path("0000899243-98-001610", "10-K__1"), "automatically converted into one share of FDX common stock.")
LST = [{"symbol": "FDX", "exchange": "NYSE", "published": SOURCES["FX14"]["published"], "effective": "1998-01-27", "source": "FX14",
        "note": quote(REL[(2007, 4)], "FedEx Corporation (NYSE: FDX)")}]
_s99 = quote(D[1999], "Reflects the two-for-one stock split effected in the form of a 100% stock dividend on May 6, 1999.")
SPLITS = [{"effective": "1999-05-07", "ratio": 2, "published": SOURCES["FX1"]["published"], "source": "FX1", "note": _s99 + " Every per-share figure of this sheet was printed after it."}]


def thresholds(k):
    unit, v = RT[k]["unit"], sorted(RT[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(v[0] + (v[0] - med)), r(v[0]), r(med), r(v[-1]))))


for k in RT:
    assert sorted(RT[k]["values"]) == [str(y) for y in range(1998, 2008)], k
    RT[k]["thresholds"] = thresholds(k)
facts = {
    "_doc": "Point-in-time fact sheet for FDX retrospectives (retro/build_fdx.py): FedEx Corporation (NYSE: FDX). Generated by retro/generators/fdx/gen_fdx.py from the filings; every value "
            "carries a source and its publication date (the acceptance-time rule). Read retro/README.md, 'FDX', before editing.",
    "ticker": "FDX", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))), "history_vintages": V, "prints": PR, "guides": [], "eps_guides": EG,
    "quarter_guides": QG, "dividends": DIV, "events": [], "company_names": [], "listings": LST, "splits": SPLITS, "rule_t": RT,
    "price_basis": "Yahoo FDX, brought to the share basis of the day by the builder; the 2-for-1 split of May 1999 precedes every per-share figure of this sheet",
}
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "FDX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_fdx.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PR)} prints, {len(EG)} EPS guides, {len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for k in RT:
    print(k, RT[k]["values"], RT[k]["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["dom_pct"], p["ip_pct"], p["yield_pct"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"])
for v in V:
    print(v["published"], v["eps_normalized"], v["check_pretax_margin"], v["tax_rate"], v["groups"])
