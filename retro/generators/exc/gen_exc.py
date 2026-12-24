#!/usr/bin/env python3
"""Generate retro/facts/EXC.json (2008-2009) from Exelon Corporation's own filings (edgar.py's converted documents).

Exelon Corporation (NYSE: EXC, CIK 1109357) files a combined 10-K and 10-Q with its subsidiary registrants (Exelon Generation
Company, LLC, Commonwealth Edison Company, PECO Energy Company); only Exelon's consolidated figures and per-share data are read (each
10-K table is read under Exelon's own heading: the selected financial data's first table, headed "Exelon", and the statements headed
"Exelon Corporation and Subsidiary Companies", each asserted). Every raw figure is read from its own labelled row of a converted HTML
filing (the row text is kept in the fact and written to the verbatim checklist). Every rate, margin, change and rule-T value is
computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim
checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the
repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1109357 <dir>
    python3 retro/tools/edgar.py fetch 1109357 <dir> --from 2001-01-01 --to 2010-03-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 1109357 <dir> --from 2007-01-01 --to 2010-03-31 --forms 10-Q 8-K 8-K/A

    python3 -I retro/generators/exc/gen_exc.py --filings <dir> [--out retro/facts/EXC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_exc.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the WMB, OKE,
EIX, ETR and AEP pattern), so that each earlier model rebuilds byte for byte.
"""
import argparse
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
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1109357
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EXC")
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
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\)(,\([a-z]\))*)+$")


def cells_of(line):
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None, lead=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote markers like '(b),(c)' dropped; a percentage cell
    split as '(40.2 | %)' is not a number and fails the row); returns (numbers, the row's text, its line index). The row goes to the
    checklist. With `lead`, only the first `lead` cells after the label must be numbers (a MD&A row's split percentage cells,
    '(0.8 | )%', follow them) and only they are returned."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, stop if stop is not None else len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if lead:
            rest = rest[:lead] if len(rest) >= lead else []
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def line_at(p, regex, start=0):
    lines = text(p)[1]
    return next(k for k in range(start, len(lines)) if re.search(regex, lines[k]))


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
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
bp = lambda x0, r0, x1, r1: round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)

# ── sources: the 10-Ks ────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {"F2003": "0001193125-04-027301", "F2004": "0001193125-05-035141", "F2005": "0001193125-06-032686",
     "F2006": "0001193125-07-029587", "F2007": "0001193125-08-022265", "F2008": "0001193125-09-021261"}
F2003 = src("EX1", K["F2003"], "Exelon Corporation FY2003 10-K",
            "rule T: Generation's nuclear generation and ComEd's and PECO's retail deliveries, 2002 against 2001 (MD&A)")
F2004 = src("EX2", K["F2004"], "Exelon Corporation FY2004 10-K",
            "rule T: nuclear generation and retail deliveries, 2003 against 2002 (MD&A); the 2-for-1 stock split of May 5, 2004")
F2005 = src("EX3", K["F2005"], "Exelon Corporation FY2005 10-K",
            "rule T: revenue, the operating margin and EPS, 2002 against 2001 (Selected Financial Data: 2001-2005); nuclear generation "
            "and retail deliveries, 2004 against 2003 (MD&A)")
F2006 = src("EX4", K["F2006"], "Exelon Corporation FY2006 10-K",
            "history vintage FY2006; rule T: revenue, the operating margin and EPS 2003-2006 (Selected Financial Data: 2002-2006), "
            "nuclear generation and retail deliveries 2005-2006; FY2005's exclusion; the 'why'")
F2007 = src("EX5", K["F2007"], "Exelon Corporation FY2007 10-K", "history vintage FY2007; the 'why'")
F2008 = src("EX6", K["F2008"], "Exelon Corporation FY2008 10-K", "history vintage FY2008; the 'why'")
R2006 = src("EX7", "0000950137-07-000823", "Exelon fourth quarter and full year 2006 earnings (8-K exhibit 99.1)",
            "the per-share effects of the items the company excludes from 2006 and 2005 adjusted (non-GAAP) operating earnings (the "
            "one-off tests: FY2005 excluded, FY2006 kept)")
D = {k: path(a, "10-K__*.rows.txt") for k, a in K.items()}
D["R2006"] = path("0000950137-07-000823", "EX-99.1__*.rows.txt")
SID = {"F2003": F2003, "F2004": F2004, "F2005": F2005, "F2006": F2006, "F2007": F2007, "F2008": F2008}


def sel_anchor(p):
    """The line index of Exelon's own selected financial data (Item 6's first table, headed 'Exelon')."""
    lines = text(p)[1]
    k = [i for i, l in enumerate(lines) if re.match(r"^ITEM 6\.( \|)? SELECTED FINANCIAL DATA$", l)][-1]
    assert lines[k + 1].strip() == "Exelon", (os.path.basename(p), "Item 6's first table is Exelon's")
    return k


def stmt_anchor(p, title):
    lines = text(p)[1]
    k = next(i for i in range(1, len(lines)) if lines[i].strip() == title and lines[i - 1].strip() == "Exelon Corporation and Subsidiary Companies")
    return k


# ── rule T over the changes of 2002-2006, the combined company's full years (the merger of Unicom and PECO closed on 2000-10-20, so
# Exelon's 10-Ks tabulate PECO alone before 2000 and PECO with Unicom from October 20 in 2000: the HON reading, the combined company's
# statements), each change from the latest filing published by 2008-01-04 that tabulates both years, as tabulated (seams in, as
# published: the 2004 AmerGen acquisition in nuclear generation, the 2003 and 2005-2006 impairments in the margin and EPS) ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("nuclear", 1), ("deliveries", 1), ("revenue", 1), ("op_margin", 10), ("eps", 1))}

# revenue, the operating margin and diluted EPS from continuing operations (Selected Financial Data)
for f, years in (("F2005", (2002,)), ("F2006", (2006, 2005, 2004, 2003))):
    k0 = sel_anchor(D[f])
    hdr = line_at(D[f], r"^in millions, except for per share data \|", k0)
    cols = [int(x) for x in cells_of(text(D[f])[1][hdr])[1:]]
    rv, rr, _ = row(D[f], "Operating revenues", start=k0)
    ov, ro, _ = row(D[f], "Operating income", start=k0)
    ev, re_, _ = row(D[f], "Income from continuing operations", start=k0, after=r"^Earnings per average common share \(diluted\):")
    for y in years:
        i, j = cols.index(y), cols.index(y - 1)
        RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": [rv[j], rv[i]], "rows": [text(D[f])[1][hdr], rr]}
        RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "oi_m": [ov[j], ov[i]], "revenue_m": [rv[j], rv[i]],
                                          "rows": [text(D[f])[1][hdr], rr, ro]}
        RT["eps"]["raw"][str(y)] = {"source": SID[f], "eps": [ev[j], ev[i]], "rows": [text(D[f])[1][hdr], re_]}


def mdna(f, label, yr, after_re):
    """One MD&A comparison row (current year, prior year) under its own header line 'X | yr | yr-1 | Variance ...'."""
    k = line_at(D[f], after_re)
    hdr = text(D[f])[1][k]
    assert re.search(rf"\| {yr} \| {yr - 1} \| Variance", hdr), (f, hdr)
    v, r_, _ = row(D[f], label, start=k, stop=k + 30)
    return [v[1], v[0]], [hdr, r_]


# Generation's nuclear generation (GWh): the MD&A's supply table, each change from the latest 10-K tabulating both years
NUC = {2002: ("F2003", r"^Nuclear generation \(1\) \| 115,854 \| 116,839"), 2003: ("F2004", r"^Nuclear generation \(a\) \| 117,502 \| 115,854"),
       2004: ("F2005", r"^Nuclear generation \(a\) \| 136,621 \| 117,502"), 2005: ("F2006", r"^Nuclear generation \(a\) \| 137,936 \| 136,621"),
       2006: ("F2006", r"^Nuclear generation \(a\) \| 139,610 \| 137,936")}
for y, (f, rx) in NUC.items():
    k = line_at(D[f], rx)
    v, r_, _ = row(D[f], r"Nuclear generation \((1|a)\)", start=k, stop=k + 1, lead=2)
    h = next(text(D[f])[1][j] for j in range(k, k - 40, -1) if re.search(rf"\| {y} \| {y - 1} \|", text(D[f])[1][j]))
    RT["nuclear"]["raw"][str(y)] = {"source": SID[f], "gwh": [v[1], v[0]], "rows": [h, r_]}

# ComEd's and PECO's total retail deliveries (GWh), summed: each company's change from the latest 10-K tabulating both years
DLV = {2002: (("F2003", r"^Retail Deliveries – \(in GWhs\) \| 2002 \| 2001", r"Total Retail Deliveries"),
              ("F2003", r"^Retail Deliveries – \(in GWhs\) \| 2002 \| 2001", r"Total retail deliveries", 2)),
       2003: (("F2004", r"^Retail Deliveries—\(in GWhs\) \(a\) \| 2003 \| 2002", r"Total retail deliveries", 2),
              ("F2004", r"^Retail Deliveries—\(in GWhs\) \| 2003 \| 2002", r"Total retail deliveries")),
       2004: (("F2005", r"^Retail Deliveries—\(in GWhs\) \| 2004 \| 2003", r"Total retail deliveries"),
              ("F2005", r"^Retail Deliveries—\(in GWhs\) \| 2004 \| 2003", r"Total retail deliveries", 2)),
       2005: (("F2006", r"^Retail Deliveries—\(in GWhs\) \| 2005 \| 2004", r"Total retail deliveries"),
              ("F2006", r"^Retail Deliveries—\(in GWhs\) \| 2005 \| 2004", r"Total retail deliveries", 2)),
       2006: (("F2006", r"^Retail Deliveries—\(in GWhs\) \| 2006 \| 2005", r"Total retail deliveries"),
              ("F2006", r"^Retail Deliveries—\(in GWhs\) \| 2006 \| 2005", r"Total retail deliveries", 2))}


def nth_table(f, hdr_re, nth):
    lines = text(D[f])[1]
    ks = [i for i, l in enumerate(lines) if re.search(hdr_re, l)]
    return ks[nth - 1]


for y, specs in DLV.items():
    tot, rows_, srcs = [0.0, 0.0], [], []
    for who, spec in zip(("ComEd", "PECO"), specs):
        f, hdr_re, lab = spec[:3]
        nth = spec[3] if len(spec) > 3 else 1
        k = nth_table(f, hdr_re, nth)
        v, r_, _ = row(D[f], lab, start=k, stop=k + 25, lead=2)
        assert (who == "ComEd") == (v[0] > 60000), (y, who, v, "ComEd's deliveries are the larger (about 85-93 TWh to PECO's 35-39)")
        tot = [tot[0] + v[1], tot[1] + v[0]]
        rows_ += [f"{who}: {text(D[f])[1][k]}", r_]
        srcs.append(SID[f])
    RT["deliveries"]["raw"][str(y)] = {"sources": srcs, "gwh": tot, "comed_peco_rows": rows_}
# the sums reproduce the FY2004 10-K's Energy Delivery totals where it prints them (rounding: 1 GWh)
_ed, _red, _ = row(D["F2004"], "Total retail deliveries", lead=2, anchor=r"^Retail Deliveries—\(in GWhs\) \(a\) \| 2003 \| 2002")
assert abs(_ed[0] - RT["deliveries"]["raw"]["2003"]["gwh"][1]) <= 1 and abs(_ed[1] - RT["deliveries"]["raw"]["2003"]["gwh"][0]) <= 1, _ed

for y, r_ in RT["revenue"]["raw"].items():
    RT["revenue"]["values"][y] = pct(*r_["revenue_m"])
for y, r_ in RT["op_margin"]["raw"].items():
    (o0, o1), (s0, s1) = r_["oi_m"], r_["revenue_m"]
    RT["op_margin"]["values"][y] = bp(o0, s0, o1, s1)
for y, r_ in RT["eps"]["raw"].items():
    RT["eps"]["values"][y] = pct(*r_["eps"])
for k in ("nuclear", "deliveries"):
    for y, r_ in RT[k]["raw"].items():
        RT[k]["values"][y] = pct(*r_["gwh"])
for k in RT:
    RT[k]["raw"] = dict(sorted(RT[k]["raw"].items()))
    RT[k]["values"] = dict(sorted(RT[k]["values"].items()))
    assert list(RT[k]["values"]) == ["2002", "2003", "2004", "2005", "2006"], (k, RT[k]["values"])


def rule_t(rt):
    out = {}
    for k, r_ in rt.items():
        v = sorted(r_["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        u = r_["unit"]
        rd = lambda x: int(__import__("math").floor(x / u + 0.5) * u)
        r_["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rd(worst + (worst - med)), rd(worst), rd(med), rd(best))))
        out[k] = r_["thresholds"]
    return out


# ── the one-off tests (the AAPL FY2002 test and its mirror) on the items the company lists as excluded from adjusted (non-GAAP)
# operating earnings, per diluted share as the Q4 releases print them; the mark-to-market of economic hedging, the synthetic fuel
# investments' own earnings and, from 2008, the nuclear decommissioning trust funds' unrealized gains and losses recur every year
# (marks and a business's own results: the NEE, AEP, D and ETR readings), so they are left out of the sums and make the company's
# adjusted EPS a figure that removes recurring items: it is never used (the EPS is GAAP) ──
RECURRING = ("Mark-to-market", "Investments in synthetic fuel-producing facilities", "Unrealized (gains|losses)")


def adj_lines(p, start, ncols):
    """The 'Effect of adjustments on earnings per average diluted common share' lines from line `start`: {label: [values]}."""
    lines = text(p)[1]
    k = line_at(p, r"^Effect of adjustments on earnings per average diluted common share", start)
    out, rows_ = {}, []
    for j in range(k + 1, k + 30):
        c = cells_of(lines[j])
        if c[0].startswith("Total adjustments"):
            tot = [num(x) for x in c[1:]]
            rows_.append(lines[j])
            CHECK.setdefault(p, []).append(lines[j])
            return out, tot, rows_
        lab = re.sub(r"\s*\([a-z]\)$", "", c[0])
        vals = [num(x) for x in c[1:]]
        assert len(vals) == ncols, (lines[j], ncols)
        out[lab] = vals
        rows_.append(lines[j])
        CHECK.setdefault(p, []).append(lines[j])
    raise AssertionError("no total")


# 2006 and 2005 (the Q4 2006 release's twelve-month reconciliation: GAAP diluted EPS from continuing operations and its adjustments,
# signed as effects on GAAP EPS, a charge negative; the cumulative effect of FIN 47 sits below continuing operations and is left out)
k12 = line_at(D["R2006"], r"^Twelve Months Ended December 31, 2006 \| Twelve Months Ended December 31, 2005")
e06, re06, _ = row(D["R2006"], "Income from continuing operations", start=k12, after=r"^Diluted:")
ADJ06, TOT06, ROWS06 = adj_lines(D["R2006"], k12, 2)
assert abs(sum(v[0] for v in ADJ06.values()) - TOT06[0]) < 0.011 and abs(sum(v[1] for v in ADJ06.values()) - TOT06[1]) < 0.011


def one_off(adj, col, gaap, adjusted, total):
    """(net listed one-offs per share as charges positive, the year's EPS without them) over the non-recurring lines. The releases
    sign the lines two ways: the Q4 2006 release as effects on GAAP EPS (a charge negative: its total is GAAP less adjusted), the
    later ones as add-backs (a charge positive: the total is adjusted less GAAP); the total tells which."""
    sign = 1 if (adjusted - gaap) * total > 0 else -1
    # the total is on net income: it also holds the cumulative effect and discontinued operations' items (2005: FIN 47 and Sithe)
    assert abs((adjusted - gaap) - sign * total) < 0.1, (gaap, adjusted, total)
    net = round(sign * sum(v[col] for lab, v in adj.items()
                           if not any(re.match(r_, lab) for r_ in RECURRING) and not lab.startswith("Cumulative effect")), 2)
    return net, round(gaap + net, 2)


NET05, X05 = one_off(ADJ06, 1, e06[3], e06[5], TOT06[1])
NET06, X06 = one_off(ADJ06, 0, e06[0], e06[2], TOT06[0])
assert e06[0] == 2.35 and e06[3] == 1.40, e06
assert NET05 > 0 and e06[3] < X05 / 2, ("FY2005 fails the AAPL FY2002 test", NET05, X05)
assert e06[0] > X06 / 2, ("FY2006 passes", NET06, X06)
GW05 = -ADJ06["Impairment of ComEd’s goodwill"][1]     # the Q4 2006 release signs a charge negative (asserted in one_off)
GW06 = -ADJ06["Impairment of ComEd’s goodwill"][0]
q_gw = quote(D["F2006"], "The changes between 2006 and 2005 and between 2005 and 2004 were primarily due to the goodwill impairment charges "
             "of $776 million and $1.2 billion in 2006 and 2005, respectively.")
FIRST_EXCLUDED = {"2005": (
    f"excluded by the AAPL FY2002 test: GAAP ${e06[3]:.2f} a diluted share from continuing operations (the FY2006 10-K's selected "
    f"data); the items the Q4 2006 release lists as excluded from its adjusted earnings, the mark-to-market and the synthetic fuel "
    f"investments' own earnings left out as recurring, net ${NET05:.2f} a share after tax, ${GW05:.2f} of it the impairment of "
    "ComEd's goodwill ('$1.2 billion in 2005', the FY2006 10-K), so reported EPS is under half the year's "
    f"${X05:.2f} without them; no filing prints the year's EPS excluding only them (the adjusted figure also removes the recurring "
    "items), so the year is excluded and, not being the latest, the history and the P/E window start after it, with FY2006 "
    "(2006-01-01; the ACN FY02, EIX FY2001 and AEP FY2000 rule)")}
TEST06 = (f"FY2006 kept: GAAP ${e06[0]:.2f} against net listed one-offs of ${NET06:.2f} a share (the goodwill impairment's "
          f"${GW06:.2f} among them; the Q4 2006 release), ${X06:.2f} without them, so reported EPS is over half (the AAPL FY2002 test)")

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_HOLD = ("Exelon, a utility services holding company, operates through its principal subsidiaries—Generation, ComEd and PECO—as "
            "described below, each of which is treated as an operating segment by Exelon.")
WHY_GEN_RE = (r"Generation’s business consists of its owned and contracted electric generating facilities, its wholesale energy "
              r"marketing operations and its competitive retail (sales|supply) operations\.")   # 'supply' from the FY2008 10-K
LISTING = "Exelon’s common stock is listed on the New York Stock Exchange."
BUSINESS = ("a utility services holding company: Exelon Generation (the nation's largest nuclear fleet with fossil and hydro units, "
            "wholesale marketing and competitive retail sales), ComEd (electric delivery in northern Illinois) and PECO (electric and "
            "gas delivery in southeastern Pennsylvania)")
DIVQ = re.compile(r"On (\w+ \d+, \d{4}), the Exelon Board of Directors declared a regular quarterly dividend of \$(0\.\d+) per share on "
                  r"Exelon’s common stock\.")


def vintage(f, sid, fy, extra_rows):
    """One 10-K vintage: Exelon's five-year selected data, statement of operations and cash flows, and Item 1's and Item 5's words."""
    p = D[f]
    k0 = sel_anchor(p)
    hdr = line_at(p, r"^in millions, except for per share data \|", k0)
    cols = [int(x) for x in cells_of(text(p)[1][hdr])[1:]]
    assert cols == list(range(fy, fy - 5, -1)), (f, cols)
    rev, rrev, _ = row(p, "Operating revenues", start=k0)
    oi5, roi5, _ = row(p, "Operating income", start=k0)
    cont, rcont, _ = row(p, "Income from continuing operations", start=k0, after=r"^Earnings per average common share \(diluted\):")
    dps, rdps, _ = row(p, "Dividends per common share", start=k0)
    sh, rsh, _ = row(p, r"Average shares of common stock outstanding—diluted", start=k0)
    # the subsidiaries' operating revenues (their own selected data tables, which follow Exelon's)
    kc = line_at(p, r"^ComEd$", k0 + 5)
    cv, rcv, _ = row(p, "Operating revenues", start=kc)
    kp = line_at(p, r"^PECO$", kc + 5)
    pv, rpv, _ = row(p, "Operating revenues", start=kp)
    ks = stmt_anchor(p, "Consolidated Statements of Operations")
    srev, rsrev, _ = row(p, "Operating revenues", start=ks)
    pti, rpti, _ = row(p, r"Income from continuing operations before income taxes( and minority interest)?", start=ks)
    tax, rtax, _ = row(p, "Income taxes", start=ks)
    kc2 = stmt_anchor(p, "Consolidated Statements of Cash Flows")
    ocf, rocf, _ = row(p, "Net cash flows provided by operating activities", start=kc2)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc2)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc2)
    buy, rbuy, _ = row(p, "Purchase of treasury stock", start=kc2)
    assert srev[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    gm = re.search(WHY_GEN_RE, text(p)[0])
    assert gm, (fy, "Item 1's Generation sentence")
    why_gen = gm.group(0)
    for s_ in (WHY_HOLD, why_gen, LISTING):
        quote(p, s_)
    assert "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    m = DIVQ.search(text(p)[0])
    assert m, (fy, "the declared dividend sentence")
    quote(p, m.group(0))
    yrs = [y for y in cols if y >= 2006]
    eps_n = {str(y): cont[cols.index(y)] for y in yrs}
    v = {"published": SOURCES[sid]["published"], "sources": [sid],
         "company": "Exelon Corporation", "exchange": "NYSE", "symbol": "EXC", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in sorted(yrs)},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(eps_n.items())),
         "eps_first_excluded": FIRST_EXCLUDED,
         "revenue_usd_b": {str(y): round(rev[cols.index(y)] / 1000, 3) for y in sorted(yrs)},
         "diluted_shares_m": {str(y): sh[cols.index(y)] for y in sorted(yrs)},
         "shares_note": "average shares of common stock outstanding, diluted, millions (the selected financial data)",
         "normalization": ("GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it (the company's "
                           "adjusted (non-GAAP) operating EPS also removes the recurring mark-to-market of economic hedging and the "
                           "synthetic fuel investments' own earnings" + (" and the nuclear decommissioning trust funds' unrealized "
                           "gains and losses" if fy >= 2008 else "") + ", so it is never used: the NEE, AEP and D readings); " + TEST06),
         "pe_window_start": "2006-01-01",
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi5[0]:,.0f}M / operating revenues ${rev[0]:,.0f}M (selected data)",
         "check_pretax_margin": mg(pti[0], srev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before income taxes ${pti[0]:,.0f}M / operating "
                               f"revenues ${srev[0]:,.0f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(nuclear fuel, the utilities' delivery systems and generation)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share) and treasury stock "
                              f"purchased ${-buy[0]:,.0f}M"),
         "dividend_annual": round(float(m.group(2)) * 4, 3),
         "dividend_note": (f"${float(m.group(2)):.3g} a quarter declared {m.group(1)}, ${float(m.group(2)) * 4:.2f} a year (the "
                           f"FY{fy % 100:02d} 10-K)"),
         "groups": [["ComEd", round(cv[0] / 1000, 3), round((cv[0] / cv[1] - 1) * 100, 1)],
                    ["PECO", round(pv[0] / 1000, 3), round((pv[0] / pv[1] - 1) * 100, 1)],
                    ["Generation and other (net of its sales to ComEd and PECO)", round((rev[0] - cv[0] - pv[0]) / 1000, 3),
                     round(((rev[0] - cv[0] - pv[0]) / (rev[1] - cv[1] - pv[1]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues by registrant (the selected data: ComEd's and PECO's own, the rest of "
                          "Exelon's total)"),
         "margin_signal_name": "EPS growth (GAAP)",
         "kind": "DURABLE",
         "kind_text": "A utility services holding company (merchant nuclear generation with regulated electric and gas delivery)",
         "why": (f"'{WHY_HOLD}' '{why_gen}' (the FY{fy} 10-K's own words; no Exelon 10-K of FY2006{'' if fy == 2006 else f'-FY{fy}'} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "rows": [text(p)[1][hdr], rrev, roi5, rcont, rdps, rsh, rcv, rpv, rsrev, rpti, rtax, rocf, rcapex, rdivp, rbuy] + extra_rows}
    return v


V = [vintage("F2006", F2006, 2006, [])]
quote(D["F2006"], q_gw)

# ── the earnings releases (the prints): the consolidating statements, the reconciliation's GAAP and adjusted diluted EPS, the
# Generation statistics and ComEd's and PECO's sales statistics, each for the quarter and its year-ago quarter ──
REL = [("EX8", "0000950137-07-010496", "Q2 2007", 2007, 2, "Jul 25", "Q3 print (late October)"),
       ("EX9", "0001193125-07-226431", "Q3 2007", 2007, 3, "Oct 26", "Q4 print (late January)"),
       ("EX10", "0001193125-08-010131", "Q4 2007", 2007, 4, "Jan 23", "Q1 print (late April)"),
       ("EX11", "0001193125-08-088711", "Q1 2008", 2008, 1, "Apr 24", "Q2 print (late July)"),
       ("EX12", "0001193125-08-155828", "Q2 2008", 2008, 2, "Jul 23", "Q3 print (late October)"),
       ("EX13", "0001193125-08-215686", "Q3 2008", 2008, 3, "Oct 24", "Q4 print (late January)"),
       ("EX14", "0001193125-09-009376", "Q4 2008", 2008, 4, "Jan 22", "Q1 print (late April)"),
       ("EX15", "0001193125-09-085216", "Q1 2009", 2009, 1, "Apr 23", "Q2 print (late July)"),
       ("EX16", "0001193125-09-154516", "Q2 2009", 2009, 2, "Jul 24", "Q3 print (late October)"),
       ("EX17", "0001193125-09-212467", "Q3 2009", 2009, 3, "Oct 23", "Q4 print (late January)")]
MON = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Exelon {qtr} earnings (8-K exhibit 99.1)", f"the {qtr} print and its earnings guidance")


def consolidating(p, period, fy):
    """Operating revenues and operating income, Exelon consolidated (the consolidating statement's last column)."""
    k = line_at(p, rf"^{period} Months Ended {MON_RE}, {fy}$")
    assert any(text(p)[1][k + j].startswith("Generation | ComEd | PECO | Other |") for j in (1, 2)), (p, k)
    rv, rr, _ = row(p, "Operating revenues", start=k, stop=k + 25, n=5)
    oi, ro, _ = row(p, r"Operating income( \(loss\))?", start=k, stop=k + 25, n=5)
    return rv[4], oi[4], [text(p)[1][k], rr, ro]


def recon(p, period):
    """GAAP and adjusted (non-GAAP) diluted EPS from continuing operations and the diluted share counts (current, year-ago)."""
    k = line_at(p, rf"^{period} Months Ended ?{MON_RE}, \d{{4}} \| {period} Months Ended ?{MON_RE}, \d{{4}}$")
    assert any(text(p)[1][k + j].startswith("GAAP (a) | Adjustments |") for j in (1, 2)), (p, k)
    kd = line_at(p, r"^Diluted:$", k)
    assert kd < k + 45, (p, "the diluted EPS rows of this table")
    e, re_, _ = row(p, r"Income( \(loss\))? from continuing operations", start=kd, stop=kd + 2, n=6)
    s, rs, _ = row(p, "Diluted", start=line_at(p, r"^Average common shares outstanding", kd), n=4)
    return e, s, [text(p)[1][k], re_, rs], k


MON_RE = r"(March 31|June 30|September 30|December 31)"


def stats_row(p, label, header_re, nth=1):
    """A statistics row (quarter, year-ago) from the nth table whose header matches."""
    lines = text(p)[1]
    ks = [i for i, l in enumerate(lines) if re.search(header_re, l)]
    k = ks[nth - 1]
    return row(p, label, start=k, stop=k + 40)


PRINTS = []
ADJ_EPS = {}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    r0, o0, rows0 = consolidating(p, "Three", fy)
    r1, o1, rows1 = consolidating(p, "Three", fy - 1)
    e, s, rowse, kr = recon(p, "Three")
    # Generation's nuclear supply (GWh): the quarterly statistics table (five quarters, the current first, the year-ago last)
    nv, rn, kn = row(p, "Nuclear", anchor=r"^Exelon Generation Statistics$", n=5)
    hq = text(p)[1][line_at(p, r"^Three Months Ended$", kn - 6)]
    # ComEd's and PECO's total retail deliveries (GWh): each company's three-month sales statistics
    cs = line_at(p, r"^ComEd (Sales )?Statistics$")
    assert text(p)[1][cs + 1].startswith("Three Months Ended"), (qtr, "ComEd's first table is the quarter's")
    cvals, rc, _ = row(p, r"Total Retail", start=cs, stop=cs + 40, lead=2)
    ps = line_at(p, r"^PECO (Sales )?Statistics$")
    assert text(p)[1][ps + 1].startswith("Three Months Ended"), (qtr, "PECO's first table is the quarter's")
    pvals, rp, _ = row(p, r"Total Electric Retail", start=ps, stop=ps + 40, lead=2)
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    raw = {"rev_m": r0, "rev_prior_m": r1, "oi_m": o0, "oi_prior_m": o1, "nuc_gwh": nv[0], "nuc_prior_gwh": nv[4],
           "comed_gwh": cvals[0], "comed_prior_gwh": cvals[1], "peco_gwh": pvals[0], "peco_prior_gwh": pvals[1],
           "eps_q": e[0], "eps_q_prior": e[3], "eps_adj_q": e[2], "eps_adj_q_prior": e[5], "dil_sh_m": s[0]}
    dl0, dl1 = cvals[0] + pvals[0], cvals[1] + pvals[1]
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenue_oi": rows0 + rows1, "eps_shares": rowse, "nuclear": [hq, rn], "comed": rc, "peco": rp},
        "sales_b": round(r0 / 1000, 3), "sales_pct": g1(r1, r0), "opm": mg(o0, r0),
        "opm_bp": round((mg(o0, r0) - mg(o1, r1)) * 100, 1),
        "nuc_pct": g1(nv[4], nv[0]), "dlv_pct": g1(dl1, dl0),
        "eps_q": e[0], "eps_q_prior": e[3], "eps_pct": g1(e[3], e[0]), "diluted_shares_m": s[0],
        "sales_note": (f"operating revenues ${r0:,.0f}M vs ${r1:,.0f}M, operating income ${o0:,.0f}M vs ${o1:,.0f}M (the release's "
                       "consolidating statements of operations)"),
        "nuc_note": f"Generation's nuclear supply {nv[0]:,.0f} vs {nv[4]:,.0f} GWh",
        "dlv_note": (f"ComEd's and PECO's total retail deliveries {dl0:,.0f} vs {dl1:,.0f} GWh (ComEd {cvals[0]:,.0f} vs "
                     f"{cvals[1]:,.0f}, PECO {pvals[0]:,.0f} vs {pvals[1]:,.0f})"),
        "eps_note": f"GAAP {usd(e[0])} vs {usd(e[3])} diluted from continuing operations (adjusted (non-GAAP) operating {usd(e[2])} vs {usd(e[5])})",
        "next_print": nxt, "source_title": SOURCES[sid]["title"]}
    if qn == 4:      # the release's full year, until the 10-K (accepted about two weeks later)
        ey, sy, rowsy, ky = recon(p, "Twelve")
        ry, oy, rowsr = consolidating(p, "Twelve", fy)
        rp_, op_, _ = consolidating(p, "Twelve", fy - 1)
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ey[0], "eps_gaap": ey[0],
                           "revenue_usd_b": round(ry / 1000, 3), "diluted_shares_m": sy[0],
                           "sales_growth": round((ry / rp_ - 1) * 100, 1),
                           "normalization_note": (f"FY{fy % 100:02d} GAAP diluted EPS from continuing operations ${ey[0]:.2f} "
                                                  f"(adjusted (non-GAAP) operating ${ey[2]:.2f}), operating revenues ${ry:,.0f}M and "
                                                  f"{sy[0]:.0f} million diluted shares from the {qtr} release until the 10-K"),
                           "rows": rowsy + rowsr}
        ADJ_EPS[fy] = (ey, ky, p, sid)
    PRINTS.append(pr)

# ── the one-off tests of 2007 and 2008 (each Q4 release's twelve-month reconciliation), the 2006 one from above ──
TESTS = {"2006": TEST06}
for fy in (2007, 2008):
    ey, ky, p, sid = ADJ_EPS[fy]
    adj, tot, rows_ = adj_lines(p, ky, 2)
    assert abs(sum(v[0] for v in adj.values()) - tot[0]) < 0.011, (fy, adj, tot)
    net, x = one_off(adj, 0, ey[0], ey[2], tot[0])
    assert ey[0] > x / 2 and (net >= 0 or ey[0] < 2 * x), (fy, "a year near the one-off tests", net, x)
    TESTS[str(fy)] = (f"FY{fy % 100:02d} kept: GAAP ${ey[0]:.2f} against net listed one-offs of ${net:.2f} a share (the {fy} items "
                      f"the {REL[[r[0] for r in REL].index(sid)][2]} release lists, the recurring marks and synthetic fuel results left "
                      f"out), ${x:.2f} without them: neither the AAPL FY2002 test nor its mirror is met")

# the FY2007 and FY2008 vintages
for f, sid, fy in (("F2007", F2007, 2007), ("F2008", F2008, 2008)):
    v = vintage(f, sid, fy, [])
    v["normalization"] = v["normalization"].replace(TEST06, "; ".join(TESTS[str(y)] for y in range(2006, fy + 1)))
    V.append(v)
quote(D["F2007"], "The changes between 2007 and 2006; 2006 and 2005; and 2005 and 2004 were primarily due to the impact of the goodwill "
      "impairment charges of $776 million and $1.2 billion in 2006 and 2005, respectively.")
for pr in PRINTS:                       # the Q4 2007 print's normalization note names the tests public by its date
    if "fy_actual" in pr:
        pr["fy_actual"]["normalization_note"] += "; " + TESTS[str(pr["fy"])]

# ── EPS guides: the GAAP EPS ranges (the field) and the adjusted (non-GAAP) operating ranges (display only: they remove recurring
# items), each from the filing that states it in numbers ──
G = []
GUIDES = [  # (sid, acc, doc, file pattern, fy, basis, range, quote)
    ("EX8", "0000950137-07-010496", "Q2 2007 release", "EX-99.1__*.rows.txt", 2007, "GAAP", [3.70, 4.00],
     "Giving consideration to these factors, Exelon estimates GAAP earnings in 2007 will fall in the range of $3.70 to $4.00 per share."),
    ("EX18", "0001193125-07-194434", "8-K of 2007-09-04 (Item 7.01)", "8-K__*.rows.txt", 2007, "GAAP", [3.70, 4.00],
     "GAAP earnings guidance range for 2007 for Exelon of $3.70 to $4.00."),
    ("EX9", "0001193125-07-226431", "Q3 2007 release", "EX-99.1__*.rows.txt", 2007, "GAAP", [3.90, 4.20],
     "Giving consideration to these factors, Exelon estimates GAAP earnings in 2007 will fall in the range of $3.90 to $4.20 per share, "
     "up from $3.70 to $4.00 per share previously."),
    ("EX19", "0001193125-07-267693", "8-K of 2007-12-19 (Item 7.01)", "8-K__*.rows.txt", 2007, "GAAP", [4.05, 4.20],
     "In addition, Exelon revised its 2007 GAAP earnings guidance range to $4.05 to $4.20."),
    ("EX19", "0001193125-07-267693", "8-K of 2007-12-19 (exhibit 99.2)", "EX-99.2__*.rows.txt", 2008, "GAAP", [3.70, 4.10],
     "2008 EPS Guidance (1) Operating EPS: $4.00 - $4.40 GAAP EPS: $3.70 - $4.10"),
    ("EX10", "0001193125-08-010131", "Q4 2007 release", "EX-99.1__*.rows.txt", 2008, "GAAP", [3.70, 4.10],
     "Giving consideration to these factors, Exelon estimates GAAP earnings in 2008 will fall in the range of $3.70 to $4.10 per share."),
    ("EX20", "0001193125-08-048322", "8-K of 2008-03-06 (exhibit 99.1)", "EX-99.1__*.rows.txt", 2008, "GAAP", [3.70, 4.10],
     "2008 EPS Guidance (1) Operating EPS: $4.00 - $4.40 GAAP EPS: $3.70 - $4.10"),
    ("EX21", "0001193125-08-073489", "8-K of 2008-04-02 (Item 7.01)", "8-K__*.rows.txt", 2008, "GAAP", [3.70, 4.10],
     "Exelon will also reaffirm its GAAP earnings guidance range for 2008 at $3.70 to $4.10 per share for Exelon."),
    ("EX11", "0001193125-08-088711", "Q1 2008 release", "EX-99.1__*.rows.txt", 2008, "GAAP", [3.70, 4.10],
     "Giving consideration to these factors, Exelon estimates GAAP earnings in 2008 will fall in the range of $3.70 to $4.10 per share."),
    ("EX12", "0001193125-08-155828", "Q2 2008 release", "EX-99.1__*.rows.txt", 2008, "GAAP", [3.70, 4.10],
     "Giving consideration to these factors, Exelon estimates GAAP earnings in 2008 will likely be in the range of $3.70 to $4.10 per "
     "share."),
    ("EX22", "0001193125-08-189742", "8-K of 2008-09-04 (Item 7.01)", "8-K__*.rows.txt", 2008, "GAAP", [3.90, 4.30],
     "Exelon will also revise its GAAP earnings guidance range for 2008 to $3.90 to $4.30 per share."),
    ("EX13", "0001193125-08-215686", "Q3 2008 release", "EX-99.1__*.rows.txt", 2008, "GAAP", [3.90, 4.30],
     "Giving consideration to these factors, Exelon estimates GAAP earnings in 2008 will likely be in the range of $3.90 to $4.30 per "
     "share, excluding any costs associated with the proposed offer to acquire NRG."),
    # the adjusted (non-GAAP) operating ranges for 2009: the only 2009 ranges in any filing (no GAAP range is given), display only
    ("EX23", "0001193125-08-230768", "8-K of 2008-11-10 (Item 7.01)", "8-K__*.rows.txt", 2009, "adjusted", [4.00, 4.30],
     "During this conference, Exelon will present its 2009 adjusted (non-GAAP) operating earnings guidance of $4.00 to 4.30 per share."),
    ("EX14", "0001193125-09-009376", "Q4 2008 release", "EX-99.1__*.rows.txt", 2009, "adjusted", [4.00, 4.30],
     "Exelon reaffirms its guidance range for 2009 adjusted (non-GAAP) operating earnings of $4.00 to $4.30 per share."),
    ("EX24", "0001193125-09-049218", "8-K of 2009-03-10 (Item 7.01)", "8-K__*.rows.txt", 2009, "adjusted", [4.00, 4.30],
     "will reaffirm its adjusted (non-GAAP) operating earnings guidance range for 2009 at $4.00 to $4.30 per share."),
    ("EX15", "0001193125-09-085216", "Q1 2009 release", "EX-99.1__*.rows.txt", 2009, "adjusted", [4.00, 4.30],
     "Exelon reaffirmed its guidance range for 2009 adjusted (non-GAAP) operating earnings of $4.00 to $4.30 per share."),
    ("EX16", "0001193125-09-154516", "Q2 2009 release", "EX-99.1__*.rows.txt", 2009, "adjusted", [4.00, 4.30],
     "Exelon reaffirmed its guidance range for 2009 adjusted (non-GAAP) operating earnings of $4.00 to $4.30 per share."),
    ("EX17", "0001193125-09-212467", "Q3 2009 release", "EX-99.1__*.rows.txt", 2009, "adjusted", [4.00, 4.10],
     "Exelon narrowed its guidance range for 2009 adjusted (non-GAAP) operating earnings to $4.00 to $4.10 per share from $4.00 to $4.30 "
     "per share."),
]
for gsid, gacc, doc, pat, gfy, basis, rng, q_ in GUIDES:
    if gsid not in SOURCES:
        src(gsid, gacc, f"Exelon {doc}", f"FY{gfy} {basis} EPS guidance ${rng[0]:.2f}-{rng[1]:.2f}")
    G.append({"fy": gfy, "published": SOURCES[gsid]["published"], "source": gsid, "doc": doc, "basis": basis, "eps_guide": rng,
              "quote": quote(path(gacc, pat), q_)})
# each GAAP range's adjusted (non-GAAP) operating companion in the same filing (display only)
ADJ_SHOWN = {("EX8", 2007): [4.00, 4.30], ("EX18", 2007): [4.15, 4.30], ("EX9", 2007): [4.15, 4.30], ("EX19", 2007): [4.15, 4.30],
             ("EX19", 2008): [4.00, 4.40], ("EX10", 2008): [4.00, 4.40], ("EX20", 2008): [4.00, 4.40], ("EX21", 2008): [4.00, 4.40],
             ("EX11", 2008): [4.00, 4.40], ("EX12", 2008): [4.00, 4.40], ("EX22", 2008): [4.15, 4.30], ("EX13", 2008): [4.15, 4.30]}
ADJ_Q = {("EX8", 2007): "guidance range for 2007 of $4.00 to $4.30 per share", ("EX18", 2007): "(the Registrants) to $4.15 to $4.30",
         ("EX9", 2007): "guidance range for 2007 of $4.15 to $4.30 per share",
         ("EX19", 2007): "operating earnings guidance range for 2007 at $4.15 to $4.30 per share for Exelon",
         ("EX19", 2008): "Operating EPS: $4.00 - $4.40", ("EX10", 2008): "guidance range for 2008 of $4.00 to $4.40 per share",
         ("EX20", 2008): "Operating EPS: $4.00 - $4.40", ("EX21", 2008): "2008 at $4.00 to $4.40",
         ("EX11", 2008): "guidance range for 2008 of $4.00 to $4.40 per share",
         ("EX12", 2008): "guidance range for 2008 of $4.00 to $4.40 per share", ("EX22", 2008): "2008 to $4.15 to $4.30 per share",
         ("EX13", 2008): "guidance range of $4.15 to $4.30 per share"}
for g, (gsid, gacc, doc, pat, *_r) in zip(G, GUIDES):
    k = (g["source"], g["fy"])
    if k in ADJ_SHOWN:
        g["adjusted_shown"] = ADJ_SHOWN[k]
        g["adjusted_quote"] = quote(path(gacc, pat), ADJ_Q[k])
G.sort(key=lambda g: (g["published"], int(g["source"][2:])))
GAAP_BASIS = quote(path("0000950137-07-010496", "EX-99.1__*.rows.txt"),
                   "Both Exelon’s operating earnings and GAAP earnings guidance are based on the assumption of normal weather.")
MTM_OUT = quote(path("0000950137-07-010496", "EX-99.1__*.rows.txt"), "mark-to-market adjustments from economic hedging activities")

# ── dividends: the latest declared quarterly rate, from the first filing that states it (the 10-Ks' own sentences are in the vintages) ──
DIV = []
for dsid, dacc, pat, doc, q_, rate in (
        ("EX25", "0001193125-07-226861", "10-Q__*.rows.txt", "Q3 2007 10-Q",
         "On October 23, 2007, Exelon’s board of directors declared a quarterly dividend of $0.44 per share on Exelon’s common stock", 0.44),
        ("EX19", "0001193125-07-267693", "EX-99.1__*.rows.txt", "8-K of 2007-12-19 (exhibit 99.1)",
         "Exelon Corporation today announced that its board of directors has declared a regular first-quarter 2008 dividend of $0.50 per "
         "share on Exelon’s common stock, a 14 percent increase over the dividend for the fourth quarter of 2007.", 0.50),
        ("EX13", "0001193125-08-215686", "EX-99.1__*.rows.txt", "Q3 2008 release",
         "Exelon’s board of directors declared a regular fourth-quarter 2008 dividend of $0.525 per share on Exelon’s common stock, a 5 "
         "percent increase over the dividend for the third quarter of 2008.", 0.525)):
    if dsid not in SOURCES:
        src(dsid, dacc, f"Exelon {doc}", f"the declared quarterly dividend, ${rate}")
    DIV.append({"published": SOURCES[dsid]["published"], "quarterly": rate, "source": dsid,
                "note": f"${rate:.3g} a quarter, ${rate * 4:.2f} a year: '{quote(path(dacc, pat), q_)}' (the {doc})"})

# ── the 2-for-1 stock split of 2004: before every fact a model reads as a per-share level ──
SPLIT_Q = quote(D["F2004"], "On January 27, 2004, the Board of Directors of Exelon approved a 2-for-1 stock split of Exelon’s common stock. "
                "The distribution date was May 5, 2004.")
SPLIT_Q2 = quote(D["F2004"], "The share and per-share amounts have been adjusted for all periods presented to reflect the stock split.")

facts = {
    "_doc": ("Point-in-time fact sheet for EXC retrospectives (retro/build_exc.py): Exelon Corporation (NYSE: EXC). Generated by "
             "retro/generators/exc/gen_exc.py (2008-2009) from the company's filings; do not edit by hand. Every value carries its "
             "source and the source's publication date (EDGAR's acceptance time, ET)."),
    "ticker": "EXC",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "eps_guides": G,
    "eps_guide_basis": ("the GAAP EPS range is the field; the adjusted (non-GAAP) operating outlook excludes '" + MTM_OUT + "', "
                        "which recur, so it is display only; '" + GAAP_BASIS + "' (each release from the Q2 2007 release)"),
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "EXC", "exchange": "NYSE", "published": SOURCES[F2006]["published"], "effective": SOURCES[F2006]["published"],
                  "source": F2006, "note": LISTING + " (the FY2006 10-K's Item 5; also Chicago and Philadelphia, its cover page)"}],
    "rule_t": {},
    "price_basis": ("Yahoo EXC, whose series before the 2000-10-20 merger is PECO Energy's stock and whose two factors are the 2-for-1 "
                    "split of 2004-05-06 (encoded below) and 1402:1000 on 2022-02-02 (after every built date, undone: the close is the "
                    "price as traded)"),
    "splits": [{"effective": "2004-05-06", "ratio": 2.0, "published": SOURCES[F2004]["published"], "source": F2004,
                "note": (f"'{SPLIT_Q}' '{SPLIT_Q2}' (the FY2004 10-K); Yahoo's split date is the first trading day after the "
                         "distribution; every per-share figure a model reads is from a filing after it, so it restates nothing")}],
    "distributions": [],
}
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "EXC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_exc.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["opm_bp"], pr["nuc_pct"], pr["dlv_pct"], pr["eps_q"], pr["eps_q_prior"],
          pr["eps_pct"], pr.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["dividend_annual"], v["groups"])
