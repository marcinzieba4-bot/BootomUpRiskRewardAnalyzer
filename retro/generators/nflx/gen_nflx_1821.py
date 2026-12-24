#!/usr/bin/env python3
"""Extend retro/facts/NFLX.json with 2018-2021 (the facts public from 2018-01-01 to 2021-12-31) from Netflix, Inc.'s own filings.

The 2008-2017 sheet (gen_nflx.py, gen_nflx_1013.py, then gen_nflx_1417.py) is the base: every earlier source, print, guide, vintage,
split, debt fact, the guidance-policy list and the rule-T block are asserted unchanged, and this script only appends (and adds one new
list, `buyback_programs`, the 2021 repurchase authorization and the letters' repurchase sentences, display only). As before, every raw
figure is read from its labelled row of a named table in its own filing (the row text is kept in the fact and written to the verbatim
checklist), every column by the position its header gives (the header asserted), every rate, margin and change computed, and every
quoted sentence asserted word for word in its own filing. Only filings accepted on or before 2021-12-31 are read. The downloads (keep
them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1065280 <dir>
    python3 retro/tools/edgar.py fetch 1065280 <dir> --from 2002-01-01 --to 2022-02-05 --forms 8-K 8-K/A 10-K 10-Q 424B4

    python3 -I retro/generators/nflx/gen_nflx.py --filings <dir> --out <s>/b0809.json        # the 2008-2009 sheet
    python3 -I retro/generators/nflx/gen_nflx_1013.py --filings <dir> --base <s>/b0809.json --out <s>/b1013.json
    python3 -I retro/generators/nflx/gen_nflx_1417.py --filings <dir> --base <s>/b1013.json --out <s>/b1417.json
    python3 -I retro/generators/nflx/gen_nflx_1821.py --filings <dir> --base <s>/b1417.json [--out retro/facts/NFLX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_nflx_1821.json

(The 2022 filings of the fetch are listed only; nothing after 2021-12-31 is read.)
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 1065280
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("NFLX")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
YSPLITS = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v
           for v in chart.get("events", {}).get("splits", {}).values()}
assert not [d for d in YSPLITS if START <= d <= CUT], ("a split inside the range needs its encoding", YSPLITS)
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
REL = {"Q4 2017": ("0001065280-18-000052", "NF77"), "Q1 2018": ("0001065280-18-000202", "NF79"),
       "Q2 2018": ("0001065280-18-000354", "NF81"), "Q3 2018": ("0001065280-18-000534", "NF82"),
       "Q4 2018": ("0001065280-19-000040", "NF85"), "Q1 2019": ("0001065280-19-000156", "NF88"),
       "Q2 2019": ("0001065280-19-000253", "NF90"), "Q3 2019": ("0001065280-19-000366", "NF91"),
       "Q4 2019": ("0001065280-20-000035", "NF93"), "Q1 2020": ("0001065280-20-000153", "NF95"),
       "Q2 2020": ("0001065280-20-000306", "NF97"), "Q3 2020": ("0001065280-20-000448", "NF98"),
       "Q4 2020": ("0001065280-21-000037", "NF99"), "Q1 2021": ("0001065280-21-000143", "NF101"),
       "Q2 2021": ("0001065280-21-000249", "NF103"), "Q3 2021": ("0001065280-21-000362", "NF104")}
for qq, (acc, sid) in REL.items():
    assert "2.02" in ROWS[acc][5], qq
    src(sid, acc, f"Netflix {qq} letter to shareholders (8-K, exhibit 99.1)",
        f"{qq} print: statements of operations, balance sheet and cash flows; the summary table and its forecast column for the next "
        "quarter; the letter's words on the year's operating margin")
TENK = {"F2017": ("0001065280-18-000069", "NF78"), "F2018": ("0001065280-19-000043", "NF86"),
        "F2019": ("0001065280-20-000040", "NF94"), "F2020": ("0001065280-21-000040", "NF100")}
for f, (acc, sid) in TENK.items():
    src(sid, acc, f"Netflix FY{f[1:]} 10-K", f"history vintage FY{f[1:]} (Item 6 and the statements); the 'why'")
RECLASS = "0001065280-19-000001"
src("NF84", RECLASS, "Netflix 8-K of 2019-01-02 (Item 2.02): the reclassification of personnel expenses from the fourth quarter of 2018",
    "the cost of revenues basis of the prints from Q4 2018 (the gross margin note)")
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
D = {f: path(acc, "10-K__*.rows.txt") for f, (acc, _) in TENK.items()}

# ── the summary table at the head of each letter: the five quarters and the next quarter's forecast column ──────────────────────
QLAB = lambda qq: f"Q{qq[1]}'{qq[-2:]}"          # 'Q1 2018' -> "Q1'18" (the table's labels, spaces removed)
TOP = "(consolidated)"                              # the rows above any block heading (from the Q4 2018 letter: the whole table)


def summary(qq):
    """The letter's summary table: {block: {row label: values}}, its header's column labels (spaces removed) and the raw lines. Rows
    before the first block heading (every row from the Q4 2018 letter, which drops the block headings) fall under TOP."""
    p = R[qq]
    lines = text(p)[1]
    i = next(j for j, ln in enumerate(lines) if ln.startswith("(in millions except per share data"))
    hdr = [c.replace(" ", "") for c in lines[i].split(" | ")[1:]]
    CHECK.setdefault(p, []).append(lines[i])
    out, raw, blk = {TOP: {}}, {TOP: {}}, TOP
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
        for c in cells[1:]:            # a negative percentage split over two cells: '(1.1 | )%'
            if c == ")%" and vals:
                continue
            vals.append(c)
        raw[blk][lab] = ln
        out[blk][lab] = vals
    if not out[TOP]:
        del out[TOP], raw[TOP]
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
MONTH = {3: "March 31", 6: "June 30", 9: "September 30", 12: "December 31"}
PR = {}
for qq in REL:
    q, fy = int(qq[1]), int(qq[3:])
    m = 3 * q
    PR[qq] = (fy, q, f"{fy}-{m:02d}-{31 if m in (3, 12) else 30}")
QS = list(PR)
NEXT = {q: (QS[i + 1] if i + 1 < len(QS) else "Q4 2021") for i, q in enumerate(QS)}
NEXT = {q: f"{n} print ({['April', 'July', 'October', 'January'][int(n[1]) - 1]})" for q, n in NEXT.items()}
STMT = r"^Consolidated Statements of Operations$"
YA = lambda qq: f"Q{qq[1]} {int(qq[3:]) - 1}"
PQ = lambda qq: f"Q{4 if qq[1] == '1' else int(qq[1]) - 1} {int(qq[3:]) - (1 if qq[1] == '1' else 0)}"
SUBS_TOTAL = ("global streaming members at the quarter end: the 'Total Memberships' row of the letter's summary table under 'Total "
              "Streaming', against the year-ago quarter's column of the same table (the company's own count of memberships, paid and "
              "free trials, as read from the Q1 2014 letter; DVD-only members are outside it; the table's 'Paid Memberships' row beside it "
              "is unused)")
SUBS_PAID = ("global streaming paid memberships at the quarter end: the 'Global Streaming Paid Memberships' row of the letter's summary "
             "table, against the year-ago quarter's column of the same table (from the Q4 2018 letter the table states paid memberships "
             "only, the count the FY2018 10-K's other data names 'Global streaming paid memberships at end of period'; free trials and "
             "DVD-only members are outside it, a seam with the total memberships read to Q3 2018)")
SUBS_PAID_FIRST = SUBS_PAID.replace(", the count the FY2018 10-K's other data names 'Global streaming paid memberships at end of period'", "")
# (the Q4 2018 letter is public on 2019-01-18, the FY2018 10-K after it)
assert SUBS_PAID_FIRST != SUBS_PAID
CHURN_NR = ("churn and subscriber acquisition cost: not reported from Q1 2012 (n/r: 'in 2012, we will cease providing gross subscriber "
            "additions, subscriber acquisition costs, and churn', the Q4 2010 letter)")


def hdr_cols(qq):
    """The statement header's expected dates: the quarter, the quarter before and the year-ago quarter, then (from Q2) the year to date
    and the year-ago year to date."""
    fy, q, pe = PR[qq]
    d = lambda y, m: f"{MONTH[m]}, {y}"
    pm, py = (12, fy - 1) if q == 1 else (3 * q - 3, fy)
    cols = [d(fy, 3 * q), d(py, pm), d(fy - 1, 3 * q)]
    return cols + ([d(fy, 3 * q), d(fy - 1, 3 * q)] if q > 1 else [])


def nongaap(qq):
    t = text(R[qq])[0]
    ms = re.findall(r"non-\W{0,2}GAAP financial measures? of ([^.]*?)\.", t)
    assert ms, qq
    return f"the letter's non-GAAP measures are {ms[0].replace(chr(173), '')}, no EPS; GAAP is used"


def statement(qq):
    p = R[qq]
    lines = text(p)[1]
    i0 = next(j for j, ln in enumerate(lines) if re.search(STMT, ln))
    j = next(j for j in range(i0, len(lines)) if lines[j].startswith("Three Months Ended"))
    hdr = lines[j + 1]
    CHECK.setdefault(p, []).append(hdr)
    got = [re.sub(r",\s*", ", ", c.strip()) for c in hdr.split(" | ")]
    assert got == hdr_cols(qq), (qq, got, hdr_cols(qq))
    get = lambda lab, **kw: row(p, lab, start=i0, **kw)[:2]
    s = {"rev": get("Revenues"), "cor": get("Cost of revenues"), "oi": get("Operating income"),
         "pti": get("Income before income taxes"),
         "tax": get(r"Provision for income taxes|Provision \(benefit\) for income taxes|\(Benefit\) provision for income taxes|"
                    r"Provision for \(benefit from\)( for)? income taxes|Benefit from \(provision for\) income taxes"),
         "ni": get("Net income"),
         "eps": get("Diluted", after=r"^Earnings per share"), "shares": get("Diluted", after=r"^Weighted[- ]average .*outstanding:?$"),
         "cash": get("Cash and cash equivalents", anchor=r"Consolidated Balance Sheets")}
    # short-term investments: a row in the Q4 2017 balance sheet only (nil at December 31, 2017); none after
    bs = next(k for k in range(i0, len(lines)) if re.search(r"Consolidated Balance Sheets", lines[k]))
    end = next(k for k in range(bs, len(lines)) if lines[k].startswith("Total current assets"))
    if any(ln.startswith("Short-term investments |") for ln in lines[bs:end]):
        s["sti"] = get("Short-term investments", anchor=r"Consolidated Balance Sheets")
    else:
        s["sti"] = ([0.0], None)
    for k in range(len(s["tax"][0])):        # the provision's sign differs between letters: the expense is pre-tax income less net income
        assert abs(abs(s["pti"][0][k] - s["ni"][0][k]) - abs(s["tax"][0][k])) < 1.5, (qq, k)
    return s


PRINTS = []
for qq, (fy, q, pe) in PR.items():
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
    t, hdr, _ = summary(qq)
    paid = "Total Streaming" not in t
    if not paid:          # Q4 2017 to Q3 2018: the 'Total Memberships' row under 'Total Streaming', as read from the Q1 2014 letter
        m1, r1 = cell(qq, r"Total Streaming", r"Total Memberships", QLAB(qq))
        m0, _ = cell(qq, r"Total Streaming", r"Total Memberships", QLAB(YA(qq)))
    else:                 # from the Q4 2018 letter: paid memberships only, no block headings
        assert not any("Total Memberships" in t[b] for b in t), qq
        m1, r1 = cell(qq, re.escape(TOP), r"Global Streaming Paid Memberships", QLAB(qq))
        m0, _ = cell(qq, re.escape(TOP), r"Global Streaming Paid Memberships", QLAB(YA(qq)))
    raw["subs_k"], raw["subs_prior_k"] = round(m1 * 1000, 1), round(m0 * 1000, 1)
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    pd_ = dt.date.fromisoformat(pubd)
    gnote = ("gross margin: revenues less cost of revenues (the statement prints cost of revenues in one line and no gross profit row, as "
             "from Q4 2012)")
    if (fy, q) >= (2018, 4):
        gnote += ("; from Q4 2018 cost of revenues includes the streaming personnel costs reclassified from general and administrative "
                  "and technology and development (the 8-K of 2019-01-02), the year-ago column on the same revised basis in each letter")
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{dt.date.fromisoformat(ROWS[acc][0]):%b %d}",
          "release_time": (f"after the close on {pd_ - dt.timedelta(days=1 if pd_.weekday() else 3):%b %d}: 8-K {when.split(',')[0]}; "
                           f"public before the open of the next trading day {pubd}"),
          "period_end": pe, "raw": raw,
          "rows": {**{k: s[k][1] for k in s if s[k][1]}, "subs": r1},
          "header": [hdr_cols(qq)[0]],
          "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(raw["sales_prior_k"], raw["sales_k"]),
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]),
          "subs_m": round(raw["subs_k"] / 1000, 3), "subs_pct": pct1(raw["subs_prior_k"], raw["subs_k"]),
          "churn_pct": None, "churn_bp": None, "sac_usd": None, "sac_pct": None,
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": round((gm - gm0) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1),
          "eps_q": v("eps", c), "eps_q_prior": v("eps", ya), "diluted_shares_m": round(v("shares", c) / 1000, 3),
          "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "sales_note": (f"revenues ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before (the statement of operations)"),
          "subs_note": ((f"global streaming paid memberships {raw['subs_k'] / 1000:.2f}M at the quarter end vs {raw['subs_prior_k'] / 1000:.2f}M "
                         f"a year earlier ({SUBS_PAID_FIRST if qq == 'Q4 2018' else SUBS_PAID})") if paid else
                        (f"global streaming members {raw['subs_k'] / 1000:.2f}M at the quarter end vs {raw['subs_prior_k'] / 1000:.2f}M a "
                         f"year earlier ({SUBS_TOTAL})")) + "; " + CHURN_NR,
          "eps_note": f"GAAP diluted EPS ${v('eps', c):.2f} vs ${v('eps', ya):.2f}; " + nongaap(qq),
          "shares_note": f"diluted shares {v('shares', c) / 1000:,.1f}M",
          "next_print": NEXT[qq],
          "gross_margin_note": gnote}
    if paid:
        pr["subs_paid"] = True
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the letter until the 10-K
        a = lambda k: s[k][0][3]
        a0 = lambda k: s[k][0][4]
        tax = a("pti") - a("ni")
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1e6, 6),
            "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"FY{fy % 100:02d} ${a('eps'):.2f} from the {qq} letter (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"FY{fy % 100:02d} operating income ${a('oi') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} letter)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${a('pti') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} letter)",
            "gross_margin": round((a("rev") - a("cor")) / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "sub_growth": pr["subs_pct"], "tax_rate": round(tax / a("pti"), 3),
            "tax_note": (f"FY{fy % 100:02d} income taxes ${tax / 1000:,.1f}M (income before income taxes less net income) / pre-tax "
                         f"${a('pti') / 1000:,.1f}M"),
            "rows": [s[k][1] for k in ("rev", "cor", "oi", "pti", "tax", "ni", "eps", "shares")]}
    PRINTS.append(pr)

# the Q4 2018 letter's year-ago Q4 2017 cost of revenues is the reclassification 8-K's revised figure (each later letter's year-ago
# column is on the revised basis; the 2018 letters before it on the basis as first reported)
_rc = path(RECLASS, "EX-99.1*.rows.txt")
quote(path(RECLASS, "8-K__*.rows.txt"), "Specifically, expenses for personnel that support global content and marketing that were previously "
      "classified in General and administrative expenses were reclassified to Cost of revenues and Marketing, respectively.")
_i17 = next(k for k, ln in enumerate(text(_rc)[1]) if ln.startswith("March 31, 2017 | June 30, 2017"))
_c0, _, _ = row(_rc, "Cost of revenues", start=_i17, after=r"^As Previously Reported$")
_c1, _, _ = row(_rc, "Cost of revenues", start=_i17, after=r"^As Revised$")
_q4_18 = next(p for p in PRINTS if p["quarter"] == "Q4 2018")
_q4_17 = next(p for p in PRINTS if p["quarter"] == "Q4 2017")
assert _c0[3] == _q4_17["raw"]["cost_of_revenues_k"] and _c1[3] == _q4_18["raw"]["cost_of_revenues_prior_k"], (_c0, _c1)
quote(R["Q4 2018"], "This change has no impact on operating profit or margin or total operating expenses")

# ── guides: the next quarter's forecast column, and the letters' operating margin targets for the year ─────────────────────────
OLD_PRINTS = {p["quarter"]: p for p in BASE["prints"]}
ALL_PRINTS = {**OLD_PRINTS, **{p["quarter"]: p for p in PRINTS}}
POINT_NOTE = ("the letter's internal forecast, a point (a one-value guide, the PYPL rule): 'This is our raw internal best-guess forecast, "
              "so we should land above it sometimes and below it sometimes.' (the Q4 2013 letter)")
GUIDES = []
for rel in QS:
    gq = NEXT[rel].split(" print")[0]
    t, hdr, raw = summary(rel)
    fc = QLAB(gq) + "Forecast"
    assert hdr[-1] == fc, (rel, hdr)
    j = len(hdr) - 1
    pubd, sid = pub(REL[rel][0])[0], REL[rel][1]
    tot = next(b for b in t if b.lower().startswith("total (including dvd)")) if TOP not in t else TOP
    assert len(t[tot]["Revenue"]) == len(hdr), rel
    ni_lab = next(k for k in t[tot] if re.fullmatch(r"Net Income", k))
    eps_lab = next(k for k in t[tot] if re.fullmatch(r"(Diluted )?EPS", k))
    om_lab = next(k for k in t[tot] if re.fullmatch(r"Operating Margin", k))
    disp = (f"{gq} forecast: operating margin {t[tot][om_lab][j]}, net income ${num(t[tot][ni_lab][j]):,.0f}M, diluted EPS "
            f"${num(t[tot][eps_lab][j]):.2f} (the quarter's figures, display only)")
    for lab in (ni_lab, eps_lab, om_lab, "Revenue"):
        CHECK.setdefault(R[rel], []).append(raw[tot][lab])
    lv = num(t[tot]["Revenue"][j])
    yq = YA(gq)
    p0 = ALL_PRINTS[yq]
    prior_m = round(p0["raw"]["sales_k"] / 1000, 3)
    blk_name = "Total (Including DVD)" if tot != TOP else "the consolidated table ('Note: Figures are consolidated, including DVD.')"
    if tot == TOP:
        quote(R[rel], "Note: Figures are consolidated, including DVD.")
    GUIDES.append({"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": f"{rel} letter", "quarter": gq, "level_stated": True,
                   "level_m": [lv, lv], "prior_label": yq, "prior_sales_m": prior_m, "prior_source": p0["source"],
                   "prior_row": p0["rows"]["rev"], "yoy_pct": [round((lv / prior_m - 1) * 100 + 0.0, 1)] * 2,
                   "quote": f"{blk_name}: Revenue {t[tot]['Revenue'][j]} in the {fc.replace('Forecast', ' Forecast')} column",
                   "display": disp, "note": POINT_NOTE})
# the letters' words on the fiscal year: no EPS, net income or revenue range in any letter; the full-year operating margin target is a
# company-wide margin in numbers, method r2's guided step (the FY2010 and FY2017 target rule); a range is read at its midpoint, and
# words that restate a target or range ('near the lower end', 'on track', 'or slightly better') keep the last numbers (step 4's rule)
YW = [("Q4 2017", 2018, "As we wrote last quarter, our primary profit metric is operating margin and we are targeting a full year 2018 "
                        "target of 10%, up about 300 basis points year over year, as in the prior year.", (10.0, 10.0)),
      ("Q1 2018", 2018, "We are now targeting a full year operating margin of 10%-11%.", (10.0, 11.0)),
      ("Q2 2018", 2018, "For the full year 2018, current F/X rates have pushed our expectations on operating margin to be near the lower end "
                        "of our 10-11% target range.", (10.0, 11.0)),
      ("Q3 2018", 2018, "We’re still targeting operating margin to be at the lower end of the 10%-11% range for the full year 2018.",
       (10.0, 11.0)),
      ("Q3 2018", 2019, "We would have preferred our operating margin to have been a little steadier over the course of the year, and we "
                        "will target a little less quarterly variance next year in our progress to our full year target of 13% (assuming "
                        "no major FX moves).", (13.0, 13.0)),
      ("Q4 2018", 2019, "We’re targeting a 9% operating margin in Q1’19, which we expect will grow over the course of the year and our full "
                        "year operating margin target for 2019 remains 13% vs. 10% in 2018.", (13.0, 13.0)),
      ("Q1 2019", 2019, "While there will be some quarter-to-quarter lumpiness in operating margins due to the timing of spending, our full "
                        "year 2019 operating margin target of 13% is unchanged, which means that we expect operating margin in the second "
                        "half of the year will be higher than the first half.", (13.0, 13.0)),
      ("Q2 2019", 2019, "There’s no change to our 13% operating margin target for FY19, up 300 basis points year over year.", (13.0, 13.0)),
      ("Q3 2019", 2019, "We’re on track to achieve our full year 2019 operating margin goal of 13%.", (13.0, 13.0)),
      ("Q3 2019", 2020, "In 2020, we’ll be targeting another 300 basis points in operating margin expansion, consistent with the annual "
                        "margin improvement we’ve delivered each year since 2017.", None),
      ("Q4 2019", 2020, "We’re targeting a 16% operating margin in 2020 (up 300 basis points year over year).", (16.0, 16.0)),
      ("Q1 2020", 2020, "We continue to target a 16% operating margin for the full year 2020, despite the extra costs in Q1.", (16.0, 16.0)),
      ("Q2 2020", 2020, "For the full year 2020, we’re still targeting a 16% operating margin.", (16.0, 16.0)),
      ("Q2 2020", 2021, "As always, our intention is to grow our annual operating margin year over year - we’re currently targeting 19% for "
                        "2021.", (19.0, 19.0)),
      ("Q3 2020", 2020, "We forecast Q4 operating margin of 13.5% vs. 8.4% last year, which means we’ll over-deliver this year on our "
                        "original full year margin target; our FY20 operating margin is now expected to be 18% (vs. 16% originally) or a "
                        "500 basis point increase year over year.", (18.0, 18.0)),
      ("Q3 2020", 2021, "As we wrote last quarter, for 2021, we’re targeting a 19% operating margin.", (19.0, 19.0)),
      ("Q4 2020", 2021, "For FY21, we’re now targeting a 20% operating margin, up two percentage points from 2020 and higher than our previous "
                        "19% forecast, due to a more favorable revenue outlook.", (20.0, 20.0)),
      ("Q1 2021", 2021, "Our FY21 operating margin target of 20% vs. 18% last year remains unchanged", (20.0, 20.0)),
      ("Q2 2021", 2021, "We continue to target a 20% operating margin for the full year 2021 vs. 18% in 2020", (20.0, 20.0)),
      ("Q3 2021", 2021, "For the full year 2021, we forecast an operating margin of 20% or slightly better.", (20.0, 20.0))]
for rel, fy, s, om in YW:
    s = quote(R[rel], s)
    g = {"fy": fy, "published": pub(REL[rel][0])[0], "source": REL[rel][1], "doc": f"{rel} letter"}
    if om is None:
        g["display"] = (f"words, no field: '{s}' (a margin expansion with no level; no FY{fy} EPS, net income or revenue figure in "
                        "numbers)")
    else:
        g["op_margin_guide"] = round(sum(om) / 2, 2)
        if om[0] != om[1]:
            g["op_margin_range"] = list(om)
        g["op_margin_quote"] = s + f" ({rel} letter)"
        g["display"] = f"no FY{fy} EPS or revenue range; the operating margin target in numbers"
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], g.get("quarter") or "", g["fy"]))
# no letter of the range states a fiscal-year EPS, net income or revenue figure: the sentences that name a full year with a dollar figure
# are listed for review (--review) and found to be actuals, free cash flow or cash spending, none a guide (read in the session)
REVIEW = [(rel, m.strip()) for rel in QS for m in re.findall(r"[^.]*full[- ]year[^.]*\.", text(R[rel])[0])
          if re.search(r"(revenue|EPS|earnings per share|net income|operating income)[^.]*\$\d", m, re.I)]

# ── history vintages: each 10-K's selected data and statements ────────────────────────────────────────────────────────────────
OLDV = BASE["history_vintages"][-1]          # the FY2016 10-K vintage


def stmt_rows(p, labels, n=3):
    lines = text(p)[1]
    st = [j for j, ln in enumerate(lines) if re.fullmatch(r"CONSOLIDATED STATEMENTS OF OPERATIONS|Consolidated Statements of Operations", ln)][-1]
    return {k: row(p, lab, start=st, n=n)[:2] for k, lab in labels.items()}


TAX_ACT = ("the FY2017 10-K's Tax Cuts and Jobs Act charge ('" + quote(D["F2017"], "We have estimated our provision for income taxes in "
           "accordance with the Act and guidance available as of the date of this filing and as a result have recorded $79.1 million as "
           "additional income tax expense in the fourth quarter of 2017") + "') is a one-off of FY2017 under half its $558.9 million of net "
           "income, and no filing prints the year without it")


def vintage(f, years, subs_label, why, business, cash_return, dividend_note, cloud, ecommerce, ecom_comp, streaming):
    p = D[f]
    sid = TENK[f][1]
    pubd = SOURCES[sid]["published"]
    fy = years[0]
    lines = text(p)[1]
    i6 = [j for j in range(len(lines)) if re.fullmatch(r"Item 6\.( \| ?)?Selected (Consolidated )?Financial Data", lines[j])][-1]
    yh = next(lines[j] for j in range(i6, i6 + 10) if re.fullmatch(r"(\d{4}( \(\d\))? \| ){4}\d{4}( \(\d\))?", lines[j]))
    CHECK.setdefault(p, []).append(yh)
    assert [int(x[:4]) for x in yh.split(" | ")] == years, (f, yh)
    rev, rr, _ = row(p, "Revenues", start=i6, n=5)
    oi, orow, _ = row(p, "Operating income", start=i6, n=5)
    eps, er, _ = row(p, "Diluted", start=i6, after=r"^(Net income|Earnings) per share:$", n=5)
    sh, shr, _ = row(p, "Diluted", start=i6, after=r"^Weighted[- ]average (common )?shares outstanding:$", n=5)
    subs, sr, _ = row(p, subs_label, start=i6, n=None)
    S = stmt_rows(p, {"rev": "Revenues", "cor": "Cost of revenues", "oi": "Operating income", "pti": "Income before income taxes",
                      "tax": r"Provision for income taxes|Provision for \(benefit from\) income taxes", "ni": "Net income"})
    assert S["rev"][0][0] == rev[0] and S["oi"][0][0] == oi[0]
    tax = S["pti"][0][0] - S["ni"][0][0]          # the provision as an expense (the FY2020 10-K prints it in parentheses)
    assert abs(abs(tax) - abs(S["tax"][0][0])) < 1.5, f
    fv, fr, _ = row(p, r"Free cash flow( \(\d\))?", start=i6, n=5)
    cash, b1, _ = row(p, "Cash, cash equivalents and short-term investments", start=i6, n=5)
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
    for y in eps_n:     # a year an earlier vintage reports is unchanged (no split in the range: asserted above)
        if y in prevv["eps_normalized"] and eps_s[y] == sid:
            assert (prevv["eps_normalized"][y], prevv["diluted_shares_m"][y], prevv["revenue_usd_b"][y]) == (eps_n[y], sh_n[y], rev_n[y]), (f, y)
    order = sorted(eps_n)[-10:]                       # the ten fiscal years to the latest one
    gone = sorted(eps_n)[:-10]
    lbl = f"FY{fy % 100:02d}"
    pn = f"FY{fy} 10-K"
    title = lambda s: (BASE["sources"].get(s) or SOURCES[s])["title"].replace("Netflix ", "")
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it (" + ", ".join(f"{title(eps_s[y])} for {y}" for y in order)
            + "): the letters print no non-GAAP EPS from 2016 (their non-GAAP measures are free cash flow and EBITDA), and "
            + TAX_ACT + ", so GAAP stands (the NKE FY2007 and AVGO rule); no year meets the one-off tests"
            + ("; the ten fiscal years to the latest one: " + ", ".join(f"FY{y}" for y in gone) + " leave" + ("s" if len(gone) == 1 else "")
               + " with the " + pn if gone else ""))
    v = {"published": pubd, "sources": [sid], "fy_label": lbl, "company": "Netflix, Inc.", "exchange": "Nasdaq",
         "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": {y: eps_n[y] for y in order}, "eps_sources": {y: eps_s[y] for y in order},
         "eps_excluded": {}, "eps_first_excluded": {},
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
         "tax_rate": round(tax / S["pti"][0][0], 3),
         "tax_note": (f"{lbl} income taxes ${tax / 1000:,.1f}M (income before income taxes less net income) / pre-tax "
                      f"${S['pti'][0][0] / 1000:,.1f}M ({pn})"),
         "fcf_b": round(fv[0] / 1e6, 4), "fcf_label": lbl,
         "fcf_note": "the company's free cash flow (its reconciliation in Item 6)",
         "cash_b": round(cash[0] / 1e6, 4),
         "dividend_annual": 0.0,
         "dividend_note": "none: '" + quote(p, dividend_note) + f"' ({pn})",
         "business_line": business,
         "groups": [["Subscription revenues", round(rev[0] / 1e6, 4), pct1(rev[1], rev[0])]],
         "groups_basis": f"{lbl} revenues ({pn}: one line, membership fees), growth on the year before",
         "published_note": pn,
         "cash_return_text": cash_return,
         "subs_row": sr,
         "subs_basis": ("global streaming memberships at the year end (Item 6's other data)" if f == "F2017" else
                        "global streaming paid memberships at the year end (Item 6's other data)"),
         "cloud_quote": cloud, "ecommerce_quote": ecommerce, "ecommerce_competitor_quote": ecom_comp, "streaming_quote": streaming,
         "rows": [yh, rr, orow, er, shr, sr, S["rev"][1], S["cor"][1], S["oi"][1], S["pti"][1], S["tax"][1], S["ni"][1], b1, fr]}
    return v


def W(f, *qs):
    p = D[f]
    return " ".join("'" + quote(p, q) + "'" for q in qs) + f" (FY{f[1:]} 10-K)"


AWS = ("Amazon Web Services (“AWS”) provides a distributed computing infrastructure platform for business operations, or what is commonly "
       "referred to as a \"cloud\" computing service.")
ECOM = {"F2017": "As our international offering evolves, we are managing and adjusting our business to address varied content offerings, "
                 "consumer customs and practices, in particular those dealing with e-commerce and internet video, as well as differing legal "
                 "and regulatory environments.",
        "F2019": "As our international offering evolves, we are managing and adjusting our business to address varied content offerings, "
                 "consumer customs and practices, in particular those dealing with e-commerce and streaming video, as well as differing "
                 "legal and regulatory environments."}
ECOM["F2018"], ECOM["F2020"] = ECOM["F2017"], ECOM["F2019"]
ECOMP = {"F2017": "Traditional providers of entertainment video, including broadcasters and cable network operators, as well as internet "
                  "based e-commerce or entertainment video providers are increasing their internet-based video offerings.",
         "F2019": "Traditional providers of entertainment video, including broadcasters and cable network operators, as well as internet "
                  "based e-commerce or entertainment video providers are increasing their streaming video offerings."}
ECOMP["F2018"], ECOMP["F2020"] = ECOMP["F2017"], ECOMP["F2019"]
COMP = {"F2017": "We compete against other entertainment video providers, such as multichannel video programming distributors (\"MVPDs\"), "
                 "internet-based content providers (including those that provide pirated content), video gaming providers and DVD retailers "
                 "and more broadly against other sources of entertainment that our members could choose in their moments of free time.",
        "F2019": "We compete against other entertainment video providers, such as multichannel video programming distributors (\"MVPDs\"), "
                 "streaming entertainment providers (including those that provide pirated content), video gaming providers and more broadly "
                 "against other sources of entertainment that our members could choose in their moments of free time.",
        "F2020": "We compete against other entertainment video providers, such as multichannel video programming distributors (“MVPDs”), "
                 "streaming entertainment providers (including those that provide pirated content), video gaming providers and more broadly "
                 "against other sources of entertainment that our members could choose in their moments of free time."}
COMP["F2018"] = COMP["F2017"]
OPEN = {"F2017": "Netflix, Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading internet television network with over 117 "
                 "million streaming memberships in over 190 countries enjoying more than 140 million hours of TV shows and movies per day, "
                 "including original series, documentaries and feature films.",
        "F2018": "Netflix, Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading internet entertainment service with over 139 "
                 "million paid memberships in over 190 countries enjoying TV series, documentaries and feature films across a wide variety "
                 "of genres and languages.",
        "F2019": "Netflix, Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading subscription streaming entertainment "
                 "service with over 167 million paid streaming memberships in over 190 countries enjoying TV series, documentaries and "
                 "feature films across a wide variety of genres and languages.",
        "F2020": "Netflix, Inc. (“Netflix”, “the Company”, “registrant”, “we”, or “us”) is one of the world’s leading entertainment services "
                 "with approximately 204 million paid memberships in over 190 countries enjoying TV series, documentaries and feature films "
                 "across a wide variety of genres and languages."}
COMPETE = {"F2017": "The market for entertainment video is intensely competitive and subject to rapid change.",
           "F2018": "The market for entertainment video is intensely competitive and subject to rapid change.",
           "F2019": "The market for streaming entertainment is intensely competitive and subject to rapid change.",
           "F2020": "The market for video entertainment is intensely competitive and subject to rapid change."}
BUS = {"F2017": "internet television network: streaming in over 190 countries, DVDs by mail in the U.S.",
       "F2018": "internet entertainment service: streaming in over 190 countries, DVDs by mail in the U.S.",
       "F2019": "subscription streaming entertainment service: streaming in over 190 countries, DVDs by mail in the U.S.",
       "F2020": "entertainment service: streaming in over 190 countries, DVDs by mail in the U.S."}
DIV = {"F2017": "We have not declared or paid any cash dividends, and we have no present intention of paying any cash dividends in the "
                "foreseeable future.",
       "F2018": "The Company does not anticipate paying any cash dividends in the foreseeable future and therefore uses an expected dividend "
                "yield of zero in the option valuation model.",
       "F2020": "We have never declared or paid any cash dividends on our capital stock, and we do not currently anticipate paying any cash "
                "dividends in the foreseeable future."}
DIV["F2019"] = DIV["F2018"]
SUBL = {"F2017": r"Global streaming memberships( \(1\))?", "F2018": "Global streaming paid memberships at end of period",
        "F2019": "Global streaming paid memberships at end of period", "F2020": "Global streaming paid memberships at end of period"}
V = []
for f, years in (("F2017", [2017, 2016, 2015, 2014, 2013]), ("F2018", [2018, 2017, 2016, 2015, 2014]),
                 ("F2019", [2019, 2018, 2017, 2016, 2015]), ("F2020", [2020, 2019, 2018, 2017, 2016])):
    why = W(f, OPEN[f], COMPETE[f], COMP[f])
    if f == "F2020":
        cr = W(f, "As our cash provided by operating activities grows and exceeds our minimum cash needs, our future capital allocation may "
                  "include stock repurchase programs.") + "; no repurchase program yet and no dividend"
    else:
        assert "repurchase" not in text(D[f])[0].lower(), f
        cr = f"no repurchase: the FY{f[1:]} 10-K names no repurchase program (the 2010 program expired at the end of 2012); no dividend"
    V.append(vintage(f, years, SUBL[f], why, BUS[f], cr, DIV[f], W(f, AWS), W(f, ECOM[f]), W(f, ECOMP[f]), W(f, COMP[f])))
for f in TENK:
    t = text(D[f])[0].lower()
    assert "cyclical" not in t, f                  # no 10-K calls the business cyclical: DURABLE (the MU rule)
    assert "climate" not in t and "greenhouse" not in t and "oil and gas" not in t, f      # no energy reserves or climate words
    assert "electric vehicle" not in t and "crypto" not in t and "bitcoin" not in t and "blockchain" not in t, f   # EV, CRYPTO
    assert "dvd" in t, f

# ── debt: the 8-Ks that change the balance text (display only) ──────────────────────────────────────────────────────────────────
OLDNOTES = "the senior notes of the earlier debt 8-K filings (5.375% due 2021 to 4.875% due 2028, with €1.3 billion of 3.625% notes due 2027)"
DEBT = []
for acc, sid, title, q, note in (
        ("0001193125-18-134734", "NF80", "Netflix 8-K of 2018-04-26 (Items 1.01, 2.03, 8.01): the 5.875% Senior Notes due 2028",
         "relating to the sale by the Company of $1.9 billion aggregate principal amount of its 5.875% Senior Notes due 2028",
         OLDNOTES + " and $1.9 billion of 5.875% Senior Notes due 2028 (sold under the purchase agreement of 2018-04-23); a $500 million "
         "unsecured revolving credit facility"),
        ("0001193125-18-309073", "NF83", "Netflix 8-K of 2018-10-26 (Items 1.01, 2.03, 8.01): the 6.375% Senior Notes due 2029 and the "
                                         "4.625% Senior Notes due 2029",
         "relating to the sale by the Company of $800.0 million aggregate principal amount of its 6.375% Senior Notes due 2029",
         OLDNOTES + ", $1.9 billion of 5.875% notes due 2028, and $800.0 million of 6.375% and €1.1 billion of 4.625% Senior Notes due 2029 "
         "(sold under the purchase agreements of 2018-10-23); a $500 million unsecured revolving credit facility"),
        ("0001193125-19-094705", "NF87", "Netflix 8-K of 2019-04-01 (Item 1.01): the First Amendment to the revolving credit agreement",
         "an increase in the size of the lender’s commitments from $500,000,000 to $750,000,000",
         OLDNOTES + ", $1.9 billion of 5.875% notes due 2028, and $800.0 million of 6.375% and €1.1 billion of 4.625% notes due 2029; a $750 "
         "million unsecured revolving credit facility maturing 2024 (the amendment of 2019-03-29)"),
        ("0001193125-19-125758", "NF89", "Netflix 8-K of 2019-04-29 (Items 1.01, 2.03, 8.01): the 5.375% Senior Notes due 2029 and the "
                                         "3.875% Senior Notes due 2029",
         "relating to the sale by the Company of $900.0 million aggregate principal amount of its 5.375% Senior Notes due 2029",
         OLDNOTES + ", the 2028 and 2029 notes of the 2018 debt 8-K filings, and $900.0 million of 5.375% and €1.2 billion of 3.875% Senior Notes "
         "due 2029 (sold under the purchase agreements of 2019-04-24); a $750 million unsecured revolving credit facility"),
        ("0001193125-19-274766", "NF92", "Netflix 8-K of 2019-10-25 (Items 1.01, 2.03, 8.01): the 4.875% Senior Notes due 2030 and the "
                                         "3.625% Senior Notes due 2030",
         "relating to the sale by the Company of $1.0 billion aggregate principal amount of its 4.875% Senior Notes due 2030",
         OLDNOTES + ", the 2028 and 2029 notes of the 2018 and 2019 debt 8-K filings, and $1.0 billion of 4.875% and €1.1 billion of 3.625% Senior "
         "Notes due 2030 (sold under the purchase agreements of 2019-10-22); a $750 million unsecured revolving credit facility"),
        ("0001193125-20-123239", "NF96", "Netflix 8-K of 2020-04-28 (Items 1.01, 2.03, 8.01): the 3.625% Senior Notes due 2025 and the "
                                         "3.000% Senior Notes due 2025",
         "relating to the sale by the Company of $500 million aggregate principal amount of its 3.625% Senior Notes due 2025",
         OLDNOTES + ", the 2028 to 2030 notes of the 2018 and 2019 debt 8-K filings, and $500 million of 3.625% and €470 million of 3.000% Senior "
         "Notes due 2025 (sold under the purchase agreements of 2020-04-23); a $750 million unsecured revolving credit facility"),
        ("0001193125-21-193187", "NF102", "Netflix 8-K of 2021-06-17 (Items 1.01, 2.03): the Second Amendment to the revolving credit "
                                          "agreement",
         "an increase in the size of the lenders’ commitments from $750,000,000 to $1,000,000,000",
         "the senior notes of the debt 8-K filings to 2020 (due 2021 to 2030, dollar and euro); a $1 billion unsecured revolving credit facility "
         "maturing 2026 (the amendment of 2021-06-17)")):
    src(sid, acc, title, "the balance text (display only)")
    DEBT.append({"published": SOURCES[sid]["published"], "source": sid, "quote": quote(path(acc, "8-K__*.rows.txt"), q), "note": note})
for acc, q in (("0001193125-18-309073", "relating to the sale by the Company of €1.1 billion aggregate principal amount of its 4.625% Senior "
                                        "Notes due 2029"),
               ("0001193125-19-125758", "relating to the sale by the Company of €1.2 billion aggregate principal amount of its 3.875% Senior "
                                        "Notes due 2029"),
               ("0001193125-19-274766", "relating to the sale by the Company of €1.1 billion aggregate principal amount of its 3.625% Senior "
                                        "Notes due 2030"),
               ("0001193125-20-123239", "€470 million aggregate principal amount of its 3.000% Senior Notes due 2025"),
               ("0001193125-19-094705", "provides for an extension of the maturity date of the loans from July 27, 2022 to March 29, 2024"),
               ("0001193125-21-193187", "provides for an extension of the maturity date of the loans from March 29, 2024 to June 17, 2026")):
    quote(path(acc, "8-K__*.rows.txt"), q)

# ── repurchases: the authorization of March 2021 and the letters' repurchase sentences (display only; no repurchase before 2021) ──
for qq in QS:
    lines = text(R[qq])[1]
    has = [ln for ln in lines if ln.startswith("Repurchases of common stock |")]
    assert bool(has) == (qq in ("Q2 2021", "Q3 2021")), qq
BUYBACK = [
    {"published": pub(REL["Q1 2021"][0])[0], "source": REL["Q1 2021"][1],
     "quote": quote(path(REL["Q1 2021"][0], "8-K__*.rows.txt"), "In March 2021, our Board of Directors authorized the repurchase of up to $5 "
                    "billion of our common stock, with no expiration date."),
     "note": ("a $5 billion repurchase authorization of March 2021 with no expiration date (the 8-K of 2021-04-20, Item 8.01): '"
              + quote(R["Q1 2021"], "We expect our buyback program will begin this quarter.") + "' (Q1 2021 letter)")},
    {"published": pub(REL["Q2 2021"][0])[0], "source": REL["Q2 2021"][1],
     "quote": quote(R["Q2 2021"], "We also repurchased 1m shares for $500 million (at an average per share price of about $500) under our $5 "
                    "billion share authorization."),
     "note": "the $5 billion authorization of March 2021: 1m shares repurchased for $500 million in Q2 2021 (Q2 2021 letter)"},
    {"published": pub(REL["Q3 2021"][0])[0], "source": REL["Q3 2021"][1],
     "quote": quote(R["Q3 2021"], "During the quarter, we repurchased 0.2m shares for $100 million."),
     "note": ("the $5 billion authorization of March 2021: 1m shares for $500 million in Q2 2021 and 0.2m shares for $100 million in Q3 "
              "2021 (Q2 and Q3 2021 letters)")}]

# ── assemble: the base sheet unchanged, the new facts appended ────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2021 by retro/generators/nflx/gen_nflx_1821.py (retro/README.md, 'NFLX 2018-2021'; a full-data "
                            "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-11-30); every earlier fact unchanged.")
F["sources"].update(SOURCES)
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["debt"] += DEBT
assert "buyback_programs" not in BASE
F["buyback_programs"] = BUYBACK
for k in ("listing", "fiscal_calendar", "price_basis", "fy2005_mirror_test", "rule_t", "dividends", "events", "company_names",
          "distributions", "splits", "guidance_policy"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "debt"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(START <= x["published"] <= CUT for k in ("history_vintages", "prints", "guides", "debt") for x in F[k][len(BASE0[k]):])
# each print's year-ago revenues equal the earlier letter's own quarter, as printed (the CRM cross-check), and the quarter before too
for p in PRINTS:
    for y0, key in ((YA(p["quarter"]), "sales_prior_k"), (PQ(p["quarter"]), "sales_prev_q_k")):
        assert ALL_PRINTS[y0]["raw"]["sales_k"] == p["raw"][key], (p["quarter"], y0)
# each Q4 letter's year equals the 10-K that follows; each letter's summary-table revenue equals its statement (in millions)
for p in PRINTS:
    if p.get("fy_actual"):
        v = next((v for v in V if v["fy_label"] == p["fy_actual"]["fy_label"]), None)
        if v:
            y = str(p["fy"])
            assert (v["eps_normalized"][y], v["revenue_usd_b"][y], v["diluted_shares_m"][y]) == \
                (p["fy_actual"]["eps_normalized"], p["fy_actual"]["revenue_usd_b"], p["fy_actual"]["diluted_shares_m"]), p["quarter"]
    t, hdr, _ = summary(p["quarter"])
    tot = TOP if TOP in t else next(b for b in t if b.lower().startswith("total (including dvd)"))
    assert abs(num(t[tot]["Revenue"][hdr.index(QLAB(p["quarter"]))]) - p["raw"]["sales_k"] / 1000) < 0.6, p["quarter"]
out = A.out or os.path.join(REPO, "retro", "facts", "NFLX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(F, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_nflx_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SOURCES)} sources, +{len(DEBT)} debt, "
      f"+{len(BUYBACK)} buyback facts; {sum(len(v) for v in CHECK.values())} checklist strings -> {ck}")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["subs_m"], p["subs_pct"], p["gross_margin_bp"], p["op_margin"], p["op_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["prev_fy_sub_growth"], v["tax_rate"])
for rel, m in REVIEW:
    print("REVIEW", rel, m[:400])
for g in GUIDES:
    print(g["published"], g["doc"], g["fy"], g.get("quarter"), g.get("yoy_pct"), g.get("op_margin_guide"), (g.get("quote") or g.get("display"))[:90])
