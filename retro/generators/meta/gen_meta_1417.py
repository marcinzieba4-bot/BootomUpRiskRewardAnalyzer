#!/usr/bin/env python3
"""Extend retro/facts/META.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged (the TRGP and WM pattern).

Read from Facebook, Inc.'s own filings (edgar.py's converted documents): the sixteen earnings releases of Q4 2013 to Q3 2017 (8-K
exhibit 99.1: statements of income, balance sheets, cash flows, the user metrics, the advertising line), the FY2013-FY2016 10-Ks
(selected data, the statements of income, revenue by source, free cash flow, business, risk factors, Item 5), the fifteen 10-Qs of the
period (each quarter's revenue and diluted EPS asserted equal to its release) and every other 8-K, 8-K/A and 10-K/A of the period by
its items (none guides a number; the 8-K of 2016-11-18 authorizes the first share repurchase program, text only). Every raw figure is
read from its labelled row in its own filing (the row kept in the fact and written to the verbatim checklist); every rate, margin and
gap is computed; every quoted sentence is asserted in its own filing word for word. Nothing accepted after 2017-12-31 is read.

    python3 retro/tools/edgar.py index 1326801 <dir>
    python3 retro/tools/edgar.py fetch 1326801 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 10-Q 10-K 8-K/A 10-K/A
    python3 -I retro/generators/meta/gen_meta_1417.py --filings <dir> [--facts-in <the 2012-2013 sheet>]
    python3 -I retro/tools/verbatim.py <dir>/checklist_meta_1417.json

The input sheet is the 2012-2013 sheet (gen_meta.py's output, or retro/facts/META.json before this extension); the script refuses one
that already holds a fact after 2013-12-31. Later ranges append the same way.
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
START, CUT = "2013-12-31", "2017-12-31"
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
_later = [p["published"] for k in ("prints", "history_vintages", "guides", "dividends") for p in facts[k] if p["published"] > START]
assert not _later, ("the input sheet already holds facts after 2013-12-31", _later[:3])
assert sorted(facts["sources"]) == [f"META{i}" for i in range(1, 9)], sorted(facts["sources"])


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
    assert START < r[1][:10] <= CUT, acc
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


# ═══════════════════════════ the earnings releases (8-K exhibit 99.1), Q4 2013 to Q3 2017 ═══════════════════════════
REL = [("0001326801-14-000003", "Q4 2013", 2013, 4, "2013-12-31"),
       ("0001326801-14-000020", "Q1 2014", 2014, 1, "2014-03-31"),
       ("0001326801-14-000029", "Q2 2014", 2014, 2, "2014-06-30"),
       ("0001326801-14-000044", "Q3 2014", 2014, 3, "2014-09-30"),
       ("0001326801-15-000003", "Q4 2014", 2014, 4, "2014-12-31"),
       ("0001326801-15-000012", "Q1 2015", 2015, 1, "2015-03-31"),
       ("0001326801-15-000026", "Q2 2015", 2015, 2, "2015-06-30"),
       ("0001326801-15-000030", "Q3 2015", 2015, 3, "2015-09-30"),
       ("0001326801-16-000038", "Q4 2015", 2015, 4, "2015-12-31"),
       ("0001326801-16-000060", "Q1 2016", 2016, 1, "2016-03-31"),
       ("0001326801-16-000079", "Q2 2016", 2016, 2, "2016-06-30"),
       ("0001326801-16-000084", "Q3 2016", 2016, 3, "2016-09-30"),
       ("0001326801-17-000004", "Q4 2016", 2016, 4, "2016-12-31"),
       ("0001326801-17-000021", "Q1 2017", 2017, 1, "2017-03-31"),
       ("0001326801-17-000035", "Q2 2017", 2017, 2, "2017-06-30"),
       ("0001326801-17-000046", "Q3 2017", 2017, 3, "2017-09-30")]
# the 10-Q of each quarter: its revenue and diluted EPS must equal the release's (no 10-Q restates a release in the period)
TENQ = {"Q1 2014": "0001326801-14-000023", "Q2 2014": "0001326801-14-000032", "Q3 2014": "0001326801-14-000068",
        "Q1 2015": "0001326801-15-000015", "Q2 2015": "0001326801-15-000028", "Q3 2015": "0001326801-15-000032",
        "Q1 2016": "0001326801-16-000067", "Q2 2016": "0001326801-16-000082", "Q3 2016": "0001326801-16-000087",
        "Q1 2017": "0001326801-17-000024", "Q2 2017": "0001326801-17-000038", "Q3 2017": "0001326801-17-000053"}
STMT = "^CONDENSED CONSOLIDATED STATEMENTS OF INCOME"
BAL = "^CONDENSED CONSOLIDATED BALANCE SHEETS"
CFS = "^CONDENSED CONSOLIDATED STATEMENTS OF CASH FLOWS"
NEXT = {1: "Q2 {y} print (the quarter ends in June)", 2: "Q3 {y} print (the quarter ends in September)",
        3: "Q4 {y} print (the quarter ends in December)", 4: "Q1 {y1} print (the quarter ends in March)"}
BUYBACK_8K = "0001326801-16-000093"
p_bb = path(BUYBACK_8K, "8-K__*.rows.txt")
SRC_BB = source(BUYBACK_8K, "Facebook 8-K (Item 8.01): the share repurchase program",
                "the board's authorization of up to $6.0 billion of Class A common stock repurchases from the first quarter of 2017")
q_bb = quote(p_bb, "On November 18, 2016, the Board of Directors of Facebook, Inc. (the \"Company\") authorized the Company to repurchase "
                   "up to $6.0 billion of its Class A common stock.")
q_bb2 = quote(p_bb, "The repurchase program will go into effect in the first quarter of 2017 and does not have a fixed expiration.")

base_prints = facts["prints"]
prev_sales = base_prints[-1]["raw"]["sales_m"]
assert base_prints[-1]["quarter"] == "Q3 2013"
new_prints = []
for acc, quarter, fy, q, pend in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    docn = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    sid = source(acc, f"Facebook {quarter} earnings release (8-K, exhibit 99.1)",
                 f"the {quarter} statements of income, balance sheet and cash flows, the user metrics, the advertising line", doc=docn)
    day, when, t_acc = pub(acc)
    cols = 4 if q > 1 else 2
    # the column order: the 2013 and early-2014 releases print the year-ago column first, the later ones the current one first
    hdr = line_after(p, STMT, r"^(\d{4})(?:\s*\(1\))? \| (\d{4})")
    cur_first = int(hdr.group(1)) == fy
    assert int(hdr.group(1 if cur_first else 2)) == fy and int(hdr.group(2 if cur_first else 1)) == fy - 1, (quarter, hdr.group(0))

    def g(lab, anchor=STMT, after=None):
        v, line = row(p, lab, anchor, after, n=cols)
        if cur_first:      # normalized to [year-ago quarter, quarter, year-ago period, period]
            v = [v[1], v[0]] + ([v[3], v[2]] if cols == 4 else [])
        return v, line
    rev, cor, rd, sm, ga = g(r"Revenue"), g(r"Cost of revenue"), g(r"Research and development"), g(r"Marketing and sales"), \
        g(r"General and administrative")
    oi = g(r"Income from operations")
    pti = g(r"Income before provision for income taxes")
    ni = g(r"Net income")
    eps = g(r"Diluted")
    shr = g(r"Diluted", STMT, r"^Weighted[- ]average shares")
    # the balance sheet: the column of the quarter's end
    bh = line_after(p, BAL, r"^([A-Z][a-z]+ \d+, \d{4})(?:\(1\))? \| ([A-Z][a-z]+ \d+, \d{4})(?:\(1\))?$")
    assert long_date(pend) in (bh.group(1), bh.group(2)), (quarter, bh.group(0))
    bcur = 0 if bh.group(1) == long_date(pend) else 1

    def gb(lab):
        v, line = row(p, lab, BAL, n=2)
        return v[bcur], line
    cash, msec = gb(r"Cash and cash equivalents"), gb(r"Marketable securities")
    def gb0(lab):      # a line the balance sheet no longer prints (capital leases from 2017, long-term debt from 2014) is zero
        try:
            return gb(lab)
        except AssertionError:
            return (0.0, None)
    cl, clc = gb0(r"Capital lease obligations, less current portion"), gb0(r"Current portion of capital lease obligations")
    ltd = gb0(r"Long-term debt")
    m = find(p, r"Monthly active users \(MAUs\) (?:– MAUs )?were ([\d.]+) (million|billion) as of [A-Z][a-z]+ \d+, \d{4}, an increase "
                r"of (\d+)% year-over-year\.?")
    mau_b = float(m.group(1)) / (1000 if m.group(2) == "million" else 1)
    mau_pct = float(m.group(3))
    dau = find(p, r"Daily active users \(DAUs\) (?:– DAUs )?were [\d.]+ (?:million|billion) on average for [A-Z][a-z]+ \d{4}, an "
                  r"increase of \d+% year-over-year\.?").group(0)
    mob = find(p, r"Mobile MAUs (?:– Mobile MAUs )?were [\d.]+ (?:million|billion) as of [A-Z][a-z]+ \d+, \d{4}, an increase of \d+% "
                  r"year-over-year\.?", required=False)
    call = quote(p, "Facebook will host a conference call to discuss the results at 2 p.m. PT / 5 p.m. ET today.")
    adv_s = find(p, r"Revenue from advertising was \$[\d.,]+ (?:million|billion)[^.]*\.(?: Excluding[^.]*\.)?", required=False)
    if adv_s:
        adv = f"'{adv_s.group(0)}'"
    else:      # from Q2 2015 the advertising line is in the release's highlights table (current quarter first)
        av, al = row(p, r"Advertising(?:\(1\))?")
        adv = f"advertising revenue {money_m(av[0])} vs {money_m(av[1])} a year earlier (the release's highlights table: '{al}')"
    raw = {"sales_m": rev[0][1], "sales_prior_m": rev[0][0], "sales_prev_q_m": prev_sales, "cost_m": cor[0][1], "cost_prior_m": cor[0][0],
           "rd_m": rd[0][1], "rd_prior_m": rd[0][0], "sm_m": sm[0][1], "sm_prior_m": sm[0][0], "ga_m": ga[0][1], "ga_prior_m": ga[0][0],
           "op_income_m": oi[0][1], "op_income_prior_m": oi[0][0]}
    rel = f"{t_acc:%b} {t_acc.day}"
    pp = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": rel,
          "release_time": (f"after the close on {rel}: 8-K {when}; '{call}' public before the open of the next trading day"),
          "period_end": pend, "raw": raw,
          "rows": {"rev": rev[1], "cor": cor[1], "rd": rd[1], "sm": sm[1], "ga": ga[1], "oi": oi[1], "pti": pti[1], "ni": ni[1],
                   "eps": eps[1], "shares": shr[1], "cash": cash[1], "ms": msec[1],
                   **{k: v[1] for k, v in (("cl", cl), ("clc", clc), ("ltd", ltd)) if v[1]}},
          **derived(raw)}
    assert "after the 16:00 ET close" in when, (quarter, when)
    lease = (f"capital lease obligations {money_m(clc[0])} current and {money_m(cl[0])} less current portion"
             if cl[0] or clc[0] else "no capital lease obligations")
    pp.update(mau_b=round(mau_b, 3), mau_pct=mau_pct,
              mau_note=f"'{m.group(0)}' '{dau}'" + (f" '{mob.group(0)}'" if mob else ""),
              mobile_reported=bool(mob),
              eps_q=eps[0][1], eps_q_prior=eps[0][0], diluted_shares_m=shr[0][1],
              shares_note=f"diluted shares {shr[0][1]:,.0f}M (GAAP)", cash_b=(cash[0] + msec[0]) / 1000,
              debt_note=((f"long-term debt {money_m(ltd[0])}, " if ltd[0] else "no borrowings; ") + lease),
              next_print=NEXT[q].format(y=fy, y1=fy + 1), cash_return_text=None, note=None)
    pp["sales_note"] = (f"revenue {money_m(raw['sales_m'])} vs {money_m(raw['sales_prior_m'])} a year earlier, "
                        f"{money_m(prev_sales)} the quarter before; {adv}")
    eps_note = f"GAAP diluted EPS {eps_s(eps[0][1])} vs {eps_s(eps[0][0])}"
    if fy == 2017:     # the year-ago 2016 quarters as the release prints them, restated for ASU 2016-09 (early adopted in Q4 2016)
        fn = find(p, r"We elected to early adopt ASU 2016-09 in the fourth quarter of 2016\. Our condensed consolidated statements? of "
                     r"income for the three(?: and (?:six|nine))? months ended [A-Z][a-z]+ \d+, 2016,? had been adjusted to "
                     r"(?:reflect|include) the impact of ASU 2016-09 adoption\.").group(0)
        eps_note += f" (the year-ago quarter as the release prints it: '{fn}')"
    if quarter == "Q4 2016":
        fn = find(p, r"We elected to early adopt ASU 2016-09 in the fourth quarter of 2016\. The impacts of adoption have been "
                     r"reflected in our condensed consolidated statements of income for the three months and year ended December 31, "
                     r"2016\.").group(0)
        eps_note += f"; '{fn}'"
    pp["eps_note"] = eps_note
    if fy == 2017:      # the first share repurchases (Q1 2017 on), from the release's statement of cash flows
        bb = row(p, r"Repurchases of Class A common stock", CFS, n=cols)
        bbq = bb[0][0] if cur_first else bb[0][1]
        pp["rows"]["repurchases"] = bb[1]
        pp["cash_return_text"] = (f"no dividend; repurchases of Class A common stock {money_m(-bbq)} in the quarter (the release's "
                                  f"statement of cash flows), under the program of the 8-K of {SOURCES[SRC_BB]['published']}: "
                                  f"'{q_bb}' '{q_bb2}'")
    # the 10-Q's revenue and diluted EPS equal the release's
    if quarter in TENQ:
        pq = path(TENQ[quarter], "10-Q__*.rows.txt")
        qr = row(pq, r"Revenue", STMT, n=cols)[0]
        qe = row(pq, r"Diluted", STMT, n=cols)[0]
        assert rev[0][1] in qr[:2] and eps[0][1] in qe[:2], (quarter, "the 10-Q differs from the release", qr, qe)
    if q == 4:      # the Q4 print's full year extends the history until the 10-K (the rollover rule)
        rvy, rvy0, cy, oiy, ptiy, niy = rev[0][3], rev[0][2], cor[0][3], oi[0][3], pti[0][3], ni[0][3]
        epsy, shy = eps[0][3], shr[0][3]
        ng = find(p, r"In particular, many of the adjustments to our GAAP financial measures reflect the exclusion of items[^.]*\.").group(0)
        pp["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": epsy, "eps_gaap": epsy,
            "revenue_usd_b": rvy / 1000, "diluted_shares_m": shy,
            "normalization_note": (f"FY{fy % 100:02d} GAAP {eps_s(epsy)} from the {quarter} release (kept: the release lists no "
                                   f"one-off; its non-GAAP figures remove share-based compensation, the related payroll tax"
                                   + (", the amortization of intangible assets" if fy >= 2014 else "") +
                                   " and their tax effects, which recur: '" + ng + "')"),
            "op_margin": r2(oiy / rvy * 100), "op_margin_note": f"FY{fy % 100:02d} income from operations {money_m(oiy)} / revenue {money_m(rvy)}",
            "pretax_margin": r2(ptiy / rvy * 100),
            "pretax_margin_note": f"FY{fy % 100:02d} income before provision for income taxes {money_m(ptiy)} / revenue {money_m(rvy)}",
            "gross_margin": r2((rvy - cy) / rvy * 100), "sales_growth": r1(pct(rvy0, rvy)),
            "tax_rate": round((ptiy - niy) / ptiy, 4), "tax_note": f"FY{fy % 100:02d} provision {money_m(ptiy - niy)} on pre-tax {money_m(ptiy)}"}
    new_prints.append(pp)
    prev_sales = rev[0][1]

# the release dates: after the close; the print counts from the next trading day
for pp in new_prints:
    assert pp["published"] > pp["period_end"]

# ═══════════════════════════ the FY2013-FY2016 10-Ks (four vintages) ═══════════════════════════
TENK = [("0001326801-14-000007", 2013), ("0001326801-15-000006", 2014), ("0001326801-16-000043", 2015), ("0001326801-17-000007", 2016)]
SELK = r"^Item 6\. \| Selected Financial Data\.$"
STK = r"^CONSOLIDATED STATEMENTS OF INCOME$"
# the 'why' sentences, each asserted in its own 10-K
WHY = {
    2013: ["Our mission is to give people the power to share and make the world more open and connected.",
           "We generate substantially all of our revenue from advertising and from fees associated with our Payments infrastructure "
           "that enables users to purchase virtual and digital goods from our developers with applications on the Facebook website.",
           "If we fail to retain existing users or add new users, or if our users decrease their level of engagement with Facebook, our "
           "revenue, financial results, and business may be significantly harmed.",
           "We face significant competition in every aspect of our business, including from companies that provide tools to facilitate "
           "the sharing of information, companies that enable marketers to display advertising and companies that provide development "
           "platforms for applications developers.",
           "Mobile advertising is new and evolving and growth in the use of Facebook through our mobile products as a substitute for use "
           "on personal computers may negatively affect our revenue and financial results."],
    2014: ["Our mission is to give people the power to share and make the world more open and connected.",
           "We generate substantially all of our revenue from advertising and from fees associated with our Payments infrastructure "
           "that enables users to purchase virtual and digital goods from developers.",
           "If we fail to retain existing users or add new users, or if our users decrease their level of engagement with our products, "
           "our revenue, financial results, and business may be significantly harmed.",
           "We face significant competition in every aspect of our business, including from companies that provide tools to facilitate "
           "the sharing of information, companies that enable marketers to display advertising and companies that provide development "
           "platforms for applications developers.",
           "Mobile advertising is evolving and growth in the use of Facebook through our mobile products as a substitute for use on "
           "personal computers may negatively affect our revenue and financial results."],
    2015: ["Our mission is to give people the power to share and make the world more open and connected.",
           "We generate substantially all of our revenue from selling advertising placements to marketers.",
           "If we fail to retain existing users or add new users, or if our users decrease their level of engagement with our products, "
           "our revenue, financial results, and business may be significantly harmed.",
           "We face significant competition in every aspect of our business, including from companies that provide tools to facilitate "
           "communication and the sharing of information, companies that enable marketers to display advertising and companies that "
           "provide development platforms for applications developers."],
    2016: ["Our mission is to give people the power to share and make the world more open and connected.",
           "We generate substantially all of our revenue from selling advertising placements to marketers.",
           "If we fail to retain existing users or add new users, or if our users decrease their level of engagement with our products, "
           "our revenue, financial results, and business may be significantly harmed.",
           "We face significant competition in every aspect of our business, including from companies that facilitate communication "
           "and the sharing of content and information, companies that enable marketers to display advertising, and companies that "
           "provide development platforms for applications developers."],
}
OUTLOOK = {2013: "While we have recently experienced increased revenue growth compared to prior periods, we expect that our user growth "
                 "and revenue growth rates will decline over time as the size of our active user base increases and as we achieve "
                 "greater market penetration."}
for y in (2014, 2015, 2016):
    OUTLOOK[y] = ("We expect that our user growth and revenue growth rates will decline over time as the size of our active user base "
                  "increases and as we achieve greater market penetration.")
THEME_WORDS = r"\bcloud\b|cyclical|e-commerce|ecommerce|\bstreaming\b|cord[- ]cutting|climate|greenhouse|\boil\b"
prev_v = facts["history_vintages"][-1]
assert prev_v["fy_label"] == "FY12"
fy_actual = {pp["fy"]: (pp, pp["fy_actual"]) for pp in new_prints if "fy_actual" in pp}
vintages = []
for acc, fy in TENK:
    pK = path(acc, "10-K__*.rows.txt")
    sid = source(acc, f"Facebook FY{fy} 10-K", f"selected financial data {fy - 4}-{fy}, the statements of income {fy - 2}-{fy} (diluted "
                 "shares), revenue by source, the free cash flow reconciliation, the business description, risk factors and Item 5")
    hdr = line_after(pK, SELK, r"^(\d{4})(?: \(1\))? \| (\d{4}) \| (\d{4}) \| (\d{4}) \| (\d{4})$")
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
    shK = row(pK, r"Diluted", STK, r"^Weighted average shares used to compute", n=3)
    advK = row(pK, r"Advertising", n=3)
    payK = row(pK, r"Payments and other fees", n=3)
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
    lst = quote(pK, "Our Class A common stock has been listed on the NASDAQ Global Select Market under the symbol \"FB\" since May 18, "
                    "2012.")
    fyq = quote(pK, "Year Ended December 31,")
    assert not re.search(THEME_WORDS, text(pK)[0], re.I), (fy, "the 10-K names a theme word", re.search(THEME_WORDS, text(pK)[0], re.I))
    if fy == 2016:
        bbk = quote(pK, "In November 2016, our board of directors authorized the repurchase of up to $6 billion of our Class A common "
                        "stock commencing in 2017.")
        bb0 = quote(pK, "We have no share repurchase activity for the three months ended December 31, 2016.")
        cash_ret = f"no dividend ('{div}'); '{bbk}' '{bb0}'"
    else:
        cash_ret = f"no dividend ('{div}') and no share repurchase"
    why = " ".join(f"'{s}'" for s in why_q) + f" No filing calls the business cyclical; the 10-K names a season, not a cycle: '{season}'"
    years = sorted({int(y) for y in prev_v["eps_normalized"]} | {y for y in KY if y != 2012 and KV["eps"][y] is not None})
    eps_n, eps_src, rev_n, rev_src, sh_n, sh_src = {}, {}, {}, {}, {}, {}
    for y in sorted({int(y) for y in prev_v["revenue_usd_b"]} | set(KY)):
        if y < 2009:
            continue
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
    assert KV["eps"][2012] == 0.01 if 2012 in KV else True
    rvK, oiK, ptiK = KV["rev"][fy], KV["oi"][fy], KV["pti"][fy]
    srcs = [sid] + [s for s in dict.fromkeys(list(eps_src.values()) + list(rev_src.values()) + list(sh_src.values())) if s != sid]
    V = {
        **{k: prev_v[k] for k in ("kind", "margin_signal_name", "company", "exchange", "listed_symbol", "pe_window_start",
                                  "business_line")},
        "published": SOURCES[sid]["published"], "sources": srcs, "fy_label": f"FY{fy % 100:02d}", "why": why,
        "eps_normalized": eps_n, "eps_sources": eps_src,
        "eps_excluded": dict(prev_v["eps_excluded"]), "eps_first_excluded": dict(prev_v["eps_first_excluded"]),
        "revenue_usd_b": rev_n, "revenue_sources": rev_src, "diluted_shares_m": sh_n, "shares_sources": sh_src,
        "normalization": ("GAAP diluted EPS attributable to Class A and Class B common stockholders (two-class method; the Class A "
                          "column assumes the conversion of Class B), each year from the latest filing that reports it; no filing "
                          "lists a one-off for FY2013-FY" + str(fy) + " (the non-GAAP figures remove share-based compensation, the "
                          "related payroll tax, the amortization of intangible assets and their tax effects, which recur), so each is "
                          "kept at GAAP; FY2012 stays excluded (distorted by the IPO's Pre-2011 RSU expense)"),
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
        "outlook_words": outlook, "listing_quote": lst, "fiscal_year": fyq,
        "groups": [["Advertising", advK[0][0] / 1000, r1(pct(advK[0][1], advK[0][0]))],
                   ["Payments and other fees", payK[0][0] / 1000, r1(pct(payK[0][1], payK[0][0]))]],
        "groups_basis": f"FY{fy % 100:02d} revenue by source (FY{fy % 100:02d} growth)",
        "rows": [kk[k][1] for k in kk] + [shK[1], cash_k[1], fcf_k[1], corK[1], advK[1], payK[1], taxK[1]],
    }
    assert set(V["eps_normalized"]) == {str(y) for y in years}, (fy, sorted(V["eps_normalized"]), years)
    vintages.append(V)
    prev_v = V

# ═══════════════════════════ the other filings of the period: none guides a number ═══════════════════════════
other = {}
OTHER = {"0001326801-14-000010": "the WhatsApp merger agreement (Items 1.01, 3.02, 8.01): no guide",
         "0001326801-14-000012": "the Oculus acquisition (Items 3.02, 8.01): no guide",
         "0001326801-14-000025": "the annual meeting's votes (Item 5.07)",
         "0001326801-14-000037": "the WhatsApp closing (Items 2.01, 3.02, 5.02): no guide",
         "0001326801-14-000047": "the WhatsApp financial statements and pro forma information (8-K/A, Item 9.01): pro forma, unused",
         "0001326801-14-000064": "a prospectus supplement's legal opinion (Items 8.01, 9.01)",
         "0001326801-15-000010": "the FY2014 10-K/A (Part III only)",
         "0001326801-15-000023": "the annual meeting's votes (Item 5.07)",
         "0001326801-15-000035": "a founder's share-sale intentions (Item 8.01): no guide",
         "0001326801-16-000063": "the FY2015 10-K/A (Part III only)",
         "0001326801-16-000071": "the revolving credit facility's replacement (Items 1.02, 8.01)",
         "0001326801-16-000077": "the annual meeting's votes (Item 5.07)",
         "0001326801-16-000094": "a director (Item 5.02)",
         "0001326801-17-000011": "an officer (Item 5.02)",
         "0001326801-17-000033": "the annual meeting's votes (Item 5.07)",
         "0001326801-17-000042": "the Class C reclassification withdrawn (Items 3.03, 8.01): the stock dividend proposed with the Q1 2016 "
                                 "release was never paid, so no split or distribution"}
for acc, what in OTHER.items():
    r = ROWS[acc]
    other[acc] = {"published": pub(acc)[0], "form": r[2], "items": r[5], "what": what}
p8 = path("0001326801-16-000060", "8-K__*.rows.txt")
q_c = find(p8, r"On April 27, 2016, Facebook announced that its board of directors has approved a proposal to amend and restate its "
               r"existing certificate of incorporation to provide for a new class of non-voting capital stock, known as the Class C "
               r"capital stock, and potentially issue two shares of Class C capital stock as a one-time stock dividend[^.]*\.").group(0)
p9 = path("0001326801-17-000042", "8-K__*.rows.txt")
q_c2 = find(p9, r"On September 21, 2017, the Board of Directors \(the “Board”\) of Facebook, Inc\. \(the “Company”\), following the "
                r"unanimous recommendation of the Board’s Special Committee of independent directors, determined not to proceed with "
                r"the filing of the amended and restated certificate of incorporation[^.]*\.").group(0)
other["0001326801-16-000060"] = {"published": pub("0001326801-16-000060")[0], "form": "8-K", "items": ROWS["0001326801-16-000060"][5],
                                 "what": f"with the Q1 2016 release (Item 8.01): '{q_c}' (proposed only; withdrawn: '{q_c2}')"}
# every 8-K, 8-K/A, 10-K/A and 10-Q of the period is either a print, a vintage's 10-K, a 10-Q checked above, the repurchase 8-K or listed
seen = {a for a, *_ in REL} | {a for a, _ in TENK} | set(TENQ.values()) | set(other) | {BUYBACK_8K}
period = [r[3] for r in ROWS.values() if START < r[1][:10] <= CUT and r[2] in ("8-K", "8-K/A", "10-K", "10-K/A", "10-Q")]
assert set(period) <= seen, sorted(set(period) - seen)

# ═══════════════════════════ the fact sheet ═══════════════════════════
facts["prints"] = base_prints + new_prints
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["buyback_programs"] = [{"published": SOURCES[SRC_BB]["published"], "source": SRC_BB, "quote": f"{q_bb} {q_bb2}"}]
facts["adds_nothing"] = {**facts["adds_nothing"], **other}
facts["_doc"] = facts["_doc"] + (" Extended with 2014-2017 by retro/generators/meta/gen_meta_1417.py (every earlier fact asserted "
                                 "unchanged).")
# every earlier fact unchanged
for k, v in BEFORE.items():
    if k in ("prints", "history_vintages"):
        assert facts[k][:len(v)] == v, k
    elif k in ("sources", "adds_nothing"):
        assert all(facts[k][x] == y for x, y in v.items()), k
    elif k != "_doc":
        assert facts[k] == v, k
out = A.out or os.path.join(REPO, "retro", "facts", "META.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_meta_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(SOURCES)} sources, {len(new_prints)} new prints, {len(vintages)} new vintages; checklist {ck} "
      f"({sum(len(v) for v in CHECK.values())} strings)")
for pp in new_prints:
    print(pp["quarter"], pp["published"], pp["sales_pct"], pp["gross_margin_bp"], pp["opex_gap_pp"], pp["mau_pct"], pp["op_margin_bp"],
          pp["eps_q"], pp["diluted_shares_m"], pp.get("fy_actual", {}).get("eps_normalized"))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["diluted_shares_m"])
