#!/usr/bin/env python3
"""
Generate retro/facts/DIS.json (The Walt Disney Company, NYSE: DIS, CIK 1001039) from the company's SEC filings (retro/README.md, "DIS").

    python3 retro/tools/edgar.py index 1001039 DIR
    python3 retro/tools/edgar.py fetch 1001039 DIR --from 1999-12-01 --to 2009-12-31 --forms 10-K
    python3 retro/tools/edgar.py fetch 1001039 DIR --from 2001-11-01 --to 2001-11-30 --forms 8-K
    python3 retro/tools/edgar.py fetch 1001039 DIR --from 2007-02-01 --to 2009-12-31 --forms 8-K 8-K/A 10-Q
    python3 -I retro/generators/dis/gen_dis.py DIR          # -> retro/facts/DIS.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing, and every quotation is asserted word for word. The generator asserts: the
segments add to revenue and to segment operating income in every table used; each year-ago quarter's revenue equals that quarter's own release;
the quarters add to the year; each full year agrees between the release and the 10-K; and the quarterly high and low prices of the 10-Ks
equal Yahoo's as traded.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.
EDGAR gives no time before May 2002. Every release of the range was accepted minutes after the close.

Share basis. The last split, 3-for-1, took effect in July 1998, before the first filing used here, so no per-share figure is converted. Yahoo also
books 10000:9865 on 2007-06-13, the distribution of the ABC Radio business: a distribution, not a split. The builder undoes it for the days before.

Extending: append the later filings to SRC, PRINTS, TEN_K and VINTAGES and keep every earlier entry as it is.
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

OUT = os.path.join(ROOT, "retro", "facts", "DIS.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "").replace("\xa0", " ")).strip()

# ── sources: accession, folder, document pattern, title, what it supports ──
SRC = {
    "DI1": ("0000898430-99-004582", "tenk", "10-K__1", "FY1999 Form 10-K", "rule T's 1998 changes"),
    "DI2": ("0000898430-00-003895", "tenk", "10-K__0001.txt", "FY2000 Form 10-K", "1998 diluted shares; rule T's 1999 changes"),
    "DI3": ("0000912057-01-538491", "eightk", "EX-99.(A)__*.rows.txt", "Q4 and full-year fiscal 2001 results (8-K)", "2000 and 2001 diluted EPS excluding restructuring and impairment charges and gains on the sale of businesses"),
    "DI4": ("0000898430-01-503823", "tenk", "10-K__d10k.txt", "FY2001 Form 10-K", "1999 diluted shares; rule T's 2000 changes"),
    "DI5": ("0000950148-02-002854", "tenk", "10-K__*.rows.txt", "FY2002 Form 10-K", "1998 revenue and EPS, 2000 diluted shares, 2002 EPS excluding an investment gain and a gain on a sale; rule T's 2001 changes"),
    "DI6": ("0000950148-03-002883", "tenk", "10-K__*.rows.txt", "FY2003 Form 10-K", "1999 revenue and EPS, 2001 diluted shares; rule T's 2002 changes"),
    "DI7": ("0000950129-04-009716", "tenk", "10-K__*.rows.txt", "FY2004 Form 10-K", "2000 revenue and EPS, 2002 diluted shares; rule T's 2003 changes"),
    "DI8": ("0000950148-05-000128", "tenk", "10-K__*.rows.txt", "FY2005 Form 10-K", "2001 revenue and EPS, 2003 diluted shares; the fiscal calendar; rule T's 2004 changes"),
    "DI9": ("0001193125-06-241109", "tenk", "10-K__*.rows.txt", "FY2006 Form 10-K", "2002 revenue and EPS, 2004 diluted shares; rule T's 2005 changes"),
    "DI10": ("0001001039-07-000155", "eightk", "EX-99.1__*.rows.txt", "completion of the ABC Radio merger (8-K)", "the distribution of the ABC Radio business"),
    "DI11": ("0001193125-07-168082", "eightk", "EX-99.1__*.rows.txt", "Q3 fiscal 2007 results (8-K)", "the Q3 fiscal 2007 print"),
    "DI12": ("0001193125-07-240323", "eightk", "EX-99.1__*.rows.txt", "Q4 and full-year fiscal 2007 results (8-K)", "the Q4 fiscal 2007 print; 2006 and 2007 EPS excluding certain items"),
    "DI13": ("0001193125-07-252227", "tenk", "10-K__*.rows.txt", "FY2007 Form 10-K", "the FY2007 history vintage: 2003-2007; rule T's 2006 and 2007 changes; the business sentences; the $0.31 dividend"),
    "DI14": ("0001193125-08-020428", "eightk", "EX-99.1__*.rows.txt", "Q1 fiscal 2008 results (8-K)", "the Q1 fiscal 2008 print"),
    "DI15": ("0001193125-08-020570", "tenq", "10-Q__*.rows.txt", "Q1 fiscal 2008 Form 10-Q", "the $0.35 dividend"),
    "DI16": ("0001193125-08-104071", "eightk", "EX-99.1__*.rows.txt", "Q2 fiscal 2008 results (8-K)", "the Q2 fiscal 2008 print"),
    "DI17": ("0001193125-08-161367", "eightk", "EX-99.1__*.rows.txt", "Q3 fiscal 2008 results (8-K)", "the Q3 fiscal 2008 print"),
    "DI18": ("0001193125-08-227930", "eightk", "EX-99.1__*.rows.txt", "Q4 and full-year fiscal 2008 results (8-K)", "the Q4 fiscal 2008 print and the fiscal 2008 figures"),
    "DI19": ("0001193125-08-240242", "tenk", "10-K__*.rows.txt", "FY2008 Form 10-K", "the FY2008 history vintage: 2004-2008; the business sentences"),
    "DI20": ("0001193125-09-017564", "eightk", "EX-99.1__*.rows.txt", "Q1 fiscal 2009 results (8-K)", "the Q1 fiscal 2009 print"),
    "DI21": ("0001193125-09-017684", "eightk", "EX-99__*.rows.txt", "updates to the FY2008 Form 10-K for the Interactive Media segment (8-K)", "fiscal 2008 revenue by the five segments; the business sentences"),
    "DI22": ("0001193125-09-017678", "tenq", "10-Q__*.rows.txt", "Q1 fiscal 2009 Form 10-Q", "the $0.35 dividend for fiscal 2008"),
    "DI23": ("0001193125-09-099902", "eightk", "EX-99.1__*.rows.txt", "Q2 fiscal 2009 results (8-K)", "the Q2 fiscal 2009 print"),
    "DI24": ("0001193125-09-159540", "eightk", "EX-99.1__*.rows.txt", "Q3 fiscal 2009 results (8-K)", "the Q3 fiscal 2009 print"),
    "DI25": ("0001193125-09-232806", "eightk", "EX-99.1__*.rows.txt", "Q4 and full-year fiscal 2009 results (8-K)", "the Q4 fiscal 2009 print and the fiscal 2009 figures; 2008 EPS excluding certain items as restated"),
    "DI26": ("0001193125-09-245848", "tenk", "10-K__*.rows.txt", "FY2009 Form 10-K", "the FY2009 history vintage: 2005-2009; the business sentences"),
    "DI27": ("0001193125-07-022585", "tenq", "10-Q__*.rows.txt", "Q1 fiscal 2007 Form 10-Q", "the average price paid for shares in November 2006 (the price basis)"),
    "DI28": ("0001193125-07-106209", "tenq", "10-Q__*.rows.txt", "Q2 fiscal 2007 Form 10-Q", "the average price paid for shares in February 2007 (the price basis)"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder, pat = SRC[sid][:3]
    fs = glob.glob(os.path.join(glob.escape(os.path.join(DIR, folder, acc)), pat))
    assert len(fs) == 1, (sid, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = c.replace("$", "").replace(",", "").strip()
    if c in ("-", "–", "—", "−", "--"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)", c)
    return -float(m[1]) if m else float(c)


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*\)?", c) is not None or c in ("-", "–", "—", "−")


def cells(line):
    """A row's label and its figures; the 'change' cells ('7%', 'nm', '(1 | )%') are left out."""
    r = [norm(c) for c in line.split(" | ")]
    return r[0], [num(c) for i, c in enumerate(r[1:], 1) if is_num(c) and not (i + 1 < len(r) and r[i + 1].startswith(")%"))]


def sec(sid, start, nth=0, end=None):
    """The rows from the nth one matching 'start' (to the first later one matching 'end')."""
    load(sid)
    hits = [i for i, l in enumerate(ROWS[sid]) if re.search(start, norm(l))]
    assert hits and (nth < 0 or len(hits) > nth), (sid, start, len(hits))
    a = hits[nth]
    b = next((i for i in range(a + 1, len(ROWS[sid])) if end and re.search(end, norm(ROWS[sid][i]))), len(ROWS[sid]))
    return sid, a, b


def row(s, label, n, after=None):
    """The figures of the first row in the section whose label matches and that holds at least n, after the row matching 'after'."""
    sid, a, b = s
    on = after is None
    for line in ROWS[sid][a:b]:
        if not on:
            on = re.search(after, norm(line)) is not None
            continue
        lab, v = cells(line)
        if re.fullmatch(label, lab) and len(v) >= n:
            need(sid, line)
            return v
    raise SystemExit(f"{sid}: no row {label!r} with {n} figures after {after!r}")


def trow(s, label, n):
    """The same in a plain-text filing: the figures after the label on its line."""
    sid, a, b = s
    for line in ROWS[sid][a:b]:
        m = re.match(rf"\s*(?:{label})(?=[\s$(])", line)
        if m:
            v = re.findall(r"\(\s*[\d,.]+\s*\)|[\d,]*\.?\d+", line[m.end():])
            if len(v) >= n:
                need(sid, line)
                return [num(x) for x in v]
    raise SystemExit(f"{sid}: no line {label!r}")


def prices():
    c = retro_tool.chart("DIS")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): (v["numerator"], v["denominator"]) for v in c["events"]["splits"].values()}
    assert sp == {"1992-05-18": (4.0, 1.0), "1998-07-10": (3.0, 1.0), "2007-06-13": (10000.0, 9865.0)}, sp
    f = 10000 / 9865
    return {day(t): tuple(q[k][i] * (f if day(t) < "2007-06-13" else 1) for k in ("high", "low", "close"))
            for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (acc, folder, _, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):          # before May 2002 EDGAR gives the filing date only
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"The Walt Disney Company, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/1001039/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/1001039/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
FYL = lambda y: f"FY{y % 100:02d}"

# ── the 10-Ks: five years of revenue and diluted EPS (continuing operations, before accounting changes), three years of shares ──
TEN_K = {"DI5": 2002, "DI6": 2003, "DI7": 2004, "DI8": 2005, "DI9": 2006, "DI13": 2007, "DI19": 2008, "DI26": 2009}
FIVE, SH = {}, {}
for sid, last in TEN_K.items():
    s = sec(sid, r"(?i)^ITEM 6\. ?(\| )?Selected Financial Data$", -1, r"(?i)^ITEM 7\.")
    rev, eps = row(s, "Revenues", 5), row(s, "Diluted", 5)
    FIVE[sid] = {last - i: (rev[i], eps[i]) for i in range(5)}
    sh = row(sec(sid, r"(?i)^CONSOLIDATED STATEMENTS OF INCOME", -1), "Diluted", 3, r"(?i)^(Weighted average|Average) number of common")
    SH[sid] = {last - i: sh[i] for i in range(3)}
for sid, last, vals in (("DI2", 2000, (2103, 2083, 2079)), ("DI4", 2001, (2100, 2103, 2083))):
    line = next(l for l in ROWS[load(sid)] if re.match(r"\s*Diluted\s", l) and re.findall(r"\d,\d{3}", l) == [f"{x:,}" for x in vals])      # the consolidated statement's average diluted shares
    v = trow((sid, ROWS[sid].index(line), len(ROWS[sid])), "Diluted", 3)[:3]
    SH[sid] = {last - i: v[i] for i in range(3)}

# ── the company's own EPS without one-off items ──
f01 = row(sec("DI3", "^The following table provides a reconciliation of as-reported income"),
          "As-reported earnings per share before the cumulative effect of accounting changes, excluding restructuring and impairment charges and gain on the sale of businesses", 4)
f02 = row(sec("DI5", "^The following table provides a reconciliation of as-reported diluted earnings per share"),
          "Pro forma diluted earnings per share before the cumulative effect of accounting changes, excluding investment gain in fiscal 2002 and restructuring and impairment charges and gain on the sale of businesses", 2)
b02 = row(sec("DI5", "^The following table provides a reconciliation of as-reported diluted earnings per share"), "Pro forma diluted earnings per share before the cumulative effect of accounting changes", 2)
assert b02[0] == 0.60 == FIVE["DI5"][2002][1], "the 2002 pro forma figure starts from the reported one: it removes the two gains alone"
f07 = row(sec("DI12", "^EPS Reconciliation"), r"Diluted EPS excluding certain items \(2\)", 4)
f08 = row(sec("DI18", "^Earnings per share excluding certain items"), r"Diluted EPS excluding certain items \(2\)", 4)
f09 = row(sec("DI25", "^Earnings per share excluding certain items"), "Diluted EPS excluding certain items", 4)
assert (f01[2:4], f02[0], f07[:2], f08[:2], f09[:2]) == ([0.63, 0.56], 0.53, [1.92, 1.55], [2.27, 1.92], [1.82, 2.28])
B1 = "as reported, excluding restructuring and impairment charges and gains on the sale of businesses"
B2 = "excluding an investment gain and a gain on the sale of a business"
B3 = "excluding certain items, as the company lists them"
CO = {2000: [("DI3", 0.56, B1)], 2001: [("DI3", 0.63, B1)], 2002: [("DI5", 0.53, B2)], 2006: [("DI12", 1.55, B3)], 2007: [("DI18", 1.92, B3), ("DI12", 1.92, B3)],
      2008: [("DI25", 2.28, B3), ("DI18", 2.27, B3)], 2009: [("DI25", 1.82, B3)]}     # newest release first
need("DI8", "The diluted earnings per share impact of these charges was ($0.52).")
need("DI8", "The 2001 results include restructuring and impairment charges totaling $1.5 billion pre-tax.")
# the one-off test (r2) of the years kept as reported: the net per-share effect of the items the filings list, against EPS without them
ONE_OFF = {"1998": ("DI5", -0.03, "restructuring and impairment charges", "The diluted earnings per Disney share impact of the charges was $0.03."),
           "1999": ("DI2", -0.03, "a gain of $0.10, a loss of $(0.09) at Infoseek and restructuring charges of $(0.04)", "were $0.10, ($0.09) and ($0.04), respectively."),
           "2003": ("DI13", -0.01, "tax matters and a write-off of leveraged leases", "which together resulted in a net unfavorable impact of $0.01 per diluted share."),
           "2004": ("DI13", 0.04, "tax matters less restructuring and impairment charges", "which resulted in a net benefit of $0.04 per diluted share."),
           "2005": ("DI13", 0.04, "tax matters, gains and write-offs", "These items collectively resulted in a net benefit of $0.04 per diluted share.")}
for y, (k, item, _, q_) in ONE_OFF.items():
    need(k, q_)
    e = next(FIVE[s][int(y)][1] for s in ("DI13", "DI9", "DI8", "DI7", "DI6", "DI5") if int(y) in FIVE[s])
    assert 0.5 < e / (e - item) < 2, (y, e, item)
assert 0.11 / 0.63 < 0.5, "2001 as reported fails the test; the company's own figure without the charges stands in"


def history(tenks, when):
    """The ten fiscal years to the latest one of the newest 10-K, each from the newest filing public on 'when' that reports it; tenks newest first."""
    last = TEN_K[tenks[0]]
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(last - 9, last + 1):
        k = next(s for s in tenks if y in FIVE.get(s, {}))
        rv, g = FIVE[k][y]
        ks = next(s for s in tenks if y in SH[s])
        rev[str(y)], sh[str(y)], ds[str(y)] = r4(rv / 1000), SH[ks][y], {"printed_m": SH[ks][y], "source": ks}
        c = next((c for c in CO.get(y, []) if pub(c[0]) <= when), None)
        eps[str(y)] = c[1] if c else g
        de[str(y)] = {"printed": eps[str(y)], "source": c[0] if c else k, "gaap": g, "gaap_source": k, "basis": c[2] if c else "GAAP"}
        src += [k, ks] + ([c[0]] if c else [])
    return eps, rev, sh, de, ds, [tenks[0]] + sorted(set(src) - {tenks[0]}, key=lambda s: int(s[2:]), reverse=True)


# ── segments ──
NAMES4 = ["Media Networks", "Parks and Resorts", "Studio Entertainment", "Consumer Products"]
NAMES5 = NAMES4 + ["Interactive Media"]


def seg_table(sid, a, b, names, n):
    """The rows of the named segments between two rows, each with n figures or more; Studio and Consumer Products may give theirs on an unlabelled total row."""
    out, cur = {}, None
    for line in ROWS[sid][a:b]:
        lab, v = cells(line)
        full = [norm(c) for c in line.split(" | ")]
        if lab in names and lab not in out:
            cur = lab
            if len(v) >= n:
                out[lab] = v
                need(sid, line)
        elif cur and cur not in out and is_num(full[0]) and len(v) + 1 >= n:
            out[cur] = [num(full[0])] + v
            need(sid, line)
    assert list(out) == names, (sid, a, list(out))
    return out


# rule T: annual changes, fiscal 1998-2007, each from the newest 10-K public on 2008-01-04 that reports both years
ANN = {}
T_OLD = {"DI1": (1999, r"^Business Segments\s+1999 1998 1997", ("Media Networks", "Theme Parks and Resorts"), "Corporate and other activities"),
         "DI2": (2000, r"^Business Segments\s+2000 1999 1998", ("Media Networks", "Parks & Resorts"), "Corporate and other activities"),
         "DI4": (2001, r"^Business Segments\s+2001 2000 1999", ("Media Networks", "Parks & Resorts"), "Corporate and unallocated shared expenses")}
for sid, (last, start, (med, parks), corp) in T_OLD.items():
    s = sec(sid, start, 0)
    i_op = next(i for i in range(s[1], len(ROWS[sid])) if re.match(r"\s*(Operating income|Segment operating income)\s*$", ROWS[sid][i]))
    i_end = next(i for i in range(i_op, len(ROWS[sid])) if re.match(r"\s*(Amortization of intangible assets|Total segment operating income)\s", ROWS[sid][i]))
    R_, O_ = (sid, s[1], i_op), (sid, i_op, i_end)
    tot = trow(R_, "Total [Cc]onsolidated [Rr]evenues", 3)
    m_, p_ = trow(R_, med, 3), trow(R_, parks, 3)
    ops = {}
    for line in ROWS[sid][i_op + 1:i_end]:
        m = re.match(r"\s*([A-Z][A-Za-z& ]+?)\s{2,}", line)
        if m:
            ops[m[1]] = trow(O_, re.escape(m[1]), 3)[:3]
    assert len(ops) in (4, 5), (sid, ops)
    c_ = trow((sid, 0, len(ROWS[sid])) if sid != "DI4" else (sid, i_end, len(ROWS[sid])), corp, 3)
    ANN[sid] = {last - i: dict(rev=tot[i], media=m_[i], parks=p_[i], seg=sum(v[i] for v in ops.values()), corp=c_[i]) for i in range(3)}
    if sid == "DI4":
        assert trow((sid, i_end, i_end + 2), "Total segment operating income", 3)[:3] == [ANN[sid][last - i]["seg"] for i in range(3)]
for sid in ("DI5", "DI6", "DI7", "DI8", "DI9", "DI13", "DI19", "DI26"):
    last = TEN_K[sid]
    names = NAMES5 if sid == "DI26" else NAMES4
    e = sec(sid, r"^Total consolidated revenues \|", -1)[1]
    a = max(i for i in range(e) if norm(ROWS[sid][i]).startswith("Media Networks |"))
    rv = seg_table(sid, a, e, names, 3)
    tot = row((sid, e, e + 1), "Total consolidated revenues", 3)
    o = next(i for i in range(e, len(ROWS[sid])) if norm(ROWS[sid][i]).startswith("Media Networks |"))
    ops = seg_table(sid, o, o + 8, names, 3)
    ts = row((sid, o, o + 12), "Total segment operating income", 3)
    co = row((sid, o, o + 20), "Corporate and unallocated shared expenses", 3)
    assert all(sum(v[i] for v in rv.values()) == tot[i] and sum(v[i] for v in ops.values()) == ts[i] for i in range(3)), (sid, "segments")
    ANN[sid] = {last - i: dict(rev=tot[i], media=rv["Media Networks"][i], parks=rv["Parks and Resorts"][i], seg=ts[i], corp=co[i], groups={n: v[i] for n, v in rv.items()}) for i in range(3)}
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("media_rev", 1), ("parks_rev", 1), ("revenue", 1), ("seg_margin", 10), ("op_margin", 10))}
PAIR = {1998: "DI1", 1999: "DI2", 2000: "DI4", 2001: "DI5", 2002: "DI6", 2003: "DI7", 2004: "DI8", 2005: "DI9", 2006: "DI13", 2007: "DI13"}
for y, sid in PAIR.items():
    p, q = ANN[sid][y - 1], ANN[sid][y]
    for k, f in (("media_rev", "media"), ("parks_rev", "parks"), ("revenue", "rev")):
        RT[k]["raw"][str(y)] = {"source": sid, "x": [p[f], q[f]]}
    RT["seg_margin"]["raw"][str(y)] = {"source": sid, "x": [p["seg"], q["seg"]], "s": [p["rev"], q["rev"]]}
    RT["op_margin"]["raw"][str(y)] = {"source": sid, "x": [p["seg"] + p["corp"], q["seg"] + q["corp"]], "s": [p["rev"], q["rev"]], "corporate": [p["corp"], q["corp"]]}
for t in RT.values():
    for y, r in t["raw"].items():
        x = r["x"]
        t["values"][y] = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── prints ──
OUTLOOK = {   # one sentence of the release on the business, word for word
    "DI11": "“We’ve again achieved strong results by focusing on doing what we do best; building high-quality creative franchises across multiple platforms and multiple markets,”",
    "DI12": "“We believe our strong brands, combined with high-quality creative content and our ability to promote and distribute that content across multiple businesses and platforms, gives us a unique ability to continue delivering growth and value to our shareholders.”",
    "DI14": "“These results once again highlight the quality of our content and our unique ability to leverage it across our many businesses and territories.”",
    "DI16": "“This performance demonstrates how The Disney Difference gives us a critical and sustainable market advantage.",
    "DI17": "“We’ve had another solid quarter at The Walt Disney Company, further illustrating our creative momentum, the competitive strength of our brands and our ability to cohesively manage a great collection of assets to maximize shareholder value,”",
    "DI18": "“This is clearly a difficult and unpredictable time and while our businesses aren’t immune, the strength of our assets, brands, and management team positions us well for the long term.”",
    "DI20": "“We faced a challenging first quarter with many of our businesses impacted to various degrees by the economic downturn,”",
    "DI23": "“We had a difficult second quarter due to the weak economy and other factors,”",
    "DI24": "“While a tough global economy impacted our performance in the quarter, we remain encouraged by the relative strength of our business,”",
    "DI25": "“Although last year was a difficult one due in part to the weak global economy, I’m pleased with the way our businesses have responded to the downturn,”"}
OUTLOOK["DI12"] = OUTLOOK["DI12"][1:]
BUY = {"DI11": "During the first nine months of fiscal 2007, the Company repurchased 151 million shares for $5.2 billion, of which 55 million shares were purchased for $1.9 billion in the third quarter.",
       "DI12": "During the year ended September 29, 2007, the Company repurchased 202 million shares for $6.9 billion, of which 51 million shares were purchased for $1.7 billion in the fourth quarter.",
       "DI14": "During the first quarter of fiscal 2008, the Company repurchased 31 million shares for $1.0 billion.",
       "DI16": "During the first six months of fiscal 2008, the Company repurchased 61 million shares for $2.0 billion, of which 30 million shares were purchased for $0.9 billion in the second quarter.",
       "DI17": "During the first nine months of fiscal 2008, the Company repurchased 93 million shares for approximately $3.0 billion, of which 32 million shares were purchased for $1.0 billion in the third quarter.",
       "DI18": "During the year ended September 27, 2008, the Company repurchased 139 million shares for approximately $4.5 billion, of which 46 million shares were purchased for $1.5 billion in the fourth quarter."}
# the quarter's EPS and the year-ago one without the items the release lists, where the release prints them for the quarter; else continuing operations as reported
EXCL = {"DI12": (0.42, 0.36, sec("DI12", "^EPS Reconciliation"), r"Diluted EPS excluding certain items \(2\)", 2), "DI14": (0.63, 0.49, sec("DI14", "^Diluted EPS \\|"), r"Diluted EPS excluding certain items ?\(1\)", 0),
        "DI18": (0.43, 0.42, sec("DI18", "^Earnings per share excluding certain items"), r"Diluted EPS excluding certain items \(2\)", 2),
        "DI23": (0.43, 0.58, sec("DI23", "^Diluted EPS as reported"), r"Diluted EPS excluding certain items \(2\)", 0), "DI24": (0.52, 0.62, sec("DI24", "^Diluted EPS as reported"), "Diluted EPS excluding certain items", 0),
        "DI25": (0.46, 0.44, sec("DI25", "^Diluted EPS as reported"), "Diluted EPS excluding certain items", 2)}
ITEMS = {"DI11": "EPS from continuing operations as reported", "DI12": "EPS excludes a $0.02 benefit from prior-year tax matters", "DI14": "EPS excluding certain items; the year-ago quarter's gains on E! Entertainment and Us Weekly are out",
         "DI16": "EPS from continuing operations as reported", "DI17": "EPS from continuing operations as reported, $0.04 of gains and tax benefits in it: the release prints EPS excluding certain items for the nine months only ($1.83 against $1.50)",
         "DI18": "EPS excludes a bad debt charge for a receivable from Lehman Brothers", "DI20": "EPS as reported, a $0.04 gain on the sale of an investment in two pay television services in Latin America in it: the release prints no EPS without it", "DI23": "EPS excludes $0.10 of restructuring and impairment charges",
         "DI24": "EPS excludes $0.01 of restructuring and impairment charges", "DI25": "EPS excludes a gain on the merger of Lifetime and A&E and restructuring and impairment charges; the quarter has one week more than the year-ago one"}
QUOTES = {"DI12": ["EPS for the quarter also benefited by $0.02 per share from adjustments related to prior-year income tax matters."], "DI14": ["gains on sales of our interests in E! Entertainment and Us Weekly"],
          "DI17": ["Diluted EPS excluding certain items | 1.83 | 1.50", "Collectively, these items totaled $0.04 per share."], "DI18": ["a fourth quarter bad debt charge for a receivable from Lehman Brothers"],
          "DI20": ["EPS for the current quarter included a gain on the sale of our investment in two pay television services in Latin America, which resulted in a benefit of $0.04 per share."],
          "DI23": ["Diluted earnings per share (EPS) for the second quarter were $0.33 including restructuring and impairment charges which had a $0.10 per share impact on EPS."],
          "DI24": ["EPS for the current quarter included $0.01 of restructuring and impairment charges"],
          "DI25": ["Fiscal 2009 results for the full year and fourth quarter include the benefit from one additional week of operations compared to the prior-year periods due to our fiscal period end.",
                   "included the gain related to the Lifetime/A&E transaction and restructuring and impairment charges, which together resulted in a net benefit of $0.01"]}
PRINTS = [("Q3 FY07", "DI11", "June 30, 2007"), ("Q4 FY07", "DI12", "September 29, 2007"), ("Q1 FY08", "DI14", "December 29, 2007"), ("Q2 FY08", "DI16", "March 29, 2008"), ("Q3 FY08", "DI17", "June 28, 2008"),
          ("Q4 FY08", "DI18", "September 27, 2008"), ("Q1 FY09", "DI20", "December 27, 2008"), ("Q2 FY09", "DI23", "March 28, 2009"), ("Q3 FY09", "DI24", "June 27, 2009"), ("Q4 FY09", "DI25", "October 3, 2009")]
SPAN = {1: "the quarter", 2: "the first six months", 3: "the first nine months", 4: "the year"}
out, by = [], {}
for qn, sid, end in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    need(sid, end)
    names = NAMES5 if (fy, q) >= (2009, 1) else NAMES4
    i = 2 if q == 4 else 0                       # a Q4 release puts the year first, then the quarter
    w = 2 if q == 1 else 4
    s = sec(sid, "^SEGMENT RESULTS$")[1]
    a = next(j for j in range(s, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Media Networks |"))
    o = next(j for j in range(a, len(ROWS[sid])) if norm(ROWS[sid][j]).startswith("Segment operating income"))
    rv, op = seg_table(sid, a, o, names, w), seg_table(sid, o + 1, o + 8, names, w)
    rec = sec(sid, r"^Aggregate segment operating income ?[–—]")
    so, co = row(rec, "Segment operating income", w), row(rec, "Corporate and unallocated shared expenses", w)
    tr = row(sec(sid, "^Revenues \\|"), "Revenues", w)
    assert all(sum(v[j] for v in rv.values()) == tr[j] and sum(v[j] for v in op.values()) == so[j] for j in range(w)), (sid, "segments")
    raw = {"rev_m": tr[i], "rev_prior_m": tr[i + 1], "media_m": rv["Media Networks"][i], "media_prior_m": rv["Media Networks"][i + 1], "parks_m": rv["Parks and Resorts"][i], "parks_prior_m": rv["Parks and Resorts"][i + 1],
           "seg_m": so[i], "seg_prior_m": so[i + 1], "corp_m": -co[i], "corp_prior_m": -co[i + 1]}
    ge = row(sec(sid, "^Revenues \\|"), r"Diluted EPS from continuing operations(?: ?\(2\))?" if fy < 2009 else r"Diluted EPS(?: \(2\))?", w)[i:i + 2]
    e = tuple(ge)
    if sid in EXCL:
        a1, a2, s_, lab, j = EXCL[sid]
        v = row(s_, lab, 2)
        assert v[j:j + 2] == [a1, a2], (sid, v)
        e = (a1, a2)
    sh = row(sec(sid, r"(?i)^(Weighted average|Average) number of common", -1), "Diluted", w)[i]
    m = lambda x, r: x / r * 100
    S0, S1 = m(raw["seg_m"], raw["rev_m"]), m(raw["seg_prior_m"], raw["rev_prior_m"])
    O0, O1 = m(raw["seg_m"] - raw["corp_m"], raw["rev_m"]), m(raw["seg_prior_m"] - raw["corp_prior_m"], raw["rev_prior_m"])
    nb = row(sec(sid, "^Total borrowings and net borrowings are detailed below"), r"Net borrowings ?\(1\)", 2)[0]
    cx = row(sec(sid, "^Cash provided by"), r"Investments in parks, resorts and ?other property", 2)
    for k in QUOTES.get(sid, []) + [OUTLOOK[sid]] + ([BUY[sid]] if sid in BUY else []):
        need(sid, k)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct(raw["rev_prior_m"], raw["rev_m"]), "media_pct": pct(raw["media_prior_m"], raw["media_m"]), "parks_pct": pct(raw["parks_prior_m"], raw["parks_m"]),
         "seg_margin": round(S0, 2), "seg_margin_bp": round((S0 - S1) * 100 + 0.0, 1), "op_margin": round(O0, 2), "op_margin_bp": round((O0 - O1) * 100 + 0.0, 1),
         "eps_q": e[0], "eps_q_prior": e[1], "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": ITEMS[sid],
         "segments_note": "; ".join(f"{n} revenue {pct(rv[n][i + 1], rv[n][i]):+.1f}%, operating income {'$(' + format(-op[n][i], ',.0f') + 'M)' if op[n][i] < 0 else '$' + format(op[n][i], ',.0f') + 'M'} "
                                    f"vs {'$(' + format(-op[n][i + 1], ',.0f') + 'M)' if op[n][i + 1] < 0 else '$' + format(op[n][i + 1], ',.0f') + 'M'}" for n in names),
         "diluted_shares_m": sh, "net_debt_m": nb, "net_debt_date": end, "capex_note": f"${abs(cx[0]):,.0f}M in {SPAN[q]} against ${abs(cx[1]):,.0f}M a year earlier",
         "outlook": OUTLOOK[sid], "buyback_quote": BUY.get(sid, ""), "next_print": f"Q{q % 4 + 1} {FYL(fy + (q == 4))} results (the next quarterly release)"}
    if sid not in BUY:                           # no sentence on repurchases: the cash flow statement's row
        rp = row(sec(sid, r"^Repurchases of common stock \|"), "Repurchases of common stock", 2)
        p["buyback_note"] = f"${abs(rp[0]):,.0f}M of common stock repurchased in {SPAN[q]} against ${abs(rp[1]):,.0f}M a year earlier"
    ago = by.get(f"Q{q} {FYL(fy - 1)}")
    assert not ago or (ago["raw"]["rev_m"] == raw["rev_prior_m"] and ago["eps_gaap"] == ge[1]), (qn, "year-ago")
    if q == 4:
        ytd = [x for x in out if x["fy"] == fy]
        assert len(ytd) < 3 or sum(x["raw"]["rev_m"] for x in ytd) + raw["rev_m"] == tr[0], (qn, "the quarters")
        st = sec(sid, r"^CONSOLIDATED STATEMENTS OF INCOME", 0)
        pt = row(st, r"Income (?:from continuing operations )?before income taxes and minority interests", 4)
        ni = row(st, "Net income" if fy >= 2009 else "Income from continuing operations", 4)
        co_ = next(c for c in CO[fy] if c[0] == sid)
        ye = row(sec(sid, "^Revenues \\|"), r"Diluted EPS from continuing operations(?: ?\(2\))?" if fy < 2009 else r"Diluted EPS(?: \(2\))?", 4)[0]
        p["fy_actual"] = {"fy": fy, "fy_label": FYL(fy), "eps_normalized": co_[1], "eps_reported": ye, "revenue_usd_b": r4(tr[0] / 1000),
                          "diluted_shares_m": row(sec(sid, r"(?i)^(Weighted average|Average) number of common", -1), "Diluted", 4)[0],
                          "sales_growth": pct(tr[1], tr[0]), "pretax_margin": round(pt[0] / tr[0] * 100, 2), "pretax_margin_note": f"income before income taxes and minority interests, ${pt[0]:,.0f}M on ${tr[0]:,.0f}M of revenue, as reported",
                          "tax_rate": r4(1 - ni[0] / pt[0]), "tax_note": f"income taxes and minority interests, ${pt[0] - ni[0]:,.0f}M on the same income",
                          "groups": [[n, rv[n][0], pct(rv[n][1], rv[n][0])] for n in names], "groups_basis": f"{FYL(fy)} revenue by segment, $M ({sid})"}
        if sid == "DI25":                        # the release restates 2008 without its items; the 10-K's five-year table says why
            p["restates"] = {"2008": {"eps_normalized": 2.28}}
            p["restates_note"] = "2008 at $2.28 excluding certain items, as the Q4 FY09 release restates it (an impairment charge joins the items)"
            need("DI25", "Diluted EPS excluding certain items | 1.82 | 2.28 | (20 | )% | 0.46 | 0.44 | 5%")
    by[qn] = p
    out.append(p)

# ── dividends: declared once a year ──
DIV = [("DI13", 0.31, "The Company declared a $637 million dividend ($0.31 per share) on November 28, 2006 related to fiscal 2006.", "$0.31 a year, declared on 2006-11-28 for fiscal 2006"),
       ("DI15", 0.35, "The Company declared a $664 million dividend ($0.35 per share) on November 28, 2007 related to fiscal 2007, which was paid on January 11, 2008", "$0.35 a year, declared on 2007-11-28 for fiscal 2007"),
       ("DI22", 0.35, "The Company declared a $648 million dividend ($0.35 per share) on December 3, 2008, related to fiscal 2008, which was paid on January 20, 2009", "$0.35 a year, declared on 2008-12-03 for fiscal 2008")]
DIV = [{"published": pub(k), "source": k, "annual": v, "quote": need(k, q), "note": n} for k, v, q, n in DIV]

# ── vintages ──
WHO4 = "is a diversified worldwide entertainment company with operations in four business segments: Media Networks, Parks and Resorts, Studio Entertainment, and Consumer Products."
WHO5 = "is a diversified worldwide entertainment company with operations in five business segments: Media Networks, Parks and Resorts, Studio Entertainment, Consumer Products and Interactive Media."
ECON = "A decline in economic conditions could reduce attendance and spending at one or more of our parks and resorts"
ECON8 = "could adversely affect demand for any of our businesses, thus reducing our revenue and earnings."
TECH = "Changes in technology and in consumer consumption patterns may affect demand for our entertainment products or the cost of producing or distributing products."
WORDS = {"DI13": (WHO4, [ECON, TECH]), "DI19": (WHO4, ["a continued decline in economic activity " + ECON8, TECH]), "DI21": (WHO5, ["a continued decline in economic activity " + ECON8, TECH]),
         "DI26": (WHO5, ["The recent decline in economic activity in the United States and other regions of the world in which we do business has affected demand for some of our products and services", TECH])}
ORDER = ["DI26", "DI19", "DI13", "DI9", "DI8", "DI7", "DI6", "DI5", "DI4", "DI2"]
VINTAGES = {"DI13": "DI13", "DI19": "DI19", "DI21": "DI19", "DI26": "DI26"}      # a vintage and the 10-K whose annual figures it holds
CAL = need("DI8", "Accordingly, fiscal 2005 began on October 1, 2004 and ended on October 1, 2005.")
CAL9 = need("DI26", "The Company’s fiscal year ends on the Saturday closest to September 30 and consists of fifty-two weeks with the exception that approximately every six years, we have a fifty-three week year.")
YE = {2004: ("DI7", "September 30, 2004", "2004-09-30"), 2005: ("DI8", "October 1, 2005", "2005-10-01"), 2006: ("DI9", "September 30, 2006", "2006-09-30"), 2007: ("DI13", "September 29, 2007", "2007-09-29"),
      2008: ("DI19", "September 27, 2008", "2008-09-27"), 2009: ("DI26", "October 3, 2009", "2009-10-03")}
VINT = []
for sid, k in VINTAGES.items():
    y = TEN_K[k]
    who, risks = WORDS[sid]
    assert not re.search(r"\bcyclical", TXT[load(sid)], re.I), (sid, "the word cyclical")
    for w_ in [who] + risks:
        need(sid, w_)
    eps, rev, sh, de, ds, srcs = history(ORDER[ORDER.index(k):], pub(sid))
    if sid == "DI21":                            # the five segments of the recast; every consolidated figure stays the 10-K's
        e = sec(sid, r"^Total consolidated revenues \|", -1)[1]
        a = max(i for i in range(e) if norm(ROWS[sid][i]).startswith("Media Networks |"))
        rv = seg_table(sid, a, e, NAMES5, 3)
        tot = row((sid, e, e + 1), "Total consolidated revenues", 3)
        assert all(sum(v[i] for v in rv.values()) == tot[i] == ANN[k][y - i]["rev"] for i in range(3))
        g = [[n, v[0], pct(v[1], v[0])] for n, v in rv.items()]
    else:
        g = [[n, v, pct(ANN[k][y - 1]["groups"][n], v)] for n, v in ANN[k][y]["groups"].items()]
    tb = sec(k, r"(?i)^CONSOLIDATED RESULTS$")
    pt = row(tb, r"Income from continuing operations before inco\w+ taxes.*", 3)[0]
    ni = row(tb, r"Income from continuing operations(?: before the cumulative effect of accounting change)?", 3)[0]
    VINT.append({"published": pub(sid), "doc": SRC[sid][3], "tenk": SRC[k][3].replace(" Form", ""), "sources": ([sid] if sid != k else []) + srcs, "fy_label": FYL(y), "company": "The Walt Disney Company", "exchange": "NYSE", "symbol": "DIS",
                 "business_line": "entertainment (" + ", ".join(n for n, _, _ in g) + ")", "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
                 "normalization": "diluted EPS from continuing operations before accounting changes, each year from the newest filing that reports it; the company's own figure without one-off items where a filing prints it: "
                                  + ", ".join(f"{yy} ${de[yy]['printed']:.2f} ({'$' + format(de[yy]['gaap'], '.2f')} reported)" for yy in de if de[yy]["basis"] != "GAAP"),
                 "one_off_test": {yy: {"source": x[0], "items_per_share": x[1], "note": x[2]} for yy, x in ONE_OFF.items() if yy in eps},
                 "fiscal_year_ends": {str(yy): e_ for yy, (s_, t_, e_) in YE.items() if yy <= y and need(s_, t_)},
                 "prev_fy_sales_growth": pct(rev[str(y - 1)], rev[str(y)]), "prev_fy_pretax_margin": round(pt / rev[str(y)] / 10, 2),
                 "prev_fy_pretax_margin_note": f"income before income taxes and minority interests, ${pt:,.0f}M on ${rev[str(y)] * 1000:,.0f}M of revenue, as reported",
                 "tax_rate": r4(1 - ni / pt), "tax_note": f"income taxes and minority interests, ${pt - ni:,.0f}M on the same income ({k})",
                 "groups": g, "groups_basis": f"{FYL(y)} revenue by segment, $M ({sid})",
                 "why": f"DURABLE, the default for a company whose 10-K does not call its business cyclical ({SRC[k][3]}): The Walt Disney Company '{who.rstrip('.')}'. Its risk factors: '{risks[0].rstrip('.')}'; '{risks[1].rstrip('.')}'"})
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        y = str(a["fy"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][y] == a[k], (p["quarter"], k, v[k][y], a[k])
        assert v["eps_detail"][y]["gaap"] == a["eps_reported"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], (p["quarter"], v["tax_rate"], a["tax_rate"])

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's as traded (the 2007 factor undone) ──
QTR = {4: ("07-01", "09-30"), 3: ("04-01", "06-30"), 2: ("01-01", "03-31"), 1: ("10-01", "12-31")}
QE = {2005: ["2004-10-01", "2005-01-02", "2005-04-03", "2005-07-03", "2005-10-02"], 2006: ["2005-10-02", "2006-01-01", "2006-04-02", "2006-07-02", "2006-10-01"], 2007: ["2006-10-01", "2006-12-31", "2007-04-01", "2007-07-01", "2007-09-30"],
      2008: ["2007-09-30", "2007-12-30", "2008-03-30", "2008-06-29", "2008-09-28"], 2009: ["2008-09-28", "2008-12-28", "2009-03-29", "2009-06-28", "2009-10-04"]}
FRAC = lambda s: [int(a) + (int(b) / int(c) if b else 0) for a, b, c in re.findall(r"(\d+)(?: (\d+)/(\d+))?", s)]
SPIN = {(2007, 1), (2007, 2), (2007, 3)}         # the FY2007 10-K's table is itself adjusted for the ABC Radio distribution in these quarters
diffs = []


def check_quarter(y, q, hi, lo):
    """The table's high and low against Yahoo's: closing prices to fiscal 2002, as those filings state, and sales prices after."""
    if y in QE:
        ds = [d for d in DAYS if QE[y][q - 1] <= d < QE[y][q]]
    else:
        b, e = QTR[q]
        ds = [d for d in DAYS if f"{y - (q == 1)}-{b}" <= d <= f"{y - (q == 1)}-{e}"]
    f = (lambda d: 0.9865 if d < "2007-06-13" else 1.0) if (y, q) in SPIN else (lambda d: 1.0)
    h_, l_ = (2, 2) if y <= 2002 else (0, 1)
    diffs.extend([(abs(max(PX[d][h_] * f(d) for d in ds) / hi - 1), y, q, "high", hi), (abs(min(PX[d][l_] * f(d) for d in ds) / lo - 1), y, q, "low", lo)])


for sid in ("DI5", "DI6", "DI7", "DI8", "DI9", "DI13", "DI19", "DI26"):
    a = sec(sid, r"^High \| Low$")[1]
    y = None
    for line in ROWS[sid][a + 1:a + 12]:
        l = norm(line)
        if re.fullmatch(r"\d{4}", l):
            y = int(l)
        m = re.match(r"([1-4])(?:st|nd|rd|th) Quarter$", l.split(" | ")[0])
        if m:
            need(sid, line)
            check_quarter(y, int(m[1]), *cells(line)[1])
for sid, ys in (("DI1", (1999, 1998)), ("DI2", (2000,))):     # tables in fractions
    a = sec(sid, r"^High Low")[1]
    y = None
    for line in ROWS[sid][a + 1:a + 14]:
        l = norm(line)
        if re.fullmatch(r"\d{4}", l):
            y = int(l)
        m = re.match(r"([1-4])(?:st|nd|rd|th) Quarter\.*\s(.*)", l)
        if m and y in ys:
            need(sid, line)
            check_quarter(y, int(m[1]), *FRAC(m[2])[:2])
diffs.sort(reverse=True)
print(f"prices: {len(diffs)} quarterly highs and lows of fiscal 1998-2009; largest differences from Yahoo's:", [(round(d[0] * 100, 2),) + d[1:] for d in diffs[:4]])
assert diffs[0][0] < 0.005 and {d[1] for d in diffs} == set(range(1998, 2010)), "a quarter differs or a year is missing"
# the days before the distribution, by what the company paid: its average repurchase price of November 2006 to February 2007 against the mean close as traded
for ln, m0, paid in (("DI27", "2006-11", 32.72), ("DI28", "2007-02", 34.84)):
    need(ln, {"DI27": "November 1, 2006 – November 30, 2006 | 9,903,483 | 32.72", "DI28": "February 1, 2007 – February 28, 2007 | 16,834,428 | 34.84"}[ln])
    c = [PX[d][2] for d in DAYS if d.startswith(m0)]
    assert abs(sum(c) / len(c) / paid - 1) < 0.002, (m0, sum(c) / len(c), paid)

need("DI10", "In the spin-off, all ABC Radio Holdings common stock was distributed to Disney shareholders on a pro-rata basis, with shareholders receiving approximately 0.0768 of a share of ABC Radio Holdings common stock for each share of Disney common stock they held as of the record date of June 6, 2007.")
FACTS = {"_doc": "Dated facts for the DIS retrospective series, generated by retro/generators/dis/gen_dis.py from SEC filings; do not edit by hand. Every fact counts from 'published' (EDGAR acceptance; after 16:00 ET, the next trading day).",
         "ticker": "DIS", "company": "The Walt Disney Company", "sources": SOURCES, "rule_t": RT, "history_vintages": VINT, "prints": out, "guides": [], "dividends": DIV, "events": [], "company_names": [], "splits": [],
         "distributions": [{"published": pub("DI10"), "source": "DI10", "effective": "2007-06-13", "yahoo_numerator": 10000, "yahoo_denominator": 9865,
                            "note": "the ABC Radio business, distributed to shareholders and merged into Citadel Broadcasting on 2007-06-12; Yahoo books it as a split, which the builder undoes for the days before"}],
         "price_basis": "NYSE: DIS as traded. Yahoo's closes before 2007-06-13 are multiplied by 10000/9865; the 3-for-1 split of July 1998 precedes every per-share figure used"}
text = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist.json"), "w"), ensure_ascii=False, indent=1)
print(f"{sum(map(len, CHECK.values()))} strings on the checklist")
for k, t in RT.items():
    print(k, list(t["values"].values()), t["thresholds"])
for p in out:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "media_pct", "parks_pct", "seg_margin_bp", "op_margin_bp", "eps_q", "eps_q_prior")))
for v in VINT:
    print(v["published"], v["fy_label"], v["eps_normalized"], v["tax_rate"], v["prev_fy_pretax_margin"])
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(text)
