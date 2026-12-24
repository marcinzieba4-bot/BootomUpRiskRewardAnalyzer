#!/usr/bin/env python3
"""
Generate retro/facts/RTX.json from SEC filings (retro/README.md, "RTX"). In this range the company is United Technologies Corporation,
NYSE: UTX, CIK 101829; RTX is only the series key (Yahoo's symbol for the same listing).

    python3 retro/tools/edgar.py index 101829 DIR
    python3 retro/tools/edgar.py fetch 101829 DIR --from 1997-01-01 --to 2006-12-01 --forms 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 101829 DIR --from 2006-12-01 --to 2010-02-28 --forms 8-K 10-Q 10-K
    python3 -I retro/generators/rtx/gen_rtx.py DIR          # -> retro/facts/RTX.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing, and every quotation is asserted word for word. The generator asserts:
the segments add to the segment totals; each year-ago quarter equals that quarter's own release (2009's releases print 2008 on the
accounting standards adopted on 2009-01-01, so there it asserts only the unchanged figures); each Q4 release's full year equals the
10-K's that follows; each growth or range the releases state in words agrees with the figures; and the quarterly high and low prices
of the ten annual reports of 1998-2008 equal Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.
EDGAR gives no time before May 2002, nor for the FY2008 10-K, which therefore counts from the next trading day.

Splits. Both 2-for-1 splits inside the ten-year window (1999-05-18, 2005-06-13, the dates Yahoo books) are 'splits' records: a per-share
figure is stored as printed, with its source, and divided by the splits that took effect after the source was published ('eps_detail',
'shares_detail'; the builder re-derives each).

Extending: append the later filings to SRC, PRINTS, GUIDES, TEN_K and VINT_TEXT and keep every earlier entry as it is.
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

OUT = os.path.join(ROOT, "retro", "facts", "RTX.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
COMPANY = "United Technologies Corporation"
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, document type, title, what it supports ──
SRC = {
    "UT1": ("0000101829-99-000003", "tenk", "EX-13", "FY1998 Form 10-K (annual report, exhibit 13)", "rule T's 1997 changes"),
    "UT2": ("0000101829-00-000002", "tenk", "EX-13", "FY1999 Form 10-K (annual report, exhibit 13)", "rule T's 1998 changes; the 1999 charges"),
    "UT3": ("0000101829-01-000002", "tenk", "EX-13", "FY2000 Form 10-K (annual report, exhibit 13)", "rule T's 1999 changes"),
    "UT4": ("0000101829-02-000006", "tenk", "EX-13", "FY2001 Form 10-K (annual report, exhibit 13)", "1997 revenues, diluted EPS and shares; rule T's 2000 changes"),
    "UT5": ("0000101829-03-000150", "tenk", "EX-13", "FY2002 Form 10-K/A (annual report, exhibit 13)", "1998 revenues, diluted EPS and shares; rule T's 2001 changes"),
    "UT6": ("0001193125-04-015495", "tenk", "EX-13", "FY2003 Form 10-K (annual report, exhibit 13)", "1999 revenues, diluted EPS and shares; rule T's 2002 changes"),
    "UT7": ("0001193125-05-025271", "tenk", "EX-13", "FY2004 Form 10-K (annual report, exhibit 13)", "2000 revenues, diluted EPS and shares; rule T's 2003 changes"),
    "UT8": ("0001193125-06-024473", "tenk", "EX-13", "FY2005 Form 10-K (annual report, exhibit 13)", "2001 revenues, diluted EPS and shares; rule T's 2004 changes; the 2005 stock split"),
    "UT9": ("0001193125-07-024306", "tenk", "EX-13", "FY2006 Form 10-K (annual report, exhibit 13)", "the FY2006 history vintage: 2002-2006; rule T's 2005 and 2006 changes"),
    "UT10": ("0001193125-07-156914", "eightk", "EX-99", "Q2 2007 results (8-K exhibit 99.1)", "the Q2 2007 print and the 2007 guide"),
    "UT11": ("0001193125-07-219734", "eightk", "EX-99", "Q3 2007 results (8-K exhibit 99)", "the Q3 2007 print and the 2007 guide; the NYSE symbol UTX"),
    "UT12": ("0001193125-07-220802", "tenq", "10-Q", "Q3 2007 Form 10-Q", "the $.32 quarterly dividend"),
    "UT13": ("0001193125-08-010089", "eightk", "EX-99", "Q4 and full-year 2007 results (8-K exhibit 99)", "the Q4 2007 print, the 2007 figures and the 2008 EPS guide"),
    "UT14": ("0001193125-08-022346", "tenk", "EX-13", "FY2007 Form 10-K (annual report, exhibit 13)", "the FY2007 history vintage: 2003-2007"),
    "UT15": ("0001193125-08-083193", "eightk", "EX-99", "Q1 2008 results (8-K exhibit 99)", "the Q1 2008 print and the 2008 guide"),
    "UT16": ("0001193125-08-152401", "eightk", "EX-99", "Q2 2008 results (8-K exhibit 99)", "the Q2 2008 print and the 2008 guide"),
    "UT17": ("0001193125-08-211326", "eightk", "EX-99", "Q3 2008 results (8-K exhibit 99)", "the Q3 2008 print and the 2008 guide"),
    "UT18": ("0001193125-09-008678", "eightk", "EX-99", "Q4 and full-year 2008 results (8-K exhibit 99)", "the Q4 2008 print, the 2008 figures and the 2009 EPS guide"),
    "UT19": ("0001193125-09-024624", "tenk", "EX-13", "FY2008 Form 10-K (annual report, exhibit 13)", "the FY2008 history vintage: 2004-2008; the 2009 revenue guide; the $.385 quarterly dividend"),
    "UT20": ("0001193125-09-053985", "eightk", "8-K", "2009 restructuring and revenue expectations (8-K, item 8.01)", "the lowered 2009 revenue guide"),
    "UT21": ("0001193125-09-083021", "eightk", "EX-99", "Q1 2009 results (8-K exhibit 99)", "the Q1 2009 print and the 2009 guide"),
    "UT22": ("0001193125-09-151887", "eightk", "EX-99", "Q2 2009 results (8-K exhibit 99)", "the Q2 2009 print and the 2009 guide"),
    "UT23": ("0001193125-09-209954", "eightk", "EX-99", "Q3 2009 results (8-K exhibit 99)", "the Q3 2009 print and the 2009 guide"),
    # the 10-K documents themselves (business and risk-factor sentences); same accession and date as UT9, UT14 and UT19
    "UT9K": ("0001193125-07-024306", "tenk", "10-K", "FY2006 Form 10-K", "the business and risk-factor sentences"),
    "UT14K": ("0001193125-08-022346", "tenk", "10-K", "FY2007 Form 10-K", "the business and risk-factor sentences"),
    "UT19K": ("0001193125-09-024624", "tenk", "10-K", "FY2008 Form 10-K", "the business and risk-factor sentences"),
}
NO_TIME = {"0001193125-09-024624"}      # filed electronically with an empty acceptance time
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder, typ = SRC[sid][:3]
    fs = [f for f in glob.glob(os.path.join(DIR, folder, acc, typ + "*__*")) if re.match(rf"{re.escape(typ)}(?:\.\d+)?(?:_A)?__", os.path.basename(f))]
    rows = [f for f in fs if f.endswith(".rows.txt")]
    html = [f for f in fs if f.endswith(".htm")]
    fs = rows if html else [f for f in fs if not f.endswith(".rows.txt")]      # the plain-text filings (before 2002) are read as filed
    assert len(fs) == 1, (sid, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if norm(s) not in c:
        c.append(norm(s))
    return s


NUM = r"\(\s*\$?\s*[\d,]*\.?\d+\s*\)|[\d,]*\.?\d+|(?<=\s)[-—–](?=\s|$)"


def num(c):
    c = c.replace("$", "").replace(",", "").strip()
    if c in ("-", "–", "—"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)", c)
    return -float(m[1]) if m else float(c)


def row(sid, label, n, after=None, nth=0, near=None):
    """The first n numbers of the first line whose label matches, after the nth line matching 'after' (and within 'near' lines of it)."""
    load(sid)
    a = 0
    if after:
        hits = [i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l))]
        assert len(hits) > nth or nth < 0, (sid, after, len(hits))
        a = hits[nth] + 1
    for line in ROWS[sid][a:a + near if near else None]:
        m = re.match(rf"\s*(?:{label})(?=[\s$(|]|$)", line)
        if m:
            v = re.findall(NUM, line[m.end():].replace("$", " ").replace("|", " "))
            if len(v) >= n:
                need(sid, line)
                return [num(x) for x in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


def yahoo():
    c = retro_tool.chart("RTX")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): v["numerator"] / v["denominator"] for v in c["events"]["splits"].values()}
    return {day(t): (q["high"][i], q["low"][i], q["close"][i]) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}, sp


PX, YSPLIT = yahoo()
DAYS = sorted(PX)
SPLITS = [
    {"effective": "1999-05-18", "ratio": 2, "published": None, "source": "UT2",
     "note": need("UT2", "In April 1999, the Corporation announced a two-for-one stock split")},
    {"effective": "2005-06-13", "ratio": 2, "published": None, "source": "UT8",
     "note": need("UT8", "On April 13, 2005, the Board of Directors approved a 2-for-1 split of our common stock in the form of a stock dividend. The stock dividend was issued June 10, "
                         "2005 to shareowners of record at the close of business on May 20, 2005.")},
]
assert {d: r for d, r in YSPLIT.items() if "1997-01-01" < d < "2010-01-01"} == {s["effective"]: s["ratio"] for s in SPLITS}
LATER = math.prod(r for d, r in YSPLIT.items() if d > "2010-01-01")      # what Yahoo booked after the range: undone, never named in a fact

SOURCES = {}
for sid, (acc, folder, typ, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):            # EDGAR gives the filing date only
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
        if acc in NO_TIME:
            day, how = min(d for d in DAYS if d > r[0]), f"filed {r[0]}, no acceptance time on EDGAR: counted from the next trading day"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{COMPANY}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/101829/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/101829/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
for s in SPLITS:
    s["published"] = min(pub(s["source"]), s["effective"])     # the split was public on its own effective date, before the annual report that describes it
f_ = lambda sid: math.prod(s["ratio"] for s in SPLITS if pub(sid) < s["effective"])
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, s: round(x / s * 100 + 0.0, 2)

# ── the annual reports' five-year summaries ──
TEN_K = {"UT4": 2001, "UT5": 2002, "UT6": 2003, "UT7": 2004, "UT8": 2005, "UT9": 2006, "UT14": 2007, "UT19": 2008}
FIVE_AT = r"(?i)^five[- ]year summary$"
FIVE = {}
for sid, last in TEN_K.items():
    ep = {"UT4": ("Continuing operations", "^Diluted:$", 0), "UT5": ("Continuing operations", "^Diluted:$", 0), "UT6": ("Continuing operations", "^Diluted:$", 0),
          "UT7": (None,) * 3}.get(sid, (r"Income before cumulative effect of a change in accounting principle 1?", "^Diluted:$", 0))
    d = {"rev": row(sid, "Revenues", 5, FIVE_AT), "cfo": row(sid, "(?:Cash flows? from operations|Operating cash flows|Cash flows? provided by operating activities)", 5, FIVE_AT) if sid in ("UT9", "UT14", "UT19") else None,
         "sh": row(sid, "Diluted", 5, r"^Average number of shares of Common Stock outstanding:?$")}
    if sid == "UT7":                 # one line: no discontinued operation and no cumulative effect in 2000-2004
        d["eps"] = row(sid, "Net (?:earnings|income)", 5, "^Diluted:$")
    else:
        d["eps"] = row(sid, ep[0], 5, ep[1], ep[2])
    FIVE[sid] = {last - i: {k: v[i] for k, v in d.items() if v} for i in range(5)}
OWN = {}
for sid in ("UT9", "UT14", "UT19"):          # the vintage year itself
    y = TEN_K[sid]
    capex = row(sid, "Capital expenditures", 2, FIVE_AT)
    rep = row(sid, "Share repurchase", 2, FIVE_AT)
    pt, tx = row(sid, "Income before income taxes and minority interests", 3), row(sid, "Income taxes", 3, "^Income before income taxes and minority interests")
    OWN[sid] = dict(capex=capex[0], rep=rep[0], pt=pt[0], tx=tx[0], pt0=pt[1])


def segments(sid, n=3):
    """The segment note's table: revenues then operating profits, n years each (the first 'Total segment' row and the rows above it)."""
    load(sid)
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"\s*Total segment(?=[\s|$])", l) and len(re.findall(NUM, l.replace("$", " ").replace("|", " "))) >= 2 * n)
    j = max(k for k in range(i) if re.match(r"\s*Otis(?=[\s|$])", ROWS[sid][k]))
    out = {}
    for l in ROWS[sid][j:i + 1]:
        v = re.findall(NUM, l.replace("$", " ").replace("|", " "))
        m = re.match(r"\s*([A-Z][A-Za-z& ]*?)(?=\s{2,}|\s*\||\s+\$|\s+\d)", l)
        if m and len(v) >= 2 * n:
            need(sid, l)
            v = [num(x) for x in v[:2 * n]]
            out[norm(m[1])] = (v[:n], v[n:])
    tot = out["Total segment"]
    for k in range(n):
        for s in (0, 1):
            assert abs(sum(x[s][k] for name, x in out.items() if name != "Total segment") - tot[s][k]) <= 1, (sid, "segments do not add", k, s, out)
    return out


SEG = {sid: segments(sid) for sid in ("UT1", "UT2", "UT3", "UT4", "UT5", "UT6", "UT7", "UT8", "UT9", "UT14", "UT19")}

# ── history: each year from the latest filing that reports it, on the share basis after both splits ──
ORDER = ["UT19", "UT14", "UT9", "UT8", "UT7", "UT6", "UT5", "UT4"]


def history(tenks):
    last = TEN_K[tenks[0]]
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(last - 9, last + 1):
        k = next(s for s in tenks if y in FIVE[s])
        d, f = FIVE[k][y], f_(k)
        eps[str(y)], rev[str(y)], sh[str(y)] = r4(d["eps"] / f), r4(d["rev"] / 1000), round(d["sh"] * f, 1)
        de[str(y)] = {"printed": d["eps"], "source": k, "divided_by": f}
        ds[str(y)] = {"printed_m": d["sh"], "source": k, "times": f}
        src.append(k)
    return eps, rev, sh, de, ds, list(dict.fromkeys([tenks[0]] + sorted(src, key=ORDER.index)))


# the 1999 charges against that year's income (the AAPL FY2002 test): the company gives the pretax charges and the tax rate without them, no EPS without them
need("UT2", "were $1,120 million and were recorded across the Corporation's operating segments as follows:")
need("UT2", "Excluding restructuring, the 1999 effective tax rate was 30.9%.")
p99 = row("UT2", r"\s*before income taxes and minority interests", 1)[0]
i99 = row("UT2", "Income from continuing operations", 1, r"^SUMMARY$|^FIVE YEAR$")[0]
t99 = row("UT2", "Income taxes", 1, r"before income taxes and minority interests")[0]
m99 = row("UT2", "Minority interests", 1, r"before income taxes and minority interests")[0]
assert round(p99 - abs(t99) - abs(m99)) == i99 == 841, (p99, t99, m99, i99)
ex99 = (p99 + 1120) * (1 - 0.309) - abs(m99)
ONE_OFF = {"1999": {"source": "UT2", "charges_pretax_m": 1120, "income_m": i99, "income_without_m": round(ex99), "ratio": round(i99 / ex99, 3),
                    "note": "income from continuing operations against the same without the restructuring and other charges, taxed at the 30.9% rate the annual report gives without them: "
                            "above half, so the year stays at its reported figure; no filing publishes an EPS without the charges"}}
assert 0.5 < i99 / ex99 < 1

# ── rule T: annual changes 1997-2006, each from the latest 10-K public on 2008-01-04 that tabulates both years ──
PAIR = {1997: ("UT1", 1), 1998: ("UT2", 1), 1999: ("UT3", 1), 2000: ("UT4", 1), 2001: ("UT5", 1), 2002: ("UT6", 1), 2003: ("UT7", 1), 2004: ("UT8", 1), 2005: ("UT9", 1), 2006: ("UT9", 0)}
STM_REV = {"UT1": r"^FIVE-YEAR SUMMARY$", "UT2": r"^SUMMARY$"}
PRETAX = {"UT2": r"\s*before income taxes and minority interests", "UT3": r"\s*before income taxes and minority interests", "UT4": r"before income taxes and minority interests"}
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("carrier", 1), ("pw", 1), ("revenue", 1), ("seg_margin", 10), ("pretax_margin", 10))}
for y, (sid, i) in PAIR.items():
    rev = row(sid, "Revenues", 5, STM_REV.get(sid, FIVE_AT))
    pti = row(sid, PRETAX.get(sid, "Income before income taxes and minority interests"), 3)
    s = SEG[sid]
    two = lambda v: [v[i + 1], v[i]]
    c, p, t = s["Carrier"], s["Pratt & Whitney"], s["Total segment"]
    RT["carrier"]["raw"][str(y)] = {"source": sid, "x": two(c[0])}
    RT["pw"]["raw"][str(y)] = {"source": sid, "x": two(p[0])}
    RT["revenue"]["raw"][str(y)] = {"source": sid, "x": two(rev)}
    RT["seg_margin"]["raw"][str(y)] = {"source": sid, "x": two(t[1]), "s": two(t[0])}
    RT["pretax_margin"]["raw"][str(y)] = {"source": sid, "x": two(pti), "s": two(rev)}
for k, t in RT.items():
    for y, r in t["raw"].items():
        x = r["x"]
        t["values"][y] = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── prints ──
PRINTS = [("Q2 2007", "UT10"), ("Q3 2007", "UT11"), ("Q4 2007", "UT13"), ("Q1 2008", "UT15"), ("Q2 2008", "UT16"), ("Q3 2008", "UT17"), ("Q4 2008", "UT18"), ("Q1 2009", "UT21"),
          ("Q2 2009", "UT22"), ("Q3 2009", "UT23")]
ITEMS = {     # the release's own words on restructuring and one-time items in the quarter (EPS stays as reported)
    "UT10": "Excluding restructuring/gains in both periods, earnings per share grew 16% year over year.",
    "UT11": "Excluding restructuring/gains in both periods, earnings per share grew 16 percent year over year.",
    "UT13": "Restructuring, tax related items, and other non recurring charges were $0.04 in excess of one time favorable items in the quarter.",
    "UT15": "Excluding restructuring and other one-time items in both periods, earnings per share grew 18 percent year over year.",
    "UT16": "Excluding restructuring costs in both periods, earnings per share grew 17 percent year over year.",
    "UT17": "Excluding restructuring costs and the one time gains in both periods, earnings per share grew 16 percent year over year.",
    "UT18": "Excluding restructuring and other costs and one time gains, earnings per share grew 4 percent year over year.",
    "UT21": "Before these items, earnings per share declined 17 percent year over year.",
    "UT22": "Before these items, earnings per share declined 12 percent year over year.",
    "UT23": "Before these items, earnings per share declined 7 percent."}
ORGANIC = {   # the release's own split of revenue growth
    "UT10": "Second quarter revenues increased 13 percent to $13.9 billion, on 10 percent organic growth",
    "UT11": "Revenues for the quarter increased 14 percent to $13.9 billion and included 9 percent organic growth.",
    "UT13": "Consolidated revenues for the quarter increased 15 percent to $14.7 billion, including organic growth of 8 percent.",
    "UT15": "First quarter consolidated revenues increased 12 percent to $13.7 billion, including 7 percent organic growth.",
    "UT16": "Second quarter consolidated revenues increased 13 percent to $15.7 billion, including 6 percent organic growth.",
    "UT17": "Third quarter consolidated revenues increased 7 percent to $14.8 billion, including 4 percent organic growth.",
    "UT18": "Consolidated revenues for the quarter at $14.5 billion were lower than last year by 1 percent, with 3 points of organic growth more than offset by 5 points of adverse foreign exchange translation.",
    "UT21": "Revenues for the quarter at $12.2 billion were 12 percent below prior year reflecting adverse foreign currency translation (6 points), organic decline (5 points), and net divestitures (1 point).",
    "UT22": "Revenues for the quarter at $13.2 billion were 17 percent below prior year reflecting organic decline (11 points), adverse foreign currency translation (5 points), and net divestitures (1 point).",
    "UT23": "Revenues for the quarter at $13.4 billion were 11 percent below prior year including organic decline (7 points) and adverse foreign currency translation (3 points)."}
ORDERS = {    # the release's own sentence on orders or markets
    "UT10": "Profitability at Carrier’s North American Residential business accordingly was down in the quarter.",
    "UT11": "While market conditions in Carrier’s North American residential business are clearly challenging, its other three global businesses delivered double digit earnings growth,",
    "UT13": "Although the U.S. economic outlook is mixed, UTC’s balance across geographic and product markets should sustain yet another year of double digit earnings per share growth,",
    "UT15": "Backlog continued to expand in all six businesses reaching $60 billion at quarter end.",
    "UT16": "we are seeing some moderation in our commercial aerospace aftermarkets, with spare parts orders in the second quarter slightly below sales at both Pratt & Whitney and Hamilton Sundstrand.",
    "UT17": "New equipment orders at Otis were flat in the quarter, with solid double digit growth in Asia offset by a decline in North America.",
    "UT18": "New equipment orders at Otis declined 14 percent in the quarter, including 6 points from the stronger dollar.",
    "UT21": "New equipment orders at Otis declined 43 percent over the year ago first quarter, including 6 points from the stronger dollar.",
    "UT22": "The year over year rate of decline in orders across the business appears to have stabilized, although orders remain lower than previously anticipated,",
    "UT23": "Order rates for most of our businesses have largely stabilized, although the shape of recovery is still uncertain."}
RECAST = "the release restates the year-ago quarter for the accounting standards adopted on January 1, 2009"
for sid in ("UT21", "UT22", "UT23"):
    assert re.search(r"Certain reclassifications have been made to the prior year amounts to conform to the current year presentation", TXT[load(sid)]), sid
NEXT = {1: "Q2 print (mid-July)", 2: "Q3 print (mid-October)", 3: "Q4 print (late January)", 4: "Q1 print (mid-April)"}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
NAMES = ["Otis", "Carrier", "UTC Fire & Security", "Pratt & Whitney", "Hamilton Sundstrand", "Sikorsky"]
prints, by = [], {}
for qn, sid in PRINTS:
    q, fy, w = int(qn[1]), int(qn[-4:]), qn[1] == "1"
    n = 2 if w else 4                                           # a first-quarter release prints the quarter alone
    ST, SG = r"^Condensed Consolidated Statement of Operations$", r"^Segment Revenues and Operating Profit$"
    rows = {}

    def g(label, after, key=None, ops=False):
        load(sid)
        a = next(i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l)))
        if ops:
            a = next(i for i in range(a, len(ROWS[sid])) if norm(ROWS[sid][i]) == "Operating Profit")
        for l in ROWS[sid][a + 1:]:
            m = re.match(rf"(?:{label}) \|", l)
            if m:
                v = [num(c) for c in l[m.end():].split("|")]
                assert len(v) == n, (sid, l)
                rows[key or norm(m[0]).rstrip(" |").lower()] = need(sid, l)
                return v
        raise SystemExit(f"{sid}: no row {label!r} after {after!r}")

    rev, pti = g("Revenues", ST), g("Income before income taxes(?: (?:and|&) minority interests)?", ST, "pretax")
    eps = g("Diluted", ST, "diluted eps")
    a_ = "^Average Shares$|^Average Shares|^Average [Nn]umber"
    sh = g("Diluted", a_, "diluted shares")
    seg = {nm: g(nm, SG, "revenues: " + nm) for nm in NAMES}
    so = {nm: g(nm, SG, "operating profit: " + nm, ops=True) for nm in NAMES}
    st, sop = g("Segment Revenues", SG), g("Segment Operating Profit", SG)
    assert g("Consolidated Revenues", SG)[0] == rev[0]
    for k in range(n):
        assert abs(sum(v[k] for v in seg.values()) - st[k]) <= 1 and abs(sum(v[k] for v in so.values()) - sop[k]) <= 1, (sid, "segments", k)
    c, p = seg["Carrier"], seg["Pratt & Whitney"]
    cash = row(sid, r"Cash and cash equivalents", 2, r"^Condensed Consolidated Balance Sheet$")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "carrier_m": c[0], "carrier_prior_m": c[1], "pw_m": p[0], "pw_prior_m": p[1], "segrev_m": st[0], "segrev_prior_m": st[1],
           "sp_m": sop[0], "sp_prior_m": sop[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0]}
    segm, ptm = mg(sop[0], st[0]), mg(pti[0], rev[0])
    for t in (ITEMS[sid], ORGANIC[sid], ORDERS[sid]):
        need(sid, t)
    sg = {nm: pct(v[1], v[0]) for nm, v in seg.items()}
    d = dt.date.fromisoformat(pub(sid))
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "carrier_pct": pct(c[1], c[0]), "pw_pct": pct(p[1], p[0]),
         "segm": segm, "segm_bp": round((segm - mg(sop[1], st[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
         "sales_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier ('{ORGANIC[sid].rstrip('.')}')" + (f"; {RECAST}" if fy == 2009 else ""),
         "seg_note": "Otis " + f"{sg['Otis']:+.1f}%, UTC Fire & Security {sg['UTC Fire & Security']:+.1f}%, Hamilton Sundstrand {sg['Hamilton Sundstrand']:+.1f}%, Sikorsky {sg['Sikorsky']:+.1f}%",
         "margin_note": f"segment operating profit ${sop[0]:,.0f}M vs ${sop[1]:,.0f}M, income before income taxes ${pti[0]:,.0f}M vs ${pti[1]:,.0f}M",
         "eps_note": f"diluted ${eps[0]:.2f} vs ${eps[1]:.2f} as reported ('{ITEMS[sid].rstrip('.')}')", "orders_note": f"'{ORDERS[sid].rstrip('.,')}'",
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at {QEND[q]}, {fy}", "next_print": NEXT[q], "source_title": SRC[sid][3]}
    m = re.search(r"(?:increased|lower than last year by|were) (\d+) percent", ORGANIC[sid])     # the growth the release states in words, against the figures
    assert abs(abs(P["sales_pct"]) - int(m[1])) <= 0.6, (sid, m[1], P["sales_pct"])
    ago = by.get(f"Q{q} {fy - 1}")
    if ago:
        same = ("eps_q",) if fy == 2009 else ("rev_m", "carrier_m", "pw_m", "segrev_m", "sp_m", "pti_m", "eps_q")
        for k in same:
            assert ago["raw"][k] == raw[k + "_prior" if k == "eps_q" else k[:-2] + "_prior_m"], (qn, k)
        if fy == 2009:
            assert ago["raw"]["carrier_m"] == raw["carrier_prior_m"] and ago["raw"]["sp_m"] == raw["sp_prior_m"], (qn, "the segment figures the standards leave alone")
    if q == 4:
        tx = row(sid, "Income taxes", 4, r"^Income before income taxes")
        y9 = [x for x in prints if x["fy"] == fy]
        if len(y9) == 3:
            assert sum(x["raw"]["rev_m"] for x in y9) + rev[0] == rev[2] and sum(x["raw"]["sp_m"] for x in y9) + sop[0] == sop[2]
        P["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps[2], "revenue_usd_b": round(rev[2] / 1000, 4), "diluted_shares_m": sh[2],
                          "op_margin": mg(sop[2], st[2]), "op_margin_note": f"FY{fy % 100:02d} segment operating profit ${sop[2]:,.0f}M / segment revenues ${st[2]:,.0f}M ({qn} release)",
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${pti[2]:,.0f}M / revenues ${rev[2]:,.0f}M ({qn} release)",
                          "tax_rate": r4(abs(tx[2]) / pti[2]), "tax_note": f"FY{fy % 100:02d} income taxes ${abs(tx[2]):,.0f}M / income before income taxes ${pti[2]:,.0f}M", "sales_growth": pct(rev[3], rev[2]),
                          "groups": [[nm, round(seg[nm][2] / 1000, 3), pct(seg[nm][3], seg[nm][2])] for nm in NAMES], "groups_basis": f"FY{fy % 100:02d} segment revenues ({qn} release)",
                          "normalization_note": f"FY{fy % 100:02d} ${eps[2]:.2f} from the {qn} release's full year, as reported, until the 10-K"}
    by[qn] = P
    prints.append(P)

# ── guides: the fiscal year's EPS range and revenue level, as the filings state them ──
GUIDES = [
    dict(fy=2007, sid="UT10", doc="Q2 2007 release", eps=[4.15, 4.25], rev=[53, 53], quote="we are raising UTC revenues guidance for the year to $53 billion from $51 billion and earnings per share guidance to a range of $4.15-4.25 from $4.05-4.20."),
    dict(fy=2007, sid="UT11", doc="Q3 2007 release", eps=[4.22, 4.25], rev=[54, 54], quote="we now see EPS in the range of $4.22—$4.25, or 14 percent growth and at the top end of our prior range of $4.15—$4.25.",
         more=["we now expect revenues for the year in the range of $54 billion, up from our previous outlook of $53 billion."]),
    dict(fy=2008, sid="UT13", doc="Q4 2007 release", eps=[4.65, 4.85], rev=None, quote="UTC confirms its prior guidance range for 2008 earnings per share of $4.65 to $4.85, up 9 percent to 14 percent, respectively.",
         note="no revenue figure for 2008 in the release"),
    dict(fy=2008, sid="UT14", doc="FY2007 10-K", eps=None, rev=None, quote="Although 2008 may be a tougher economic environment, we expect mid-single digit organic revenue growth in 2008.",
         note="organic revenue growth in words: no figure"),
    dict(fy=2008, sid="UT15", doc="Q1 2008 release", eps=[4.65, 4.85], rev=[59, 59], quote="Revenues are expected to grow to $59 billion with",
         more=["earnings per share in the range of $4.65 to $4.85, or 9 to 14 percent over the prior year."]),
    dict(fy=2008, sid="UT16", doc="Q2 2008 release", eps=[4.80, 4.95], rev=None, quote="We now expect revenue of more than $60 billion and earnings per share of $4.80—$4.95, up from the prior guidance of $4.65—$4.85 and 12 to 16 percent above 2007 earnings per share.",
         note="'more than $60 billion' of revenue is a one-sided bound, not a figure: the last figure, $59 billion, stands"),
    dict(fy=2008, sid="UT17", doc="Q3 2008 release", eps=[4.90, 4.95], rev=None, quote="We now expect earnings per share of $4.90—$4.95, up 15 to 16 percent above 2007 earnings per share.",
         note="no revenue figure in the release: the last figure, $59 billion, stands"),
    dict(fy=2009, sid="UT18", doc="Q4 2008 release", eps=[4.65, 5.15], rev=None, quote="UTC confirms its prior expectation for 2009 earnings per share of $4.65 to $5.15, a range of plus or minus 5 percent, excluding the impact of any acquisition related costs "
         "resulting from the adoption of SFAS 141(R).", note="no revenue figure for 2009 in the release"),
    dict(fy=2009, sid="UT19", doc="FY2008 10-K", eps=None, rev=[57, 57], quote="With the increasingly tough economic environment, we expect revenues to decline in 2009 to approximately $57 billion reflecting lower organic growth levels and a significant "
         "unfavorable impact from foreign currency translation due to the recent strengthening of the U.S. dollar as compared with currencies such as the Euro.", note=None),
    dict(fy=2009, sid="UT20", doc="8-K of March 13, 2009", eps=None, rev=[55, 55], quote="the Company has lowered 2009 revenue expectations to approximately $55 billion, which includes the benefit of $1 billion from the first-time adoption of FASB Emerging Issues "
         "Task Force Issue No. 07-1, addressing revenues associated with engine collaboration agreements.", more=["the Company announced a decrease in the expected level of share repurchases for 2009 from $2 billion to $1 billion.",
         "announced plans for $600 million of additional restructuring actions in 2009, bringing total anticipated 2009 restructuring actions to $750 million"],
         note="the figure as published, $1 billion of it from the accounting change; the filing gives no EPS figure, so the last range stands"),
    dict(fy=2009, sid="UT21", doc="Q1 2009 release", eps=[4.00, 4.50], rev=[55, 55], quote="Revenues for 2009 are expected at $55 billion with earnings per share in the range of $4.00 to $4.50, down 8 percent to 18 percent over the prior year, excluding the impact of "
         "acquisition related costs resulting from the application of SFAS 141(R).", note=None),
    dict(fy=2009, sid="UT22", doc="Q2 2009 release", eps=[4.00, 4.20], rev=[53, 53], quote="We now expect full year revenues to be $53 billion, $2 billion lower than our earlier expectations.",
         more=["We are tightening the EPS range with the top end at $4.20, compared with $4.50 previously, for an expected EPS range of $4.00 to $4.20, excluding the impact of acquisition related costs resulting from the application of SFAS 141(R)."]),
    dict(fy=2009, sid="UT23", doc="Q3 2009 release", eps=[4.10, 4.10], rev=None, quote="we now expect 2009 earnings per share at $4.10, the midpoint of the prior range of $4.00 to $4.20.",
         note="no revenue figure in the release: the last figure, $53 billion, stands"),
]
guides = []
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []):
        need(x["sid"], t)
    ex = " (without acquisition costs under SFAS 141(R))" if x["fy"] == 2009 else ""
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"], "more_quotes": x.get("more", []), "eps_guide": x["eps"],
                   "eps_guide_note": (("diluted EPS range" if x["eps"][0] != x["eps"][1] else "diluted EPS, a point") + ex) if x["eps"] else None, "rev_guide_usd_b": x["rev"], "note": x.get("note")})
base07, base08 = FIVE["UT14"][2007]["eps"], FIVE["UT19"][2008]["eps"]     # the growth the releases attach to each range
assert [round(pct(base07, v)) for v in (4.65, 4.85)] == [9, 14] and [round(pct(base07, v)) for v in (4.80, 4.95)] == [12, 16] and [round(pct(base08, v)) for v in (4.0, 4.5)] == [-18, -8]

# ── dividends: each rate from the first filing found that states it in numbers ──
need("UT12", "Dividends per share of Common Stock | .32 | .27")
need("UT19", "We paid dividends of $.32 per share in the first quarter of 2008")
q4 = "Fourth quarter | 59.96 | 41.76 | .385 | 82.50 | 72.60 | .320"
DIV = [{"published": pub("UT12"), "source": "UT12", "quarterly": 0.32, "note": "$0.32 a quarter: 'Dividends per share of Common Stock | .32 | .27' (the Q3 2007 10-Q)"},
       {"published": pub("UT19"), "source": "UT19", "quarterly": 0.385, "note": f"$0.385 a quarter: '{need('UT19', q4)}' (high, low and dividend, the FY2008 annual report)"}]

# ── vintages ──
VT = {"UT9": ("UT9K", 37, "The aviation industry is cyclical, and capital spending by airlines and aircraft manufacturers may be influenced by a wide variety of factors", "which generated 37 percent of our revenues in 2006",
              "First quarter | 59.94 | 54.20 | .220 | 52.35 | 49.03 | .220", 0.265, "Fourth quarter | 67.47 | 61.80 | .265 | 58.89 | 49.29 | .220"),
      "UT14": ("UT14K", 37, "The aerospace industry is cyclical, and capital spending by airlines and aircraft manufacturers may be influenced by a wide variety of factors",
               "which generated approximately 37 percent of our consolidated revenues in 2007", None, 0.32, "Fourth quarter | 82.50 | 72.60 | .320 | 67.47 | 61.80 | .265"),
      "UT19": ("UT19K", 38, "are directly tied to the economic conditions in the commercial aviation and defense industries, which are cyclical in nature",
               "which generated approximately 38 percent of our consolidated revenues in 2008", None, 0.385, q4)}
BIZ = "UTC provides high technology products and services to the building systems and aerospace industries worldwide."
VINT = []
for sid in ("UT9", "UT14", "UT19"):
    y, k = TEN_K[sid], f"FY{TEN_K[sid] % 100:02d}"
    kid, _, cyc, share, _, dq, dq_row = VT[sid]
    for t in (BIZ, cyc, share):
        need(kid, t)
    need(sid, dq_row)
    eps, rev, sh, de, ds, srcs = history(ORDER[ORDER.index(sid):])
    s, o, d = SEG[sid], OWN[sid], FIVE[sid][y]
    names = [n for n in s if n != "Total segment"]
    assert names == NAMES, names
    t = s["Total segment"]
    doc = f"FY{y} 10-K"
    fcf = round((d["cfo"] - abs(o["capex"])) / 1000, 3)
    note99 = (" (1999's reported figure stays: its $1,120M of pretax restructuring and other charges are under the income without them, and no filing publishes an EPS excluding them)" if "1999" in eps else "")
    VINT.append({
        "published": pub(sid), "doc": doc, "sources": srcs + [kid], "company": COMPANY, "exchange": "NYSE", "symbol": "UTX",
        "business_line": "elevators, heating and cooling, fire and security, aircraft engines, aerospace systems, helicopters", "fy_label": k,
        "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in eps}, "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds, "eps_excluded": {},
        "shares_note": "average diluted shares, millions, on the share basis after the 2-for-1 splits of 1999 and 2005",
        "normalization": "diluted EPS from continuing operations before the cumulative effect of accounting changes, as reported, each year from the latest filing that reports it" + note99
                         + "; figures printed before the 2-for-1 split of June 2005 are halved",
        "one_off_test": ONE_OFF, "pe_window_start": f"{y - 9}-01-01",
        "prev_fy_op_margin": mg(t[1][0], t[0][0]), "prev_fy_op_margin_note": f"{k} segment operating profit ${t[1][0]:,.0f}M / segment revenues ${t[0][0]:,.0f}M ({doc})",
        "check_pretax_margin": mg(o["pt"], d["rev"]), "check_pretax_note": f"{k} income before income taxes and minority interests ${o['pt']:,.0f}M / revenues ${d['rev']:,.0f}M ({doc})",
        "tax_rate": r4(o["tx"] / o["pt"]), "tax_note": f"{k} income taxes ${o['tx']:,.0f}M / income before income taxes and minority interests ${o['pt']:,.0f}M ({doc})",
        "prev_fy_sales_growth": pct(FIVE[sid][y - 1]["rev"], d["rev"]), "dividend_annual": round(dq * 4, 4), "dividend_note": f"${dq:g} a quarter: '{dq_row}' (high, low and dividend, the FY{y} annual report)",
        "fcf_label": k, "fcf_b": fcf, "fcf_note": f"cash flow from operations ${d['cfo']:,.0f}M less capital expenditures ${abs(o['capex']):,.0f}M ({doc})",
        "cash_return_text": f"share repurchase ${o['rep']:,.0f}M in {y}",
        "groups": [[n, round(s[n][0][0] / 1000, 3), pct(s[n][0][1], s[n][0][0])] for n in names], "groups_basis": f"{k} segment revenues ({doc})",
        "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL", "kind_text": "A maker of building systems and aerospace products whose aerospace markets are cyclical",
        "why": f"'{BIZ}' The aerospace businesses, '{share}': '{cyc}' (the {doc}'s own word, so CYCLICAL; the kind changes the class label only)"})
for p in prints:                                # the full year of a Q4 release is the 10-K's that follows
    a = p.get("fy_actual")
    if a:
        v, y = next(v for v in VINT if v["fy_label"] == a["fy_label"]), str(a["fy"])
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            assert v[k][y] == a[k], (p["quarter"], k, v[k][y], a[k])
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["check_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"]
need("UT11", "United Technologies Corp. (NYSE:UTX)")
need("UT9K", "Common Stock ($1 par value) | New York Stock Exchange")

# ── prices: the quarterly highs and lows of the annual reports against Yahoo's series, each on the share basis of its own day ──
Q_ = [("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")]


def fr(c):
    """'67 13/16' or '54' or '82.08'"""
    p = c.replace("$", "").split()
    return float(p[0]) + (eval_frac(p[1]) if len(p) > 1 else 0)


eval_frac = lambda s: int(s.split("/")[0]) / int(s.split("/")[1])
pc, off_, cl, outside = 0, [], 0, []
for sid, (y1, y0) in {"UT1": (1998, 1997), "UT3": (2000, 1999), "UT4": (2001, 2000), "UT5": (2002, 2001), "UT6": (2003, 2002), "UT7": (2004, 2003), "UT8": (2005, 2004), "UT9": (2006, 2005),
                      "UT14": (2007, 2006), "UT19": (2008, 2007)}.items():
    load(sid)
    a = max(i for i, l in enumerate(ROWS[sid]) if re.search(r"(?i)comparative stock data", l))
    qs = [l for l in ROWS[sid][a:a + 20] if re.match(r"\s*(?:First|Second|Third|Fourth) quarter", l, re.I)][:4]
    assert len(qs) == 4, (sid, qs)
    for i, l in enumerate(qs):
        need(sid, l)
        v = re.findall(r"\d+ \d+/\d+|\d*\.\d+|\d+", re.sub(r"(?i)\s*\w+ quarter", "", l))
        assert len(v) == 6, (sid, l, v)
        for y, (hi, lo) in ((y1, v[:2]), (y0, v[3:5])):
            ds_ = [d for d in DAYS if f"{y}-{Q_[i][0]}" <= d <= f"{y}-{Q_[i][1]}"]
            f = f_(sid) * 1.0
            for d_ in ds_:                  # every close lies inside the printed quarterly range
                cl += 1
                c_ = PX[d_][2] * LATER
                if not fr(lo) / f * 0.998 <= c_ <= fr(hi) / f * 1.002:
                    outside.append((sid, d_, round(c_, 2), round(fr(lo) / f, 2), round(fr(hi) / f, 2)))
            for x, w in ((fr(hi) / f, max(PX[d][0] for d in ds_) * LATER), (fr(lo) / f, min(PX[d][1] for d in ds_) * LATER)):
                pc += 1
                if abs(x / w - 1) > 0.012:
                    off_.append((sid, y, i + 1, round(x, 2), round(w, 2)))
print("price checks:", pc, "quarterly highs and lows, off by more than 1.2%:", len(off_), "of them from 2005:", len([o for o in off_ if o[1] > 2004]), "|", cl, "closes, outside the printed range:", outside)

facts = {
    "_doc": "Dated facts for the RTX retrospectives (United Technologies Corporation in this range). Generated by retro/generators/rtx/gen_rtx.py from the filings: do not edit by hand (retro/README.md, 'RTX').",
    "ticker": "RTX", "company": COMPANY, "sources": SOURCES, "history_vintages": VINT, "prints": prints, "guides": guides, "dividends": DIV, "events": [], "company_names": [],
    "listings": [{"symbol": "UTX", "exchange": "NYSE", "published": pub("UT11"), "effective": pub("UT11"), "source": "UT11", "note": "United Technologies Corp. (NYSE:UTX)"}],
    "rule_t": RT, "splits": SPLITS, "distributions": [],
    "price_basis": "closes as traded: the daily series is adjusted for the 2-for-1 splits of 1999-05-18 and 2005-06-13, both before every date built; every per-share figure printed before a split is divided by it"}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(prints)} prints, {len(guides)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
print({k: (t["values"], t["thresholds"]) for k, t in RT.items()})
