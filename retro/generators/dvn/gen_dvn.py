#!/usr/bin/env python3
"""Generate retro/facts/DVN.json (2008-2009) from Devon Energy Corporation's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the plain-text annual reports of FY2000-FY2002: from a typed
snippet asserted in the filing, whitespace, '$' and dot leaders flattened); every rate, margin, change and rule-T value is computed,
never typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 1090012 <dir>
    python3 retro/tools/edgar.py fetch 1090012 <dir> --from 1999-08-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 1090012 <dir> --from 2007-01-01 --to 2010-01-05 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/dvn/gen_dvn.py --filings <dir> [--out retro/facts/DVN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dvn.json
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "DVN.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1090012
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("DVN")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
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
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–-]$")


def row(p, label, n, after=None, nth=0):
    """The n figures of the row whose first cell matches `label` (a regular expression), the nth such row after the line matching
    `after`: cells that are not figures (percent changes, footnotes) are dropped, a dash is zero. Returns the figures and keeps the row."""
    lines = text(p)[2]
    i0 = 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    cells = [c.strip() for c in x.split("|")[1:]]
    v = [num(c) for c in cells if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


LAST_ROW = []


def S(p, snippet):
    """The snippet is in the plain-text filing p (flattened); returns its figures in order (labels, footnotes, percent changes out)."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    LAST_ROW.append(f)
    return [num(t) for t in f.split() if re.fullmatch(r"\(?[\d,]*\.?\d+\)?", t)]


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
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"

# ── sources: the decade's annual reports (rule T and the history), the vintages ──────────────────────────────────────────────
NAME = "Devon Energy Corporation"
F00 = src("DV1", "0000950134-01-002183", f"{NAME} FY2000 10-K405", "rule T: 1997 against 1996 (Item 6), 1999 against 1998 (lease operating expense per Boe)")
F01 = src("DV2", "0000950134-02-002253", f"{NAME} FY2001 10-K405", "rule T: 1998 against 1997 (Item 6), 2000 against 1999 (lease operating expense per Boe)")
F02 = src("DV3", "0000950134-03-003538", f"{NAME} FY2002 10-K", "rule T: 1999 against 1998 (Item 6), 2001 against 2000 (lease operating expense per Boe); "
          "the 2002 write-downs")
F03 = src("DV4", "0000950134-04-003010", f"{NAME} FY2003 10-K", "rule T: 2000 against 1999 (Item 6), 2002 against 2001 (lease operating expense per Boe)")
F04 = src("DV5", "0000950134-05-004427", f"{NAME} FY2004 10-K", "rule T: 2001 against 2000 (Item 6), 2003 against 2002 (lease operating expense per Boe); "
          "the listing, the 2004 stock split")
F05 = src("DV6", "0000950134-06-004215", f"{NAME} FY2005 10-K", "rule T: 2002 against 2001 (Item 6), 2004 against 2003 (lease operating expense per Boe); "
          "the 2001 exclusion")
F06 = src("DV7", "0000950134-07-004377", f"{NAME} FY2006 10-K", "history vintage FY2006 (2003-2006); rule T: 2003-2006 (Item 6), 2005-2006 (lease "
          "operating expense per Boe); the 2002 exclusion; the dividend; the 'why'")
F07 = src("DV8", "0000950134-08-003698", f"{NAME} FY2007 10-K", "history vintage FY2007 (2003-2007); the dividend; the 'why'")
F08 = src("DV9", "0000950134-09-003904", f"{NAME} FY2008 10-K", "history vintage FY2008 (2004-2008); the dividend; the 'why'")
D = {F00: path("0000950134-01-002183", "10-K405__d84811e10-k405.txt"), F01: path("0000950134-02-002253", "10-K405__d95009e10-k405.txt"),
     F02: path("0000950134-03-003538", "10-K__d03660e10vk.txt"), F03: path("0000950134-04-003010", "10-K__*.rows.txt"),
     F04: path("0000950134-05-004427", "10-K__*.rows.txt"), F05: path("0000950134-06-004215", "10-K__*.rows.txt"),
     F06: path("0000950134-07-004377", "10-K__*.rows.txt"), F07: path("0000950134-08-003698", "10-K__*.rows.txt"),
     F08: path("0000950134-09-003904", "10-K__*.rows.txt")}

# ── Item 6, five years each: total revenues, income from continuing operations before income taxes (and minority interest), diluted EPS
# from continuing operations, diluted shares, production (MMBoe); lease operating expenses where a per-Boe figure has to be computed ──
T = {}                                        # {source: {"rev"|"pt"|"eps"|"sh"|"boe"|"loe": {year: value}}}, $ millions, millions of shares, MMBoe
years = lambda last: [str(last - k) for k in range(5)]
k3 = lambda v: [round(x / 1e3, 6) for x in v]             # the FY2000 10-K405 prints thousands
y5 = years(2000)
T[F00] = {"rev": dict(zip(y5, k3(S(D[F00], "Total revenues 2,784,103 1,277,468 706,226 1,014,523 870,257")))),
          "pt": dict(zip(y5, k3(S(D[F00], "Earnings (loss) before income taxes, minority interest and extraordinary item 1,141,980 (199,378) (361,992) "
                                          "(340,233) 247,589")))),
          "boe": dict(zip(y5, k3(S(D[F00], "MBoe(6) 120,985 87,568 61,691 66,447 55,783")))),
          "loe": dict(zip(y5, k3(S(D[F00], "Lease operating expenses 440,780 298,807 226,561 263,907 259,009"))))}
y5 = years(2001)
T[F01] = {"rev": dict(zip(y5, S(D[F01], "Total revenues 3,075 2,784 1,278 706 1,014"))),
          "pt": dict(zip(y5, S(D[F01], "extraordinary item and cumulative effect of change in accounting principle 84 1,142 (199) (362) (340)"))),
          "boe": dict(zip(y5, S(D[F01], "MMBoe(6) 135 121 88 62 66"))),
          "loe": dict(zip(y5, S(D[F01], "Lease operating expenses 531 441 299 229 266")))}
y5 = years(2002)
T[F02] = {"rev": dict(zip(y5, S(D[F02], "Total revenues.................................... 4,316 2,864 2,587 1,140 604"))),
          "pt": dict(zip(y5, S(D[F02], "income taxes and cumulative effect of change in accounting principle.............................. (134) 28 1,038 "
                                       "(268) (304)"))),
          "boe": dict(zip(y5, S(D[F02], "MMBoe(4).................................. 188 126 113 79 55")))}
PTL = r"(Earnings \(loss\)|Earnings|\(Loss\) earnings) from continuing operations before income tax(es| expense)( and cumulative effect of change in accounting principle)?"
EPSL = r"(Earnings \(loss\)|Earnings|\(Loss\) earnings) from continuing operations"
DIL = r"^Diluted net (\(loss\) )?earnings( \(loss\))? per share:"
for sid, last, shl in ((F03, 2003, None), (F04, 2004, None), (F05, 2005, None), (F06, 2006, r"Weighted average common shares outstanding — Diluted"),
                       (F07, 2007, r"Weighted average common shares outstanding — Diluted"), (F08, 2008, r"Weighted average common shares outstanding — diluted")):
    p, y5 = D[sid], years(last)
    T[sid] = {"rev": dict(zip(y5, row(p, "Total revenues", 5))), "pt": dict(zip(y5, row(p, PTL, 5))),
              "eps": dict(zip(y5, row(p, EPSL, 5, after=DIL))), "boe": dict(zip(y5, row(p, r"(Total \()?MMBoe\)?\(\d\)", 5, after=DIL)))}
    if shl:
        T[sid]["sh"] = dict(zip(y5, row(p, shl, 5)))

# ── lease operating expense per Boe as each 10-K's results tables print it (three years) ──
def per_boe(p):
    """the first 'Lease operating expenses' row whose three figures are dollars and cents (the others are millions)"""
    ln = next(x for x in text(p)[2] if re.match(r"Lease operating expenses \| \d+\.\d\d \|", re.sub(r"\s+", " ", x)))
    k = [x for x in text(p)[2] if x.split("|")[0].strip() == "Lease operating expenses"].index(ln)
    return row(p, "Lease operating expenses", 3, nth=k)


L3 = {F00: dict(zip(("2000", "1999", "1998"), S(D[F00], "Lease operating expenses .............................. $ 3.65 +7% 3.41 -7% 3.67"))),
      F01: dict(zip(("2001", "2000", "1999"), S(D[F01], "Lease operating expenses ................ $ 3.93 +8% 3.65 +7% 3.41"))),
      F02: dict(zip(("2002", "2001", "2000"), S(D[F02], "Lease operating expenses............. $ 3.30 -11% 3.71 +8% 3.43")))}
for sid, last in ((F03, 2003), (F04, 2004), (F05, 2005), (F06, 2006), (F07, 2007), (F08, 2008)):
    L3[sid] = dict(zip([str(last - k) for k in range(3)], per_boe(D[sid])))

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# that tabulates both years, as tabulated ──
RT = {"boe": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "loe": {"unit": 1, "lower_is_better": True, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "eps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}
UPTO06 = [F00, F01, F02, F03, F04, F05, F06]
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    sid = [s for s in UPTO06 if a in T[s]["rev"] and b in T[s]["rev"]][-1]
    t = T[sid]
    RT["revenue"]["raw"][b] = {"source": sid, "revenue_m": [t["rev"][a], t["rev"][b]]}
    RT["revenue"]["values"][b] = pct(t["rev"][a], t["rev"][b])
    RT["boe"]["raw"][b] = {"source": sid, "mmboe": [t["boe"][a], t["boe"][b]]}
    RT["boe"]["values"][b] = pct(t["boe"][a], t["boe"][b])
    RT["margin"]["raw"][b] = {"source": sid, "pretax_m": [t["pt"][a], t["pt"][b]], "revenue_m": [t["rev"][a], t["rev"][b]]}
    RT["margin"]["values"][b] = round((t["pt"][b] / t["rev"][b] - t["pt"][a] / t["rev"][a]) * 10000 + 0.0, 1)
    printed = [s for s in UPTO06 if a in L3[s] and b in L3[s]]
    if printed:                                   # both years printed per Boe in one filing
        s, v = printed[-1], [L3[printed[-1]][a], L3[printed[-1]][b]]
    else:                                         # 1997, 1998: lease operating expenses over production, Item 6
        s, v = sid, [round(t["loe"][a] / t["boe"][a], 2), round(t["loe"][b] / t["boe"][b], 2)]
    RT["loe"]["raw"][b] = {"source": s, "usd_per_boe": v, "basis": "printed" if printed else "computed from Item 6"}
    RT["loe"]["values"][b] = pct(*v)

# ── the years kept out and the one-off tests ─────────────────────────────────────────────────────────────────────────────────
t5, t6 = T[F05], T[F06]
red = {sid: row(D[sid], "Reduction of carrying value of oil and gas properties", 3) for sid in (F05, F06, F07)}
cut02 = S(D[F02], "Reduction of carrying value of oil and gas properties............................................ 651 979 -- 476 354")
imp02 = 205.0
quote(D[F02], "the $205 million cumulative decrease in the value of the ChevronTexaco common shares")
one = {"2001": cut02[1], "2002": cut02[0] + imp02}
for y, t in (("2001", t5), ("2002", t6)):             # the AAPL FY2002 test, before tax: reported income under half the income without them
    assert t["pt"][y] < 0.5 * (t["pt"][y] + one[y]), y
for y, r, t in (("2003", red[F05][2], t6), ("2004", red[F06][2], t6), ("2005", red[F06][1], t6), ("2006", red[F06][0], t6)):
    assert t["pt"][y] / (t["pt"][y] + r) > 0.9, (y, r)       # the write-downs of the kept years are small
X02 = {"2002": f"the AAPL FY2002 test: {usd(t6['eps']['2002'])} a diluted share from continuing operations and a pre-tax loss of $"
               f"{-t6['pt']['2002']:,.0f}M (FY2006 10-K) after a ${cut02[0]:,.0f}M full cost write-down and a $205M impairment of ChevronTexaco stock "
               "(FY2002 10-K), both before tax; no filing publishes the year's EPS without them, so it is excluded and, not being the latest "
               "year, takes the years before it (the ACN FY02 and AAPL FY2002 rule): the history and the P/E window start with FY2003 (2003-01-01)",
       "2001": f"the same test: {usd(t5['eps']['2001'])} a diluted share from continuing operations and ${t5['pt']['2001']:,.0f}M before tax "
               f"(FY2005 10-K) after a ${cut02[1]:,.0f}M full cost write-down (FY2002 10-K); it falls before FY2002 in any case, as do the "
               "losses of 1997, 1998 and 1999 (FY2001 10-K405)"}
R406 = path("0000950134-07-002302", "EX-99.1__*.rows.txt")
N406 = src("DV10", "0000950134-07-002302", "Devon Q4 2006 results (8-K exhibit 99.1)", "the items typically excluded by securities analysts, 2006")
for s in ("Change in fair value of financial instruments | (178) | — | (64) | (64) | (114) | —",
          "Unrealized gain on natural gas derivative instruments | 37 | — | 13 | 13 | 24 | —"):
    quote(R406, s)

# ── history vintages: each year from the latest filing that reports it ───────────────────────────────────────────────────────
MARKS = ("the releases' list of 'items typically excluded by securities analysts' carries changes in the fair value of derivatives and other "
         "financial instruments in every period, so a figure without the list does not exclude only one-offs and GAAP stands (the PEP core-earnings rule)")
NORM = "GAAP diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that reports it; " + MARKS


def hist(last, order):
    """the years 2003 to `last` (the ten fiscal years to it less those before the excluded FY2002): EPS, revenue ($bn), diluted shares"""
    o = {"eps_normalized": {}, "eps_sources": {}, "revenue_usd_b": {}, "revenue_sources": {}, "diluted_shares_m": {}, "shares_sources": {}}
    for y in range(max(2003, last - 9), last + 1):
        k = str(y)
        s = [s for s in order if k in T[s]["rev"]][-1]
        for d, e, key, m in (("eps_normalized", "eps_sources", "eps", 1), ("revenue_usd_b", "revenue_sources", "rev", 1e3),
                             ("diluted_shares_m", "shares_sources", "sh", 1)):
            o[d][k], o[e][k] = round(T[s][key][k] / m, 6), s
    return o


def why(sid, *sentences):
    label = {F06: "FY2006", F07: "FY2007", F08: "FY2008"}[sid]
    assert not re.search(r"cyclical|commodity business", text(D[sid])[0], re.I), sid
    return " ".join(f"'{quote(D[sid], s)}'" for s in sentences) + (f" (the {label} 10-K's own words; it does not call its business or its markets "
                                                                   "cyclical, so DURABLE, the MU rule)")


def vint(sid, n, last, order, whys, extra):
    p, t = D[sid], T[sid]
    y, y0 = str(last), str(last - 1)
    fl = f"FY{last % 100:02d}"
    tx = row(p, r"Total income tax (expense|\(benefit\) expense|expense \(benefit\))", 5)[0]
    cf = row(p, "Net cash provided by operating activities", 5)[0]
    cx = -row(p, r"Capital expenditures(, including acquisition of business)?", 3)[0]
    ca = row(p, "Cash and cash equivalents", 2)[0]
    g = {k: row(p, k, 3)[:2] for k in ("Oil sales", "Gas sales", "NGL sales", "Marketing and midstream revenues")}
    mk = "Marketing and midstream"
    if sid == F08:                                # the derivative line of the FY2008 10-K, with marketing and midstream
        dv = row(p, r"Net \(loss\) gain on oil and gas derivative financial instruments", 3)[:2]
        g["Marketing and midstream revenues"] = [a + b for a, b in zip(g["Marketing and midstream revenues"], dv)]
        mk = "Marketing, midstream and derivatives"
    assert abs(sum(v[0] for v in g.values()) - t["rev"][y]) < 1.5, (sid, g)
    loss = t["pt"][y] < 0
    v = {"company": NAME, "exchange": "NYSE", "business_line": "oil and gas exploration and production, gas processing and marketing",
         "margin_signal_name": "Pre-tax margin change", **hist(last, order), "eps_excluded": {}, "eps_first_excluded": X02,
         "published": SOURCES[sid]["published"], "sources": [sid] + [s for s in reversed(order) if s != sid], "note_sources": [F05, F02, F01, n],
         "fy_label": fl, "pe_window_start": "2003-01-01", "prev_fy_margin": round(t["pt"][y] / t["rev"][y] * 100, 2),
         "prev_fy_margin_note": f"{fl} {'loss' if loss else 'earnings'} from continuing operations before income taxes {mil(t['pt'][y])} / total revenues "
                                f"${t['rev'][y]:,.0f}M (FY{last} 10-K)",
         "tax_rate": round(tx / t["pt"][y], 4), "tax_note": f"{fl} income tax {'benefit' if loss else 'expense'} ${abs(tx):,.0f}M / pre-tax {mil(t['pt'][y])} (FY{last} 10-K)",
         "prev_fy_sales_growth": pct1(t["rev"][y0], t["rev"][y]), "prev_fy_boe": t["boe"][y], "prev_fy_boe_pct": pct1(t["boe"][y0], t["boe"][y]),
         "prev_fy_loe": L3[sid][y], "prev_fy_loe_pct": pct1(L3[sid][y0], L3[sid][y]), "franchise_source": f"FY{last} 10-K",
         "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
         "fcf_note": f"operating cash flow ${cf:,.0f}M less capital expenditures ${cx:,.0f}M (FY{last} 10-K)",
         "groups": [[lab, round(g[k][0] / 1e3, 6), pct1(g[k][1], g[k][0])] for lab, k in (("Gas", "Gas sales"), ("Oil", "Oil sales"),
                                                                                          (mk, "Marketing and midstream revenues"), ("Natural gas liquids", "NGL sales"))],
         "groups_basis": f"{fl} revenues by product (FY{last} 10-K)", "kind": "DURABLE", "why": why(sid, *whys)}
    v["normalization"] = NORM + extra
    return v


PR_L = "Our financial results are highly dependent on the prices of and demand for oil, natural gas and NGLs."
V = [vint(F06, N406, 2006, [F06],
          ["Devon is one of the largest U.S. based independent oil and gas producers and processors of natural gas and natural gas liquids in North America.", PR_L],
          "; 2003-2006 from the FY2006 10-K (Egypt discontinued). The kept years' full cost write-downs are small: $111M before tax in 2003 (FY2005 "
          "10-K), $212M in 2005, $121M in 2006"),
     vint(F07, "DV17", 2007, [F07],
          ["Devon is the largest U.S. based independent oil and gas producer and processor of natural gas and natural gas liquids in North America.", PR_L],
          "; 2003-2007 from the FY2007 10-K (Egypt and West Africa discontinued). The kept years' listed items are small against their income (2007: a "
          "$261M benefit from Canadian tax rates in $3,146M)"),
     vint(F08, "DV23", 2008, [F07, F08],
          ["Devon is one of the world’s leading independent oil and gas exploration and production companies.",
           "Our financial results are highly dependent on the prices of and demand for oil, gas and NGLs."],
          "; 2004-2007 from the FY2008 10-K, 2003 from the FY2007 10-K (Egypt and West Africa discontinued)")]
assert (red[F05][2], red[F06][1], red[F06][0]) == (111, 212, 121)

R408 = path("0000950134-09-001801", "EX-99.1__*.rows.txt")
for s in ("Unrealized gain on oil and gas derivative instruments | 243 | — | 87 | 87 | 156 | —",
          "Change in fair value of other financial instruments | (151) | — | (54) | (54) | (97) | —",
          "Reduction in the carrying value of oil and gas assets | (10,379) | — | (3,264) | (3,264) | (7,115) | —",
          "Taxes on repatriation and tax policy elections | — | 295 | 17 | 312 | (312) | (295)"):
    quote(R408, s)
EXCL08 = ("a loss: $(6.95) a diluted share from continuing operations after a $10,379M full cost write-down ($7,115M after tax); the Q4 2008 release's "
          "'$9.91 per diluted common share in 2008' without its adjusting items also removes the changes in the fair value of derivatives, listed for "
          "2007 as well, and takes in discontinued operations, so no figure excludes only the one-offs (the PEP core-earnings rule); excluded as the "
          "latest year, its own days leave the P/E window")
quote(R408, "Excluding the reduction in carrying value of oil and gas properties and other adjusting items, Devon earned $4.4 billion or $9.91 per diluted common "
            "share in 2008.")
h8 = V[2]
assert h8["eps_normalized"].pop("2008") == -6.95
h8["eps_sources"].pop("2008")
h8["eps_excluded"] = {"2008": EXCL08}

h0 = V[0]["eps_normalized"]
for y in range(2004, 2007):               # EPS rule T on the history of the vintage public on 2008-01-04
    a, b = h0[str(y - 1)], h0[str(y)]
    RT["eps"]["raw"][str(y)] = {"source": V[0]["eps_sources"][str(y)], "eps": [a, b]}
    RT["eps"]["values"][str(y)] = pct(a, b)
for k, r in RT.items():
    v = sorted(r["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if r["lower_is_better"] else (v[0], v[-1])
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]
    r["thresholds"] = {"BEAR": f(worst + (worst - med)), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR, GUIDES = [], []
NEXT = {1: "Q2 print (early August)", 2: "Q3 print (early November)", 3: "Q4 and full-year print (early February)", 4: "Q1 print (early May)"}
OPS = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"


def prt(sid, acc, q, fy, release, adj, fya=None):
    p = path(acc, "EX-99.1__*.rows.txt")
    quarter = f"Q{q} {fy}"
    n = 2 if q == 1 else 4
    i = 2 if q == 4 else 0                         # a Q4 release prints the year first, then the quarter
    src(sid, acc, f"Devon {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, production, lease operating expenses, pre-tax earnings, "
        "diluted EPS from continuing operations, cash and debt")
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    boe = row(p, "Total Oil Equivalent", n)
    rev = row(p, "Total revenues", n, after=OPS)
    loe = row(p, "Lease operating expenses", n, after=OPS)
    pt = row(p, PTL, n, after=OPS)
    cont = row(p, EPSL, n, after=OPS)               # earnings from continuing operations, $ millions
    derived = fy == 2007                            # the 2007 releases print diluted EPS on net earnings only
    if derived:
        pref, sh = row(p, "Preferred stock dividends", n, after=OPS), row(p, "Diluted weighted average shares outstanding", n, after=OPS)
        e = [round((c - d) / s + 1e-9, 2) for c, d, s in zip(cont, pref, sh)]
    else:
        e = row(p, r"(Diluted earnings \(loss\)|Earnings \(loss\)|Earnings|\(Loss\) earnings) from continuing operations( per share)?", n,
                after=r"^Diluted net (\(loss\) )?earnings( \(loss\))? per share")
        sh = row(p, "Diluted", n, after=r"^Weighted average common shares outstanding") if (q, fy) not in ((2, 2009), (3, 2009)) else \
            row(p, "Common Shares Outstanding", 2)
    cash = row(p, "Cash and cash equivalents", 2, after=r"^CONSOLIDATED BALANCE SHEETS")
    sti = row(p, r"Short-term investments, at fair value", 2, after=r"^CONSOLIDATED BALANCE SHEETS")[0] if fy < 2009 and q != 4 or fy == 2007 else 0.0
    if (q, fy) == (1, 2008):                        # the Q1 2008 release tabulates no total debt: the balance sheet's two lines
        dl = row(p, r"Short-term debt", 2, after=r"^CONSOLIDATED BALANCE SHEETS")[0], sum(row(p, x, 2, after=r"^CONSOLIDATED BALANCE SHEETS")[0]
                                                                                         for x in DEBT108)
        debt = sum(dl)
    else:
        debt = row(p, r"Total debt \(GAAP\)", 2)[0]
    rows_ = LAST_ROW[k0:]
    m, m0 = pt[i] / rev[i] * 100, pt[i + 1] / rev[i + 1] * 100
    u, u0 = loe[i] / boe[i], loe[i + 1] / boe[i + 1]
    eq, eq0 = e[i], e[i + 1]
    g = pct1(eq0, eq) if eq0 > 0 else round((eq - eq0) / abs(eq0) * 100 + 0.0, 1)
    how = " (computed from the release's earnings from continuing operations, preferred dividends and diluted shares)" if derived else ""
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid,
         "raw": {"rev_m": rev[i], "rev_prior_m": rev[i + 1], "pretax_m": pt[i], "pretax_prior_m": pt[i + 1], "boe_mm": boe[i], "boe_prior_mm": boe[i + 1],
                 "loe_m": loe[i], "loe_prior_m": loe[i + 1]}, "rows": rows_,
         "sales_b": round(rev[i] / 1000, 3), "sales_pct": pct1(rev[i + 1], rev[i]), "boe_pct": pct1(boe[i + 1], boe[i]), "loe_boe": round(u, 2),
         "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": eq, "eps_q_prior": eq0, "eps_pct": g, "diluted_shares_m": sh[i if len(sh) == n else 0],
         "shares_label": "common shares outstanding (the release prints no diluted count)" if fy == 2009 and q > 1 else "diluted shares",
         "cash_b": round((cash[0] + sti) / 1000, 3), "debt_note": f"total debt ${debt / 1e3:.3f}B",
         "rev_note": f"revenues ${rev[i]:,.0f}M vs ${rev[i + 1]:,.0f}M a year earlier",
         "boe_note": f"production {boe[i]:.1f} MMBoe vs {boe[i + 1]:.1f}", "loe_note": f"lease operating expenses ${loe[i]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
         "eps_note": f"GAAP diluted EPS from continuing operations {usd(eq)} vs {usd(eq0)}{how}", "next_print": NEXT[q]}
    if not derived:                                 # the derivative line inside revenues, first printed in the Q1 2008 release
        k1 = len(LAST_ROW)
        dv = row(p, r"Net (gain|loss|\(loss\) gain|gain \(loss\)) on oil and gas derivative financial instruments", n, after=OPS)
        d["raw"].update(deriv_m=dv[i], deriv_prior_m=dv[i + 1])
        d["rows"] = rows_ + LAST_ROW[k1:]
        d["rev_note"] += f", with oil and gas derivatives of {mil(dv[i])} vs {mil(dv[i + 1])} in them"
    if adj:
        quote(p, adj[0])
        d["adj_note"] = f"the company's figure without the items it says analysts exclude, {adj[1]}"
    if fya:
        assert q == 4
        fr, fp, fb, fl = (rev[0], rev[1]), (pt[0], pt[1]), (boe[0], boe[1]), (loe[0] / boe[0], loe[1] / boe[1])
        tx = row(p, r"Total income tax (expense|\(benefit\) expense)", 4, after=OPS)
        cf = row(p, "Net cash provided by operating activities", 2)
        cx = row(p, r"Capital expenditures(, including acquisitions? of business(es)?)?", 2)
        d["rows"] = LAST_ROW[k0:]
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": e[0], "revenue_usd_b": round(fr[0] / 1000, 6), "diluted_shares_m": sh[0],
             "margin": round(fp[0] / fr[0] * 100, 2), "margin_note": f"FY{fy % 100:02d} pre-tax {'loss' if fp[0] < 0 else 'earnings'} from continuing "
             f"operations {mil(fp[0])} / revenues ${fr[0]:,.0f}M ({quarter} release)",
             "tax_rate": round(tx[0] / fp[0], 4), "tax_note": f"FY{fy % 100:02d} income tax {mil(tx[0])} / pre-tax {mil(fp[0])} ({quarter} release)",
             "sales_growth": pct1(fr[1], fr[0]), "boe": fb[0], "boe_pct": pct1(fb[1], fb[0]), "loe": round(fl[0], 2), "loe_pct": pct1(fl[1], fl[0]),
             "cash_b": d["cash_b"], "fcf_b": round((cf[0] + cx[0]) / 1000, 3),
             "fcf_note": f"operating cash flow ${cf[0]:,.0f}M less capital expenditures ${-cx[0]:,.0f}M ({quarter} release)", "note": fya["note"]}
        if fya.get("eps_excluded"):
            a["eps_excluded"] = fya["eps_excluded"]
        d["fy_actual"] = a
    PR.append(d)


DEBT108 = ("Debentures exchangeable into shares of Chevron Corporation common stock", "Other long-term debt")
prt("DV11", "0000950134-07-016453", 2, 2007, "Aug 1", None)
prt("DV13", "0000950134-07-023122", 3, 2007, "Nov 7", None)
prt("DV17", "0000950134-08-001765", 4, 2007, "Feb 6", ("In aggregate, these items increased Devon’s fourth-quarter 2007 earnings by $342 million, or 76 cents "
    "per diluted share.", "76 cents below the quarter's $2.92 on net earnings, discontinued operations in"),
    {"note": "GAAP diluted EPS from continuing operations $6.97, computed from the release's earnings from continuing operations ($3,146M), preferred "
             "dividends ($10M) and diluted shares (450M): the release prints $8.00 on net earnings, with discontinued operations"})
ADJ = "$X per diluted share for the quarter, discontinued operations in"
prt("DV19", "0000950134-08-008695", 1, 2008, "May 7", ("Excluding these items, Devon earned $1.2 billion or $2.74 per diluted share.", ADJ.replace("X", "2.74")))
prt("DV21", "0000950134-08-014261", 2, 2008, "Aug 6", ("Excluding these adjusting items, Devon earned $1.5 billion or $3.39 per diluted common share.", ADJ.replace("X", "3.39")))
prt("DV22", "0000950134-08-019428", 3, 2008, "Nov 5", ("Excluding these adjusting items, Devon earned $1.4 billion, or $3.09 per diluted common share.", ADJ.replace("X", "3.09")))
prt("DV23", "0000950134-09-001801", 4, 2008, "Feb 4", ("In the fourth quarter of 2008, excluding adjusting items, the company earned $297 million, or 67 cents per "
    "diluted common share.", ADJ.replace("X", "0.67") + ", and $9.91 for the year"), {"eps_excluded": EXCL08, "note": "a loss, excluded"})
prt("DV25", "0000950134-09-009614", 1, 2009, "May 6", ("Earnings 48 Cents per Share Excluding Items Not Estimated by Analysts", ADJ.replace("X", "0.48")))
prt("DV26", "0000950123-09-030055", 2, 2009, "Aug 5", ("Excluding the adjusting items, Devon earned $379 million or 85 cents per diluted common share in the second "
    "quarter of 2009.", ADJ.replace("X", "0.85")))
prt("DV28", "0000950123-09-057346", 3, 2009, "Nov 4", ("Excluding the adjusting items, Devon earned $491 million or $1.10 per diluted common share in the third "
    "quarter of 2009.", ADJ.replace("X", "1.10")))
P_ = {p["quarter"]: p for p in PR}
assert (P_["Q4 2007"]["fy_actual"]["eps"], P_["Q4 2007"]["eps_q"]) == (T[F07]["eps"]["2007"], row(R408, EPSL, 4, after=DIL.rstrip(":"))[3]), \
    "the computed 2007 EPS are the ones the company later prints"
for qtr, acc, i in (("Q2 2007", "0000950134-07-016717", 0), ("Q3 2007", "0000950134-07-023169", 0)):
    v = row(path(acc, "10-Q__*.rows.txt"), EPSL, 4, after=r"^Diluted net earnings per share")
    print(qtr, "computed", (P_[qtr]["eps_q"], P_[qtr]["eps_q_prior"]), "the 10-Q", v[:2])
    assert max(abs(P_[qtr]["eps_q"] - v[0]), abs(P_[qtr]["eps_q_prior"] - v[1])) < 0.011, (qtr, v)      # whole $ millions: to a cent

# ── the forecasts of oil, gas and NGL production (display only) ──
UNUSED = "a volume forecast, no input of method r2 (the XOM production rule)"


def outlook(sid, acc, pat, title, doc, items):
    src(sid, acc, title, "forecast of production")
    for fy, s in items:
        GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "display": quote(path(acc, pat), s), "unused": UNUSED})


FL = "Devon 8-K: forward-looking estimates, "
E8 = "8-K__*.rows.txt"
outlook("DV12", "0000950134-07-016431", E8, FL + "updated August 2007", "8-K of 2007-08-01", [(2007, "Based on better than anticipated performance in certain "
        "of our core areas during the first half of 2007, we estimate total production for the year will be toward the high end of this range.")])
outlook("DV14", "0000950134-07-023135", E8, FL + "updated November 2007", "8-K of 2007-11-07", [(2007, "Based on better than anticipated performance in certain "
        "of our core areas during the first nine months of 2007, we now estimate total production for the year will be approximately 223 MMBoe.")])
outlook("DV16", "0000950134-07-024916", "EX-99.1__*.rows.txt", "Devon 8-K: capital expenditures, reserve additions and production guidance (exhibit 99.1)",
        "8-K of 2007-12-04", [(2008, "Production from continuing operations in 2008 is expected to total 240 million to 247 million Boe."),
                              (2009, "Devon expects further production growth in 2009, to an estimated 259 to 274 million Boe.")])
outlook("DV18", "0000950134-08-001774", E8, FL + "February 2008", "8-K of 2008-02-06", [(2008, "We estimate that our combined 2008 oil, gas and NGL production "
        "will total approximately 240 to 247 MMBoe.")])
quote(path("0000950134-08-014269", E8), "we now estimate that production will total approximately 240 to 244 MMBoe.")
outlook("DV30", "0000950134-08-014269", E8, FL + "updated August 2008", "8-K of 2008-08-06", [(2008, "Based on increased drilling activity in our United States "
        "Onshore business and better than expected performance in our Canadian operations offset by slower than anticipated development in certain of our "
        "international projects, we now estimate that production will total approximately 240 to 244 MMBoe.")])
outlook("DV31", "0000950134-08-017741", "EX-99.1__*.rows.txt", "Devon 8-K: revised third- and fourth-quarter 2008 production forecasts (exhibit 99.1)",
        "8-K of 2008-10-09", [(2008, "In the fourth quarter of 2008, Devon expects to produce between 61 million and 62 million "
         "Boe, depending upon the timing of repairs.")])
outlook("DV24", "0000950134-09-001809", E8, FL + "February 2009", "8-K of 2009-02-04", [(2009, "We estimate that our combined 2009 oil, gas and NGL production "
        "will total approximately 235 to 241 MMBoe.")])
outlook("DV27", "0000950123-09-030080", E8, FL + "updated August 2009", "8-K of 2009-08-05", [(2009, "We estimate that our combined 2009 oil, gas and NGL "
        "production will total approximately 243 to 247 MMBoe.")])
outlook("DV29", "0000950123-09-062818", E8, "Devon 8-K: planned divestitures and 2010 forward-looking estimates", "8-K of 2009-11-16",
        [(2010, "We estimate that our combined oil, gas and NGL production will total approximately 229 to 233 MMBoe.")])
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends and repurchases, dated records ──
src("DV15", "0000950134-07-023169", "Devon Q3 2007 10-Q", "repurchase programs")
src("DV20", "0000950134-08-008922", "Devon Q1 2008 10-Q", "dividend rate, repurchase programs")
Q307, Q108 = path("0000950134-07-023169", "10-Q__*.rows.txt"), path("0000950134-08-008922", "10-Q__*.rows.txt")
E12, E14 = path("0000950134-07-016431", E8), path("0000950134-07-023135", E8)
A14 = quote(E12, "With the current $0.14 per share quarterly dividend rate")
quote(E14, A14)
C06 = quote(D[F06], "43.5 million shares remain available for purchase under this program.")
C307 = quote(Q307, "The new repurchase program authorizes the repurchase of up to 4.5 million shares in 2007")
C07 = quote(D[F07], "Under this program in 2008, we are authorized to repurchase up to 4.8 million shares or a cost of $422 million, whichever amount is reached first.")
C108 = quote(Q108, "our Board of Directors approved a separate program to repurchase up to 50 million shares.")
C08 = quote(D[F08], "up to 45.5 million shares can be repurchased under the 50 million share repurchase program.")
C08b = quote(D[F08], "No shares were repurchased under these programs during the fourth quarter of 2008.")
rec = lambda sid, q, note, cap: {"published": SOURCES[sid]["published"], "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
DIV = [
    rec(F06, 0.1125, "$0.1125 a quarter: '" + quote(D[F06], "With the current $0.1125 per share quarterly dividend rate") + "'",
        f"dividend $0.1125 a quarter; the 50 million share repurchase program suspended since 2006 ('{C06}')"),
    rec("DV12", 0.14, f"$0.14 a quarter: '{A14}'", "dividend $0.14 a quarter; repurchases of common stock among the 2007 cash uses"),
    rec("DV15", 0.14, f"$0.14 a quarter: '{A14}' (8-K of 2007-11-07)", "dividend $0.14 a quarter; the 50 million share repurchase program suspended since "
        f"2006, an annual one approved in June 2007 ('{C307}')"),
    rec(F07, 0.14, "$0.14 a quarter: '" + quote(D[F07], A14) + "'", f"dividend $0.14 a quarter; an annual repurchase program ('{C07}') and one of up to 50 million "
        "shares approved after the end of 2007"),
    rec("DV20", 0.16, "$0.16 a quarter: '" + quote(Q108, "Our common stock dividends were $71 million ($0.16 per share) and $62 million ($0.14 per share) in the first "
        "quarter of 2008 and 2007, respectively.") + "'", f"dividend raised to $0.16 a quarter; '{C108}'"),
    rec(F08, 0.16, "$0.16 a quarter: '" + quote(D[F08], "With the current $0.16 per share quarterly dividend rate") + "'", f"dividend $0.16 a quarter; '{C08}' '{C08b}'")]

# ── the listing and the price series against the 10-Ks' own price tables ──
ENDS = {"March 31": (1, 3), "June 30": (4, 6), "September 30": (7, 9), "December 31": (10, 12)}


def price_check(p, ys):
    worst = 0
    for y in ys:
        for e, (a, b) in ENDS.items():
            hi, lo = row(p, f"Quarter Ended {e}, {y}", 3)[:2]
            ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] for d in ds) / hi - 1), abs(min(PX[d][1] for d in ds) / lo - 1))
    return round(worst * 100, 2)


CHK = {"FY2004 10-K, 2003-2004 (after the split)": price_check(D[F04], (2003, 2004)), "FY2006 10-K, 2005-2006": price_check(D[F06], (2005, 2006)),
       "FY2008 10-K, 2007-2008": price_check(D[F08], (2007, 2008))}
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", CHK)
quote(D[F04], "Devon’s common stock has been traded on the New York Stock Exchange (the “NYSE”) since October 12, 2004. Prior to October 12, 2004, Devon’s "
      "common stock was traded on the American Stock Exchange (the “AMEX”).")
quote(D[F04], "The stock split was accomplished through a stock dividend paid on November 15, 2004.")
LIST = [{"published": SOURCES[F04]["published"], "effective": "2004-10-12", "exchange": "NYSE", "symbol": "DVN", "source": F04,
         "note": "on the NYSE since 2004-10-12, on the American Stock Exchange before (FY2004 10-K)"}]

OUT = {"_doc": "Dated facts for the DVN retrospectives (retro/README.md, 'DVN'). Generated by retro/generators/dvn/gen_dvn.py from the "
               "company's filings; do not edit by hand.",
       "ticker": "DVN", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V,
       "prints": PR, "guides": GUIDES, "dividends": DIV, "listings": LIST, "events": [], "splits": [], "distributions": [], "company_names": [],
       "price_check_pct": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_dvn.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for k, r in RT.items():
    print(k, list(r["values"].values()), r["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "boe", p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m", p["pretax_margin"], p["margin_bp"],
          "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"], v["prev_fy_boe_pct"], v["prev_fy_loe"], v["prev_fy_loe_pct"], v["cash_b"])
