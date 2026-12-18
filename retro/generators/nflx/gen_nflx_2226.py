#!/usr/bin/env python3
"""Extend retro/facts/NFLX.json with 2022-2026 (the facts public from 2022-01-01 to 2026-11-27) from Netflix, Inc.'s own filings.

The 2008-2021 sheet (gen_nflx.py, gen_nflx_1013.py, gen_nflx_1417.py, then gen_nflx_1821.py) is the base: every earlier source, print,
guide, vintage, split, debt fact, repurchase fact, the guidance-policy list and the rule-T block are asserted unchanged, and this script
only appends (one split record, the ten-for-one split of 2025, joins `splits`). As before, every raw figure is read from its labelled row
of a named table in its own filing (the row text is kept in the fact and written to the verbatim checklist), every column by the
position its header gives (the header asserted), every rate, margin and change computed, and every quoted sentence asserted word for
word in its own filing. Only filings accepted on or before 2026-11-27 are read. The downloads (keep them outside the repo, e.g. in the
session scratchpad):

    python3 retro/tools/edgar.py index 1065280 <dir>
    python3 retro/tools/edgar.py fetch 1065280 <dir> --from 2002-01-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-Q 424B4

    python3 -I retro/generators/nflx/gen_nflx.py --filings <dir> --out <s>/b0809.json        # the 2008-2009 sheet
    python3 -I retro/generators/nflx/gen_nflx_1013.py --filings <dir> --base <s>/b0809.json --out <s>/b1013.json
    python3 -I retro/generators/nflx/gen_nflx_1417.py --filings <dir> --base <s>/b1013.json --out <s>/b1417.json
    python3 -I retro/generators/nflx/gen_nflx_1821.py --filings <dir> --base <s>/b1417.json --out <s>/b1821.json
    python3 -I retro/generators/nflx/gen_nflx_2226.py --filings <dir> --base <s>/b1821.json [--out retro/facts/NFLX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_nflx_2226.json

What is new against 2018-2021 (retro/README.md, "NFLX 2022-2026"): the 10-Ks reserve Item 6, so each vintage takes three years from its
statement of operations (EPS, revenues, diluted shares) and carries the earlier years from the latest earlier vintage, the ten fiscal
years to the latest one; the year-end paid memberships come from the MD&A's performance highlights (none in the FY2025 10-K), free cash
flow from the MD&A's table (FY2021-FY2023) or, where the 10-K prints none (FY2024, FY2025), derived from the statement of cash flows
the way the letters define it; the letters stop reporting paid memberships from Q1 2025 (the subscriber signal n/r); the ten-for-one split
effective 2025-11-17 is the third `splits` record; the fiscal-year revenue guides in dollars set the segment bridge only.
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
START, CUT = "2022-01-01", "2026-11-27"
CIK = 1065280
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("NFLX")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
YSPLITS = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v
           for v in chart.get("events", {}).get("splits", {}).values()}
# one split inside the range, Yahoo's 10:1 of 2025-11-17: encoded below (SPLIT)
assert [d for d in YSPLITS if START <= d <= CUT] == ["2025-11-17"], YSPLITS
assert (YSPLITS["2025-11-17"]["numerator"], YSPLITS["2025-11-17"]["denominator"]) == (10.0, 1.0)
assert CUT in TDAYS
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


def sentence(p, pat):
    """The one sentence of a filing (whitespace collapsed) that matches `pat` (a regex), asserted unique; quoted."""
    ss = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z•])", text(p)[0]) if re.search(pat, s)]
    ss = list(dict.fromkeys(ss))
    assert len(ss) == 1, (os.path.basename(p), pat, [s[:100] for s in ss])
    s = ss[0]
    s = re.sub(r"^(Item 1\.Business ABOUT US |COMPETITION |Dividend Policy )", "", s)
    return quote(p, s)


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
REL = {"Q4 2021": ("0001065280-22-000035", "NF105"), "Q1 2022": ("0001065280-22-000144", "NF107"),
       "Q2 2022": ("0001065280-22-000256", "NF108"), "Q3 2022": ("0001065280-22-000367", "NF109"),
       "Q4 2022": ("0001065280-23-000034", "NF110"), "Q1 2023": ("0001065280-23-000119", "NF112"),
       "Q2 2023": ("0001065280-23-000197", "NF113"), "Q3 2023": ("0001065280-23-000272", "NF114"),
       "Q4 2023": ("0001065280-24-000029", "NF115"), "Q1 2024": ("0001065280-24-000127", "NF117"),
       "Q2 2024": ("0001065280-24-000199", "NF118"), "Q3 2024": ("0001065280-24-000286", "NF120"),
       "Q4 2024": ("0001065280-25-000033", "NF121"), "Q1 2025": ("0001065280-25-000175", "NF123"),
       "Q2 2025": ("0001065280-25-000322", "NF124"), "Q3 2025": ("0001065280-25-000404", "NF125"),
       "Q4 2025": ("0001065280-26-000033", "NF130"), "Q1 2026": ("0001065280-26-000137", "NF133"),
       "Q2 2026": ("0001065280-26-000211", "NF135"), "Q3 2026": ("0001065280-26-000290", "NF137")}
EXTRA_801 = {"Q3 2023": "; Item 8.01: the September 2023 repurchase authorization",
             "Q1 2024": "; Item 8.01: the revolving credit agreement of 2024-04-12",
             "Q4 2024": "; Item 8.01: the December 2024 repurchase authorization"}
for qq, (acc, sid) in REL.items():
    assert "2.02" in ROWS[acc][5], qq
    assert ("8.01" in ROWS[acc][5]) == (qq in EXTRA_801), qq
    src(sid, acc, f"Netflix {qq} letter to shareholders (8-K, exhibit 99.1)",
        f"{qq} print: statements of operations, balance sheet and cash flows; the summary table and its forecast column for the next "
        "quarter; the letter's words on the year's operating margin and revenue" + EXTRA_801.get(qq, ""))
TENK = {"F2021": ("0001065280-22-000036", "NF106"), "F2022": ("0001065280-23-000035", "NF111"),
        "F2023": ("0001065280-24-000030", "NF116"), "F2024": ("0001065280-25-000044", "NF122"),
        "F2025": ("0001065280-26-000034", "NF131")}
for f, (acc, sid) in TENK.items():
    src(sid, acc, f"Netflix FY{f[1:]} 10-K", f"history vintage FY{f[1:]} (the statements of operations, the MD&A's performance "
        "highlights and free cash flow, the balance sheet); the 'why'")
SPLIT_ACC = "0001065280-25-000407"
src("NF126", SPLIT_ACC, "Netflix 8-K of 2025-10-30 (Item 8.01): the ten-for-one forward stock split",
    "the split record (effective 2025-11-17, Yahoo's split date)")
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
D = {f: path(acc, "10-K__*.rows.txt") for f, (acc, _) in TENK.items()}
K8 = {qq: path(acc, "8-K__*.rows.txt") for qq, (acc, _) in REL.items()}

# ── the summary table at the head of each letter: the five quarters and the next quarter's forecast column ──────────────────────
QLAB = lambda qq: f"Q{qq[1]}'{qq[-2:]}"          # 'Q1 2022' -> "Q1'22" (the table's labels, spaces removed)
TOP = "(consolidated)"                              # every row of the table (no block headings from the Q4 2018 letter)


def summary(qq):
    """The letter's summary table: {block: {row label: values}}, its header's column labels (spaces removed) and the raw lines."""
    p = R[qq]
    lines = text(p)[1]
    i = next(j for j, ln in enumerate(lines) if ln.startswith("(in millions except per share data"))
    hdr = [c.replace(" ", "") for c in lines[i].split(" | ")[1:]]
    CHECK.setdefault(p, []).append(lines[i])
    out, raw, blk = {TOP: {}}, {TOP: {}}, TOP
    for ln in lines[i + 1:]:
        if " | " not in ln:
            assert not ln.endswith(":"), (qq, "a block heading in the summary table", ln)
            break
        cells = [c.strip() for c in ln.split(" | ")]
        lab = cells[0].rstrip("*")
        raw[blk][lab] = ln
        out[blk][lab] = cells[1:]
    return out, hdr, raw


def cell(qq, lab, col):
    """One number of the summary table: row `lab` (regex), column label `col`; the row added to the checklist."""
    t, hdr, raw = summary(qq)
    lb = next(k for k in t[TOP] if re.fullmatch(lab, k))
    CHECK.setdefault(R[qq], []).append(raw[TOP][lb])
    return num(t[TOP][lb][hdr.index(col)]), raw[TOP][lb]


# ── the prints ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
MONTH = {3: "March 31", 6: "June 30", 9: "September 30", 12: "December 31"}
PR = {}
for qq in REL:
    q, fy = int(qq[1]), int(qq[3:])
    m = 3 * q
    PR[qq] = (fy, q, f"{fy}-{m:02d}-{31 if m in (3, 12) else 30}")
QS = list(PR)
NEXT = {q: (QS[i + 1] if i + 1 < len(QS) else "Q4 2026") for i, q in enumerate(QS)}
NEXT = {q: f"{n} print ({['April', 'July', 'October', 'January'][int(n[1]) - 1]})" for q, n in NEXT.items()}
STMT = r"^Consolidated Statements of Operations$"
YA = lambda qq: f"Q{qq[1]} {int(qq[3:]) - 1}"
PQ = lambda qq: f"Q{4 if qq[1] == '1' else int(qq[1]) - 1} {int(qq[3:]) - (1 if qq[1] == '1' else 0)}"
SUBS_PAID = ("global streaming paid memberships at the quarter end: the 'Global Streaming Paid Memberships' row of the letter's summary "
             "table, against the year-ago quarter's column of the same table (the count read from the Q4 2018 letter)")
STOP_Q = quote(R["Q1 2024"], "It’s why we stopped providing quarterly paid membership guidance in 2023 and, starting next year with our "
               "Q1'25 earnings, we will stop reporting quarterly membership numbers and ARM.")
SUBS_NR = ("global streaming paid memberships: not reported from Q1 2025 (n/r: '" + STOP_Q + "', the Q1 2024 letter); the summary table "
           "has no membership row")
CHURN_NR = ("churn and subscriber acquisition cost: not reported from Q1 2012 (n/r: 'in 2012, we will cease providing gross subscriber "
            "additions, subscriber acquisition costs, and churn', the Q4 2010 letter)")


def hdr_cols(qq):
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
         "eps": get("Diluted", after=r"^Earnings per share\*?:"),
         "shares": get("Diluted", after=r"^Weighted[- ]average .*outstanding\*?:?$"),
         "cash": get("Cash and cash equivalents", anchor=r"Consolidated Balance Sheets")}
    bs = next(k for k in range(i0, len(lines)) if re.search(r"Consolidated Balance Sheets", lines[k]))
    end = next(k for k in range(bs, len(lines)) if lines[k].startswith("Total current assets"))
    if any(ln.startswith("Short-term investments |") for ln in lines[bs:end]):
        s["sti"] = get("Short-term investments", anchor=r"Consolidated Balance Sheets")
    else:
        s["sti"] = ([0.0], None)
    for k in range(len(s["tax"][0])):        # the provision's sign differs between letters: the expense is pre-tax income less net income
        assert abs(abs(s["pti"][0][k] - s["ni"][0][k]) - abs(s["tax"][0][k])) < 1.5, (qq, k)
    return s


SPLIT_EFF = "2025-11-17"
SPLIT_NOTE_Q = quote(R["Q4 2025"], "Share and per share amounts have been retroactively adjusted to reflect the ten-for-one forward stock "
                     "split which was effected on November 14, 2025.")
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
    has_subs = any(k == "Global Streaming Paid Memberships" for k in t[TOP])
    assert has_subs == ((fy, q) <= (2024, 4)), qq       # the letters stop reporting memberships from Q1 2025
    r1 = None
    if has_subs:
        m1, r1 = cell(qq, r"Global Streaming Paid Memberships", QLAB(qq))
        m0, _ = cell(qq, r"Global Streaming Paid Memberships", QLAB(YA(qq)))
        raw["subs_k"], raw["subs_prior_k"] = round(m1 * 1000, 1), round(m0 * 1000, 1)
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    pd_ = dt.date.fromisoformat(pubd)
    gnote = ("gross margin: revenues less cost of revenues (the statement prints cost of revenues in one line and no gross profit row, as "
             "from Q4 2012; from Q4 2018 on the basis of the 8-K of 2019-01-02, both columns)")
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{dt.date.fromisoformat(ROWS[acc][0]):%b %d}",
          "release_time": (f"after the close on {dt.datetime.fromisoformat(ROWS[acc][1].replace('Z', '+00:00')).astimezone(ET):%b %d}: "
                           f"8-K {when.split(',')[0]}; "
                           f"public before the open of the next trading day {pubd}"),
          "period_end": pe, "raw": raw,
          "rows": {**{k: s[k][1] for k in s if s[k][1]}, **({"subs": r1} if r1 else {})},
          "header": [hdr_cols(qq)[0]],
          "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(raw["sales_prior_k"], raw["sales_k"]),
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]),
          "subs_m": round(raw["subs_k"] / 1000, 3) if has_subs else None,
          "subs_pct": pct1(raw["subs_prior_k"], raw["subs_k"]) if has_subs else None,
          "churn_pct": None, "churn_bp": None, "sac_usd": None, "sac_pct": None,
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": round((gm - gm0) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1),
          "eps_q": v("eps", c), "eps_q_prior": v("eps", ya), "diluted_shares_m": round(v("shares", c) / 1000, 3),
          "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "sales_note": (f"revenues ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before (the statement of operations)"),
          "subs_note": ((f"global streaming paid memberships {raw['subs_k'] / 1000:.2f}M at the quarter end vs {raw['subs_prior_k'] / 1000:.2f}M "
                         f"a year earlier ({SUBS_PAID})") if has_subs else SUBS_NR) + "; " + CHURN_NR,
          "eps_note": f"GAAP diluted EPS ${v('eps', c):.2f} vs ${v('eps', ya):.2f}; " + nongaap(qq),
          "shares_note": f"diluted shares {v('shares', c) / 1000:,.1f}M",
          "next_print": NEXT[qq],
          "gross_margin_note": gnote}
    if has_subs:
        pr["subs_paid"] = True
    else:
        pr["subs_nr"] = True
    if pubd > SPLIT_EFF:          # the statements after the split are on the new basis, both columns
        pr["eps_note"] += f"; '{SPLIT_NOTE_Q if qq == 'Q4 2025' else quote(R[qq], 'ten-for-one')}' (the letter's per-share basis)"
    if qq == "Q1 2026":
        pr["note"] = ("Q1 2026 net income includes the Warner Bros. termination fee below operating income: '" + quote(
            R[qq], "Diluted EPS for the quarter amounted to $1.23 vs. $0.66 in Q1’25 (+86% year over year), above our forecast of $0.76, "
            "driven by higher-than-projected operating income and the $2.8B termination fee related to the Warner Bros. transaction, which "
            "was recognized in “interest and other income.”") + "' (the quarter's EPS is display only)")
    if qq == "Q3 2025":
        pr["note"] = ("Q3 2025 cost of revenues includes the Brazilian non-income tax expense: '" + quote(
            R[qq], "This expense was not included in our prior guidance forecast but was identified as a potential exposure in our prior "
            "10-Q and 10-K filings.") + "' ('approximately $619 million', in the quarter's operating margin as reported)")
        quote(R[qq], "we incurred an expense in Q3’25 of approximately $619 million related to an ongoing dispute with Brazilian tax "
              "authorities regarding certain non-income tax assessments")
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
        if not has_subs:
            pr["fy_actual"]["sub_growth_nr"] = "n/r (paid memberships not reported from Q1 2025)"
    PRINTS.append(pr)

# ── guides: the next quarter's forecast column, and the letters' fiscal-year words in numbers ───────────────────────────────────
OLD_PRINTS = {p["quarter"]: p for p in BASE["prints"]}
ALL_PRINTS = {**OLD_PRINTS, **{p["quarter"]: p for p in PRINTS}}
POINT_NOTE = ("the letter's internal forecast, a point (a one-value guide, the PYPL rule): 'This is our raw internal best-guess forecast, "
              "so we should land above it sometimes and below it sometimes.' (the Q4 2013 letter)")
NOTE_DVD = "Note: Figures are consolidated, including DVD."
GUIDES = []
for rel in QS:
    gq = NEXT[rel].split(" print")[0]
    t, hdr, raw = summary(rel)
    fc = QLAB(gq) + "Forecast"
    assert hdr[-1] == fc, (rel, hdr)
    j = len(hdr) - 1
    pubd, sid = pub(REL[rel][0])[0], REL[rel][1]
    T = t[TOP]
    assert len(T["Revenue"]) == len(hdr), rel
    ni_lab = next(k for k in T if re.fullmatch(r"Net Income", k))
    eps_lab = next(k for k in T if re.fullmatch(r"(Diluted )?EPS", k))
    om_lab = next(k for k in T if re.fullmatch(r"Operating Margin", k))
    disp = (f"{gq} forecast: operating margin {T[om_lab][j]}, net income ${num(T[ni_lab][j]):,.0f}M, diluted EPS "
            f"${num(T[eps_lab][j]):.2f} (the quarter's figures, display only)")
    for lab in (ni_lab, eps_lab, om_lab, "Revenue"):
        CHECK.setdefault(R[rel], []).append(raw[TOP][lab])
    lv = num(T["Revenue"][j])
    yq = YA(gq)
    p0 = ALL_PRINTS[yq]
    prior_m = round(p0["raw"]["sales_k"] / 1000, 3)
    if NOTE_DVD in text(R[rel])[0]:
        blk_name = f"the consolidated table ('{quote(R[rel], NOTE_DVD)}')"
    else:      # the note leaves the table with the DVD service (ended 2023-09-29): every figure is the company's total
        blk_name = "the summary table (consolidated)"
    GUIDES.append({"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": f"{rel} letter", "quarter": gq, "level_stated": True,
                   "level_m": [lv, lv], "prior_label": yq, "prior_sales_m": prior_m, "prior_source": p0["source"],
                   "prior_row": p0["rows"]["rev"], "yoy_pct": [round((lv / prior_m - 1) * 100 + 0.0, 1)] * 2,
                   "quote": f"{blk_name}: Revenue {T['Revenue'][j]} in the {fc.replace('Forecast', ' Forecast')} column",
                   "display": disp, "note": POINT_NOTE})
# the letters' words on the fiscal year: no EPS or net income range in any letter; the full-year operating margin target is method r2's
# guided step (the FY2010, FY2017 and 2018-2021 target rule), a range read at its midpoint; words that restate a target keep the last
# numbers (step 4's rule); a fiscal-year revenue range or point in dollars sets the segment bridge's total only (display), a revenue
# growth rate stays words
YW = [  # (letter, fiscal year, margin sentence or None, (lo, hi) or None, revenue sentence or None, revenue $B (lo, hi) or None, words)
    ("Q4 2021", 2022, "For 2022, we are currently targeting an operating margin of 19%-20% (assuming no material swings in foreign currency "
                      "from current levels).", (19.0, 20.0), None, None, None),
    ("Q1 2022", 2022, "We still target a 19%-20% operating margin for the full year 2022, assuming no material swings in F/X rates from when "
                      "we set this goal in January of 2022.", (19.0, 20.0), None, None, None),
    ("Q2 2022", 2022, "We continue to expect full year 2022 operating margin of 19%-20%, excluding the unanticipated $150m of restructuring "
                      "costs in Q2 noted above and the material movement in F/X from January 2022, as our guidance was set based on F/X "
                      "at that time", (19.0, 20.0), None, None, None),
    ("Q3 2022", 2022, "As a reminder, our 2022 and 2023 operating margin target of 19%-20% is based on F/X rates in January 2022, as we "
                      "discussed in our Q4’21 letter", (19.0, 20.0), None, None,
     "We’re on track to meet this F/X neutral operating margin objective for 2022 (excluding the $150m of restructuring costs in Q2) and "
     "for 2023."),
    ("Q3 2022", 2023, "As a reminder, our 2022 and 2023 operating margin target of 19%-20% is based on F/X rates in January 2022, as we "
                      "discussed in our Q4’21 letter", (19.0, 20.0), None, None, None),
    ("Q4 2022", 2023, "Rolling forward to F/X rates as of January 1, 2023, this translates into a FY23 operating margin target of 18%-20%.",
     (18.0, 20.0), None, None, None),
    ("Q1 2023", 2023, "We’re still targeting a 2023 operating margin of 18%-20%, based on F/X rates as of January 1, 2023.", (18.0, 20.0),
     None, None, None),
    ("Q2 2023", 2023, "We’re still targeting a full year 2023 operating margin of 18%-20%, based on F/X rates as of January 1, 2023, up from "
                      "17.8% in FY22.", (18.0, 20.0), None, None, None),
    ("Q3 2023", 2023, "In terms of profitability, we’re updating our FY23 operating margin guidance forecast to 20%, the high end of our prior "
                      "18% to 20% forecast (based on F/X rates as of 1/1/23).", (20.0, 20.0), None, None, None),
    ("Q3 2023", 2024, "Assuming no material swing in F/X rates, we currently expect an operating margin in FY24 of 22% to 23%.", (22.0, 23.0),
     None, None, None),
    ("Q4 2023", 2024, "We are increasing our full year 2024 operating margin forecast from 22%-23% to 24% (based on F/X rates as of January "
                      "1, 2024).", (24.0, 24.0), None, None, None),
    ("Q1 2024", 2024, "We now expect FY24 operating margin of 25%, based on F/X rates as of January 1, 2024, up from our prior forecast of "
                      "24%.", (25.0, 25.0), None, None,
     "For the full year 2024, we expect healthy revenue growth of 13% to 15%, based on F/X rates at the end of Q1’24"),
    ("Q2 2024", 2024, "We also now expect 2024 operating margin of 26% based on F/X rates as of January 1, 2024, up from our prior estimate "
                      "of 25%, due to the improved revenue outlook and ongoing expense discipline.", (26.0, 26.0), None, None,
     "For the full year 2024, based on F/X rates at the end of Q2’24, we now expect revenue growth of 14% to 15%, up from 13% to 15% "
     "previously."),
    ("Q3 2024", 2024, "Given the slightly higher revenue forecast, we’re now forecasting 2024 operating margin of 27% based on F/X rates as "
                      "of 1/1/24 and on a reported basis, up from 26% previously.", (27.0, 27.0), None, None,
     "Our fourth quarter guidance implies that revenue will grow 15% year over year for the full year 2024, at the high end of our prior "
     "14%-15% revenue growth expectation."),
    ("Q3 2024", 2025, "We’re targeting a 2025 operating margin of 28% (also based on F/X rates as of 9/30) vs. our forecast for 27% in 2024; "
                      "after delivering outsized margin improvement in 2024, we want to balance near term margin growth with investing "
                      "appropriately in our business.", (28.0, 28.0),
     "revenue of $43B-$44B, which would represent growth of 11%-13% off of our 2024 revenue guidance of $38.9B.", (43.0, 44.0), None),
    ("Q4 2024", 2025, "With the higher revenue forecast, we’re now targeting a 29% operating margin for 2025, based on F/X rates as of January "
                      "1, 2025, up from our previous forecast of 28% and two points higher than the 27% operating margin in 2024",
     (29.0, 29.0), "Based on January 1, 2025 F/X rates, we now project 2025 revenue of $43.5-$44.5B, $0.5B higher than our prior forecast "
                   "range.", (43.5, 44.5), None),
    ("Q1 2025", 2025, "We’re still targeting a 29% operating margin for 2025 based on F/X rates as of January 1, 2025.", (29.0, 29.0),
     "We continue to forecast 2025 revenue of $43.5B-$44.5B, which assumes healthy member growth, higher subscription pricing and a rough "
     "doubling of our ad revenue, partially offset by F/X net of hedging.", (43.5, 44.5), None),
    ("Q2 2025", 2025, "As a result, we are now targeting a 29.5% operating margin for 2025, based on F/X rates at the beginning of the year, up "
                      "from our prior 29% forecast.", (29.5, 29.5),
     "For 2025, we are increasing our revenue forecast to $44.8B-$45.2B from $43.5B-$44.5B, previously.", (44.8, 45.2),
     "At current F/X rates, this would equate to roughly a 30% operating margin for 2025 on a reported basis."),
    ("Q3 2025", 2025, "We’re now forecasting a 2025 operating margin of 29% (both reported and based on F/X rates as of 1/1/25), vs. our prior "
                      "expectations for a 30% reported operating margin (29.5% based on F/X rates as of 1/1/25) due to the impact of the "
                      "Brazilian tax matter.", (29.0, 29.0),
     "This means that for the full year 2025, we expect $45.1B in revenue (16% growth, 17% on an F/X neutral basis), in-line with our prior "
     "expectations for 15%-16% revenue growth (16%-17% on a F/X neutral basis).", (45.1, 45.1), None),
    ("Q4 2025", 2026, "We’re targeting a 2026 operating margin of 31.5% (based on 1/1/26 F/X rates), up from 29.5% in 2025, which includes "
                      "approximately $275M of acquisition-related expenses.", (31.5, 31.5),
     "For 2026, based on F/X rates as of 1/1/2026, we forecast revenue of $50.7B-$51.7B.", (50.7, 51.7), None),
    ("Q1 2026", 2026, "Similarly, we’re still targeting an operating margin of 31.5% for 2026 based on F/X rates as of January 1, 2026 vs. "
                      "29.5% in 2025.", (31.5, 31.5),
     "Our full year 2026 guidance is unchanged: we forecast 2026 revenue of $50.7B-$51.7B, which represents 12%-14% growth (11%-13% F/X "
     "neutral), driven by continued healthy membership growth, pricing and a projected rough doubling of our ads revenue.", (50.7, 51.7),
     None),
    ("Q2 2026", 2026, "We continue to anticipate an operating margin of 31.5% for 2026 both on a reported basis and based on F/X rates as of "
                      "January 1, 2026 vs. 29.5% in 2025.", (31.5, 31.5),
     "Our 2026 outlook is consistent with our prior forecast: we are narrowing our revenue forecast to $51.0-$51.4B, which represents "
     "13%-14% growth (~12% F/X neutral), driven by growth in memberships and pricing, and a projected rough doubling of our ads revenue to "
     "approximately $3 billion.", (51.0, 51.4), None),
    ("Q3 2026", 2026, "We anticipate an operating margin of 31.5% for 2026 (31.4% based on F/X rates as of January 1, 2026) vs. 29.5% in "
                      "2025.", (31.5, 31.5),
     "Our guidance for Q4 means that for the full year 2026 we expect revenue of $51.1B, or growth of 13% (+12% on a F/X neutral basis).",
     (51.1, 51.1), None)]
for rel, fy, s, om, rs, rv, words in YW:
    s = quote(R[rel], s)
    g = {"fy": fy, "published": pub(REL[rel][0])[0], "source": REL[rel][1], "doc": f"{rel} letter"}
    g["op_margin_guide"] = round(sum(om) / 2, 2)
    if om[0] != om[1]:
        g["op_margin_range"] = list(om)
    g["op_margin_quote"] = s + f" ({rel} letter)"
    if rv:
        g["rev_guide_usd_b"] = list(rv)
        g["rev_quote"] = quote(R[rel], rs)
    disp = f"no FY{fy} EPS or net income range in any letter; the operating margin target in numbers"
    if words:
        disp += f"; words, no field: '{quote(R[rel], words)}'"
    g["display"] = disp
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], g.get("quarter") or "", g["fy"]))
# no letter of the range states a fiscal-year EPS or net income figure: the sentences that name a full year with an EPS or net income
# dollar figure are listed for review and found to be actuals or the quarter's figures (read in the session)
REVIEW = [(rel, m.strip()) for rel in QS for m in re.findall(r"[^.]*full[- ]year[^.]*\.", text(R[rel])[0])
          if re.search(r"(EPS|earnings per share|net income)[^.]*\$\d", m, re.I)]

# ── history vintages: three statement years from each 10-K (Item 6 reserved), the earlier years carried ───────────────────────────
OLDV = BASE["history_vintages"][-1]          # the FY2020 10-K vintage
NEWBASIS = lambda sid: SOURCES[sid]["published"] >= SPLIT_EFF      # a filing after the split states per-share figures on the new basis


def stmt(p, years):
    lines = text(p)[1]
    st = [j for j, ln in enumerate(lines) if re.fullmatch(r"CONSOLIDATED STATEMENTS OF OPERATIONS", ln)][-1]
    yh = next(lines[k] for k in range(st, st + 5) if re.fullmatch(r"\d{4} \| \d{4} \| \d{4}", lines[k]))
    CHECK.setdefault(p, []).append(yh)
    assert [int(x) for x in yh.split(" | ")] == years, (p, yh)
    labels = {"rev": "Revenues", "cor": "Cost of revenues", "oi": "Operating income", "pti": "Income before income taxes",
              "tax": "Provision for income taxes", "ni": "Net income"}
    S = {k: row(p, lab, start=st, n=3)[:2] for k, lab in labels.items()}
    S["eps"] = row(p, "Diluted", start=st, after=r"^Earnings per share:$", n=3)[:2]
    S["shares"] = row(p, "Diluted", start=st, after=r"^Weighted[- ]average (common )?shares( of common stock)? outstanding:$", n=3)[:2]
    for k in range(3):
        assert abs(abs(S["pti"][0][k] - S["ni"][0][k]) - abs(S["tax"][0][k])) < 1.5, (p, k)
    return S, yh


def W(f, *qs):
    p = D[f]
    return " ".join("'" + quote(p, q) + "'" for q in qs) + f" (FY{f[1:]} 10-K)"


V = []
CYC = "the impact of seasonal, cyclical or other shifts in advertising spend, including the impact of macroeconomic conditions;"
DVD_END = quote(D["F2023"], "In April 2023, we announced our plans to discontinue our DVD-by-mail service, and we ceased providing our "
                "mailing services to customers on September 29, 2023.")
for f, years in (("F2021", [2021, 2020, 2019]), ("F2022", [2022, 2021, 2020]), ("F2023", [2023, 2022, 2021]),
                 ("F2024", [2024, 2023, 2022]), ("F2025", [2025, 2024, 2023])):
    p, sid = D[f], TENK[f][1]
    pubd = SOURCES[sid]["published"]
    t = text(p)[0]
    tl = t.lower()
    fy = years[0]
    lbl, pn = f"FY{fy % 100:02d}", f"FY{fy} 10-K"
    S, yh = stmt(p, years)
    prevv = V[-1] if V else OLDV
    eps_n, eps_s, rev_n, sh_n = {}, {}, {}, {}
    for i, y in enumerate(years):
        eps_n[str(y)], eps_s[str(y)] = S["eps"][0][i], sid
        rev_n[str(y)], sh_n[str(y)] = round(S["rev"][0][i] / 1e6, 6), round(S["shares"][0][i] / 1000, 3)
    for y in sorted(prevv["eps_normalized"]):       # a year the statements no longer reach keeps the latest earlier vintage's figures
        if y not in eps_n:
            eps_n[y], eps_s[y] = prevv["eps_normalized"][y], prevv["eps_sources"][y]
            rev_n[y], sh_n[y] = prevv["revenue_usd_b"][y], prevv["diluted_shares_m"][y]
    for y in [str(x) for x in years]:      # a year an earlier vintage reports is unchanged (on the split basis of each filing)
        if y in prevv["eps_normalized"]:
            ps = prevv["eps_sources"][y]
            k = 10 if (NEWBASIS(sid) and not NEWBASIS(ps) if ps in SOURCES else NEWBASIS(sid)) else 1
            assert abs(prevv["eps_normalized"][y] / k - eps_n[y]) < 0.006 and abs(prevv["diluted_shares_m"][y] * k - sh_n[y]) < 0.01 * k \
                and prevv["revenue_usd_b"][y] == rev_n[y], (f, y, k)
    order = sorted(eps_n)[-10:]                       # the ten fiscal years to the latest one
    gone = sorted(eps_n)[:-10]
    title = lambda s: (BASE["sources"].get(s) or SOURCES[s])["title"].replace("Netflix ", "")
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it (" + ", ".join(f"{title(eps_s[y])} for {y}" for y in order)
            + f"; the {pn} reserves Item 6, so {years[-1]}-{years[0]} come from its statement of operations and the earlier years from the "
            "latest earlier vintage): the letters print no non-GAAP EPS (their non-GAAP measures are free cash flow, adjusted EBITDA and "
            "F/X neutral figures), and no year meets the one-off tests, so GAAP stands (the NKE FY2007 and AVGO rule)"
            + ("; the ten fiscal years to the latest one: " + ", ".join(f"FY{y}" for y in gone) + " leave" + ("s" if len(gone) == 1 else "")
               + " with the " + pn if gone else ""))
    # paid memberships at the year end: the MD&A's performance highlights (FY2021-FY2024); none in the FY2025 10-K
    if f != "F2025":
        subs, sr, _ = row(p, r"Paid memberships at end of period( \(\d\))?", n=4)
        sub_growth, subs_basis = pct1(subs[1], subs[0]), "global streaming paid memberships at the year end (the MD&A's highlights)"
    else:
        assert "paid memberships at end of period" not in tl
        subs, sr, sub_growth = None, None, None
        subs_basis = "not reported: the FY2025 10-K's performance highlights give no membership count"
    # free cash flow: the MD&A's table (FY2021-FY2023); FY2024-FY2025 print none, so derived as the letters define it
    if f in ("F2021", "F2022", "F2023"):
        fv, fr, _ = row(p, "Free cash flow", n=5)
        fcf, fcf_note = fv[0], "the company's free cash flow (its reconciliation in the MD&A)"
        fcf_rows = [fr]
    else:
        assert not re.search(r"^Free cash flow \|", "\n".join(text(p)[1]), re.M)
        ocf, orw, _ = row(p, "Net cash provided by operating activities", anchor=r"CONSOLIDATED STATEMENTS OF CASH FLOWS", n=3)
        cap, crw, _ = row(p, "Purchases of property and equipment", anchor=r"CONSOLIDATED STATEMENTS OF CASH FLOWS", n=3)
        fcf = ocf[0] + cap[0]
        fcf_note = ("derived: net cash provided by operating activities less purchases of property and equipment (the statement of cash "
                    "flows; the 10-K prints no free cash flow, and the letters define it so)")
        fcf_rows = [orw, crw]
    cash, cr_, _ = row(p, "Cash and cash equivalents", anchor=r"CONSOLIDATED BALANCE SHEETS", n=2)
    sti, str_, _ = row(p, "Short-term investments", anchor=r"CONSOLIDATED BALANCE SHEETS", n=2) if f != "F2021" else ([0.0], None, 0)
    if f == "F2021":
        bsl = text(p)[1]
        b0 = next(k for k, ln in enumerate(bsl) if ln == "CONSOLIDATED BALANCE SHEETS")
        b1 = next(k for k in range(b0, len(bsl)) if bsl[k].startswith("Total current assets"))
        assert not any(ln.startswith("Short-term investments |") for ln in bsl[b0:b1])
    tax = S["pti"][0][0] - S["ni"][0][0]
    # the 'why': the 10-K's opening, its competitive market, its competitor sentence; 'cyclical' only in the advertising-spend risk
    open_s = sentence(p, r"Netflix, Inc\. \(“Netflix”, (the )?“(the )?Company”")
    comp_mkt = sentence(p, r"^COMPETITION The market for")
    comp = sentence(p, r"^We compete (against other entertainment video providers|with a broad set of activities)")
    why = f"'{open_s}' '{comp_mkt}' '{comp}' ({pn})"
    if fy >= 2023:     # the DVD-by-mail service ended in 2023 (the FY2023 10-K)
        why += f"; '{DVD_END}' (FY2023 10-K)"
    ncyc = tl.count("cyclical")
    if ncyc:
        assert ncyc == t.count(CYC) == 1, f
        why += (f"; '{quote(p, CYC)}' ({pn}): the advertising market's cycles, a risk to the ad revenue line, not a cyclical business, so "
                "DURABLE (the CHTR reading of 'seasonal and cyclical variations')")
    else:
        assert f == "F2021", f
    # the live themes' words (read on the 10-K; text only)
    aws = sentence(p, r"^Amazon Web Services \(“AWS”\) provides")
    ecom = sentence(p, r"consumer customs and practices, in particular those dealing with e-commerce")
    ecomp = sentence(p, r"internet based e-commerce or entertainment video providers")
    ai = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z•])", t) if re.search(r"generative|artificial intelligence|\bAI\b", s)
          and not s.startswith("These forward-looking statements")]
    if f in ("F2021", "F2022"):
        assert not ai, (f, ai)
        ai_reading = (f"no {pn} names generative AI or artificial intelligence: no AI substitute for Netflix's own series, films and games "
                      "is named")
    else:
        aq = [quote(p, s) for s in dict.fromkeys(ai) if re.search(r"generative", s, re.I)]
        ai_reading = ("'" + "' '".join(aq) + f"' ({pn}) name generative AI as a technology development, a legal and cybersecurity risk"
                      + (" and a power of partners' multi-service discovery interfaces" if f == "F2025" else "")
                      + ": none names an AI substitute for Netflix's own series, films and games, and entertainment content is outside "
                        "the theme's scope (software seats, IT services and BPO hours, professional information, search, education content, "
                        "mobility)")
    for w in ("glp-1", "obesity", "electric vehicle", "crypto", "bitcoin", "blockchain", "greenhouse", "climate change", "oil and gas"):
        assert w not in tl, (f, w)
    if fy <= 2022:
        business = "entertainment service: streaming in over 190 countries, DVDs by mail in the U.S."
    else:
        business = "entertainment service: streaming in over 190 countries (the DVD-by-mail service ended on 2023-09-29)"
    if f == "F2021":
        cr = W(f, "In March 2021, our Board of Directors authorized the repurchase of up to $5 billion of our common stock, with no expiration "
                  "date.")
    elif f in ("F2022",):
        cr = W(f, "In March 2021, our Board of Directors authorized the repurchase of up to $5 billion of our common stock, with no expiration "
                  "date.")
    elif f == "F2023":
        cr = W(f, "In March 2021, our Board of Directors authorized the repurchase of up to $5 billion of our common stock, with no expiration "
                  "date, and in September 2023, the Board of Directors increased the share repurchase authorization by an additional $10 "
                  "billion, also with no expiration date.")
    else:
        cr = W(f, "In September 2023, the Board of Directors authorized the repurchase of up to $10 billion of our common stock, with no "
                  "expiration date, and in December 2024, the Board of Directors increased the share repurchase authorization by an "
                  "additional $15 billion, also with no expiration date.")
    cr += "; no dividend"
    v = {"published": pubd, "sources": [sid], "fy_label": lbl, "company": "Netflix, Inc.", "exchange": "Nasdaq",
         "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": {y: eps_n[y] for y in order}, "eps_sources": {y: eps_s[y] for y in order},
         "eps_excluded": {}, "eps_first_excluded": {},
         "eps_rows": [S["eps"][1]], "revenue_usd_b": {y: rev_n[y] for y in order},
         "revenue_sources": {y: eps_s[y] for y in order}, "revenue_rows": [S["rev"][1]],
         "diluted_shares_m": {y: sh_n[y] for y in order},
         "shares_sources": {y: eps_s[y] for y in order}, "shares_rows": [S["shares"][1]],
         "statement_years": [str(y) for y in sorted(years)],
         "pe_window_start": "2006-01-01",
         "normalization": norm,
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(S["oi"][0][0] / S["rev"][0][0] * 100 + 0.0, 2),
         "prev_fy_op_margin_note": f"{lbl} operating income ${S['oi'][0][0] / 1000:,.1f}M / revenues ${S['rev'][0][0] / 1000:,.1f}M ({pn})",
         "prev_fy_pretax_margin": round(S["pti"][0][0] / S["rev"][0][0] * 100 + 0.0, 2),
         "prev_fy_pretax_margin_note": f"{lbl} income before income taxes ${S['pti'][0][0] / 1000:,.1f}M / revenues ${S['rev'][0][0] / 1000:,.1f}M ({pn})",
         "prev_fy_gross_margin": round((S["rev"][0][0] - S["cor"][0][0]) / S["rev"][0][0] * 100 + 0.0, 2),
         "prev_fy_sales_growth": pct1(S["rev"][0][1], S["rev"][0][0]),
         "prev_fy_sub_growth": sub_growth,
         "tax_rate": round(tax / S["pti"][0][0], 3),
         "tax_note": (f"{lbl} income taxes ${tax / 1000:,.1f}M (income before income taxes less net income) / pre-tax "
                      f"${S['pti'][0][0] / 1000:,.1f}M ({pn})"),
         "fcf_b": round(fcf / 1e6, 4), "fcf_label": lbl, "fcf_note": fcf_note,
         "cash_b": round((cash[0] + sti[0]) / 1e6, 4),
         "dividend_annual": 0.0,
         "dividend_note": "none: '" + sentence(p, r"^Dividend Policy We have never declared") + f"' ({pn})",
         "business_line": business,
         "groups": [["Subscription revenues", round(S["rev"][0][0] / 1e6, 4), pct1(S["rev"][0][1], S["rev"][0][0])]],
         "groups_basis": f"{lbl} revenues ({pn}: membership fees and, from 2022, advertising; one line), growth on the year before",
         "published_note": pn,
         "cash_return_text": cr,
         "subs_row": sr,
         "subs_basis": subs_basis,
         "cloud_quote": f"'{aws}' ({pn})", "ecommerce_quote": f"'{ecom}' ({pn})", "ecommerce_competitor_quote": f"'{ecomp}' ({pn})",
         "streaming_quote": f"'{comp}' ({pn})",
         "streaming_reading": (f"'{comp}' ({pn}) places Netflix's own streaming service beside the linear TV and streaming providers it "
                               "competes with: the theme's displacing side is Netflix's own market, not a linear TV network or pay-TV "
                               "bundle it owns (the LLY GLP1 reading: the company's own market)"),
         "ai_reading": ai_reading,
         "glp1_reading": f"no {pn} names GLP-1 or obesity drugs: Netflix sells no snacks, beverages or medical devices",
         "rows": [yh] + [S[k][1] for k in ("rev", "cor", "oi", "pti", "tax", "ni", "eps", "shares")] + ([sr] if sr else []) + fcf_rows
                 + [cr_] + ([str_] if str_ else [])}
    if f == "F2025":
        v["sub_growth_nr"] = "n/r (no membership count in the FY2025 10-K)"
    V.append(v)

# ── the ten-for-one split of 2025 (the third `splits` record) ─────────────────────────────────────────────────────────────────
_sp = path(SPLIT_ACC, "8-K__*.rows.txt")
SPLIT = {"published": SOURCES["NF126"]["published"], "source": "NF126", "effective": SPLIT_EFF, "ratio": 10, "label": "ten-for-one",
         "quote": quote(_sp, "Trading is expected to begin on a split-adjusted basis on November 17, 2025."),
         "note": ("'" + quote(_sp, "As a result of the Stock Split, each shareholder of record as of the close of trading on November 10, 2025 "
                  "(the “Record Date”) will receive, after the close of trading on November 14, 2025, nine additional shares for every "
                  "share held on the Record Date.") + "' (the 8-K of 2025-10-30, accepted after the close); effective on Yahoo's split date, "
                  "2025-11-17, the first trading day on the new basis; a per-share figure published before it is divided by 10 and a share "
                  "count multiplied by 10 (the shared on_basis helper, each figure by its own filing's date)")}

# ── debt: the 8-Ks that change the balance text (display only) ──────────────────────────────────────────────────────────────────
NOTES0 = "the senior notes of the debt 8-K filings to 2020 (dollar and euro, each as it matures)"
DEBT = []
for acc, sid, title, doc, q, note in (
        ("0001065280-24-000127", "NF117", None, "8-K__*.rows.txt",
         "The Revolving Credit Agreement provides for a $3,000,000,000 unsecured revolving credit facility.",
         NOTES0 + "; a $3 billion unsecured revolving credit facility maturing 2029 (the agreement of 2024-04-12, in place of the $1 "
         "billion one)"),
        ("0001140361-24-035325", "NF119", "Netflix 8-K of 2024-08-01 (Item 8.01): the 4.90% notes due 2034 and the 5.40% notes due 2054",
         "8-K__*.rows.txt",
         "On August 1, 2024, Netflix, Inc. (the “Company”) completed a registered public offering of $1 billion in aggregate principal "
         "amount of 4.90% senior unsecured notes due 2034 and $800 million in aggregate principal amount of 5.40% senior unsecured notes due "
         "2054",
         NOTES0 + ", and $1 billion of 4.90% notes due 2034 and $800 million of 5.40% notes due 2054 (the 8-K of 2024-08-01); a $3 billion "
         "unsecured revolving credit facility maturing 2029"),
        ("0001193125-25-308651", "NF127", "Netflix 8-K of 2025-12-05 (Items 1.01, 7.01): the Warner Bros. Discovery merger agreement and "
                                          "the bridge commitment letter", "8-K__*.rows.txt",
         "up to $59,000,000,000 of senior unsecured bridge term loans for the purpose of financing the cash portion of the purchase price "
         "required under the Merger Agreement",
         NOTES0 + ", the 2034 and 2054 notes of 2024; a $3 billion unsecured revolving credit facility maturing 2029; up to $59 billion of "
         "senior unsecured bridge term loans committed for the pending Warner Bros. Discovery merger (the commitment letter of 2025-12-04; "
         "the merger itself is pending and not in any figure)"),
        ("0001193125-25-327462", "NF128", "Netflix 8-K of 2025-12-22 (Items 1.01, 2.03): the 2025 revolving credit and delayed draw term "
                                          "loan agreements", "8-K__*.rows.txt",
         "The DDTL Credit Agreement provides for a two-year $10,000,000,000 unsecured delayed draw term loan credit facility (the “Two-Year "
         "Facility”) and a three-year $10,000,000,000 unsecured delayed draw term loan credit facility (the “Three-Year Facility”).",
         NOTES0 + ", the 2034 and 2054 notes of 2024; a $3 billion unsecured revolving credit facility maturing 2029; for the pending "
         "Warner Bros. Discovery merger, a $5 billion revolving credit facility and $20 billion of delayed draw term loans (2025-12-19), "
         "which reduce the bridge commitments dollar for dollar"),
        ("0001193125-26-015951", "NF129", "Netflix 8-K of 2026-01-20 (Items 1.01, 7.01): the amended and restated merger agreement and "
                                          "the incremental bridge commitments", "8-K__*.rows.txt",
         "from $34,000,000,000 to $42,200,000,000 of senior unsecured bridge term loan commitments",
         NOTES0 + ", the 2034 and 2054 notes of 2024; a $3 billion unsecured revolving credit facility maturing 2029; for the pending "
         "Warner Bros. Discovery merger (all cash from the amended agreement of 2026-01-19), the $5 billion revolving facility, $20 billion "
         "of delayed draw term loans and $42.2 billion of bridge commitments"),
        ("0001193125-26-082247", "NF132", "Netflix 8-K of 2026-02-27 (Item 1.02): the termination of the merger agreement",
         "8-K__*.rows.txt",
         "Concurrently with the termination of the Merger Agreement and entry into such agreement between WBD and PSKY, PSKY, on behalf of "
         "WBD, paid the $2,800,000,000 termination fee owed to Netflix in accordance with the terms of the Merger Agreement.",
         NOTES0 + ", the 2034 and 2054 notes of 2024; a $3 billion unsecured revolving credit facility maturing 2029; the merger agreement "
         "terminated on 2026-02-27 and with it the bridge, incremental, 2025 revolving and delayed draw commitments; the $2.8 billion "
         "termination fee received"),
        ("0001193125-26-312575", "NF136", "Netflix 8-K of 2026-07-22 (Item 8.01): the 5.250% notes due 2036", "8-K__*.rows.txt",
         "On July 22, 2026, Netflix, Inc. (the “Company”) completed a registered public offering of $1 billion in principal amount of 5.250% "
         "senior unsecured notes due 2036",
         NOTES0 + ", the 2034 and 2054 notes of 2024, and $1 billion of 5.250% notes due 2036 (the 8-K of 2026-07-22); a $3 billion "
         "unsecured revolving credit facility maturing 2029")):
    if title:
        src(sid, acc, title, "the balance text (display only)")
    DEBT.append({"published": (SOURCES[sid]["published"]), "source": sid, "quote": quote(path(acc, doc), q), "note": note})
for acc, q in (("0001065280-24-000127", "Revolving loans may be borrowed, repaid and reborrowed until April 12, 2029, at which time all "
                                        "amounts borrowed must be repaid."),
               ("0001193125-26-082247", "Also on February 27, 2026, as a result of the termination of the Merger Agreement, the commitments "
                                        "under Netflix’s previously disclosed (i) bridge commitment letter, dated as of December 4, 2025"),
               ("0001193125-25-327462", "The Revolving Credit Agreement provides for a $5,000,000,000 unsecured revolving credit facility.")):
    quote(path(acc, "8-K__*.rows.txt"), q)

# ── repurchases: the authorizations of September 2023, December 2024 and April 2026 (display only) ────────────────────────────────
src("NF134", "0001065280-26-000139", "Netflix 8-K of 2026-04-22 (Item 8.01): the April 2026 repurchase authorization",
    "the capital-return text (display only)")
BUYBACK = [
    {"published": pub(REL["Q3 2023"][0])[0], "source": REL["Q3 2023"][1],
     "quote": quote(K8["Q3 2023"], "In September 2023, the Board of Directors (the “Board”) of Netflix, Inc. (the “Company”) authorized the "
                    "repurchase of an additional $10 billion of the Company’s common stock, in addition to the repurchase program authorized "
                    "in March 2021, each without an expiration date."),
     "note": "an additional $10 billion repurchase authorization of September 2023, beside the $5 billion of March 2021 (the Q3 2023 8-K, "
             "Item 8.01: 'approximately $10.9 billion available for repurchases as of September 30, 2023')"},
    {"published": pub(REL["Q4 2024"][0])[0], "source": REL["Q4 2024"][1],
     "quote": quote(K8["Q4 2024"], "In December 2024, the Board of Directors (the “Board”) of Netflix, Inc. (the “Company”) authorized the "
                    "repurchase of an additional $15 billion of the Company’s common stock, in addition to the repurchase program authorized "
                    "in September 2023, each without an expiration date."),
     "note": "an additional $15 billion repurchase authorization of December 2024 (the Q4 2024 8-K, Item 8.01: 'approximately $17.1 billion "
             "available for repurchases as of December 31, 2024')"},
    {"published": SOURCES["NF134"]["published"], "source": "NF134",
     "quote": quote(path("0001065280-26-000139", "8-K__*.rows.txt"), "On April 22, 2026, the Board of Directors (the “Board”) of Netflix, "
                    "Inc. (the “Company”) authorized the repurchase of an additional $25 billion of the Company’s common stock, in addition "
                    "to the repurchase program authorized in December 2024, each without an expiration date."),
     "note": "an additional $25 billion repurchase authorization of April 2026 (the 8-K of 2026-04-22: 'approximately $6.8 billion available "
             "for repurchase as of March 31, 2026' under the December 2024 one)"}]
quote(K8["Q3 2023"], "Following the increase, the Company had approximately $10.9 billion available for repurchases as of September 30, 2023.")
quote(K8["Q4 2024"], "Following the increase, the Company had approximately $17.1 billion available for repurchases as of December 31, 2024.")
quote(path("0001065280-26-000139", "8-K__*.rows.txt"), "The Company had approximately $6.8 billion available for repurchase as of March 31, "
      "2026 under the Company’s December 2024 share repurchase authorization.")

# ── assemble: the base sheet unchanged, the new facts appended ────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2026-11-27 by retro/generators/nflx/gen_nflx_2226.py (retro/README.md, 'NFLX 2022-2026'; a "
                            "full-data batch: www.sec.gov and data.sec.gov served a generic client name on 2026-11-30); every earlier fact "
                            "unchanged.")
F["sources"].update(SOURCES)
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["debt"] += DEBT
F["buyback_programs"] += BUYBACK
F["splits"] += [SPLIT]
for k in ("listing", "fiscal_calendar", "price_basis", "fy2005_mirror_test", "rule_t", "dividends", "events", "company_names",
          "distributions", "guidance_policy"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "debt", "buyback_programs", "splits"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(START <= x["published"] <= CUT for k in ("history_vintages", "prints", "guides", "debt", "buyback_programs", "splits")
           for x in F[k][len(BASE0[k]):])
for p in PRINTS:      # each print's year-ago and prior-quarter revenues equal the earlier letter's own quarter, as printed
    for y0, key in ((YA(p["quarter"]), "sales_prior_k"), (PQ(p["quarter"]), "sales_prev_q_k")):
        assert ALL_PRINTS[y0]["raw"]["sales_k"] == p["raw"][key], (p["quarter"], y0)
for p in PRINTS:      # each Q4 letter's year equals the 10-K that follows; each letter's summary-table revenue equals its statement
    if p.get("fy_actual"):
        v = next((v for v in V if v["fy_label"] == p["fy_actual"]["fy_label"]), None)
        if v:
            y = str(p["fy"])
            assert (v["eps_normalized"][y], v["revenue_usd_b"][y], v["diluted_shares_m"][y]) == \
                (p["fy_actual"]["eps_normalized"], p["fy_actual"]["revenue_usd_b"], p["fy_actual"]["diluted_shares_m"]), p["quarter"]
    t, hdr, _ = summary(p["quarter"])
    assert abs(num(t[TOP]["Revenue"][hdr.index(QLAB(p["quarter"]))]) - p["raw"]["sales_k"] / 1000) < 0.6, p["quarter"]
out = A.out or os.path.join(REPO, "retro", "facts", "NFLX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(F, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_nflx_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SOURCES)} sources, +{len(DEBT)} debt, "
      f"+{len(BUYBACK)} buyback facts, +1 split; {sum(len(v) for v in CHECK.values())} checklist strings -> {ck}")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["subs_m"], p["subs_pct"], p["gross_margin_bp"], p["op_margin"], p["op_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["prev_fy_sub_growth"], v["tax_rate"], v["fcf_b"],
          v["cash_b"])
for rel, m in REVIEW:
    print("REVIEW", rel, m[:400])
for g in GUIDES:
    print(g["published"], g["doc"], g["fy"], g.get("quarter"), g.get("yoy_pct"), g.get("op_margin_guide"), g.get("rev_guide_usd_b"))
