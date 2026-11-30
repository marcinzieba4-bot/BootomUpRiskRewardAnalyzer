#!/usr/bin/env python3
"""Extend retro/facts/NFLX.json with 2014-2017 (the facts public from 2014-01-01 to 2017-12-31) from Netflix, Inc.'s own filings.

The 2008-2013 sheet (gen_nflx.py, then gen_nflx_1013.py) is the base: every earlier source, print, guide, vintage, split, debt fact,
the guidance-policy list and the rule-T block are asserted unchanged, and this script only appends (one split record, the
seven-for-one split of 2015, joins the 2004 one). As before, every raw figure is read from its labelled row of a named table in its own
filing (the row text is kept in the fact and written to the verbatim checklist), every column by the position its header gives (the
header asserted), every rate, margin and change computed, and every quoted sentence asserted word for word in its own filing. Only
filings accepted on or before 2017-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1065280 <dir>
    python3 retro/tools/edgar.py fetch 1065280 <dir> --from 2002-01-01 --to 2018-02-05 --forms 8-K 8-K/A 10-K 10-Q 424B4

    python3 -I retro/generators/nflx/gen_nflx.py --filings <dir> --out <s>/b0809.json        # the 2008-2009 sheet
    python3 -I retro/generators/nflx/gen_nflx_1013.py --filings <dir> --base <s>/b0809.json --out <s>/b1013.json
    python3 -I retro/generators/nflx/gen_nflx_1417.py --filings <dir> --base <s>/b1013.json [--out retro/facts/NFLX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_nflx_1417.json

(The 2018 filings of the fetch are listed only; nothing after 2017-12-31 is read.)
"""
import argparse
import copy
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
_ap.add_argument("--base")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1065280
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("NFLX")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
YSPLITS = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v
           for v in chart.get("events", {}).get("splits", {}).values()}
BASE_PATH = A.base or os.path.join(REPO, "retro", "facts", "NFLX.json")
with open(BASE_PATH, encoding="utf-8") as fh:
    BASE = json.load(fh)
BASE0 = copy.deepcopy(BASE)
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?[\d,]*\.?\d+%?\)?%?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted filing whose first cell matches `label` (a regex), at or after the first line matching `anchor`
    (and then `after`), whose other cells are numbers (n of them, if given); returns (numbers, the row's text, line index)."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0) or day not in TDAYS:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    assert sid not in BASE["sources"] and sid not in SOURCES
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q4 2013": ("0001065280-14-000003", "NF50"), "Q1 2014": ("0001065280-14-000009", "NF53"),
       "Q2 2014": ("0001065280-14-000018", "NF54"), "Q3 2014": ("0001065280-14-000024", "NF55"),
       "Q4 2014": ("0001065280-15-000003", "NF56"), "Q1 2015": ("0001065280-15-000014", "NF59"),
       "Q2 2015": ("0001065280-15-000029", "NF61"), "Q3 2015": ("0001065280-15-000035", "NF62"),
       "Q4 2015": ("0001065280-16-000044", "NF63"), "Q1 2016": ("0001065280-16-000051", "NF65"),
       "Q2 2016": ("0001065280-16-000069", "NF66"), "Q3 2016": ("0001065280-16-000076", "NF67"),
       "Q4 2016": ("0001628280-17-000276", "NF69"), "Q1 2017": ("0001628280-17-003667", "NF71"),
       "Q2 2017": ("0001065280-17-000041", "NF73"), "Q3 2017": ("0001065280-17-000172", "NF75")}
for qq, (acc, sid) in REL.items():
    assert "2.02" in ROWS[acc][5], qq
    src(sid, acc, f"Netflix {qq} letter to shareholders (8-K, exhibit 99.1)",
        f"{qq} print: statements of operations, balance sheet, cash flows and segment information; the summary table and its forecast "
        "column for the next quarter")
TENK = {"F2013": ("0001065280-14-000006", "NF51"), "F2014": ("0001065280-15-000006", "NF57"),
        "F2015": ("0001065280-16-000047", "NF64"), "F2016": ("0001628280-17-000496", "NF70")}
for f, (acc, sid) in TENK.items():
    src(sid, acc, f"Netflix FY{f[1:]} 10-K", f"history vintage FY{f[1:]} (Item 6 and the statements); the 'why'")
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
D = {f: path(acc, "10-K__*.rows.txt") for f, (acc, _) in TENK.items()}

# ── the summary table at the head of each letter: the five quarters and the next quarter's forecast column ──────────────────────
QLAB = lambda qq: f"Q{qq[1]}'{qq[-2:]}"          # 'Q1 2014' -> "Q1'14" (the table's labels, spaces removed)


def summary(qq):
    """The letter's summary table: {block: {row label: values}}, its header's column labels (spaces removed) and the raw lines."""
    p = R[qq]
    lines = text(p)[1]
    i = next(j for j, ln in enumerate(lines) if ln.startswith("(in millions except per share data"))
    hdr = [c.replace(" ", "") for c in lines[i].split(" | ")[1:]]
    CHECK.setdefault(p, []).append(lines[i])
    out, raw, blk = {}, {}, None
    for ln in lines[i + 1:]:
        if " | " not in ln:
            if ln.endswith(":"):
                blk = ln[:-1]
                out[blk], raw[blk] = {}, {}
                continue
            break
        cells = [c.strip() for c in ln.split(" | ")]
        lab = cells[0].rstrip("*")
        vals = []
        for c in cells[1:]:            # the 2017 tables split a negative percentage over two cells: '(16.0 | )%'
            if c == ")%" and vals:
                continue
            vals.append(c)
        raw[blk][lab] = ln
        out[blk][lab] = vals
    return out, hdr, raw


def cell(qq, blk, lab, col):
    """One number of the summary table: block `blk` (regex), row `lab` (regex), column label `col`; the row added to the checklist."""
    t, hdr, raw = summary(qq)
    b = next(k for k in t if re.fullmatch(blk, k))
    lb = next(k for k in t[b] if re.fullmatch(lab, k))
    j = hdr.index(col)
    CHECK.setdefault(R[qq], []).append(raw[b][lb])
    return num(t[b][lb][j]), raw[b][lb]


# ── the prints ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
# quarter: (fy, q, period_end, the statement's header line after 'Three Months Ended ...')
PR = {
    "Q4 2013": (2013, 4, "2013-12-31", "December 31, 2013 | September 30, 2013 | December 31,2012 (1) | December 31, 2013 | December 31,2012 (1)"),
    "Q1 2014": (2014, 1, "2014-03-31", "March 31, 2014 | December 31, 2013 (1) | March 31, 2013 (1)"),
    "Q2 2014": (2014, 2, "2014-06-30", "June 30, 2014 | March 31, 2014 | June 30, 2013 (1) | June 30, 2014 | June 30, 2013 (1)"),
    "Q3 2014": (2014, 3, "2014-09-30", "September 30, 2014 | June 30, 2014 | September 30, 2013 (1) | September 30, 2014 | September 30, 2013 (1)"),
    "Q4 2014": (2014, 4, "2014-12-31", "December 31, 2014 | September 30, 2014 | December 31, 2013 (1) | December 31, 2014 | December 31, 2013 (1)"),
    "Q1 2015": (2015, 1, "2015-03-31", "March 31, 2015 | December 31, 2014 | March 31, 2014"),
    "Q2 2015": (2015, 2, "2015-06-30", "June 30, 2015 | March 31, 2015 | June 30, 2014 | June 30, 2015 | June 30, 2014"),
    "Q3 2015": (2015, 3, "2015-09-30", "September 30, 2015 | June 30, 2015 | September 30, 2014 | September 30, 2015 | September 30, 2014"),
    "Q4 2015": (2015, 4, "2015-12-31", "December 31, 2015 | September 30, 2015 | December 31, 2014 | December 31, 2015 | December 31, 2014"),
    "Q1 2016": (2016, 1, "2016-03-31", "March 31, 2016 | December 31, 2015 | March 31, 2015"),
    "Q2 2016": (2016, 2, "2016-06-30", "June 30, 2016 | March 31, 2016 | June 30, 2015 | June 30, 2016 | June 30, 2015"),
    "Q3 2016": (2016, 3, "2016-09-30", "September 30, 2016 | June 30, 2016 | September 30, 2015 | September 30, 2016 | September 30, 2015"),
    "Q4 2016": (2016, 4, "2016-12-31", "December 31, 2016 | September 30, 2016 | December 31, 2015 | December 31, 2016 | December 31, 2015"),
    "Q1 2017": (2017, 1, "2017-03-31", "March 31, 2017 | December 31, 2016 | March 31, 2016"),
    "Q2 2017": (2017, 2, "2017-06-30", "June 30, 2017 | March 31, 2017 | June 30, 2016 | June 30, 2017 | June 30, 2016"),
    "Q3 2017": (2017, 3, "2017-09-30", "September 30, 2017 | June 30, 2017 | September 30, 2016 | September 30, 2017 | September 30, 2016"),
}
QS = list(PR)
NEXT = {q: (QS[i + 1] if i + 1 < len(QS) else "Q4 2017") for i, q in enumerate(QS)}
NEXT = {q: f"{n} print ({['April', 'July', 'October', 'January'][int(n[1]) - 1]})" for q, n in NEXT.items()}
STMT = r"^Consolidated Statements of Operations$"
YA = lambda qq: f"Q{qq[1]} {int(qq[3:]) - 1}"
SPLIT_EFF = "2015-07-15"
SUBS_NONE = ("no consolidated subscriber count in the Q4 2013 letter (n/r): its summary table and segment information give the domestic "
             "and international streaming members and the DVD members, and no total is stated, none derived")
SUBS_BASIS = ("global streaming members at the quarter end: the '{lab}' row of the letter's summary table under 'Total Streaming', "
              "against the year-ago quarter's column of the same table (the company's own count, which the FY2013 10-K's selected data "
              "calls 'Total consolidated streaming members'; DVD-only members are outside it)")
CHURN_NR = ("churn and subscriber acquisition cost: not reported from Q1 2012 (n/r: 'in 2012, we will cease providing gross subscriber "
            "additions, subscriber acquisition costs, and churn', the Q4 2010 letter)")


def nongaap(qq):
    t = text(R[qq])[0]
    if "Non-GAAP net income reconciliation" in t and qq in ("Q4 2014", "Q4 2015"):
        v, r, _ = row(R[qq], "Diluted", anchor=r"^Non-GAAP net income reconciliation", n=None)
        return (f"the letter's non-GAAP net income excludes a release of tax accruals, a one-off (non-GAAP diluted EPS ${v[0]:.2f}, "
                "display only: the year's EPS is GAAP, as no filing prints the year without it and the item is a fraction of the year's "
                "net income); GAAP is used for the quarter as for the year")
    ms = re.findall(r"non-\W{0,2}GAAP financial measures? of ([^.]*?)\. ", t)
    assert ms, qq
    return f"the letter's non-GAAP measures are {ms[0].replace(chr(173), '')}, no EPS; GAAP is used"


def statement(qq):
    p = R[qq]
    fy, q, pe, hdr = PR[qq]
    lines = text(p)[1]
    i0 = next(j for j, ln in enumerate(lines) if re.search(STMT, ln))
    j = next(j for j in range(i0, len(lines)) if lines[j].startswith("Three Months Ended"))
    CHECK.setdefault(p, []).append(lines[j + 1])
    assert lines[j + 1] == hdr, (qq, lines[j + 1], hdr)
    get = lambda lab, **kw: row(p, lab, start=i0, **kw)[:2]
    s = {"rev": get("Revenues"), "cor": get("Cost of revenues"), "oi": get("Operating income"),
         "pti": get("Income before income taxes"),
         "tax": get(r"Provision for income taxes|Provision \(benefit\) for income taxes|\(Benefit\) provision for income taxes|"
                    r"Provision for \(benefit from\)( for)? income taxes"),
         "eps": get("Diluted", after=r"^Earnings per share"), "shares": get("Diluted", after=r"^Weighted[- ]average (number of )?(common )?shares"),
         "cash": get("Cash and cash equivalents", anchor=r"Consolidated Balance Sheets"),
         "sti": get("Short-term investments", anchor=r"Consolidated Balance Sheets")}
    assert "Repurchases of common stock" not in text(p)[0], qq       # no repurchase in 2013-2017
    return s


PRINTS = []
for qq, (fy, q, pe, hdr) in PR.items():
    acc, sid = REL[qq]
    pubd, when = pub(acc)
    s = statement(qq)
    c, pq, ya = 0, 1, 2
    v = lambda k, i: s[k][0][i]
    raw = {"sales_k": v("rev", c), "sales_prior_k": v("rev", ya), "sales_prev_q_k": v("rev", pq),
           "gross_profit_k": v("rev", c) - v("cor", c), "gross_profit_prior_k": v("rev", ya) - v("cor", ya),
           "op_income_k": v("oi", c), "op_income_prior_k": v("oi", ya), "pretax_k": v("pti", c),
           "subs_k": None, "subs_prior_k": None, "churn_pct": None, "churn_prior_pct": None, "sac_usd": None, "sac_prior_usd": None,
           "cash_k": s["cash"][0][0], "sti_k": s["sti"][0][0],
           "cost_of_revenues_k": v("cor", c), "cost_of_revenues_prior_k": v("cor", ya)}
    subs_rows = []
    if qq != "Q4 2013":            # the summary table's global streaming members, from the Q1 2014 letter
        m1, r1 = cell(qq, r"Total Streaming", r"Total Members(hips)?", QLAB(qq))
        m0, _ = cell(qq, r"Total Streaming", r"Total Members(hips)?", QLAB(YA(qq)))
        raw["subs_k"], raw["subs_prior_k"] = round(m1 * 1000, 1), round(m0 * 1000, 1)
        subs_rows = [r1]
    else:
        assert "Total Streaming" not in summary(qq)[0], qq
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    has = raw["subs_k"] is not None
    pd_ = dt.date.fromisoformat(pubd)
    basis = "post-split (the seven-for-one split of 2015-07-15)" if pubd >= SPLIT_EFF else "pre-split"
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{dt.date.fromisoformat(ROWS[acc][0]):%b %d}",
          "release_time": (f"after the close on {pd_ - dt.timedelta(days=1 if pd_.weekday() else 3):%b %d}: 8-K {when.split(',')[0]}; "
                           f"public before the open of the next trading day {pubd}"),
          "period_end": pe, "raw": raw,
          "rows": {**{k: s[k][1] for k in s}, **({"subs": subs_rows[0]} if subs_rows else {})},
          "header": [hdr],
          "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(raw["sales_prior_k"], raw["sales_k"]),
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]),
          "subs_m": round(raw["subs_k"] / 1000, 3) if has else None,
          "subs_pct": pct1(raw["subs_prior_k"], raw["subs_k"]) if has else None,
          "churn_pct": None, "churn_bp": None, "sac_usd": None, "sac_pct": None,
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": round((gm - gm0) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1),
          "eps_q": v("eps", c), "eps_q_prior": v("eps", ya), "diluted_shares_m": round(v("shares", c) / 1000, 3),
          "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "sales_note": (f"revenues ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before (the statement of operations)"),
          "subs_note": ((f"global streaming members {raw['subs_k'] / 1000:.2f}M at the quarter end vs {raw['subs_prior_k'] / 1000:.2f}M a year "
                         f"earlier ({SUBS_BASIS.format(lab=subs_rows[0].split(' | ')[0])})") if has else SUBS_NONE) + "; " + CHURN_NR,
          "eps_note": f"GAAP diluted EPS ${v('eps', c):.2f} vs ${v('eps', ya):.2f}, {basis}; " + nongaap(qq),
          "shares_note": f"diluted shares {v('shares', c) / 1000:,.1f}M, {basis}",
          "next_print": NEXT[qq],
          "gross_margin_note": ("gross margin: revenues less cost of revenues (the statement prints cost of revenues in one line and no "
                                "gross profit row, as from Q4 2012)")}
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the letter until the 10-K
        a = lambda k: s[k][0][3]
        a0 = lambda k: s[k][0][4]
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1e6, 6),
            "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"FY{fy % 100:02d} ${a('eps'):.2f} from the {qq} letter (GAAP diluted EPS, twelve months, {basis})",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"FY{fy % 100:02d} operating income ${a('oi') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} letter)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${a('pti') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} letter)",
            "gross_margin": round((a("rev") - a("cor")) / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "sub_growth": pr["subs_pct"], "tax_rate": round(a("tax") / a("pti"), 3),
            "tax_note": f"FY{fy % 100:02d} income taxes ${a('tax') / 1000:,.1f}M / pre-tax ${a('pti') / 1000:,.1f}M",
            "rows": [s[k][1] for k in ("rev", "cor", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)

# ── guides: the next quarter's forecast column, and the letters' words on the year ────────────────────────────────────────────
OLD_PRINTS = {p["quarter"]: p for p in BASE["prints"]}
ALL_PRINTS = {**OLD_PRINTS, **{p["quarter"]: p for p in PRINTS}}
GUIDES = []
for rel in QS:
    gq = NEXT[rel].split(" print")[0]
    t, hdr, raw = summary(rel)
    fc = QLAB(gq) + "Forecast"
    assert hdr[-1] == fc, (rel, hdr)
    j = len(hdr) - 1
    pubd, sid = pub(REL[rel][0])[0], REL[rel][1]
    ni_lab = next(k for b in t for k in t[b] if re.fullmatch(r"Net Income", k))
    tot = next(b for b in t if b.lower().startswith("total (including dvd)"))
    eps_lab = next(k for k in t[tot] if re.fullmatch(r"(Diluted )?EPS", k))
    disp = (f"{gq} forecast: net income ${num(t[tot][ni_lab][j]):,.0f}M, diluted EPS ${num(t[tot][eps_lab][j]):.2f} "
            f"({'post' if pubd >= SPLIT_EFF else 'pre'}-split; the quarter's EPS, display only)")
    for lab in (ni_lab, eps_lab):
        CHECK.setdefault(R[rel], []).append(raw[tot][lab])
    if "Revenue" in t[tot] and len(t[tot]["Revenue"]) == len(hdr):
        # (from the Q1 2017 letter) the consolidated revenue forecast, a point, against the year-ago quarter's revenues
        lv = num(t[tot]["Revenue"][j])
        CHECK.setdefault(R[rel], []).append(raw[tot]["Revenue"])
        yq = YA(gq)
        p0 = ALL_PRINTS[yq]
        prior_m = round(p0["raw"]["sales_k"] / 1000, 3)
        GUIDES.append({"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": f"{rel} letter", "quarter": gq, "level_stated": True,
                       "level_m": [lv, lv], "prior_label": yq, "prior_sales_m": prior_m, "prior_source": p0["source"],
                       "prior_row": p0["rows"]["rev"], "yoy_pct": [round((lv / prior_m - 1) * 100 + 0.0, 1)] * 2,
                       "quote": f"Total (Including DVD): Revenue {t[tot]['Revenue'][j]} in the {fc.replace('Forecast', ' Forecast')} column",
                       "display": disp,
                       "note": ("the letter's internal forecast, a point (a one-value guide, the PYPL rule): 'This is our raw internal "
                                "best-guess forecast, so we should land above it sometimes and below it sometimes.' (the Q4 2013 letter)")})
        continue
    assert "Revenue" not in t[tot] or len(t[tot]["Revenue"]) == len(hdr) - 1, rel        # no forecast in the consolidated row
    segs = []
    if "Total Streaming" in t:
        segs.append(("total streaming", num(t["Total Streaming"]["Revenue"][j]), raw["Total Streaming"]["Revenue"]))
    for b in t:
        if b in ("Domestic", "Domestic Streaming", "US Streaming", "International", "International Streaming"):
            segs.append((b.lower().replace("us ", "US "), num(t[b]["Revenue"][j]), raw[b]["Revenue"]))
    assert segs, rel
    lines = [x[2] for x in segs]
    for ln in lines:
        CHECK.setdefault(R[rel], []).append(ln)
    head = (f"total streaming revenue ${segs[0][1]:,.0f}M (" + ", ".join(f"{n} ${v:,.0f}M" for n, v, _ in segs[1:]) + ")"
            if segs[0][0] == "total streaming" else ", ".join(f"{n} revenue ${v:,.0f}M" for n, v, _ in segs))
    GUIDES.append({"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": f"{rel} letter", "quarter": gq,
                   "segments_only": True, "segment_lines": lines,
                   "quote": f"the forecast column gives {head}; no consolidated revenue forecast (the DVD segment's revenue is not forecast)",
                   "display": disp,
                   "note": ("streaming segments only: no consolidated revenue forecast is stated and none is derived (the MSFT segment "
                            "rule), so the latest quarter's revenue growth stands in")})
# the internal-forecast policy (the Q4 2013 letter), beside the Q4 2010 letter's
POLICY = [{"published": pub(REL["Q4 2013"][0])[0], "source": REL["Q4 2013"][1], "doc": "the Q4 2013 letter",
           "quote": quote(R["Q4 2013"], "Starting this quarter we are providing you our internal forecast numbers for the quarter in the "
                                        "table at the beginning of this letter.")}]
quote(R["Q4 2013"], "This is our raw internal best-guess forecast, so we should land above it sometimes and below it sometimes.")
# the letters' words on the fiscal year: no EPS, revenue or consolidated margin range; words and bounds give no field; the FY2017
# operating margin target is a company-wide margin in numbers: method r2's guided step (the FY2010 target rule)
YW = [("Q4 2014", 2015, "Because of our international expansion plans for 2015, we expect full year operating income for 2015 to be lower "
                        "than full year 2014.", None),
      ("Q1 2015", 2015, "As we’ve said, our plan is to run around break-even globally through 2016, and to then deliver material global "
                        "profits in 2017 and beyond.", None),
      ("Q2 2015", 2015, "We remain committed to running around break-even globally on a net income basis through 2016, and to then deliver "
                        "material global profits in 2017 and beyond.", None),
      ("Q3 2015", 2015, "Our plan remains to run around break-even through 2016 and to deliver material profits thereafter.", None),
      ("Q4 2015", 2016, "Our global availability sets us up for continued growth for many years and we continue to expect material global "
                        "profits beginning in 2017.", None),
      ("Q2 2016", 2016, "We continue to expect to run around break-even on a net income basis in 2016 and to generate material profits in "
                        "2017 and beyond.", None),
      ("Q3 2016", 2016, "As discussed, for the balance of 2016, we will continue to operate around break even, and then start generating "
                        "material global profits in 2017 and beyond, by marching up operating margins steadily for many years.", None),
      ("Q4 2016", 2017, "We’ve been around a 4% annual operating margin for the past two years, and we are targeting about 7% for the full "
                        "year 2017 based on current F/X rates.", 7.0),
      ("Q1 2017", 2017, "We forecast operating margin at 4.4% in Q2, placing us on track to reach our 7% target for the full year.", 7.0),
      ("Q2 2017", 2017, "Through the first half of 2017, our operating margin was 7.1%, putting us on track for our full year target of 7%, "
                        "which we plan on growing in 2018 and beyond.", 7.0),
      ("Q3 2017", 2017, "Operating income nearly doubled year-over-year to $209 million with our Q3 global operating margin of 7.0% putting "
                        "us right on track to achieve our full year target of 7%.", 7.0)]
for rel, fy, s, om in YW:
    s = quote(R[rel], s)
    g = {"fy": fy, "published": pub(REL[rel][0])[0], "source": REL[rel][1], "doc": f"{rel} letter"}
    if om is None:
        g["display"] = (f"words, no field: '{s}' (no numeric FY{fy} EPS, net income or operating income figure: 'around break-even' and "
                        "'lower than' give none, and a guided break-even would have no P/E either, so the last full year's EPS stands)")
    else:
        g["op_margin_guide"] = om
        g["op_margin_quote"] = s + f" ({rel} letter)"
        g["display"] = "no FY2017 EPS or revenue range; the operating margin target in numbers"
    if rel == "Q3 2017":
        g["display"] += ("; revenue words, a bound with no field: '" + quote(R[rel], "We are growing nicely across the world and are on "
                         "track to exceed $11 billion in revenue in 2017.") + "'")
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], g.get("quarter") or ""))

# ── the split ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
SPLIT_ACC = "0001065280-15-000027"
src("NF60", SPLIT_ACC, "Netflix 8-K of 2015-06-23 (Item 8.01): the seven-for-one stock split", "the 2015 split (per-share basis)")
assert SPLIT_EFF in YSPLITS and (YSPLITS[SPLIT_EFF]["numerator"], YSPLITS[SPLIT_EFF]["denominator"]) == (7, 1), YSPLITS
SPLIT = {"published": SOURCES["NF60"]["published"], "source": "NF60", "effective": SPLIT_EFF, "ratio": 7, "label": "seven-for-one",
         "quote": quote(path(SPLIT_ACC, "EX-99.1*.rows.txt"), "Netflix stock will begin trading regular way at the post-split price on "
                                                             "July 15, 2015."),
         "note": ("'" + quote(path(SPLIT_ACC, "8-K__*.rows.txt"), "On June 23, 2015, Netflix, Inc. (\"the Company\") issued a press release "
                                "announcing that the Company's Board of Directors had declared a seven-for-one stock split to be effected by "
                                "a stock dividend that will be paid on July 14, 2015 to all shareholders of record as of July 2, 2015.")
                  + "' (the 8-K of 2015-06-23, accepted after the close); effective on Yahoo's split date, 2015-07-15, the first trading "
                  "day at the post-split price; a per-share figure published before it is divided by 7 and a share count multiplied by 7 "
                  "(the shared on_basis helper, each figure by its own filing's date)")}

# ── history vintages: each 10-K's selected data and statements ────────────────────────────────────────────────────────────────
OLDV = BASE["history_vintages"][-1]          # the FY2012 10-K vintage


def stmt_rows(p, labels, n=3):
    lines = text(p)[1]
    st = [j for j, ln in enumerate(lines) if re.fullmatch(r"CONSOLIDATED STATEMENTS OF OPERATIONS|Consolidated Statements of Operations", ln)][-1]
    return {k: row(p, lab, start=st, n=n)[:2] for k, lab in labels.items()}


TAXREL = [("Q4 2014", "FY2014", "$38.6 million", "$266.8 million"), ("Q4 2015", "FY2015", "$13.4 million", "$122.6 million")]


def tax_rel(day):
    """The letters' one non-GAAP EPS, a Q4 quarter without a release of tax accruals, as far as published by `day`."""
    xs = [x for x in TAXREL if pub(REL[x[0]][0])[0] <= day]
    if not xs:
        return "the letters print no non-GAAP EPS (their non-GAAP measure is free cash flow)"
    for q, fy, a, ni in xs:
        r = R[q]
        assert a.replace(" million", "").replace("$", "") in ("38.6", "13.4")
        row(r, "Release of tax accrual|Less: Release of tax accrual", anchor=r"^Non-GAAP net income reconciliation")
    return ("the letters print no non-GAAP EPS but " + " and ".join(f"the {q} quarter's" for q, *_ in xs) + " without a release of tax "
            "accruals (" + " and ".join(f"{a} of {fy}'s {ni} of net income" for q, fy, a, ni in xs) + ": under half the year, and no "
            "filing prints a year without it)")


def vintage(f, years, subs_label, why, business, cash_return, cloud, ecommerce, streaming):
    p = D[f]
    sid = TENK[f][1]
    pubd = SOURCES[sid]["published"]
    fy = years[0]
    lines = text(p)[1]
    i6 = [j for j in range(len(lines)) if re.fullmatch(r"Item 6\. \| Selected (Consolidated )?Financial Data", lines[j])][-1]
    yh = next(lines[j] for j in range(i6, i6 + 8) if re.fullmatch(r"(\d{4}( \(\d\))? \| ){4}\d{4}( \(\d\))?", lines[j]))
    CHECK.setdefault(p, []).append(yh)
    assert [int(x[:4]) for x in yh.split(" | ")] == years, (f, yh)
    rev, rr, _ = row(p, "Revenues", start=i6, n=5)
    oi, orow, _ = row(p, "Operating income", start=i6, n=5)
    eps, er, _ = row(p, "Diluted", start=i6, after=r"^(Net income|Earnings) per share:$", n=5)
    sh, shr, _ = row(p, "Diluted", start=i6, after=r"^Weighted[- ]average (common )?shares outstanding:$", n=5)
    subs, sr, _ = row(p, subs_label, start=i6, n=None)
    S = stmt_rows(p, {"rev": "Revenues", "cor": "Cost of revenues", "oi": "Operating income", "pti": "Income before income taxes",
                      "tax": "Provision for income taxes"})
    assert S["rev"][0][0] == rev[0] and S["oi"][0][0] == oi[0]
    fv, fr, _ = row(p, r"Free cash flow( \(\d\))?", start=i6, n=5)
    bs = [j for j, ln in enumerate(lines) if re.fullmatch(r"CONSOLIDATED BALANCE SHEETS|Consolidated Balance Sheets", ln)][-1]
    cash, b1, _ = row(p, "Cash and cash equivalents", start=bs, n=2)
    sti, b2, _ = row(p, "Short-term investments", start=bs, n=2)
    ix = {y: years.index(y) for y in years}
    eps_n = {str(y): eps[ix[y]] for y in years}
    eps_s = {str(y): sid for y in years}
    rev_n = {str(y): round(rev[ix[y]] / 1e6, 6) for y in years}
    sh_n = {str(y): round(sh[ix[y]] / 1000, 3) for y in years}
    prevv = V[-1] if V else OLDV
    for y in sorted(prevv["eps_normalized"]):       # a year the table no longer reaches keeps the latest earlier vintage's figures
        if y not in eps_n:
            eps_n[y], eps_s[y] = prevv["eps_normalized"][y], prevv["eps_sources"][y]
            rev_n[y], sh_n[y] = prevv["revenue_usd_b"][y], prevv["diluted_shares_m"][y]
    for y in eps_n:     # a year an earlier vintage reports is unchanged, or restated by the split (the FY2015 10-K on: divided by 7)
        if y in prevv["eps_normalized"] and eps_s[y] == sid:
            e0, s0 = prevv["eps_normalized"][y], prevv["diluted_shares_m"][y]
            src0 = prevv["eps_sources"][y]
            pre = (BASE["sources"].get(src0) or SOURCES[src0])["published"] < SPLIT_EFF <= pubd
            assert (round(e0 / 7, 2) == eps_n[y] and abs(s0 * 7 - sh_n[y]) < 1) if pre else (e0 == eps_n[y] and s0 == sh_n[y]), (f, y)
            assert prevv["revenue_usd_b"][y] == rev_n[y], (f, y)
    order = sorted(eps_n)[-10:]                       # the ten fiscal years to the latest one
    gone = sorted(eps_n)[:-10]
    lbl = f"FY{fy % 100:02d}"
    pn = f"FY{fy} 10-K"
    title = lambda s: (BASE["sources"].get(s) or SOURCES[s])["title"].replace("Netflix ", "")
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it (" + ", ".join(f"{title(eps_s[y])} for {y}" for y in order)
            + "): " + tax_rel(pubd) + ", so GAAP stands (the NKE FY2007 and AVGO rule); "
            "FY2007's $7.0 million Blockbuster settlement gain stays in (the ACN rule for a one-off with no figure without it)"
            + ("; the ten fiscal years to the latest one: " + ", ".join(f"FY{y}" for y in gone) + " and the FY2005 note leave with the "
               + pn if gone else ""))
    v = {"published": pubd, "sources": [sid], "fy_label": lbl, "company": "Netflix, Inc.", "exchange": "Nasdaq",
         "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": {y: eps_n[y] for y in order}, "eps_sources": {y: eps_s[y] for y in order},
         "eps_excluded": {}, "eps_first_excluded": {} if gone else OLDV["eps_first_excluded"],
         "eps_rows": [er], "revenue_usd_b": {y: rev_n[y] for y in order},
         "revenue_sources": {y: eps_s[y] for y in order}, "revenue_rows": [rr],
         "diluted_shares_m": {y: sh_n[y] for y in order},
         "shares_sources": {y: eps_s[y] for y in order}, "shares_rows": [shr],
         "pe_window_start": "2006-01-01",
         "normalization": norm,
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(S["oi"][0][0] / S["rev"][0][0] * 100 + 0.0, 2),
         "prev_fy_op_margin_note": f"{lbl} operating income ${S['oi'][0][0] / 1000:,.1f}M / revenues ${S['rev'][0][0] / 1000:,.1f}M ({pn})",
         "prev_fy_pretax_margin": round(S["pti"][0][0] / S["rev"][0][0] * 100 + 0.0, 2),
         "prev_fy_pretax_margin_note": f"{lbl} income before income taxes ${S['pti'][0][0] / 1000:,.1f}M / revenues ${S['rev'][0][0] / 1000:,.1f}M ({pn})",
         "prev_fy_gross_margin": round((S["rev"][0][0] - S["cor"][0][0]) / S["rev"][0][0] * 100 + 0.0, 2),
         "prev_fy_sales_growth": pct1(rev[1], rev[0]),
         "prev_fy_sub_growth": pct1(subs[1], subs[0]),
         "tax_rate": round(S["tax"][0][0] / S["pti"][0][0], 3),
         "tax_note": f"{lbl} provision for income taxes ${S['tax'][0][0] / 1000:,.1f}M / pre-tax ${S['pti'][0][0] / 1000:,.1f}M ({pn})",
         "fcf_b": round(fv[0] / 1e6, 4), "fcf_label": lbl,
         "fcf_note": "the company's free cash flow (its reconciliation: operating cash flow less capital, content library and other asset purchases)",
         "cash_b": round((cash[0] + sti[0]) / 1e6, 4),
         "dividend_annual": 0.0,
         "dividend_note": "none: '" + quote(p, "We have not declared or paid any cash dividends, and we have no present intention of paying "
                                               "any cash dividends in the foreseeable future.") + f"' ({pn})",
         "business_line": business,
         "groups": [["Subscription revenues", round(rev[0] / 1e6, 4), pct1(rev[1], rev[0])]],
         "groups_basis": f"{lbl} revenues ({pn}: one line, membership fees), growth on the year before",
         "published_note": pn,
         "cash_return_text": cash_return,
         "subs_row": sr,
         "subs_basis": "global streaming members at the year end (Item 6's other data)",
         "cloud_quote": cloud, "ecommerce_quote": ecommerce,
         "rows": [yh, rr, orow, er, shr, sr, S["rev"][1], S["cor"][1], S["oi"][1], S["pti"][1], S["tax"][1], b1, b2, fr]}
    if streaming:
        v["streaming_quote"] = streaming
    return v


def W(f, *qs):
    p = D[f]
    return " ".join("'" + quote(p, q) + "'" for q in qs) + f" (FY{f[1:]} 10-K)"


AWS = ("Amazon Web Services (\"AWS\") provides a distributed computing infrastructure platform for business operations, or what is "
       "commonly referred to as a \"cloud\" computing service.")
ECOM = {"F2013": "As we expand internationally, we are managing our business to address varied content offerings, consumer customs and "
                 "practices, in particular those dealing with e-commerce and Internet video, as well as differing legal and regulatory environments.",
        "F2015": "As we expand internationally, we are managing and adjusting our business to address varied content offerings, consumer "
                 "customs and practices, in particular those dealing with e-commerce and Internet video, as well as differing legal and "
                 "regulatory environments.",
        "F2016": "As our international offering evolves, we are managing and adjusting our business to address varied content offerings, "
                 "consumer customs and practices, in particular those dealing with e-commerce and internet video, as well as differing legal "
                 "and regulatory environments."}
ECOM["F2014"] = ECOM["F2013"]
COMP = {"F2014": "We compete against other entertainment video providers, such as multichannel video programming distributors (\"MVPDs\"), "
                 "Internet-based movie and TV content providers (including those that provide pirated content) and DVD rental outlets and "
                 "more broadly against other sources of entertainment that our members could choose in their moments of free time.",
        "F2015": "We compete against other entertainment video providers, such as multichannel video programming distributors (\"MVPDs\"), "
                 "Internet-based movie and TV content providers (including those that provide pirated content), video gaming providers and "
                 "DVD rental outlets and more broadly against other sources of entertainment that our members could choose in their "
                 "moments of free time.",
        "F2016": "We compete against other entertainment video providers, such as multichannel video programming distributors (\"MVPDs\"), "
                 "internet-based movie and TV content providers (including those that provide pirated content), video gaming providers and "
                 "DVD rental outlets and more broadly against other sources of entertainment that our members could choose in their "
                 "moments of free time."}
OPEN = {"F2013": "Netflix, Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading Internet television network with more than "
                 "44 million streaming members in over 40 countries enjoying more than one billion hours of TV shows and movies per month, "
                 "including original series.",
        "F2014": "Netflix, Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading Internet television network with over 57 "
                 "million streaming members in nearly 50 countries enjoying more than two billion hours of TV shows and movies per month, "
                 "including original series, documentaries and feature films.",
        "F2015": "Netflix, Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading Internet television network with over 75 "
                 "million streaming members in over 190 countries enjoying more than 125 million hours of TV shows and movies per day, "
                 "including original series, documentaries and feature films.",
        "F2016": "Netflix, Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading internet television network with over 93 "
                 "million streaming members in over 190 countries enjoying more than 125 million hours of TV shows and movies per day, "
                 "including original series, documentaries and feature films."}
BUS = {"F2013": "Internet television network: streaming in over 40 countries, DVDs by mail in the U.S.",
       "F2014": "Internet television network: streaming in nearly 50 countries, DVDs by mail in the U.S.",
       "F2015": "Internet television network: streaming in over 190 countries, DVDs by mail in the U.S.",
       "F2016": "internet television network: streaming in over 190 countries, DVDs by mail in the U.S."}
COMPETE = "The market for entertainment video is intensely competitive and subject to rapid change."
SUBL = {"F2013": "Total consolidated streaming members", "F2014": r"Total global streaming members( \(1\))?",
        "F2015": r"Global streaming memberships( \(1\))?", "F2016": r"Global streaming memberships( \(1\))?"}
CR = {"F2013": W("F2013", "At December 31, 2012, this authorization expired and the remaining $41.0 million was not used.") + "; no repurchase "
               "program and no dividend",
      "F2014": W("F2014", "There were no stock repurchases in 2012, 2013 or 2014.") + "; no dividend"}
V = []
for f, years in (("F2013", [2013, 2012, 2011, 2010, 2009]), ("F2014", [2014, 2013, 2012, 2011, 2010]),
                 ("F2015", [2015, 2014, 2013, 2012, 2011]), ("F2016", [2016, 2015, 2014, 2013, 2012])):
    third = ("New technologies and evolving business models for delivery of entertainment video continue to develop at a fast pace."
             if f == "F2013" else COMP[f])
    why = W(f, OPEN[f], COMPETE, third)
    cr = CR.get(f) or (f"no repurchase: the FY{f[1:]} 10-K names no repurchase program (the 2010 program expired at the end of 2012); "
                       "no dividend")
    if f not in CR:
        assert "repurchase" not in text(D[f])[0].lower(), f
    V.append(vintage(f, years, SUBL[f], why, BUS[f], cr, W(f, AWS), W(f, ECOM[f]), W(f, COMP[f]) if f in COMP else None))
for f in TENK:
    t = text(D[f])[0].lower()
    assert "cyclical" not in t, f                  # no 10-K calls the business cyclical: DURABLE (the MU rule)
    assert "climate change" not in t and "greenhouse" not in t and "oil and gas" not in t, f      # no energy reserves or climate words

# ── debt: the 8-Ks that change the balance text (display only) ──────────────────────────────────────────────────────────────────
DEBT = []
for acc, sid, title, q, note in (
        ("0001193125-14-058772", "NF52", "Netflix 8-K of 2014-02-19 (Items 1.01, 2.03): the 5.750% Senior Notes due 2024",
         "On February 19, 2014, Netflix, Inc. (the “Company” or “Netflix”) issued $400,000,000 aggregate principal amount of its 5.750% "
         "Senior Notes due 2024",
         "$500 million of 5.375% Senior Notes due 2021 and $400 million of 5.750% Senior Notes due 2024 (issued 2014-02-19)"),
        ("0001193125-15-035386", "NF58", "Netflix 8-K of 2015-02-05 (Items 1.01, 2.03, 8.01): the 5.500% Senior Notes due 2022 and the "
                                         "5.875% Senior Notes due 2025",
         "relating to the sale by the Company of $700,000,000 aggregate principal amount of its 5.500% Senior Notes due 2022 (the “2022 "
         "Notes”) and $800,000,000 aggregate principal amount of its 5.875% Senior Notes due 2025",
         "$500 million of 5.375% Senior Notes due 2021, $400 million of 5.750% Senior Notes due 2024, and $700 million of 5.500% Senior "
         "Notes due 2022 and $800 million of 5.875% Senior Notes due 2025 (sold under the purchase agreement of 2015-02-02)"),
        ("0001193125-16-749686", "NF68", "Netflix 8-K of 2016-10-27 (Items 1.01, 2.03, 8.01): the 4.375% Senior Notes due 2026",
         "relating to the sale by the Company of $1,000,000,000 aggregate principal amount of its 4.375% Senior Notes due 2026",
         "$3.4 billion of senior notes (5.375% due 2021, 5.500% due 2022, 5.750% due 2024 and 5.875% due 2025) and $1.0 billion of "
         "4.375% Senior Notes due 2026 (sold under the purchase agreement of 2016-10-24)"),
        ("0001193125-17-156178", "NF72", "Netflix 8-K of 2017-05-03 (Items 1.01, 2.03): the 3.625% Senior Notes due 2027",
         "pursuant to which the Company issued €1,300,000,000 principal amount of its 3.625% Senior Notes due 2027",
         "$4.4 billion of senior notes (5.375% due 2021 to 4.375% due 2026) and €1.3 billion of 3.625% Senior Notes due 2027 (issued "
         "2017-05-02)"),
        ("0001065280-17-000062", "NF74", "Netflix 8-K of 2017-07-28 (Item 1.01): the revolving credit agreement",
         "The Revolving Credit Agreement provides for a $500,000,000 unsecured revolving credit facility",
         "$4.4 billion of senior notes (5.375% due 2021 to 4.375% due 2026) and €1.3 billion of 3.625% Senior Notes due 2027; a $500 "
         "million unsecured revolving credit facility from 2017-07-27, undrawn at closing"),
        ("0001193125-17-321206", "NF76", "Netflix 8-K of 2017-10-26 (Items 1.01, 2.03, 8.01): the 4.875% Senior Notes due 2028",
         "relating to the sale by the Company of $1.6 billion aggregate principal amount of its 4.875% Senior Notes due 2028",
         "$4.4 billion of senior notes (5.375% due 2021 to 4.375% due 2026), €1.3 billion of 3.625% Senior Notes due 2027 and $1.6 billion "
         "of 4.875% Senior Notes due 2028 (sold under the purchase agreement of 2017-10-23); a $500 million unsecured revolving credit "
         "facility")):
    src(sid, acc, title, "the balance text (display only)")
    DEBT.append({"published": SOURCES[sid]["published"], "source": sid, "quote": quote(path(acc, "8-K__*.rows.txt"), q), "note": note})
quote(path("0001065280-17-000062", "8-K__*.rows.txt"), "Immediately upon closing, the Company will not borrow any amount under the revolving "
                                                       "credit facility.")

# ── assemble: the base sheet unchanged, the new facts appended ────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2017 by retro/generators/nflx/gen_nflx_1417.py (retro/README.md, 'NFLX 2014-2017'; a full-data "
                            "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-11-30); every earlier fact unchanged.")
F["sources"].update(SOURCES)
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["debt"] += DEBT
F["guidance_policy"] += POLICY
F["splits"] = BASE["splits"] + [SPLIT]
for k in ("listing", "fiscal_calendar", "price_basis", "fy2005_mirror_test", "rule_t", "dividends", "events", "company_names",
          "distributions"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "debt", "guidance_policy", "splits"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(x["published"] >= START for k in ("history_vintages", "prints", "guides", "debt") for x in F[k][len(BASE0[k]):])
# each print's year-ago revenues equal the earlier letter's own quarter, as printed (the CRM cross-check)
for p in PRINTS:
    y0 = YA(p["quarter"])
    if y0 in ALL_PRINTS:
        assert ALL_PRINTS[y0]["raw"]["sales_k"] == p["raw"]["sales_prior_k"], (p["quarter"], y0)
# each Q4 letter's year equals the 10-K that follows (on the letter's share basis)
for p in PRINTS:
    if p.get("fy_actual"):
        v = next((v for v in V if v["fy_label"] == p["fy_actual"]["fy_label"]), None)
        if v:
            y = str(p["fy"])
            assert (v["eps_normalized"][y], v["revenue_usd_b"][y]) == (p["fy_actual"]["eps_normalized"], p["fy_actual"]["revenue_usd_b"]), p["quarter"]
out = A.out or os.path.join(REPO, "retro", "facts", "NFLX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(F, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_nflx_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SOURCES)} sources, +{len(DEBT)} debt, +1 split; "
      f"{sum(len(v) for v in CHECK.values())} checklist strings -> {ck}")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["subs_pct"], p["gross_margin_bp"], p["op_margin_bp"], p["eps_q"],
          p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["prev_fy_sub_growth"])
for g in GUIDES:
    print(g["published"], g["doc"], g.get("quarter"), g.get("yoy_pct"), g.get("op_margin_guide"), g.get("segments_only"), (g.get("quote") or g.get("display"))[:110])
