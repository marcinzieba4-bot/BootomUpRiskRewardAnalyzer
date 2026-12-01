#!/usr/bin/env python3
"""Generate retro/facts/META.json (from the 2012-05-18 listing to 2013-12-31) from Facebook, Inc.'s own filings (edgar.py's converted
documents).

Every raw figure is read from its labelled row of a named table in its own filing (the row text is kept in the fact and written to
the verbatim checklist); every rate, margin, change and rule-T value is computed, never typed, except the monthly active user growth
rates, which the company publishes as percentages (each asserted in its own sentence). Every quoted sentence is asserted present in
its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before
2013-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1326801 <dir>
    python3 retro/tools/edgar.py fetch 1326801 <dir> --from 2012-02-01 --to 2014-01-15 --forms 8-K 10-Q 10-K 424B4 8-K/A
    python3 retro/tools/edgar.py fetch 1326801 <dir> --acc 0001193125-12-034517 0001193125-12-175673 0001193125-12-235588

    python3 -I retro/generators/meta/gen_meta.py --filings <dir> [--out retro/facts/META.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_meta.json

(The first fetch lists filings to mid-January 2014; nothing accepted after 2013-12-31 is read. The S-1 of 2012-02-01 and its
Amendment No. 4 of 2012-04-23 are read only to date the first publication of figures the final pre-listing amendment carries.)

Later ranges (2014-2017 on) extend this script, or append to the sheet with a script of their own that asserts every earlier fact
unchanged (the TRGP and WM pattern).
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
CUT = "2013-12-31"
CIK = 1326801
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("META")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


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


def find(p, pattern):
    """The first match of a regex in a filing's text (whitespace collapsed); the match goes to the checklist."""
    m = re.search(pattern, text(p)[0])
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
    `anchor` (and then `after`), whose other cells are numbers (n of them, if given); returns (numbers, the row's text). The row goes
    to the checklist."""
    lines = text(p)[1]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        cells = [c for c in cells if c not in ("$", "")] if len(cells) > 1 else cells
        # a negative figure split over two cells by the converter ("($ | 0.08)") is joined back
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
    assert r[1][:10] <= CUT or acc in LATE_OK, acc
    return day, when


LATE_OK = set()
SOURCES = {}
_n = [0]


def source(acc, title, supports, doc=None):
    _n[0] += 1
    sid = f"META{_n[0]}"
    day, when = pub(acc)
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


# ═══════════════════════════ the final pre-listing registration statement (S-1/A No. 8) ═══════════════════════════
S1A8 = "0001193125-12-235588"
S1 = "0001193125-12-034517"
S1A4 = "0001193125-12-175673"
P424 = "0001193125-12-240111"
LATE_OK.add(P424)
pS = path(S1A8, "S-1_A__*.rows.txt")
pS1 = path(S1, "S-1__*.rows.txt")
pS4 = path(S1A4, "S-1_A__*.rows.txt")
p424 = path(P424, "424B4__*.rows.txt")
SRC_S = source(S1A8, "Facebook, Inc. registration statement on Form S-1, Amendment No. 8 (the last before the listing)",
               "selected consolidated financial data 2007-2011 and the first quarters of 2011 and 2012, the quarterly results of "
               "operations of the nine quarters to March 31, 2012, the EPS note (diluted shares, the Class A column), the balance "
               "sheets, revenue by source, the free cash flow reconciliation, the user metrics and the MD&A's annual MAU growth, the "
               "business description, risk factors and the dividend policy", doc="d287954ds1a.htm")

SEL = "^SELECTED CONSOLIDATED FINANCIAL DATA"
sel = {k: row(pS, lab, SEL, n=7) for k, lab in
       [("rev", r"Revenue"), ("cor", r"Cost of revenue"), ("sm", r"Marketing and sales"), ("rd", r"Research and development"),
        ("ga", r"General and administrative"), ("oi", r"Income \(loss\) from operations"),
        ("pti", r"Income \(loss\) before provision for income taxes"), ("tax", r"Provision for income taxes"),
        ("ni", r"Net income \(loss\)"), ("eps", r"Diluted")]}
cash_sel = row(pS, r"Cash, cash equivalents, and marketable securities", SEL, n=6)
fcf_sel = row(pS, r"Free cash flow", SEL, n=7)
YRS = [2007, 2008, 2009, 2010, 2011]
# the 424B4 (accepted after the close on the listing day) prints the same selected data: it adds nothing
p424_sel = {k: row(p424, lab, SEL, n=7)[0] for k, lab in [("rev", r"Revenue"), ("oi", r"Income \(loss\) from operations"),
                                                          ("ni", r"Net income \(loss\)"), ("eps", r"Diluted")]}
assert all(p424_sel[k] == sel[k][0] for k in p424_sel), "the 424B4's selected data differs from the S-1/A's"
# the first publication of the years (the S-1 of 2012-02-01) and of the first quarter of 2012 (Amendment No. 4 of 2012-04-23)
s1_sel = row(pS1, r"Diluted", SEL)[0]
assert s1_sel[:5] == sel["eps"][0][:5], ("the S-1's diluted EPS 2007-2011 differs", s1_sel)
assert row(pS4, r"Diluted", SEL, n=7)[0] == sel["eps"][0], "Amendment No. 4's selected EPS differs"

EPSN = "Diluted EPS: \\| \\(unaudited\\)"
sh_s = row(pS, r"Number of shares used for diluted EPS computation", EPSN, n=10)        # 2009 A, B, 2010 A, B, 2011 A, B, Q1'11 A, B, Q1'12 A, B
dil_s = row(pS, r"Diluted EPS", EPSN, n=10)
assert dil_s[0][::2] == [0.10, 0.28, 0.46, 0.11, 0.09]

QR = "^Quarterly Results of Operations Data"
q9 = {k: row(pS, lab, QR, "Consolidated Statements of Income Data:", n=9) for k, lab in
      [("adv", r"Advertising revenue"), ("pay", r"Payments and other fees revenue"), ("rev", r"Total revenue"),
       ("cor", r"Cost of revenue"), ("sm", r"Marketing and sales"), ("rd", r"Research and development"),
       ("ga", r"General and administrative"), ("oi", r"Income from operations"), ("ni", r"Net income")]}
for i in range(9):
    assert abs(q9["adv"][0][i] + q9["pay"][0][i] - q9["rev"][0][i]) <= 1      # rounded millions
assert q9["rev"][0][4] == sel["rev"][0][5] and q9["rev"][0][8] == sel["rev"][0][6]

BS = r"^\(In millions, except for number of shares and par value\)"
bs = {k: row(pS, lab, BS, n=4) for k, lab in
      [("cash", r"Cash and cash equivalents"), ("ms", r"Marketable securities"),
       ("cl_cur", r"Current portion of capital lease obligations"), ("cl", r"Capital lease obligations, less current portion"),
       ("ltd", r"Long-term debt")]}
rs_adv = row(pS, r"Advertising", "Revenue by|revenue by", n=5)
rs_pay = row(pS, r"Payments and other fees", "Revenue by|revenue by", n=5)
assert rs_adv[0][:3] == [764, 1868, 3154] and rs_pay[0][:3] == [13, 106, 557], (rs_adv, rs_pay)

q_mau = quote(pS, "As of March 31, 2012, we had 901 million MAUs, an increase of 33% from March 31, 2011.")
mau_2011 = quote(pS, "MAUs grew 39% from December 31, 2010 to December 31, 2011")
mau_2010 = quote(pS, "MAUs grew 69% from December 31, 2009 to December 31, 2010")
dau_q1 = quote(pS, "Worldwide DAUs increased 41% to 526 million on average during March 2012 from 372 million during March 2011.")
mob_q1 = quote(pS, "Worldwide mobile MAUs increased by 69% from 288 million as of March 31, 2011 to 488 million as of March 31, 2012.")
q_mission = quote(pS, "Our mission is to make the world more open and connected.")
q_rev = quote(pS, "We generate substantially all of our revenue from advertising and from fees associated with our Payments "
                  "infrastructure that enables users to purchase virtual and digital goods from our Platform developers.")
q_users = quote(pS, "If we fail to retain existing users or add new users, or if our users decrease their level of engagement with "
                    "Facebook, our revenue, financial results, and business may be significantly harmed.")
q_mobile = quote(pS, "Growth in use of Facebook through our mobile products, where our ability to monetize is unproven, as a substitute "
                     "for use on personal computers may negatively affect our revenue and financial results.")
q_comp = quote(pS, "We face significant competition in almost every aspect of our business, including from companies such as Google, "
                   "Microsoft, and Twitter, which offer a variety of Internet products, services, content, and online advertising "
                   "offerings, as well as from mobile companies and smaller Internet companies that offer products and services that "
                   "may compete with specific Facebook features.")
q_season = quote(pS, "Advertising spending is traditionally seasonally strong in the fourth quarter of each year.")
q_outlook = quote(pS, "We expect our user growth rates to decline as the size of our active user base increases and as we achieve higher "
                      "market penetration rates.")
q_div = quote(pS, "We have never declared or paid cash dividends on our capital stock.")
q_list = quote(pS, "Our Class A common stock has been approved for listing on the NASDAQ Global Select Market under the symbol “FB.”")
q_va = quote(pS, "Our effective tax rate increased primarily due to a benefit recorded in 2009 related to the release of a valuation "
                 "allowance, which did not recur in 2010.")
q_pre2011 = quote(pS, "As of March 31, 2012, we have recognized no share-based compensation expense for Pre-2011 RSUs because a "
                      "qualifying event described above had not occurred.")
va_row = row(pS, r"Change in valuation allowance", n=3)
q_va2 = quote(pS, "The valuation allowance decreased by approximately $76 million for the year ended December 31, 2009.")
q_fy = quote(pS, "Year Ended December 31,")

# ── rule T: the years the filings public on the first date report (FY2007-FY2011, the S-1/A's selected data; the MD&A's MAU growth
# for 2010 and 2011), each change between consecutive years, start-up years in (the GOOG rule) ──
V = {k: dict(zip(YRS, sel[k][0][:5])) for k in ("rev", "cor", "sm", "rd", "ga", "oi", "pti", "tax", "ni", "eps")}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "mau": (1, False), "op_margin": (10, False)}


def rule_t_value(k, r):
    if k == "revenue":
        return round(pct(*r["revenue_m"]) + 0.0, 2)
    if k == "gross_margin":
        (c0, c1), (a0, a1) = r["cost_m"], r["revenue_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_m"], r["revenue_m"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1), (g0, g1), (a0, a1) = r["rd_m"], r["sm_m"], r["ga_m"], r["revenue_m"]
        return round(pct(d0 + s0 + g0, d1 + s1 + g1) - pct(a0, a1) + 0.0, 2)
    return float(r["mau_pct"])


def thresholds(k, vals):
    import math
    unit, lower = RULE_T_KEYS[k]
    v = sorted(vals)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))


rule_t = {}
fin_rows = [sel[k][1] for k in ("rev", "cor", "sm", "rd", "ga", "oi")]
for k, meas in [("revenue", "revenue growth, %"), ("gross_margin", "gross-margin change, bp (revenue less cost of revenue)"),
                ("opex_gap", "growth of marketing and sales, research and development and general and administrative less revenue "
                             "growth, pp (lower is better)"),
                ("op_margin", "operating-margin change, bp (income (loss) from operations over revenue)")]:
    raw, vals = {}, {}
    for y in YRS[1:]:
        r = {"source": SRC_S, "revenue_m": [V["rev"][y - 1], V["rev"][y]], "cost_m": [V["cor"][y - 1], V["cor"][y]],
             "rd_m": [V["rd"][y - 1], V["rd"][y]], "sm_m": [V["sm"][y - 1], V["sm"][y]], "ga_m": [V["ga"][y - 1], V["ga"][y]],
             "op_income_m": [V["oi"][y - 1], V["oi"][y]], "rows": fin_rows}
        keep = {"revenue": ("revenue_m",), "gross_margin": ("cost_m", "revenue_m"), "opex_gap": ("rd_m", "sm_m", "ga_m", "revenue_m"),
                "op_margin": ("op_income_m", "revenue_m")}[k]
        r = {x: r[x] for x in ("source",) + keep + ("rows",)}
        raw[str(y)] = r
        vals[str(y)] = rule_t_value(k, r)
    rule_t[k] = {"measure": meas + " (each change between consecutive years of FY2007-FY2011, the years the S-1/A's selected data "
                 "reports, the vintage public on the first date; start-up years in, the GOOG rule)", "unit": RULE_T_KEYS[k][0],
                 "lower_is_better": RULE_T_KEYS[k][1], "values": vals, "thresholds": thresholds(k, list(vals.values())), "raw": raw}
mau_raw = {"2010": {"source": SRC_S, "mau_pct": 69, "quote": mau_2010}, "2011": {"source": SRC_S, "mau_pct": 39, "quote": mau_2011}}
rule_t["mau"] = {"measure": "monthly active users, year-end to year-end growth, % as the S-1/A's MD&A states it (2010 and 2011, the "
                 "years the filings public on the first date state; the bounds rule's two values)", "unit": 1, "lower_is_better": False,
                 "values": {y: float(r["mau_pct"]) for y, r in mau_raw.items()},
                 "thresholds": thresholds("mau", [69.0, 39.0]), "raw": mau_raw}
for k, d in rule_t.items():
    for y, r in d["raw"].items():
        assert rule_t_value(k, r) == d["values"][y]

# ── the S-1/A vintage (FY2011) ──
eps_first_excl = {"2007": f"a loss: {eps_s(V['eps'][2007])} a diluted share (S-1/A); no figure excluding one-offs; with FY2008, the first "
                          "years' losses take the years before them (the PFE 2003 and GOOG rule), so the history starts with FY2009",
                  "2008": f"a loss: {eps_s(V['eps'][2008])} a diluted share (S-1/A); no figure excluding one-offs; the history starts "
                          "with FY2009"}
sh = sh_s[0]
why_s1 = (f"'{q_mission}' '{q_rev}' '{q_users}' '{q_comp}' '{q_mobile}' No filing calls the business cyclical; the S-1/A names a "
          f"season, not a cycle: '{q_season}'")
gm11 = (V["rev"][2011] - V["cor"][2011]) / V["rev"][2011] * 100
fcf11 = fcf_sel[0][4]
VINT_S1 = {
    "published": SOURCES[SRC_S]["published"], "sources": [SRC_S], "fy_label": "FY11", "kind": "DURABLE", "why": why_s1,
    "eps_normalized": {str(y): V["eps"][y] for y in (2009, 2010, 2011)},
    "eps_sources": {str(y): SRC_S for y in (2009, 2010, 2011)},
    "eps_excluded": {}, "eps_first_excluded": eps_first_excl,
    "revenue_usd_b": {str(y): V["rev"][y] / 1000 for y in (2009, 2010, 2011)},
    "revenue_sources": {str(y): SRC_S for y in (2009, 2010, 2011)},
    "diluted_shares_m": {"2009": sh[0], "2010": sh[2], "2011": sh[4]},
    "shares_sources": {str(y): SRC_S for y in (2009, 2010, 2011)},
    "normalization": ("GAAP diluted EPS attributable to Class A and Class B common stockholders (two-class method; the Class A column "
                      "assumes the conversion of Class B), each year from the latest filing that reports it; the company publishes "
                      "no figure excluding one-offs for these years, and none is distorted: FY2009's valuation allowance release "
                      f"(about $76M; {r1(-va_row[0][0])}% of pre-tax income in the rate reconciliation) is under its $229M net "
                      "income (the AAPL FY2003 test; its mirror is not met); the pro forma EPS (preferred converted, Pre-2011 RSUs "
                      "vested) is unused"),
    "margin_signal_name": "Operating margin change",
    "prev_fy_op_margin": r2(V["oi"][2011] / V["rev"][2011] * 100),
    "prev_fy_op_margin_note": f"FY11 income from operations {money_m(V['oi'][2011])} / revenue {money_m(V['rev'][2011])}",
    "prev_fy_pretax_margin": r2(V["pti"][2011] / V["rev"][2011] * 100),
    "prev_fy_pretax_margin_note": f"FY11 income before provision for income taxes {money_m(V['pti'][2011])} / revenue {money_m(V['rev'][2011])}",
    "prev_fy_gross_margin": r2(gm11), "prev_fy_sales_growth": r1(pct(V["rev"][2010], V["rev"][2011])),
    "tax_rate": round(V["tax"][2011] / V["pti"][2011], 4),
    "tax_note": f"FY11 provision {money_m(V['tax'][2011])} on pre-tax {money_m(V['pti'][2011])}",
    "fcf_b": fcf11 / 1000, "fcf_label": "FY11",
    "fcf_note": (f"free cash flow {money_m(fcf11)}: cash from operations less purchases of property and equipment and property and "
                 "equipment acquired under capital leases (the company's definition)"),
    "cash_b": cash_sel[0][4] / 1000,
    "dividend_annual": 0.0, "dividend_note": f"no dividend: '{q_div}'",
    "cash_return_text": f"no dividend ('{q_div}') and no share repurchase",
    "outlook_words": q_outlook,
    "business_line": "Facebook: users, Platform developers and advertisers; advertising and Payments revenue",
    "groups": [["Advertising", rs_adv[0][2] / 1000, r1(pct(rs_adv[0][1], rs_adv[0][2]))],
               ["Payments and other fees", rs_pay[0][2] / 1000, r1(pct(rs_pay[0][1], rs_pay[0][2]))]],
    "groups_basis": "FY11 revenue by source (FY11 growth)",
    "company": "Facebook, Inc.", "exchange": "NASDAQ", "listed_symbol": "FB", "listing_quote": q_list,
    "pe_window_start": "2012-05-18", "fiscal_year": q_fy,
    "rows": [sel[k][1] for k in ("rev", "cor", "oi", "pti", "tax", "ni", "eps")] + [sh_s[1], cash_sel[1], fcf_sel[1], rs_adv[1],
                                                                                   rs_pay[1], va_row[1]],
}

# ── the S-1/A prints: Q4 2011 (the previous quarter on the first dates) and Q1 2012 (the latest reported quarter at the listing) ──
cash_q1 = cash_sel[0][5]


def s1_print(i, quarter, fy, q, period_end):
    raw = {"sales_m": q9["rev"][0][i], "sales_prior_m": q9["rev"][0][i - 4], "sales_prev_q_m": q9["rev"][0][i - 1],
           "cost_m": q9["cor"][0][i], "cost_prior_m": q9["cor"][0][i - 4], "rd_m": q9["rd"][0][i], "rd_prior_m": q9["rd"][0][i - 4],
           "sm_m": q9["sm"][0][i], "sm_prior_m": q9["sm"][0][i - 4], "ga_m": q9["ga"][0][i], "ga_prior_m": q9["ga"][0][i - 4],
           "op_income_m": q9["oi"][0][i], "op_income_prior_m": q9["oi"][0][i - 4]}
    p = {"quarter": quarter, "fy": fy, "q": q, "published": SOURCES[SRC_S]["published"], "source": SRC_S,
         "release": "S-1/A of May 16", "release_time": f"in the registration statement, {SOURCES[SRC_S]['filed']}",
         "period_end": period_end, "raw": raw, "rows": {k: q9[k][1] for k in q9}, **derived(raw)}
    p["sales_note"] = (f"revenue {money_m(raw['sales_m'])} vs {money_m(raw['sales_prior_m'])} a year earlier, "
                       f"{money_m(raw['sales_prev_q_m'])} the quarter before (advertising {money_m(q9['adv'][0][i])}, payments and "
                       f"other fees {money_m(q9['pay'][0][i])}; the S-1/A's quarterly results)")
    return p


P_Q4_11 = s1_print(7, "Q4 2011", 2011, 4, "2011-12-31")
P_Q4_11.update(mau_b=0.845, mau_pct=39.0, mau_note=f"'{mau_2011}' (the S-1/A's MD&A; the year-end count, 845 million, is not stated in it)",
               eps_q=None, eps_q_prior=None, eps_note="no quarterly EPS in the S-1/A", diluted_shares_m=None,
               shares_note="no quarterly share count in the S-1/A", cash_b=cash_sel[0][4] / 1000,
               debt_note=(f"no borrowings; capital lease obligations {money_m(bs['cl_cur'][0][1])} current and "
                          f"{money_m(bs['cl'][0][1])} less current portion"),
               next_print="Q1 2012 (the quarter ends in March)", cash_return_text=None, note=None, role="previous quarter only")
P_Q4_11["mau_b"] = None
P_Q4_11["mau_note"] = f"'{mau_2011}' (the S-1/A's MD&A)"
P_Q1_12 = s1_print(8, "Q1 2012", 2012, 1, "2012-03-31")
P_Q1_12.update(mau_b=0.901, mau_pct=33.0, mau_note=f"'{q_mau}' '{dau_q1}' '{mob_q1}'",
               eps_q=sel["eps"][0][6], eps_q_prior=sel["eps"][0][5],
               eps_note=(f"GAAP diluted EPS {eps_s(sel['eps'][0][6])} vs {eps_s(sel['eps'][0][5])} (selected data); "
                         f"'{q_pre2011}'"),
               diluted_shares_m=sh[8], shares_note=f"diluted shares {sh[8]:,.0f}M (the EPS note's Class A column)",
               cash_b=cash_q1 / 1000, debt_note=(f"no borrowings; capital lease obligations {money_m(bs['cl_cur'][0][2])} current and "
                                                 f"{money_m(bs['cl'][0][2])} less current portion"),
               next_print="Q2 2012 print (the quarter ends in June)", cash_return_text=None, note=None)
P_Q1_12["rows"]["eps"] = sel["eps"][1]
P_Q1_12["rows"]["shares"] = sh_s[1]
assert re.search(r"901 million MAUs, an increase of 33%", q_mau)

# ═══════════════════════════ the earnings releases (8-K exhibit 99.1) ═══════════════════════════
REL = [("0001193125-12-316895", "Q2 2012", 2012, 2, "2012-06-30", "Jul 26", "d385430dex991.htm"),
       ("0001193125-12-431558", "Q3 2012", 2012, 3, "2012-09-30", "Oct 23", None),
       ("0001193125-13-029993", "Q4 2012", 2012, 4, "2012-12-31", "Jan 30", None),
       ("0001193125-13-192397", "Q1 2013", 2013, 1, "2013-03-31", "May 1", None),
       ("0001326801-13-000016", "Q2 2013", 2013, 2, "2013-06-30", "Jul 24", None),
       ("0001326801-13-000029", "Q3 2013", 2013, 3, "2013-09-30", "Oct 30", None)]
STMT = "^CONDENSED CONSOLIDATED STATEMENTS OF (OPERATIONS|INCOME)"
BAL = "^CONDENSED CONSOLIDATED BALANCE SHEETS"
NEXT = {1: "Q2 {y} print (the quarter ends in June)", 2: "Q3 {y} print (the quarter ends in September)",
        3: "Q4 {y} print (the quarter ends in December)", 4: "Q1 {y1} print (the quarter ends in March)"}
prints = [P_Q4_11, P_Q1_12]
prev_sales = q9["rev"][0][8]
for acc, quarter, fy, q, pend, rel, _doc in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    sid = source(acc, f"Facebook {quarter} earnings release (8-K, exhibit 99.1)",
                 f"the {quarter} statements of operations and balance sheet, the user metrics, the non-GAAP reconciliation", doc=doc)
    day, when = pub(acc)
    cols = 4 if q > 1 else 2
    g = lambda lab, **kw: row(p, lab, STMT, n=cols, **kw)
    rev, cor, rd, sm, ga = g(r"Revenue"), g(r"Cost of revenue"), g(r"Research and development"), g(r"Marketing and sales"), \
        g(r"General and administrative")
    oi = g(r"Income \(loss\) from operations|Income from operations")
    pti = g(r"Income \(loss\) before .*income taxes|Income before provision for income taxes")
    ni = g(r"Net income \(loss\)|Net income")
    eps = g(r"Diluted")
    shr = row(p, r"Diluted", STMT, r"^Weighted[- ]average shares", n=cols)
    gb = lambda lab: row(p, lab, BAL, n=2)
    cash, msec = gb(r"Cash and cash equivalents"), gb(r"Marketable securities")
    cl = gb(r"Capital lease obligations, less current portion")
    clc = gb(r"Current portion of capital lease obligations")
    try:
        ltd = gb(r"Long-term debt")
    except AssertionError:
        ltd = ([0.0, 0.0], None)
    txt = text(p)[0]
    m = find(p, r"Monthly active users \(MAUs\) were ([\d.]+) (million|billion) as of [A-Z][a-z]+ \d+, \d{4}, an increase of (\d+)% "
                r"year-over-year\.?")
    mau_b = float(m.group(1)) / (1000 if m.group(2) == "million" else 1)
    mau_pct = float(m.group(3))
    dau = find(p, r"Daily active users \(DAUs\) were [\d.]+ million on average for [A-Z][a-z]+ \d{4}, an increase of \d+% "
                  r"year-over-year\.?").group(0)
    mob = find(p, r"Mobile MAUs were [\d.]+ (million|billion) as of [A-Z][a-z]+ \d+, \d{4}, an increase of \d+% year-over-year\.?").group(0)
    adv = find(p, r"Revenue from advertising was \$[\d.,]+ (million|billion)[^.]*\.(?: Excluding[^.]*\.)?").group(0)
    call = quote(p, "Facebook will host a conference call to discuss the results at 2 p.m. PT / 5 p.m. ET today.")
    raw = {"sales_m": rev[0][1], "sales_prior_m": rev[0][0], "sales_prev_q_m": prev_sales, "cost_m": cor[0][1], "cost_prior_m": cor[0][0],
           "rd_m": rd[0][1], "rd_prior_m": rd[0][0], "sm_m": sm[0][1], "sm_prior_m": sm[0][0], "ga_m": ga[0][1], "ga_prior_m": ga[0][0],
           "op_income_m": oi[0][1], "op_income_prior_m": oi[0][0]}
    pp = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": rel,
          "release_time": (f"after the close on {rel}: 8-K {when}; '{call}' public before the open of the next trading day"),
          "period_end": pend, "raw": raw,
          "rows": {"rev": rev[1], "cor": cor[1], "rd": rd[1], "sm": sm[1], "ga": ga[1], "oi": oi[1], "pti": pti[1], "ni": ni[1],
                   "eps": eps[1], "shares": shr[1], "cash": cash[1], "ms": msec[1], "cl": cl[1], "clc": clc[1],
                   **({"ltd": ltd[1]} if ltd[1] else {})},
          **derived(raw)}
    pp.update(mau_b=round(mau_b, 3), mau_pct=mau_pct, mau_note=f"'{m.group(0)}' '{dau}' '{mob}'",
              eps_q=eps[0][1], eps_q_prior=eps[0][0], diluted_shares_m=shr[0][1],
              shares_note=f"diluted shares {shr[0][1]:,.0f}M (GAAP)", cash_b=(cash[0][1] + msec[0][1]) / 1000,
              debt_note=((f"long-term debt {money_m(ltd[0][1])}, " if ltd[0][1] else "no borrowings; ")
                         + f"capital lease obligations {money_m(clc[0][1])} current and {money_m(cl[0][1])} less current portion"),
              next_print=NEXT[q].format(y=fy, y1=fy + 1), cash_return_text=None, note=None)
    pp["sales_note"] = (f"revenue {money_m(raw['sales_m'])} vs {money_m(raw['sales_prior_m'])} a year earlier, "
                        f"{money_m(prev_sales)} the quarter before; '{adv}'")
    eps_note = f"GAAP diluted EPS {eps_s(eps[0][1])} vs {eps_s(eps[0][0])}"
    if quarter in ("Q2 2012", "Q3 2012", "Q4 2012"):
        a = row(p, r"Total", r"^Share-based compensation expense related to Pre-2011 RSUs", n=cols)
        b = row(p, r"Total", r"^Payroll tax related to Pre-2011 RSUs", n=cols)
        pp["rows"].update(pre2011=a[1], pre2011_tax=b[1])
        eps_note += (f"; the quarter carries {money_m(a[0][1])} of share-based compensation and {money_m(b[0][1])} of payroll tax "
                     "on the Pre-2011 RSUs (the release's own table), recognized on the IPO")
        pp["pre2011_m"], pp["pre2011_tax_m"] = a[0][1], b[0][1]
    if quarter == "Q2 2012":
        eps_note += "; '" + quote(p, "As previously noted in the company’s initial public offering prospectus, share-based compensation "
                                     "expense related to pre-2011 restricted stock units (RSUs) was not recognized in advance of the initial "
                                     "public offering, and as a result of the initial public offering during the second quarter, the "
                                     "company recognized $1.3 billion of share-based compensation and related payroll tax expenses.") + "'"
    pp["eps_note"] = eps_note
    if q == 4:      # the Q4 print's full year extends the history until the 10-K (the rollover rule)
        rvy, cy, oiy, ptiy, niy = rev[0][3], cor[0][3], oi[0][3], pti[0][3], ni[0][3]
        epsy, shy = eps[0][3], shr[0][3]
        pre, pret = pp["rows"]["pre2011"], pp["rows"]["pre2011_tax"]
        a_y = row(p, r"Total", r"^Share-based compensation expense related to Pre-2011 RSUs", n=4)[0][3]
        b_y = row(p, r"Total", r"^Payroll tax related to Pre-2011 RSUs", n=4)[0][3]
        nong = row(p, r"Non-GAAP", r"^Diluted Earnings per Share", n=4)[0][3]
        assert (rvy, niy, epsy, shy, a_y, b_y) == (5089, 53, 0.01, 2166, 1038, 94), (rvy, niy, epsy, shy, a_y, b_y)
        rs = quote(p, "Furthermore, our share-based compensation expense was materially affected in the second quarter of 2012 due to "
                      "the terms of our RSUs granted prior to 2011, related to which we recognized $986 million in share-based "
                      "compensation expense in the period, despite the fact that these awards were granted and earned over several "
                      "years.")
        pp["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": None, "eps_gaap": epsy,
            "excluded_note": (f"GAAP {eps_s(epsy)} on {money_m(niy)} of net income: the year carries {money_m(a_y)} of share-based "
                              f"compensation and {money_m(b_y)} of payroll tax on the Pre-2011 RSUs, which the release lists in its own "
                              "tables and which were recognized on the IPO ('" + rs + "'), more than the year's net income (the AAPL "
                              f"FY2002 test); the non-GAAP {eps_s(nong)} also removes the recurring share-based compensation of the "
                              "later RSUs, so no figure excluding only the one-off is published, and the year is excluded as the latest "
                              "year (the NKE FY2018 rule; 'ex-FY12')"),
            "revenue_usd_b": rvy / 1000, "diluted_shares_m": shy,
            "normalization_note": f"FY{fy % 100:02d} GAAP {eps_s(epsy)}, excluded (distorted by the IPO's Pre-2011 RSU expense)",
            "op_margin": r2(oiy / rvy * 100), "op_margin_note": f"FY{fy % 100:02d} income from operations {money_m(oiy)} / revenue {money_m(rvy)}",
            "pretax_margin": r2(ptiy / rvy * 100),
            "pretax_margin_note": f"FY{fy % 100:02d} income before provision for income taxes {money_m(ptiy)} / revenue {money_m(rvy)}",
            "gross_margin": r2((rvy - cy) / rvy * 100), "sales_growth": r1(pct(rev[0][2], rvy)),
            "tax_rate": round((ptiy - niy) / ptiy, 4), "tax_note": f"FY{fy % 100:02d} provision {money_m(ptiy - niy)} on pre-tax {money_m(ptiy)}"}
        pp["rows"]["fy_nongaap"] = row(p, r"Non-GAAP", r"^Diluted Earnings per Share", n=4)[1]
    prints.append(pp)
    prev_sales = rev[0][1]

# ═══════════════════════════ the FY2012 10-K (the second vintage) ═══════════════════════════
K12 = "0001326801-13-000003"
pK = path(K12, "10-K__*.rows.txt")
SRC_K = source(K12, "Facebook FY2012 10-K", "selected financial data 2008-2012, the statements of income 2010-2012, the EPS note "
               "(diluted shares 2010-2012, the Class A column), revenue by source 2010-2012, the free cash flow reconciliation, the "
               "business description, risk factors, the MD&A's annual MAU growth and Item 5")
SELK = r"^Item 6\. \| Selected Financial Data\.$"
kk = {k: row(pK, lab, SELK, n=5) for k, lab in
      [("rev", r"Revenue"), ("oi", r"Income \(loss\) from operations"), ("pti", r"Income \(loss\) before provision for income taxes"),
       ("ni", r"Net income \(loss\)"), ("eps", r"Diluted")]}
KY = [2012, 2011, 2010, 2009, 2008]
KV = {k: dict(zip(KY, v[0])) for k, v in kk.items()}
for y in (2009, 2010, 2011):
    for k in ("rev", "oi", "pti", "ni", "eps"):
        assert KV[k][y] == V[k][y], (k, y, "the 10-K restates a year")
cash_k = row(pK, r"Cash, cash equivalents, and marketable securities", SELK, n=5)
fcf_k = row(pK, r"Free cash flow", SELK, n=5)
shk = row(pK, r"Number of shares used for diluted EPS computation", n=6)
assert shk[0][0::2] == [2166, 1508, 1414], shk
corK = row(pK, r"Cost of revenue", r"^Revenue \| 5,089 \| 3,711 \| 1,974$", n=3)
advK = row(pK, r"Advertising", r"^Advertising \| 4,279 \| 3,154 \| 1,868$", n=3)
payK = row(pK, r"Payments and other fees", r"^Advertising \| 4,279 \| 3,154 \| 1,868$", n=3)
taxK = row(pK, r"Provision for income taxes", r"^Revenue \| 5,089 \| 3,711 \| 1,974$", n=3)
k_mission = quote(pK, "Our mission is to make the world more open and connected.")
k_rev = quote(pK, "We generate substantially all of our revenue from advertising and from fees associated with our Payments "
                  "infrastructure that enables users to purchase virtual and digital goods from our Platform developers.")
k_users = quote(pK, "If we fail to retain existing users or add new users, or if our users decrease their level of engagement with "
                    "Facebook, our revenue, financial results, and business may be significantly harmed.")
k_comp = quote(pK, "We face significant competition in every aspect of our business, including from companies that provide tools to "
                   "facilitate the sharing of information, companies that enable marketers to display personalized advertising and "
                   "companies that provide development platforms for applications developers.")
k_mobile = quote(pK, "Growth in the use of Facebook through our mobile products as a substitute for use on personal computers may "
                     "negatively affect our revenue and financial results.")
k_season = quote(pK, "Advertising spending is traditionally seasonally strong in the fourth quarter of each year.")
k_outlook = quote(pK, "We anticipate that our active user growth rate will decline over time as the size of our active user base "
                      "increases, and as we achieve higher market penetration rates.")
k_div = quote(pK, "We have never declared or paid cash dividends on our capital stock.")
k_list = quote(pK, "Our Class A common stock has been listed on the NASDAQ Global Select Market under the symbol \"FB\" since May 18, 2012.")
k_mau = quote(pK, "MAUs grew 25% from December 31, 2011 to December 31, 2012")
k_fy = quote(pK, "Year Ended December 31,")
assert not re.search(r"\bcyclical|\bcloud\b", text(pK)[0], re.I), "the FY2012 10-K names a cycle or the cloud"
assert not re.search(r"\bcyclical|\bcloud\b", text(pS)[0], re.I), "the S-1/A names a cycle or the cloud"
why_k = (f"'{k_mission}' '{k_rev}' '{k_users}' '{k_comp}' '{k_mobile}' No filing calls the business cyclical; the 10-K names a "
         f"season, not a cycle: '{k_season}'")
rvK, oiK, ptiK, niK = KV["rev"][2012], KV["oi"][2012], KV["pti"][2012], KV["ni"][2012]
fy12 = prints[4]["fy_actual"]
assert (rvK, KV["eps"][2012]) == (5089, 0.01)
VINT_K = {
    **{k: VINT_S1[k] for k in ("kind", "normalization", "margin_signal_name", "company", "exchange", "listed_symbol",
                               "pe_window_start", "business_line")},
    "published": SOURCES[SRC_K]["published"], "sources": [SRC_K, SRC_S], "fy_label": "FY12", "why": why_k,
    "eps_normalized": {str(y): KV["eps"][y] for y in (2009, 2010, 2011)},
    "eps_sources": {str(y): SRC_K for y in (2009, 2010, 2011)},
    "eps_excluded": {"2012": fy12["excluded_note"].replace("which the release lists in its own tables", "which the Q4 2012 release "
                                                           "lists in its own tables (the 10-K's figures are the same)")},
    "eps_first_excluded": {"2007": eps_first_excl["2007"],
                           "2008": f"a loss: {eps_s(KV['eps'][2008])} a diluted share (FY2012 10-K); no figure excluding one-offs; "
                                   "the history starts with FY2009"},
    "revenue_usd_b": {str(y): KV["rev"][y] / 1000 for y in (2009, 2010, 2011, 2012)},
    "revenue_sources": {str(y): SRC_K for y in (2009, 2010, 2011, 2012)},
    "diluted_shares_m": {"2009": sh[0], "2010": shk[0][4], "2011": shk[0][2], "2012": shk[0][0]},
    "shares_sources": {"2009": SRC_S, "2010": SRC_K, "2011": SRC_K, "2012": SRC_K},
    "prev_fy_op_margin": r2(oiK / rvK * 100),
    "prev_fy_op_margin_note": f"FY12 income from operations {money_m(oiK)} / revenue {money_m(rvK)} (the Pre-2011 RSU expense in)",
    "prev_fy_pretax_margin": r2(ptiK / rvK * 100),
    "prev_fy_pretax_margin_note": f"FY12 income before provision for income taxes {money_m(ptiK)} / revenue {money_m(rvK)}",
    "prev_fy_gross_margin": r2((rvK - corK[0][0]) / rvK * 100), "prev_fy_sales_growth": r1(pct(KV["rev"][2011], rvK)),
    "tax_rate": round(taxK[0][0] / ptiK, 4), "tax_note": f"FY12 provision {money_m(taxK[0][0])} on pre-tax {money_m(ptiK)}",
    "fcf_b": fcf_k[0][0] / 1000, "fcf_label": "FY12",
    "fcf_note": (f"free cash flow {money_m(fcf_k[0][0])}: cash from operations less purchases of property and equipment and property "
                 "and equipment acquired under capital leases (the company's definition)"),
    "cash_b": cash_k[0][0] / 1000,
    "dividend_annual": 0.0, "dividend_note": f"no dividend: '{k_div}'",
    "cash_return_text": f"no dividend ('{k_div}') and no share repurchase",
    "outlook_words": k_outlook, "listing_quote": k_list,
    "groups": [["Advertising", advK[0][0] / 1000, r1(pct(advK[0][1], advK[0][0]))],
               ["Payments and other fees", payK[0][0] / 1000, r1(pct(payK[0][1], payK[0][0]))]],
    "groups_basis": "FY12 revenue by source (FY12 growth)", "fiscal_year": k_fy, "mau_quote": k_mau,
    "rows": [kk[k][1] for k in kk] + [shk[1], cash_k[1], fcf_k[1], corK[1], advK[1], payK[1], taxK[1]],
}
assert VINT_K["diluted_shares_m"]["2012"] == fy12["diluted_shares_m"]

# ═══════════════════════════ the other 8-Ks of the period: none changes a guided number ═══════════════════════════
other = {}
for acc in ("0001193125-12-282349", "0001193125-12-379221", "0001193125-12-423438", "0001193125-12-439795", "0001193125-12-485803",
            "0001326801-13-000006", "0001326801-13-000008", "0001193125-13-177980", "0001326801-13-000013", "0001326801-13-000022",
            "0001326801-13-000025", "0001193125-13-482943"):
    r = ROWS[acc]
    other[acc] = {"published": pub(acc)[0], "form": r[2], "items": r[5]}

# ═══════════════════════════ the fact sheet ═══════════════════════════
facts = {
    "_doc": ("Point-in-time fact sheet for META retrospectives (retro/build_meta.py), generated by retro/generators/meta/gen_meta.py "
             "from Facebook, Inc.'s own filings: every raw figure is the row string it appears in (kept in 'rows'), checked against its "
             "filing; every rate, margin, gap and rule-T value is computed from them. META is the series key and Yahoo's symbol; in "
             "2012-2013 the stock was Facebook, Inc.'s Class A common stock, NASDAQ: FB, listed on 2012-05-18, and the models print FB. "
             "Each source's date is EDGAR's acceptance time in ET (at or after 16:00, the next trading day)."),
    "ticker": "META",
    "sources": SOURCES,
    "history_vintages": [VINT_S1, VINT_K],
    "prints": prints,
    "guides": [],
    "dividends": [],
    "events": [],
    "company_names": [],
    "splits": [],
    "listings": [],
    "listing": {"date": "2012-05-18", "source": SRC_S, "symbol": "FB", "exchange": "NASDAQ", "quote": q_list,
                "note": ("the first trading day of Yahoo's META series; the S-1/A of 2012-05-16 (before the open) is the last filing "
                         "before it; the 424B4, accepted 2012-05-18 16:32 ET (after the close), counts from 2012-05-21 and prints the "
                         "same selected data (asserted), so it adds nothing")},
    "rule_t": rule_t,
    "fiscal_calendar": {"rule": "the calendar year (fiscal years end on December 31)", "quote": q_fy, "source": SRC_S},
    "price_basis": ("Yahoo's META series from 2012-05-18 is Facebook, Inc.'s Class A common stock that traded as NASDAQ: FB; it records "
                    "no split or distribution, so its close is the close as traded"),
    "adds_nothing": {acc: v for acc, v in other.items()},
}
out = A.out or os.path.join(REPO, "retro", "facts", "META.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_meta.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(SOURCES)} sources, {len(prints)} prints, 2 vintages; checklist {ck} "
      f"({sum(len(v) for v in CHECK.values())} strings)")
for k, d in rule_t.items():
    print(k, d["values"], d["thresholds"])
