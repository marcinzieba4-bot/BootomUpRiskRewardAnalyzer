#!/usr/bin/env python3
"""Generate retro/facts/DTE.json (2008-2009) from DTE Energy's own filings (edgar.py's converted documents).

DTE Energy Company (NYSE: DTE, CIK 936340) is the holding company of The Detroit Edison Company (an electric utility) and Michigan
Consolidated Gas Company (MichCon, a gas utility, from the 2001 MCN Energy merger) with non-utility businesses. Only DTE Energy's
consolidated figures and per-share data are read (each statement is located by its consolidated total, never a subsidiary's). Every raw
figure is read from its own filing's converted rows by label (the row text goes to the verbatim checklist), or, where a segment row
carries adjustment letters, typed once and asserted present in its row in order. Every rate, margin, change and rule-T value is computed,
never typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the
session scratchpad):

    python3 retro/tools/edgar.py index 936340 <dir>
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 1998-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 2006-10-01 --to 2010-03-15 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 936340 <dir> --acc 0000950124-05-000691 0000950124-06-000680 0000950124-04-005324

    python3 -I retro/generators/dte/gen_dte.py --filings <dir> [--out retro/facts/DTE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dte.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the AEP, D, WMB
and EIX pattern), so that each earlier model rebuilds byte for byte.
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
CIK = 936340
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("DTE")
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


def line_at(p, pat, start=0):
    lines = text(p)[1]
    return next(k for k in range(start, len(lines)) if re.search(pat, lines[k]))


def typed_row(p, label, start, *vals):
    """A row whose cells carry adjustment letters: its label and the typed figures, in order, are asserted present; returns them."""
    lines = text(p)[1]
    k = next(k for k in range(start, len(lines)) if lines[k].split("|")[0].strip() == label)
    toks = re.findall(r"[\d,]*\.?\d+", lines[k].split("|", 1)[1])
    got = [float(t.replace(",", "")) for t in toks]          # magnitudes (the reported figures typed here are positive)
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
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round(round((b / a - 1) * 100, 2), 1) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)   # CAT rule
bp = lambda x0, r0, x1, r1: round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources: the 10-Ks (each with its document) ────────────────────────────────────────────────────────────────────────────────
TENK = [("DT1", "0000950124-00-000882", 1999, "10-K405__1.rows.txt"),
        ("DT2", "0000950124-01-001134", 2000, "10-K405__*.rows.txt"),
        ("DT3", "0000950124-02-001121", 2001, "10-K405__*.rows.txt"),
        ("DT4", "0000950124-03-000824", 2002, "10-K__*.rows.txt"),
        ("DT5", "0000950124-04-000639", 2003, "10-K__*.rows.txt"),
        ("DT6", "0000950124-05-001542", 2004, "10-K__*.rows.txt"),
        ("DT7", "0000950124-06-001039", 2005, "10-K__*.rows.txt"),
        ("DT8", "0000950124-07-001240", 2006, "10-K__*.rows.txt"),
        ("DT9", "0000950124-08-001093", 2007, "10-K__*.rows.txt"),
        ("DT10", "0000950152-09-001957", 2008, "10-K__*.rows.txt")]
K, KSID = {}, {}
for sid, acc, fy, pat in TENK:
    sup = {1999: "rule T: 1998's operating margin (the statement of operations: 1997-1999); 1997's diluted shares",
           2000: "rule T: 1999's operating margin (1998-2000); 1998's diluted shares",
           2001: "rule T: 1998's revenue (selected data 1997-2001) and 2000's operating margin (1999-2001); 1997's EPS and revenue; "
                 "1999's diluted shares",
           2002: "rule T: 1999 against 1998 (selected data 1998-2002) and 2001's operating margin; 1998's EPS and revenue; 2001's "
                 "listed merger and restructuring items (the one-off test); 2000's diluted shares",
           2003: "rule T: 2000's revenue and 2002's operating margin; 1999's EPS and revenue; 2001's diluted shares",
           2004: "rule T: 2001's revenue and 2003's operating margin; 2000's EPS and revenue; 2002's diluted shares",
           2005: "rule T: 2002's revenue, 2004's operating margin, Electric Utility net income and electric sales; 2001's EPS and "
                 "revenue; 2003's diluted shares",
           2006: "history vintage FY2006; rule T: 2003-2006 revenue, 2005-2006 operating margin, Electric Utility net income and "
                 "electric sales; the 'why'",
           2007: "history vintage FY2007 (synthetic fuel in discontinued operations from this 10-K); the 'why'",
           2008: "history vintage FY2008; the 'why'"}[fy]
    src(sid, acc, f"DTE Energy FY{fy} 10-K{'405' if fy <= 2001 else ''}", sup)
    K[fy] = path(acc, pat)
    KSID[fy] = sid


def selected(fy):
    """The five-year selected data: revenue, EPS (diluted from continuing operations where the table has the row), dividends."""
    p = K[fy]
    rev, rrev, kr = row(p, r"Operating Revenues", n=5)
    if fy == 2001:
        eps, reps, _ = row(p, r"Diluted Earnings Per Share Before Accounting Change", start=kr, n=5)
    elif fy == 2002:
        eps, reps, _ = row(p, r"Diluted Earnings Per Share", start=line_at(p, r"^Diluted Earnings Per Share \(2\)$", kr), n=5)
    else:
        eps, reps, _ = row(p, r"(Total|Income) from continuing operations", start=line_at(p, r"^Diluted Earnings Per (Common )?Share", kr),
                           n=5)
    dv, rdv, _ = row(p, r"Dividends (D|d)eclared (P|p)er (S|s)hare of (C|c)ommon (S|s)tock", start=kr, n=5)
    return rev, eps, dv, [rrev, reps, rdv]


def statement(fy):
    """The consolidated statement of operations (three years): revenue, operating income, pre-tax income, tax, diluted shares."""
    p = K[fy]
    rev5, _, k5 = row(p, r"Operating Revenues", n=5)
    CHECK[p].remove(_)
    rv, rrv, k = row(p, r"Operating Revenues", n=3, first=rev5[0], start=k5 + 1)
    oi, roi, _ = row(p, r"Operating Income", start=k, n=3)
    if fy >= 2002:
        sh, rsh, _ = row(p, r"Diluted", start=line_at(p, r"^(Weighted )?Average Common Shares( Outstanding)?$", k), n=3)
    else:
        sh, rsh, _ = row(p, r"(Average Common Shares Outstanding|Diluted)", start=k, n=3)
    out = {"rev": rv, "oi": oi, "sh": sh, "rows": [rrv, roi, rsh]}
    if fy >= 2006:
        pt, rpt, _ = row(p, r"Income Before Income Taxes and Minority Interest", start=k, n=3)
        tx, rtx, _ = row(p, r"Income Tax Provision( \(Note \d+\))?", start=k, n=3)
        out.update(pt=pt, tx=tx, rows=out["rows"] + [rpt, rtx])
    return out


# ── rule T over 1997-2006 (the FY2006 10-K is the vintage public on 2008-01-04): each change from the latest filing published by then
# that tabulates both years, as tabulated (seams in, as published: the 2001 MCN Energy merger, the restatements for discontinued
# operations, synthetic fuel in continuing operations throughout) ──
RT = {"elec": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "gwh": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "eps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}
SEL = {fy: selected(fy) for fy in range(2001, 2009)}
STM = {fy: statement(fy) for fy in range(1999, 2009)}
# revenue: the change of year y from the latest 10-K (published by 2008-01-04) whose five-year table holds y-1 and y
for y in range(1998, 2007):
    fy = {1998: 2001, 1999: 2002, 2000: 2003, 2001: 2004, 2002: 2005}.get(y, 2006)
    rev = SEL[fy][0]
    i = fy - y                                                  # the table runs FY, FY-1, ..., FY-4
    RT["revenue"]["raw"][str(y)] = {"source": KSID[fy], "revenue_m": [rev[i + 1], rev[i]], "rows": [SEL[fy][3][0]]}
    RT["revenue"]["values"][str(y)] = pct(rev[i + 1], rev[i])
# the operating margin: the change of year y from the statement of operations of FY y+1 (it holds y-1, y, y+1), FY2006's for 2005-2006
for y in range(1998, 2007):
    fy = min(y + 1, 2006)
    s = STM[fy]
    i = fy - y
    RT["margin"]["raw"][str(y)] = {"source": KSID[fy], "oi_m": [s["oi"][i + 1], s["oi"][i]], "revenue_m": [s["rev"][i + 1], s["rev"][i]],
                                   "rows": s["rows"][:2]}
    RT["margin"]["values"][str(y)] = bp(s["oi"][i + 1], s["rev"][i + 1], s["oi"][i], s["rev"][i])


def mdna_electric(fy):
    """The Electric Utility segment's net income and Detroit Edison's total electric sales and deliveries (three years), from the
    MD&A of the FY2005 and later 10-Ks (the segment, Detroit Edison, is reported as one from the FY2005 10-K)."""
    p = K[fy]
    gw, rgw, _ = row(p, r"Total Electric Sales and Deliveries", n=3)
    kf = line_at(p, r"^Fuel and (P|p)urchased (P|p)ower \|")             # the Electric Utility segment's table (MD&A)
    lines = text(p)[1]
    ke = max(k for k in range(kf) if lines[k].startswith("Operating Revenues |"))
    rv, rrv, _ = row(p, r"Operating Revenues", start=ke, n=3)
    ni, rni, _ = row(p, r"Net Income", start=kf, n=3)
    return {"gwh": gw, "rev": rv, "ni": ni, "rows": [rgw, rrv, rni]}


MDA = {fy: mdna_electric(fy) for fy in (2005, 2006, 2007, 2008)}
for fy in (2006, 2007, 2008):                   # each 10-K's two earlier years equal the previous 10-K's (one segment, one definition)
    assert MDA[fy]["ni"][1:] == MDA[fy - 1]["ni"][:2] and MDA[fy]["gwh"][1:] == MDA[fy - 1]["gwh"][:2], (fy, MDA[fy], MDA[fy - 1])
for y, fy in ((2004, 2005), (2005, 2006), (2006, 2006)):
    i = fy - y
    m = MDA[fy]
    RT["elec"]["raw"][str(y)] = {"source": KSID[fy], "ni_m": [m["ni"][i + 1], m["ni"][i]], "rows": [m["rows"][2]]}
    RT["elec"]["values"][str(y)] = pct(m["ni"][i + 1], m["ni"][i])
    RT["gwh"]["raw"][str(y)] = {"source": KSID[fy], "gwh": [m["gwh"][i + 1], m["gwh"][i]], "rows": [m["rows"][0]]}
    RT["gwh"]["values"][str(y)] = pct(m["gwh"][i + 1], m["gwh"][i])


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


# ── the EPS history: GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it, except where the
# company's operating EPS is on the same basis and every item it excludes is a one-off (2006 on the synthetic-fuel-free basis) ──
def gaap_years(upto):
    """{year: (eps, revenue $M, source, row)} from the latest 10-K published at or before FY `upto`'s that reports each year."""
    out = {}
    for fy in range(2001, upto + 1):
        rev, eps, _, rows = SEL[fy]
        for i, y in enumerate(range(fy, fy - 5, -1)):
            out[y] = (eps[i], rev[i], KSID[fy], rows)
    return out


def shares_years(upto):
    out = {}
    for fy in range(1999, upto + 1):
        s = STM[fy]
        for i, y in enumerate(range(fy, fy - 3, -1)):
            out[y] = (s["sh"][i], KSID[fy], s["rows"][2])
    return out


# 2001's listed one-offs (the FY2002 10-K: 'Merger, restructuring and goodwill amortization' $(204) million against $536 million of
# income before them): under half, so 2001 stays at GAAP (the AAPL FY2002 test is not met; the goodwill amortization in the line recurs)
_m01 = row(K[2002], r"Merger, restructuring and goodwill amortization", n=5)
_n01 = row(K[2002], r"Net Income", n=5, first=632)
assert _m01[0][1] == -204 and _n01[0][1] == 332 and 204 < 332, (_m01, _n01)
ONEOFF_2001 = ("2001 at GAAP: the FY2002 10-K's 'Merger, restructuring and goodwill amortization' line, $(204) million, is under the "
               "year's $332 million of net income (the AAPL FY2002 test is not met; no filing prints the year without only its one-offs)")

# the company's operating EPS on the synthetic-fuel-free basis (the Q4 2007 and Q4 2008 releases)
R07 = "0000950124-08-000750"
R08 = "0000950152-09-001665"
Q07 = quote(path(R07, "EX-99.1__*.rows.txt"),
            "2007 operating earnings excluding synthetic fuel were $2.82 per diluted share compared with $2.89 in 2006.")
Q08 = quote(path(R08, "EX-99.1__*.rows.txt"),
            "2008 operating earnings were $471 million, or $2.90 per diluted share, compared with 2007 operating earnings of $480 million, "
            "or $2.82 per diluted share.")
SYN07 = quote(path(R07, "EX-99.1__*.rows.txt"),
              "As planned, the company classified the synthetic fuel business as a discontinued operation as of Dec. 31, 2007, due to the "
              "expiration of production (or Section 29) tax credits. Therefore, synthetic fuel earnings are excluded from operating earnings.")
OPDEF = quote(path(R08, "EX-99.1__*.rows.txt"),
              "Operating earnings exclude non-recurring items, certain timing-related items and discontinued operations.")
# the Q4 2006 release: 2006's operating EPS with synthetic fuel, and without it (synthetic fuel then in continuing operations)
R06 = "0000950124-07-001117"
Q06 = quote(path(R06, "EX-99.1__*.rows.txt"),
            "Excluding synthetic fuels, 2006 operating earnings were $2.89 per diluted share, above the company’s prior guidance of $2.52 "
            "to $2.63 per diluted share primarily due to better than expected performance at Detroit Edison and Energy Trading.")
Q06B = quote(path(R06, "EX-99.1__*.rows.txt"),
             "Operating results exclude non-recurring items, certain timing-related items and discontinued operations.")

WHY_DIV = ("DTE Energy is a diversified energy company with {fy} {rv} revenues in excess of ${b} billion and {aa} ${a} billion in assets.")
WHY_WX = "Earnings from our utility operations are seasonal and very sensitive to weather."
BUSINESS = ("the holding company of Detroit Edison (an electric utility, 2.2 million customers in southeastern Michigan) and MichCon (a "
            "gas utility, 1.3 million customers in Michigan) with non-utility businesses: gas storage and pipelines, unconventional gas "
            "production, power and industrial projects, energy trading")


def vintage(fy, sid, eps_op, op_sources, published=None):
    """One 10-K vintage: the ten fiscal years to FY, each year's EPS from the latest filing that reports it (the company's operating EPS
    where `eps_op` gives it), revenue from the selected data, diluted shares from the statements; FY's statement, cash flow and MD&A."""
    p = K[fy]
    gy, sy = gaap_years(fy), shares_years(fy)
    years = list(range(fy - 9, fy + 1))
    if 1997 in years:                                       # 1997: the FY2001 10-K (the only filing in hand that reports it)
        r01 = SEL[2001]
        gy[1997] = (r01[1][4], r01[0][4], KSID[2001], r01[3])
    eps = {str(y): (eps_op[y] if y in eps_op else gy[y][0]) for y in years}
    esrc = {str(y): (op_sources[y] if y in eps_op else gy[y][2]) for y in years}
    gaap = {str(y): gy[y][0] for y in years}
    rev = {str(y): round(gy[y][1] / 1000, 3) for y in years}
    rsrc = {str(y): gy[y][2] for y in years}
    shs = {str(y): sy[y][0] for y in years}
    ssrc = {str(y): sy[y][1] for y in years}
    s = STM[fy]
    k0 = line_at(p, r"Consolidated Statements? of Cash Flows?$", line_at(p, r"^Item 8\."))
    ocf, rocf, _ = row(p, r"Net cash from operating activities", start=k0, n=3)
    cu, rcu, _ = row(p, r"Plant and equipment expenditures (–|—) utility", start=k0, n=3)
    cn, rcn, _ = row(p, r"Plant and equipment expenditures (–|—) non-utility", start=k0, n=3)
    rp, rrp, _ = row(p, r"Repurchase of common stock", start=k0, n=3)
    dvp, rdvp, _ = row(p, r"Dividends on common stock( and other)?", start=k0, n=3)
    cash, rcash, _ = row(p, r"Cash and Cash Equivalents at End of (the )?(Period|Year)", start=k0, n=3)
    m = MDA[fy]
    dv = SEL[fy][2]
    vb = {2006: ("2006", "", "9", "approximately", "24"), 2007: ("2007", "operating", "8", "approximately", "24"),
          2008: ("2008", "operating", "9", "over", "24")}[fy]
    why_div = WHY_DIV.format(fy=vb[0], rv=vb[1], b=vb[2], aa=vb[3], a=vb[4]).replace("  ", " ")
    quote(p, why_div)
    quote(p, WHY_WX)
    assert "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    other_now, other_prev = s["rev"][0] - m["rev"][0], s["rev"][1] - m["rev"][1]
    v = {"published": published or SOURCES[sid]["published"],
         "sources": [sid] + sorted({x for x in list(esrc.values()) + list(rsrc.values()) + list(ssrc.values()) if x != sid},
                                   key=lambda x: (x[:2], int(re.sub(r"\D", "", x)))),
         "company": "DTE Energy Company", "exchange": "NYSE", "symbol": "DTE", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
         "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc,
         "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": shs, "shares_sources": ssrc,
         "shares_note": "weighted average diluted shares, millions, from each 10-K's consolidated statement of operations",
         "prev_fy_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_margin_note": f"FY{fy % 100:02d} operating income ${s['oi'][0]:,.0f}M / operating revenues ${s['rev'][0]:,.0f}M",
         "check_pretax_margin": mg(s["pt"][0], s["rev"][0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income taxes and minority interest ${s['pt'][0]:,.0f}M / operating revenues "
                               f"${s['rev'][0]:,.0f}M"),
         "tax_rate": round(s["tx"][0] / s["pt"][0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax provision ${s['tx'][0]:,.0f}M / pre-tax income ${s['pt'][0]:,.0f}M",
         "prev_fy_sales_growth": round((s["rev"][0] / s["rev"][1] - 1) * 100, 1),
         "prev_fy_elec_pct": g1(m["ni"][1], m["ni"][0]), "prev_fy_elec_m": m["ni"][0],
         "prev_fy_gwh_pct": g1(m["gwh"][1], m["gwh"][0]), "prev_fy_gwh": m["gwh"][0],
         "cash_b": round(cash[0] / 1000, 3),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + cu[0] + cn[0]) / 1000, 2),
         "fcf_note": (f"net cash from operating activities ${ocf[0]:,.0f}M less plant and equipment expenditures ${-cu[0]:,.0f}M utility "
                      f"and ${-cn[0]:,.0f}M non-utility"),
         "cash_return_text": (f"dividends on common stock ${-dvp[0]:,.0f}M and repurchases of common stock ${-rp[0]:,.0f}M in {fy} "
                              "(the statement of cash flows)"),
         "dividend_annual": dv[0],
         "dividend_note": f"${dv[0]:.3f} a share declared in {fy} (the FY{fy % 100:02d} 10-K's selected data)".replace(".120 ", ".12 "),
         "groups": [["Electric Utility (Detroit Edison)", round(m["rev"][0] / 1000, 3), round((m["rev"][0] / m["rev"][1] - 1) * 100, 1)],
                    ["Gas Utility, non-utility and other (the rest of the total)", round(other_now / 1000, 3),
                     round((other_now / other_prev - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues: the Electric Utility segment (MD&A) and the rest of the consolidated "
                          "total"),
         "margin_signal_name": "Operating margin change",
         "why": (f"'{why_div}' '{WHY_WX}' (the FY{fy} 10-K's own words; no DTE 10-K of FY2006{'' if fy == 2006 else f'-FY{fy}'} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "rows": [rocf, rcu, rcn, rrp, rdvp, rcash] + s["rows"] + m["rows"] + SEL[fy][3]}
    return v


V = []
# FY2006: synthetic fuel in continuing operations; every year GAAP (the operating figures of 2006 and before remove the synthetic fuel
# oil hedges' marks, timing-related items that recur, and the 'excluding synthetic fuels' figure a business still in continuing
# operations: the ETR 2004/2006 and D 2008 readings)
v06 = vintage(2006, "DT8", {}, {})
v06["normalization"] = ("GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it, synthetic fuel in "
                        "continuing operations as each filing reports it (1997 before the accounting change, the FY2001 10-K); the "
                        f"company's 2006 operating EPS ($3.33 with synthetic fuel, $2.89 without: '{Q06}') is unused, as it removes the "
                        f"synthetic fuel oil hedges' marks, timing-related items ('{Q06B}'), and, without synthetic fuel, a business "
                        f"then in continuing operations; {ONEOFF_2001}")
V.append(v06)
# FY2007: synthetic fuel discontinued; 2006-2007 the company's operating EPS (every item excluded on that basis a one-off)
v07 = vintage(2007, "DT9", {2006: 2.89, 2007: 2.82}, {2006: "DT13", 2007: "DT13"})
v07["normalization"] = ("GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it (2003-2007 without "
                        "synthetic fuel, a discontinued operation from the FY2007 10-K; 1998-2002 with it, as the earlier 10-Ks report "
                        f"them: a seam, as published), except 2006 and 2007 at the company's operating EPS ('{Q07}'; '{SYN07}'), whose "
                        "excluded items on that basis are all one-offs (the Antrim sale, the Barnett and peaker impairments, the Crete "
                        "sale, the Performance Excellence Process costs, regulatory disallowances and reserves); " + ONEOFF_2001)
V.append(v07)
v08 = vintage(2008, "DT10", {2006: 2.89, 2007: 2.82, 2008: 2.90}, {2006: "DT13", 2007: "DT17", 2008: "DT17"})
v08["normalization"] = ("GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it (2003-2008 without "
                        "synthetic fuel; 1999-2002 with it, a seam, as published), except 2006-2008 at the company's operating EPS ('"
                        + Q08 + "'; 2006 from the Q4 2007 release), whose excluded items are all one-offs (the Barnett sales and "
                        "impairments, the Antrim residuals, the Crete true-up, the Performance Excellence Process costs); "
                        + ONEOFF_2001)
V.append(v08)
for v_ in (v07, v08):
    assert v_["eps_gaap"]["2007"] == 4.62, v_["eps_gaap"]
# EPS rule T on the FY2006 history (1998-2006 changes)
H06 = {int(y): e for y, e in v06["eps_normalized"].items()}
for y in range(1998, 2007):
    RT["eps"]["raw"][str(y)] = {"source": v06["eps_sources"][str(y)], "eps": [H06[y - 1], H06[y]]}
    RT["eps"]["values"][str(y)] = pct(H06[y - 1], H06[y])

# ── the earnings releases (the prints) ──────────────────────────────────────────────────────────────────────────────────────────
# (sid, release acc, supplement acc, quarter, fy, q, release label, next print, Electric Utility reported (cur, prior) $M)
REL = [("DT11", "0000950124-07-004240", None, "Q2 2007", 2007, 2, "Aug 13", "Q3 print (early November)", (60, 57)),
       ("DT12", "0000950124-07-005688", None, "Q3 2007", 2007, 3, "Nov 8", "Q4 print (late February)", (107, 141)),
       ("DT13", R07, None, "Q4 2007", 2007, 4, "Feb 21", "Q1 print (early May)", (110, 68)),
       ("DT14", "0000950124-08-002165", None, "Q1 2008", 2008, 1, "Apr 30", "Q2 print (late July)", (41, 40)),
       ("DT15", "0000950152-08-005788", None, "Q2 2008", 2008, 2, "Jul 30", "Q3 print (late October)", (51, 60)),
       ("DT16", "0000950152-08-008356", None, "Q3 2008", 2008, 3, "Oct 29", "Q4 print (late February)", (159, 107)),
       ("DT17", R08, None, "Q4 2008", 2008, 4, "Feb 23", "Q1 print (late April)", (80, 110)),
       ("DT18", "0000950152-09-004359", "0000950152-09-004398", "Q1 2009", 2009, 1, "Apr 29", "Q2 print (late July)", (78, 41)),
       ("DT19", "0000950123-09-027778", "0000950123-09-028051", "Q2 2009", 2009, 2, "Jul 30", "Q3 print (late October)", (79, 51)),
       ("DT20", "0000950123-09-054919", "0000950123-09-055228", "Q3 2009", 2009, 3, "Oct 29", "Q4 print (late February)", (156, 159))]
SUPP = {"DT18": "DT21", "DT19": "DT22", "DT20": "DT23"}
for sid, acc, sacc, qtr, fy, qn, rel, nxt, el in REL:
    src(sid, acc, f"DTE Energy {qtr} earnings release (8-K Item 2.02, exhibit 99.1{', supplement 99.2' if not sacc else ''})",
        f"the {qtr} print and its operating EPS guidance")
    if sacc:
        src(SUPP[sid], sacc, f"DTE Energy {qtr} supplemental financial information (8-K, exhibit 99.1)",
            f"the {qtr} sales analysis (Detroit Edison's electric sales)")
PRINTS, DIV = [], []
for sid, acc, sacc, qtr, fy, qn, rel, nxt, el in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    ps = path(sacc, "EX-99.1__*.rows.txt") if sacc else path(acc, "EX-99.2__*.rows.txt")
    ka = line_at(p, r"^Operating Revenues \|")
    rv, rrv, _ = row(p, r"Operating Revenues", start=ka)
    oi, roi, _ = row(p, r"Operating Income( \(Loss\))?", start=ka)
    kd = line_at(p, r"^Diluted Earnings per Common Share$", ka)
    ep, rep, _ = row(p, r"Income( \(loss\))? from continuing operations", start=kd)
    sh, rsh, _ = row(p, r"Diluted", start=kd)
    dv, rdv, _ = row(p, r"Dividends Declared per Common Share", start=kd)
    kseg = line_at(p, r"^Segment Net Income", ka)
    elv, rel_row = typed_row(p, "Electric Utility", kseg, *el)
    kse = line_at(p, r"^Segment Diluted Earnings Per Share", kseg)
    ni_line = text(p)[1][line_at(p, r"^Net Income \|", kse)]
    opn = [num(c) for c in [c.strip() for c in ni_line.split("|")][1:] if NUMCELL.match(c.strip())]
    assert len(opn) == 6, ni_line
    CHECK.setdefault(p, []).append(ni_line)
    kq = line_at(ps, r"^Sales Analysis (—|–) %s$" % qtr)
    gw, rgw, _ = row(ps, r"TOTAL SALES", start=kq)
    rows = {"revenue": rrv, "op_income": roi, "eps": rep, "shares": rsh, "dividend": rdv, "elec": rel_row, "eps_operating": ni_line,
            "gwh": rgw}
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "elec_m": elv[0], "elec_prior_m": elv[1],
           "gwh": gw[0], "gwh_prior": gw[1], "eps_gaap": ep[0], "eps_gaap_prior": ep[1], "eps_op": opn[2], "eps_op_prior": opn[5],
           "dil_sh_m": sh[0]}
    m, m0 = mg(oi[0], rv[0]), mg(oi[1], rv[1])
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
          "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
          "sales_b": round(rv[0] / 1000, 3), "sales_pct": g1(rv[1], rv[0]),
          "elec_pct": g1(elv[1], elv[0]), "gwh_pct": g1(gw[1], gw[0]),
          "margin": round(oi[0] / rv[0] * 100, 2), "margin_prior": round(oi[1] / rv[1] * 100, 2),
          "margin_bp": round((oi[0] / rv[0] - oi[1] / rv[1]) * 10000, 1),
          "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": g1(ep[1], ep[0]), "eps_basis": "as reported",
          "eps_note": f"diluted EPS from continuing operations {usd(ep[0])} vs {usd(ep[1])} (operating {usd(opn[2])} vs {usd(opn[5])})",
          "diluted_shares_m": sh[0], "next_print": nxt, "source_title": SOURCES[sid]["title"]}
    if sacc:
        pr["supplement"] = SUPP[sid]
        assert SOURCES[SUPP[sid]]["published"] == pr["published"], (qtr, "the supplement is public on the release's date")
    if qn == 4:      # the release's full year, until the 10-K (accepted weeks later)
        ey, rey, _ = row(p, r"Income( \(loss\))? from continuing operations", start=kd)
        kq4 = line_at(ps, r"^Sales Analysis (—|–) (%d|YTD December 31, %d)$" % (fy, fy))
        gy, rgy, _ = row(ps, r"TOTAL SALES", start=kq4)
        k12 = line_at(p, r"^Twelve Months Ended December 31$", kseg)
        ey12, rey12 = typed_row(p, "Electric Utility", k12, *((317, 325) if fy == 2007 else (331, 317)))
        rows.update(fy_gwh=rgy, fy_elec=rey12)
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": 2.82 if fy == 2007 else 2.90, "eps_gaap": ep[2],
             "revenue_usd_b": round(rv[2] / 1000, 3), "diluted_shares_m": sh[2], "sales_growth": round((rv[2] / rv[3] - 1) * 100, 1),
             "margin": mg(oi[2], rv[2]), "margin_note": f"FY{fy % 100:02d} operating income ${oi[2]:,.0f}M / operating revenues "
                                                        f"${rv[2]:,.0f}M (the {qtr} release)",
             "elec_pct": g1(ey12[1], ey12[0]), "elec_m": ey12[0], "gwh_pct": g1(gy[1], gy[0]), "gwh": gy[0],
             "normalization_note": (f"FY{fy % 100:02d} at the company's operating EPS ${2.82 if fy == 2007 else 2.90:.2f} (GAAP "
                                    f"continuing {usd(ep[2])}), revenue ${rv[2]:,.0f}M and {sh[2]:.0f} million diluted shares from "
                                    f"the {qtr} release until the 10-K"),
             "carried_note": f"FY{fy % 100:02d}'s pre-tax margin and tax rate wait for the 10-K",
             "quote": Q07 if fy == 2007 else Q08}
        if fy == 2007:
            a["restates"] = {"eps": {"2006": 2.89}}
            a["restates_note"] = "FY06 at the release's operating EPS without synthetic fuel ($2.89), until the 10-K"
        else:
            a["restates"] = {"revenue_usd_b": {"2007": round(rv[3] / 1000, 3)}}
            a["restates_note"] = f"FY07 revenue ${rv[3]:,.0f}M as the release restates it, until the 10-K"
        pr["fy_actual"] = a
    PRINTS.append(pr)
    DIV.append({"published": pr["published"], "quarterly": dv[0], "source": sid,
                "note": f"${dv[0]:.2f} a quarter, ${dv[0] * 4:.2f} a year: the {qtr} release's dividends declared per common share"})

# ── EPS guides: the operating EPS ranges, and the dated statements that a year's range leaves a business still in continuing operations
# out (synthetic fuel in 2007: the D 'basis_statements' encoding) ──
GUIDE_8K = [("DT24", "0000950124-06-007379", "8-K of 2006-12-07 (Items 7.01, 8.01)", "8-K__*.rows.txt", 2007, [2.60, 2.80],
             "DTE Energy has issued 2007 operating earnings guidance, excluding synthetic fuels, of $2.60 to $2.80 per diluted share",
             "operating EPS excluding synthetic fuels"),
            ("DT25", "0000950124-07-005549", "8-K of 2007-11-02 (Item 7.01)", "EX-99.1__*.rows.txt", 2007, [2.50, 2.65],
             "2007 operating EPS $2.50 - $2.65", "operating EPS excluding synthetic fuels"),
            ("DT26", "0000950124-07-006234", "8-K of 2007-12-14 (Item 7.01)", "EX-99.1__*.rows.txt", 2008, [2.70, 3.10],
             "DTE Energy (NYSE:DTE) today issued 2008 operating earnings guidance of $2.70 to $3.10 per diluted share and reaffirmed 2007 "
             "operating earnings guidance, excluding synthetic fuels, of $2.50 to $2.65 per diluted share.", "operating EPS"),
            ("DT27", "0000950123-09-051164", "8-K of 2009-10-19 (Item 7.01)", "EX-99.1__*.rows.txt", 2009, [3.20, 3.40],
             "DTE Energy officials said at the company’s analyst meeting that 2009 operating earnings per share are expected in the $3.20 "
             "to $3.40 range, up from the previously stated $2.75 to $3.05.", "operating EPS")]
G = []
for gsid, gacc, doc, pat, gfy, rng, q_, basis in GUIDE_8K:
    src(gsid, gacc, f"DTE Energy {doc}", f"FY{gfy} {basis} guidance ${rng[0]:.2f}-{rng[1]:.2f}")
    G.append({"fy": gfy, "published": SOURCES[gsid]["published"], "source": gsid, "doc": doc, "eps_lo": rng[0], "eps_hi": rng[1],
              "display": quote(path(gacc, pat), q_), "basis": basis})
# the 2007-12-14 release reaffirms the FY2007 range too (a guide for 2007 of its own)
G.append({"fy": 2007, "published": SOURCES["DT26"]["published"], "source": "DT26", "doc": "8-K of 2007-12-14 (Item 7.01)",
          "eps_lo": 2.50, "eps_hi": 2.65, "display": G[2]["display"], "basis": "operating EPS excluding synthetic fuels"})
RG = {"DT11": None,
      "DT12": (2007, [2.50, 2.65], "“We are confident that we’ll meet our updated annual operating earnings per share guidance of $2.50 to "
                                   "$2.65 excluding synfuels,” said Anthony F. Earley Jr., DTE Energy chairman and CEO.",
               "operating EPS excluding synthetic fuels"),
      "DT13": (2008, [2.70, 3.10], "DTE Energy reiterated its 2008 operating earnings guidance of $2.70 to $3.10 per diluted share.",
               "operating EPS"),
      "DT14": (2008, [2.80, 3.20], "DETROIT — DTE Energy (NYSE:DTE) is raising its guidance for 2008 operating earnings to $2.80 to $3.20 "
                                   "per diluted share from its previous guidance of $2.70 to $3.10 per diluted share.", "operating EPS"),
      "DT15": (2008, [2.80, 3.20], "DTE Energy reiterated its 2008 operating earnings guidance of $455 million to $520 million, or $2.80 "
                                   "to $3.20 per diluted share.", "operating EPS"),
      "DT16": (2008, [2.80, 3.20], "“DTE Energy is maintaining its 2008 operating earnings guidance of $455 million to $520 million, or "
                                   "$2.80 to $3.20 per diluted share,” said David E. Meador, DTE Energy executive vice president and "
                                   "chief financial officer.", "operating EPS"),
      "DT17": (2009, [2.75, 3.05], "DTE Energy announced 2009 operating earnings guidance of $2.75 to $3.05 per diluted share.",
               "operating EPS"),
      "DT18": (2009, [2.75, 3.05], "DTE Energy reiterated its 2009 operating earnings guidance of $2.75 to $3.05 per diluted share.",
               "operating EPS"),
      "DT19": (2009, [2.75, 3.05], "“DTE Energy’s continuous improvement mindset, coupled with additional one-time cost savings, is keeping "
                                   "us on track to meet our 2009 operating earnings guidance of $2.75 to $3.05 per diluted share,” said "
                                   "David E. Meador, DTE Energy executive vice president and chief financial officer.", "operating EPS"),
      "DT20": (2009, [3.20, 3.40], "As previously announced, the company updated earnings guidance from $2.75 to $3.05 per share to $3.20 "
                                   "to $3.40 per share at its October 19, 2009 Analyst Meeting.", "operating EPS")}
Q2_07 = quote(path(REL[0][1], "EX-99.1__*.rows.txt"),
              "DTE Energy reiterated its 2007 operating earnings guidance, excluding synthetic fuel of $450 million to $485 million. "
              "Synthetic fuel is expected to add operating earnings of $150 million to $215 million in 2007.")
for sid, acc, sacc, qtr, *_ in REL:
    if RG[sid] is None:
        continue
    gfy, rng, q_, basis = RG[sid]
    G.append({"fy": gfy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{qtr} release", "eps_lo": rng[0],
              "eps_hi": rng[1], "display": quote(path(acc, "EX-99.1__*.rows.txt"), q_), "basis": basis})
G.sort(key=lambda g: (g["published"], int(g["source"][2:])))
# a 2007 figure for the year just ended, a one-sided bound (no field)
src("DT28", "0000950137-08-002400", "DTE Energy 8-K of 2008-02-15 (Item 7.01, preliminary 2007 earnings)",
    "a bound on 2007 operating EPS excluding synthetic fuel (no field)")
BOUND07 = quote(path("0000950137-08-002400", "EX-99.1__*.rows.txt"),
                "DETROIT — DTE Energy (NYSE:DTE) today announced that it expects full year 2007 operating earnings of at least $2.70 per "
                "share excluding synthetic fuel, exceeding its previous guidance of $2.50 to $2.65 per share, due to solid performance in "
                "the company’s utility and non-utility businesses.")
BASIS = [{"fy": 2007, "published": SOURCES["DT26"]["published"], "source": "DT26",
          "note": ("each 2007 range is operating earnings guidance 'excluding synthetic fuels' (the 8-K of 2006-12-07, and reaffirmed so "
                   "by the 8-K of 2007-12-14), while synthetic fuel is in continuing operations in every filing of 2007 to that date, so "
                   "the range leaves a business's own results out and is not the company's figure excluding only one-offs (the D "
                   "Peoples and Hope reading); no range including it is published (the Q2 2007 release's components, '" + Q2_07 +
                   "', are summed by no filing: the MSFT segment rule)")}]
quote(path("0000950124-06-007379", "8-K__*.rows.txt"), "excluding synthetic fuels")
quote(path("0000950124-07-006234", "EX-99.1__*.rows.txt"), "excluding synthetic fuels")
NOGAAP = quote(path(R07, "EX-99.1__*.rows.txt"),
               "reported earnings guidance is not provided because it is not possible to provide a reliable forecast of specific line items.")
LISTING = quote(path(REL[0][1], "EX-99.1__*.rows.txt"), "DETROIT — DTE Energy (NYSE:DTE) today reported second quarter 2007 earnings")

facts = {
    "_doc": ("Point-in-time fact sheet for DTE retrospectives (retro/build_dte.py): DTE Energy Company (NYSE: DTE). Generated by "
             "retro/generators/dte/gen_dte.py (2008-2009) from the company's filings; do not edit by hand. Every value carries its source "
             "and the source's publication date (EDGAR's acceptance time, ET)."),
    "ticker": "DTE",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": G,
    "guide_basis": "operating EPS; 'Reconciliations to the comparable 2008 " + NOGAAP + "' (each release, for its year)",
    "basis_statements": BASIS,
    "bounds": [{"fy": 2007, "published": SOURCES["DT28"]["published"], "source": "DT28", "quote": BOUND07,
                "note": "a one-sided bound for the year just ended, excluding synthetic fuel: no field"}],
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "DTE", "exchange": "NYSE", "published": SOURCES["DT11"]["published"], "effective": SOURCES["DT11"]["published"],
                  "source": "DT11", "note": LISTING + " (the Q2 2007 release)"}],
    "rule_t": {},
    "price_basis": ("Yahoo DTE, whose one factor (1175:1000 on 2021-07-01, the DT Midstream spin-off) follows every built date and is "
                    "undone: the close is the price as traded; the builder refuses a date on or after it until it is encoded"),
    "splits": [],
    "distributions": [],
}
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "DTE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_dte.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
