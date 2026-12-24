#!/usr/bin/env python3
"""Generate retro/facts/KO.json (2008-2009) from The Coca-Cola Company's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the FY2004 10-K's summary for 1994-2002 prints its labels a page
earlier: read by position, its arithmetic asserted); every rate, margin, change and rule-T value is computed, never typed; every quoted
sentence is found in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings
public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 21344 <dir>
    python3 retro/tools/edgar.py fetch 21344 <dir> --from 1997-01-01 --to 2006-11-30 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 21344 <dir> --from 2000-01-01 --to 2006-11-30 --forms 8-K --acc 0000021344-00-000003 \
        0001047469-04-003942 0001047469-05-004004 0001104659-06-006325
    python3 retro/tools/edgar.py fetch 21344 <dir> --from 2006-12-01 --to 2009-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/ko/gen_ko.py --filings <dir> [--out retro/facts/KO.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ko.json

A later range adds a generator of its own that loads this sheet, asserts it unchanged and appends.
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "KO.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 21344
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("KO")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {}                                            # (high, low) as traded: Yahoo's figures times every factor after the day
for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"]):
    if h is not None:
        d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
        if "1997-01-01" <= d <= CUT:
            k = retro_tool.split_factor(chart, d)
            PX[d] = (h * k, l * k)
TDAYS = sorted(PX)
CHECK, TEXT, LAST_ROW = {}, {}, []


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    if s not in CHECK.setdefault(p, []):
        CHECK[p].append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^\$?\s*[—–-]$")


def cells(x):
    return [num(c) for c in (c.strip() for c in x.split("|")) if NUM.match(c)]


def row(p, label, n=None, after=None, nth=0):
    """The figures of the row whose first cell matches `label` (a regular expression), the nth such row after the line matching
    `after`: cells that are not figures are dropped, a dash is zero. n: how many figures the row must hold."""
    lines = text(p)[1]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = cells(x.split("|", 1)[1])
    assert n is None or len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def after_items(v, tol):
    """A reconciliation row: reported, the items impacting comparability, then the figure after considering them (the first cell that
    equals the sum of those before it). Returns (reported, after)."""
    j = next(j for j in range(1, len(v)) if abs(v[j] - sum(v[:j])) <= tol)
    return v[0], v[j]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {r[0]} (EDGAR gives the date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT, acc
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100, 2) + 0.0          # + 0.0: no "-0.0"
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
usd = lambda v: f"${v:.2f}"
NAME = "The Coca-Cola Company"

# ── sources: the decade's annual reports ─────────────────────────────────────────────────────────────────────────────────────
F98 = src("KO1", "0000021344-99-000005", f"{NAME} FY1998 10-K (exhibit 13)", "rule T: unit case volume 1997")
F99 = src("KO2", "0000021344-00-000009", f"{NAME} FY1999 10-K (exhibit 13)", "rule T: unit case volume 1998")
N99 = src("KO3", "0000021344-00-000003", "Coca-Cola 1999 results (8-K of 2000-01-26)", "the items in 1999's EPS (the one-off test)")
F00 = src("KO4", "0000021344-01-000005", f"{NAME} FY2000 10-K (exhibit 13)", "rule T: unit case volume 1999; the items in 2000's EPS (the one-off test)")
F01 = src("KO5", "0000021344-02-000011", f"{NAME} FY2001 10-K (exhibit 13)", "rule T: unit case volume 2000 and 2001")
F03 = src("KO6", "0001047469-04-005840", f"{NAME} FY2003 10-K", "rule T: unit case volume 2002")
F04 = src("KO7", "0001047469-05-005411", f"{NAME} FY2004 10-K", "history 1997-2000 (the eleven-year summary); rule T: 1997-2001 against the year before, unit case volume 2003")
F05 = src("KO8", "0001047469-06-002588", f"{NAME} FY2005 10-K", "history 2001 (Item 6); rule T: 2002 against 2001, unit case volume 2004")
N03 = src("KO9", "0001047469-04-003942", "Coca-Cola Q4 2003 results (8-K exhibits 99.1 and 99.2)", "2002's EPS after items impacting comparability; rule T: operating margin 2003")
N04 = src("KO10", "0001047469-05-004004", "Coca-Cola Q4 2004 results (8-K exhibit 99.1)", "2003's EPS after items impacting comparability; rule T: operating margin 2004")
N05 = src("KO11", "0001104659-06-006325", "Coca-Cola Q4 2005 results (8-K exhibit 99.1)", "2004's EPS after items impacting comparability; rule T: operating margin 2005")
N06 = src("KO12", "0001104659-07-010602", "Coca-Cola Q4 2006 results (8-K exhibit 99.1)", "2005's and 2006's EPS after items impacting comparability; rule T: operating margin 2006")
F06 = src("KO13", "0001047469-07-001328", f"{NAME} FY2006 10-K", "history vintage FY2006 (2002-2006); rule T: 2003-2006, unit case volume 2005 and 2006; the dividend; the 'why'")
F07 = src("KO17", "0001193125-08-041768", f"{NAME} FY2007 10-K", "history vintage FY2007 (2003-2007); the dividend; the 'why'")
F08 = src("KO23", "0001047469-09-001875", f"{NAME} FY2008 10-K", "history vintage FY2008 (2004-2008); the dividend; the 'why'")
K = "10-K__*.rows.txt"
E1 = "EX-99.1__*.rows.txt"
D = {F98: path("0000021344-99-000005", "EX-13.1__4"), F99: path("0000021344-00-000009", "EX-13.1__16"), N99: path("0000021344-00-000003", "EX-99__2"),
     F00: path("0000021344-01-000005", "EX-13.1__0005.txt"), F01: path("0000021344-02-000011", "EX-13.1__x13-1.txt"),
     F03: path("0001047469-04-005840", K), F04: path("0001047469-05-005411", K), F05: path("0001047469-06-002588", K),
     F06: path("0001047469-07-001328", K), F07: path("0001193125-08-041768", K), F08: path("0001047469-09-001875", K),
     N03: path("0001047469-04-003942", "EX-99.2__*.rows.txt"), N04: path("0001047469-05-004004", E1), N05: path("0001104659-06-006325", E1),
     N06: path("0001104659-07-010602", E1)}

# ── the ten-year figures: net operating revenues, cost of goods sold, SG&A, operating income, pre-tax income, taxes, diluted shares and
# diluted EPS before changes in accounting principles, $ millions, millions of shares ──
T = {}
ITEM6 = r"^SUMMARY OF OPERATIONS"
KEYS = ("rev", "cogs", "sga", "oi", "pt", "tax", "sh", "eps")
LAB = {"rev": "Net operating revenues", "cogs": "Cost of goods sold", "sga": "Selling, general and administrative expenses", "oi": "Operating income",
       "pt": r"Income before income taxes( and changes in accounting principles)?", "tax": "Income taxes",
       "sh": "Average shares outstanding assuming dilution",
       "eps": r"Net income before changes in accounting principles — diluted|Diluted net income"}
for sid, last in ((F05, 2005), (F06, 2006), (F07, 2007), (F08, 2008)):
    ys = [str(last - k) for k in range(5)]
    T[sid] = {k: dict(zip(ys, row(D[sid], LAB[k], 5, after=ITEM6))) for k in KEYS}
# the FY2004 10-K's summary: 2004-2003 labelled, then the unlabelled columns 2002-1994 in the same line order
lines = text(D[F04])[1]
h = next(i for i, x in enumerate(lines) if x.startswith("2002 | 4,5 | 2001 | 6 | 2000 | 1999"))
first = [x.split("|")[0].strip() for x in lines[next(i for i, x in enumerate(lines) if re.search(ITEM6, x)) + 1:][:24]]
want = {"rev": "Net operating revenues", "cogs": "Cost of goods sold", "sga": "Selling, general and administrative expenses", "oi": "Operating income",
        "pt": "Income before income taxes and changes in accounting principles", "tax": "Income taxes",
        "sh": "Average shares outstanding assuming dilution", "eps": "Net income before changes in accounting principles—diluted"}
order = [x for x in first if x != "PER SHARE DATA"]        # the heading has no line in the second table
ys = [str(2002 - k) for k in range(9)]
T[F04] = {}
for k in KEYS:
    x = re.sub(r"\s+", " ", lines[h + 1 + order.index(want[k])]).strip()
    v = cells(x)
    assert len(v) == 9, (k, x)
    CHECK.setdefault(D[F04], []).append(x)
    T[F04][k] = dict(zip(ys, v))
gp = cells(lines[h + 1 + order.index("Gross profit")])
for y, g in zip(ys, gp):                                   # the positions hold: revenues less cost of goods sold is gross profit
    assert abs(T[F04]["rev"][y] - T[F04]["cogs"][y] - g) < 0.5, y
t4 = row(D[F04], "Net operating revenues", after=ITEM6)
T[F04]["rev"].update({"2004": t4[-2], "2003": t4[-1]})

# ── EPS and operating income after considering items impacting comparability: each Q4 release's full-year reconciliation ──
DEPS = r"Diluted Net Income Per Share( Before Cumulative Effect)?"
OI = r"Operating Income( \(\d\)(, \(\d\))*)?"
REC = r"Items Impacting Comparability"


def recon(p, label, tol, reported):
    """every reconciliation row of `label` whose reported figure is `reported`: the figure after the items, which must agree"""
    out = set()
    for x in text(p)[1]:
        x = re.sub(r"\s+", " ", x).strip()
        if "|" in x and re.fullmatch(label, x.split("|")[0].strip()):
            v = cells(x.split("|", 1)[1])
            if v and abs(v[0] - reported) < 1e-9 and len(v) >= 3:
                try:
                    out.add(after_items(v, tol)[1])
                except StopIteration:
                    continue
                CHECK.setdefault(p, []).append(x)
                LAST_ROW.append(x)
    assert len(out) == 1, (os.path.basename(p), label, reported, out)
    return out.pop()


COMP = {}                                          # {year: (source, EPS after the items, GAAP EPS)}
ADJOI = {}                                         # {source: {year: (operating income after the items, revenues)}}
x = re.sub(r"\s+", " ", next(x for x in text(D[N03])[1] if x.startswith("Diluted Net Income Per Share Before Cumulative Effect |"))).strip()
CHECK.setdefault(D[N03], []).append(x)
v = cells(x.split("|", 1)[1])
i = v.index(1.60)                                  # two years side by side: 2003, then 2002 before the cumulative effect
assert after_items(v[:i], 0.021) == (1.77, 1.95) and after_items(v[i:], 0.011) == (1.60, 1.66), v
COMP["2002"] = (N03, 1.66, 1.60)
for y, s, g in (("2003", N04, 1.77), ("2004", N05, 2.00), ("2005", N06, 2.04), ("2006", N06, 2.16)):
    COMP[y] = (s, recon(D[s], DEPS, 0.021, g), g)
x = re.sub(r"\s+", " ", next(x for x in text(D[N03])[1] if x.startswith("Operating Income | 5,221"))).strip()
CHECK[D[N03]].append(x)
v = cells(x.split("|", 1)[1])
i = v.index(5458)
ADJOI[N03] = {"2003": (after_items(v[:i], 1)[1], 21044.0), "2002": (after_items(v[i:], 1)[1], 19564.0)}
for s, a, b, ra, rb, ea, eb in ((N04, "2004", "2003", 5698, 5221, 21962.0, 21044.0), (N05, "2005", "2004", 6085, 5698, 23104.0, 21742.0),
                                (N06, "2006", "2005", 6308, 6085, 24088.0, 23104.0)):
    ADJOI[s] = {a: (recon(D[s], OI, 1, ra), ea), b: (recon(D[s], OI, 1, rb), eb)}
    assert row(D[s], "Net Operating Revenues", after=r"^(Twelve Months Ended|Year Ended|.*Year Ended|THE YEAR)", nth=0) is not None
for s, ys_ in ADJOI.items():                       # the revenues of each release's own full-year columns
    for y, (_, r) in ys_.items():
        assert f"{r:,.0f}" in text(D[s])[0], (s, y, r)
quote(D[N03], "Items to consider for comparability include primarily charges, gains, and accounting changes.")

# ── rule T over 1997-2006, the decade of the vintage public on 2008-01-04: each change from the latest 10-K published by then that
# tabulates both years; the operating margin from the Q4 releases' figures after the items where they give both years ──
VOL = {}


def vol(y, sid, s, v):
    quote(D[sid], s)
    VOL[y] = (sid, v)


vol("1997", F98, "our worldwide unit case volume increased 6 percent in 1998, on top of a 9 percent increase in 1997.", 9)
vol("1998", F99, "worldwide unit case volume increased nearly 2 percent in 1999, on top of a 6 percent increase in 1998.", 6)
vol("1999", F00, "Our worldwide unit case volume increased 4 percent in 2000, on top of a 2 percent increase in 1999.", 2)
vol("2000", F01, "Our worldwide unit case volume increased 4 percent in 2001, on top of a 4 percent increase in 2000.", 4)
VOL["2001"] = (F01, 4)
i = next(i for i, x in enumerate(text(D[F03])[1]) if x.startswith("Worldwide |"))
assert "2003 vs. 2002 | 2002 vs. 2001" in text(D[F03])[1][i - 1], text(D[F03])[1][i - 1]
VOL["2002"] = (F03, int(row(D[F03], "Worldwide", 2)[1]))
i = next(i for i, x in enumerate(text(D[F04])[1]) if x.startswith("Worldwide |"))
assert text(D[F04])[1][i - 1].startswith("2004 vs. 2003 | 2003 vs. 2002")
VOL["2003"] = (F04, int(row(D[F04], "Worldwide", 2)[1]))


def wide(p):
    """the 'Worldwide' row of the two-year volume table: unit cases (year, year before), percent"""
    ls = text(p)[1]
    i = next(i for i, x in enumerate(ls) if x.startswith("Worldwide |"))
    assert "Unit Cases" in ls[i - 1], ls[i - 1]
    v = [int(x.strip().rstrip("%")) for x in ls[i].split("|")[1:]]
    CHECK.setdefault(p, []).append(ls[i])
    return v[0], v[2]


VOL["2004"] = (F05, wide(D[F05])[1])
VOL["2006"], VOL["2005"] = (F06, wide(D[F06])[0]), (F06, wide(D[F06])[1])
VY = {F06: wide(D[F06])[0], F07: wide(D[F07])[0], F08: wide(D[F08])[0]}      # the vintages' own year

RT = {k: {"unit": u, "lower_is_better": lo, "values": {}, "raw": {}} for k, u, lo in
      (("volume", 1, False), ("gross", 10, False), ("revenue", 1, False), ("sga_gap", 1, True), ("margin", 10, False))}
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    RT["volume"]["raw"][b] = {"source": VOL[b][0], "stated_pct": VOL[b][1]}
    RT["volume"]["values"][b] = VOL[b][1]
    sid = [s for s in (F04, F05, F06) if a in T[s]["cogs"] and b in T[s]["cogs"]][-1]
    t = T[sid]
    r, c, g, o = [[t[k][a], t[k][b]] for k in ("rev", "cogs", "sga", "oi")]
    RT["gross"]["raw"][b] = {"source": sid, "revenue_m": r, "cogs_m": c}
    RT["gross"]["values"][b] = round((c[0] / r[0] - c[1] / r[1]) * 10000 + 0.0, 1)
    RT["revenue"]["raw"][b] = {"source": sid, "revenue_m": r}
    RT["revenue"]["values"][b] = pct(*r)
    RT["sga_gap"]["raw"][b] = {"source": sid, "revenue_m": r, "sga_m": g}
    RT["sga_gap"]["values"][b] = round((g[1] / g[0] - r[1] / r[0]) * 100 + 0.0, 2)
    if y >= 2003:
        sid = {2003: N03, 2004: N04, 2005: N05, 2006: N06}[y]
        o, r = [ADJOI[sid][a][0], ADJOI[sid][b][0]], [ADJOI[sid][a][1], ADJOI[sid][b][1]]
    RT["margin"]["raw"][b] = {"source": sid, "operating_income_m": o, "revenue_m": r,
                              "basis": "after considering items impacting comparability" if y >= 2003 else "as reported"}
    RT["margin"]["values"][b] = round((o[1] / r[1] - o[0] / r[0]) * 10000 + 0.0, 1)
for k, r in RT.items():
    v = sorted(r["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if r["lower_is_better"] else (v[0], v[-1])
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]  # noqa: E731
    r["thresholds"] = {"BEAR": f(worst + (worst - med)), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}

# ── the one-off test (the AAPL FY2002 test and its mirror), per share after tax, on the items the filings list ───────────────
quote(D[N99], "For the full year, diluted earnings per share were $0.98. The full year results include $0.31 per share after tax related to asset "
      "write-downs in certain countries, approximately $0.06 per share after tax related to the impact of the European product withdrawal, and "
      "$0.01 per share after tax associated with one-time charges by certain equity investees.")
quote(D[N99], "In 1998, diluted earnings per share were $1.42, including net $0.02 per share driven primarily by bottling transactions.")
for s in ("approximately $405 million ($.16 per share after income taxes, basic and diluted)",
          "$275 million ($.08 per share after income taxes, basic and diluted)", "$191 million ($.05 per share after income taxes, basic and diluted)",
          "a gain of $118 million ($.05 per share after income taxes, basic and diluted)", "approximately $94 million ($.03 per share after income taxes",
          "$30 million ($.01 per share after income taxes", "$290 million ($.08 per share after income taxes, basic and diluted)",
          "approximately $188 million ($.05 per share after income taxes", "approximately $463 million ($.19 per share after income taxes"):
    quote(D[F00], s)
ONE = {"1999": round(.31 + .06 + .01, 2), "2000": round(.16 + .08 + .05 - .05 + .03 + .01 + .08 + .05 + .19, 2)}
for y, x in ONE.items():
    e = T[F04]["eps"][y]
    assert e / (e + x) > 0.5, y                    # charges listed: reported EPS over half the EPS without them, so the year stays
t97 = lines[h + 1 + order.index("Gains on issuances of stock by equity investees")]
g97 = cells(t97)[5] + cells(lines[h + 1 + order.index("Other income (loss)—net")])[5]
assert g97 == 946 and T[F04]["pt"]["1997"] / (T[F04]["pt"]["1997"] - g97) < 2      # 1997's gains: under the mirror test's double
for y, (s, c, g) in COMP.items():
    assert 0.5 < g / c < 2, y
TESTS = {"1997": f"gains on issuances of stock by equity investees and other income of ${g97:,.0f}M in ${T[F04]['pt']['1997']:,.0f}M of pre-tax income (FY2004 10-K): kept",
         "1998": "a net $0.02 of gains in $1.42 (8-K of 2000-01-26): kept",
         "1999": f"$0.98 against $0.38 of listed charges (8-K of 2000-01-26): {0.98 / 1.36 * 100:.0f}% of the EPS without them, kept",
         "2000": f"$0.88 against a net ${ONE['2000']:.2f} of listed items (FY2000 10-K, exhibit 13): {0.88 / (0.88 + ONE['2000']) * 100:.0f}% of the EPS without them, kept"}

# ── history vintages: each year from the latest filing that reports it ───────────────────────────────────────────────────────
NORM = ("diluted EPS before changes in accounting principles; from 2002 the company's figure 'after considering items impacting comparability' "
        "(each Q4 release: impairments, restructuring, equity investees' items, transaction gains, certain tax matters; the PEP rule), before 2002 "
        "GAAP, as no filing read gives the year's figure without its items")


def hist(last, order_):
    o = {"eps_normalized": {}, "eps_sources": {}, "eps_gaap": {}, "revenue_usd_b": {}, "revenue_sources": {}, "diluted_shares_m": {}, "shares_sources": {}}
    for y in range(last - 9, last + 1):
        k = str(y)
        s = [s for s in order_ if k in T[s]["eps"]][-1]
        o["eps_gaap"][k] = T[s]["eps"][k]
        o["eps_normalized"][k], o["eps_sources"][k] = (COMP[k][1], COMP[k][0]) if k in COMP else (T[s]["eps"][k], s)
        if k in COMP:
            assert COMP[k][2] == T[s]["eps"][k], (k, "the reconciled year's GAAP EPS is the 10-K's")
        o["revenue_usd_b"][k], o["revenue_sources"][k] = round(T[s]["rev"][k] / 1e3, 6), s
        o["diluted_shares_m"][k], o["shares_sources"][k] = T[s]["sh"][k], s
    return o


def why(sid, *sentences):
    label = {F06: "FY2006", F07: "FY2007", F08: "FY2008"}[sid]
    assert not re.search(r"cyclical", text(D[sid])[0], re.I), sid
    return " ".join(f"'{quote(D[sid], s)}'" for s in sentences) + (f" (the {label} 10-K's own words; it does not call its business or its markets "
                                                                   "cyclical, so DURABLE, the MU rule)")


def third(p, nth):
    """the segment note's third-party revenues by segment, the footnote mark out"""
    v = row(p, "Third party", nth=nth)
    return v


def vint(sid, last, order_, names, whys, rel, rel_oi):
    p, t = D[sid], T[sid]
    y, y0 = str(last), str(last - 1)
    fl = f"FY{last % 100:02d}"
    seg = []
    for nth in (0, 1):
        v = third(p, nth)
        if len(v) == len(names) + 3:               # a footnote mark after the segment with Japan
            assert v.pop(names.index(FOOT[sid]) + 1) == 1, v
        assert len(v) == len(names) + 2 and v[-2] == 0 and abs(sum(v[:-1]) - v[-1]) < 0.5, (sid, v)
        seg.append(v[:-2])
    assert (sum(seg[0]), sum(seg[1])) == (t["rev"][y], t["rev"][y0]), sid
    cf = row(p, "Net cash provided by operating activities", 3)[0]
    cx = -row(p, "Purchases of property, plant and equipment", nth=0)[0] if sid != F06 else -row(p, "Purchases of property, plant and equipment")[0]
    ca, ms = row(p, "Cash and cash equivalents", 2)[0], row(p, "Marketable securities", 2)[0]
    oi = recon(D[rel], OI, 1, t["oi"][y]) if rel in D else rel_oi
    v = {"company": NAME, "exchange": "NYSE", "business_line": "nonalcoholic beverage concentrates, syrups and finished beverages",
         "margin_signal_name": "Operating margin change", **hist(last, order_), "eps_excluded": {}, "one_off_test": {k: x for k, x in TESTS.items() if int(k) > last - 10},
         "published": SOURCES[sid]["published"], "sources": [], "fy_label": fl, "pe_window_start": None,
         "prev_fy_margin": round(oi / t["rev"][y] * 100, 2),
         "prev_fy_margin_note": f"{fl} operating income after items impacting comparability ${oi:,.0f}M (GAAP ${t['oi'][y]:,.0f}M) / net operating revenues "
                                f"${t['rev'][y]:,.0f}M (Q4 {last} release)",
         "check_pretax_margin": round(t["pt"][y] / t["rev"][y] * 100, 2), "check_note": f"{fl} GAAP income before income taxes ${t['pt'][y]:,.0f}M / net operating revenues",
         "tax_rate": round(t["tax"][y] / t["pt"][y], 4), "tax_note": f"{fl} income taxes ${t['tax'][y]:,.0f}M / GAAP pre-tax ${t['pt'][y]:,.0f}M (FY{last} 10-K)",
         "prev_fy_sales_growth": pct1(t["rev"][y0], t["rev"][y]), "prev_fy_volume": VY[sid], "franchise_source": f"FY{last} 10-K",
         "cash_b": round((ca + ms) / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
         "fcf_note": f"operating cash flow ${cf:,.0f}M less purchases of property, plant and equipment ${cx:,.0f}M (FY{last} 10-K)",
         "groups": [[n, round(a / 1e3, 6), pct1(b, a)] for n, a, b in zip(names, *seg)],
         "groups_basis": f"{fl} revenues from third parties by operating segment (FY{last} 10-K)", "kind": "DURABLE", "why": why(sid, *whys),
         "normalization": NORM + "; " + ", ".join(f"{k} {usd(COMP[k][1])} (GAAP {usd(COMP[k][2])})" for k in sorted(COMP) if int(k) <= last)}
    v["sources"] = [sid] + sorted(({*v["eps_sources"].values(), *v["revenue_sources"].values(), *v["shares_sources"].values(), rel} |
                                   ({N99, F00} if last <= 2009 else set())) - {sid}, key=lambda s: int(s[2:]))
    return v


FOOT = {F06: "North Asia, Eurasia and Middle East", F07: "Pacific", F08: "Pacific"}
BIZ = "The Coca-Cola Company is the largest manufacturer, distributor and marketer of nonalcoholic beverage concentrates and syrups in the world."
RIV = "The nonalcoholic beverages segment of the commercial beverages industry is highly competitive."

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (mid-July)", 2: "Q3 print (mid-October)", 3: "Q4 and full-year print (mid-February)", 4: "Q1 print (mid-April)"}


def prt(sid, acc, q, fy, release, vquote, volume, fxquote, fx, reval, eps_gaap, structural, fya=None):
    p = path(acc, E1)
    quarter = f"Q{q} {fy}"
    src(sid, acc, f"Coca-Cola {quarter} results (8-K exhibit 99.1)", f"{quarter}: unit case volume, net operating revenues, costs, operating income and EPS "
        "as reported and after items impacting comparability, cash and debt")
    D[sid] = p
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, (quarter, when)
    k0 = len(LAST_ROW)
    three = lambda lab: row(p, lab, after=r"^Three Months Ended$")[:2]  # noqa: E731
    rev, cogs, sga, pt = (three(x) for x in ("Net Operating Revenues", "Cost of goods sold", "Selling, general and administrative expenses", "Income Before Income Taxes"))
    oi = three("Operating Income")
    assert pct1(rev[1], rev[0]) - 0.55 < reval < pct1(rev[1], rev[0]) + 0.55, (quarter, rev, reval)
    adj = [recon(p, OI, 1, oi[0]), recon(p, OI, 1, oi[1])]
    e = row(p, r"Diluted Net Income Per Share ?\*", after=r"^Three Months Ended$")[:2]
    assert e == list(eps_gaap), (quarter, e)
    ec = []
    for g, r in zip(e, oi):                        # the reconciliation tables: the quarter's, then the year-ago quarter's
        i = next(i for i, x in enumerate(text(p)[1]) if is_recon(p, i, x, r, g))
        x = next(x for x in text(p)[1][i:] if re.match(r"Diluted Net Income Per Share \|", x))
        x = re.sub(r"\s+", " ", x).strip()
        CHECK.setdefault(p, []).append(x)
        LAST_ROW.append(x)
        rr, a = after_items(cells(x.split("|", 1)[1]), 0.021)
        assert rr == g, (quarter, x)
        ec.append(a)
    sh = row(p, r"Average Shares Outstanding ?[—-] ?Diluted ?\*", after=r"^Three Months Ended$")[0]
    bs = r"Condensed Consolidated Balance Sheets"
    cash, ms = row(p, "Cash and cash equivalents", 2, after=bs)[0], row(p, "Marketable securities", 2, after=bs)[0]
    debt = [row(p, x, 2, after=bs)[0] for x in ("Loans and notes payable", "Current maturities of long-term debt", "Long-Term Debt")]
    quote(p, vquote)
    assert re.search(rf"\b{volume} percent", vquote), quarter
    quote(p, fxquote)
    gm, gm0 = (1 - cogs[0] / rev[0]) * 100, (1 - cogs[1] / rev[1]) * 100
    m, m0 = adj[0] / rev[0] * 100, adj[1] / rev[1] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cogs[0], "cogs_prior_m": cogs[1], "sga_m": sga[0], "sga_prior_m": sga[1],
                 "oi_m": adj[0], "oi_prior_m": adj[1], "oi_gaap_m": oi[0], "oi_gaap_prior_m": oi[1], "stated_growth": reval, "stated_currency": fx},
         "rows": LAST_ROW[k0:], "volume_pct": volume, "volume_quote": vquote, "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]),
         "sales_exfx_pct": reval - fx, "structural_pts": structural, "gross_margin": round(gm, 2), "gross_margin_prior": round(gm0, 2), "gross_bp": round((gm - gm0) * 100 + 0.0, 1),
         "sga_pct": pct1(sga[1], sga[0]), "sga_gap": round((sga[0] / sga[1] - rev[0] / rev[1]) * 100 + 0.0, 1), "op_margin": round(m, 2), "op_margin_prior": round(m0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": ec[0], "eps_q_prior": ec[1], "eps_q_gaap": e[0], "eps_q_gaap_prior": e[1],
         "eps_pct": pct1(ec[1], ec[0]), "diluted_shares_m": sh, "cash_b": round((cash + ms) / 1000, 3),
         "debt_note": f"loans, notes and long-term debt ${sum(debt) / 1e3:.3f}B",
         "rev_note": f"net operating revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier; {reval - fx:+d}% excluding currency ('{fxquote}')",
         "volume_note": f"unit case volume {volume:+d}% ('{vquote}')",
         "margin_note": f"operating income after items impacting comparability ${adj[0]:,.0f}M vs ${adj[1]:,.0f}M (GAAP ${oi[0]:,.0f}M vs ${oi[1]:,.0f}M)",
         "eps_note": f"diluted EPS after items impacting comparability {usd(ec[0])} vs {usd(ec[1])} (GAAP {usd(e[0])} vs {usd(e[1])})", "next_print": NEXT[q]}
    if fya:
        ye = r"^Year Ended$"
        yr = {k: row(p, lab, after=ye)[:2] for k, lab in (("rev", "Net Operating Revenues"), ("oi", "Operating Income"), ("pt", "Income Before Income Taxes"), ("tax", "Income taxes"))}
        g = row(p, r"Diluted Net Income Per Share ?\*", after=ye)[:2]
        shy = row(p, r"Average Shares Outstanding ?[—-] ?Diluted ?\*", after=ye)[0]
        cf, cx = row(p, "Net cash provided by operating activities", 2)[0], -row(p, "Purchases of property, plant and equipment", 2)[0]
        c, oa = recon(p, DEPS, 0.021, g[0]), recon(p, OI, 1, yr["oi"][0])
        quote(p, fya["quote"])
        assert usd(c) in fya["quote"] and usd(g[0]) in fya["quote"], (c, g)
        assert re.search(rf"\b{fya['volume']} percent", quote(p, fya["vquote"]))
        fl = f"FY{fy % 100:02d}"
        COMP[str(fy)] = (sid, c, g[0])
        if g[1] in [x[2] for x in COMP.values()]:
            assert recon(p, DEPS, 0.021, g[1]) == COMP[str(fy - 1)][1], "the prior year's figure is unchanged"
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps": c, "eps_gaap": g[0], "revenue_usd_b": round(yr["rev"][0] / 1000, 6), "diluted_shares_m": shy,
                          "margin": round(oa / yr["rev"][0] * 100, 2), "margin_note": f"{fl} operating income after items impacting comparability ${oa:,.0f}M (GAAP "
                          f"${yr['oi'][0]:,.0f}M) / net operating revenues ${yr['rev'][0]:,.0f}M (Q4 {fy} release)",
                          "check_pretax_margin": round(yr["pt"][0] / yr["rev"][0] * 100, 2), "check_note": f"{fl} GAAP income before income taxes ${yr['pt'][0]:,.0f}M / net operating revenues",
                          "tax_rate": round(yr["tax"][0] / yr["pt"][0], 4), "tax_note": f"{fl} income taxes ${yr['tax'][0]:,.0f}M / GAAP pre-tax ${yr['pt'][0]:,.0f}M (Q4 {fy} release)",
                          "sales_growth": pct1(yr["rev"][1], yr["rev"][0]), "volume": fya["volume"], "cash_b": d["cash_b"], "fcf_b": round((cf - cx) / 1000, 3),
                          "fcf_note": f"operating cash flow ${cf:,.0f}M less purchases of property, plant and equipment ${cx:,.0f}M (Q4 {fy} release)",
                          "note": f"{usd(c)} after items impacting comparability (GAAP {usd(g[0])}): '{fya['quote']}'"}
        d["rows"] = LAST_ROW[k0:]
    PR.append(d)


def is_recon(p, i, x, oi, eps):
    """line i is the operating income row of the reconciliation table with this GAAP operating income and GAAP diluted EPS"""
    if "|" not in x or not re.fullmatch(OI, re.sub(r"\s+", " ", x.split("|")[0]).strip()):
        return False
    v = cells(x.split("|", 1)[1])
    if len(v) < 3 or v[0] != oi or not any(abs(v[j] - sum(v[:j])) <= 1 for j in range(1, len(v))):
        return False
    e = next(x for x in text(p)[1][i:] if re.match(r"Diluted Net Income Per Share \|", x))
    return cells(e.split("|", 1)[1])[0] == eps


prt("KO14", "0001104659-07-054278", 2, 2007, "Jul 17", "Unit case volume increased 6 percent in the second quarter and 6 percent year-to-date.", 6,
    "a 3 percent positive currency impact", 3, 19, (0.80, 0.78), 7)
prt("KO15", "0001047469-07-007701", 3, 2007, "Oct 17", "Unit case volume increased 6 percent in the third quarter", 6, "a 4 percent positive currency impact", 4, 19,
    (0.71, 0.62), 8)
prt("KO16", "0001193125-08-028404", 4, 2007, "Feb 13", "Unit case volume increased 5 percent in the quarter and 6 percent for the year.", 5, "an 8 percent currency benefit", 8, 24,
    (0.52, 0.29), 8, {"quote": "Earnings per share for the year were $2.57, an increase of 19 percent versus the prior year on a reported basis, and $2.70 after considering items "
                      "impacting comparability, an increase of 14 percent.", "volume": 6, "vquote": "Unit case volume increased 5 percent in the quarter and 6 percent for the year."})
prt("KO18", "0001104659-08-024631", 1, 2008, "Apr 16", "Unit case volume increased 6 percent in the quarter", 6, "a 9 percent currency benefit", 9, 21, (0.64, 0.54), 5)
prt("KO19", "0001104659-08-046008", 2, 2008, "Jul 17", "Unit case volume increased 3 percent in the second quarter and 4 percent year-to-date", 3,
    "a 9 percent positive currency impact", 9, 17, (0.61, 0.80), 2)
prt("KO21", "0001104659-08-064152", 3, 2008, "Oct 15", "Unit case volume increased 5 percent in the third quarter and 4 percent year-to-date", 5,
    "a 6 percent positive currency impact", 6, 9, (0.81, 0.71), -2)
prt("KO22", "0001104659-09-008570", 4, 2008, "Feb 12", "Strong worldwide unit case volume with 4 percent growth in the quarter and 5 percent growth for the full year.", 4,
    "a 7 percent negative currency impact", -7, -3, (0.43, 0.52), -4,
    {"quote": "Earnings per share for the year were $2.49 on a reported basis. After considering items impacting comparability, earnings per share for the year were $3.15, an increase "
     "of 17 percent.", "volume": 5, "vquote": "Strong worldwide unit case volume with 4 percent growth in the quarter and 5 percent growth for the full year."})
prt("KO24", "0001104659-09-025109", 1, 2009, "Apr 21", "Solid worldwide unit case volume growth of 2 percent in the quarter", 2, "a 10 percent negative currency impact", -10, -3,
    (0.58, 0.64), -2)
prt("KO26", "0001104659-09-043953", 2, 2009, "Jul 21", "Strong worldwide unit case volume growth of 4 percent in the quarter and 3 percent year-to-date", 4,
    "a 9 percent negative currency impact", -9, -9, (0.88, 0.61), -2)
prt("KO28", "0001104659-09-059483", 3, 2009, "Oct 20", "solid worldwide unit case volume growth of 2 percent in the quarter and year-to-date", 2,
    "a 6 percent negative currency impact", -6, -4, (0.81, 0.81), -1)
for sid, n in (("KO24", 7), ("KO26", 0), ("KO28", 2)):       # 2009: the releases state the growth excluding currency themselves
    quote(D[sid], f"Currency neutral net operating revenue growth after considering items impacting comparability is {n}%.")
    assert next(p for p in PR if p["source"] == sid)["sales_exfx_pct"] == n
for sid, s in (("KO14", "a 7 percent increase from structural changes"), ("KO15", "an 8 percent increase from structural changes"), ("KO16", "an 8 percent benefit from structural change"),
               ("KO18", "a 5 percent increase from structural changes"), ("KO19", "a 2 percent increase from structural changes"), ("KO21", "a 2 percent decrease from structural changes"),
               ("KO22", "a 4 percent decrease from structural changes"), ("KO24", "a 2 percent decrease from structural changes"), ("KO26", "a 2 percent negative impact from structural changes"),
               ("KO28", "a 1 percent negative impact from a structural change")):
    quote(D[sid], s)

V = [vint(F06, 2006, [F04, F05, F06], ["Africa", "East, South Asia and Pacific Rim", "European Union", "Latin America", "North America", "North Asia, Eurasia and Middle East",
                                       "Bottling Investments", "Corporate"],
          [BIZ, RIV, "Obesity concerns may reduce demand for some of our products."], N06, None),
     vint(F07, 2007, [F04, F05, F06, F07], ["Africa", "Eurasia", "European Union", "Latin America", "North America", "Pacific", "Bottling Investments", "Corporate"],
          [BIZ, RIV, "Obesity and other health concerns may reduce demand for some of our products."], "KO16", None),
     vint(F08, 2008, [F04, F05, F06, F07, F08], ["Eurasia and Africa", "Europe", "Latin America", "North America", "Pacific", "Bottling Investments", "Corporate"],
          [BIZ, RIV, "Obesity and other health concerns may reduce demand for some of our products."], "KO22", None)]
for v, qtr in ((V[1], "Q4 2007"), (V[2], "Q4 2008")):         # the 10-K's year is the release's
    a = next(p for p in PR if p["quarter"] == qtr)["fy_actual"]
    y = str(a["fy"])
    for k, w in (("eps", v["eps_normalized"][y]), ("revenue_usd_b", v["revenue_usd_b"][y]), ("diluted_shares_m", v["diluted_shares_m"][y]), ("margin", v["prev_fy_margin"]),
                 ("tax_rate", v["tax_rate"]), ("fcf_b", v["fcf_b"]), ("volume", v["prev_fy_volume"]), ("check_pretax_margin", v["check_pretax_margin"])):
        assert a[k] == w, (qtr, k, a[k], w)

# ── what the releases say of the year ahead: no revenue, EPS or margin guide in numbers (display only) ──
GUIDES = []
UNUSED = "a tax rate, no input of method r2"


def outlook(sid, fy, s, unused=UNUSED):
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" results")[0].replace("Coca-Cola ", "") + " release",
                   "display": quote(D[sid], s), "unused": unused})


outlook("KO15", 2007, "The Company now anticipates that its underlying effective tax rate on operations for the full year 2007 will be approximately 22.0 percent.")
outlook("KO15", 2008, "For 2008, the Company anticipates that its underlying effective tax rate on operations will be 22.0 to 22.5 percent.")
outlook("KO16", 2008, "The Company anticipates that its underlying effective tax rate on operations for the full year 2008 will be approximately 22.0 to 22.5 percent.")
outlook("KO18", 2008, "the Company currently expects a favorable currency impact on 2008 operating income in the mid single-digit range.",
        "a currency effect in words, one component of operating income, no field")
for sid in ("KO19", "KO21"):
    outlook(sid, 2008, "The Company anticipates that its underlying effective tax rate on operations for the full year 2008 will be 22.0 percent.")
outlook("KO22", 2009, "The Company anticipates that its underlying effective tax rate on operations for the full year 2009 will be approximately 23.0 to 24.0 percent.")
outlook("KO24", 2009, "The Company estimates that its underlying effective tax rate on operations for the full year 2009 will be approximately 23.5 percent.")
LT = "a long-term growth target the filing states no number for, not a guide for the year"
outlook("KO26", 2009, "Excluding the impact of these divestitures, our comparable currency neutral net operating revenues increased 6 percent year-to-date, in line with our "
        "long-term growth target.", LT)
outlook("KO28", 2009, "Excluding the impact of this divestiture, our comparable currency neutral net revenues increased 5 percent year-to-date, in line with our long-term growth "
        "target.", LT)

# ── dividends and repurchases, dated records: the rate from the first filing read that states it ──
src("KO25", "0001047469-09-004778", "Coca-Cola Q1 2009 10-Q", "repurchases; the Huiyuan offers declined")
src("KO27", "0001047469-09-007013", "Coca-Cola Q2 2009 10-Q", "repurchases")
src("KO29", "0001047469-09-009286", "Coca-Cola Q3 2009 10-Q", "repurchases")
for sid, acc in (("KO25", "0001047469-09-004778"), ("KO27", "0001047469-09-007013"), ("KO29", "0001047469-09-009286")):
    D[sid] = path(acc, "10-Q__*.rows.txt")
QD = {.34: (F06, "At its February 2007 meeting, our Board of Directors increased our quarterly dividend by 10 percent, raising it to $0.34 per share"),
      .38: (F07, "At its February 2008 meeting, our Board of Directors increased our quarterly dividend by 12 percent, raising it to $0.38 per share"),
      .41: (F08, "At its February 2009 meeting, our Board of Directors increased our quarterly dividend by 8 percent, raising it to $0.41 per share")}
DIV = []


def cap(sid, q, s):
    fs, fq = QD[q]
    quote(D[fs], fq)
    DIV.append({"published": SOURCES[sid]["published"], "source": sid, "rate_source": fs, "quarterly": q, "note": f"${q:.2f} a quarter: '{fq}' ({SOURCES[fs]['title'].replace(NAME + ' ', '')})",
                "capital": f"dividend ${q:.2f} a quarter; repurchases: '{quote(D[sid], s)}' ({SOURCES[sid]['title'].replace(NAME + ' ', '').replace('Coca-Cola ', '').replace(' results (8-K exhibit 99.1)', ' release')})"})


cap(F06, .34, "On July 20, 2006, the Board of Directors authorized a new share repurchase program (the \"2006 Plan\") of up to 300 million shares of the Company's common stock.")
cap("KO15", .34, "Year-to-date, the Company repurchased $1.6 billion of its stock and intends to repurchase a total of $1.75 to $2.0 billion of its stock for the full year.")
cap("KO16", .34, "For 2008, the Company plans to repurchase $1.5 to $2.0 billion of its own stock.")
cap(F07, .38, "On July 20, 2006, the Board of Directors of the Company authorized a new share repurchase program of up to 300 million shares of the Company’s common stock.")
cap("KO18", .38, "The Company repurchased $309 million of its stock in the quarter and expects to repurchase $1.5 to $2.0 billion of its stock for the full year.")
cap("KO19", .38, "Year-to-date, the Company repurchased $1.0 billion of its stock and intends to repurchase a total of $1.75 to $2.0 billion of its stock for the full year.")
cap(F08, .41, "Due to this pending transaction, the Company curtailed its share repurchase program during the fourth quarter of 2008, and does not anticipate repurchasing shares during 2009.")
cap("KO25", .41, "As a result of the Chinese Ministry of Commerce declining approval for the Company's proposed purchase of Huiyuan during the first quarter of 2009, we are evaluating "
    "whether to reactivate our share repurchase program.")
cap("KO27", .41, "we have decided to reinstitute our share repurchase program.")
cap("KO28", .41, "In the third quarter, we repurchased $241 million of our stock, and we intend to repurchase up to $1 billion of stock by year end.")

# ── a pending deal, text only until a print reports it ──
src("KO20", "0001104659-08-056537", "Coca-Cola 8-K: offers for China Huiyuan Juice Group", "the offers of 2008-09-03")
D["KO20"] = path("0001104659-08-056537", "8-K__*.rows.txt")
q20 = quote(D["KO20"], "On September 3, 2008, Atlantic Industries, a wholly-owned, indirect subsidiary of The Coca-Cola Company, announced that, subject to the satisfaction of the "
            "pre-condition described below, Atlantic Industries would make voluntary conditional cash offers")
q25 = quote(D["KO25"], "On March 18, 2009, the Chinese Ministry of Commerce declined approval for the Company's proposed purchase of Huiyuan.")
DEALS = [{"published": SOURCES["KO20"]["published"], "source": "KO20", "status": "pending", "text": f"offers for China Huiyuan Juice Group Limited, conditional: '{q20}' (8-K of 2008-09-03)"},
         {"published": SOURCES["KO25"]["published"], "source": "KO25", "status": "declined", "text": f"the offers for China Huiyuan Juice Group Limited are off: '{q25}' (Q1 2009 10-Q)"}]

# ── the listing and the price series against the 10-Ks' own price tables ──
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def price_check(p, ys_):
    worst = 0
    for n, y in enumerate(ys_):
        for e, (a, b) in QM.items():
            hi, lo = row(p, f"{e} quarter", 3, after=r"high and low sales prices", nth=n)[:2]
            ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] for d in ds) / hi - 1), abs(min(PX[d][1] for d in ds) / lo - 1))
    return round(worst * 100, 2)


CHK = {"FY2006 10-K, 2006 and 2005": price_check(D[F06], (2006, 2005)), "FY2008 10-K, 2008 and 2007": price_check(D[F08], (2008, 2007))}
print("largest gap between the as-traded quarterly highs and lows and the 10-Ks', %:", CHK)
qL = quote(D[F06], "as reported on the New York Stock Exchange composite tape")
LIST = [{"published": SOURCES[F06]["published"], "effective": SOURCES[F06]["published"], "exchange": "NYSE", "symbol": "KO", "source": F06,
         "note": f"NYSE: KO (prices '{qL}', FY2006 10-K)"}]

OUT = {"_doc": "Dated facts for the KO retrospectives (retro/README.md, 'KO'). Generated by retro/generators/ko/gen_ko.py from the company's filings; do not edit by hand.",
       "ticker": "KO", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V,
       "prints": PR, "guides": GUIDES, "dividends": DIV, "deals": DEALS, "listings": LIST, "events": [], "splits": [], "distributions": [], "company_names": [],
       "price_check_pct": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump({p: list(dict.fromkeys(s)) for p, s in CHECK.items()}, open(os.path.join(SP, "checklist_ko.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for k, r in RT.items():
    print(k, list(r["values"].values()), r["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "exfx", p["sales_exfx_pct"], "vol", p["volume_pct"], "gm", p["gross_margin"], p["gross_bp"], "sga", p["sga_pct"],
          p["sga_gap"], "om", p["op_margin"], p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["debt_note"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["check_pretax_margin"], v["tax_rate"], v["fcf_b"],
          v["prev_fy_volume"], v["cash_b"], v["sources"])
