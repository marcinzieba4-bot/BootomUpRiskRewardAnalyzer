#!/usr/bin/env python3
"""Extend retro/facts/MDT.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_mdt.py: each raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own filing;
the row or sentence goes to the verbatim checklist; every rate, margin and change is computed. Downloads (outside the repo):

    python3 retro/tools/edgar.py index 64670 <dir>
    python3 retro/tools/edgar.py fetch 64670 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A

    python3 -I retro/generators/mdt/gen_mdt_2010.py <dir> [--check]    # -> retro/facts/MDT.json, <dir>/checklist_mdt_2010.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_mdt_2010.json

The script loads the sheet on disk, drops what a later generator or an earlier run of this one added (everything published after
2009-12-31) and requires the rest to be the sheet of gen_mdt.py, by its digest. --check compares instead of writing. What the range reads
and decides is in retro/README.md, "MDT 2010-2013".
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("filings")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, CIK = "2009-12-31", "2013-12-31", 64670
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MDT")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
OUT = os.path.join(REPO, "retro", "facts", "MDT.json")
BASE_SHA = "d39cb644e1081026f521a8db5ec7d3bcd0fe2f547b2df7afcb199a7aa7e9b8ad"      # the 2008-2009 sheet of gen_mdt.py, without its _doc


# ── the 2008-2009 sheet, every fact unchanged ────────────────────────────────────────────────────────────────────────────────
def base_of(sheet):
    b = copy.deepcopy(sheet)
    b.pop("_doc")
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= START}
    for k in ("splits", "listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events"):
        b[k] = [x for x in b[k] if x.get("published", "") <= START]
    return b


digest = lambda b: hashlib.sha256(json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
with open(OUT, encoding="utf-8") as fh:
    BASE = base_of(json.load(fh))
assert digest(BASE) == BASE_SHA, "the 2008-2009 facts differ from gen_mdt.py's sheet"
SOURCES = {}


def path(acc, pat):
    """The converted rows of an HTML exhibit, or the plain text of an exhibit filed as text."""
    hits = glob.glob(os.path.join(SP, "*", acc, pat + "*.rows.txt")) or glob.glob(os.path.join(SP, "*", acc, pat + "*"))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:160])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[,$%\s)]", "", t)
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    return -float(t[1:]) if t.startswith("(") else float(t)


NUM = re.compile(r"\(?\$?\s*\(?-?\d[\d,]*\.?\d*\s*\)?%?|\(?\$?\s*\(?\.\d+\)?%?|—|–|--")


def cells(line, plain):
    """[label, number text, ...] of a table row: '|' cells of a converted row (footnote marks dropped), or the columns of a text table."""
    if plain:
        m = re.match(r"^\s*(.*?)(?:\.{2,}|\s{2,}|\s(?=\$))\s*(.*)$", line)
        if not m:
            return [line.strip()]
        return [m.group(1).strip()] + [x.group(0) for x in NUM.finditer(m.group(2).replace("*", ""))]
    out = [c.strip() for c in line.split("|")]
    out = [out[0]] + [c for c in out[1:] if c and not re.fullmatch(r"\)?\s*(\([a-z0-9]\))?\s*", c)]
    return out


def row(p, label, anchor=None, after=None, n=None, pct=True):
    """The first row at or after the line matching `anchor` (then `after`) whose label matches and whose other cells are numbers."""
    plain = not p.endswith(".rows.txt")
    lines, i = text(p)[1], 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cs = cells(lines[k], plain)
        if len(cs) > 1 and re.fullmatch(label, cs[0]) and all(re.fullmatch(r"[\s$(),.\d%—–-]+", c) for c in cs[1:]) and (not n or len(cs) - 1 >= n) and \
                (pct or "%" not in lines[k]):
            CHECK.setdefault(p, []).append(lines[k].strip())
            return [num(c) for c in cs[1:]], re.sub(r"\s+", " ", lines[k].strip())
    raise AssertionError((p, label, anchor, after))


def pub(acc):
    """The date a filing counts from: EDGAR's acceptance time in ET; at or after 16:00, the next trading day; a filing for which EDGAR
    gives a date only counts from that day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) == (0, 0):
        return r[0], f"filed {r[0]} (EDGAR gives the filing date only)"
    if t.hour >= 16:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert day <= CUT
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert day > START
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Medtronic, Inc. {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
margin = lambda cost, s: round((s - cost) / s * 100, 2)
F = lambda y: f"FY{y % 100:02d}"
clean = lambda s: re.sub(r"\s+", " ", s)

# ── the filings, numbered by date ────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q3 FY10": "0000950123-10-015500", "Q4 FY10": "0000950123-10-052626", "Q1 FY11": "0000950123-10-080125", "Q2 FY11": "0000950123-10-108025",
       "Q3 FY11": "0000950123-11-016212", "Q4 FY11": "0000950123-11-053296", "Q1 FY12": "0001193125-11-229158", "Q2 FY12": "0001193125-11-319177",
       "Q3 FY12": "0001193125-12-069114", "Q4 FY12": "0001193125-12-242614", "Q1 FY13": "0001193125-12-362631", "Q2 FY13": "0001193125-12-476461",
       "Q3 FY13": "0001193125-13-064004", "Q4 FY13": "0001193125-13-228761", "Q1 FY14": "0000064670-13-000009", "Q2 FY14": "0000064670-13-000021"}
TK = {2010: "0000897101-10-001328", 2011: "0000897101-11-001132", 2012: "0000897101-12-001054", 2013: "0000064670-13-000006"}
FD = "0001193125-13-004922"                                   # the 8-K of 2013-01-07 (Item 7.01)
IDS = {acc: f"MD{29 + i}" for i, acc in enumerate(sorted([*REL.values(), *TK.values(), FD], key=lambda a: ROWS[a][1]))}
GUIDED = {"Q4 FY10", "Q1 FY11", "Q2 FY11", "Q1 FY12", "Q2 FY12", "Q4 FY12", "Q2 FY13", "Q3 FY13", "Q4 FY13", "Q1 FY14", "Q2 FY14"}
DIVNEW = {"Q1 FY11": 0.225, "Q1 FY12": 0.2425, "Q1 FY13": 0.26, "Q1 FY14": 0.28}
RP, SID = {}, {}
for q, acc in REL.items():
    RP[q] = path(acc, "EX-99")
    SID[q] = src(IDS[acc], acc, f"8-K (Item 2.02): {q} earnings release, exhibit 99",
                 f"{q} print: net sales, cost, currency effect, cardiac rhythm revenue, diluted EPS as reported and without the listed charges" +
                 ("; the EPS range and constant-currency revenue outlook" if q in GUIDED else "; the EPS range" if q != "Q4 FY11" else "") +
                 ("; the dividend declared" if q in DIVNEW else "") +
                 ("; fiscal 2011 recast without Physio-Control" if q == "Q3 FY12" else ""))
D, K10 = {}, {}
for y, acc in TK.items():
    K10[y] = path(acc, "10-K__")
    D[y] = path(acc, "EX-13__") if y < 2012 else K10[y]       # the annual report is exhibit 13 to fiscal 2011, inside the 10-K after
    SID[y] = src(IDS[acc], acc, f"FY{y} 10-K" + (", exhibit 13 (annual report)" if y < 2012 else ""), f"history vintage fiscal {y}")
SID["FD"] = src(IDS[FD], FD, "8-K (Item 7.01): release of January 7, 2013, exhibit 99.1", "the FY13 EPS range")
SOURCES = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
pub_of = lambda sid: SOURCES[sid]["published"]

# ── a year's diluted EPS, as reported and without the listed charges, from its Q4 release's reconciliation ───────────────────


def recon(q, year=False):
    """([this, prior] as reported, [this, prior] without the charges, the items of this period, the rows)."""
    p, L = RP[q], text(RP[q])[1]
    i = [k for k, l in enumerate(L) if re.match(r"Diluted EPS, as reported", l)][-1 if year else 0]
    j = next(k for k in range(i, len(L)) if re.match(r"Non-GAAP diluted EPS", L[k]))
    head = " ".join(L[i - 6:i])
    assert re.search(r"Twelve months|Fiscal year" if year else r"Three months", head), (q, head)
    vals = lambda l: [num(x) for x in re.findall(r"(?<![\d.$])\(?\d+\.\d\d", l)[:2]]
    CHECK.setdefault(p, []).extend([L[i], L[j]])
    items = []
    for l in L[i + 1:j]:
        cs = cells(l, False)
        first = cs[1] if len(cs) > 1 else "-"
        if num(first):
            items.append(cs[0])
    return vals(L[i]), vals(L[j]), items, [clean(x) for x in L[i:j + 1]]


Q4 = {2010: "Q4 FY10", 2011: "Q4 FY11", 2012: "Q4 FY12", 2013: "Q4 FY13"}
RY = {y: recon(q, True) for y, q in Q4.items()}
assert [RY[y][0] for y in RY] == [[2.79, 1.84], [2.86, 2.79], [3.41, 2.86], [3.37, 3.41]], RY
assert [RY[y][1] for y in RY] == [[3.22, 2.92], [3.37, 3.22], [3.46, 3.37], [3.75, 3.46]], RY


# ── five-year tables, share counts, cash flows, business lines ───────────────────────────────────────────────────────────────
def five(y):
    out = {y - k: {} for k in range(5)}
    for key, lab in (("sales", r"Net sales"), ("cost", r"Cost of products sold"),
                     ("pretax", r"Earnings (from continuing operations )?before income taxes"), ("tax", r"Provision for income taxes"),
                     ("eps", r"Diluted earnings|Diluted - Net earnings")):
        v, _ = row(D[y], lab, r"^Operating Results for the Fiscal Year")
        assert len(v) == 5, (y, key, v)
        for k, x in enumerate(v):
            out[y - k][key] = x
    return out


I6 = {y: five(y) for y in TK}
SH = {}
for y in TK:
    v, _ = row(D[y], r"Diluted( weighted average shares outstanding)?", r"^Consolidated Statements of Earnings$",
               r"(?i)weighted average shares outstanding", n=3)
    assert len(v) == 3 and all(1000 < x < 1150 for x in v), (y, v)
    SH[y] = {y - k: x for k, x in enumerate(v)}
LINES = {2010: ["CARDIAC RHYTHM DISEASE MANAGEMENT", "SPINAL", "CARDIOVASCULAR", "NEUROMODULATION", "DIABETES", "SURGICAL TECHNOLOGIES",
                "PHYSIO-CONTROL"]}
LINES[2011] = LINES[2010]
LINES[2012] = LINES[2010][:-1]
LINES[2013] = ["CARDIAC RHYTHM DISEASE MANAGEMENT", "CORONARY", "STRUCTURAL HEART", "ENDOVASCULAR", "SPINE", "NEUROMODULATION", "DIABETES",
               "SURGICAL TECHNOLOGIES"]
NAMES = {"CARDIAC RHYTHM DISEASE MANAGEMENT": "Cardiac Rhythm", "CARDIOVASCULAR": "CardioVascular"}
name = lambda s: NAMES.get(s, s.title())


def lines(y):
    out = []
    for s in LINES[y]:
        v, _ = row(D[y], re.escape(s), r"^(?i:net sales) \| (?i:net sales)")
        out.append([name(s), round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in out) - I6[y][y]["sales"] / 1000) < 0.0025, (y, out)
    return out


# ── the history vintages: four 10-Ks, and the release that recasts fiscal 2011 ───────────────────────────────────────────────
WHY = {2010: "Medtronic is the global leader in medical technology — alleviating pain, restoring health and extending life for millions of people around the world.",
       2011: "Medtronic is the global leader in medical technology — alleviating pain, restoring health, and extending life for millions of people around the world."}
WHY[2012] = WHY[2011]
WHY[2013] = WHY[2011].replace("—", "-")
RISK = {2010: "We may experience decreasing prices for the goods and services we offer due to pricing pressure experienced by our customers from managed care "
              "organizations and other third-party payors",
        2011: "We may experience decreasing prices for our goods and services due to pricing pressure experienced by our customers from managed care "
              "organizations and other third-party payors"}
RISK[2012] = RISK[2013] = RISK[2011].replace("payors", "payers")
DIVK = {2010: ("The regular quarterly cash dividend was 20.50 cents per share for fiscal year 2010", 0.205),
        2011: ("Cash dividends declared and paid totaled 22.50 cents per share for each quarter of fiscal year 2011", 0.225),
        2012: ("Cash dividends declared and paid totaled 24.25 cents per share for each quarter of fiscal year 2012", 0.2425),
        2013: ("Cash dividends declared and paid totaled 26.00 cents per share for each quarter of fiscal year 2013", 0.26)}
BUY = {2010: ("During fiscal years 2010 and 2009, we repurchased approximately 27.0 million shares and 16.5 million shares", "27.0"),
       2011: ("During fiscal years 2011 and 2010, we repurchased approximately 30.1 million shares and 27.0 million shares", "30.1"),
       2012: ("During fiscal years 2012 and 2011, we repurchased approximately 37.3 million shares and 30.1 million shares", "37.3"),
       2013: ("During fiscal years 2013 and 2012, we repurchased approximately 31.2 million and 37.3 million shares", "31.2")}
FXQ = {2010: ("Foreign currency translation had a favorable impact of $113 million on net sales when compared to the prior fiscal year.", 113),
       2011: ("Foreign currency translation had a favorable impact of $12 million on net sales when compared to the prior fiscal year.", 12),
       2012: ("Foreign currency translation had a favorable impact of $273 million on net sales when compared to the prior fiscal year.", 273),
       2013: ("Foreign currency translation had an unfavorable impact of $328 million on net sales when compared to the prior fiscal year.", -328)}
ENDS = {2010: "2010-04-30", 2011: "2011-04-29", 2012: "2012-04-27", 2013: "2013-04-26"}
quote(D[2010], "Fiscal year 2010 was a 53-week year, resulting in a favorable impact on our net sales compared to the prior fiscal year.")
quote(D[2013], "The Company’s fiscal years 2013, 2012, and 2011 ended on April 26, 2013, April 27, 2012, and April 29, 2011, respectively")
quote(D[2010], "in fiscal 2010 the Company retrospectively changed the manner in which it accounts for certain convertible debt instruments")
EPSNOTE = {2001: "FY01 $1.05", 2002: "FY02 $1.21", 2003: "FY03 $1.40", 2004: "FY04 $1.63", 2005: "FY05 $1.86", 2006: "FY06 $2.21", 2007: "FY07 $2.41",
           2008: "FY08 $2.60"}
FROM = {2001: "the FY2002 10-K's figure excluding non-recurring charges", 2002: "the FY2002 10-K's figure excluding non-recurring charges",
        2003: "the Q4 release of its year", 2004: "the Q4 release of its year", 2005: "the Q4 FY06 release", 2006: "the Q4 FY06 release",
        2007: "the Q4 FY08 release", 2008: "the Q4 FY09 release"}
V9 = BASE["history_vintages"][-1]
assert V9["fy_label"] == "FY09"
EPSV = {int(y): (v, V9["eps_sources"][y], V9["eps_published"][y]) for y, v in V9["eps_normalized"].items()}


def normal(fy):
    """The basis note of one vintage: which filing gives each year, in words that stop at the vintage's year."""
    groups = {}
    for y in range(fy - 9, 2009):
        groups.setdefault(FROM[y], []).append(EPSNOTE[y])
    parts = [f"{', '.join(v)} {k}" for k, v in groups.items()]
    for y in range(2009, fy + 1):
        q = Q4[min(y + 1, fy)] if y < fy else Q4[fy]
        parts.append(f"{F(y)} ${EPSV[y][0]:.2f} the {q} release (${I6[fy][y]['eps']:.2f} as reported in the FY{fy} 10-K)")
    return ("diluted EPS at the company's figure without the charges and gains each filing lists (special, restructuring, certain litigation, "
            "acquisition-related and in-process research and development items) and, from FY09's figure on, without the non-cash interest that the "
            "standard adopted in fiscal 2010 adds on convertible debt; earlier years were reported before that standard, so the history is on one basis: " + "; ".join(parts))


VINT, REV, SHARES = [], {int(y): (v, None) for y, v in V9["revenue_usd_b"].items()}, {int(y): (v, V9["shares_published"][y], None) for y, v in V9["diluted_shares_m"].items()}
OLDREP = {int(y): v for y, v in V9["eps_reported"].items()}
OLDEND = {int(y): v for y, v in V9["fiscal_year_ends"].items()}
OLDEND.update(ENDS)
for fy in TK:
    s, yrs = SID[fy], range(fy - 9, fy + 1)
    EPSV[fy] = (RY[fy][1][0], SID[Q4[fy]], pub_of(SID[Q4[fy]]))
    EPSV[fy - 1] = (RY[fy][1][1], SID[Q4[fy]], pub_of(SID[Q4[fy]]))
    for y in I6[fy]:
        REV[y], OLDREP[y] = (round(I6[fy][y]["sales"] / 1000, 4), s), I6[fy][y]["eps"]
    for y, x in SH[fy].items():
        SHARES[y] = (x, pub_of(s), s)
    cur, prev = I6[fy][fy], I6[fy][fy - 1]
    for k in (WHY[fy], RISK[fy]):
        quote(K10[fy], k)
    dq, bq, fq = quote(D[fy], DIVK[fy][0]), quote(D[fy], BUY[fy][0]), quote(D[fy], FXQ[fy][0])
    for t in (text(K10[fy])[0], text(D[fy])[0]):
        assert "cyclical" not in t.lower() and not re.search(r"(?i)\bcloud", t), fy
    quote(K10[fy], "Common stock, par value $0.10 per share | New York Stock Exchange, Inc.")
    ocf, _ = row(D[fy], r"Net cash provided by operating activities")
    cap, _ = row(D[fy], r"Additions to property, plant,? and equipment", r"^Net cash provided by operating activities")
    ocf, cap = ocf[0], -cap[0]
    assert ocf > 3000 and 300 < cap < 800, (fy, ocf, cap)
    old = {EPSV[y][1] for y in yrs} | {REV[y][1] for y in yrs if REV[y][1]} | {SHARES[y][2] for y in yrs if SHARES[y][2]}
    tk_old = lambda n: f"MD{n - 1997}"                                    # MD1-MD12 are the 10-Ks of fiscal 1998-2009
    old |= {tk_old(y + 4) for y in yrs if REV[y][1] is None} | {tk_old(y + 2) for y in yrs if SHARES[y][2] is None}
    v = {
        "fy_label": F(fy), "published": pub_of(s), "source": s, "sources": sorted(old | {s}, key=lambda x: int(x[2:])),
        "company": "Medtronic, Inc.", "exchange": "NYSE",
        "business_line": "Medical devices: cardiac rhythm disease management, spinal, cardiovascular, neurological, diabetes and surgical products",
        "eps_normalized": {str(y): EPSV[y][0] for y in yrs}, "eps_reported": {str(y): OLDREP[y] for y in yrs},
        "eps_published": {str(y): EPSV[y][2] for y in yrs}, "eps_sources": {str(y): EPSV[y][1] for y in yrs},
        "revenue_usd_b": {str(y): REV[y][0] for y in yrs},
        "diluted_shares_m": {str(y): SHARES[y][0] for y in yrs}, "shares_published": {str(y): SHARES[y][1] for y in yrs},
        "fiscal_year_ends": {str(y): OLDEND[y] for y in yrs},
        "normalization": normal(fy),
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of products sold, on net sales, as reported ({s})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} earnings {'from continuing operations ' if fy >= 2012 else ''}before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4), "tax_note": f"{F(fy)} provision on earnings before income taxes ({s})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]),
        "prev_fy_cc_growth": pct1(prev["sales"], cur["sales"] - FXQ[fy][1]),
        "prev_fy_cc_note": f"{F(fy)} net sales less the currency effect the 10-K states: '{fq}'",
        "dividend_annual": round(DIVK[fy][1] * 4, 4), "dividend_note": f"four times the quarterly rate of fiscal {fy}: '{dq}' ({s})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": f"{BUY[fy][1]} million shares repurchased in fiscal {fy}", "groups": lines(fy),
        "groups_basis": f"FY{fy} net sales by {'operating segment' if fy == 2010 else 'business'}",
        "why": f"'{WHY[fy]}' ({s}); the risk factors name pricing: '{RISK[fy]}'; the word cyclical does not occur in the FY{fy} 10-K.",
        "pe_window_start": None}
    if fy >= 2012:
        v["cloud_note"] = f"the FY{fy} 10-K does not name cloud computing"
    VINT.append(v)

# the Q3 FY12 release recasts fiscal 2011 without Physio-Control: a vintage of its own day (net sales, cost, margin and business lines)
p, h11 = RP["Q3 FY12"], VINT[1]
SCH = r"^CONDENSED CONSOLIDATED EARNINGS FROM CONTINUING OPERATIONS BEFORE INCOME TAXES"
S11 = {k: row(p, lab, SCH)[0] for k, lab in (("sales", r"Net sales"), ("cost", r"Cost of products sold"),
                                              ("pretax", r"Earnings from continuing operations before income taxes"))}
assert all(len(x) == 9 for x in S11.values()), S11
sal, cst, ptx = (S11[k][4] for k in ("sales", "cost", "pretax"))
assert (sal, cst, ptx) == tuple(I6[2012][2011][k] for k in ("sales", "cost", "pretax"))       # the next 10-K agrees
g11 = [g for g in h11["groups"] if g[0] != "Physio-Control"]
for g, lab in zip(g11, LINES[2011]):
    x, _ = row(p, re.escape(lab), r"^REPORTED REVENUE")
    assert round(x[4] / 1000, 4) == g[1], (lab, x, g)
assert abs(sum(g[1] for g in g11) - sal / 1000) < 0.0025
dr = row(p, r"Cash dividends declared per common share")
assert dr[0][0] == 0.2425
s = SID["Q3 FY12"]
VINT.insert(2, {**copy.deepcopy(h11), "published": pub_of(s), "source": s, "sources": h11["sources"] + [s],
                "revenue_usd_b": {**h11["revenue_usd_b"], "2011": round(sal / 1000, 4)},
                "normalization": h11["normalization"],
                "prev_fy_gross_margin": margin(cst, sal),
                "prev_fy_gross_margin_note": f"FY11 net sales less cost of products sold, on net sales, continuing operations, recast without Physio-Control ({s})",
                "prev_fy_pretax_margin": round(ptx / sal * 100, 2),
                "prev_fy_pretax_margin_note": f"FY11 earnings from continuing operations before income taxes on net sales, as recast (charges in; {s})",
                "dividend_annual": 0.97, "dividend_note": f"$0.2425 a quarter ({s}): '{dr[1]}'",
                "groups": g11, "groups_basis": "FY2011 net sales by business, without Physio-Control"})

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
ITEM = [(r"Special charges", "special charges"), (r"Restructuring charges", "restructuring charges"), (r"Certain litigation", "certain litigation charges"),
        (r"IPR&D and certain acquisition", "in-process research and development and certain acquisition-related items"),
        (r"(Certain a|A)cquisition-related", "acquisition-related items"), (r"Physio-Control divestiture", "items of the Physio-Control divestiture"),
        (r"Impact of .*convertible debt", "the non-cash interest that the accounting rules add on convertible debt"),
        (r"Executive separation", "executive separation costs")]


def note(items, rep):
    names = [next(n for pat, n in ITEM if re.match(pat, x)) for x in items]
    if len(names) == 1:
        t = names[0]
    else:
        t = ", ".join(names[:-1]) + " and " + names[-1]
    return f"non-GAAP diluted EPS, without {t} (${rep:.2f} as reported)"


quote(RP["Q1 FY11"], "The first quarter of fiscal year 2011 contained 13 weeks, one less week than the first quarter of fiscal year 2010.")
quote(RP["Q1 FY11"], "Medtronic believes that by reducing last year’s revenue by approximately $200 million and net earnings by approximately $56 million "
                     "better reflects the impact to net earnings ($0.05 per share)")
quote(RP["Q1 FY11"], "an increase of 2 percent after adjusting for a $21 million unfavorable foreign currency impact and approximately "
                     "$200 million of revenue benefit for the extra week")
EXTRA = {"Q1 FY11": "; a quarter of 13 weeks against 14: the release puts the year-ago extra week at about $200 million of net sales and $0.05 a share, "
                    "and growth without it and currency at 2%",
         "Q3 FY12": "; net sales and cost leave out Physio-Control in both quarters, and its income stays in this EPS"}
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
PRINTS = []
for q in REL:
    sid, acc, p = SID[q], REL[q], RP[q]
    qn, fy = int(q[1]), 2000 + int(q[5:])
    ST = r"CONSOLIDATED STATEMENTS? OF EARNINGS"
    s, rs = row(p, r"Net sales", ST)
    c, rc = row(p, r"Cost of products sold", ST)
    comp, rcomp = row(p, r"COMPARABLE OPERATIONS ?(\(1\))?", r"^REPORTED REVENUE")
    crdm, rcrdm = row(p, r"CARDIAC RHYTHM DISEASE MANAGEMENT", r"^REPORTED REVENUE")
    tot, rtot = row(p, r"TOTAL( CONTINUING OPERATIONS)?", r"^REPORTED REVENUE")
    assert len(comp) == len(crdm) == len(tot) == 10, (q, comp, crdm, tot)
    assert (tot[4 + qn], tot[qn - 1]) == (s[0], s[1]), (q, tot, s)
    fxr = [l for l in text(p)[1] if re.match(r"Total \|", l)][0]           # the growth table's own currency effect
    fxd = abs(s[0] - comp[4 + qn])
    if q == "Q3 FY10":                                          # that table gives percentages only; the text gives the dollars
        assert f"${fxd:.0f} million" in text(p)[0], (q, fxd)
    else:
        assert any(abs(num(x) - fxd) <= 1 for x in re.sub(r"[()]", "", fxr).split(" | ")[3:]), (q, fxr, fxd)
    sh, rsh = row(p, r"Diluted( weighted average shares outstanding)?", ST, r"(?i)diluted weighted average shares|weighted average shares outstanding:?$|^Weighted average")
    rep, adj, items, rr = recon(q)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid}
    day, when = pub(acc)
    released = re.search(r"MINNEAPOLIS\s*[—–-]+\s*([A-Z][a-z]+\.? \d{1,2}, \d{4})", text(p)[0]).group(1)
    call = re.search(r"(?:at (\d(?::\d\d)? [ap]\.m\.),? (?:E[SD]T|Eastern(?: Time)?))", text(p)[0]).group(1)
    assert "before the open" in when, (q, when)
    n = note(items, rep[0])
    pr.update(published=day, release_time=when, release=f"released {released} before the open (webcast {call} ET)",
              raw={"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "comparable_m": comp[4 + qn], "crdm_m": crdm[4 + qn],
                   "crdm_prior_m": crdm[qn - 1], "eps_q": adj[0], "eps_q_prior": adj[1], "eps_reported": rep[0], "eps_reported_prior": rep[1],
                   "dil_sh_m": sh[0]},
              rows=[rs, rc, rcomp, rcrdm, rr[-1], rsh], next_print=f"{nxt(q)} print", note=n + EXTRA.get(q, ""))
    if qn == 4:
        cont = "from continuing operations " if fy >= 2012 else ""
        pt, rpt = row(p, rf"Earnings {cont}before income taxes", ST)
        tx, rtx = row(p, r"Provision for income taxes", ST)
        ra, ad, _, rows = RY[fy]
        pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": ad[0], "revenue_usd_b": round(s[2] / 1000, 4), "diluted_shares_m": sh[2],
            "gross_margin": margin(c[2], s[2]), "pretax_margin": round(pt[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{F(fy)} earnings {cont}before income taxes on net sales, as reported (charges in)",
            "tax_rate": round(tx[2] / pt[2], 4), "tax_note": f"{F(fy)} provision on earnings before income taxes",
            "sales_growth": pct1(s[3], s[2]), "cc_growth": pct1(s[3], comp[9]),
            "normalization_note": f"{F(fy)} the {q} release's non-GAAP diluted EPS ${ad[0]:.2f}, without the charges and gains it lists and the "
                                  f"non-cash interest on convertible debt (${ra[0]:.2f} as reported)", "rows": [rpt, rtx] + rows}
        x = I6[fy][fy]                                                         # the 10-K that follows agrees with the release
        assert (s[2], c[2], pt[2], tx[2]) == (x["sales"], x["cost"], x["pretax"], x["tax"]) and sh[2] == SH[fy][fy], (q, s, x)
        assert ra[0] == x["eps"]
    PRINTS.append(pr)
ALL = BASE["prints"] + PRINTS
SEAM = {"Q3 FY12", "Q4 FY12", "Q1 FY13", "Q2 FY13"}            # year-ago columns recast without Physio-Control
for i, p in enumerate(PRINTS):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=pct1(r["rev_prior_m"], r["comparable_m"]),
             crdm_pct=pct1(r["crdm_prior_m"], r["crdm_m"]), gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=pct1(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
    o = ALL[len(BASE["prints"]) + i - 4]                         # each year-ago column is that quarter's own release
    assert o["quarter"][:2] == p["quarter"][:2] and o["fy"] == p["fy"] - 1
    for a, b in (("rev_prior_m", "rev_m"), ("cost_prior_m", "cost_m"), ("crdm_prior_m", "crdm_m"), ("eps_q_prior", "eps_q")):
        if r[a] != o["raw"][b]:
            assert p["quarter"] in SEAM and a in ("rev_prior_m", "cost_prior_m"), (p["quarter"], a, r[a], o["raw"][b])
            k = {"Q3 FY12": 2, "Q4 FY12": 3, "Q1 FY13": 5, "Q2 FY13": 6}[p["quarter"]]     # the Q3 FY12 release's quarterly schedule
            assert r[a] == S11["sales" if a[0] == "r" else "cost"][k], (p["quarter"], a)

# ── guides in numbers ────────────────────────────────────────────────────────────────────────────────────────────────────────
CONV = "diluted EPS without unusual charges or gains and the non-cash interest that the accounting rules add on convertible debt"
PLAIN = "diluted EPS without unusual charges or gains"
B1 = "Earnings per share guidance excludes any unusual charges or gains that might occur during the fiscal year"
B2 = "EPS guidance excludes any unusual charges or gains that might occur during the fiscal year"
FY = lambda y: f"full year {F(y)}"
H2 = lambda y: f"second half of {F(y)}"
GD = [("Q3 FY10", 2010, [3.20, 3.22], "The company raised the lower end of fiscal year 2010 EPS guidance to a range of $3.20 to $3.22", CONV,
       "all earnings per share ranges exclude any unusual charges or gains that might occur during the fiscal year", None, None, None),
      ("Q4 FY10", 2011, [3.45, 3.55], "The company expects diluted EPS in the range of $3.45 to $3.55", CONV, B1,
       [5, 8], "For fiscal year 2011, the company expects revenue growth in the range of 5 to 8 percent on a constant currency basis.", FY(2011)),
      ("Q1 FY11", 2011, [3.40, 3.48], "The company expects diluted earnings per share in the range of $3.40 to $3.48", CONV, B1,
       [2, 5], "the company expects revenue growth in the range of 2 to 5 percent on a constant currency basis.", FY(2011)),
      ("Q2 FY11", 2011, [3.38, 3.44], "the company expects diluted earnings per share in the range of $3.38 to $3.44", CONV, B1,
       [2, 4], "the company expects revenue growth in the range of 2 to 4 percent on a constant currency basis.", H2(2011)),
      ("Q3 FY11", 2011, [3.38, 3.40], "the company now expects fiscal year 2011 diluted earnings per share in the range of $3.38 to $3.40", CONV, B1, None, None, None),
      ("Q1 FY12", 2012, [3.43, 3.50], "The Company continues to expect diluted EPS in the range of $3.43 to $3.50", CONV, B2,
       [1, 3], "The Company continues to expect revenue growth in the range of 1 to 3 percent on a constant currency basis.", FY(2012)),
      ("Q2 FY12", 2012, [3.43, 3.50], "the Company continues to expect diluted EPS in the range of $3.43 to $3.50", CONV, B2,
       [1, 3], "the Company expects revenue growth from continuing operations to remain in the range of 1 to 3 percent on a constant currency basis.", H2(2012)),
      ("Q3 FY12", 2012, [3.44, 3.47], "tightened its fiscal year 2012 diluted earnings per share guidance range to $3.44 to $3.47", CONV, B2, None, None, None),
      ("Q4 FY12", 2013, [3.62, 3.70], "The company expects fiscal year 2013 diluted EPS in the range of $3.62 to $3.70", CONV, B1,
       [2, 4], "The company expects fiscal year 2013 revenue growth in the range of 2 to 4 percent on a constant currency basis.", FY(2013)),
      ("Q1 FY13", 2013, [3.62, 3.70], "The Company reiterated its fiscal year 2013 diluted EPS guidance range of $3.62 to $3.70", CONV, B1, None, None, None),
      ("Q2 FY13", 2013, [3.62, 3.70], "the Company continues to expect diluted EPS in the range of $3.62 to $3.70", CONV, B1,
       [3, 4], "For fiscal year 2013, the Company expects revenue growth in the range of 3 to 4 percent on a constant currency basis", FY(2013)),
      ("FD", 2013, [3.66, 3.70], "The Company tightened its fiscal 2013 diluted EPS guidance range to $3.66 to $3.70 from the previously stated range of $3.62 to $3.70.",
       CONV, B1, None, None, None),
      ("Q3 FY13", 2013, [3.66, 3.70], "the Company continues to expect diluted EPS in the range of $3.66 to $3.70", CONV, B1,
       [3, 4], "the Company continues to expect full-year revenue growth in the range of 3 to 4 percent on a constant currency basis.", FY(2013)),
      ("Q4 FY13", 2014, [3.80, 3.85], "and diluted EPS in the range of $3.80 to $3.85", PLAIN, B1,
       [3, 4], "the Company expects full-year revenue growth in the range of 3 to 4 percent on a constant currency basis", FY(2014)),
      ("Q1 FY14", 2014, [3.80, 3.85], "and diluted EPS in the range of $3.80 to $3.85", PLAIN, "and any unusual charges or gains that might occur during the fiscal year",
       [3, 4], "the company continues to expect full-year revenue growth in the range of 3 to 4 percent on a constant currency basis", FY(2014)),
      ("Q2 FY14", 2014, [3.80, 3.85], "and diluted EPS in the range of $3.80 to $3.85", PLAIN, "and any unusual charges or gains that might occur during the fiscal year",
       [3, 4], "the Company continues to expect full-year revenue growth in the range of 3 to 4 percent on a constant currency basis", FY(2014))]
quote(RP["Q2 FY11"], "For the second half of fiscal year 2011"), quote(RP["Q2 FY12"], "For the second half of fiscal year 2012")
FDP = path(FD, "EX-99")
guides = []
for q, fy, e, eq, en, bq, r, rq, per in GD:
    p = FDP if q == "FD" else RP[q]
    g = {"fy": fy, "published": pub_of(SID[q]), "source": SID[q], "doc": "release of January 7, 2013" if q == "FD" else f"{q} release", "eps_guide": e,
         "eps_guide_note": en, "eps_quote": quote(p, eq), "eps_basis_quote": quote(p, bq)}
    assert ("convertible debt" in text(p)[0][text(p)[0].index(bq):][:600]) == (en == CONV), (q, "the convertible-debt interest in the basis sentence")
    if r:
        g.update(rev_guide_cc=r, rev_quote=quote(p, rq), rev_period=per)
    guides.append(g)
assert not re.search(r"(?i)(EPS|earnings per share) guidance|revenue outlook", text(RP["Q4 FY11"])[0])       # that release gives no outlook

# ── dividends: each new quarterly rate from the first filing that states it as declared ──────────────────────────────────────
dividends = []
for q, rate in DIVNEW.items():
    v, r = row(RP[q], r"Cash dividends declared per common share")
    assert v[0] == rate, (q, v)
    dividends.append({"published": pub_of(SID[q]), "source": SID[q], "quarterly": rate, "quote": r, "note": "the quarter's dividend, as printed"})

facts = {"_doc": "Medtronic, Inc. (NYSE: MDT, CIK 64670): dated facts for the 2008-2013 retrospective, generated by retro/generators/mdt/gen_mdt.py and "
                 "gen_mdt_2010.py from the company's own filings; every value carries its source and the source's publication date (EDGAR acceptance "
                 "time). Read by retro/build_mdt.py."}
for k, v in BASE.items():
    facts[k] = v
facts["sources"] = {**BASE["sources"], **SOURCES}
for k, v in (("history_vintages", VINT), ("prints", PRINTS), ("guides", guides), ("dividends", dividends)):
    facts[k] = BASE[k] + v
    assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
assert digest(base_of(facts)) == BASE_SHA
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
if A.check:
    same = open(OUT, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
with open(os.path.join(SP, "checklist_mdt_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{OUT}: {len(SOURCES)} new sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(guides)} guides; checklist {sum(map(len, CHECK.values()))} strings")
for v in VINT:
    print(v["published"], v["fy_label"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_gross_margin"],
          v["prev_fy_pretax_margin"], v["tax_rate"], v["prev_fy_cc_growth"], sep="\n   ")
for p in PRINTS:
    print({k: p[k] for k in ("quarter", "published", "sales_pct", "cc_pct", "crdm_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_pct", "release", "note")})
