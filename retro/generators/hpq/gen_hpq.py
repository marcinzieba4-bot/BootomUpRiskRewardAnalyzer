#!/usr/bin/env python3
"""Generate retro/facts/HPQ.json (2008-2009) from Hewlett-Packard Company's own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings (the FY2002 10-K on, and every release) from its labelled row of a
named table (the row text is kept in the fact and written to the verbatim checklist); in the plain-text filings (the FY1998-FY2001
10-Ks) it is typed once with the snippet of the filing that holds it, and the script asserts the snippet is there and that the typed
figures are consecutive numbers in it. Guided figures are read out of the quoted sentence by pattern. Every rate, margin, change and
rule-T value is computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the
verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside
the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 47217 <dir>
    python3 retro/tools/edgar.py fetch 47217 <dir> --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 47217 <dir> --from 2006-08-01 --to 2009-12-31 --forms 8-K
    python3 retro/tools/edgar.py fetch 47217 <dir> --from 2002-11-15 --to 2002-12-15 --forms 8-K

    python3 -I retro/generators/hpq/gen_hpq.py --filings <dir> [--out retro/facts/HPQ.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hpq.json

The sheet is built to be extended: a later range's generator reads this one's output, asserts every earlier fact unchanged and appends
its own (the CSCO pattern). Source ids HQ1-HQ33 are this range's.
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
CIK = 47217
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HPQ")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if not h.endswith(".htm")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    return " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))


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
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(")
    return -float(t.strip("()")) if neg else float(t)


def S(p, snippet, *toks):
    """The snippet is in the filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words, n = f.split(), len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    CHECK.setdefault(p, [])
    return [num(t) for t in toks]


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?$|^[—–-]$")
FOOT = re.compile(r"\(\d\)$")          # a footnote mark glued to a figure ('$ 7,333(2)')


def cells_of(line):
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text)."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        c = cells_of(lines[k])
        body = [FOOT.sub("", x).strip() for x in c[1:] if x]
        if re.fullmatch(label, c[0]) and body and all(NUMCELL.match(x) for x in body):
            vals = [num(x) for x in body]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports, date_only=False):
    day, when = pub(acc)
    if date_only:                      # before mid-2002 EDGAR records the filing date only
        day, when = ROWS[acc][0], f"filed {ROWS[acc][0]} (EDGAR gives the filing date only)"
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pctu = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
sidn = lambda s: int(s[2:])

# ── sources ─────────────────────────────────────────────────────────────────────────────────
K = {}     # 10-K key -> (sid, the document holding the statements, accession)
for key, sid, acc, pat, title, sup, d_only in [
        ("F1998", "HQ1", "0001047469-99-001318", "EX-13__5", "Hewlett-Packard FY1998 10-K (exhibit 13, the annual report)",
         "rule T: FY1998 against FY1997 year-end inventories with net revenue", True),
        ("F1999", "HQ2", "0000912057-00-002692", "10-K__1", "Hewlett-Packard FY1999 10-K",
         "rule T: FY1998 against FY1997 (the statements) and FY1999 year-end inventories", True),
        ("F2000", "HQ3", "0000912057-01-002796", "10-K__a2032630z10-k.txt", "Hewlett-Packard FY2000 10-K",
         "rule T: FY1999 against FY1998 (the statements) and FY2000 year-end inventories", True),
        ("F2001", "HQ4", "0001012870-02-000299", "10-K__d10k.txt", "Hewlett-Packard FY2001 10-K",
         "rule T: FY1998 net revenue (selected data), FY2000 against FY1999 (the statements), FY2001 year-end inventories", True),
        ("F2002", "HQ5", "0001047469-03-002015", "10-K__*.rows.txt", "Hewlett-Packard FY2002 10-K",
         "rule T: FY1999 net revenue (selected data), FY2001 against FY2000 (the statements), FY2002 year-end inventories", False),
        ("F2003", "HQ6", "0001047469-04-001113", "10-K__*.rows.txt", "Hewlett-Packard FY2003 10-K",
         "rule T: FY2000 net revenue (selected data), FY2002 against FY2001 (the statements), FY2003 year-end inventories", False),
        ("F2004", "HQ7", "0001047469-05-000929", "10-K__*.rows.txt", "Hewlett-Packard FY2004 10-K",
         "rule T: FY2001 net revenue (selected data), FY2003 against FY2002 (the statements), FY2004 year-end inventories", False),
        ("F2005", "HQ8", "0001047469-05-028479", "10-K__*.rows.txt", "Hewlett-Packard FY2005 10-K",
         "FY2003 diluted shares; the items of FY2005; rule T: FY2002 net revenue, FY2004 against FY2003, FY2005 inventories", False),
        ("F2006", "HQ9", "0001047469-06-015253", "10-K__*.rows.txt", "Hewlett-Packard FY2006 10-K",
         "the FY2002 loss (the latest 10-K that reports the year), FY2004 diluted shares; rule T: FY2003 net revenue, FY2005 against "
         "FY2004, FY2006 inventories", False),
        ("F2007", "HQ10", "0001047469-07-010151", "10-K__*.rows.txt", "Hewlett-Packard FY2007 10-K",
         "history vintage FY2007 (selected data: FY2003-FY2007); the 'why'; rule T: FY2004-FY2007 net revenue, FY2006 and FY2007 "
         "against the year before", False),
        ("F2008", "HQ26", "0001047469-08-013240", "10-K__*.rows.txt", "Hewlett-Packard FY2008 10-K",
         "history vintage FY2008 (selected data: FY2004-FY2008); the 'why'", False),
        ("F2009", "HQ33", "0001047469-09-010806", "10-K__*.rows.txt", "Hewlett-Packard FY2009 10-K",
         "history vintage FY2009 (selected data: FY2005-FY2009); the 'why'", False)]:
    src(sid, acc, title, sup, d_only)
    K[key] = (sid, path(acc, pat), acc)
src("HQ11", "0001047469-02-003825", "Hewlett-Packard Q4 fiscal 2002 results (8-K exhibit 99.1, November 2002)",
    "what the company's pro forma figures of fiscal 2002 leave out")

R = {}     # release key -> (sid, the release, the document with its balance sheet, accession)
for key, sid, acc, title, sup in [
        ("Q306", "HQ12", "0000047217-06-000113", "Hewlett-Packard Q3 fiscal 2006 results (8-K exhibits 99.1 and 99.2)",
         "the year-ago inventory of the Q3 FY07 print (July 31, 2006)"),
        ("Q107", "HQ13", "0000047217-07-000055", "Hewlett-Packard Q1 fiscal 2007 results (8-K exhibit 99.1)",
         "the year-ago inventory of the Q1 FY08 print (January 31, 2007) and the year-ago base of the Q1 FY08 guide"),
        ("Q207", "HQ14", "0000047217-07-000111", "Hewlett-Packard Q2 fiscal 2007 results (8-K exhibit 99.1)",
         "the year-ago inventory of the Q2 FY08 print (April 30, 2007) and the year-ago base of the Q2 FY08 guide"),
        ("Q307", "HQ15", "0000047217-07-000178", "Hewlett-Packard Q3 fiscal 2007 results (8-K exhibit 99.1)",
         "the Q3 FY07 print (the quarter before Q4 FY07) and the year-ago base of the Q3 FY08 guide"),
        ("Q407", "HQ16", "0000047217-07-000218", "Hewlett-Packard Q4 fiscal 2007 results (8-K exhibit 99.1)",
         "the Q4 FY07 print, FY2007 and the Q1 FY08 and FY2008 outlook"),
        ("Q108", "HQ17", "0000047217-08-000052", "Hewlett-Packard Q1 fiscal 2008 results (8-K exhibit 99.1)",
         "the Q1 FY08 print and the Q2 FY08 and FY2008 outlook"),
        ("Q208", "HQ20", "0000047217-08-000117", "Hewlett-Packard Q2 fiscal 2008 results (8-K exhibit 99.1)",
         "the Q2 FY08 print and the Q3 FY08 and FY2008 outlook"),
        ("Q308", "HQ21", "0000047217-08-000132", "Hewlett-Packard Q3 fiscal 2008 results (8-K exhibit 99.1)",
         "the Q3 FY08 print and the Q4 FY08 outlook"),
        ("Q408", "HQ25", "0000047217-08-000160", "Hewlett-Packard Q4 fiscal 2008 results (8-K exhibit 99.1)",
         "the Q4 FY08 print, FY2008 and the Q1 FY09 and FY2009 outlook"),
        ("Q109", "HQ27", "0000047217-09-000006", "Hewlett-Packard Q1 fiscal 2009 results (8-K exhibit 99.1)",
         "the Q1 FY09 print and the Q2 FY09 and FY2009 outlook"),
        ("Q209", "HQ28", "0000047217-09-000020", "Hewlett-Packard Q2 fiscal 2009 results (8-K exhibit 99.1)",
         "the Q2 FY09 print and the Q3 FY09 and FY2009 outlook"),
        ("Q309", "HQ29", "0000047217-09-000030", "Hewlett-Packard Q3 fiscal 2009 results (8-K exhibit 99.1)",
         "the Q3 FY09 print and the Q4 FY09 and FY2009 outlook"),
        ("Q409", "HQ32", "0000047217-09-000039", "Hewlett-Packard Q4 fiscal 2009 results (8-K exhibit 99.1)",
         "the Q4 FY09 print, FY2009, the restated quarters of fiscal 2009 and the Q1 FY10 and FY2010 outlook")]:
    src(sid, acc, title, sup)
    p = path(acc, "EX-99.[1I]__*.rows.txt")
    R[key] = (sid, p, path(acc, "EX-99.2__*.rows.txt") if key == "Q306" else p, acc)
E8 = {}    # the other 8-Ks read: preliminary results, outlooks, and events between two releases (display)
for key, sid, acc, pat, title, sup in [
        ("P0508", "HQ18", "0001104659-08-032619", "EX-99.1__*.rows.txt", "Hewlett-Packard preliminary Q2 fiscal 2008 results (8-K exhibit 99.1)",
         "preliminary Q2 FY08 revenue; the Q3 FY08 and FY2008 outlook"),
        ("EDS", "HQ19", "0001047469-08-006460", "8-K__*.rows.txt", "Hewlett-Packard 8-K on the agreement to acquire Electronic Data Systems",
         "the terms of the agreement (display)"),
        ("EDSC", "HQ22", "0001104659-08-054987", "EX-99.1__*.rows.txt", "Hewlett-Packard completes the acquisition of EDS (8-K exhibit 99.1)",
         "the completion (display)"),
        ("RESTR", "HQ23", "0001104659-08-059031", "8-K__*.rows.txt", "Hewlett-Packard 8-K on the EDS restructuring program",
         "the program's size (display)"),
        ("P1108", "HQ24", "0001104659-08-071390", "EX-99.1__*.rows.txt", "Hewlett-Packard preliminary Q4 fiscal 2008 results (8-K exhibit 99.1)",
         "preliminary Q4 FY08 revenue; the Q1 FY09 and FY2009 outlook"),
        ("SAM", "HQ30", "0000047217-09-000035", "EX-99.1__*.rows.txt", "Hewlett-Packard Securities Analyst Meeting, fiscal 2010 outlook (8-K exhibit 99.1)",
         "the FY2010 outlook"),
        ("P1109", "HQ31", "0001104659-09-064200", "EX-99.1__*.rows.txt", "Hewlett-Packard preliminary Q4 fiscal 2009 results (8-K exhibit 99.1)",
         "preliminary Q4 FY09 revenue; the Q1 FY10 and FY2010 outlook")]:
    src(sid, acc, title, sup)
    E8[key] = (sid, path(acc, pat), acc)

# ── the selected data and the statements of earnings of each annual report ──────────────────────────────────────────────────────
STMT = r"(?i)^(for the following years ended october 31.*\| 20\d\d|total net revenue \|)"
BAL = r"(?i)^(Current assets:|october 31 in millions, except par value.*)"
SELA = r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$"
SEL = {}   # 10-K key -> {fiscal year: {rev, eps, rows}} from its five-year table
for y in range(2002, 2010):
    p = K[f"F{y}"][1]
    rev, a = row(p, r"Net revenue", SELA, n=5)
    eps, b = row(p, r"Diluted", SELA, n=5)
    SEL[f"F{y}"] = {y - i: dict(rev_m=rev[i], eps=eps[i], rows=[a, b]) for i in range(5)}
r01 = "Net revenue...................................... $45,226 $48,870 $42,371 $39,330 $35,358"
v = S(K["F2001"][1], r01, "45,226", "48,870", "42,371", "39,330", "35,358")
SEL["F2001"] = {2001 - i: dict(rev_m=v[i], rows=[flat(r01)]) for i in range(5)}

ST = {}    # 10-K key -> {fiscal year: {rev, cos (every cost-of-sales line), rd, sga, oi, ...}} from its statements (three years)
TXT = {    # the plain-text reports: the statement's lines, latest year first
    "F1999": (1999, dict(rev=[("Total net revenue 42,370 39,419 35,465", "42,370", "39,419", "35,465")],
                         cos=[("Cost of products sold 25,498 24,295 21,326", "25,498", "24,295", "21,326"),
                              ("Cost of services 4,222 3,495 3,198", "4,222", "3,495", "3,198")],
                         rd=[("Research and development 2,440 2,380 2,191", "2,440", "2,380", "2,191")],
                         sga=[("Selling, general and administrative 6,522 5,850 5,345", "6,522", "5,850", "5,345")],
                         oi=[("Earnings from operations 3,688 3,399 3,405", "3,688", "3,399", "3,405")])),
    "F2000": (2000, dict(rev=[("Total net revenue 48,782 42,370 39,419", "48,782", "42,370", "39,419")],
                         cos=[("Cost of products sold 29,727 25,305 24,044", "29,727", "25,305", "24,044"),
                              ("Cost of services 5,137 4,415 3,746", "5,137", "4,415", "3,746")],
                         rd=[("Research and development 2,646 2,440 2,380", "2,646", "2,440", "2,380")],
                         sga=[("Selling, general and administrative 7,383 6,522 5,850", "7,383", "6,522", "5,850")],
                         oi=[("Earnings from operations 3,889 3,688 3,399", "3,889", "3,688", "3,399")])),
    "F2001": (2001, dict(rev=[("Total net revenue 45,226 48,870 42,371", "45,226", "48,870", "42,371")],
                         cos=[("Total cost of sales 33,474 35,046 29,888", "33,474", "35,046", "29,888")],
                         rd=[("Research and development 2,670 2,634 2,440", "2,670", "2,634", "2,440")],
                         sga=[("Selling, general and administrative 7,259 7,063 6,225", "7,259", "7,063", "6,225")],
                         oi=[("Earnings from operations 1,439 4,025 3,818", "1,439", "4,025", "3,818")]))}
for key, (fy, sn) in TXT.items():
    v = {k: [sum(c) for c in zip(*(S(K[key][1], *a) for a in xs))] for k, xs in sn.items()}
    ST[key] = {fy - i: {k: x[i] for k, x in v.items()} | {"rows": {k: [a[0] for a in xs] for k, xs in sn.items()}} for i in range(3)}
for y in range(2002, 2010):
    p = K[f"F{y}"][1]
    one = lambda r, at=STMT: row(p, r, at, n=3)
    lab = dict(rev=[r"Total net revenue"], cos=[r"Cost of products", r"Cost of services", r"Financing interest"],
               rd=[r"Research and development"], sga=[r"Selling, general and administrative"],
               oi=[r"(\(Loss\) e|E)arnings (\(loss\) )?from operations"], sh=[r"Diluted"])
    if y >= 2004:
        lab |= dict(pti=[r"Earnings (\(loss\) )?before taxes"], tax=[r"Provision for (\(benefit from\) )?taxes"],
                    ni=[r"Net earnings( \(loss\))?"])
    v, rows = {}, {}
    for k, rs in lab.items():
        if k == "sh":
            got = [row(p, r"Diluted", STMT, r"(?i)^Weighted[- ]average shares used|^Basic \| 2,499", n=3)]
        else:
            got = [one(r) for r in rs]
        v[k] = [sum(c) for c in zip(*(g[0] for g in got))]
        rows[k] = [g[1] for g in got]
    ST[f"F{y}"] = {y - i: {k: x[i] for k, x in v.items()} | {"rows": rows} for i in range(3)}
for key in ST:                 # the statements' net revenue equals the selected data's
    for y, d in ST[key].items():
        if key in SEL:
            assert d["rev"] == SEL[key][y]["rev_m"], (key, y)
INVTXT = {"F1998": ("Inventory 6,184 6,763", "6,184", "6,763"), "F1999": ("Inventory 4,863 4,699", "4,863", "4,699"),
          "F2000": ("Inventory 5,699 4,863", "5,699", "4,863"), "F2001": ("Inventory 5,204 5,699", "5,204", "5,699")}
INV = {k: S(K[k][1], *a) for k, a in INVTXT.items()}
INVROW = {k: a[0] for k, a in INVTXT.items()}
R98 = "Total net revenue 47,061 42,895 38,420"
REV98 = S(K["F1998"][1], R98, "47,061", "42,895")
for y in range(2002, 2010):
    INV[f"F{y}"], INVROW[f"F{y}"] = row(K[f"F{y}"][1], r"Inventory", STMT, BAL, n=2)

# ── rule T: ten changes, FY1998-FY2007, the decade of the vintage public on 2008-01-04 (the FY2007 10-K) ─────────────────────────
RT = {"revenue": {"measure": "net revenue growth, % (selected financial data)", "unit": 1, "lower_is_better": False},
      "gross_margin": {"measure": "gross-margin change, bp (net revenue less every cost-of-sales line, statements of earnings)", "unit": 10,
                       "lower_is_better": False},
      "opex_gap": {"measure": "growth of R&D plus SG&A less net revenue growth, pp (statements of earnings)", "unit": 1,
                   "lower_is_better": True},
      "inventory_gap": {"measure": "year-end inventory growth less net revenue growth, pp (balance sheets and statements of earnings)",
                        "unit": 1, "lower_is_better": True},
      "op_margin": {"measure": "operating-margin change, bp (statements of earnings)", "unit": 10, "lower_is_better": False}}
for k in RT:
    RT[k].update(values={}, raw={})
SELKEY = {y: f"F{min(y + 3, 2007)}" for y in range(1998, 2008)}   # the latest five-year table that holds the year and the one before
STKEY = {y: f"F{min(y + 1, 2007)}" for y in range(1998, 2008)}    # the latest three-year statements that hold both
for y in range(1998, 2008):
    key = SELKEY[y]
    a, b = SEL[key][y - 1]["rev_m"], SEL[key][y]["rev_m"]
    RT["revenue"]["raw"][str(y)] = {"source": K[key][0], "revenue_m": [a, b], "rows": SEL[key][y]["rows"][:1]}
    RT["revenue"]["values"][str(y)] = pct(a, b)
    key = STKEY[y]
    d0, d1 = ST[key][y - 1], ST[key][y]
    rv, rw = [d0["rev"], d1["rev"]], d1["rows"]
    gp = [rv[0] - d0["cos"], rv[1] - d1["cos"]]
    RT["gross_margin"]["raw"][str(y)] = {"source": K[key][0], "gross_margin_m": gp, "revenue_m": rv, "rows": rw["rev"] + rw["cos"]}
    RT["gross_margin"]["values"][str(y)] = r1((gp[1] / rv[1] - gp[0] / rv[0]) * 10000)
    RT["op_margin"]["raw"][str(y)] = {"source": K[key][0], "op_income_m": [d0["oi"], d1["oi"]], "revenue_m": rv, "rows": rw["rev"] + rw["oi"]}
    RT["op_margin"]["values"][str(y)] = r1((d1["oi"] / rv[1] - d0["oi"] / rv[0]) * 10000)
    rd, sg = [d0["rd"], d1["rd"]], [d0["sga"], d1["sga"]]
    RT["opex_gap"]["raw"][str(y)] = {"source": K[key][0], "rd_m": rd, "sga_m": sg, "revenue_m": rv, "rows": rw["rev"] + rw["rd"] + rw["sga"]}
    RT["opex_gap"]["values"][str(y)] = r2(pctu(rd[0] + sg[0], rd[1] + sg[1]) - pctu(*rv))
    key = f"F{y}"                                                  # year-end inventories: each year's own 10-K, with its net revenue
    i1, i0 = INV[key]
    rv = [REV98[1], REV98[0]] if y == 1998 else [ST[key][y - 1]["rev"], ST[key][y]["rev"]]
    RT["inventory_gap"]["raw"][str(y)] = {"source": K[key][0], "inventory_m": [i0, i1], "revenue_m": rv,
                                          "rows": [INVROW[key]] + ([R98] if y == 1998 else ST[key][y]["rows"]["rev"])}
    RT["inventory_gap"]["values"][str(y)] = r2(pctu(i0, i1) - pctu(*rv))
for k in RT:
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    med = (v[4] + v[5]) / 2
    assert len(v) == 10
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    RT[k]["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
LOSS02 = SEL["F2006"][2002]
assert LOSS02["eps"] == -0.36
PF02 = quote(path("0001047469-02-003825", "EX-99.1__*.rows.txt"), "amortization of goodwill and purchased intangibles, restructuring charges")
# the items FY2005 lists (the FY2005 10-K's selected data): net of taxes, with the amortization, and the tax on repatriated earnings
P5 = K["F2005"][1]
c5, ra = row(P5, r"Total charges, net of taxes", SELA, n=5)
l5, rb = row(P5, r"Total losses, net of taxes", SELA, n=5)
JOBS = quote(P5, "The tax expense was the result primarily of $792 million associated with the repatriation of $14.5 billion")
rst, rc = row(P5, r"Restructuring charges", SELA, n=5)
assert c5[0] + l5[0] + 792 < SEL["F2005"][2005]["rev_m"] and c5[0] + l5[0] + 792 == 2377 and ST["F2005"][2005]["ni"] == 2398
SBC, rd_ = row(K["F2007"][1], r"Stock-based compensation expense", SELA, n=5)
LEAD = {"F2007": "HP is a leading global provider of products, technologies, software, solutions and services to individual consumers, small- "
                 "and medium-sized businesses (\"SMBs\") and large enterprises, including in the public and education sectors."}
LEAD["F2008"] = LEAD["F2007"].replace("including in the public", "including the public")
LEAD["F2009"] = LEAD["F2007"].replace("including in the public and education", "including customers in the government, health and education")
COMP = "The markets for each of our business segments are characterized by vigorous competition among major corporations with long-established " \
       "positions and a large number of new and rapidly growing firms."
ECON = {"F2007": "Economic weakness and constrained IT spending has previously resulted, and may result in the future, in decreased revenue, "
                 "gross margin, earnings or growth rates and problems with our ability to manage inventory levels and collect customer "
                 "receivables.",
        "F2008": "Economic weakness and constrained IT spending has resulted, and may result in the future, in decreased revenue, gross margin, "
                 "earnings or growth rates and problems with our ability to manage inventory levels and collect customer receivables.",
        "F2009": "Economic weakness and uncertainty have resulted, and may result in the future, in decreased revenue, gross margin, earnings or "
                 "growth rates and difficulty managing inventory levels."}
RIVAL = {"F2007": "systems integration firms such as Accenture Ltd., outsourcing firms such as Electronic Data Systems Corporation, and "
                  "offshore companies",
         "F2008": "systems integration firms such as Accenture Ltd. and offshore companies such as Fujitsu and India-based competitors Wipro "
                  "Ltd, Infosys Technologies Ltd. and Tata Consultancy Services Ltd."}
RIVAL["F2009"] = RIVAL["F2008"]
OWN = "the combination of our expertise in infrastructure management with skilled global resources"
DIV = {"F2007": "The current rate is $0.08 per share per quarter.", "F2008": "The trend has been to declare $0.16 per share every first and third "
       "quarters and to pay $0.08 per share per quarter."}
DIV["F2009"] = DIV["F2008"]
SEGS = {2007: ("HP Services", "Enterprise Storage and Servers", "HP Software", "Personal Systems Group", "Imaging and Printing Group",
               "HP Financial Services", "Corporate Investments")}
SEGS[2008] = SEGS[2007]
SEGS[2009] = ("Services",) + SEGS[2007][1:]


def vintage(key, fy):
    sid, p, _ = K[key]
    years = list(range(2003, fy + 1))
    of, shof = {}, {}
    for y in years:            # the latest filing by this vintage's date that reports the year
        k = next(k for k in (f"F{z}" for z in range(fy, 2006, -1)) if y in SEL[k])
        of[y] = (K[k][0], int(k[1:]), SEL[k][y])
        k = next(k for k in (f"F{z}" for z in range(fy, 2004, -1)) if y in ST[k])
        shof[y] = (K[k][0], int(k[1:]), ST[k][y])
    eps = {y: of[y][2]["eps"] for y in years}
    q = [quote(p, LEAD[key]), quote(p, COMP), quote(p, ECON[key])]
    quote(p, DIV[key])
    quote(p, RIVAL[key])
    quote(p, OWN)
    assert "New York Stock Exchange" in text(p)[0]
    assert not re.search(r"(?i)cyclical", text(p)[0]), key          # the word is nowhere in the 10-K
    span = "the FY2007 10-K does not call" if fy == 2007 else f"no Hewlett-Packard 10-K of FY2007-FY{fy} calls"
    why = (f"'{q[0]}' '{q[1]}' '{q[2]}' (FY{fy} 10-K); DURABLE: {span} its own business cyclical (the MU, INTC and CSCO rule: the word "
           "does not appear); of the themes in taxonomy_eras.json only OFFSHORE is live on this date, and its scope covers "
           "the services business (watch list)")
    d, prev = ST[key][fy], ST[key][fy - 1]
    ocf, rf = row(p, r"Net cash provided by operating activities", STMT, n=3)
    capex, rg = row(p, r"Investment in property, plant and equipment", STMT, n=3)
    lines, groups, segrows = text(p)[2], [], []
    i = next(k for k in range(len(lines)) if re.match(r"Total HP consolidated net revenue \|", lines[k]))
    for name in SEGS[fy]:
        ln = next(x for x in lines[i - 25:i] if re.match(re.escape(name) + r"(\(1\))? \|", x))
        c = cells_of(ln)
        CHECK.setdefault(p, []).append(ln)
        segrows.append(ln)
        groups.append([name, round(num(c[1]) / 1000, 4), r1((num(c[1]) / num(c[2]) - 1) * 100)])
    tot, _r = row(p, r"Total segments", STMT, n=3)
    eli, _s = row(p, r"Eliminations of inter-segment net revenue and other", STMT, n=3)
    assert round(sum(g[1] for g in groups) * 1000) == tot[0] and tot[0] + eli[0] == d["rev"], (key, groups, tot, eli)
    groups.sort(key=lambda g: -g[1])
    rows = d["rows"]
    FY = f"FY{fy % 100:02d}"
    m = lambda x: f"${x:,.0f}M"
    return {
        "published": SOURCES[sid]["published"],
        "sources": sorted({of[y][0] for y in years} | {shof[y][0] for y in years} | {sid, "HQ8", "HQ9", "HQ10", "HQ11"}, key=sidn),
        "fy_label": FY, "tenk": f"FY{fy}", "kind": "DURABLE", "why": why,
        "offshore": {"rivals": quote(p, RIVAL[key]), "own": OWN, "named": fy >= 2008},
        "eps_normalized": {str(y): eps[y] for y in years},
        "eps_sources": {str(y): of[y][0] for y in years},
        "eps_published": {str(y): SOURCES[of[y][0]]["published"] for y in years},
        "eps_excluded": {},
        "eps_first_excluded": {"2002": (
            "a loss: $(0.36) a diluted share (FY2006 10-K), no figure excluding only one-offs (the pro forma figures of the Q4 fiscal 2002 "
            f"release also leave out '{PF02.split(',')[0]}'); an excluded year that is not the latest takes the years before it (the PFE 2003, MU "
            "FY2003 and CSCO FY2001 rule), so the history and the P/E window start with FY2003, on 2002-11-01")},
        "eps_first_excluded_rows": LOSS02["rows"][1:],
        "revenue_usd_b": {str(y): round(of[y][2]["rev_m"] / 1000, 6) for y in years},
        "revenue_sources": {str(y): of[y][0] for y in years},
        "diluted_shares_m": {str(y): shof[y][2]["sh"] for y in years},
        "shares_sources": {str(y): shof[y][0] for y in years},
        "shares_published": {str(y): SOURCES[shof[y][0]]["published"] for y in years},
        "eps_rows": {str(y): of[y][2]["rows"] + shof[y][2]["rows"]["sh"] for y in years},
        "one_off_test": {"2005": {"net_earnings_m": 2398.0, "charges_net_of_tax_m": c5[0], "losses_net_of_tax_m": l5[0], "repatriation_tax_m": 792.0,
                                  "rows": [ra, rb, rc], "quote": JOBS}},
        "normalization": (
            "GAAP diluted EPS, each year from the latest filing that reports it: " +
            ", ".join(f"FY{y % 100:02d} FY{of[y][1]} 10-K" for y in years) +
            "; the releases' non-GAAP EPS leaves out the amortization of purchased intangible assets, which recurs (not used: the AVGO, PFE "
            "and CSCO rule), and no figure excluding only one-offs is published, so restructuring, in-process R&D and pension "
            f"curtailment items stay in; FY05 passes the AAPL FY2002 test: its listed charges and losses net of taxes (${c5[0]:,.0f}M, "
            f"amortization included, and ${l5[0]:,.0f}M) and the $792M tax on repatriated earnings are $2,377M, under its net earnings of "
            f"$2,398M; stock-based compensation is ${SBC[4]:,.0f}M, ${SBC[3]:,.0f}M and ${SBC[2]:,.0f}M in FY03-FY05 and ${SBC[1]:,.0f}M in "
            "FY06, the first year under SFAS 123R (a seam as published, FY2007 10-K)"),
        "normalization_rows": [rd_],
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": r2(d["oi"] / d["rev"] * 100),
        "prev_fy_op_margin_note": f"{FY} earnings from operations {m(d['oi'])} / net revenue {m(d['rev'])} (FY{fy} 10-K)",
        "prev_fy_pretax_margin": r2(d["pti"] / d["rev"] * 100),
        "prev_fy_pretax_margin_note": f"{FY} earnings before taxes {m(d['pti'])} / net revenue {m(d['rev'])} (FY{fy} 10-K)",
        "prev_fy_gross_margin": r2((d["rev"] - d["cos"]) / d["rev"] * 100), "prev_fy_sales_growth": r1(pct(prev["rev"], d["rev"])),
        "tax_rate": round(d["tax"] / d["pti"], 4),
        "tax_note": f"{FY} provision for taxes {m(d['tax'])} / earnings before taxes {m(d['pti'])} (FY{fy} 10-K)",
        "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": FY,
        "fcf_note": f"net cash provided by operating activities {m(ocf[0])} less investment in property, plant and equipment {m(abs(capex[0]))}",
        "dividend_annual": 0.32, "dividend_note": f"4 x $0.08: '{DIV[key]}' (FY{fy} 10-K)",
        "cash_return_text": f"dividend $0.08 a quarter (FY{fy} 10-K)",
        "business_line": "computers, printers, servers and storage, services and software",
        "groups": groups, "groups_rows": segrows,
        "groups_basis": f"{FY} net revenue by segment before inter-segment eliminations (FY{fy} 10-K)",
        "company": "Hewlett-Packard Company", "exchange": "New York Stock Exchange", "pe_window_start": "2002-11-01",
        "rows": [x for k in ("rev", "cos", "oi", "pti", "tax", "ni") for x in rows[k]] + [rf, rg]}


V = [vintage("F2007", 2007), vintage("F2008", 2008), vintage("F2009", 2009)]

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
money = lambda x: f"${x:,.0f}M"
QTR = r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$"               # the three-month statement: the quarter, the quarter before, a year ago
YTD = r"^Net revenue \| [\d,]+ \| [\d,]+$"                           # the year's statement in a Q4 release
BS = r"^Current assets:"


def inv_of(key):
    """A quarter-end's inventory from its own release (the first column)."""
    v, ln = row(R[key][2], r"Inventory", BS, n=2)
    return v[0], R[key][0], ln


def stmt(p, at, n):
    # the FY2009 releases mark reclassified lines with '(d)' in a cell of its own: dropped by the pattern below
    def one(label, after=None):
        lines = text(p)[2]
        i = next(k for k in range(len(lines)) if re.search(at, lines[k]))
        if after:
            i = next(k for k in range(i, len(lines)) if re.search(after, lines[k]))
        for ln in lines[i:]:
            c = cells_of(ln)
            body = [x for x in c[1:] if x and not re.fullmatch(r"\([a-z]\)", x)]
            if re.fullmatch(label, c[0]) and len(body) == n and all(NUMCELL.match(x) for x in body):
                CHECK.setdefault(p, []).append(ln)
                return [num(x) for x in body], ln
        raise AssertionError((p, label))
    g = dict(sales=one(r"Net revenue"), cos=one(r"Cost of sales"), rd=one(r"Research and development"),
             sga=one(r"Selling, general and administrative"), op=one(r"Earnings from operations"), pti=one(r"Earnings before taxes"),
             tax=one(r"Provision for (\(benefit from\) )?taxes(\([a-z]\))?"), ni=one(r"Net earnings"))
    g["eps"] = one(r"Diluted", r"^Net earnings per share")
    g["shares"] = one(r"Diluted", r"(?i)^Weighted[- ]average shares used")
    return g


def qtr(key, quarter, fy, q, period_end, release, inv_key, next_print, note=None):
    sid, p, pb, acc = R[key]
    day, when = pub(acc)
    g = stmt(p, QTR, 3)
    v = {k: x[0] for k, x in g.items()}
    inv, inv_row = row(pb, r"Inventory", BS, n=2)
    cash, c1 = row(pb, r"Cash and cash equivalents", BS, n=2)
    sti, c2 = row(pb, r"Short-term investments", BS, n=2)
    npay, c3 = row(pb, r"Notes payable and short-term borrowings", BS, n=2)
    ltd, c4 = row(pb, r"Long-term debt", BS, n=2)
    ip = (inv[1], sid, inv_row) if inv_key == key else inv_of(inv_key)     # a Q4: the release's prior year-end column
    s = v["sales"]
    raw = dict(sales_m=s[0], sales_prior_m=s[2], gross_profit_m=s[0] - v["cos"][0], gross_profit_prior_m=s[2] - v["cos"][2],
               rd_m=v["rd"][0], rd_prior_m=v["rd"][2], sga_m=v["sga"][0], sga_prior_m=v["sga"][2],
               op_income_m=v["op"][0], op_income_prior_m=v["op"][2], inventory_m=inv[0], inventory_prior_m=ip[0], sales_prev_q_m=s[1])
    gm, gm0 = raw["gross_profit_m"] / s[0] * 100, raw["gross_profit_prior_m"] / s[2] * 100
    om, om0 = raw["op_income_m"] / s[0] * 100, raw["op_income_prior_m"] / s[2] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    sg = pctu(s[2], s[0])
    buy = quote(p, re.search(r"HP’s dividend payment of \$0\.08 per share .*? million\. HP utilized .*? open market\.", text(p)[0]).group(0))
    lead = quote(p, re.search(r"HP today announced financial results for its .*?effects of currency\.", text(p)[0]).group(0))
    cc = [int(x) * (-1 if w == "down" else 1) for w, x in re.findall(r"(up|down|or) (\d+)% when adjusted", lead)][0]
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release,
          "release_time": f"after the close: 8-K {when}; public before the open of the next trading day",
          "period_end": period_end, "raw": raw,
          "rows": {k: x[1] for k, x in g.items()} | dict(inv=inv_row, cash=c1, investments=c2, notes_payable=c3, ltd=c4),
          "inventory_prior_row": {"source": ip[1], "row": ip[2]}, "extra_sources": sorted({ip[1]} - {sid}, key=sidn),
          "sales_b": round(s[0] / 1000, 4), "sales_pct": r1(sg), "sales_cc_pct": cc, "seq_pct": r1(pctu(s[1], s[0])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pctu(ox0, ox)), "opex_gap_pp": r1(pctu(ox0, ox) - sg),
          "inventory_b": round(inv[0] / 1000, 4), "inventory_pct": r1(pctu(ip[0], inv[0])),
          "inventory_gap_pp": r1(pctu(ip[0], inv[0]) - sg),
          "eps_q": v["eps"][0], "eps_q_prior": v["eps"][2], "diluted_shares_m": v["shares"][0],
          "cash_b": round((cash[0] + sti[0]) / 1000, 3), "ltd_b": round(ltd[0] / 1000, 3),
          "debt_note": f"debt ${(ltd[0] + npay[0]) / 1000:.3f}B",
          "sales_note": f"net revenue {money(s[0])} vs {money(s[2])} a year earlier, {money(s[1])} the quarter before; '{lead}'",
          "inventory_note": f"inventory {money(inv[0])} ({period_end}) vs {money(ip[0])} a year earlier (" +
                            ("the release's prior year-end column)" if inv_key == key else "the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS ${v['eps'][0]:.2f} vs ${v['eps'][2]:.2f}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print,
          "cash_return_text": f"'{buy}' ({quarter} release)"}
    if note:
        pr |= note(p)
    if q == 4:                             # the full year extends the history from the release until the 10-K
        f = f"FY{fy % 100:02d}"
        rel = f"{quarter} release"
        y = {k: x[0] for k, x in stmt(p, YTD, 2).items()}
        yr = [x[1] for x in stmt(p, YTD, 2).values()]
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f, "eps_normalized": y["eps"][0], "revenue_usd_b": round(y["sales"][0] / 1000, 6),
            "diluted_shares_m": y["shares"][0], "normalization_note": f"{f} from the {rel} (GAAP)",
            "op_margin": r2(y["op"][0] / y["sales"][0] * 100),
            "op_margin_note": f"{f} earnings from operations {money(y['op'][0])} / net revenue {money(y['sales'][0])} ({rel})",
            "pretax_margin": r2(y["pti"][0] / y["sales"][0] * 100),
            "pretax_margin_note": f"{f} earnings before taxes {money(y['pti'][0])} / net revenue {money(y['sales'][0])} ({rel})",
            "gross_margin": r2((1 - y["cos"][0] / y["sales"][0]) * 100), "sales_growth": r1(pct(y["sales"][1], y["sales"][0])),
            "tax_rate": round(y["tax"][0] / y["pti"][0], 4),
            "tax_note": f"{f} provision for taxes {money(y['tax'][0])} / earnings before taxes {money(y['pti'][0])}", "rows": yr}
        vk = {2007: V[0], 2008: V[1], 2009: V[2]}[fy]                # the 10-K that follows agrees with the release (asserted)
        assert (vk["eps_normalized"][str(fy)], vk["diluted_shares_m"][str(fy)], vk["revenue_usd_b"][str(fy)]) == (
            y["eps"][0], y["shares"][0], round(y["sales"][0] / 1000, 6)), fy
    PR.append(pr)


def n409(p):
    """The Q4 FY09 release restates fiscal 2009's first three quarters for two accounting standards it adopts."""
    s = "HP adopted these standards as of the beginning of fiscal 2009; therefore the previously reported quarterly results have been restated " \
        "to reflect the impact of adoption."
    v, ln = row(p, r"Net revenue", r"^Net revenue \| 27,585 \| 27,383 \| 28,807$", n=3)
    a = PR[-1]
    assert a["quarter"] == "Q3 FY09"
    return {"note": "the quarter before is as this release restates it: '" + quote(p, s) + "'",
            "restated_quarters": {"Q3 FY09": v[0], "Q2 FY09": v[1], "Q1 FY09": v[2]}, "restated_row": ln,
            "prev_restated": {"quarter": "Q3 FY09", "sales_m": v[0], "sales_prior_m": a["raw"]["sales_prior_m"],
                              "sales_pct": r1(pctu(a["raw"]["sales_prior_m"], v[0]))}}


qtr("Q307", "Q3 FY07", 2007, 3, "2007-07-31", "Aug 16", "Q306", "Q4 FY07 print (November)")
qtr("Q407", "Q4 FY07", 2007, 4, "2007-10-31", "Nov 19", "Q407", "Q1 FY08 print (February)")
qtr("Q108", "Q1 FY08", 2008, 1, "2008-01-31", "Feb 19", "Q107", "Q2 FY08 print (May)")
qtr("Q208", "Q2 FY08", 2008, 2, "2008-04-30", "May 20", "Q207", "Q3 FY08 print (August)")
qtr("Q308", "Q3 FY08", 2008, 3, "2008-07-31", "Aug 19", "Q307", "Q4 FY08 print (November)")
qtr("Q408", "Q4 FY08", 2008, 4, "2008-10-31", "Nov 24", "Q408", "Q1 FY09 print (February)", lambda p: {
    "note": "the quarter holds EDS, acquired in August 2008: '" + quote(p, "Excluding EDS revenue, net revenue grew 5% year over year or 2% when "
            "adjusted for the effects of currency.") + "'"})
qtr("Q109", "Q1 FY09", 2009, 1, "2009-01-31", "Feb 18", "Q108", "Q2 FY09 print (May)")
qtr("Q209", "Q2 FY09", 2009, 2, "2009-04-30", "May 19", "Q208", "Q3 FY09 print (August)")
qtr("Q309", "Q3 FY09", 2009, 3, "2009-07-31", "Aug 18", "Q308", "Q4 FY09 print (November)")
qtr("Q409", "Q4 FY09", 2009, 4, "2009-10-31", "Nov 23", "Q409", "Q1 FY10 print (February)", n409)
BYQ = {p["quarter"]: p for p in PR}

# ── guides: the next quarter's revenue and the fiscal year's revenue and GAAP EPS, in numbers, from each release and three other 8-Ks ─
G, FG = [], []
N = r"\$(\d+(?:\.\d+)?)"
WORD = {"two": 2, "three": 3, "five": 5}


def base(quarter, by):
    """The net revenue of a quarter from the latest filing public on the guide's date that reports it."""
    best = None
    for p in PR:
        if p["published"] <= by and p["quarter"] == quarter:
            best = (p["raw"]["sales_m"], p["source"])
        if p["published"] <= by and quarter in p.get("restated_quarters", {}):
            best = (p["restated_quarters"][quarter], p["source"])
    if best is None:                       # Q1 and Q2 FY07: their own releases, not prints of this sheet
        key = {"Q1 FY07": "Q107", "Q2 FY07": "Q207"}[quarter]
        v, _ = row(R[key][1], r"Net revenue", QTR, n=3)
        assert SOURCES[R[key][0]]["published"] <= by
        best = (v[0], R[key][0])
    return best


def guide(where, doc, quarter, q, kind, fx=None, fxq=None, display=None, lc=None):
    sid, p = where[0], where[1]
    day = SOURCES[sid]["published"]
    quote(p, q)
    prior_q = f"{quarter[:5]}{int(quarter[5:]) - 1:02d}"
    b, bsid = base(prior_q, day)
    g = {"fy": 2000 + int(quarter[-2:]), "published": day, "source": sid, "doc": doc, "quarter": quarter, "quote": q, "kind": kind,
         "prior_label": prior_q, "prior_sales_m": b, "prior_source": bsid}
    if kind in ("level", "preliminary"):
        x = [round(float(t) * 1000, 1) for t in re.findall(N, q)]
        g["level_m"] = [x[0], x[-1]]
        g["reported_pct"] = [r1(pctu(b, t)) for t in g["level_m"]]
    elif kind == "stated":
        x = [WORD[w] for w in re.search(r"decline approximately (\w+) to (\w+) percent", q).groups()]
        g["reported_pct"] = [-float(x[1]), -float(x[0])]
    else:                                  # against the quarter before, read against the year-ago quarter
        m = re.search(r"flat to down (\d+) percent sequentially|up approximately (\d+)% sequentially", q)
        g["seq_pct"] = [-float(m[1]), 0.0] if m[1] else [float(m[2])] * 2
        pv = BYQ[f"Q{int(quarter[1]) - 1} {quarter[3:]}"]
        g["seq_base_m"], g["seq_label"] = pv["raw"]["sales_m"], pv["quarter"]
        g["level_m"] = [round(pv["raw"]["sales_m"] * (1 + t / 100), 1) for t in g["seq_pct"]]
        g["reported_pct"] = [r1(pctu(b, t)) for t in g["level_m"]]
    if fx:
        g["fx_points"], g["fx_quote"] = fx, quote(p, fxq)
        g["yoy_pct"] = [r1(t + sum(fx) / len(fx)) for t in g["reported_pct"]]
    elif lc:                               # the release states the same growth without currency
        g["lc_stated_pct"], g["lc_quote"] = lc[0], quote(p, lc[1])
        g["yoy_pct"] = [float(lc[0])] * 2
    else:
        g["yoy_pct"] = list(g["reported_pct"])
    if display:
        g["display"] = quote(p, display)
    G.append(g)


def fyguide(where, doc, fy, eps_q, rev_q=None, scope=None, ref=None):
    sid, p = where[0], where[1]
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_quote": quote(p, eps_q)}
    if ref:                                # 'in-line with the mid-point' of an earlier range: that range's midpoint, a point
        g["eps_range"], g["refers_to"] = [round(sum(ref["eps_range"]) / 2, 4)] * 2, ref["doc"]
        g["revenue_pct"], g["revenue_quote"] = [sum(ref["revenue_pct"]) / 2] * 2, eps_q
    else:
        m = re.search(r"GAAP diluted (?:EPS|earnings per share \(EPS\))(?: is expected to be)?(?: approximately)?(?: in the range of)? " + N + " to " + N,
                      eps_q) or re.search(r"diluted EPS is expected to be approximately " + N + " to " + N, eps_q)
        assert "non-GAAP" not in m.group(0) and m.start() >= 0
        g["eps_range"] = [float(m[1]), float(m[2])]
        r = quote(p, rev_q)
        g["revenue_quote"] = r
        m = re.search(r"decline approximately (\w+) to (\w+) percent", r)
        if m:
            x = [WORD.get(w) or int(w) for w in m.groups()]
            g["revenue_pct"] = [-float(x[1]), -float(x[0])]
        else:
            x = [round(float(t) * 1000, 1) for t in re.findall(N, r)][:2]
            g["revenue_m"] = [x[0], x[-1]]
    if scope:
        g["scope"] = quote(p, scope)
    FG.append(g)
    return g


NOEDS = "These estimates for both the third fiscal quarter and full year of fiscal 2008 do not reflect the potential impact of the acquisition of " \
        "Electronic Data Systems Corporation (EDS) that HP announced today."
FX09 = "the company now expects an unfavorable year-over-year currency impact on revenue of approximately 5 percentage points in the first " \
       "quarter and roughly 6-7 percentage points for the full fiscal year and this impact is reflected in its outlook."
FX209 = "HP has assumed that currency exchange rates will have an unfavorable year-over-year impact on revenue of approximately 7 or 8 " \
        "percentage points for the second quarter of FY09 and the full year FY09."
r = R["Q407"]
guide(r, "Q4 FY07 release", "Q1 FY08", "HP estimates Q1 FY08 revenue will be approximately $27.4 billion to $27.5 billion.", "level")
fyguide(r, "Q4 FY07 release", 2008, "FY08 GAAP diluted EPS is expected to be in the range of $3.12 to $3.17",
        "HP estimates FY08 revenue will be approximately $111.5 billion.")
r = R["Q108"]
guide(r, "Q1 FY08 release", "Q2 FY08", "HP estimates Q2 FY08 revenue will be approximately $27.7 billion to $27.9 billion.", "level")
fyguide(r, "Q1 FY08 release", 2008, "FY08 GAAP diluted EPS is expected to be in the range of $3.26 to $3.30",
        "HP estimates FY08 revenue will be approximately $113.5 billion to $114.0 billion.")
r = E8["P0508"]
guide(r, "8-K of 2008-05-13", "Q2 FY08", "HP today announced preliminary results for the second fiscal quarter 2008, with revenue of $28.3 billion",
      "preliminary")
guide(r, "8-K of 2008-05-13", "Q3 FY08", "For the third fiscal quarter of 2008, HP estimates revenue of approximately $27.3 billion to $27.4 billion",
      "level", display=NOEDS)
fyguide(r, "8-K of 2008-05-13", 2008, "FY08 GAAP diluted EPS is expected to be in the range of $3.30 to $3.34",
        "HP estimates full-year FY08 revenue will be approximately $114.2 billion to $114.4 billion", NOEDS)
r = R["Q208"]
guide(r, "Q2 FY08 release", "Q3 FY08", "HP estimates Q3 FY08 revenue will be approximately $27.3 billion to $27.4 billion.", "level")
fyguide(r, "Q2 FY08 release", 2008, "FY08 GAAP diluted EPS is expected to be in the range of $3.30 to $3.34",
        "HP estimates FY08 revenue will be approximately $114.2 billion to $114.4 billion")
r = R["Q308"]
guide(r, "Q3 FY08 release", "Q4 FY08", "HP estimates fourth quarter FY08 revenue will be approximately $30.2 billion to $30.3 billion.", "level",
      display="These estimates do not reflect the anticipated financial impact of HP’s acquisition of Electronic Data Systems Corporation, which is "
              "expected to be completed in the fourth quarter of FY08.")
r = E8["P1108"]
guide(r, "8-K of 2008-11-18", "Q4 FY08", "HP today announced preliminary results for the fourth fiscal quarter 2008 with revenue of $33.6 billion",
      "preliminary", lc=(16, "a year-over-year increase of 19% or 16% when adjusted for the effects of currency"),
      display="Excluding the impact of the EDS acquisition, HP revenue grew 5% year over year or 2% when adjusted for the effects of currency.")
fyguide(r, "8-K of 2008-11-18", 2009, "GAAP diluted EPS in the range of $3.38 to $3.53",
        "For the full fiscal year 2009, HP expects revenue of approximately $127.5 billion to $130.0 billion")
r = R["Q408"]
guide(r, "Q4 FY08 release", "Q1 FY09", "For the first fiscal quarter of 2009, HP expects revenue of approximately $32.0 billion to $32.5 billion",
      "level", fx=[5.0], fxq=FX09)
fyguide(r, "Q4 FY08 release", 2009, "GAAP diluted EPS in the range of $3.38 to $3.53",
        "For the full fiscal year 2009, HP expects revenue of approximately $127.5 billion to $130.0 billion", FX09)
r = R["Q109"]
guide(r, "Q1 FY09 release", "Q2 FY09", "HP estimates second quarter FY09 revenue will decline approximately two to three percent from the "
      "prior-year period.", "stated", fx=[7.0, 8.0], fxq=FX209)
fyguide(r, "Q1 FY09 release", 2009, "Full year FY09 GAAP diluted EPS is expected to be approximately $3.19 to $3.31",
        "HP estimates full year FY09 revenue will decline approximately two to five percent from the prior-year period.", FX209)
r = R["Q209"]
guide(r, "Q2 FY09 release", "Q3 FY09", "HP expects third quarter FY09 revenue to be approximately flat to down 2 percent sequentially.", "sequential")
may = fyguide(r, "Q2 FY09 release", 2009, "On a GAAP basis, full year FY09 diluted EPS is expected to be approximately $3.02 to $3.16.",
              "HP estimates full-year FY09 revenue will decline approximately 4 to 5 percent from the prior-year period.")
r = R["Q309"]
guide(r, "Q3 FY09 release", "Q4 FY09", "HP expects fourth quarter FY09 revenue to be up approximately 8% sequentially.", "sequential")
fyguide(r, "Q3 FY09 release", 2009, "For the full year 2009, HP expects revenue and earnings to be in-line with the mid-point of the outlook range "
        "provided on May 19, 2009.", ref=may)
fyguide(E8["SAM"], "8-K of 2009-09-24", 2010, "GAAP diluted earnings per share (EPS) in the range of $3.60 to $3.70",
        "For the full fiscal year, HP expects revenue of approximately $117.0 billion to $118.0 billion")
r = E8["P1109"]
guide(r, "8-K of 2009-11-12", "Q4 FY09", "HP today announced preliminary results for the fourth fiscal quarter 2009, with revenue of $30.8 billion",
      "preliminary", lc=(-5, "down 8% from a year earlier; down 5% when adjusted for the effects of currency"))
fyguide(r, "8-K of 2009-11-12", 2010, "Full fiscal year 2010 GAAP diluted EPS is expected to be in the range of $3.65 to $3.75",
        "HP estimates full fiscal year 2010 revenue will be approximately $118.0 billion to $119.0 billion")
r = R["Q409"]
NO3 = "These estimates for both the first fiscal quarter and full fiscal year of 2010 do not reflect the potential impact of the acquisition of " \
      "3Com Corporation that HP announced on Nov. 11, 2009."
guide(r, "Q4 FY09 release", "Q1 FY10", "For the first fiscal quarter of 2010, HP estimates revenue of approximately $29.6 billion to $29.9 billion",
      "level", display=NO3)
fyguide(r, "Q4 FY09 release", 2010, "Full fiscal year 2010 GAAP diluted EPS is expected to be in the range of $3.65 to $3.75",
        "HP estimates full fiscal year 2010 revenue will be approximately $118.0 billion to $119.0 billion", NO3)
for a, b in ((r"P0508", "Q208"), ("P1108", "Q408"), ("P1109", "Q409")):    # each release repeats the preliminary 8-K's fiscal-year ranges
    x, y = (next(g for g in FG if g["source"] == s) for s in (E8[a][0], R[b][0]))
    assert (x["eps_range"], x["revenue_m"]) == (y["eps_range"], y["revenue_m"]), (a, b)
    x = next(g for g in G if g["source"] == E8[a][0] and g["kind"] == "preliminary")     # and its revenue, to a tenth of a billion
    assert x["level_m"][0] == round(BYQ[x["quarter"]]["raw"]["sales_m"], -2), a

# ── notes: what an 8-K between two releases says (display only, until the next release) ───────────────────────────────────────────
NOTES = []
for key, t in [
        ("P0508", "In the second quarter, preliminary GAAP diluted earnings per share (EPS) were $0.80"),
        ("EDS", "each outstanding share of EDS common stock (other than shares as to which appraisal right have been properly exercised) will be "
                "converted into the right to receive $25.00, without interest."),
        ("EDSC", "HP today announced that it has completed its acquisition of Electronic Data Systems Corporation (EDS)"),
        ("RESTR", "HP expects to eliminate the positions of approximately 24,600 employees, or approximately 7.5% of the combined company’s "
                  "workforce, over the course of the program"),
        ("P1108", "In the fourth quarter, preliminary GAAP and non-GAAP diluted earnings per share (EPS) were $0.84 and $1.03, respectively."),
        ("P1108", "GAAP diluted EPS in the range of $3.38 to $3.53"),
        ("SAM", "GAAP diluted earnings per share (EPS) in the range of $3.60 to $3.70"),
        ("P1109", "In the fourth quarter, preliminary GAAP diluted earnings per share (EPS) were $0.99"),
        ("P1109", "Full fiscal year 2010 GAAP diluted EPS is expected to be in the range of $3.65 to $3.75")]:
    sid, p, acc = E8[key]
    lead = {"$3.38": "fiscal 2009 outlook: ", "$3.60": "fiscal 2010 outlook: "}.get(next((k for k in ("$3.38", "$3.60") if k in t), ""), "")
    NOTES.append({"published": SOURCES[sid]["published"], "source": sid,
                  "text": f"{lead}'{quote(p, t)}' (8-K accepted {SOURCES[sid]['filed'][9:19]})"})

facts = {
    "_doc": ("Dated fact sheet for the HPQ retrospectives (retro/README.md, 'HPQ'), generated by retro/generators/hpq/gen_hpq.py from "
             "Hewlett-Packard's own filings. Every value carries a source id and its publication date; the builder reads nothing published after "
             "AS_OF."),
    "ticker": "HPQ", "sources": dict(sorted(SOURCES.items(), key=lambda kv: sidn(kv[0]))), "history_vintages": V, "prints": PR,
    "guides": G, "fy_guides": FG, "notes": NOTES, "dividends": [], "events": [], "company_names": [], "listings": [], "splits": [], "rule_t": RT,
    "fiscal_calendar": "the year ending October 31 (each 10-K); the company's fiscal-year label",
    "price_basis": ("New York Stock Exchange closes as traded: Yahoo's HPQ series times the factors it books after AS_OF. The 2-for-1 split of "
                    "October 2000 comes before the P/E window (from 2002-11-01) and before every filing whose per-share figures the models read.")}
out = A.out or os.path.join(REPO, "retro", "facts", "HPQ.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
chk = A.checklist or os.path.join(SP, "checklist_hpq.json")
with open(chk, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PR)} prints, {len(G)} quarter guides, {len(FG)} fiscal-year guides, {len(NOTES)} notes")
for k in RT:
    print(k, list(RT[k]["values"].values()), RT[k]["thresholds"])
for v in V:
    print(v["published"], v["eps_normalized"], v["diluted_shares_m"], v["sources"], v["groups"])
for p in PR:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "sales_cc_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
          "op_margin_bp", "opex_gap_pp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior", "cash_b", "debt_note")))
for g in G:
    print(g["published"], g["quarter"], g["kind"], g.get("level_m"), g["prior_sales_m"], g["reported_pct"], "->", g["yoy_pct"])
for g in FG:
    print(g["published"], g["fy"], g["eps_range"], g.get("revenue_m") or g.get("revenue_pct"))
