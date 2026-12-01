#!/usr/bin/env python3
"""Extend retro/facts/META.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged (the TRGP and WM pattern; gen_meta_1417.py's successor).

Read from Facebook, Inc.'s (from 2021-10-28 Meta Platforms, Inc.'s) own filings (edgar.py's converted documents): the sixteen earnings
releases of Q4 2017 to Q3 2021 (8-K exhibit 99.1: the highlights table, the statements of income, balance sheets, cash flows, the user
metrics, the one-off footnotes and, from Q1 2020, the outlook commentary), the FY2017-FY2020 10-Ks (selected data, the statements of
income, revenue by source, the free cash flow reconciliation, business, risk factors, Item 5), the twelve 10-Qs of Q1 2018 to Q3 2021
(each quarter's revenue and diluted EPS asserted equal to its release) and every other 8-K and 8-K/A of the period by its items (the
repurchase authorizations, the 8-K of 2021-10-28's name change and intended symbol; none guides a number). Every raw figure is read
from its labelled row in its own filing (the row kept in the fact and written to the verbatim checklist); every rate, margin and gap is
computed; every quoted sentence is asserted in its own filing word for word. Nothing accepted after 2021-12-31 is read.

    python3 retro/tools/edgar.py index 1326801 <dir>
    python3 retro/tools/edgar.py fetch 1326801 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 10-Q 10-K 8-K/A 10-K/A
    python3 -I retro/generators/meta/gen_meta_1821.py --filings <dir> [--facts-in <the 2012-2017 sheet>]
    python3 -I retro/tools/verbatim.py <dir>/checklist_meta_1821.json

The input sheet is the 2012-2017 sheet (gen_meta_1417.py's output, or retro/facts/META.json before this extension); the script refuses
one that already holds a fact after 2017-12-31. Later ranges append the same way.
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
START, CUT = "2017-12-31", "2021-12-31"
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
_later = [p["published"] for k in ("prints", "history_vintages", "guides", "dividends", "company_names") for p in facts[k]
          if p["published"] > START]
assert not _later, ("the input sheet already holds facts after 2017-12-31", _later[:3])
assert sorted(facts["sources"], key=lambda s: int(s[4:])) == [f"META{i}" for i in range(1, 30)], sorted(facts["sources"])
for k in ("guides", "dividends", "events", "company_names", "splits", "listings"):
    assert facts[k] == [], (k, "the 2012-2017 sheet has none")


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


# ═══════════════════════════ the earnings releases (8-K exhibit 99.1), Q4 2017 to Q3 2021 ═══════════════════════════
REL = [("0001326801-18-000006", "Q4 2017", 2017, 4, "2017-12-31"),
       ("0001326801-18-000026", "Q1 2018", 2018, 1, "2018-03-31"),
       ("0001326801-18-000053", "Q2 2018", 2018, 2, "2018-06-30"),
       ("0001326801-18-000063", "Q3 2018", 2018, 3, "2018-09-30"),
       ("0001326801-19-000003", "Q4 2018", 2018, 4, "2018-12-31"),
       ("0001326801-19-000035", "Q1 2019", 2019, 1, "2019-03-31"),
       ("0001326801-19-000053", "Q2 2019", 2019, 2, "2019-06-30"),
       ("0001326801-19-000066", "Q3 2019", 2019, 3, "2019-09-30"),
       ("0001326801-20-000010", "Q4 2019", 2019, 4, "2019-12-31"),
       ("0001326801-20-000046", "Q1 2020", 2020, 1, "2020-03-31"),
       ("0001326801-20-000073", "Q2 2020", 2020, 2, "2020-06-30"),
       ("0001326801-20-000081", "Q3 2020", 2020, 3, "2020-09-30"),
       ("0001326801-21-000011", "Q4 2020", 2020, 4, "2020-12-31"),
       ("0001326801-21-000031", "Q1 2021", 2021, 1, "2021-03-31"),
       ("0001326801-21-000047", "Q2 2021", 2021, 2, "2021-06-30"),
       ("0001326801-21-000062", "Q3 2021", 2021, 3, "2021-09-30")]
# the 10-Q of each quarter: its revenue and diluted EPS must equal the release's (no 10-Q restates a release in the period)
TENQ = {"Q1 2018": "0001326801-18-000032", "Q2 2018": "0001326801-18-000057", "Q3 2018": "0001326801-18-000067",
        "Q1 2019": "0001326801-19-000037", "Q2 2019": "0001326801-19-000055", "Q3 2019": "0001326801-19-000069",
        "Q1 2020": "0001326801-20-000048", "Q2 2020": "0001326801-20-000076", "Q3 2020": "0001326801-20-000084",
        "Q1 2021": "0001326801-21-000033", "Q2 2021": "0001326801-21-000049", "Q3 2021": "0001326801-21-000065"}
STMT = "^CONDENSED CONSOLIDATED STATEMENTS OF INCOME"
BAL = "^CONDENSED CONSOLIDATED BALANCE SHEETS"
CFS = "^CONDENSED CONSOLIDATED STATEMENTS OF CASH FLOWS"
NEXT = {1: "Q2 {y} print (the quarter ends in June)", 2: "Q3 {y} print (the quarter ends in September)",
        3: "Q4 {y} print (the quarter ends in December)", 4: "Q1 {y1} print (the quarter ends in March)"}
# the one-offs each release lists in its own footnote: the per-share effect only, never an EPS without them (kept in EPS)
ONE_OFF = {
    "Q4 2017": r"\(1\) In December 2017, the 2017 Tax Cuts and Jobs Act was enacted and significantly impacted U\.S\. tax law\. As a result "
               r"of this legislation, our fourth quarter and full year 2017 provision for income taxes increased by \$2\.27 billion, which "
               r"impacted our effective tax rate, net income and diluted EPS for such periods\. Our diluted EPS decreased by \$0\.77 for "
               r"both the fourth quarter and full year 2017\.",
    "Q1 2019": r"\*Includes a \$3\.0 billion legal expense accrued in the first quarter of 2019 related to the ongoing U\.S\. Federal Trade "
               r"Commission \(FTC\) matter as discussed below\. As this expense is not expected to be tax-deductible, it had no effect on "
               r"our provision for income taxes\. Excluding this expense, our operating margin would have been 20 percentage points "
               r"higher, our effective tax rate would have been 14 percentage points lower and our diluted EPS would have been \$1\.04 "
               r"higher\.",
    "Q2 2019": r"\*Includes an additional \$2\.0 billion legal expense related to the U\.S\. Federal Trade Commission \(FTC\) settlement and "
               r"a \$1\.1 billion income tax expense due to the developments in Altera Corp\. v\. Commissioner, as discussed below\. As the "
               r"FTC expense is not expected to be tax-deductible, it had no effect on our provision for income taxes\. Excluding these "
               r"expenses, our operating margin would have been 12 percentage points higher, our effective tax rate would have been 30 "
               r"percentage points lower and our diluted EPS would have been \$1\.08 higher\.",
    "Q3 2020": r"\(1\) Our third quarter 2020 effective tax rate was 4%, which reflects a one-time income tax benefit of \$913 million "
               r"related to the effects of a tax election to capitalize and amortize certain research and development expenses for U\.S\. "
               r"income tax purposes\. Excluding this tax benefit, our effective tax rate would have been 11 percentage points higher and "
               r"our diluted EPS would have been \$0\.31 lower\."}
# the year-ago quarter's one-off as the later release prints it (the same items, a year on)
ONE_OFF_PRIOR = {
    "Q1 2020": r"\(1\) Includes a \$3\.0 billion legal expense accrued in the first quarter of 2019 related to our settlement with the U\.S\. "
               r"Federal Trade Commission \(FTC\)\.",
    "Q2 2020": r"\(1\) Includes an additional \$2\.0 billion legal expense related to our settlement with the U\.S\. Federal Trade Commission "
               r"\(FTC\) and a \$1\.1 billion income tax expense due to the Altera Ninth Circuit Opinion, both accrued in the second quarter "
               r"of 2019\.",
    "Q3 2021": ONE_OFF["Q3 2020"]}
# the outlook commentary (from Q1 2020): each release's revenue words and its total expense outlook (display only), and the one revenue
# guide in numbers of the period (Q3 2021's fourth-quarter range: a 'guides' fact)
OUTLOOK_REV = {
    "Q1 2020": r"Due to the increasing uncertainty in our business outlook, we are not providing specific revenue guidance for the second "
               r"quarter or full-year 2020, but rather a snapshot on revenue performance in the second quarter thus far\.",
    "Q2 2020": r"We expect our full quarter year-over-year ad revenue growth rate for the third quarter of 2020 will be roughly similar to "
               r"this July performance\.",
    "Q3 2020": r"We expect our fourth quarter 2020 year-over-year ad revenue growth rate to be higher than our reported third quarter 2020 "
               r"rate, driven by continued strong advertiser demand during the holiday season\.",
    "Q4 2020": r"As a result, we expect year-over-year growth rates in total revenue to remain stable or modestly accelerate sequentially in "
               r"the first and second quarters of 2021\.",
    "Q1 2021": r"We expect second quarter 2021 year-over-year total revenue growth to remain stable or modestly accelerate relative to the "
               r"growth rate in the first quarter of 2021 as we lap slower growth related to the pandemic during the second quarter of "
               r"2020\.",
    "Q2 2021": r"In the third and fourth quarters of 2021, we expect year-over-year total revenue growth rates to decelerate significantly "
               r"on a sequential basis as we lap periods of increasingly strong growth\.",
    "Q3 2021": r"We expect fourth quarter 2021 total revenue to be in a range of \$31\.5 billion to \$34 billion\."}
OUTLOOK_EXP = {
    "Q1 2020": r"we expect total expenses in 2020 to be between \$52-56 billion, down from the prior range of \$54-59 billion",
    "Q2 2020": r"We expect total expenses in 2020 to be in the range of \$52-55 billion, narrowed slightly from the prior range of \$52-56 "
               r"billion\.",
    "Q3 2020": r"We expect 2020 total expenses to be in the range of \$53-54 billion, narrowed from our prior range of \$52-55 billion\.",
    "Q4 2020": r"We expect 2021 total expenses to be in the range of \$68-73 billion, unchanged from our prior outlook\.",
    "Q1 2021": r"We expect 2021 total expenses to be in the range of \$70-73 billion, updated from our prior outlook of \$68-73 billion\.",
    "Q2 2021": r"We expect 2021 total expenses to be in the range of \$70-73 billion, unchanged from our prior outlook\.",
    "Q3 2021": r"We expect 2021 total expenses to be in the range of \$70-71 billion, updated from our prior outlook of \$70-73 billion\."}
# the repurchase authorizations stated in an earnings 8-K's Item 8.01 (the 8-K of 2018-12-07 states its own, below)
AUTH_8K = {
    "Q1 2018": r"On April 25, 2018, Facebook announced an increase of \$9\.0 billion in the amount authorized under its share repurchase "
               r"program\.",
    "Q4 2019": r"On January 29, 2020, Facebook announced an increase of \$10\.0 billion in the amount authorized under its share "
               r"repurchase program\.",
    "Q4 2020": r"On January 27, 2021, Facebook announced an increase of \$25 billion in the amount authorized for repurchases under the "
               r"program\.",
    "Q3 2021": r"On October 25, 2021, Facebook announced an increase of \$50 billion in the amount authorized for repurchases under the "
               r"program\."}
BB_8K = "0001326801-18-000069"
p_bb = path(BB_8K, "8-K__*.rows.txt")
SRC_BB = source(BB_8K, "Facebook 8-K (Item 8.01): the share repurchase program increased",
                "the board's approval of an additional $9.0 billion of Class A common stock repurchases")
q_bb = find(p_bb, r"On December 6, 2018, the Board of Directors \(the “Board”\) of Facebook, Inc\. \(the “Company”\) approved an increase of "
                  r"\$9\.0 billion in the amount authorized under the Company’s share repurchase program\.").group(0)
programs = [{"published": SOURCES[SRC_BB]["published"], "source": SRC_BB, "quote": q_bb}]

base_prints = facts["prints"]
prev_sales = base_prints[-1]["raw"]["sales_m"]
assert base_prints[-1]["quarter"] == "Q3 2017"
new_prints, guides = [], []
year_ago_q4 = {}
for acc, quarter, fy, q, pend in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    p8k = path(acc, "8-K__*.rows.txt")
    docn = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    sid = source(acc, f"Facebook {quarter} earnings release (8-K, exhibit 99.1)",
                 f"the {quarter} statements of income, balance sheet and cash flows, the user metrics, the advertising line"
                 + (", the outlook commentary" if quarter in OUTLOOK_REV else ""), doc=docn)
    day, when, t_acc = pub(acc)
    cols = 4 if q > 1 else 2
    hdr = line_after(p, STMT, r"^(\d{4})(?:\s*\(1\)|\*)? \| (\d{4})")
    cur_first = int(hdr.group(1)) == fy
    assert cur_first and int(hdr.group(2)) == fy - 1, (quarter, hdr.group(0))

    def g(lab, anchor=STMT, after=None):
        v, line = row(p, lab, anchor, after, n=cols)
        v = [v[1], v[0]] + ([v[3], v[2]] if cols == 4 else [])   # normalized to [year-ago quarter, quarter, year-ago period, period]
        return v, line
    rev, cor, rd, sm, ga = g(r"Revenue"), g(r"Cost of revenue"), g(r"Research and development"), g(r"Marketing and sales"), \
        g(r"General and administrative")
    oi = g(r"Income from operations")
    pti = g(r"Income before provision for income taxes")
    ni = g(r"Net income")
    eps = g(r"Diluted")
    shr = g(r"Diluted", STMT, r"^Weighted[- ]average shares")
    bh = line_after(p, BAL, r"^([A-Z][a-z]+ \d+, \d{4}) \| ([A-Z][a-z]+ \d+, \d{4})$")
    assert bh.group(1) == long_date(pend), (quarter, bh.group(0))

    def gb(lab):
        v, line = row(p, lab, BAL, n=2)
        return v[0], line

    def gb0(lab):      # a line the balance sheet does not print (no borrowings in the period; operating leases from 2019) is zero
        try:
            return gb(lab)
        except (AssertionError, StopIteration):
            return (0.0, None)
    cash, msec = gb(r"Cash and cash equivalents"), gb(r"Marketable securities")
    olc, oln = gb0(r"Operating lease liabilities, current"), gb0(r"Operating lease liabilities, non-current")
    ltd = gb0(r"Long-term debt")
    assert not ltd[0] and not re.search(r"capital lease obligations \|", text(p)[0], re.I), (quarter, "a borrowing or capital lease")
    m = find(p, r"(?:Facebook m|M)onthly active users \(MAUs\) – MAUs were ([\d.]+) (million|billion) as of [A-Z][a-z]+ \d+, \d{4}, an "
                r"increase of (\d+)% year-over-year\.")
    mau_b = float(m.group(1)) / (1000 if m.group(2) == "million" else 1)
    mau_pct = float(m.group(3))
    dau = find(p, r"(?:Facebook d|D)aily active users \(DAUs\) – DAUs were [\d.]+ (?:million|billion) on average for [A-Z][a-z]+ \d{4}, "
                  r"an increase of \d+% year-over-year\.").group(0)
    assert not find(p, r"Mobile MAUs", required=False), quarter
    call = find(p, r"Facebook will host a conference call to discuss the results at [23] p\.m\. PT / [56] p\.m\. ET today\.").group(0)
    av, al = row(p, r"Advertising(?:\(1\))?")
    adv = f"advertising revenue {money_m(av[0])} vs {money_m(av[1])} a year earlier (the release's highlights table: '{al}')"
    assert av[0] <= rev[0][1], quarter
    raw = {"sales_m": rev[0][1], "sales_prior_m": rev[0][0], "sales_prev_q_m": prev_sales, "cost_m": cor[0][1], "cost_prior_m": cor[0][0],
           "rd_m": rd[0][1], "rd_prior_m": rd[0][0], "sm_m": sm[0][1], "sm_prior_m": sm[0][0], "ga_m": ga[0][1], "ga_prior_m": ga[0][0],
           "op_income_m": oi[0][1], "op_income_prior_m": oi[0][0]}
    rel = f"{t_acc:%b} {t_acc.day}"
    pp = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": rel,
          "release_time": (f"after the close on {rel}: 8-K {when}; '{call}' public before the open of the next trading day"),
          "period_end": pend, "raw": raw,
          "rows": {"rev": rev[1], "cor": cor[1], "rd": rd[1], "sm": sm[1], "ga": ga[1], "oi": oi[1], "pti": pti[1], "ni": ni[1],
                   "eps": eps[1], "shares": shr[1], "cash": cash[1], "ms": msec[1],
                   **{k: v[1] for k, v in (("olc", olc), ("oln", oln)) if v[1]}},
          **derived(raw)}
    assert "after the 16:00 ET close" in when, (quarter, when)
    lease = (f"operating lease liabilities {money_m(olc[0])} current and {money_m(oln[0])} non-current" if olc[0] or oln[0]
             else "no capital lease obligations")
    pp.update(mau_b=round(mau_b, 3), mau_pct=mau_pct, mau_note=f"'{m.group(0)}' '{dau}'", mobile_reported=False,
              eps_q=eps[0][1], eps_q_prior=eps[0][0], diluted_shares_m=shr[0][1],
              shares_note=f"diluted shares {shr[0][1]:,.0f}M (GAAP)", cash_b=(cash[0] + msec[0]) / 1000,
              debt_note="no borrowings; " + lease, next_print=NEXT[q].format(y=fy, y1=fy + 1), note=None)
    pp["sales_note"] = (f"revenue {money_m(raw['sales_m'])} vs {money_m(raw['sales_prior_m'])} a year earlier, "
                        f"{money_m(prev_sales)} the quarter before; {adv}")
    eps_note = f"GAAP diluted EPS {eps_s(eps[0][1])} vs {eps_s(eps[0][0])}"
    if quarter in ONE_OFF:
        eps_note += f" (one-offs in, as published: '{find(p, ONE_OFF[quarter]).group(0)}')"
    if quarter in ONE_OFF_PRIOR:
        eps_note += f" (the year-ago quarter as the release prints it: '{find(p, ONE_OFF_PRIOR[quarter]).group(0)}')"
    pp["eps_note"] = eps_note
    # the quarter's repurchases, from the release's statement of cash flows (current column first)
    bb = row(p, r"Repurchases of Class A common stock", CFS, n=cols)
    pp["rows"]["repurchases"] = bb[1]
    crt = (f"no dividend; repurchases of Class A common stock {money_m(-bb[0][0])} in the quarter (the release's statement of cash "
           f"flows)")
    if quarter in AUTH_8K:
        crt += f"; the 8-K's Item 8.01: '{find(p8k, AUTH_8K[quarter]).group(0)}'"
    pp["cash_return_text"] = crt
    if quarter in OUTLOOK_REV:
        rv = find(p, OUTLOOK_REV[quarter]).group(0)
        ex = find(p, OUTLOOK_EXP[quarter]).group(0)
        pp["outlook_note"] = f"the release's outlook commentary: '{rv}' and '{ex}' (total expenses: a cost component, display only)"
    if quarter == "Q3 2021":      # the period's only revenue guide in numbers: the next quarter's total revenue, a dollar range
        gq = find(p, r"We expect fourth quarter 2021 total revenue to be in a range of \$(31\.5) billion to \$(34) billion\.")
        ya = year_ago_q4[2020]
        guides.append({"fy": 2021, "published": day, "source": sid, "quarter": "Q4 2021", "q_rev_guide_usd_b": [float(gq.group(1)), float(gq.group(2))],
                       "year_ago_q_rev_m": ya[0], "year_ago_source": ya[1], "quote": gq.group(0)})
    # the 10-Q's revenue and diluted EPS equal the release's
    if quarter in TENQ:
        pq = path(TENQ[quarter], "10-Q__*.rows.txt")
        qr = row(pq, r"Revenue", STMT, n=cols)[0]
        qe = row(pq, r"Diluted", STMT, n=cols)[0]
        assert rev[0][1] == qr[0] and eps[0][1] == qe[0], (quarter, "the 10-Q differs from the release", qr, qe)
    if q == 4:      # the Q4 print's full year extends the history until the 10-K (the rollover rule)
        year_ago_q4[fy] = (rev[0][1], sid)
        rvy, rvy0, cy, oiy, ptiy, niy = rev[0][3], rev[0][2], cor[0][3], oi[0][3], pti[0][3], ni[0][3]
        epsy, shy = eps[0][3], shr[0][3]
        ng = find(p, r"we use the following non-GAAP financial measures: revenue excluding foreign exchange effect, advertising revenue "
                     r"excluding foreign exchange effect,? and free cash flow\.").group(0)
        why_kept = {2017: "the Tax Act's $2.27 billion, the release's only listed one-off, is under half its $15,934M of net income, and the "
                          "release gives its per-share effect ($0.77), never an EPS without it",
                    2018: "the release lists no one-off",
                    2019: "the FTC accruals ($3.0 billion in Q1, $2.0 billion in Q2) and the Altera tax expense ($1.1 billion in Q2), the "
                          "year's listed one-offs, sum to $6.1 billion against $18,485M of net income, and the Q1 and Q2 releases give "
                          "their per-share effects ($1.04, $1.08), never an EPS without them",
                    2020: "the Q3 2020 one-time tax benefit ($913 million), the year's listed one-off, is a twentieth of its $29,146M of "
                          "net income, and the release gives its per-share effect ($0.31), never an EPS without it"}[fy]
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
    prev_sales = rev[0][1]

for pp in new_prints:
    assert pp["published"] > pp["period_end"]

# ═══════════════════════════ the FY2017-FY2020 10-Ks (four vintages) ═══════════════════════════
TENK = [("0001326801-18-000009", 2017), ("0001326801-19-000009", 2018), ("0001326801-20-000013", 2019), ("0001326801-21-000014", 2020)]
SELK = r"^Item 6\.(?: \| )?Selected Financial Data\.?$"
STK = r"^CONSOLIDATED STATEMENTS OF INCOME$"
MISSION = "Our mission is to give people the power to build community and bring the world closer together."
REVS = "We generate substantially all of our revenue from selling advertising placements to marketers."
RETAIN = ("If we fail to retain existing users or add new users, or if our users decrease their level of engagement with our products, "
          "our revenue, financial results, and business may be significantly harmed.")
COMP_17 = ("We face significant competition in every aspect of our business, including from companies that facilitate communication "
           "and the sharing of content and information, companies that enable marketers to display advertising, companies that "
           "distribute video and other forms of media content, and companies that provide development platforms for applications "
           "developers.")
COMP_20 = ("We face significant competition in every aspect of our business, including, but not limited to, companies that facilitate "
           "the ability of users to share, communicate, and discover content and information online or enable marketers to reach "
           "their existing or prospective audiences, including, for example, Google, Apple, YouTube, Tencent, Snap, Twitter, "
           "ByteDance, Microsoft, and Amazon.")
WHY = {2017: [MISSION, REVS, RETAIN, COMP_17], 2018: [MISSION, REVS, RETAIN, COMP_17], 2019: [MISSION, REVS, RETAIN, COMP_17],
       2020: [MISSION, REVS, RETAIN, COMP_20]}
OUTLOOK = {2017: ("We expect that our user growth and revenue growth rates will decline over time as the size of our active user base "
                  "increases, and it is possible that the size of our active user base may fluctuate or decline in one or more markets, "
                  "particularly as we achieve greater market penetration."),
           2018: "We expect our revenue growth rate will continue to decline over time as our revenue increases to higher levels.",
           2019: "We expect our revenue growth rate will continue to decline over time as our revenue increases to higher levels.",
           2020: "We also expect our revenue growth rate will continue to decline over time as our revenue increases to higher levels."}
CASHRET = {
    2017: ("In November 2016, our board of directors authorized a $6.0 billion share repurchase program of our Class A common stock that "
           "commenced in 2017 and does not have an expiration date.",
           "During 2017, we repurchased and subsequently retired approximately 13 million shares of our Class A common stock for an "
           "aggregate amount of approximately $2.07 billion."),
    2018: ("In December 2018, our board of directors authorized an additional $9.0 billion of repurchases under this program.",
           "During the year ended December 31, 2018, we repurchased and subsequently retired 79 million shares of our Class A common "
           "stock for $12.93 billion.",
           "As of December 31, 2018, $9.0 billion remained available and authorized for repurchases."),
    2019: ("In 2019, we repurchased and subsequently retired 22 million shares of our Class A common stock for $4.10 billion.",
           "As of December 31, 2019, $4.90 billion remained available and authorized for repurchases.",
           "In January 2020, an additional $10.0 billion of repurchases was authorized under this program."),
    2020: ("In 2020, we repurchased and subsequently retired 27 million shares of our Class A common stock for $6.30 billion.",
           "As of December 31, 2020, $8.60 billion remained available and authorized for repurchases.",
           "In January 2021, an additional $25 billion of repurchases was authorized under this program.")}
# the live themes' words, read on each 10-K: every hit of the theme vocabulary, asserted to be exactly these (none names the business
# a theme displaces as Facebook's own: e-commerce as other companies' platforms or a body of law, 'climate' as the economy's, crypto as
# Facebook's own Libra/Diem payments project, not a payments network, bank, exchange or remittance business Facebook runs)
THEME_RE = (r"\bcloud\b|cyclical|e-commerce|ecommerce|\bstreaming\b|cord[- ]cutting|climate|greenhouse|\boil\b|crypto|blockchain|"
            r"electric vehicle|\bEVs?\b|stablecoin")
THEME_HITS = {2017: [], 2018: ["e-commerce"], 2019: ["e-commerce", "blockchain"],
              2020: ["e-commerce", "blockchain", "climate"]}
THEME_Q = {
    "ecom": "or features into products they control such as mobile device operating systems, search engines, browsers, or e-commerce "
            "platforms",
    "libra": ("In June 2019, we announced our participation in the Libra Association, which will oversee a proposed digital payments "
              "system powered by blockchain technology, and our plans for Calibra, a digital wallet for Libra which we expect to launch in "
              "Messenger, WhatsApp, and as a standalone application."),
    "diem": ("In June 2019, we announced our participation in the Diem Association, which will oversee a proposed digital payments "
             "system powered by blockchain technology, and our plans for Novi, a digital wallet for Diem which we expect to launch as a "
             "standalone application and subsequently in Messenger and WhatsApp."),
    "climate": "Volatility in the global economic climate and financial markets"}
prev_v = facts["history_vintages"][-1]
assert prev_v["fy_label"] == "FY16"
fy_actual = {pp["fy"]: (pp, pp["fy_actual"]) for pp in new_prints if "fy_actual" in pp}
vintages = []
for acc, fy in TENK:
    pK = path(acc, "10-K__*.rows.txt")
    sid = source(acc, f"Facebook FY{fy} 10-K", f"selected financial data {fy - 4}-{fy}, the statements of income {fy - 2}-{fy} (diluted "
                 "shares), revenue by source, the free cash flow reconciliation, the business description, risk factors and Item 5")
    hdr = line_after(pK, SELK, r"^(\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4})$")
    KY = [int(hdr.group(i)) for i in range(1, 6)]
    assert KY == [fy - i for i in range(5)], KY
    kk = {k: row(pK, lab, SELK, n=5) for k, lab in
          [("rev", r"Revenue"), ("oi", r"Income from operations"), ("pti", r"Income before provision for income taxes"),
           ("ni", r"Net income"), ("eps", r"Diluted")]}
    KV = {k: dict(zip(KY, v[0])) for k, v in kk.items()}
    cash_k = row(pK, r"Cash, cash equivalents, and marketable securities", SELK, n=5)
    fcf_k = row(pK, r"Free cash flow(?:\(1\))?", SELK, n=5)
    sh_hdr = line_after(pK, STK, r"^(\d{4}) \| (\d{4}) \| (\d{4})$")
    assert [int(sh_hdr.group(i)) for i in (1, 2, 3)] == [fy, fy - 1, fy - 2]
    corK = row(pK, r"Cost of revenue", STK, n=3)
    taxK = row(pK, r"Provision for income taxes", STK, n=3)
    shK = row(pK, r"Diluted", STK, r"^Weighted[- ]average shares used to compute", n=3)
    advK = row(pK, r"Advertising", n=3)
    oth_lab = "Payments and other fees" if fy <= 2018 else "Other revenue"
    payK = row(pK, oth_lab, n=3)
    assert abs(advK[0][0] + payK[0][0] - KV["rev"][fy]) <= 1
    # the Q4 print's year and every earlier year the vintage reports must equal what the models already read (no restatement)
    qp, qa = fy_actual[fy]
    assert (KV["eps"][fy], KV["rev"][fy] / 1000, shK[0][0]) == (qa["eps_normalized"], qa["revenue_usd_b"], qa["diluted_shares_m"]), fy
    for y in KY[1:]:
        if str(y) in prev_v["eps_normalized"]:
            assert KV["eps"][y] == prev_v["eps_normalized"][str(y)], (fy, y, "restated EPS")
        if str(y) in prev_v["revenue_usd_b"]:
            assert KV["rev"][y] / 1000 == prev_v["revenue_usd_b"][str(y)], (fy, y, "restated revenue")
    for i, y in enumerate((fy, fy - 1, fy - 2)):
        if str(y) in prev_v["diluted_shares_m"]:
            assert shK[0][i] == prev_v["diluted_shares_m"][str(y)], (fy, y, "restated shares")
    why_q = [quote(pK, s) for s in WHY[fy]]
    season = quote(pK, "Advertising spending is traditionally seasonally strong in the fourth quarter of each year.")
    outlook = quote(pK, OUTLOOK[fy])
    div = quote(pK, "We have never declared or paid cash dividends on our capital stock.")
    lst = quote(pK, "Our Class A common stock has been listed on the Nasdaq Global Select Market under the symbol \"FB\" since May 18, "
                    "2012.")
    fyq = quote(pK, "Year Ended December 31,")
    # the theme vocabulary: exactly the expected words, each quoted where it is Facebook's own (the reading is in the README)
    hits = sorted({h.lower() for h in re.findall(THEME_RE, text(pK)[0], re.I)})
    assert hits == sorted(THEME_HITS[fy]), (fy, hits)
    tw = []
    if "e-commerce" in hits:
        tw.append(f"e-commerce only as other companies' platforms ('{quote(pK, THEME_Q['ecom'])}')"
                  + (" and in a list of laws" if fy == 2020 else ""))
    if "blockchain" in hits:
        tw.append(f"crypto only as Facebook's own proposed payments project ('{quote(pK, THEME_Q['libra' if fy == 2019 else 'diem'])}')")
    if "climate" in hits:
        tw.append(f"'climate' only as the economy's ('{quote(pK, THEME_Q['climate'])}')")
    no_words = ("the cloud, streaming, cord-cutting, greenhouse gases, oil or electric vehicles" if tw else
                "the cloud, e-commerce, streaming, cord-cutting, climate, greenhouse gases, oil, electric vehicles or crypto")
    theme_words = (f"the FY{fy} 10-K names {'; '.join(tw)}, and none of " + no_words) if tw else f"the FY{fy} 10-K names none of " + no_words
    cash_ret = f"no dividend ('{div}'); " + " ".join(f"'{quote(pK, s)}'" for s in CASHRET[fy])
    why = " ".join(f"'{s}'" for s in why_q) + f" No filing calls the business cyclical; the 10-K names a season, not a cycle: '{season}'"
    # the history: the ten fiscal years to the latest one (the procedure's rule; FY2009 leaves with the FY2019 10-K, FY2010 with the
    # FY2020 10-K), FY2012 still reported and excluded
    first = max(fy - 9, 2009)      # the history starts with FY2009 (FY2007-FY2008 are losses and the first years)
    eps_n, eps_src, rev_n, rev_src, sh_n, sh_src = {}, {}, {}, {}, {}, {}
    for y in range(first, fy + 1):
        if y in KY:
            rev_n[str(y)], rev_src[str(y)] = KV["rev"][y] / 1000, sid
            if y != 2012:
                eps_n[str(y)], eps_src[str(y)] = KV["eps"][y], sid
        else:
            rev_n[str(y)], rev_src[str(y)] = prev_v["revenue_usd_b"][str(y)], prev_v["revenue_sources"][str(y)]
            if str(y) in prev_v["eps_normalized"]:
                eps_n[str(y)], eps_src[str(y)] = prev_v["eps_normalized"][str(y)], prev_v["eps_sources"][str(y)]
        if y in (fy, fy - 1, fy - 2):
            sh_n[str(y)], sh_src[str(y)] = shK[0][(fy, fy - 1, fy - 2).index(y)], sid
        else:
            sh_n[str(y)], sh_src[str(y)] = prev_v["diluted_shares_m"][str(y)], prev_v["shares_sources"][str(y)]
    assert "2012" not in eps_n and "2012" in rev_n
    rvK, oiK, ptiK = KV["rev"][fy], KV["oi"][fy], KV["pti"][fy]
    srcs = [sid] + [s for s in dict.fromkeys(list(eps_src.values()) + list(rev_src.values()) + list(sh_src.values())) if s != sid]
    V = {
        **{k: prev_v[k] for k in ("kind", "margin_signal_name", "company", "exchange", "listed_symbol", "pe_window_start")},
        "business_line": ("Facebook: users, developers and advertisers; advertising and Payments and other fees revenue" if fy <= 2018 else
                          "Facebook: users, developers and advertisers; advertising and other revenue (consumer hardware, Payments fees)"),
        "published": SOURCES[sid]["published"], "sources": srcs, "fy_label": f"FY{fy % 100:02d}", "why": why,
        "eps_normalized": eps_n, "eps_sources": eps_src,
        "eps_excluded": dict(prev_v["eps_excluded"]), "eps_first_excluded": dict(prev_v["eps_first_excluded"]),
        "revenue_usd_b": rev_n, "revenue_sources": rev_src, "diluted_shares_m": sh_n, "shares_sources": sh_src,
        "normalization": ("GAAP diluted EPS attributable to Class A and Class B common stockholders (two-class method; the Class A "
                          f"column assumes the conversion of Class B), each year from the latest filing that reports it, the ten fiscal "
                          f"years to FY{fy}; each year is kept at GAAP: no filing publishes an EPS excluding only one-offs (the releases "
                          "give the per-share effects of " + {2017: "the 2017 Tax Act", 2018: "the 2017 Tax Act",
                                                              2019: "the 2017 Tax Act and the 2019 FTC and Altera charges",
                                                              2020: "the 2017 Tax Act, the 2019 FTC and Altera charges and the 2020 "
                                                                    "tax election"}[fy] +
                          ", and the non-GAAP measures are revenue and free cash flow only), and no year meets the AAPL FY2002 test or "
                          "its mirror; FY2012 stays excluded (distorted by the IPO's Pre-2011 RSU expense)"),
        "prev_fy_op_margin": r2(oiK / rvK * 100),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} income from operations {money_m(oiK)} / revenue {money_m(rvK)}",
        "prev_fy_pretax_margin": r2(ptiK / rvK * 100),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before provision for income taxes {money_m(ptiK)} / revenue {money_m(rvK)}",
        "prev_fy_gross_margin": r2((rvK - corK[0][0]) / rvK * 100), "prev_fy_sales_growth": r1(pct(KV["rev"][fy - 1], rvK)),
        "tax_rate": round(taxK[0][0] / ptiK, 4), "tax_note": f"FY{fy % 100:02d} provision {money_m(taxK[0][0])} on pre-tax {money_m(ptiK)}",
        "fcf_b": fcf_k[0][0] / 1000, "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"free cash flow {money_m(fcf_k[0][0])} (the 10-K's reconciliation, the company's definition of the year)",
        "cash_b": cash_k[0][0] / 1000,
        "dividend_annual": 0.0, "dividend_note": f"no dividend: '{div}'",
        "cash_return_text": cash_ret,
        "outlook_words": outlook, "listing_quote": lst, "fiscal_year": fyq, "theme_words": theme_words,
        "groups": [["Advertising", advK[0][0] / 1000, r1(pct(advK[0][1], advK[0][0]))],
                   [oth_lab, payK[0][0] / 1000, r1(pct(payK[0][1], payK[0][0]))]],
        "groups_basis": f"FY{fy % 100:02d} revenue by source (FY{fy % 100:02d} growth)",
        "rows": [kk[k][1] for k in kk] + [shK[1], cash_k[1], fcf_k[1], corK[1], advK[1], payK[1], taxK[1]],
    }
    vintages.append(V)
    prev_v = V

# ═══════════════════════════ the name change (8-K of 2021-10-28): the company's name from its date; the symbol stays FB ═══════════════════════════
NAME_8K = "0001326801-21-000071"
p_n = path(NAME_8K, "8-K__*.rows.txt")
SRC_N = source(NAME_8K, "Meta Platforms 8-K (Items 5.03, 8.01): the name change", "the corporate name Meta Platforms, Inc. from "
               "October 28, 2021, and the intended new ticker symbol")
q_n = quote(p_n, "On October 28, 2021, Facebook, Inc. (the “Company”) changed its corporate name to Meta Platforms, Inc., pursuant to an "
                 "amended and restated certificate of incorporation filed with the Delaware Secretary of State on October 28, 2021 (the "
                 "“Name Change”).")
q_sym = quote(p_n, "The Company also announced that it intends for its Class A common shares to cease trading under the ticker symbol "
                   "“FB” and begin trading under its new ticker symbol, “MVRS”, on the Nasdaq Global Select Market, which the Company "
                   "expects to be effective on December 1, 2021.")
company_names = [{"published": SOURCES[SRC_N]["published"], "source": SRC_N, "company": "Meta Platforms, Inc.", "quote": q_n,
                  "symbol_note": (f"the symbol stays FB: the 8-K states an intention ('{q_sym}'), and no filing of the period states that "
                                  "the change took effect")}]

# ═══════════════════════════ the other filings of the period: none guides a number ═══════════════════════════
other = {}
OTHER = {"0001326801-18-000003": "an officer (Item 5.02)",
         "0001193125-18-145181": "a director (Item 5.02)",
         "0001326801-18-000037": "a director and committee changes (Items 5.02, 8.01)",
         "0001326801-18-000039": "the 8-K/A to the director 8-K (Item 5.02)",
         "0001326801-18-000049": "the annual meeting's votes (Item 5.07)",
         "0001326801-18-000060": "the notice of the Class C Reclassification Litigation's dismissal order (Item 8.01)",
         "0001326801-19-000016": "officers (Item 5.02)",
         "0001326801-19-000029": "the indemnification agreement and bylaws (Items 5.02, 5.03)",
         "0001326801-19-000043": "the annual meeting's votes (Item 5.07)",
         "0001326801-20-000018": "a director (Item 5.02)",
         "0001326801-20-000023": "a director (Item 5.02)",
         "0001326801-20-000028": "directors (Item 5.02)",
         "0001326801-20-000031": "a director (Item 5.02)",
         "0001326801-20-000058": "the annual meeting's votes (Item 5.07)",
         "0001326801-21-000040": "the annual meeting's votes (Item 5.07)",
         "0001326801-21-000053": "an officer (Item 5.02)"}
for acc, what in OTHER.items():
    r = ROWS[acc]
    other[acc] = {"published": pub(acc)[0], "form": r[2], "items": r[5], "what": what}
# every 8-K, 8-K/A, 10-K/A and 10-Q of the period is a print, a vintage's 10-K, a 10-Q checked above, a repurchase or name 8-K or listed
seen = {a for a, *_ in REL} | {a for a, _ in TENK} | set(TENQ.values()) | set(other) | {BB_8K, NAME_8K}
period = [r[3] for r in ROWS.values() if START < r[1][:10] <= CUT and r[2] in ("8-K", "8-K/A", "10-K", "10-K/A", "10-Q")]
assert set(period) <= seen, sorted(set(period) - seen)
assert set(seen) <= set(ROWS), "a listed filing is not in the index"

# ═══════════════════════════ the fact sheet ═══════════════════════════
facts["prints"] = base_prints + new_prints
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["guides"] = guides
facts["company_names"] = company_names
facts["buyback_programs"] = facts["buyback_programs"] + programs
facts["adds_nothing"] = {**facts["adds_nothing"], **other}
facts["_doc"] = facts["_doc"] + (" Extended with 2018-2021 by retro/generators/meta/gen_meta_1821.py (every earlier fact asserted "
                                 "unchanged).")
# every earlier fact unchanged
for k, v in BEFORE.items():
    if k in ("prints", "history_vintages", "buyback_programs"):
        assert facts[k][:len(v)] == v, k
    elif k in ("sources", "adds_nothing"):
        assert all(facts[k][x] == y for x, y in v.items()), k
    elif k in ("guides", "company_names"):
        assert v == [], k
    elif k != "_doc":
        assert facts[k] == v, k
out = A.out or os.path.join(REPO, "retro", "facts", "META.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_meta_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(SOURCES)} sources, {len(new_prints)} new prints, {len(vintages)} new vintages; checklist {ck} "
      f"({sum(len(v) for v in CHECK.values())} strings)")
for pp in new_prints:
    print(pp["quarter"], pp["published"], pp["sales_pct"], pp["gross_margin_bp"], pp["opex_gap_pp"], pp["mau_pct"], pp["op_margin_bp"],
          pp["eps_q"], pp["diluted_shares_m"], pp.get("fy_actual", {}).get("eps_normalized"))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["diluted_shares_m"])
print(guides)
