#!/usr/bin/env python3
"""Extend retro/facts/META.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged (the TRGP and WM pattern; gen_meta_1821.py's successor).

Read from Meta Platforms, Inc.'s own filings (edgar.py's converted documents): the twenty earnings releases of Q4 2021 to Q3 2026
(8-K exhibit 99.1: the highlights, the statements of income, balance sheets, cash flows, the segment table's advertising line, the
user metrics, the one-off notes and the CFO outlook commentary with its next-quarter revenue range), the FY2021-FY2025 10-Ks (Item 6 is
reserved in each, so the statements of income give three years; the free cash flow reconciliation, revenue by source, the balance
sheet, business, risk factors, Item 5), the fifteen 10-Qs of Q1 2022 to Q3 2026 (each quarter's revenue and diluted EPS asserted equal
to its release; the Q1 2025 10-Q is the first filing that states the $0.525 dividend) and every other 8-K and 8-K/A of the period by
its items (the symbol change, the notes offerings, the Item 7.01 messages, the 2026 recapitalization and financing 8-Ks; none guides a
number the models read). Every raw figure is read from its labelled row in its own filing (the row kept in the fact and written to the
verbatim checklist); every rate, margin and gap is computed; every quoted sentence is asserted in its own filing word for word.
Nothing accepted after 2026-11-27 is read.

    python3 retro/tools/edgar.py index 1326801 <dir>
    python3 retro/tools/edgar.py fetch 1326801 <dir> --from 2022-01-01 --to 2026-11-30 --forms 8-K 10-Q 10-K 8-K/A 10-K/A
    python3 -I retro/generators/meta/gen_meta_2226.py --filings <dir> [--facts-in <the 2012-2021 sheet>]
    python3 -I retro/tools/verbatim.py <dir>/checklist_meta_2226.json

The input sheet is the 2012-2021 sheet (gen_meta_1821.py's output, or retro/facts/META.json before this extension); the script refuses
one that already holds a fact after 2021-12-31.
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
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2021-12-31", "2026-11-27"
CIK = 1326801
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("META")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}

FIN = A.facts_in or os.path.join(REPO, "retro", "facts", "META.json")
with open(FIN, encoding="utf-8") as fh:
    facts = json.load(fh)
BEFORE = copy.deepcopy(facts)
_later = [p["published"] for k in ("prints", "history_vintages", "guides", "dividends", "company_names", "listings") for p in facts[k]
          if p["published"] > START]
assert not _later, ("the input sheet already holds facts after 2021-12-31", _later[:3])
assert sorted(facts["sources"], key=lambda s: int(s[4:])) == [f"META{i}" for i in range(1, 52)], sorted(facts["sources"])
for k in ("dividends", "events", "splits", "listings"):
    assert facts[k] == [], (k, "the 2012-2021 sheet has none")


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def find(p, pattern, required=True):
    """The first match of a regex in a filing's text (whitespace collapsed); the match goes to the checklist."""
    m = re.search(pattern, text(p)[0])
    if not m and not required:
        return None
    assert m, (os.path.basename(p), pattern)
    CHECK.setdefault(p, []).append(m.group(0))
    return m


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?[\d,]+(\.\d+)?%?\)?%?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (n of them, if given); returns (numbers, the row's text)."""
    lines = text(p)[1]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        cells = [c for c in cells if c not in ("$", "")] if len(cells) > 1 else cells
        joined = []
        for c in cells[1:]:
            if joined and joined[-1] in ("(", "($") and c.endswith(")"):
                joined[-1] = "(" + c
            else:
                joined.append(c)
        if re.fullmatch(label, cells[0]) and joined and all(NUMCELL.match(c) for c in joined):
            vals = [num(c) for c in joined]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def line_after(p, anchor, pattern):
    """The first line at or after `anchor` matching `pattern` (a header row); the line goes to the checklist."""
    lines = text(p)[1]
    i = next(k for k in range(len(lines)) if re.search(anchor, lines[k]))
    for k in range(i, len(lines)):
        m = re.search(pattern, lines[k])
        if m:
            CHECK.setdefault(p, []).append(lines[k])
            return m
    raise AssertionError((os.path.basename(p), anchor, pattern))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the 16:00 ET close)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START < t.date().isoformat() <= CUT, acc
    return day, when, t


SOURCES = facts["sources"]
_n = [len(SOURCES)]


def source(acc, title, supports, doc=None):
    _n[0] += 1
    sid = f"META{_n[0]}"
    day, when, _ = pub(acc)
    r = ROWS[acc]
    url = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc or r[4]}"
    SOURCES[sid] = {"published": day, "filed": when, "title": title, "url": url, "supports": supports}
    return sid


def pct(a, b):
    return (b / a - 1) * 100


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)


def derived(r):
    """A print's margins, growth and gaps from its raw published figures ($ millions); the same function as build_meta.py's."""
    gm, gm0 = (r["sales_m"] - r["cost_m"]) / r["sales_m"] * 100, (r["sales_prior_m"] - r["cost_prior_m"]) / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    ox, ox0 = r["rd_m"] + r["sm_m"] + r["ga_m"], r["rd_prior_m"] + r["sm_prior_m"] + r["ga_prior_m"]
    return dict(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=r1(pct(r["sales_prior_m"], r["sales_m"])),
                seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])), gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100),
                op_margin=r2(om), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)),
                opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_m"], r["sales_m"])))


def money_m(x):
    return f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


def eps_s(x):
    return f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def long_date(iso):
    y, m, d = iso.split("-")
    return f"{MONTHS[int(m) - 1]} {int(d)}, {y}"


# ═══════════════════════════ the FY2023 10-K's notice: Facebook user metrics end with Q4 2023 ═══════════════════════════
TENK = [("0001326801-22-000018", 2021), ("0001326801-23-000013", 2022), ("0001326801-24-000012", 2023),
        ("0001326801-25-000017", 2024), ("0001628280-26-003942", 2025)]
p_k23 = path("0001326801-24-000012", "10-K__*.rows.txt")
MAU_END = quote(p_k23, "Beginning with our Quarterly Report on Form 10-Q to be filed for the first quarter of 2024, we will no longer "
                       "report DAUs, MAUs, ARPU, and MAP in our periodic reports filed with the Securities and Exchange Commission.")

# ═══════════════════════════ the earnings releases (8-K exhibit 99.1), Q4 2021 to Q3 2026 ═══════════════════════════
REL = [("0001326801-22-000015", "Q4 2021", 2021, 4, "2021-12-31"),
       ("0001326801-22-000054", "Q1 2022", 2022, 1, "2022-03-31"),
       ("0001326801-22-000079", "Q2 2022", 2022, 2, "2022-06-30"),
       ("0001326801-22-000105", "Q3 2022", 2022, 3, "2022-09-30"),
       ("0001326801-23-000008", "Q4 2022", 2022, 4, "2022-12-31"),
       ("0001326801-23-000063", "Q1 2023", 2023, 1, "2023-03-31"),
       ("0001326801-23-000089", "Q2 2023", 2023, 2, "2023-06-30"),
       ("0001326801-23-000100", "Q3 2023", 2023, 3, "2023-09-30"),
       ("0001326801-24-000010", "Q4 2023", 2023, 4, "2023-12-31"),
       ("0001326801-24-000044", "Q1 2024", 2024, 1, "2024-03-31"),
       ("0001326801-24-000065", "Q2 2024", 2024, 2, "2024-06-30"),
       ("0001326801-24-000077", "Q3 2024", 2024, 3, "2024-09-30"),
       ("0001326801-25-000014", "Q4 2024", 2024, 4, "2024-12-31"),
       ("0001326801-25-000050", "Q1 2025", 2025, 1, "2025-03-31"),
       ("0001628280-25-036719", "Q2 2025", 2025, 2, "2025-06-30"),
       ("0001628280-25-047114", "Q3 2025", 2025, 3, "2025-09-30"),
       ("0001628280-26-003832", "Q4 2025", 2025, 4, "2025-12-31"),
       ("0001628280-26-028364", "Q1 2026", 2026, 1, "2026-03-31"),
       ("0001628280-26-050596", "Q2 2026", 2026, 2, "2026-06-30"),
       ("0001628280-26-066700", "Q3 2026", 2026, 3, "2026-09-30")]
# the 10-Q of each quarter: its revenue and diluted EPS must equal the release's (no 10-Q restates a release in the period)
TENQ = {"Q1 2022": "0001326801-22-000057", "Q2 2022": "0001326801-22-000082", "Q3 2022": "0001326801-22-000108",
        "Q1 2023": "0001326801-23-000067", "Q2 2023": "0001326801-23-000093", "Q3 2023": "0001326801-23-000103",
        "Q1 2024": "0001326801-24-000049", "Q2 2024": "0001326801-24-000069", "Q3 2024": "0001326801-24-000081",
        "Q1 2025": "0001326801-25-000054", "Q2 2025": "0001628280-25-036791", "Q3 2025": "0001628280-25-047240",
        "Q1 2026": "0001628280-26-028526", "Q2 2026": "0001628280-26-050705", "Q3 2026": "0001628280-26-066773"}
STMT = "^CONDENSED CONSOLIDATED STATEMENTS OF INCOME"
BAL = "^CONDENSED CONSOLIDATED BALANCE SHEETS"
CFS = "^CONDENSED CONSOLIDATED STATEMENTS OF CASH FLOWS"
SEG = "^Segment Information$"
NEXT = {1: "Q2 {y} print (the quarter ends in June)", 2: "Q3 {y} print (the quarter ends in September)",
        3: "Q4 {y} print (the quarter ends in December)", 4: "Q1 {y1} print (the quarter ends in March)"}
ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}
# the one-offs each release states, with their effect as the release gives it (never a year's EPS without them): kept in EPS
ONE_OFF = {
    "Q3 2022": ["This includes an impairment loss of $413 million for certain operating leases as part of our ongoing work to align our "
                "office facilities footprint with our anticipated operating needs."],
    "Q4 2022": ["Excluding these charges, our operating margin would have been 13 percentage points higher, our effective tax rate would "
                "have been one percentage point lower, and our diluted EPS would have been $1.24 higher for the fourth quarter of 2022."],
    "Q1 2023": ["Excluding these charges, our operating margin would have been four percentage points higher and our diluted EPS would "
                "have been $0.44 higher for the first quarter of 2023."],
    "Q2 2023": ["The second quarter 2023 general and administrative expenses include accrued legal expenses of $1.87 billion, which mostly "
                "relate to the fine imposed by the Irish Data Protection Commission in the ongoing data transfers matter and the adoption "
                "of new fining guidelines by the European Data Protection Board.",
                "These charges lowered our operating margin by two percentage points and three percentage points for the three and six "
                "months ended June 30, 2023, respectively, and our diluted EPS by $0.25 and $0.61 for the three and six months ended June "
                "30, 2023, respectively."],
    "Q3 2023": ["During the three and nine months ended September 30, 2023, we recorded total restructuring charges of $305 million and "
                "$1.94 billion under our FoA segment, respectively, and $75 million and $360 million under our RL segment, respectively."],
    "Q4 2023": ["Restructuring charges included in costs and expenses were $1.15 billion and $3.45 billion for the fourth quarter and full "
                "year 2023, respectively."],
    "Q2 2024": ["The second quarter 2024 general and administrative expenses include a charge for the recent settlement with the State of "
                "Texas."],
    "Q4 2024": ["The fourth quarter 2024 general and administrative expenses include a favorable impact of $1.55 billion due to a decrease "
                "in the accrued losses for certain legal proceedings."],
    "Q3 2025": ["As a result, the third quarter 2025 provision for income taxes includes a one-time, non-cash income tax charge of $15.93 "
                "billion.",
                "Diluted EPS would have increased by $6.20 to $7.25, compared to the reported diluted EPS of $1.05."],
    "Q4 2025": ["Absent the valuation allowance charge as of the enactment date, our full year 2025 effective tax rate would have decreased "
                "by 17 percentage points to 13%, compared to the reported effective tax rate of 30%."],
    "Q1 2026": ["Includes an $8.03 billion income tax benefit recognized in the first quarter of 2026, which partially offsets the $15.93 "
                "billion non-cash tax charge recorded in the third quarter of 2025 upon enactment of the One Big Beautiful Bill Act.",
                "Excluding this tax benefit, our effective tax rate would have been 37 percentage points higher and our diluted earnings "
                "per share (EPS) would have been $3.13 lower."],
    "Q2 2026": ["This includes $2.40 billion of charges related to legal proceedings and $1.18 billion of severance expenses in connection "
                "with the May 2026 headcount reduction."],
    "Q3 2026": ["Third quarter 2026 costs and expenses includes a $9.89 billion charge related to this agreement.",
                "Diluted EPS of $3.83 would have increased by $3.57 to $7.40."]}
# the repurchase authorizations an earnings 8-K states in its own Item 8.01
AUTH_8K = {"Q4 2022": "On February 1, 2023, Meta announced an increase of $40 billion in the amount authorized for repurchases under the "
                      "program.",
           "Q4 2023": "On February 1, 2024, Meta announced an increase of $50 billion in the amount authorized for repurchases under the "
                      "program."}
# the Q3 2026 release's recapitalization: a stock dividend declared, contingent and not paid by the last date (text only)
CLASS_C = ("The Board has also declared a one-time stock dividend of one share of Class C common stock for each outstanding share of "
           "Class A common stock and Class B common stock, contingent upon, and to be paid after, the effectiveness of the amended and "
           "restated certificate of incorporation.")
CLASS_C2 = ("After the payment date of the stock dividend, we expect the market price for our Class A common stock to reflect the effect "
            "of a two-for-one stock split.")

base_prints = facts["prints"]
by_q = {pp["quarter"]: pp for pp in base_prints}
prev_sales = base_prints[-1]["raw"]["sales_m"]
assert base_prints[-1]["quarter"] == "Q3 2021"
new_prints, guides = [], []
for acc, quarter, fy, q, pend in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    p8k = path(acc, "8-K__*.rows.txt")
    docn = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    sid = source(acc, f"Meta {quarter} earnings release (8-K, exhibit 99.1)",
                 f"the {quarter} statements of income, balance sheet and cash flows, the segment table's advertising line, the user "
                 "metrics and the CFO outlook commentary (the next quarter's revenue range)", doc=docn)
    day, when, t_acc = pub(acc)
    cols = 4 if q > 1 else 2
    hdr = line_after(p, STMT, r"^(\d{4})(?:\s*\(1\)|\*)? \| (\d{4})")
    assert int(hdr.group(1)) == fy and int(hdr.group(2)) == fy - 1, (quarter, hdr.group(0))

    def g(lab, anchor=STMT, after=None):
        v, line = row(p, lab, anchor, after, n=cols)
        v = [v[1], v[0]] + ([v[3], v[2]] if cols == 4 else [])   # normalized to [year-ago quarter, quarter, year-ago period, period]
        return v, line
    rev, cor, rd, sm = g(r"Revenue"), g(r"Cost of revenue"), g(r"Research and development"), g(r"Marketing and sales")
    ga = g(r"General and administrative(?: \(1\))?")
    oi = g(r"Income from operations")
    pti = g(r"Income before (?:provision (?:\(benefit\) )?for )?income taxes")
    ni = g(r"Net income")
    eps = g(r"Diluted")
    shr = g(r"Diluted", STMT, r"^Weighted[- ]average shares")
    bh = line_after(p, BAL, r"^([A-Z][a-z]+ \d+, \d{4}) \| ([A-Z][a-z]+ \d+, \d{4})$")
    assert bh.group(1) == long_date(pend), (quarter, bh.group(0))

    def gb(lab):
        v, line = row(p, lab, BAL, n=2)
        return v[0], line

    def gb0(lab):      # a line the balance sheet does not print (no borrowings before Q3 2022) is zero
        try:
            return gb(lab)
        except (AssertionError, StopIteration):
            return (0.0, None)
    cash, msec = gb(r"Cash and cash equivalents"), gb(r"Marketable securities")
    olc, oln = gb(r"Operating lease liabilities, current"), gb(r"Operating lease liabilities, non-current")
    ltd = gb0(r"Long-term debt")
    assert bool(ltd[0]) == (pend >= "2022-09-30"), (quarter, "the first borrowings are the notes of August 2022")
    dap = find(p, r"Family daily active people \(DAP\) – DAP was ([\d.]+) billion on average for [A-Z][a-z]+ \d{4}, an increase of "
                  r"(\d+)% year-over-year\.")
    if pend <= "2023-12-31":     # Facebook monthly active users, as the 2018-2021 prints read them (to Q4 2023)
        m = find(p, r"Facebook monthly active users \(MAUs\) – MAUs were ([\d.]+) (million|billion) as of [A-Z][a-z]+ \d+, \d{4}, an "
                    r"increase of (\d+)% year-over-year\.")
        mau_b, mau_pct = float(m.group(1)) / (1000 if m.group(2) == "million" else 1), float(m.group(3))
        dau = find(p, r"Facebook daily active users \(DAUs\) – DAUs were [\d.]+ (?:million|billion) on average for [A-Z][a-z]+ \d{4}, "
                      r"an increase of \d+% year-over-year\.").group(0)
        mau_note = f"'{m.group(0)}' '{dau}'"
    else:                        # from Q1 2024 no filing reports Facebook MAUs: the signal is n/r (BASE), DAP shown, display only
        assert not find(p, r"monthly active users", required=False), quarter
        mau_b = mau_pct = None
        mau_note = (f"Facebook monthly active users n/r (the FY2023 10-K: '{MAU_END}'); the release's Family metric, display only: "
                    f"'{dap.group(0)}'")
    call = find(p, r"Meta will host a conference call to discuss (?:the|its) results at [\d:]+ p\.m\. PT / [\d:]+ p\.m\. ET today\.").group(0)
    # the advertising line of the segment table (the Q4 2021 release prints five quarters and three years: year-ago quarter 5th)
    av, al = row(p, r"Advertising", SEG)
    if quarter == "Q4 2021":
        assert len(av) == 8, av
        adv_now, adv_ago = av[0], av[4]
    else:
        sh_ = line_after(p, SEG, r"^(\d{4}) \| (\d{4})")
        assert (int(sh_.group(1)), int(sh_.group(2))) == (fy, fy - 1), (quarter, sh_.group(0))
        assert len(av) == cols, (quarter, av)
        adv_now, adv_ago = av[0], av[1]
    adv = f"advertising revenue {money_m(adv_now)} vs {money_m(adv_ago)} a year earlier (the segment table: '{al}')"
    assert adv_now <= rev[0][1], quarter
    raw = {"sales_m": rev[0][1], "sales_prior_m": rev[0][0], "sales_prev_q_m": prev_sales, "cost_m": cor[0][1], "cost_prior_m": cor[0][0],
           "rd_m": rd[0][1], "rd_prior_m": rd[0][0], "sm_m": sm[0][1], "sm_prior_m": sm[0][0], "ga_m": ga[0][1], "ga_prior_m": ga[0][0],
           "op_income_m": oi[0][1], "op_income_prior_m": oi[0][0]}
    rel = f"{t_acc:%b} {t_acc.day}"
    pp = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": rel,
          "release_time": (f"after the close on {rel}: 8-K {when}; '{call}' public before the open of the next trading day"),
          "period_end": pend, "raw": raw,
          "rows": {"rev": rev[1], "cor": cor[1], "rd": rd[1], "sm": sm[1], "ga": ga[1], "oi": oi[1], "pti": pti[1], "ni": ni[1],
                   "eps": eps[1], "shares": shr[1], "cash": cash[1], "ms": msec[1], "olc": olc[1], "oln": oln[1], "adv": al,
                   **({"ltd": ltd[1]} if ltd[1] else {})},
          **derived(raw)}
    assert "after the 16:00 ET close" in when, (quarter, when)
    lease = f"operating lease liabilities {money_m(olc[0])} current and {money_m(oln[0])} non-current"
    pp.update(mau_b=None if mau_b is None else round(mau_b, 3), mau_pct=mau_pct, mau_note=mau_note, mobile_reported=False,
              dap_pct=float(dap.group(2)),
              eps_q=eps[0][1], eps_q_prior=eps[0][0], diluted_shares_m=shr[0][1],
              shares_note=f"diluted shares {shr[0][1]:,.0f}M (GAAP)", cash_b=(cash[0] + msec[0]) / 1000,
              debt_note=(f"long-term debt {money_m(ltd[0])}; " if ltd[0] else "no borrowings; ") + lease,
              next_print=NEXT[q].format(y=fy, y1=fy + 1), note=None)
    pp["sales_note"] = (f"revenue {money_m(raw['sales_m'])} vs {money_m(raw['sales_prior_m'])} a year earlier, "
                        f"{money_m(prev_sales)} the quarter before; {adv}")
    eps_note = f"GAAP diluted EPS {eps_s(eps[0][1])} vs {eps_s(eps[0][0])}"
    if quarter in ONE_OFF:
        eps_note += " (one-offs in, as published: " + " ".join(f"'{quote(p, s)}'" for s in ONE_OFF[quarter]) + ")"
    pp["eps_note"] = eps_note
    if quarter == "Q3 2026":
        pp["note"] = (f"the release's recapitalization, declared and contingent, not paid by the last date (text only): '{quote(p, CLASS_C)}' "
                      f"'{quote(p, CLASS_C2)}'")
    # the quarter's repurchases and dividends, from the release's statement of cash flows (current column first)
    bb = row(p, r"Repurchases of Class A common stock", CFS, n=cols)
    pp["rows"]["repurchases"] = bb[1]
    try:
        dv = row(p, r"Dividends? payments|Payments for dividends and dividend equivalents", CFS, n=cols)
        pp["rows"]["dividends_paid"] = dv[1]
    except (AssertionError, StopIteration):
        dv = None
    assert (dv is not None) == (pend >= "2024-03-31"), quarter
    crt = (f"repurchases of Class A common stock {money_m(-bb[0][0])} in the quarter" +
           (f", dividends and dividend equivalents paid {money_m(-dv[0][0])}" if dv else "") + " (the release's statement of cash flows)")
    if quarter in AUTH_8K:
        crt += f"; the 8-K's Item 8.01: '{quote(p8k, AUTH_8K[quarter])}'"
    pp["cash_return_text"] = crt
    # the CFO outlook commentary: the next quarter's total revenue range (a 'guides' fact) and the year's total expenses (display only)
    gq = find(p, r"We expect (first|second|third|fourth) quarter (\d{4}) total revenue to be in the range of \$([\d.]+)-([\d.]+) "
                 r"billion[.,]")
    gquote = re.search(r"We expect [^.]*?total revenue to be in the range of \$[\d.]+-[\d.]+ billion(?:\.|, which[^.]*\.)",
                       text(p)[0]).group(0)
    quote(p, gquote)
    nq = (q % 4 + 1, fy + (1 if q == 4 else 0))
    assert (ORD[gq.group(1)], int(gq.group(2))) == nq, (quarter, gq.group(0))
    nql = f"Q{nq[0]} {nq[1]}"
    ya = by_q[f"Q{nq[0]} {nq[1] - 1}"]
    guides.append({"fy": nq[1], "published": day, "source": sid, "quarter": nql,
                   "q_rev_guide_usd_b": [float(gq.group(3)), float(gq.group(4))],
                   "year_ago_q_rev_m": ya["raw"]["sales_m"], "year_ago_source": ya["source"], "quote": gquote})
    sec = text(p)[0].split("CFO Outlook Commentary", 1)[1]
    ex = next(s for s in re.split(r"(?<=\.) ", sec) if "total expenses" in s and "range of $" in s)
    quote(p, ex)
    pp["outlook_note"] = f"the release's outlook commentary: '{gquote}' and '{ex}' (total expenses: a cost component, display only)"
    # the 10-Q's revenue and diluted EPS equal the release's
    if quarter in TENQ:
        pq = path(TENQ[quarter], "10-Q__*.rows.txt")
        qr = row(pq, r"Revenue", STMT, n=cols)[0]
        qe = row(pq, r"Diluted", STMT, n=cols)[0]
        assert rev[0][1] == qr[0] and eps[0][1] == qe[0], (quarter, "the 10-Q differs from the release", qr, qe)
    if q == 4:      # the Q4 print's full year extends the history until the 10-K (the rollover rule)
        rvy, rvy0, cy, oiy, ptiy, niy = rev[0][3], rev[0][2], cor[0][3], oi[0][3], pti[0][3], ni[0][3]
        epsy, shy = eps[0][3], shr[0][3]
        ng = find(p, r"we use the following non-GAAP financial measures: revenue excluding foreign exchange effect, advertising revenue "
                     r"excluding foreign exchange effect,? and free cash flow\.").group(0)
        why_kept = {2021: "the release lists no one-off",
                    2022: "the restructuring charges ($4.61 billion, the release's own figure) are under half its $28,819M of pre-tax "
                          "income, and the release gives the fourth quarter's per-share effect ($1.24), never a year's EPS without them",
                    2023: "the restructuring charges ($3.45 billion) and the second quarter's accrued legal expenses ($1.87 billion) are "
                          "under half its $47,428M of pre-tax income, and no release gives an EPS for the year without them",
                    2024: "the second quarter's Texas settlement charge and the fourth quarter's $1.55 billion decrease in accrued legal "
                          "losses are far under half its $70,663M of pre-tax income, and no release gives an EPS without them",
                    2025: "the third quarter's one-time, non-cash income tax charge ($15.93 billion) is under half the year's net income "
                          "without it ($60,458M of net income plus the charge), and the release gives the year's tax rate without it, never "
                          "an EPS without it"}[fy]
        assert {2022: ptiy == 28819, 2023: ptiy == 47428, 2024: ptiy == 70663, 2025: niy == 60458}.get(fy, True), (fy, ptiy, niy)
        pp["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": epsy, "eps_gaap": epsy,
            "revenue_usd_b": rvy / 1000, "diluted_shares_m": shy,
            "normalization_note": (f"FY{fy % 100:02d} GAAP {eps_s(epsy)} from the {quarter} release (kept: {why_kept}; the non-GAAP "
                                   f"measures are revenue measures and free cash flow only: '{ng}')"),
            "op_margin": r2(oiy / rvy * 100), "op_margin_note": f"FY{fy % 100:02d} income from operations {money_m(oiy)} / revenue {money_m(rvy)}",
            "pretax_margin": r2(ptiy / rvy * 100),
            "pretax_margin_note": f"FY{fy % 100:02d} income before provision for income taxes {money_m(ptiy)} / revenue {money_m(rvy)}",
            "gross_margin": r2((rvy - cy) / rvy * 100), "sales_growth": r1(pct(rvy0, rvy)),
            "tax_rate": round((ptiy - niy) / ptiy, 4), "tax_note": f"FY{fy % 100:02d} provision {money_m(ptiy - niy)} on pre-tax {money_m(ptiy)}"}
    new_prints.append(pp)
    by_q[quarter] = pp
    prev_sales = rev[0][1]

for pp in new_prints:
    assert pp["published"] > pp["period_end"]

# ═══════════════════════════ the FY2021-FY2025 10-Ks (five vintages; Item 6 reserved: three statement years each) ═══════════════════════════
STK = r"^CONSOLIDATED STATEMENTS OF INCOME$"
BALK = r"^CONSOLIDATED BALANCE SHEETS$"
MISSION = {2021: "Our mission is to give people the power to build community and bring the world closer together.",
           2022: "Our mission is to give people the power to build community and bring the world closer together.",
           2023: "Our mission is to give people the power to build community and bring the world closer together.",
           2024: "Our mission is to build the future of human connection and the technology that makes it possible.",
           2025: "Our mission is to build the future of human connection and the technology that makes it possible."}
REVS = "We generate substantially all of our revenue from advertising."
RETAIN = ("If we fail to retain existing users or add new users, or if our users decrease their level of engagement with our products, "
          "our revenue, financial results, and business may be significantly harmed.")
COMP_21 = ("We face significant competition in every aspect of our business, including, but not limited to, companies that facilitate "
           "the ability of users to share, communicate, and discover content and information online or enable marketers to reach "
           "their existing or prospective audiences, including, for example, Alphabet (Google and YouTube), Amazon, Apple, ByteDance "
           "(TikTok), Microsoft, Snap (Snapchat), Tencent (WeChat), and Twitter.")
COMP_22 = ("We face significant competition in every aspect of our business, including, but not limited to, companies that facilitate "
           "the ability of users to create, share, communicate, and discover content and information online or enable marketers to reach "
           "their existing or prospective audiences.")
SEASON = ("Revenue is traditionally seasonally strong in the fourth quarter of each year due in part to seasonal holiday demand.")
OUTLOOK = {2021: "We also expect our revenue growth rate will continue to decline over time as our revenue increases to higher levels."}
DIV_Q = {2021: "We have never declared or paid cash dividends on our capital stock.",
         2022: "We have never declared or paid cash dividends on our capital stock.",
         2023: "On February 1, 2024 we announced the initiation of our first ever cash dividend program.",
         2024: ("Beginning in February 2024, our board of directors declared a quarterly cash dividend of $0.50 per share to the holders "
                "of our Class A and Class B common stock."),
         2025: ("Beginning in the first quarter of 2025, our board of directors increased the cash dividend by 5% to $0.525 per share of "
                "outstanding Class A and Class B common stock.")}
DIV_ANNUAL = {2021: 0.0, 2022: 0.0, 2023: 2.00, 2024: 2.00, 2025: 2.10}
LIST_Q = {2021: "Our Class A common stock has been listed on the Nasdaq Global Select Market under the symbol \"FB\" since May 18, 2012.",
          **{y: "our Class A common stock is currently listed on the Nasdaq Global Select Market under the symbol \"META.\""
             for y in (2022, 2023, 2024, 2025)}}
# the live themes' words, read on each 10-K: every hit of the theme vocabulary, asserted to be exactly these (none names the business a
# theme displaces as Meta's own: e-commerce as other companies' platforms and a body of law, 'climate' as natural disasters and the
# economy's, blockchain and a stablecoin as Meta's own Novi pilot (FY2021), generative AI as Meta's own investments and products, the
# cloud (FY2025) as capacity Meta buys)
THEME_RE = (r"\bcloud\b|cyclical|e-commerce|ecommerce|\bstreaming\b|cord[- ]cutting|climate|greenhouse|\boil\b|crypto|blockchain|"
            r"electric vehicle|\bEVs?\b|stablecoin|generative AI|GLP-1|obesity|weight loss")
THEME_HITS = {2021: ["blockchain", "climate", "e-commerce", "stablecoin"],
              2022: ["climate", "e-commerce", "generative ai"],
              2023: ["climate", "e-commerce", "generative ai"],
              2024: ["climate", "e-commerce", "generative ai"],
              2025: ["climate", "cloud", "e-commerce", "generative ai"]}
THEME_Q = {
    "ecom": "or features into products they control such as mobile device operating systems, search engines, browsers, or e-commerce "
            "platforms",
    "climate": "Global climate change could result in certain types of natural disasters occurring more frequently or with more intense "
               "effects.",
    "novi": ("These initiatives may use blockchain-based assets, such as the USDP stablecoin issued by Paxos Trust Company, which is being "
             "used in a Novi pilot program in the United States and Guatemala beginning in October 2021."),
    "ai22": ("We are also making significant investments in artificial intelligence (AI) initiatives, including to recommend relevant "
             "unconnected content across our products, enhance our advertising tools, and develop new product features using generative "
             "AI."),
    "ai23": ("We are making significant investments in AI initiatives, including generative AI, to, among other things, recommend "
             "relevant content across our products, enhance our advertising tools, develop new products, and develop new features for "
             "existing products."),
    "ai25g": ("We have made significant investments in AI initiatives, including generative AI and superintelligence, to, among other "
              "things, recommend relevant content across our products, enhance our advertising tools, develop new products, and develop "
              "new features for existing products, and expect to continue to increase these investments."),
    "ai25": ("We also compete with companies in the development and application of AI, particularly with respect to the development of "
             "frontier AI models, as well as the development and delivery of consumer hardware and augmented and virtual reality products "
             "and services."),
    "cloud": ("These commitments are mostly related to third-party cloud capacity arrangements and our continued investments in servers "
              "and network infrastructure, data centers, and consumer hardware products in Reality Labs.")}
prev_v = facts["history_vintages"][-1]
assert prev_v["fy_label"] == "FY20"
fy_actual = {pp["fy"]: (pp, pp["fy_actual"]) for pp in new_prints if "fy_actual" in pp}
vintages = []
for acc, fy in TENK:
    pK = path(acc, "10-K__*.rows.txt")
    sid = source(acc, f"Meta FY{fy} 10-K", f"the statements of income {fy - 2}-{fy} (Item 6 reserved), the balance sheet, revenue by "
                 "source, the free cash flow reconciliation, the business description, risk factors and Item 5")
    i6 = find(pK, r"Item 6\.\s?\[Reserved\]")
    sh_hdr = line_after(pK, STK, r"^(\d{4}) \| (\d{4}) \| (\d{4})$")
    assert [int(sh_hdr.group(i)) for i in (1, 2, 3)] == [fy, fy - 1, fy - 2]
    kk = {k: row(pK, lab, STK, n=3) for k, lab in
          [("rev", r"Revenue"), ("cor", r"Cost of revenue"), ("oi", r"Income from operations"),
           ("pti", r"Income before (?:provision (?:\(benefit\) )?for )?income taxes"), ("tax", r"Provision (?:\(benefit\) )?for income taxes"),
           ("ni", r"Net income"), ("eps", r"Diluted")]}
    shK = row(pK, r"Diluted", STK, r"^Weighted[- ]average shares used to compute", n=3)
    KY = [fy, fy - 1, fy - 2]
    KV = {k: dict(zip(KY, v[0])) for k, v in kk.items()}
    bal = line_after(pK, BALK, r"^December 31, (\d{4}) \| December 31, (\d{4})$")
    assert int(bal.group(1)) == fy
    cashK, msK = row(pK, r"Cash and cash equivalents", BALK, n=2), row(pK, r"Marketable securities", BALK, n=2)
    fcf_k = row(pK, r"Free [Cc]ash [Ff]low", n=3)
    advK, othK, rlK = row(pK, r"Advertising", n=5), row(pK, r"Other revenue", n=5), row(pK, r"Reality Labs", n=5)
    assert abs(advK[0][0] + othK[0][0] + rlK[0][0] - KV["rev"][fy]) <= 1
    # the Q4 print's year must equal the 10-K's; every earlier year the 10-K reports must equal what the models already read
    qp, qa = fy_actual[fy]
    assert (KV["eps"][fy], KV["rev"][fy] / 1000, shK[0][0]) == (qa["eps_normalized"], qa["revenue_usd_b"], qa["diluted_shares_m"]), fy
    for y in KY[1:]:
        assert KV["eps"][y] == prev_v["eps_normalized"][str(y)], (fy, y, "restated EPS")
        assert KV["rev"][y] / 1000 == prev_v["revenue_usd_b"][str(y)], (fy, y, "restated revenue")
        assert shK[0][KY.index(y)] == prev_v["diluted_shares_m"][str(y)], (fy, y, "restated shares")
    why_q = [quote(pK, s) for s in (MISSION[fy], REVS, RETAIN, COMP_21 if fy == 2021 else COMP_22)]
    season = quote(pK, SEASON)
    div = quote(pK, DIV_Q[fy])
    lst = quote(pK, LIST_Q[fy])
    fyq = quote(pK, "Year Ended December 31,")
    assert not re.search(r"cyclical", text(pK)[0], re.I), fy
    # the theme vocabulary: exactly the expected words, each quoted where it is Meta's own (the reading is in the README)
    hits = sorted({h.lower() for h in re.findall(THEME_RE, text(pK)[0], re.I)})
    assert hits == sorted(THEME_HITS[fy]), (fy, hits)
    tw = [f"e-commerce only as other companies' platforms ('{quote(pK, THEME_Q['ecom'])}') and in lists of laws",
          f"'climate' only as natural disasters' cause ('{quote(pK, THEME_Q['climate'])}') and the economy's"]
    if fy == 2021:
        tw.append(f"blockchain and a stablecoin only as Meta's own payments pilot ('{quote(pK, THEME_Q['novi'])}')")
    if fy >= 2022:
        tw.append(f"generative AI only as Meta's own investments and products ('{quote(pK, THEME_Q['ai22' if fy == 2022 else 'ai25g' if fy == 2025 else 'ai23'])}')"
                  + (f", and AI as a field Meta competes in ('{quote(pK, THEME_Q['ai25'])}')" if fy == 2025 else ""))
    if fy == 2025:
        tw.append(f"the cloud only as capacity Meta buys ('{quote(pK, THEME_Q['cloud'])}')")
    no_words = ("streaming, cord-cutting, greenhouse gases, oil, electric vehicles, crypto, obesity or weight loss" if fy >= 2022 else
                "the cloud, generative artificial intelligence, streaming, cord-cutting, greenhouse gases, oil, electric vehicles, obesity "
                "or weight loss")
    if 2022 <= fy <= 2024:
        no_words = "the cloud, " + no_words
    theme_words = f"the FY{fy} 10-K names {'; '.join(tw)}, and none of " + no_words
    rep = find(pK, r"In \d{4}, we repurchased and subsequently retired \d+ million shares of our Class A common stock for an aggregate "
                   r"amount of \$[\d.]+ billion(?:, which includes[^.]*)?\.").group(0)
    rem = find(pK, rf"As of December 31, {fy}, \$[\d.]+ billion remained available and authorized for repurchases\.").group(0)
    cash_ret = (f"dividend: '{div}'; '{rep}' '{rem}'" if DIV_ANNUAL[fy] or fy == 2023 else f"no dividend ('{div}'); '{rep}' '{rem}'")
    why = " ".join(f"'{s}'" for s in why_q) + f" No filing calls the business cyclical; the 10-K names a season, not a cycle: '{season}'"
    # the history: the ten fiscal years to the latest one (FY2012, excluded, leaves with the FY2022 10-K)
    first = fy - 9
    eps_n, eps_src, rev_n, rev_src, sh_n, sh_src = {}, {}, {}, {}, {}, {}
    for y in range(first, fy + 1):
        if y in KY:
            rev_n[str(y)], rev_src[str(y)] = KV["rev"][y] / 1000, sid
            eps_n[str(y)], eps_src[str(y)] = KV["eps"][y], sid
            sh_n[str(y)], sh_src[str(y)] = shK[0][KY.index(y)], sid
        else:
            rev_n[str(y)], rev_src[str(y)] = prev_v["revenue_usd_b"][str(y)], prev_v["revenue_sources"][str(y)]
            if str(y) in prev_v["eps_normalized"]:
                eps_n[str(y)], eps_src[str(y)] = prev_v["eps_normalized"][str(y)], prev_v["eps_sources"][str(y)]
            sh_n[str(y)], sh_src[str(y)] = prev_v["diluted_shares_m"][str(y)], prev_v["shares_sources"][str(y)]
    excl = {k: v for k, v in prev_v["eps_excluded"].items() if int(k) >= first}
    assert "2012" not in eps_n and (("2012" in excl) == (first <= 2012))
    rvK, oiK, ptiK = KV["rev"][fy], KV["oi"][fy], KV["pti"][fy]
    srcs = [sid] + [s for s in dict.fromkeys(list(eps_src.values()) + list(rev_src.values()) + list(sh_src.values())) if s != sid]
    V = {
        **{k: prev_v[k] for k in ("kind", "margin_signal_name", "exchange", "pe_window_start")},
        "company": "Meta Platforms, Inc.", "listed_symbol": "FB" if fy == 2021 else "META",
        "business_line": ("Meta: Family of Apps (Facebook, Instagram, Messenger, WhatsApp) and Reality Labs; advertising, other revenue "
                          "and Reality Labs revenue"),
        "published": SOURCES[sid]["published"], "sources": srcs, "fy_label": f"FY{fy % 100:02d}", "why": why,
        "eps_normalized": eps_n, "eps_sources": eps_src,
        "eps_excluded": excl, "eps_first_excluded": dict(prev_v["eps_first_excluded"]),
        "revenue_usd_b": rev_n, "revenue_sources": rev_src, "diluted_shares_m": sh_n, "shares_sources": sh_src,
        "statement_years": KY, "item6": i6.group(0),
        "normalization": ("GAAP diluted EPS (attributable to Class A and Class B common stockholders), each year from the latest filing "
                          f"that reports it (Item 6 reserved: the statements give {fy - 2}-{fy}, earlier years carried), the ten fiscal "
                          f"years to FY{fy}; each year is kept at GAAP: no filing publishes a year's EPS excluding only one-offs (the "
                          "releases give per-share effects of " + {2021: "the 2017 Tax Act, the 2019 FTC and Altera charges and the 2020 "
                                                                         "tax election",
                                                                   2022: "the 2022 restructuring",
                                                                   2023: "the 2022-2023 restructuring and the 2023 legal accrual",
                                                                   2024: "the 2022-2023 restructuring and the 2023 legal accrual",
                                                                   2025: "the 2022-2023 restructuring, the 2023 legal accrual and the 2025 "
                                                                         "income tax charge"}[fy] +
                          ", and the non-GAAP measures are revenue and free cash flow only), and no year meets the AAPL FY2002 test or "
                          "its mirror" + ("; FY2012 stays excluded (distorted by the IPO's Pre-2011 RSU expense)" if excl else
                                          "; FY2012, excluded, has left the ten years")),
        "prev_fy_op_margin": r2(oiK / rvK * 100),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} income from operations {money_m(oiK)} / revenue {money_m(rvK)}",
        "prev_fy_pretax_margin": r2(ptiK / rvK * 100),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before provision for income taxes {money_m(ptiK)} / revenue {money_m(rvK)}",
        "prev_fy_gross_margin": r2((rvK - KV["cor"][fy]) / rvK * 100), "prev_fy_sales_growth": r1(pct(KV["rev"][fy - 1], rvK)),
        "tax_rate": round(KV["tax"][fy] / ptiK, 4), "tax_note": f"FY{fy % 100:02d} provision {money_m(KV['tax'][fy])} on pre-tax {money_m(ptiK)}",
        "fcf_b": fcf_k[0][0] / 1000, "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"free cash flow {money_m(fcf_k[0][0])} (the 10-K's reconciliation, the company's definition of the year)",
        "cash_b": (cashK[0][0] + msK[0][0]) / 1000,
        "dividend_annual": DIV_ANNUAL[fy],
        "dividend_note": (f"no dividend: '{div}'" if not DIV_ANNUAL[fy] else
                          f"${DIV_ANNUAL[fy] / 4:.3f} a quarter, annualized: '{div}'".replace(".500 a", ".50 a")),
        "cash_return_text": cash_ret,
        "outlook_words": OUTLOOK.get(fy), "listing_quote": lst, "fiscal_year": fyq, "theme_words": theme_words,
        "groups": [["Advertising", advK[0][0] / 1000, r1(pct(advK[0][1], advK[0][0]))],
                   ["Other revenue", othK[0][0] / 1000, r1(pct(othK[0][1], othK[0][0]))],
                   ["Reality Labs", rlK[0][0] / 1000, r1(pct(rlK[0][1], rlK[0][0]))]],
        "groups_basis": f"FY{fy % 100:02d} revenue by source (FY{fy % 100:02d} growth)",
        "rows": [kk[k][1] for k in kk] + [shK[1], cashK[1], msK[1], fcf_k[1], advK[1], othK[1], rlK[1]],
    }
    if fy == 2023:      # the dividend declared with the Q4 2023 release (the 8-K, same day): the FY2023 10-K's own words
        V["dividend_note"] = f"$0.50 a quarter, annualized: '{div}'"
    vintages.append(V)
    prev_v = V

# ═══════════════════════════ the symbol: NASDAQ: META from 2022-06-09 (the 8-K of 2022-05-31) ═══════════════════════════
LIST_8K = "0001326801-22-000070"
p_l = path(LIST_8K, "8-K__*.rows.txt")
SRC_L = source(LIST_8K, "Meta Platforms 8-K (Item 8.01): the ticker symbol change", "Class A common stock trading under 'META' on "
               "the Nasdaq Global Select Market from the open on June 9, 2022")
q_l = quote(p_l, "On May 31, 2022, Meta Platforms, Inc. issued a press release announcing that its Class A common stock will begin "
                 "trading on The Nasdaq Global Select Market under the new ticker symbol 'META' prior to market open on June 9, 2022.")
listings = [{"published": SOURCES[SRC_L]["published"], "effective": "2022-06-09", "source": SRC_L, "exchange": "NASDAQ",
             "symbol": "META", "quote": q_l}]

# ═══════════════════════════ dividends: each rate from the first filing that states it ═══════════════════════════
DIV_8K = "0001326801-24-000010"
p_d = path(DIV_8K, "8-K__*.rows.txt")
q_d1 = quote(p_d, "On February 1, 2024, Meta's board of directors declared a cash dividend of $0.50 per share of its outstanding Class A "
                  "common stock and Class B common stock, payable on March 26, 2024 to stockholders of record as of the close of "
                  "business on February 22, 2024.")
DIV_10Q = TENQ["Q1 2025"]
p_dq = path(DIV_10Q, "10-Q__*.rows.txt")
SRC_DQ = source(DIV_10Q, "Meta Q1 2025 10-Q", "the first filing that states the quarterly dividend of $0.525 a share")
q_d2 = quote(p_dq, "Our board of directors increased our first quarter 2025 cash dividend by 5% to $0.525 per share of the outstanding "
                   "Class A and Class B common stock.")
q4_23 = next(pp for pp in new_prints if pp["quarter"] == "Q4 2023")
dividends = [{"published": q4_23["published"], "source": q4_23["source"], "quarterly": 0.50, "annual": 2.00, "quote": q_d1,
              "doc": "8-K Item 8.01 with the Q4 2023 release"},
             {"published": SOURCES[SRC_DQ]["published"], "source": SRC_DQ, "quarterly": 0.525, "annual": 2.10, "quote": q_d2,
              "doc": "the Q1 2025 10-Q"}]
# (no 10-K or 10-Q to the last date states a later rate: the Q1-Q3 2026 10-Qs state payments of $0.525, asserted)
for qq in ("Q1 2026", "Q2 2026", "Q3 2026"):
    assert re.search(r"dividend equivalents of \$0\.525 per", text(path(TENQ[qq], "10-Q__*.rows.txt"))[0]), qq

# ═══════════════════════════ the other filings of the period: none guides a number the models read ═══════════════════════════
other = {}
OTHER = {"0001326801-22-000006": "an officer (Item 5.02)",
         "0001326801-22-000028": "the 8-K/A to an officer 8-K (Item 5.02)",
         "0001326801-22-000030": "an officer (Item 5.02)",
         "0001326801-22-000034": "the 8-K/A to an officer 8-K (Item 5.02)",
         "0001326801-22-000066": "the annual meeting's votes (Item 5.07)",
         "0001326801-22-000073": "an officer (Item 5.02)",
         "0001326801-22-000085": "an officer (Item 5.02)",
         "0001326801-22-000090": "the 8-K/A to an officer 8-K (Item 5.02)",
         "0000950103-22-013666": "the first senior notes offering commenced (Item 8.01; the borrowings reach the balance sheet text)",
         "0000950103-22-013830": "the senior notes issued and the indenture (Item 8.01)",
         "0001326801-22-000094": "a director (Item 5.02)",
         "0001326801-22-000116": "the CEO's message on the November 2022 layoffs (Item 7.01): a 2023 total expense range, a cost component",
         "0001326801-23-000015": "an officer (Item 5.02)",
         "0001326801-23-000019": "a director (Item 5.02)",
         "0001326801-23-000023": "an officer (Item 5.02)",
         "0001326801-23-000035": "the CEO's message on the 2023 restructuring (Item 7.01): a lower 2023 total expense range, a cost component",
         "0001326801-23-000038": "an officer (Item 5.02)",
         "0001193125-23-134410": "senior notes issued (Item 8.01)",
         "0001326801-23-000083": "the annual meeting's votes (Item 5.07)",
         "0001326801-24-000003": "an officer (Item 5.02)",
         "0001326801-24-000019": "an officer (Item 5.02)",
         "0001326801-24-000057": "the annual meeting's votes (Item 5.07)",
         "0001193125-24-197873": "senior notes issued (Item 8.01)",
         "0001326801-24-000072": "the bylaws (Item 5.03)",
         "0001326801-25-000005": "directors (Item 5.02)",
         "0001326801-25-000021": "an officer (Item 5.02)",
         "0001326801-25-000027": "a director (Item 5.02)",
         "0001326801-25-000090": "the annual meeting's votes (Item 5.07)",
         "0001193125-25-262593": "senior notes issued (Item 8.01)",
         "0001628280-25-056768": "the derivative litigation settlement's scheduling order (Item 8.01)",
         "0001628280-25-058337": "an officer (Item 5.02)",
         "0001628280-26-002429": "an officer (Item 5.02)",
         "0001628280-26-025108": "an officer (Item 5.02)",
         "0001628280-26-039193": "the annual meeting's votes (Item 5.07)",
         "0001193125-26-204128": "senior notes issued (Item 8.01)",
         "0001193125-26-438017": ("the 6.50% Series A mandatory convertible preferred stock (NASDAQ: METAM, closed 2026-10-29) and forward "
                                  "sale agreements on 40 million Class A shares, unsettled (Items 1.01, 3.03, 5.03): no share issued to "
                                  "the common, no dividend changed by the last date"),
         "0001193125-26-450074": "senior notes issued and the forward sales' additional 6 million shares, unsettled (Item 8.01)",
         "0001193125-26-458525": "euro senior notes issued (Item 8.01)",
         "0001628280-26-075541": ("no Class C share to be issued while the Class C Reclassification Litigation is pending (Item 8.01): the "
                                  "stock dividend stays unpaid")}
for acc, what in OTHER.items():
    r = ROWS[acc]
    other[acc] = {"published": pub(acc)[0], "form": r[2], "items": r[5], "what": what}
# every 8-K, 8-K/A, 10-K/A and 10-Q of the period is a print, a vintage's 10-K, a 10-Q checked above, the symbol 8-K or listed
seen = {a for a, *_ in REL} | {a for a, _ in TENK} | set(TENQ.values()) | set(other) | {LIST_8K}
period = [r[3] for r in ROWS.values() if START < r[1][:10] <= CUT and r[2] in ("8-K", "8-K/A", "10-K", "10-K/A", "10-Q")]
assert set(period) <= seen, sorted(set(period) - seen)
assert set(seen) <= set(ROWS), "a listed filing is not in the index"

# ═══════════════════════════ the fact sheet ═══════════════════════════
facts["prints"] = base_prints + new_prints
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["guides"] = facts["guides"] + guides
facts["listings"] = listings
facts["dividends"] = dividends
facts["adds_nothing"] = {**facts["adds_nothing"], **other}
facts["_doc"] = facts["_doc"] + (" Extended with 2022-2026 by retro/generators/meta/gen_meta_2226.py (every earlier fact asserted "
                                 "unchanged).")
# every earlier fact unchanged
for k, v in BEFORE.items():
    if k in ("prints", "history_vintages", "guides"):
        assert facts[k][:len(v)] == v, k
    elif k in ("sources", "adds_nothing"):
        assert all(facts[k][x] == y for x, y in v.items()), k
    elif k in ("listings", "dividends"):
        assert v == [], k
    elif k != "_doc":
        assert facts[k] == v, k
out = A.out or os.path.join(REPO, "retro", "facts", "META.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_meta_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(SOURCES)} sources, {len(new_prints)} new prints, {len(vintages)} new vintages; checklist {ck} "
      f"({sum(len(v) for v in CHECK.values())} strings)")
for pp in new_prints:
    print(pp["quarter"], pp["published"], pp["sales_pct"], pp["gross_margin_bp"], pp["opex_gap_pp"], pp["mau_pct"], pp["dap_pct"],
          pp["op_margin_bp"], pp["eps_q"], pp["diluted_shares_m"], pp.get("fy_actual", {}).get("eps_normalized"))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["eps_excluded"].keys(), v["dividend_annual"])
for g_ in guides:
    print(g_["quarter"], g_["published"], g_["q_rev_guide_usd_b"], g_["year_ago_q_rev_m"])
