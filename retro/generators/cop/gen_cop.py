#!/usr/bin/env python3
"""Generate retro/facts/COP.json (2008-2009) from ConocoPhillips' own filings and those of Phillips Petroleum Company, whose history
ConocoPhillips' filings carry before the merger of 2002-08-30 (edgar.py's converted documents).

Every figure is read from its own labelled row (or the first unlabelled total under a named heading) of a named filing; every rate,
margin, change and rule-T value is computed, never typed; the per-share figures typed in sentences are asserted present in them; every
quoted sentence is asserted word for word in its own filing and written to the verbatim checklist (retro/tools/verbatim.py). Only
filings public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 1163165 <dir>/cop; python3 retro/tools/edgar.py index 78214 <dir>/ppc
    python3 retro/tools/edgar.py fetch 1163165 <dir>/cop --from 2002-01-01 --to 2006-12-31 --forms 10-K 10-K/A 8-K
    python3 retro/tools/edgar.py fetch 1163165 <dir>/cop --from 2007-01-01 --to 2010-03-15 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 78214 <dir>/ppc --from 1997-01-01 --to 2002-12-31 --forms 10-K 10-K/A 10-K405 10-K405/A

    python3 -I retro/generators/cop/gen_cop.py --filings <dir> [--out retro/facts/COP.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cop.json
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "COP.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = {"cop": 1163165, "ppc": 78214}
ROWS = {r[3]: (r, c) for c in CIK for r in json.load(open(os.path.join(SP, c, "allrows.json")))}
chart = retro_tool.chart("COP")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c) for t, h, l, c in
      zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if h is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", "*", acc, pat))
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
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[\s$,%]", "", t)
    if t in ("—", "--", "–", "-"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


NUM = r"\$?\s*\(?\$?\d[\d,]*(?:\.\d+)?\)?|\$?\s*\(?\.\d+\)?|(?<=\s)(?:--|-|—|–)(?=\s|$)"
LAST_ROW = []


def figures(line, label=None):
    """the figures of a line after its label: a converted table row ("cell | cell"), or a plain-text one (columns apart by spaces)"""
    if "|" in line:
        cells = [c.strip() for c in line.split("|")]
        if label is not None:
            cells = cells[1:]
        if any(c and not re.fullmatch(r"\$?\s*\(?\$?[\d,]*\.?\d+\)?%?|[—–-]+", c) for c in cells):
            cells = [c for c in cells if re.fullmatch(r"\$?\s*\(?\$?[\d,]*\.?\d+\)?%?|[—–-]+", c)] if label is not None else []
        return [num(c) for c in cells if c]
    rest = line if label is None else line[re.match(r"\s*(?:" + label + ")", line).end():]
    if label is None and not re.fullmatch(r"[\s$\d,.()—–-]+", rest):
        return []
    return [num(x) for x in re.findall(NUM, " " + rest)]


def start(p, after):
    lines = text(p)[1]
    i = 0
    for a in ([after] if isinstance(after, str) else after or []):          # headings, one after another
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k])) + 1
    return i


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row that starts with `label` (a regular expression) after the heading(s) `after`."""
    hits = []
    for x in text(p)[1][start(p, after):]:
        m = re.match(r"\s*(?:" + label + r")(?=[\s|$]|$)", x)
        if m and (re.fullmatch(label, x.split("|")[0].strip()) if "|" in x else not p.endswith(".rows.txt") and not re.search("[A-Za-z]", x[m.end():])):
            v = figures(x, label)
            if len(v) >= n:
                hits.append((x, v))
                if len(hits) > nth:
                    break
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x, v = hits[nth]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    x = re.sub(r"\s+", " ", x).strip()
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def total(p, after, n, nth=0):
    """The n figures of the nth unlabelled total (a line of figures only) under the heading(s) `after`; a line of years is not one."""
    k = 0
    for x in text(p)[1][start(p, after):]:
        v = figures(x)
        if len(v) == n and not all(1990 <= a <= 2010 for a in v):
            if k == nth:
                x = re.sub(r"\s+", " ", x).strip()
                CHECK.setdefault(p, []).append(x)
                LAST_ROW.append(f"{(after if isinstance(after, str) else after[-1]).strip('^$')}: {x}")
                return v
            k += 1
    raise AssertionError((os.path.basename(p), after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc][0]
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
    assert day <= CUT, acc
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK[ROWS[acc][1]]}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100, 2) + 0.0          # + 0.0: no "-0.0"
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
grow = lambda a, b: pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"

# ── sources: the decade's annual reports (rule T and the history), the vintages ──────────────────────────────────────────────
P, C = "Phillips Petroleum Company", "ConocoPhillips"
K = {}
for sid, fy, acc, pat, sup in (
        ("CP1", 1998, "0000078214-99-000002", "10-K405__1", "rule T: 1997 against 1996 (production, product sales, pre-tax margin); 1997's special items"),
        ("CP2", 1999, "0000078214-00-000005", "10-K405__1", "history: 1997 and 1998 diluted shares; rule T: 1998 against 1997 (production, product sales, "
         "pre-tax margin)"),
        ("CP3", 2000, "0000078214-01-500008", "10-K__ppco200010k.txt", "history: rule T: 1997 against 1996 (revenue), 1999 against 1998 (production, "
         "product sales, pre-tax margin); 1998's special items"),
        ("CP4", 2001, "0000078214-02-000014", "10-K405__body.txt", "history: 1997; rule T: 1998 against 1997 (revenue), 2000 against 1999 (production, "
         "product sales, pre-tax margin); 1999's and 2000's special items"),
        ("CP5", 2002, "0000950129-03-001563", "10-K__h03367e10vk.txt", "history: 1998; rule T: 1999 against 1998 (revenue), 2001 against 2000 "
         "(production, product sales, pre-tax margin)"),
        ("CP6", 2003, "0000950134-04-002756", "10-K__*.rows.txt", "history: 1999; rule T: 2000 against 1999 (revenue), 2002 against 2001 (production, "
         "product sales, pre-tax margin)"),
        ("CP7", 2004, "0000950129-05-001641", "10-K__*.rows.txt", "history: 2000; rule T: 2001 against 2000 (revenue), 2003 against 2002 (production, "
         "product sales, pre-tax margin)"),
        ("CP8", 2005, "0001104659-06-012015", "10-K__*.rows.txt", "history: 2001 revenue, 2003 diluted shares; rule T: 2002 against 2001 (revenue), 2004 against 2003 "
         "(production, product sales, pre-tax margin)"),
        ("CP9", 2006, "0001104659-07-013338", "10-K__*.rows.txt", "history vintage FY2006 (2002-2006); rule T: 2003-2006 (revenue), 2005-2006 "
         "(production, product sales, pre-tax margin); dividend; the 'why'"),
        ("CP10", 2007, "0000950129-08-001094", "10-K__*.rows.txt", "history vintage FY2007 (2003-2007); dividend; the 'why'"),
        ("CP11", 2008, "0001362310-09-002769", "10-K__*.rows.txt", "history vintage FY2008 (2004-2008); dividend; the 'why'")):
    form = "10-K405" if fy in (1998, 1999, 2001) else "10-K"
    src(sid, acc, f"{P if fy < 2002 else C} FY{fy} {form}", sup.replace("history: rule T", "rule T"))
    K[fy] = (sid, path(acc, pat))
SID = {fy: v[0] for fy, v in K.items()}
FK = {fy: v[1] for fy, v in K.items()}
E03 = src("CP12", "0000950129-03-000395", f"{C} 8-K: fourth-quarter and full-year 2002 results (Item 5)", "2001 and 2002 net operating income per share, "
          "excluding special items, as the company published them")
P03 = path("0000950129-03-000395", "8-K__*.txt")

# ── the merger and the split ─────────────────────────────────────────────────────────────────────────────────────────────────
quote(P03, "Results for the twelve months of 2002 include eight months of activity for Phillips and four months of activity for ConocoPhillips. Prior "
      "periods reflect only Phillips results")
ACQ = quote(FK[2006], "For accounting purposes, Phillips was designated as the acquirer of Conoco and ConocoPhillips was treated as the successor of Phillips.")
SPLITQ = quote(FK[2006], "On April 7, 2005, our Board of Directors declared a 2-for-1 common stock split effected in the form of a 100 percent stock dividend, "
               "payable June 1, 2005, to stockholders of record as of May 16, 2005.")
SPLIT = {"published": pub("0001104659-06-012015")[0], "effective": "2005-06-02", "ratio": 2, "source": "CP8",
         "note": "2-for-1, payable June 1, 2005; Yahoo's factor on 2005-06-02"}
quote(FK[2005], "On April 7, 2005, our Board of Directors declared a two-for-one common stock split")

# ── the five-year tables: sales and other operating revenues, diluted EPS from continuing operations as printed ──────────────
T = {}                                          # {fy: {"rev"|"eps": {year: value}}}
for fy in range(2000, 2009):
    p, yrs, a = FK[fy], [str(fy - k) for k in range(5)], r"(Item|ITEM) 6\.? *\|? *(SELECTED|Selected) (FINANCIAL|Financial)"
    if fy in (2000, 2001):
        rv = row(p, r"operating revenues", 5, after=[a, "^Sales and other"])
        ep = row(p, "Diluted", 5, after=a)
    else:
        rv = row(p, r"Sales and other operating revenues\*?", 5, after=r"^(ITEM|Item) 6\.? *\|? *(SELECTED|Selected) (FINANCIAL|Financial)" if fy == 2002 else None)
        ep = row(p, "Diluted", 5, after=r"^Income( \(loss\))? from continuing operations\*?[ |]")
    T[fy] = {"rev": dict(zip(yrs, rv)), "eps": dict(zip(yrs, ep))}

# ── the three-year tables: production (crude oil, natural gas liquids, gas at 6,000 cubic feet a barrel, Syncrude), petroleum
#    products sales, pre-tax income from continuing operations, diluted shares ──
three = lambda fy: [str(fy - k) for k in range(3)]
OP, PT, SH, S3 = {}, {}, {}, {}
for fy in range(1998, 2009):
    p, y3 = FK[fy], three(fy)
    h = r"^\s*(Natural gas|NATURAL GAS) produced\*{0,2}\s*$"
    base = [r"^(OPERATING STATISTICS|Operating Statistics)", r"^Crude oil produced\*?\s*$"]
    crude, ngl, gas = total(p, base, 3), total(p, base + [r"^Natural gas liquids produced\s*$"], 3), total(p, base + [h], 3)
    syn = row(p, r"(Mining operations )?Syncrude produced", 3, after=base + [h]) if fy >= 2002 else [0.0] * 3
    prod = [round(c + n + s + g / 6, 3) for c, n, g, s in zip(crude, ngl, gas, syn)]
    head = r"^\s*Petroleum products outside sales" if fy < 2002 else r"^\s*Petroleum products sales volumes"
    pps = total(p, head, 3, nth=1)
    OP[fy] = {"prod": dict(zip(y3, prod)), "pps": dict(zip(y3, pps)),
              "parts": {y: [c, n, g, s] for y, c, n, g, s in zip(y3, crude, ngl, gas, syn)}}
    stmt = {1998: r"^Consolidated Statement of Income", 1999: r"^Consolidated Statement of Income", 2000: r"^Consolidated Statement of Income",
            2001: r"^Consolidated Statement of Income"}.get(fy)
    if fy < 2002:
        s3 = row(p, r"Sales and other operating revenues\*?", 3, after=stmt)
        pt = (row(p, "Income before income taxes", 3, after=stmt) if fy < 2001 else
              row(p, "accounting principle", 3, after=[stmt, "^Income before income taxes, extraordinary"]))
    else:
        a = r"^Sales and other operating revenues.*(\||\$)"
        lab = r"Income( \(loss\))?( from continuing operations)? before income taxes"
        k = r"^(REVENUES|Revenues|Revenues and Other Income)\s*$"
        s3 = row(p, r"Sales and other operating revenues( ?\*| ?\(1\)\(2\)| ?\(1\) ?\(2\))*", 3, after=k)
        pt = row(p, lab, 3, after=k)
    S3[fy], PT[fy] = dict(zip(y3, s3)), dict(zip(y3, pt))
    if fy >= 1999:
        SH[fy] = dict(zip(y3, [round(v / 1000, 3) for v in row(p, "Diluted", 3, after=r"^\s*(AVERAGE COMMON SHARES|Average Common Shares) (OUTSTANDING|Outstanding)")]))

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
#    that tabulates both years, as tabulated ──
RT = {k: {"unit": 10 if k == "margin" else 1, "lower_is_better": False, "values": {}, "raw": {}} for k in ("prod", "pps", "revenue", "eps", "margin")}
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    f5 = [f for f in range(2000, 2007) if a in T[f]["rev"] and b in T[f]["rev"]][-1]
    RT["revenue"]["raw"][b] = {"source": SID[f5], "revenue_m": [T[f5]["rev"][a], T[f5]["rev"][b]]}
    RT["revenue"]["values"][b] = pct(*RT["revenue"]["raw"][b]["revenue_m"])
    f3 = [f for f in range(1998, 2007) if a in OP[f]["prod"] and b in OP[f]["prod"]][-1]
    RT["prod"]["raw"][b] = {"source": SID[f3], "mboed": [OP[f3]["prod"][a], OP[f3]["prod"][b]], "parts": [OP[f3]["parts"][a], OP[f3]["parts"][b]]}
    RT["prod"]["values"][b] = pct(*RT["prod"]["raw"][b]["mboed"])
    RT["pps"]["raw"][b] = {"source": SID[f3], "mbd": [OP[f3]["pps"][a], OP[f3]["pps"][b]]}
    RT["pps"]["values"][b] = pct(*RT["pps"]["raw"][b]["mbd"])
    RT["margin"]["raw"][b] = {"source": SID[f3], "pretax_m": [PT[f3][a], PT[f3][b]], "revenue_m": [S3[f3][a], S3[f3][b]]}
    RT["margin"]["values"][b] = round((PT[f3][b] / S3[f3][b] - PT[f3][a] / S3[f3][a]) * 10000 + 0.0, 1)

# ── EPS: the company's per-share earnings excluding special items where a filing publishes one, else GAAP from continuing operations ──
quote(P03, "For the twelve months of 2002, net operating income (which excludes special items) was $1.5 billion, or $3.11 per share")
quote(P03, "full-year 2001 net operating income of $1.7 billion, or $5.68 per share")
OWN = {"2001": (5.68, E03), "2002": (3.11, E03)}
NOI = {}                                        # net income and net operating income in dollars only (1997-2000): the one-off test
for fy, y in ((1998, "1997"), (2000, "1998"), (2001, "1999"), (2001, "2000")):
    k = three(fy).index(y)
    n_, o_ = row(FK[fy], r"Net income", 3, after=r"^Net operating income|^Results of Operations|^Consolidated Results|^RESULTS OF OPERATIONS")[k], \
        row(FK[fy], "Net operating income", 3)[k]
    NOI[y] = (n_, o_)
    assert 0.5 < n_ / o_ < 2, (y, n_, o_)       # neither the AAPL FY2002 test nor its mirror
REL4 = {2007: ("CP15", path("0001157523-08-000461", "EX-99.1__*.rows.txt")), 2008: ("CP19", path("0001157523-09-000542", "EX-99.1__*.rows.txt"))}
quote(REL4[2007][1], "Diluted earnings per share adjusted for the second-quarter 2007 Venezuela impairment | $2.71 | 1.91 | $9.97 | 9.66")
quote(REL4[2008][1], "Diluted adjusted earnings per share * | 1.28 | 2.55 | 10.66 | 9.21")
for s in ("Goodwill recoverability impairment | (25,443) | (25,443)", "LUKOIL investment impairment | (7,410) | (7,410)",
          "Total Impairments | (34,104) | (28) | (111) | (34,145) | (4,673)", "Adjusted earnings | 1,914 | 5,076 | 4,108 | 16,432 | 15,152"):
    quote(REL4[2008][1], s)


def hist(last, own):
    """the ten fiscal years to `last`: EPS, revenue ($bn) and diluted shares (millions), each from the latest filing up to FY`last`'s 10-K"""
    o = {"eps_normalized": {}, "eps_sources": {}, "revenue_usd_b": {}, "revenue_sources": {}, "diluted_shares_m": {}, "shares_sources": {}}
    for y in range(last - 9, last + 1):
        k = str(y)
        f = [f for f in range(2000, last + 1) if k in T[f]["rev"]][-1]
        g = [g for g in range(1999, last + 1) if k in SH[g]][-1]
        o["revenue_usd_b"][k], o["revenue_sources"][k] = round(T[f]["rev"][k] / 1000, 6), SID[f]
        o["diluted_shares_m"][k], o["shares_sources"][k] = SH[g][k], SID[g]
        o["eps_normalized"][k], o["eps_sources"][k] = own[k] if k in own else (T[f]["eps"][k], SID[f])
    return o


NORM = ("diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
        "reports it; where the company publishes a per-share figure excluding special items it replaces GAAP: ")
OLD = ("2001 $5.68 and 2002 $3.11 before the 2005 split ('net operating income (which excludes special items)', 8-K of 2003-01-30; GAAP $5.43 and $1.44 "
       "from continuing operations in the FY2004 10-K)")
DOL = "gives its earnings excluding special items in dollars only, so nothing is derived"


def why(fy, lead, extra, note):
    q = [quote(FK[fy], s) for s in [lead] + extra]
    return " ".join(f"'{x}'" for x in q) + f" (the FY{fy} 10-K's own words; {note})"


LEAD = "ConocoPhillips is an international, integrated energy company."
RISK = "Our revenues, operating results and future rate of growth are highly dependent on the prices we receive for our crude oil, natural gas, natural gas liquids and refined products."
FACTOR = "Crude oil and natural gas prices, along with refining margins, are the most significant factors in our profitability."
CYC = quote(FK[2006], "this business line has emerged from a deep cyclical downturn that began around that time")
for fy in (2007, 2008):
    assert "cyclical" not in text(FK[fy])[0].lower(), fy
assert text(FK[2006])[0].lower().count("cyclical") == 1


BASIS = {2007: "adjusted by the company for the Venezuela impairment; GAAP $7.22", 2008: "the company's adjusted earnings; GAAP $(11.16)"}


def vintage(fy, own, norm, sources, note):
    p, y, y0 = FK[fy], str(fy), str(fy - 1)
    inc = r"^(Revenues|Revenues and Other Income)\s*$"
    tax = row(p, "Provision for income taxes", 3, after=inc)
    cf = row(p, r"Net Cash Provided by Operating Activities", 3)
    cx = row(p, r"Capital expenditures and investments(, including dry hole costs)?\*{0,3}", 3)
    ca = row(p, "Cash and cash equivalents", 2)
    seg = [r"^Sales and Other Operating Revenues\s*$"]
    g = {n: row(p, lab, 3, after=seg) for n, lab in (("Refining and Marketing (R&M)", "R&M"), ("Exploration and Production (E&P)", "E&P"),
                                                     ("Midstream", "Midstream"))}
    tot = row(p, "Consolidated sales and other operating revenues", 3, after=seg)
    assert tot[0] == T[fy]["rev"][y]
    g["Other"] = [tot[k] - sum(v[k] for v in g.values()) for k in range(3)]
    h = hist(fy, own)
    fl = f"FY{fy % 100:02d}"
    pt, rv = PT[fy][y], S3[fy][y]
    return {"company": C, "exchange": "NYSE", "business_line": "integrated oil and gas: exploration and production, refining and marketing",
            "eps_excluded": {}, "eps_first_excluded": {}, "margin_signal_name": "Pre-tax margin change", **h,
            "published": SOURCES[SID[fy]]["published"], "sources": sources, "fy_label": fl, "normalization": norm, "pe_window_start": None,
            "prev_fy_margin": round(pt / rv * 100, 2), "prev_fy_margin_note": f"{fl} {'income' if pt > 0 else 'loss'} before income taxes {mil(pt)} / sales and "
            f"other operating revenues {mil(rv)} (FY{fy} 10-K)",
            "tax_rate": round(tax[0] / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tax[0])} / pre-tax {mil(pt)} (FY{fy} 10-K)"
            + ("" if pt > 0 else "; the goodwill and LUKOIL impairments carry no tax relief, so the rate is negative"),
            "prev_fy_sales_growth": pct1(T[fy]["rev"][y0], T[fy]["rev"][y]),
            "prev_fy_prod": round(OP[fy]["prod"][y]), "prev_fy_prod_pct": pct1(OP[fy]["prod"][y0], OP[fy]["prod"][y]),
            "prev_fy_pps": round(OP[fy]["pps"][y]), "prev_fy_pps_pct": pct1(OP[fy]["pps"][y0], OP[fy]["pps"][y]), "franchise_source": f"FY{fy} 10-K",
            "cash_b": round(ca[0] / 1000, 3), "fcf_b": round((cf[0] + cx[0]) / 1000, 3), "fcf_label": fl,
            "fcf_note": f"operating cash flow {mil(cf[0])} less capital expenditures and investments {mil(-cx[0])} (FY{fy} 10-K)",
            "groups": [[n, round(v[0] / 1000, 6), pct1(v[1], v[0])] for n, v in g.items()],
            "groups_basis": f"{fl} sales and other operating revenues by segment after intersegment eliminations (FY{fy} 10-K)", "kind": "DURABLE", "why": note, "last_eps_basis": {2006: "GAAP"}.get(fy) or BASIS[fy]}


V = [vintage(2006, OWN, NORM + OLD + f"; 1997-2000 and 2003-2006 at GAAP (the FY1998-FY2001 10-Ks of Phillips Petroleum Company {DOL.replace('gives its', 'give their')}: "
             + ", ".join(f"{y} ${b:,.0f}M against net income of ${a:,.0f}M" for y, (a, b) in NOI.items()) +
             "); 1997-2001 and the first eight months of 2002 are Phillips Petroleum Company's, the acquirer for accounting purposes; Burlington "
             "Resources is in from 2006-03-31", ["CP9", "CP8", "CP7", "CP6", "CP5", "CP4", "CP2", "CP12"],
             why(2006, LEAD, [ACQ, FACTOR, RISK], "it uses the word cyclical only of its 50 percent-owned chemicals venture's business line, so DURABLE"))]
OWN7 = {**OWN, "2007": (9.97, "CP15")}
V.append(vintage(2007, OWN7, NORM + OLD + "; 2007 $9.97 ('adjusted for the second-quarter 2007 Venezuela impairment', the Q4 2007 release; GAAP $7.22 after "
                 "$4,512M of impairment of expropriated assets); 1998-2000 and 2003-2006 at GAAP (the FY2000 and FY2001 10-Ks of Phillips "
                 f"Petroleum Company {DOL.replace('gives its', 'give their')}); 1998-2001 and the first eight months of 2002 are Phillips Petroleum Company's, the "
                 "acquirer for accounting purposes; Burlington Resources is in from 2006-03-31",
                 ["CP10", "CP9", "CP8", "CP7", "CP6", "CP5", "CP2", "CP12", "CP15"],
                 why(2007, LEAD, [FACTOR, RISK], "it does not contain the word cyclical, so DURABLE")))
OWN8 = {**OWN, "2007": (9.21, "CP19"), "2008": (10.66, "CP19")}
RISK8 = "Our operating results, our future rate of growth and the carrying value of our assets are exposed to the effects of changing commodity prices and refining margins."
V.append(vintage(2008, OWN8, NORM + OLD + "; 2007 $9.21 and 2008 $10.66 ('adjusted earnings per share', the Q4 2008 release: without impairments, asset "
                 "rationalization gains and severance accruals; GAAP $7.22 and $(11.16), 2008 after $34,145M of impairments, $25,443M of it "
                 "goodwill); 1999, 2000 and 2003-2006 at GAAP; 1999-2001 and the first eight months of 2002 are Phillips Petroleum Company's, the "
                 "acquirer for accounting purposes; Burlington Resources is in from 2006-03-31",
                 ["CP11", "CP10", "CP9", "CP8", "CP7", "CP6", "CP4", "CP12", "CP19"],
                 why(2008, LEAD, [RISK8, RISK], "it does not contain the word cyclical, so DURABLE")))

# rule T for EPS: the history of the vintage public on 2008-01-04, on one share basis (the filings before the 2005 split halved)
h0 = {y: e / (2 if SOURCES[V[0]["eps_sources"][y]]["published"] < SPLIT["effective"] else 1) for y, e in V[0]["eps_normalized"].items()}
for y in range(1998, 2007):
    a, b = round(h0[str(y - 1)], 4), round(h0[str(y)], 4)
    RT["eps"]["raw"][str(y)] = {"source": V[0]["eps_sources"][str(y)], "eps": [a, b]}
    RT["eps"]["values"][str(y)] = pct(a, b)
for k, r in RT.items():
    v = sorted(r["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]
    r["thresholds"] = {"BEAR": f(v[0] + (v[0] - med)), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── the quarterly prints: the earnings releases (8-K exhibits 99.1-99.3), each figure against the year-ago quarter as the release shows it ──
PR, GUIDES = [], []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}


def prt(sid, acc, q, fy, release, supp, layout, outlook, own=None):
    """supp: the exhibit with the supplement; layout: 'q' (a statement of quarter, year-ago quarter, year to date, year-ago year to
    date in exhibit 99.2) or 's' (the statement in the supplement itself: the year before's four quarters and year, then this year's)."""
    r1 = path(acc, "EX-99.1__*.rows.txt") if q != 3 and fy > 2007 or (q, fy) == (4, 2007) or fy > 2007 else path(acc, "EX-99.1__*.txt")
    quarter = f"Q{q} {fy}"
    src(sid, acc, f"{C} {quarter} results (8-K exhibits 99.1 to {supp})", f"{quarter}: revenues, pre-tax income, diluted EPS, E&P production, petroleum "
        "products sales, cash and debt" + ("; the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    ext = "*.txt" if (fy, q) in ((2007, 2), (2007, 3)) else "*.rows.txt"
    pick = lambda n_: next(x for x in glob.glob(os.path.join(SP, "cop", "eightk", acc, f"EX-99.{n_}__{ext}")) if ext == "*.rows.txt" or ".rows." not in x)
    s = pick(supp.split(".")[1])
    k0 = len(LAST_ROW)
    cur, pri, ncol = 5 + q - 1, q - 1, 5 + q + 1             # the supplement's columns; the last one is the year to date
    if layout == "q":
        st, n, i, j, yi, yj = pick("2"), 2 if q == 1 else 4, 0, 1, 2, 3
    else:
        st, n, i, j, yi, yj = s, ncol, cur, pri, ncol - 1, 4
    inc = r"^\s*Sales and other operating revenues"
    rev = row(st, r"Sales and other operating revenues\*?", n)
    pt = row(st, r"Income (\(loss\) )?before income taxes", n, after=inc)
    eps = row(st, "Diluted", n, after=inc)
    sh = row(st, "Diluted", n, after=[inc, r"^\s*Average [Cc]ommon [Ss]hares [Oo]utstanding"])
    pcol = ncol if (q, fy) != (3, 2007) and (q, fy) != (2, 2007) else ncol
    prod = row(s, r"(and Canadian )?Syncrude \(MBOE/D\)", pcol, after=r"TOTAL E&P|Total E&P\s*$")
    pps = row(s, "Total", pcol, after=[r"^\s*Worldwide - Including", r"^\s*Petroleum Products Sales \(MB/D\)"])
    cash = row(s, r"at End of Period", pcol, after=r"^\s*Cash and Cash Equivalents\s*$")
    debt = row(s, r"Total Debt \(\$ Millions\)", pcol)
    e, e0 = eps[i], eps[j]
    note = f"diluted EPS {usd(e)} vs {usd(e0)}"
    if own:
        quote(path(acc, "EX-99.1__*.rows.txt"), own[2])
        note = f"diluted EPS {own[3]}, {usd(own[0])} vs {usd(own[1])} (GAAP {usd(e)} vs {usd(e0)})"
        e, e0 = own[:2]
    m, m0 = pt[i] / rev[i] * 100, pt[j] / rev[j] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid,
         "raw": {"rev_m": rev[i], "rev_prior_m": rev[j], "pretax_m": pt[i], "pretax_prior_m": pt[j], "prod_mboed": prod[cur], "prod_prior_mboed": prod[pri],
                 "pps_mbd": pps[cur], "pps_prior_mbd": pps[pri]},
         "sales_b": round(rev[i] / 1000, 3), "sales_pct": pct1(rev[j], rev[i]), "prod_pct": pct1(prod[pri], prod[cur]), "pps_pct": pct1(pps[pri], pps[cur]),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": grow(e0, e), "diluted_shares_m": round(sh[i] / 1000, 3), "cash_b": round(cash[cur] / 1000, 3),
         "debt_note": f"total debt ${debt[cur] / 1000:.3f}B",
         "rev_note": f"sales and other operating revenues {mil(rev[i])} vs {mil(rev[j])} a year earlier",
         "prod_note": f"E&P production {prod[cur]:,.0f} thousand BOE a day (equity affiliates and Syncrude in, LUKOIL's share out) vs {prod[pri]:,.0f}",
         "pps_note": f"petroleum products sales {pps[cur]:,.0f} thousand barrels a day vs {pps[pri]:,.0f}", "eps_note": note, "next_print": NEXT[q]}
    if fy == 2009:
        d["rev_note"] += "; the year-ago pre-tax income recast for noncontrolling interests (SFAS No. 160), as the release shows it"
    if q == 4:
        tx = row(st, "Provision for income taxes", n, after=inc)
        cf = row(st, r"Net cash provided by operating activities|Operating Activities", n)
        cx = row(st, r"Capital expenditures & investments", n) if layout == "s" else total(st, r"^CAPITAL EXPENDITURES AND INVESTMENTS", 4, nth=1)
        capex = abs(cx[yi])
        fr, fp, fl = (rev[yi], rev[yj]), pt[yi], f"FY{fy % 100:02d}"
        d["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps": own_fy[fy][0], "revenue_usd_b": round(fr[0] / 1000, 6), "diluted_shares_m": round(sh[yi] / 1000, 3),
            "margin": round(fp / fr[0] * 100, 2), "margin_note": f"{fl} {'income' if fp > 0 else 'loss'} before income taxes {mil(fp)} / sales and other operating "
            f"revenues {mil(fr[0])} ({quarter} release)",
            "tax_rate": round(tx[yi] / fp, 4), "tax_note": f"{fl} provision for income taxes {mil(tx[yi])} / pre-tax {mil(fp)} ({quarter} release)"
            + ("" if fp > 0 else "; the goodwill and LUKOIL impairments carry no tax relief, so the rate is negative"),
            "sales_growth": pct1(fr[1], fr[0]), "prod": prod[ncol - 1], "prod_pct": pct1(prod[4], prod[ncol - 1]), "pps": pps[ncol - 1],
            "pps_pct": pct1(pps[4], pps[ncol - 1]), "cash_b": d["cash_b"], "fcf_b": round((cf[yi] - capex) / 1000, 3),
            "fcf_note": f"operating cash flow {mil(cf[yi])} less capital expenditures and investments {mil(capex)} ({quarter} release)",
            "note": own_fy[fy][1], "eps_basis": BASIS[fy]}
        assert eps[yi] == own_fy[fy][2], (quarter, eps[yi])
        if fy == 2008:
            d["fy_actual"]["restates"] = {"2007": 9.21}
    d["rows"] = LAST_ROW[k0:]
    PR.append(d)
    if outlook:
        assert ".rows." in r1 or r1.endswith(".txt")
        GUIDES.append({"fy": outlook[0], "q": outlook[2] if len(outlook) > 2 else None, "published": day, "source": sid, "doc": f"{quarter} release", "display": quote(rel1(acc), outlook[1]), "unused": UNUSED})


def rel1(acc):
    h = [x for x in glob.glob(os.path.join(SP, "cop", "eightk", acc, "EX-99*"))
         if re.search(r"EX-99(\.1)?__", x) and (x.endswith(".rows.txt") or (x.endswith(".txt") and not os.path.exists(x[:-4] + ".htm")))]
    h = [x for x in h if not (x.endswith(".rows.txt") and not os.path.exists(x.replace(".rows.txt", ".htm")))]
    assert len(h) == 1, (acc, h)
    return h[0]


UNUSED = "a production outlook, no input of method r2 (a volume, not revenue, EPS or a margin)"
own_fy = {2007: (9.97, "the company's diluted EPS adjusted for the second-quarter 2007 Venezuela impairment, $9.97 (GAAP $7.22)", 7.22),
          2008: (10.66, "the company's adjusted earnings per share, $10.66, without $34,145M of impairments, asset rationalization gains and severance "
                 "accruals (GAAP $(11.16)); the same release restates 2007 on that basis, $9.21 ($9.97 before, the Venezuela impairment alone)", -11.16)}
VEN = "adjusted for the second-quarter 2007 Venezuela impairment"
prt("CP13", "0001157523-07-007185", 2, 2007, "Jul 25", "99.3", "q",
    (2007, "We anticipate the company's third-quarter E&P segment production will be lower due to the expropriation of our Venezuela oil projects", 3))
prt("CP14", "0001157523-07-010147", 3, 2007, "Oct 24", "99.3", "q",
    (2007, "We anticipate the company's fourth-quarter E&P segment production will be 50,000 to 60,000 BOE per day higher than the third quarter as a "
     "result of normal seasonality and the successful completion of our summer maintenance program.", 4))
prt("CP15", "0001157523-08-000461", 4, 2007, "Jan 23", "99.3", "q",
    (2008, "We anticipate the company’s first-quarter E&P segment production will be approximately 1.8 million BOE per day", 1))
prt("CP16", "0001157523-08-003235", 1, 2008, "Apr 24", "99.3", "q",
    (2008, "We anticipate full-year 2008 production will be consistent with our operating plan."))
prt("CP17", "0001157523-08-005748", 2, 2008, "Jul 23", "99.2", "s",
    (2008, "We expect full-year 2008 production will be consistent with our operating plan."),
    (3.50, 2.90, "Diluted earnings per share adjusted for the second-quarter 2007 Venezuela impairment | $3.50 | 2.90 | $6.11 | 5.02", VEN))
prt("CP18", "0001157523-08-008213", 3, 2008, "Oct 22", "99.2", "s",
    (2008, "We expect full-year 2008 production to be slightly below 1.8 million BOE per day due to the impact of higher prices on "
     "production-sharing-contract volumes and lost production associated with Hurricanes Gustav and Ike."))
prt("CP19", "0001157523-09-000542", 4, 2008, "Jan 28", "99.2", "s",
    (2009, "We anticipate the company’s first-quarter E&P segment production will be near fourth-quarter 2008 production", 1),
    (1.28, 2.55, "Diluted adjusted earnings per share * | 1.28 | 2.55 | 10.66 | 9.21", "on the company's adjusted earnings (without $34,104M of impairments)"))
prt("CP20", "0001157523-09-002878", 1, 2009, "Apr 23", "99.2", "s", (2009, "However, full-year production is expected to be slightly higher than 2008."))
prt("CP21", "0001157523-09-005251", 2, 2009, "Jul 29", "99.2", "s", None)
prt("CP22", "0001157523-09-007313", 3, 2009, "Oct 28", "99.2", "s", None)
for p in PR:                                    # the Q4 prints' full years against the 10-Ks that followed
    a = p.get("fy_actual")
    if a:
        v = next(v for v in V if v["fy_label"] == a["fy_label"])
        y = str(a["fy"])
        assert (a["revenue_usd_b"], a["margin"], a["fcf_b"], a["cash_b"], a["diluted_shares_m"]) == (
            v["revenue_usd_b"][y], v["prev_fy_margin"], v["fcf_b"], v["cash_b"], v["diluted_shares_m"][y]), (a, {k: v[k] for k in ("revenue_usd_b", "prev_fy_margin", "fcf_b", "cash_b", "diluted_shares_m")})
        assert abs(a["prod"] - v["prev_fy_prod"]) <= 2 and abs(a["pps"] - v["prev_fy_pps"]) <= 1, (a["prod"], v["prev_fy_prod"], a["pps"], v["prev_fy_pps"])

# ── the interim updates (Item 2.02, about three weeks before each release) and the 10-K outlooks: display only; 'q' is the quarter
#    an outlook covers (None: the year), out of scope once that quarter is reported ──
for sid, acc, fy, qs in (
        ("CP23", "0001157523-08-000037", 2007, ["Fourth-quarter production on a barrel-of-oil equivalent (BOE) per day basis, including Syncrude and "
                                                "excluding LUKOIL, is anticipated to be approximately 60,000 BOE per day higher than the previous quarter."]),
        ("CP24", "0001157523-08-002724", 2008, ["First-quarter production on a barrel-of-oil equivalent (BOE) per day basis, including Syncrude and excluding "
                                                "LUKOIL, is anticipated to be slightly below 1.8 million BOE per day."]),
        ("CP25", "0001157523-08-005380", 2008, ["Second-quarter production on a barrel-of-oil equivalent (BOE) per day basis, including Syncrude and "
                                                "excluding LUKOIL, is anticipated to be approximately 60,000 BOE per day lower than the prior quarter."]),
        ("CP26", "0001157523-08-007793", 2008, ["Total third-quarter production on a barrel-of-oil equivalent (BOE) per day basis, including Syncrude and "
                                                "excluding LUKOIL, is anticipated to be at or slightly below the previous quarter"]),
        ("CP27", "0001157523-09-000295", 2008, ["Total fourth-quarter production on a barrel-of-oil-equivalent (BOE) per day basis, including Syncrude and "
                                                "excluding LUKOIL, is anticipated to be approximately 115,000 BOE per day higher than the previous quarter.",
                                                "we expect to recognize several significant noncash impairments in the fourth quarter. The largest of these "
                                                "is a $25.4 billion after-tax impairment to goodwill related to our E&P segment."]),
        ("CP28", "0001157523-09-002489", 2009, ["Total first-quarter production on a barrel-of-oil equivalent (BOE) per day basis, including Syncrude and "
                                                "excluding LUKOIL, is anticipated to be approximately 30,000 BOE per day higher than the previous quarter."]),
        ("CP29", "0001157523-09-004751", 2009, ["Total second-quarter production on a barrel-of-oil equivalent (BOE) per day basis, including Syncrude and "
                                                "excluding LUKOIL, is anticipated to be approximately 1.86 million BOE per day."]),
        ("CP30", "0001157523-09-006723", 2009, ["Total third-quarter production on a barrel-of-oil equivalent (BOE) per day basis, including Syncrude and "
                                                "excluding LUKOIL, is anticipated to be approximately 1.78 million BOE per day."])):
    qn = {"01": "fourth", "04": "first", "07": "second", "10": "third"}[ROWS[acc][0][0][5:7]]
    src(sid, acc, f"{C} 8-K: {qn}-quarter interim update (exhibit 99)", "production of the quarter just ended, as the company estimates it"
        + ("; the impairments it expects to record; share repurchases completed" if sid == "CP27" else ""))
    GUIDES.append({"fy": fy, "q": ["first", "second", "third", "fourth"].index(qn) + 1, "published": SOURCES[sid]["published"], "source": sid, "doc": f"interim update of {ROWS[acc][0][0]}",
                   "display": "' and '".join(quote(rel1(acc), s) for s in qs), "unused": UNUSED})
GUIDES.append({"fy": 2008, "q": None, "published": SOURCES["CP10"]["published"], "source": "CP10", "doc": "FY2007 10-K",
               "display": quote(FK[2007], "We expect 2008 annual production to be similar to the adjusted 2007 amount."), "unused": UNUSED})
GUIDES.sort(key=lambda g: g["published"])

# ── dividends and repurchases, each from the filing that states them ─────────────────────────────────────────────────────────
R2, U4, R309 = rel1("0001157523-07-007185"), rel1("0001157523-09-000295"), rel1("0001157523-09-007313")
q15 = "On July 9, 2007, we announced plans to repurchase up to $15 billion of our common stock through the end of 2008."
DIV = [
    {"published": SOURCES["CP9"]["published"], "source": "CP9", "quarterly": 0.41, "note": "$0.41 a quarter: '" + quote(FK[2006], "In February 2007, we "
     "announced a quarterly dividend of 41 cents per share, representing a 14 percent increase over the previous quarter’s dividend of 36 cents per share.") + "'",
     "capital": "'" + quote(FK[2006], "On February 9, 2007, we announced plans to purchase $4 billion of our common stock in 2007, including the $1 billion "
                            "announced on January 12, 2007.") + "'; dividend $0.41 a quarter"},
    {"published": SOURCES["CP13"]["published"], "source": "CP13", "quarterly": 0.41, "note": "$0.41 a quarter (declared in February 2007)",
     "capital": "'" + quote(R2, "we recently announced a new share repurchase program of up to $15 billion through the end of 2008") + "'; dividend $0.41 a quarter"},
    {"published": SOURCES["CP10"]["published"], "source": "CP10", "quarterly": 0.47, "note": "$0.47 a quarter: '" + quote(FK[2007], "In February 2008, we announced a "
     "quarterly dividend of 47 cents per share, representing a 15 percent increase over the previous quarter’s dividend of 41 cents per share.") + "'",
     "capital": "'" + quote(FK[2007], q15) + "'; dividend $0.47 a quarter"},
    {"published": SOURCES["CP27"]["published"], "source": "CP27", "quarterly": 0.47, "note": "$0.47 a quarter (declared in February 2008)",
     "capital": "'" + quote(U4, "We completed $15.2 billion of share repurchases in 2007 and 2008 under the programs announced in 2007.") + "'; dividend $0.47 a quarter"},
    {"published": SOURCES["CP11"]["published"], "source": "CP11", "quarterly": 0.47, "note": "$0.47 a quarter: '" + quote(FK[2008], "In February 2009, we announced a "
     "quarterly dividend of 47 cents per share.") + "'",
     "capital": "'" + quote(FK[2008], "During 2008, we repurchased 103.7 million shares of our common stock at a cost of $8.2 billion.") + "'; dividend $0.47 a quarter"},
    {"published": SOURCES["CP22"]["published"], "source": "CP22", "quarterly": 0.50, "note": "$0.50 a quarter: '" + quote(R309, "ConocoPhillips also announced a quarterly "
     "dividend of 50 cents per share, an increase of 6 percent in the dividend rate for the company's common stock.") + "'",
     "capital": "'" + quote(R309, "the company plans to sell approximately $10 billion in assets during 2010 and 2011") + "'; dividend raised to $0.50 a quarter"}]

# ── the listing and the price series against the 10-Ks' own price tables: Yahoo's highs and lows times the factors after each day ──
FAC = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def traded(d, k, asof):
    """Yahoo's price of day d on the share basis of the day `asof`"""
    return PX[d][k] * math.prod(x for f, x in FAC.items() if f > asof)


def price_check(fy, years):
    worst, p, lines = 0, FK[fy], text(FK[fy])[1]
    i = start(p, r"High *(\|)? *Low *(\|)? *Dividends")
    for y in years:
        for name, (a, b) in QM.items():
            i = next(k for k in range(i, len(lines)) if re.match(name + r"(?=[\s|.])", lines[k])) + 1
            x = re.sub(r"(\d+)\s+(\d+)/(\d+)", lambda m: str(int(m[1]) + int(m[2]) / int(m[3])), lines[i - 1])
            hi, lo = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", x)][:2]
            ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(traded(d, 0, f"{fy}-12-31") for d in ds) / hi - 1), abs(min(traded(d, 1, f"{fy}-12-31") for d in ds) / lo - 1))
    return round(worst * 100, 2)


CHK = {f"FY{fy} 10-K, {fy - 1}-{fy}": price_check(fy, (fy, fy - 1)) for fy in (1999, 2001, 2006, 2008)}
for fy, d, s in ((2002, "2002-12-31", 48.39), (2006, "2006-12-29", 71.95), (2007, "2007-12-31", 88.30), (2008, "2008-12-31", 51.80)):
    assert any("Closing Stock Price at December 31" in x and f"{s:.2f}" in x for x in text(FK[fy])[1]), fy
    CHK[f"close of {d} (FY{fy} 10-K ${s:.2f})"] = round(abs(traded(d, 2, d) / s - 1) * 100, 3)
print("largest gap between Yahoo's quarterly highs and lows, as traded, and the 10-Ks', %:", CHK)
LIST = [{"published": SOURCES["CP9"]["published"], "effective": "2002-09-03", "exchange": "NYSE", "symbol": "COP", "source": "CP9",
         "note": "since 2002-09-03; Phillips Petroleum Company's shares, one for one, before"}]
quote(FK[2002], "ConocoPhillips' common stock began trading on September 3, 2002, the first trading day after the effective date of the merger.")
quote(FK[2006], "Our stock is listed on the New York Stock Exchange under the symbol “COP.”")

OUT = {"_doc": "Dated facts for the COP retrospectives (retro/README.md, 'COP'). Generated by retro/generators/cop/gen_cop.py from the "
               "company's filings; do not edit by hand.",
       "ticker": "COP", "cik": f"{CIK['cop']:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V,
       "prints": PR, "guides": GUIDES, "dividends": DIV, "listings": LIST, "events": [], "splits": [SPLIT], "distributions": [], "company_names": [],
       "price_check_pct": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(SP, "checklist_cop.json"), "w") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
print("checklist strings:", sum(len(v) for v in CHECK.values()))
for k, r in RT.items():
    print(k, list(r["values"].values()), r["thresholds"])
print({y: NOI[y] for y in NOI})
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "prod", p["prod_pct"], "pps", p["pps_pct"], "m", p["pretax_margin"], p["margin_bp"],
          "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["cash_b"], p["debt_note"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"],
          v["prev_fy_prod"], v["prev_fy_prod_pct"], v["prev_fy_pps"], v["prev_fy_pps_pct"])
