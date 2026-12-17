#!/usr/bin/env python3
"""Generate retro/facts/XEL.json (2008-2009) from Xcel Energy Inc.'s own filings (edgar.py's converted documents).

Xcel Energy Inc. (NYSE: XEL, CIK 72903) is the holding company formed on 2000-08-18 by the merger of Northern States Power Co. and
New Century Energies (a pooling of interests: earlier years restated), with regulated electric and gas utilities (NSP-Minnesota,
NSP-Wisconsin, Public Service Company of Colorado, Southwestern Public Service). Its consolidated figures and per-share data are read;
the subsidiaries' own filings and securities are never used. Every raw figure is read from its own filing's labelled row (the row text
is kept in the fact and written to the verbatim checklist); every rate, margin, change and rule-T value is computed, never typed; every
quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py).
Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 72903 <dir>
    python3 retro/tools/edgar.py fetch 72903 <dir> --from 2000-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 72903 <dir> --from 2006-10-01 --to 2010-03-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 72903 <dir> --acc 0001104659-07-088752 0001104659-07-088753

    python3 -I retro/generators/xel/gen_xel.py --filings <dir> [--out retro/facts/XEL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_xel.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the WEC, WMB,
OKE, EIX, ETR and AEP pattern), so that each earlier model rebuilds byte for byte.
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
CIK = 72903
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("XEL")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}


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


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").replace("¢", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$")


def cells_of(line):
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote markers like '(a)' dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports, date_only=False):
    day, when = pub(acc)
    if date_only:                      # before 2003 EDGAR records the filing date only
        day, when = ROWS[acc][0], f"filed {ROWS[acc][0]} (EDGAR gives the filing date only)"
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
bp = lambda x0, r0, x1, r1: round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)

# ── sources: the 10-Ks (and the 8-K/A restating the FY2006 10-K's Items 6-8) ─────────────────────────────────────────────────────
TENK = {2000: "0000912057-01-008515", 2001: "0000950137-02-001868", 2002: "0000950134-03-005065", 2003: "0000950134-04-003528",
        2004: "0001104659-05-009425", 2005: "0001104659-06-012011", 2006: "0001104659-07-013272", 2007: "0001047469-08-001516",
        2008: "0001047469-09-002013"}
F2000 = src("XE1", TENK[2000], "Xcel Energy Inc. FY2000 10-K",
            "rule T: revenue, the operating margin and the continuing net margin of 1997 against 1996 (Item 6: 1996-2000); retail electric "
            "sales of 1999 against 1998 (Item 1's electric operating statistics: 1998-2000)", True)
F2001 = src("XE2", TENK[2001], "Xcel Energy Inc. FY2001 10-K",
            "1997's EPS before the extraordinary item, revenue and diluted shares (the latest filing reporting the year); rule T: the "
            "selected data's changes of 1998 (Item 6: 1997-2001) and retail electric sales of 2000 (Item 1: 1999-2001); the 1997 and "
            "2000 one-off notes", True)
F2002 = src("XE3", TENK[2002], "Xcel Energy Inc. FY2002 10-K",
            "1998's EPS from continuing operations, revenue and diluted shares (the latest filing reporting the year); rule T: the selected "
            "data's changes of 1999 (Item 6: 1998-2002) and retail electric sales of 2001 (Item 1: 2000-2002)")
F2003 = src("XE4", TENK[2003], "Xcel Energy Inc. FY2003 10-K",
            "1999's EPS from continuing operations (NRG Energy in discontinued operations), revenue and diluted shares; rule T: the selected "
            "data's changes of 2000 (Item 6: 1999-2003) and retail electric sales of 2002 (Item 1: 2001-2003); NRG's 2003 divestiture")
F2004 = src("XE5", TENK[2004], "Xcel Energy Inc. FY2004 10-K",
            "2000's EPS from continuing operations, revenue and diluted shares; rule T: the selected data's changes of 2001 (Item 6: "
            "2000-2004) and retail electric sales of 2003 (Item 1: 2002-2004)")
F2005 = src("XE6", TENK[2005], "Xcel Energy Inc. FY2005 10-K",
            "2001's EPS from continuing operations, revenue and diluted shares; rule T: the selected data's changes of 2002 (Item 6: "
            "2001-2005) and retail electric sales of 2004 (Item 1: 2003-2005)")
F2006 = src("XE7", TENK[2006], "Xcel Energy Inc. FY2006 10-K",
            "rule T: retail electric sales of 2005 and 2006 (Item 1: 2004-2006); the FY2006 vintage's words (Items 1, 1A and 5: the 8-K/A "
            "of 2007-12-13 restates only Items 6-8)")
R06A = src("XE8", "0001104659-07-088750", "Xcel Energy Inc. 8-K/A of 2007-12-13 (Items 6-8 of the FY2006 10-K restated, PSRI in "
           "continuing operations)",
           "history vintage FY2006 (2002-2006 restated; equal to the FY2006 10-K's selected data); rule T: the selected data's changes of "
           "2003-2006")
F2007 = src("XE9", TENK[2007], "Xcel Energy Inc. FY2007 10-K", "history vintage FY2007; the 'why'")
F2008 = src("XE10", TENK[2008], "Xcel Energy Inc. FY2008 10-K", "history vintage FY2008; the 'why'")
N402 = src("XE11", "0001104659-07-086940", "Xcel Energy Inc. 8-K of 2007-12-05 (Item 4.02: PSRI returned to continuing operations)",
           "the basis statement that makes the FY2007 range (continuing operations without PSRI) display only")
D = {y: path(a, "10-K__*.rows.txt") for y, a in TENK.items()}
D["R06A"] = path("0001104659-07-088750", "EX-99*.rows.txt")
D["N402"] = path("0001104659-07-086940", "8-K__*.rows.txt")
SIDY = {2000: F2000, 2001: F2001, 2002: F2002, 2003: F2003, 2004: F2004, 2005: F2005, 2006: R06A, 2007: F2007, 2008: F2008}


def selected(y, label):
    """A row of the selected financial data (Item 6, five years, latest first) of the FY-y filing (FY2006: the 8-K/A)."""
    p = D["R06A"] if y == 2006 else D[y]
    lines = text(p)[1]
    k0 = next(k for k, l in enumerate(lines) if re.search(r"^Item 6.{1,3}Selected Financial Data$", l, re.I) and
              any("|" in x for x in lines[k + 1:k + 4]))
    return row(p, label, start=k0, n=5)


SEL = {}
for y in range(2000, 2009):
    SEL[y] = {
        "rev": selected(y, r"Operating revenues ?(\(a\))?"),
        "opex": selected(y, r"Operating expenses ?(\(a\))?"),
        "inc": selected(y, r"(Income before extraordinary item|Income \(loss\) from continuing operations ?(\(a\))?|Income from continuing "
                           r"operations ?(\(a\))?)"),
        "sh": selected(y, r"Average number of common and potentially dilutive shares outstanding \(000.s\) ?(\(.\))?"),
        "dps": selected(y, r"Dividends declared per share ?(\(b\))?"),
    }
    SEL[y]["eps"] = selected(y, {2000: r"Earnings per share before extraordinary item.diluted",
                                 2001: r"Earnings per share before extraordinary item . diluted",
                                 2002: r"Earnings per share from continuing operations",
                                 2003: r"Earnings per share from continuing operations \(a\)",
                                 2004: r"Earnings per share from continuing operations - basic \(a\)",
                                 2005: r"Earnings per share from continuing operations - basic \(a\)"}.get(
                                     y, r"Earnings per share from continuing operations . diluted"))
val = lambda y, k, yr: SEL[y][k][0][y - yr]          # year yr's value in the FY-y filing's selected data (latest first)

# the 8-K/A's selected data equals the FY2006 10-K's (only the 2005 earnings-to-fixed-charges ratio differs): asserted
k0 = next(k for k, l in enumerate(text(D[2006])[1]) if re.search(r"^Item 6 — Selected Financial Data$", l))
for lab, k in ((r"Operating revenues", "rev"), (r"Operating expenses", "opex"), (r"Income from continuing operations", "inc"),
               (r"Earnings per share from continuing operations — diluted", "eps")):
    assert row(D[2006], lab, start=k0, n=5)[0] == SEL[2006][k][0], (lab, "the 8-K/A restates no figure the models read")

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then that
# tabulates both years, as tabulated (seams in, as published: the NCE and Xcel Energy poolings, NRG Energy in continuing operations to
# the FY2002 10-K and discontinued from the FY2003 10-K, the gross-to-net trading reclassifications, the later discontinued operations) ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("rse", 1), ("revenue", 1), ("op_margin", 10), ("nm", 10), ("eps", 1))}
for y in range(1997, 2007):
    f = min(y + 3, 2006)                              # the latest filing by 2008-01-04 whose five years hold y-1 and y
    i = f - y
    rv, ox, ic = (SEL[f][k][0] for k in ("rev", "opex", "inc"))
    rows = [SEL[f][k][1] for k in ("rev", "opex", "inc")]
    RT["revenue"]["raw"][str(y)] = {"source": SIDY[f], "revenue_m": [rv[i + 1], rv[i]], "rows": rows[:1]}
    RT["op_margin"]["raw"][str(y)] = {"source": SIDY[f], "oi_m": [rv[i + 1] - ox[i + 1], rv[i] - ox[i]], "revenue_m": [rv[i + 1], rv[i]],
                                      "rows": rows[:2]}
    RT["nm"]["raw"][str(y)] = {"source": SIDY[f], "ni_m": [ic[i + 1], ic[i]], "revenue_m": [rv[i + 1], rv[i]],
                               "rows": [rows[0], rows[2]]}
# retail electric sales (Item 1's 'Electric Sales (millions of Kwh)' table, three years): 1999 from the FY2000 10-K, each later change
# from the 10-K of the year after (FY2006 for 2005 and 2006)
KWH = {}
for y in range(2000, 2007):
    p = D[y]
    k = next(i for i, l in enumerate(text(p)[1]) if re.match(r"^Electric (Operating Statistics|Sales \(millions of Kwh\))", l, re.I) or
             re.match(r"^Electric Sales \(Millions of Kwh\)", l))
    KWH[y] = row(p, r"Total (Retail|retail)", start=k, n=3)
for y in range(1999, 2007):
    f = min(y + 1, 2006)
    v, r_, _ = KWH[f]
    i = f - y
    RT["rse"]["raw"][str(y)] = {"source": SIDY[f] if f != 2006 else F2006, "kwh_m": [v[i + 1], v[i]], "rows": [r_]}
for y, r_ in RT["revenue"]["raw"].items():
    RT["revenue"]["values"][y] = pct(*r_["revenue_m"])
for y, r_ in RT["rse"]["raw"].items():
    RT["rse"]["values"][y] = pct(*r_["kwh_m"])
for y, r_ in RT["op_margin"]["raw"].items():
    RT["op_margin"]["values"][y] = bp(r_["oi_m"][0], r_["revenue_m"][0], r_["oi_m"][1], r_["revenue_m"][1])
for y, r_ in RT["nm"]["raw"].items():
    RT["nm"]["values"][y] = bp(r_["ni_m"][0], r_["revenue_m"][0], r_["ni_m"][1], r_["revenue_m"][1])


def rule_t(rt):
    out = {}
    for k, r_ in rt.items():
        v = sorted(r_["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        u = r_["unit"]
        rd = lambda x: int(math.floor(x / u + 0.5) * u)
        r_["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rd(worst + (worst - med)), rd(worst), rd(med), rd(best))))
        out[k] = r_["thresholds"]
    return out


# ── the EPS history: diluted EPS from continuing operations, each year from the latest filing that reports it (1997 before the
# extraordinary item, as no business was then discontinued; 2000 and 2001 basic, the only continuing figure the FY2004 and FY2005 10-Ks
# print). The company's ongoing EPS leaves out PSR Investments' COLI earnings, which recurred to 2007, so GAAP stands where they are in
# it (2006, 2007); for 2008 its only reconciling item is the COLI settlement true-up, a one-off, so FY2008 is the ongoing $1.45 ──
GAAP_EPS = {1997: (val(2001, "eps", 1997), F2001, SEL[2001]["eps"][1]), 1998: (val(2002, "eps", 1998), F2002, SEL[2002]["eps"][1]),
            1999: (val(2003, "eps", 1999), F2003, SEL[2003]["eps"][1]), 2000: (val(2004, "eps", 2000), F2004, SEL[2004]["eps"][1]),
            2001: (val(2005, "eps", 2001), F2005, SEL[2005]["eps"][1])}
for yr in range(2002, 2007):
    GAAP_EPS[yr] = (val(2006, "eps", yr), R06A, SEL[2006]["eps"][1])
assert [GAAP_EPS[y][0] for y in range(1997, 2007)] == [1.61, 1.91, 1.35, 0.99, 1.73, 1.43, 1.26, 1.26, 1.20, 1.35]

# the one-off tests on the years kept at GAAP (none near the AAPL FY2002 test or its mirror)
q97 = quote(D[2001], "Earnings in 1997 were reduced by 16 cents per share for special charges related to the New Century Energies merger "
            "and to write-off costs for the terminated merger to form Primergy.")
q00 = quote(D[2001], "Earnings in 2000 were reduced by 52 cents per share for special charges related to the Xcel Energy merger, as "
            "discussed in Note 2 to the Financial Statements under Item 8.")
q0104 = quote(D[2004], "Special charges in 2004 were $17.6 million relating to the settlement of shareholder litigation.")
REL4Q07 = path("0001104659-08-005582", "EX-99*.rows.txt")
q07 = quote(REL4Q07, "Interest, penalties and tax related to the IRS COLI settlement | (0.13) | —")
ONE_OFF_TESTS = {
    "1997": f"'{q97}' (the FY2001 10-K) against $1.61 before the extraordinary item: under half, kept at GAAP",
    "2000": (f"'{q00}' (the FY2001 10-K) against $0.99 from continuing operations (the FY2004 10-K): the year without them about $1.51, "
             "reported EPS above half of it, kept at GAAP; no filing prints 2000 on the continuing basis without them"),
    "2004": f"'{q0104}' (the FY2004 10-K; 2001-2003's special charges, $62.2M, $19.3M and $19.0M before tax, smaller still): kept at GAAP",
    "2007": (f"the Q4 2007 release's COLI settlement line '{q07}' against GAAP $1.35 from continuing operations: under half; no filing "
             "prints 2007 without only it (the ongoing $1.43 also leaves out PSRI's recurring earnings), kept at GAAP"),
}
QONG = quote(REL4Q07, "During 2007, Xcel Energy entered into a settlement agreement with the IRS related to a dispute associated with its "
             "Corporate Owned Life Insurance program (COLI). Excluding this settlement, along with the earnings associated with this "
             "insurance program, Xcel Energy’s ongoing 2007 earnings were $612 million, or $1.43 per share, compared with 2006 ongoing "
             "earnings of $548 million or $1.30 per share.")
QPSRI = quote(REL4Q07, "PSR Investments, Inc. (PSRI) earnings | 0.05 | 0.05")

# EPS rule T on the FY2006 history (1998-2006)
H06 = {y: GAAP_EPS[y][0] for y in range(1997, 2007)}
for y in range(1998, 2007):
    RT["eps"]["raw"][str(y)] = {"source": GAAP_EPS[y][1], "eps": [H06[y - 1], H06[y]], "rows": [GAAP_EPS[y - 1][2], GAAP_EPS[y][2]]}
    RT["eps"]["values"][str(y)] = pct(H06[y - 1], H06[y])

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_HOLD = {y: quote(D[y], f"Xcel Energy is a public utility holding company. In {y}, Xcel Energy continuing operations included the "
                           "activity of four utility subsidiaries that serve electric and natural gas customers in 8 states.")
            for y in (2006, 2007, 2008)}
WHY_SEASON = {y: quote(D[y], "Our operating results may fluctuate on a seasonal and quarterly basis and can be adversely affected by milder "
                             "weather.") for y in (2006, 2007, 2008)}
LISTING = {y: quote(D[y], ("Xcel Energy’s" if y == 2006 else "Xcel Energy's") + " common stock is listed on the New York Stock Exchange "
                                                                                    "(NYSE). The trading symbol is XEL.")
           for y in (2006, 2007, 2008)}
for y in (2006, 2007, 2008):
    assert "cyclical" not in text(D[y])[0].lower(), (y, "a 10-K that says cyclical: decide the kind first")
BUSINESS = ("an electric and natural gas utility holding company: NSP-Minnesota, NSP-Wisconsin, Public Service Company of Colorado and "
            "Southwestern Public Service, serving customers in eight states")


def statement(f):
    """The consolidated statement of income's three years (latest first) and the statement of cash flows: revenue lines, operating
    income, pre-tax income from continuing operations, income taxes, operating cash flow, utility capital expenditures and dividends."""
    p = D["R06A"] if f == 2006 else D[f]
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues") and len(cells_of(l)) == 4)
    ks = max(k for k in range(ks) if re.match(r"^Operating revenues$", lines[k]))
    out, rows = {}, []
    for key, lab in (("el", r"Electric( utility)?"), ("gas", r"Natural gas( utility)?"), ("oth", r"(Nonregulated and other|Other)"),
                     ("rev", r"Total operating revenues"), ("oi", r"Operating income"),
                     ("pti", r"Income from continuing operations before income taxes"), ("tax", r"Income taxes"),
                     ("dil", r"Diluted")):
        v, r_, _ = row(p, lab, start=ks, n=3)
        out[key] = v
        rows.append(r_)
    kc = next(k for k in range(ks, len(lines)) if re.match(r"^Operating activities$", lines[k]))
    for key, lab in (("ocf", r"Net cash provided by operating activities"), ("capex", r"Utility capital/construction expenditures"),
                     ("divp", r"Dividends paid")):
        v, r_, _ = row(p, lab, start=kc, n=3)
        out[key] = v
        rows.append(r_)
    assert abs(out["el"][0] + out["gas"][0] + out["oth"][0] - out["rev"][0]) < 1, (f, "the revenue lines sum")
    return out, rows


ST = {f: statement(f) for f in (2006, 2007, 2008)}


def vintage(f, eps_n, eps_s, gaap, carried, norm_tail=""):
    """One history vintage: the five-year selected data (each year from the latest filing that reports it), the statements, and the
    10-K's own words."""
    s, srows = ST[f]
    rev, sh, eps, dps = (SEL[f][k][0] for k in ("rev", "sh", "eps", "dps"))
    assert round(s["rev"][0] / 1000) == rev[0], (f, "the statement's revenue equals the selected data's")
    revs, shs, rsrc, ssrc = (dict(carried[x]) for x in ("revenue", "shares", "revenue_sources", "shares_sources"))
    for i, y in enumerate(range(f, f - 5, -1)):
        revs[str(y)] = rev[i] / 1000
        shs[str(y)] = round(sh[i] / 1000, 3)
        rsrc[str(y)] = ssrc[str(y)] = SIDY[f]
    keep = [str(y) for y in range(f - 9, f + 1)]
    v = {"published": SOURCES[SIDY[f]]["published"],
         "sources": [SIDY[f]] + ([F2006] if f == 2006 else []) +
                    sorted({s_ for y in keep for s_ in (eps_s[y], rsrc[y], ssrc[y]) if s_ not in (SIDY[f], F2006)},
                           key=lambda x: int(x[2:])),
         "company": "Xcel Energy Inc.", "exchange": "NYSE", "symbol": "XEL", "business_line": BUSINESS,
         "fy_label": f"FY{f % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": {y: eps_n[y] for y in keep}, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": {y: eps_s[y] for y in keep},
         "eps_first_excluded": {},
         "one_off_tests": {y: t for y, t in ONE_OFF_TESTS.items() if y in keep},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rsrc[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: ssrc[y] for y in keep},
         "shares_note": ("average common and potentially dilutive shares, millions (the selected data; each year from the latest filing "
                         "that reports it; 2002's restated to include the securities the year's loss made antidilutive)"),
         "normalization": ("diluted EPS from continuing operations, each year from the latest filing that reports it (NRG Energy and the "
                           "other businesses discontinued in 2003-2006 are out of continuing operations from the FY2003 10-K on, so "
                           "1999-2006 hold none of NRG's 2002 losses; 1997 and 1998 keep NRG as the latest filings reporting them print "
                           "them, a seam; 1997 before its extraordinary item; 2000 and 2001 basic, the only continuing figure the FY2004 "
                           "and FY2005 selected data print; PSR Investments in continuing operations" +
                           (", as the 8-K/A restates it" if f == 2006 else "") + ")" + norm_tail +
                           "; no year's listed one-offs come near the one-off tests"),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_op_margin_note": (f"FY{f % 100:02d} operating income ${s['oi'][0]:,.0f}K / operating revenues "
                                    f"${s['rev'][0]:,.0f}K (the statement of income)"),
         "check_pretax_margin": mg(s["pti"][0], s["rev"][0]),
         "check_pretax_note": (f"FY{f % 100:02d} income from continuing operations before income taxes ${s['pti'][0]:,.0f}K / "
                               f"operating revenues ${s['rev'][0]:,.0f}K"),
         "tax_rate": round(s["tax"][0] / s["pti"][0], 4),
         "tax_note": f"FY{f % 100:02d} income taxes ${s['tax'][0]:,.0f}K / pre-tax income ${s['pti'][0]:,.0f}K",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{f % 100:02d}", "fcf_b": round((s["ocf"][0] + s["capex"][0]) / 1e6, 2),
         "fcf_note": (f"net cash provided by operating activities ${s['ocf'][0]:,.0f}K less utility capital/construction "
                      f"expenditures ${-s['capex'][0]:,.0f}K"),
         "cash_return_text": f"dividends paid ${-s['divp'][0]:,.0f}K in {f} (${dps[0]:.2f} a share declared)",
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share declared in {f} (the selected data)",
         "groups": [["Electric utility", round(s["el"][0] / 1e6, 4), round((s["el"][0] / s["el"][1] - 1) * 100, 1)],
                    ["Natural gas utility", round(s["gas"][0] / 1e6, 4), round((s["gas"][0] / s["gas"][1] - 1) * 100, 1)],
                    ["Nonregulated and other", round(s["oth"][0] / 1e6, 4), round((s["oth"][0] / s["oth"][1] - 1) * 100, 1)]],
         "groups_basis": f"FY{f % 100:02d} operating revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": "An electric and natural gas utility holding company (rate-regulated utilities in eight states)",
         "why": (f"'{WHY_HOLD[f]}' '{WHY_SEASON[f]}' (the FY{f} 10-K's own words; no FY2006-FY2008 10-K uses the word cyclical, so "
                 "DURABLE)"),
         "rows": [SEL[f][k][1] for k in ("rev", "sh", "eps", "dps")] + srows}
    for k in ("revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources", "eps_gaap"):
        v[k] = dict(sorted(v[k].items()))
    return v, {"revenue": revs, "shares": shs, "revenue_sources": rsrc, "shares_sources": ssrc}


V = []
carry0 = {"revenue": {}, "shares": {}, "revenue_sources": {}, "shares_sources": {}}
for yr, f in ((1997, 2001), (1998, 2002), (1999, 2003), (2000, 2004), (2001, 2005)):
    carry0["revenue"][str(yr)] = val(f, "rev", yr) / 1000
    carry0["shares"][str(yr)] = round(val(f, "sh", yr) / 1000, 3)
    carry0["revenue_sources"][str(yr)] = carry0["shares_sources"][str(yr)] = SIDY[f]
EN = {str(y): H06[y] for y in range(1997, 2007)}
ES = {str(y): GAAP_EPS[y][1] for y in range(1997, 2007)}
v06, carry = vintage(2006, EN, ES, dict(EN), carry0)
V.append(v06)
EN07 = {**EN, **{str(y): val(2007, "eps", y) for y in range(2003, 2008)}}
ES07 = {**ES, **{str(y): F2007 for y in range(2003, 2008)}}
assert EN07 == {**EN, "2007": 1.35}, "the FY2007 10-K restates no earlier year"
v07, carry = vintage(2007, EN07, ES07, dict(EN07), carry,
                     "; 2007 GAAP, as the company's ongoing $1.43 also leaves out PSR Investments' recurring COLI earnings")
V.append(v07)
REL4Q08 = path("0001104659-09-004826", "EX-99*.rows.txt")
q08 = quote(REL4Q08, "During 2007, Xcel Energy resolved a dispute with the IRS regarding its COLI program. Excluding the impact of the COLI "
            "program, Xcel Energy’s ongoing 2008 earnings were $641 million, or $1.45 per share, compared with 2007 ongoing earnings of "
            "$612 million or $1.43 per share.")
q08i = quote(REL4Q08, "PSRI/COLI IRS settlement (Note 7) | 0.01 | 0.01 | 0.01 | (0.08)")
G08 = {**EN07, **{str(y): val(2008, "eps", y) for y in range(2004, 2009)}}
assert G08 == {**EN07, "2008": 1.46}, "the FY2008 10-K restates no earlier year"
EN08 = {**G08, "2008": 1.45}
ES08 = {**ES07, **{str(y): F2008 for y in range(2004, 2008)}, "2008": src("XE12", "0001104659-09-004826",
                                                                           "Xcel Energy 2008 year end earnings release (8-K exhibit 99.01)",
                                                                           "the Q4 2008 print; FY2008's ongoing EPS ($1.45)")}
v08, carry = vintage(2008, EN08, ES08, G08, carry,
                     "; 2007 GAAP, as the company's ongoing $1.43 also leaves out PSR Investments' recurring COLI earnings; 2008 the "
                     "company's ongoing $1.45 (GAAP $1.46), as the Q4 2008 release's only reconciling item is the COLI settlement "
                     f"true-up of a terminated program, a one-off (the ACN rule): '{q08}'")
V.append(v08)

# ── the earnings releases (the prints): the release's income statement and its sales growth table ──
SOURCES_REL = [("XE13", "0001104659-07-055834", "Q2 2007", 2007, 2, "Jul 25", "Q3 print (late October)"),
               ("XE14", "0001104659-07-076835", "Q3 2007", 2007, 3, "Oct 25", "Q4 print (late January)"),
               ("XE15", "0001104659-08-005582", "Q4 2007", 2007, 4, "Jan 30", "Q1 print (late April or early May)"),
               ("XE16", "0001104659-08-028648", "Q1 2008", 2008, 1, "May 1", "Q2 print (late July)"),
               ("XE17", "0001104659-08-048754", "Q2 2008", 2008, 2, "Jul 31", "Q3 print (late October)"),
               ("XE18", "0001104659-08-065335", "Q3 2008", 2008, 3, "Oct 23", "Q4 print (late January)"),
               ("XE12", "0001104659-09-004826", "Q4 2008", 2008, 4, "Jan 29", "Q1 print (late April)"),
               ("XE19", "0001104659-09-027254", "Q1 2009", 2009, 1, "Apr 30", "Q2 print (late July)"),
               ("XE20", "0001104659-09-045734", "Q2 2009", 2009, 2, "Jul 30", "Q3 print (late October)"),
               ("XE21", "0001104659-09-061009", "Q3 2009", 2009, 3, "Oct 29", "Q4 print (late January)")]
for sid, acc, qtr, fy, qn, rel, nxt in SOURCES_REL:
    if sid not in SOURCES:
        src(sid, acc, f"Xcel Energy {qtr} earnings release (8-K exhibit 99.01)", f"the {qtr} print")
# the 10-Q/As of 2007-12-13 restate Q2 and Q3 2007 with PSRI in continuing operations (the releases had it discontinued)
QA = {"Q2 2007": src("XE22", "0001104659-07-088752", "Xcel Energy Inc. Q2 2007 10-Q/A (restated: PSRI in continuing operations)",
                     "the Q2 2007 print as restated, from its date"),
      "Q3 2007": src("XE23", "0001104659-07-088753", "Xcel Energy Inc. Q3 2007 10-Q/A (restated: PSRI in continuing operations)",
                     "the Q3 2007 print as restated, from its date")}
QA_ACC = {"Q2 2007": "0001104659-07-088752", "Q3 2007": "0001104659-07-088753"}


def income(p, eps_after):
    """The quarter's columns (current, year-ago) of an income statement: revenues, operating income, pre-tax and continuing income,
    diluted EPS (from continuing operations where printed), diluted shares; with the rows."""
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues"))
    rv, rrv, _ = row(p, r"Total operating revenues", start=ks)
    oi, roi, _ = row(p, r"Operating income", start=ks)
    pt, rpt, kp = row(p, r"Income from continuing operations before income taxes( and equity earnings)?", start=ks)
    ic, ric, _ = row(p, r"Income from continuing operations", start=kp + 1)
    sh, rsh, _ = row(p, r"Diluted", start=ks, after=r"^Weighted average common shares outstanding")
    eg, reg, _ = row(p, eps_after[1], start=ks, after=eps_after[0])
    return {"rev": rv, "oi": oi, "pti": pt, "ic": ic, "sh": sh, "eps": eg}, \
        {"revenue": rrv, "op_income": roi, "pretax": rpt, "continuing": ric, "shares": rsh, "eps": reg}


def derive(f):
    return {"sales_b": round(f["rev"][0] / 1e6, 4), "sales_pct": g1(f["rev"][1], f["rev"][0]),
            "opm": mg(f["oi"][0], f["rev"][0]), "opm_bp": round((mg(f["oi"][0], f["rev"][0]) - mg(f["oi"][1], f["rev"][1])) * 100, 1),
            "nm": mg(f["ic"][0], f["rev"][0]), "nm_bp": round((mg(f["ic"][0], f["rev"][0]) - mg(f["ic"][1], f["rev"][1])) * 100, 1),
            "eps_q": f["eps"][0], "eps_q_prior": f["eps"][1], "eps_pct": g1(f["eps"][1], f["eps"][0]),
            "diluted_shares_m": round(f["sh"][0] / 1000, 3)}


def rawof(f, dps):
    return {"rev_k": f["rev"][0], "rev_prior_k": f["rev"][1], "oi_k": f["oi"][0], "oi_prior_k": f["oi"][1], "pti_k": f["pti"][0],
            "pti_prior_k": f["pti"][1], "ic_k": f["ic"][0], "ic_prior_k": f["ic"][1], "eps_q": f["eps"][0], "eps_q_prior": f["eps"][1],
            "dil_sh_k": f["sh"][0], "dps_q": dps}


usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
PRINTS, DIV = [], []
EPS09 = (r"^Earnings per average common share", r"Diluted")
EPS07 = (r"^Earnings per share [—–] diluted", r"Income from continuing operations")
for sid, acc, qtr, fy, qn, rel, nxt in SOURCES_REL:
    p = path(acc, "EX-99*.rows.txt")
    f, rows = income(p, EPS09 if fy == 2009 else EPS07)
    dv, rdv, _ = row(p, r"Cash dividends declared per common share", start=rows and 0)
    rs, rrs, _ = row(p, r"Total retail electric sales")
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
          "release_time": SOURCES[sid]["filed"], "raw": rawof(f, dv[0]), "rows": {**rows, "dividend": rdv, "retail_sales": rrs},
          **derive(f), "rse_pct": rs[0],
          "sales_note": (f"operating revenues ${f['rev'][0] / 1000:,.1f}M vs ${f['rev'][1] / 1000:,.1f}M, operating income "
                         f"${f['oi'][0] / 1000:,.1f}M vs ${f['oi'][1] / 1000:,.1f}M, income from continuing operations "
                         f"${f['ic'][0] / 1000:,.1f}M vs ${f['ic'][1] / 1000:,.1f}M (the release's income statement)"),
          "rse_note": f"total retail electric sales {rs[0]:+.1f}% (actual, the release's sales growth table)",
          "eps_note": (f"{usd(f['eps'][0])} vs {usd(f['eps'][1])} " +
                       ("diluted, on net income (the 2009 releases print no continuing figure; discontinued operations are under half a "
                        "cent, and the figure equals the release's ongoing EPS)" if fy == 2009 else
                        "from continuing operations, diluted (as the release reports it)")),
          "next_print": nxt, "source_title": SOURCES[sid]["title"]}
    if qtr in QA:        # restated by the 10-Q/A from its date (the GOOG, JPM and SCHW `restated` encoding)
        pa = path(QA_ACC[qtr], "10-Q_A__*.rows.txt")
        fa, rowsa = income(pa, (r"^Earnings per share . diluted:?", r"Income from continuing operations"))
        assert fa["rev"][:2] == f["rev"][:2], (qtr, "the restatement leaves revenues as they were")
        pr["restated"] = {"published": SOURCES[QA[qtr]]["published"], "source": QA[qtr], "raw": rawof(fa, dv[0]), "rows": rowsa,
                          **derive(fa),
                          "sales_note": (f"operating revenues ${fa['rev'][0] / 1000:,.1f}M vs ${fa['rev'][1] / 1000:,.1f}M, operating "
                                         f"income ${fa['oi'][0] / 1000:,.1f}M vs ${fa['oi'][1] / 1000:,.1f}M, income from continuing "
                                         f"operations ${fa['ic'][0] / 1000:,.1f}M vs ${fa['ic'][1] / 1000:,.1f}M (the {qtr} 10-Q/A, "
                                         "PSRI in continuing operations)"),
                          "eps_note": (f"{usd(fa['eps'][0])} vs {usd(fa['eps'][1])} from continuing operations, diluted, as the "
                                       f"{qtr} 10-Q/A restates it (the release had {usd(f['eps'][0])} vs {usd(f['eps'][1])} with PSRI "
                                       "discontinued)")}
    if qn == 4:      # the release's full year, until the 10-K (accepted weeks later)
        y4 = {k: v[2] for k, v in f.items()}
        y3 = {k: v[3] for k, v in f.items()}
        if fy == 2007:
            en, note = f["eps"][2], (f"FY07 ${f['eps'][2]:.2f} from continuing operations, diluted (GAAP: the ongoing $1.43 also leaves "
                                     f"out PSRI's recurring COLI earnings, '{QPSRI}')")
        else:
            en, note = 1.45, f"FY08 the ongoing $1.45 (GAAP ${f['eps'][2]:.2f}: '{q08i}', a one-off)"
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en, "eps_gaap": f["eps"][2],
                           "revenue_usd_b": f["rev"][2] / 1e6, "diluted_shares_m": round(f["sh"][2] / 1000, 3),
                           "sales_growth": round((f["rev"][2] / f["rev"][3] - 1) * 100, 1),
                           "normalization_note": (f"{note}, operating revenues ${f['rev'][2] / 1000:,.1f}M and "
                                                  f"{f['sh'][2] / 1000:.3f} million diluted shares from the {qtr} release until the 10-K")}
    PRINTS.append(pr)
    DIV.append({"published": SOURCES[sid]["published"], "quarterly": dv[0], "source": sid,
                "note": f"${dv[0]:.4g} a quarter, ${dv[0] * 4:.2f} a year: the {qtr} release's cash dividends declared per common share"})
assert PRINTS[2]["fy_actual"]["eps_normalized"] == 1.35 and PRINTS[6]["fy_actual"]["eps_gaap"] == 1.46

# ── EPS guides: the company's EPS ranges (2007 and 2008 'continuing operations' as then defined, 2009 'earnings guidance', on the
# ongoing basis the year-end releases compare them with) ──
G = []
REL = {r[2]: path(r[1], "EX-99*.rows.txt") for r in SOURCES_REL}
GUIDE = [("XE14", REL["Q3 2007"], "Q3 2007 release", 2007, [1.38, 1.42],
          "As a result, we are increasing our 2007 annual guidance for earnings from continuing operations from $1.30 to $1.40 per share "
          "to $1.38 to $1.42 per share."),
         ("XE14", REL["Q3 2007"], "Q3 2007 release", 2008, [1.45, 1.55],
          "“In addition, we are initiating earnings guidance for 2008 with the range of $1.45 to $1.55 per share,” said Kelly."),
         ("XE15", REL["Q4 2007"], "Q4 2007 release", 2008, [1.45, 1.55],
          "Company reaffirms 2008 earnings from continuing operations guidance of $1.45 to $1.55 diluted earnings per share."),
         ("XE18", REL["Q3 2008"], "Q3 2008 release", 2008, [1.45, 1.50],
          "Xcel Energy narrows its 2008 earnings from continuing operations guidance to $1.45 to $1.50 per share."),
         ("XE24", path("0001104659-08-069276", "8-K__*.rows.txt"), "8-K of 2008-11-07 (Item 2.02)", 2009, [1.45, 1.55],
          "Management plans to announce 2009 earnings guidance of $1.45 to $1.55 per diluted share."),
         ("XE12", REL["Q4 2008"], "Q4 2008 release", 2009, [1.45, 1.55],
          "Xcel Energy reaffirms its 2009 earnings guidance of $1.45 to $1.55 per diluted share."),
         ("XE25", path("0001104659-09-068062", "8-K__*.rows.txt"), "8-K of 2009-12-02 (Item 7.01)", 2010, [1.55, 1.65],
          "Xcel Energy will initiate 2010 guidance of $1.55 to $1.65 per share and update its capital expenditure forecast.")]
src("XE24", "0001104659-08-069276", "Xcel Energy Inc. 8-K of 2008-11-07 (Item 2.02: EEI conference)", "FY2009 EPS guidance $1.45-1.55")
src("XE25", "0001104659-09-068062", "Xcel Energy Inc. 8-K of 2009-12-02 (Item 7.01: analyst day)",
    "FY2010 EPS guidance $1.55-1.65 (never current in the 2008-2009 range)")
QB07 = quote(path("0001104659-07-076835", "EX-99*.rows.txt"), "Xcel Energy Continuing Operations | 1.38 - $1.42")
QB07d = quote(path("0001104659-07-055834", "EX-99*.rows.txt"), "Discontinued operations – PSRI earnings | $0.03 - $0.05")
Q402 = quote(D["N402"], "Xcel Energy decided on December 4, 2007 to reclassify PSRI operations, including the impact of the IRS settlement, "
             "as part of continuing operations for financial reporting purposes.")
for gsid, gp, doc, gfy, rng, q_ in GUIDE:
    g = {"fy": gfy, "published": SOURCES[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng, "quote": quote(gp, q_)}
    if gfy == 2007:
        g["display_only_from"] = {
            "published": SOURCES[N402]["published"], "source": N402,
            "why": (f"the range is continuing operations as then reported, without PSR Investments ('{QB07}'; the Q2 2007 release's table "
                    f"put PSRI's earnings in discontinued operations: '{QB07d}'), and the 8-K of 2007-12-05 returns PSRI, whose COLI "
                    f"earnings recurred, to continuing operations: '{Q402}' So the range leaves out a business's own recurring results "
                    "(the ETR and D readings) and gives no field from that date")}
    G.append(g)
G.sort(key=lambda g: (g["published"], g["fy"]))

facts = {
    "_doc": ("Point-in-time fact sheet for XEL retrospectives (retro/build_xel.py): Xcel Energy Inc. (NYSE: XEL). Generated by "
             "retro/generators/xel/gen_xel.py (2008-2009) from the company's filings; do not edit by hand. Every value carries its source "
             "and the source's publication date (EDGAR's acceptance time, ET)."),
    "ticker": "XEL",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "eps_guides": G,
    "eps_guide_basis": ("diluted EPS as the company guides it: 2007 and 2008 'earnings from continuing operations' as then reported, 2009 "
                        "'earnings guidance'; the year-end releases measure 2007-2009 against the ranges on the ongoing basis, which "
                        "for 2008 and 2009 leaves out only the COLI settlement true-ups and legal costs (one-offs)"),
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "XEL", "exchange": "NYSE", "published": SOURCES[F2006]["published"], "effective": SOURCES[F2006]["published"],
                  "source": F2006, "note": LISTING[2006] + " (the FY2006 10-K's Item 5)"}],
    "rule_t": {},
    "price_basis": ("Yahoo XEL; no split or distribution after 1998 (the 1998-06-02 two-for-one split falls inside the first dates' "
                    "P/E window, and every per-share fact read was published after it, so the close and the EPS are on one basis)"),
    "splits": [],
    "distributions": [],
}
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "XEL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_xel.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
