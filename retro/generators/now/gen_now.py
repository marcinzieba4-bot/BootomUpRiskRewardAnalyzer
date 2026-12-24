#!/usr/bin/env python3
"""Generate retro/facts/NOW.json (the 2012-06-29 listing to 2017-12-31) from ServiceNow, Inc.'s own filings (edgar.py's converted
documents).

Every raw figure is read from its labelled row of a named table in its own filing (the row text is kept in the fact and written to the
verbatim checklist); every rate, margin, change and rule-T value is computed, never typed, except growth ranges the company states in
constant currency, each asserted in its own sentence. Every quoted sentence is asserted word for word in its own filing. Only filings
accepted on or before 2017-12-31 are read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 1373715 <dir>
    python3 retro/tools/edgar.py fetch 1373715 <dir> --from 2012-03-01 --to 2018-03-01 --forms S-1 S-1/A 8-A12B 424B4 10-K 10-K/A 10-Q 8-K

    python3 -I retro/generators/now/gen_now.py --filings <dir> [--out retro/facts/NOW.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_now.json

Later ranges (2018-2021 on) append to the sheet with a script of their own that asserts every earlier fact unchanged.
"""
import argparse
import datetime as dt
import glob
import json
import math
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
CUT = "2017-12-31"
CIK = 1373715
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("NOW")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
_basis = retro_tool.split_factor(chart, "2012-06-29")      # Yahoo's series back to the price as traded
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h * _basis, l * _basis, c * _basis)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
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
    sid = f"NW{_n[0]}"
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
    """A print's growth rates, margins and gaps from its raw published figures ($ thousands); the same function as build_now.py's."""
    gm, gm0 = (r["sales_k"] - r["cost_k"]) / r["sales_k"] * 100, (r["sales_prior_k"] - r["cost_prior_k"]) / r["sales_prior_k"] * 100
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    ox, ox0 = r["rd_k"] + r["sm_k"] + r["ga_k"], r["rd_prior_k"] + r["sm_prior_k"] + r["ga_prior_k"]
    return dict(sales_b=round(r["sales_k"] / 1e6, 6), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
                seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), sub_pct=r1(pct(r["sub_prior_k"], r["sub_k"])),
                deferred_pct=r1(pct(r["deferred_prior_k"], r["deferred_k"])) if r["deferred_prior_k"] is not None else None,
                gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
                opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])))


def money_m(x):
    x /= 1000                                   # $ thousands in the filings
    return f"${x:,.1f}M" if x >= 0 else f"$({-x:,.1f})M"


def eps_s(x):
    return f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"



def eps_txt(x):
    return eps_s(x)


# ═══════════════════════════ the prospectus of the listing day (424B4) ═══════════════════════════
P424 = "0001193125-12-289628"
S1A3 = "0001193125-12-274253"          # Amendment No. 3 (2012-06-18 evening), the last one with the statements; No. 4 files exhibits only
pS = path(P424, "424B4__*.rows.txt")
p3 = path(S1A3, "S-1_A__*.rows.txt")
SRC_S = source(P424, "ServiceNow, Inc. prospectus (424B4) of the initial public offering",
               "selected consolidated financial data for the fiscal years to June 30, 2007-2011, the six months to December 31, 2011 and "
               "the first quarters of 2011 and 2012, quarterly results, balance sheets, cash flows, Note 2 on the adoption of ASU 2009-13, "
               "the business description, risk factors and dividend policy")
SEL = r"^2007 \| 2008 \| 2009 \| 2010 \| 2011 \| 2010 \| 2011 \| 2011 \| 2012$"
LAB = [("sub", r"Subscription"), ("ps", r"Professional services and other"), ("rev", r"Total revenues"), ("cor", r"Total cost of revenues"),
       ("sm", r"Sales and marketing"), ("rd", r"Research and development"), ("ga", r"General and administrative"),
       ("oi", r"Income \(loss\) from operations"), ("pti", r"Income \(loss\) before provision for income taxes"),
       ("tax", r"Provision for income taxes"), ("ni", r"Net income \(loss\)")]
sel = {k: row(pS, lab, SEL, n=9) for k, lab in LAB}
EPSA = r"^Net income \(loss\) per share attributable to common stockholders\(4\):"
sel["eps"] = row(pS, r"Diluted", SEL, EPSA, n=9)
sel["shares"] = row(pS, r"Diluted", SEL, r"^Weighted-average shares used to compute net income \(loss\) per share", n=9)
BSA = r"^2007 \| 2008 \| 2009 \| 2010 \| 2011 \| 2011 \| 2012$"
defr = row(pS, r"Deferred revenue, current and non-current portion", BSA, n=7)
cashS = row(pS, r"Cash and cash equivalents", BSA, n=7)
for k, lab in LAB:                       # Amendment No. 3, public ten days before the listing, prints the same years
    assert row(p3, lab, SEL, n=9)[0] == sel[k][0], (k, "Amendment No. 3 differs")
assert row(p3, r"Diluted", SEL, EPSA, n=9)[0] == sel["eps"][0]
YRS = [2007, 2008, 2009, 2010, 2011]
V = {k: dict(zip(YRS, v[0][:5])) for k, v in sel.items()}
V["def"] = dict(zip(YRS, defr[0][:5]))
for y in YRS:
    assert V["sub"][y] + V["ps"][y] == V["rev"][y]
    assert abs(V["rev"][y] - V["cor"][y] - V["sm"][y] - V["rd"][y] - V["ga"][y] - V["oi"][y]) <= 1, y
assert V["eps"][2011] == 0.08

QH = r"^Sep 30,2010 \| Dec 31,2010 \| March 30,2011 \| June 30,2011 \| Sep 30,2011 \| Dec 31,2011 \| March31, 2012$"
q7 = {k: row(pS, lab, QH, n=7) for k, lab in LAB}
assert q7["rev"][0][6] == sel["rev"][0][8] and q7["rev"][0][2] == sel["rev"][0][7]
cf_def = row(pS, r"Deferred revenue", r"^Cash flows from operating activities", n=7)       # FY09, FY10, FY11, 6M10, 6M11, Q1'11, Q1'12
cf_op = row(pS, r"Net cash provided by \(used in\) operating activities", r"^Liquidity and Capital Resources", n=7)
def_mar11 = V["def"][2010] + cf_def[0][3] + cf_def[0][5]     # the balance of June 30, 2010 plus the cash flow statements' two changes

s_desc = quote(pS, "ServiceNow is a leading provider of cloud-based services to automate enterprise information technology, or IT, operations.")
s_saas = quote(pS, "We offer our service under a SaaS business model.")
s_comp = quote(pS, "The market for enterprise IT operations management solutions is fragmented, rapidly evolving and highly competitive, with "
                   "relatively low barriers to entry in some segments.")
s_div = quote(pS, "We have never declared or paid any cash dividends on our capital stock.")
s_list = quote(pS, "Our common stock has been approved for listing on the New York Stock Exchange under the symbol “NOW.”")
s_fy = quote(pS, "On February 3, 2012, our board of directors approved a change to our fiscal year-end from June 30 to December 31.")
s_nomkt = quote(pS, "Prior to this offering, there has not been a public market for our common stock.")
s_conv = quote(pS, "The pro forma column reflects the conversion of all outstanding shares of our convertible preferred stock into an aggregate of "
                   "83,703,016 shares of common stock immediately upon the closing of this offering")
s_season = quote(pS, "We have historically experienced seasonality in terms of when we enter into customer agreements for our service.")
s_asu = quote(pS, "We adopted the guidance prospectively on July 1, 2010, which resulted in a decrease to deferred revenue and a corresponding "
                  "increase to total revenues as of and for the year ended June 30, 2011.")
asu = row(pS, r"Total revenues", r"^As of and for the Fiscal Year EndedJune 30, 2011", n=3)
assert asu[0] == [V["rev"][2011], V["rev"][2011] - asu[0][2], asu[0][2]]
s_loss = quote(pS, "Although we had net income for fiscal 2011, we experienced net losses of $5.9 million, $29.7 million, $6.7 million and "
                   "$5.6 million for fiscal 2009, fiscal 2010, the six months ended December 31, 2011 and the three months ended March 31, 2012, "
                   "respectively.")

# ── rule T: every annual change between consecutive full fiscal years that the filings public on the first date report ──
RULE_T_KEYS = {"subscription": (1, False), "deferred": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "op_margin": (10, False)}


def rule_t_value(k, r):
    if k in ("subscription", "deferred"):
        return round(pct(*r[k + "_k"]) + 0.0, 2)
    if k == "gross_margin":
        (c0, c1), (a0, a1) = r["cost_k"], r["revenue_k"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_k"], r["revenue_k"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    (x0, x1), (a0, a1) = r["opex_k"], r["revenue_k"]
    return round(pct(x0, x1) - pct(a0, a1) + 0.0, 2)


def thresholds(k, vals):
    unit, lower = RULE_T_KEYS[k]
    v = sorted(vals)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))


rule_t = {}
MEAS = {"subscription": ("subscription revenue growth, %", {"subscription_k": "sub"}, ("sub",)),
        "deferred": ("deferred revenue growth, current and non-current, fiscal year end on fiscal year end, %", {"deferred_k": "def"}, ()),
        "gross_margin": ("gross margin change, bp (total revenues less total cost of revenues)", {"cost_k": "cor", "revenue_k": "rev"}, ("cor", "rev")),
        "opex_gap": ("growth of sales and marketing, research and development and general and administrative less revenue growth, pp (lower is "
                     "better)", {"revenue_k": "rev"}, ("sm", "rd", "ga", "rev")),
        "op_margin": ("operating margin change, bp (income (loss) from operations over total revenues)", {"op_income_k": "oi", "revenue_k": "rev"},
                      ("oi", "rev"))}
for k, (meas, fields, rws) in MEAS.items():
    raw, vals = {}, {}
    for y in YRS[1:]:
        r = {"source": SRC_S, **{f: [V[c][y - 1], V[c][y]] for f, c in fields.items()}}
        if k == "opex_gap":
            r["opex_k"] = [sum(V[c][z] for c in ("sm", "rd", "ga")) for z in (y - 1, y)]
        raw[str(y)] = r
        vals[str(y)] = rule_t_value(k, r)
    rule_t[k] = {"measure": meas + " (the fiscal years to June 30, 2008-2011, each against the year before, from the prospectus's selected data; "
                 "start-up years in; the six-month transition period to December 31, 2011 is not a year)",
                 "unit": RULE_T_KEYS[k][0], "lower_is_better": RULE_T_KEYS[k][1], "values": vals, "thresholds": thresholds(k, list(vals.values())),
                 "raw": raw, "rows": [sel[c][1] for c in rws] or [defr[1]]}

FIRST_EXCL = {str(y): f"a loss: {eps_s(V['eps'][y])} a diluted share (prospectus)" for y in YRS[:4]}
FIRST_EXCL["2010"] += "; the losses before fiscal 2011 are the first years, so the history starts with fiscal 2011"
NORM = ("GAAP diluted EPS attributable to common stockholders. Fiscal 2011 is the year to June 30, 2011, a full twelve months; the six months to "
        "December 31, 2011 are a transition period and not a year. No filing lists a one-off item in fiscal 2011; the revenue accounting "
        f"standard adopted on July 1, 2010 added {money_m(asu[0][2])} to its revenues (prospectus, Note 2) and stays in, as a change in accounting. "
        "The pro forma EPS ($0.09, preferred stock converted) is unused")
SHARES_NOTE = ("fiscal 2011's 28.1M diluted shares are a weighted average of the pre-offering common stock, before the conversion of 83.7M shares of "
               "preferred stock, and are left out as not comparable; ")


def groups(sub, sub0, ps, ps0):
    return [["Subscription", round(sub / 1e6, 6), r1(pct(sub0, sub))], ["Professional services and other", round(ps / 1e6, 6), r1(pct(ps0, ps))]]


def year_block(tag, rev, rev0, cor, oi, pti, tax, src_words):
    return {"prev_fy_op_margin": r2(oi / rev * 100), "prev_fy_op_margin_note": f"{tag} income (loss) from operations {money_m(oi)} / revenue {money_m(rev)}{src_words}",
            "prev_fy_pretax_margin": r2(pti / rev * 100),
            "prev_fy_pretax_margin_note": f"{tag} income (loss) before income taxes {money_m(pti)} / revenue {money_m(rev)}{src_words}",
            "prev_fy_gross_margin": r2((rev - cor) / rev * 100), "prev_fy_sales_growth": r1(pct(rev0, rev)),
            "tax_rate": round(tax / pti, 4), "tax_note": f"{tag} provision {money_m(tax)} on pre-tax {money_m(pti)}{src_words}"}


COMMON = {"kind": "DURABLE", "normalization": NORM, "margin_signal_name": "Operating margin change", "company": "ServiceNow, Inc.", "exchange": "NYSE",
          "listed_symbol": "NOW", "pe_window_start": "2012-06-29", "dividend_annual": 0.0,
          "business_line": "cloud software subscriptions for enterprise IT and service management; professional services"}
VINT = [{
    **COMMON, "published": SOURCES[SRC_S]["published"], "sources": [SRC_S], "fy_label": "FY11", "doc": "prospectus",
    "why": (f"'{s_desc}' '{s_saas}' '{s_comp}' The prospectus names a season, not a cycle, in when customers sign: '{s_season}'"),
    "eps_normalized": {"2011": V["eps"][2011]}, "eps_sources": {"2011": SRC_S}, "eps_excluded": {}, "eps_first_excluded": FIRST_EXCL,
    "revenue_usd_b": {"2011": round(V["rev"][2011] / 1e6, 6)}, "revenue_sources": {"2011": SRC_S},
    "revenue_note": "fiscal 2011, the year to June 30, 2011",
    "diluted_shares_m": {}, "shares_note": SHARES_NOTE + "no other count yet, so no net share change",
    **year_block("fiscal 2011", V["rev"][2011], V["rev"][2010], V["cor"][2011], V["oi"][2011], V["pti"][2011], V["tax"][2011], ""),
    "cfo_b": round(cf_op[0][2] / 1e6, 6), "cfo_label": "fiscal 2011",
    "dividend_note": f"no dividend: '{s_div}'", "cash_return_text": f"no dividend ('{s_div}') and no share repurchase program",
    "groups": groups(V["sub"][2011], V["sub"][2010], V["ps"][2011], V["ps"][2010]), "groups_basis": "FY11 revenue lines (the year to June 30, 2011)",
    "accounting_change": {"quote": s_asu, "quote_loss": s_loss, "added_revenue_k": asu[0][2], "net_income_k": V["ni"][2011], "row": asu[1]},
    "rows": [sel[k][1] for k in sel] + [defr[1], cf_op[1]],
}]

# ── the prospectus's quarters: Q4 2011 (only as the quarter before) and Q1 2012, the latest reported one at the listing ──


def s_print(i, quarter, fy, q, pend, dfr, dfr0):
    g = lambda k, j=i: q7[k][0][j]
    raw = {"sales_k": g("rev"), "sales_prior_k": g("rev", i - 4), "sales_prev_q_k": g("rev", i - 1), "sub_k": g("sub"), "sub_prior_k": g("sub", i - 4),
           "cost_k": g("cor"), "cost_prior_k": g("cor", i - 4), "rd_k": g("rd"), "rd_prior_k": g("rd", i - 4), "sm_k": g("sm"), "sm_prior_k": g("sm", i - 4),
           "ga_k": g("ga"), "ga_prior_k": g("ga", i - 4), "op_income_k": g("oi"), "op_income_prior_k": g("oi", i - 4), "deferred_k": dfr, "deferred_prior_k": dfr0}
    return {"quarter": quarter, "fy": fy, "q": q, "published": SOURCES[SRC_S]["published"], "source": SRC_S, "release": "prospectus of June 29",
            "release_time": f"in the prospectus, {SOURCES[SRC_S]['filed']}; Amendment No. 3 of 2012-06-18 prints the same figures", "period_end": pend, "raw": raw,
            "rows": {k: q7[k][1] for k in q7}, **derived(raw), "cash_return_text": None, "note": None,
            "sales_note": (f"revenue {money_m(raw['sales_k'])} vs {money_m(raw['sales_prior_k'])} a year earlier, {money_m(raw['sales_prev_q_k'])} the "
                           f"quarter before (subscription {money_m(raw['sub_k'])}; the prospectus's quarterly results)")}


P0 = s_print(5, "Q4 2011", 2011, 4, "2011-12-31", defr[0][5], None)
P0.update(eps_q=None, eps_q_prior=None, eps_note="no quarterly EPS in the prospectus", diluted_shares_m=None, shares_note="no share count for the quarter",
          deferred_note="deferred revenue $104.6M", cash_b=round(cashS[0][5] / 1e6, 6), cash_label="Cash and cash equivalents", debt_note="no debt", next_print="Q1 2012", role="previous quarter only")
P1 = s_print(6, "Q1 2012", 2012, 1, "2012-03-31", defr[0][6], def_mar11)
P1["rows"].update(deferred=defr[1], deferred_change=cf_def[1], eps=sel["eps"][1], shares=sel["shares"][1])
pf = row(pS, r"Diluted", SEL, r"^Pro forma weighted-average shares", n=3)
P1.update(eps_q=sel["eps"][0][8], eps_q_prior=sel["eps"][0][7],
          eps_note=f"GAAP diluted EPS {eps_s(sel['eps'][0][8])} vs {eps_s(sel['eps'][0][7])}", diluted_shares_m=round(sel["shares"][0][8] / 1e6, 3),
          shares_note=f"weighted diluted shares {sel['shares'][0][8]/1e6:.1f}M, before the preferred stock converts ({pf[0][2]/1e6:.1f}M pro forma)",
          deferred_note=(f"deferred revenue {money_m(defr[0][6])} vs {money_m(def_mar11)} a year earlier (June 30, 2010's {money_m(V['def'][2010])} plus the "
                         f"cash flow statements' {money_m(cf_def[0][3])} and {money_m(cf_def[0][5])})"),
          cash_b=round(cashS[0][6] / 1e6, 6), cash_label="Cash and cash equivalents", debt_note="no debt", next_print="Q2 2012 print (the quarter ends in June)")
prints = [P0, P1]

# ═══════════════════════════ the earnings releases (8-K exhibit 99.1) ═══════════════════════════
# (accession, quarter, fiscal year, quarter number, period end)
REL = [("0001193125-12-328807", 2012, 2), ("0001193125-12-433309", 2012, 3), ("0001193125-13-029975", 2012, 4), ("0001193125-13-170354", 2013, 1),
       ("0001373715-13-000054", 2013, 2), ("0001157523-13-004854", 2013, 3), ("0001157523-14-000280", 2013, 4), ("0001157523-14-001511", 2014, 1),
       ("0001157523-14-003123", 2014, 2), ("0001157523-14-004003", 2014, 3), ("0001157523-15-000240", 2014, 4), ("0001157523-15-001170", 2015, 1),
       ("0001157523-15-002595", 2015, 2), ("0001157523-15-003365", 2015, 3), ("0001157523-16-004310", 2015, 4), ("0001157523-16-005153", 2016, 1),
       ("0001157523-16-006252", 2016, 2), ("0001157523-16-007027", 2016, 3), ("0001157523-17-000160", 2016, 4), ("0001157523-17-001198", 2017, 1),
       ("0001157523-17-002102", 2017, 2), ("0001157523-17-002789", 2017, 3)]
PEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
NEXT = {1: "Q2 {y} print (the quarter ends in June)", 2: "Q3 {y} print (the quarter ends in September)",
        3: "Q4 {y} print (the quarter ends in December)", 4: "Q1 {y1} print (the quarter ends in March)"}
STMT = r"(?i)Condensed Consolidated Statements of Operations(?:$| \(in thousands)"
BAL = r"(?i)Condensed Consolidated Balance Sheets(?:$| \(in thousands)"
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
guides = []
restated = []
seen = {("2011", 4): P0, ("2012", 1): P1}
UNIT = {"million": 1e3, "billion": 1e6}


def dollars(s):
    """Every dollar amount of a guide sentence in $ thousands: '$61 and $63 million', '$960 million to $1 billion', '$1,355 and $1,380 million'."""
    out, unit = [], None
    for m in reversed(list(re.finditer(r"\$(\d(?:[\d,.]*\d)?)(?: (million|billion))?", s))):
        unit = m.group(2) or unit
        out.append(float(m.group(1).replace(",", "")) * UNIT[unit])
    return out[::-1]


for acc, fy, q in REL:
    quarter = f"Q{q} {fy}"
    p = path(acc, "EX-99.1__*.rows.txt")
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    sid = source(acc, f"ServiceNow {quarter} earnings release (8-K, exhibit 99.1)",
                 f"the {quarter} statements of operations and balance sheet, the financial outlook and its reconciliation to GAAP", doc=doc)
    day, when = pub(acc)
    cols = 4 if q > 1 else 2
    g = lambda lab, **kw: row(p, lab, STMT, n=cols, **kw)
    r = {"sub": g(r"Subscription"), "ps": g(r"Professional services and other"), "rev": g(r"Total revenues"), "cor": g(r"Total cost of revenues"),
         "sm": g(r"Sales and marketing"), "rd": g(r"Research and development(?: \(2\))?"), "ga": g(r"General and administrative"),
         "oi": g(r"(?:Loss|Income \(loss\)) from operations"), "pti": g(r"(?:Loss|Income \(loss\)) before (?:provision for |\(benefit from\) |\(provision for\) |benefit from |provision for \(benefit from\) )?.*income taxes"),
         "tax": g(r"(?:Provision for|\(?Benefit from\)?|Provision for \(benefit from\)).*income taxes"), "ni": g(r"Net (?:loss|income \(loss\))"),
         "opx": g(r"Total operating expenses")}
    lsn = None
    try:
        lsn = row(p, r"Legal settlements?", STMT, n=cols)
        if text(p)[1].index(lsn[1]) > text(p)[1].index(r["ni"][1]):
            lsn = None
    except (AssertionError, StopIteration):
        lsn = None
    # EPS and the weighted shares behind it: two rows in the first releases, one row "Basic and Diluted" later
    try:
        eps = row(p, r"Net loss per share(?: attributable to common stockholders)?\s*-\s*[Bb]asic and [Dd]iluted", STMT, n=cols)
        shr = row(p, r"Weighted[- ]average shares used to compute net loss per share(?: attributable to common stockholders)?\s*-\s*[Bb]asic and [Dd]iluted", STMT, n=cols)
    except AssertionError:
        eps = row(p, r"Diluted", STMT, r"^Net (?:loss|income \(loss\)) per share", n=cols)
        shr = row(p, r"Diluted", STMT, r"^Weighted[- ]average shares", n=cols)
    assert abs(eps[0][0]) < 5 and shr[0][0] > 1e7, (quarter, eps, shr)
    for j in range(cols):
        ls = lsn[0][j] if lsn else 0
        assert r["sub"][0][j] + r["ps"][0][j] == r["rev"][0][j], quarter
        assert abs(r["sm"][0][j] + r["rd"][0][j] + r["ga"][0][j] + ls - r["opx"][0][j]) <= 1, (quarter, j)
        assert abs(r["rev"][0][j] - r["cor"][0][j] - r["opx"][0][j] - r["oi"][0][j]) <= 2, (quarter, j)
    gb = lambda lab: row(p, lab, BAL, n=2)
    cur, lt = gb(r"Current portion of deferred revenue"), gb(r"(?:Long-term deferred revenue|Deferred revenue, less current portion)")
    cash = gb(r"Cash and cash equivalents")
    inv = []
    for lab in (r"Short-term investments", r"Long-term investments"):
        try:
            inv.append(gb(lab))
        except AssertionError:
            pass
    try:
        conv = gb(r"Convertible senior notes, net")
        cvc = None
        try:
            cvc = gb(r"Current portion of convertible senior notes, net")
        except AssertionError:
            pass
    except AssertionError:
        conv = cvc = None
    prev = prints[-1]
    ago = seen.get((str(fy - 1), q))
    j12 = {"Q2 2012": V["def"][2011]}
    if ago and ago["raw"]["deferred_k"]:
        dprior, dsrc = ago["raw"]["deferred_k"], f"the {ago['quarter']} balance"
    elif quarter == "Q2 2012":
        dprior, dsrc = V["def"][2011], "June 30, 2011, the prospectus"
    else:
        bl = row(p, r"Deferred revenue, end of period", n=3)
        dprior, dsrc = bl[0][2], "the release's billings table"
        r["deferred_prior"] = bl
    raw = {"sales_k": r["rev"][0][0], "sales_prior_k": r["rev"][0][1], "sales_prev_q_k": prev["raw"]["sales_k"], "sub_k": r["sub"][0][0], "sub_prior_k": r["sub"][0][1],
           "cost_k": r["cor"][0][0], "cost_prior_k": r["cor"][0][1], "rd_k": r["rd"][0][0], "rd_prior_k": r["rd"][0][1], "sm_k": r["sm"][0][0],
           "sm_prior_k": r["sm"][0][1], "ga_k": r["ga"][0][0], "ga_prior_k": r["ga"][0][1], "op_income_k": r["oi"][0][0], "op_income_prior_k": r["oi"][0][1],
           "deferred_k": cur[0][0] + lt[0][0], "deferred_prior_k": dprior}
    if ago:                               # the year-ago column against the year-ago quarter's own release
        for a_, b_ in (("sales_prior_k", "sales_k"), ("sub_prior_k", "sub_k"), ("cost_prior_k", "cost_k"), ("rd_prior_k", "rd_k"), ("sm_prior_k", "sm_k"),
                       ("ga_prior_k", "ga_k"), ("op_income_prior_k", "op_income_k")):
            if raw[a_] != ago["raw"][b_]:
                restated.append((quarter, a_, raw[a_], ago["raw"][b_]))
    mday = f"{MON[int(ROWS[acc][0][5:7]) - 1]} {int(ROWS[acc][0][8:10])}"
    pp = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": mday,
          "release_time": f"after the close on {mday}: 8-K {when}; public before the open of the next trading day",
          "period_end": f"{fy}-{PEND[q]}", "raw": raw,
          "rows": {**{k: v[1] for k, v in r.items()}, "eps": eps[1], "shares": shr[1], "def_current": cur[1], "def_long": lt[1], "cash": cash[1],
                   **({"legal": lsn[1]} if lsn else {}), **({"notes": conv[1]} if conv else {})}, **derived(raw)}
    invest = sum(v[0][0] for v in inv)
    note = None
    if lsn and lsn[0][0]:
        note = f"operating expenses include {money_m(lsn[0][0])} of legal settlements, a line of its own (out of the opex gap, in the operating margin)"
    elif lsn and lsn[0][1]:
        note = f"the year-ago quarter's operating loss includes {money_m(lsn[0][1])} of legal settlements"
    pp.update(eps_q=eps[0][0], eps_q_prior=eps[0][1], eps_note=f"GAAP diluted EPS {eps_s(eps[0][0])} vs {eps_s(eps[0][1])}",
              diluted_shares_m=round(shr[0][0] / 1e6, 3), shares_note=f"weighted diluted shares {shr[0][0]/1e6:.1f}M (a loss quarter's count is the basic one)",
              deferred_note=f"deferred revenue {money_m(raw['deferred_k'])} vs {money_m(dprior)} a year earlier ({dsrc})",
              cash_b=round((cash[0][0] + invest) / 1e6, 6), cash_label="Cash and investments",
              debt_note=((f"convertible senior notes {money_m(conv[0][0])}" + (f" and {money_m(cvc[0][0])} current" if cvc and cvc[0][0] else "") + " net") if conv else "no debt"),
              next_print=NEXT[q].format(y=fy, y1=fy + 1), cash_return_text=None, note=note,
              sales_note=(f"revenue {money_m(raw['sales_k'])} vs {money_m(raw['sales_prior_k'])} a year earlier, {money_m(raw['sales_prev_q_k'])} the quarter before; "
                          f"subscription {money_m(raw['sub_k'])} vs {money_m(raw['sub_prior_k'])}"))
    for x in ([cvc[1]] if cvc else []) + [v[1] for v in inv]:
        pp["rows"].setdefault("other", []).append(x)
    # the repurchase of 2017 (the only one), from the first release whose cash flow statement shows it
    if (fy, q) in ((2017, 2), (2017, 3)):
        rep = row(p, r"Repurchases of common stock from stockholders", n=4)
        assert rep[0][2] == -55000
        pp["rows"]["repurchase"] = rep[1]
        pp["cash_return_text"] = f"no dividend; {money_m(55000)} of common stock repurchased in Q2 2017 with the convertible notes; no repurchase program"
    if q == 4:                            # the full year extends the history until the 10-K
        a = {k: v[0][2] for k, v in r.items() if k not in ("deferred_prior",)}
        a0 = {k: v[0][3] for k, v in r.items() if k not in ("deferred_prior",)}
        eY, sY = eps[0][2], shr[0][2]
        assert eY < 0
        lsy = f", after {money_m(lsn[0][2])} of legal settlements" if lsn and lsn[0][2] else ""
        pp["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": eY,
            "excluded_note": f"a GAAP loss of {eps_s(eY)} a share{lsy}, which has no P/E; the company's non-GAAP figures also remove stock-based compensation, which recurs",
            "revenue_usd_b": round(a["rev"] / 1e6, 6), "diluted_shares_m": round(sY / 1e6, 3), "groups": groups(a["sub"], a0["sub"], a["ps"], a0["ps"]),
            "groups_basis": f"FY{fy % 100:02d} revenue lines (the {quarter} release)", "shares_comparable": fy > 2012,
            **year_block(f"FY{fy % 100:02d}", a["rev"], a0["rev"], a["cor"], a["oi"], a["pti"], a["tax"], " (the release)")}
        if fy == 2012:
            pp["fy_actual"]["prior_revenue_usd_b"] = round(a0["rev"] / 1e6, 6)
    # ── the outlook: the next quarter's total revenue range, the fiscal year's, and the GAAP margins of the reconciliation ──
    nq, ny = q % 4 + 1, fy + (1 if q == 4 else 0)
    T = text(p)[0]
    if quarter == "Q4 2011":
        raise AssertionError
    i0 = T.index("Financial Outlook")
    out_txt = T[i0:]
    iq = re.search(rf"(?i)for the {ORD[nq]} quarter (?:of )?(?:fiscal )?{ny}, we (?:now )?expect:?", out_txt)
    assert iq, (quarter, "no next-quarter outlook")
    m = re.search(r"((?:GAAP )?[Tt]otal revenues between \$.*?)(?:\. |\.\)? • |\)\. |\.$| (?=Subscription billings|Billings|Non-GAAP|Subscription gross|Operating margin|Professional))", out_txt[iq.start():])
    assert m, quarter
    qs = m.group(1).rstrip()
    amt = dollars(qs.split("representing")[0])
    assert len(amt) == 2, (quarter, qs, amt)
    yago = seen[(str(ny - 1), nq)]["raw"]["sales_k"] if (str(ny - 1), nq) in seen else q7["rev"][0][{3: 4, 4: 5}[nq]]
    gd = {"published": day, "source": sid, "quarter": f"Q{nq} {ny}", "fy": ny, "q": nq, "rev_k": amt, "year_ago_rev_k": yago, "quote": quote(p, qs)}
    cc = (re.search(r"([\d.]+)% (?:and|to) ([\d.]+)% in constant currency", qs)
          or re.search(r"representing ([\d.]+)% to ([\d.]+)% year-over-year growth adjusted for constant currency", qs))
    if cc:
        gd["cc_growth_pct"] = [float(cc.group(1)), float(cc.group(2))]
    elif "constant currency" in qs:
        raise AssertionError((quarter, qs))
    st = re.search(r"between ([\d.]+)% and ([\d.]+)%", qs) or re.search(r"representing ([\d.]+)% to ([\d.]+)%", qs) or re.search(r"growth of ([\d.]+)%()", qs)
    spot = [pct(yago, x) for x in amt]
    if st and "sequential" not in qs:
        lo_, hi_ = float(st.group(1)), float(st.group(2) or st.group(1))
        assert abs(spot[0] - lo_) < 1.01 and abs(spot[1] - hi_) < 1.01, (quarter, spot, lo_, hi_)     # the release's own rounded growth
    # the fiscal year
    cur_y = ny
    fm = re.search(r"(?i)for (?:the )?full[- ]year " + str(cur_y) + r",? we (?:now )?expect:?(.*?)(?=Updates|highlights|Knowledge14 and|Conference|“We now|$)", out_txt)
    assert fm, (quarter, "no fiscal-year outlook")
    fs = re.search(r"((?:GAAP )?(?:[Tt]otal )?revenues? (?:to fall within the range of|to be in the range of|between|of approximately) \$[\d.,]+(?: (?:million|billion))?(?: (?:and|to) \$[\d.,]+(?: (?:million|billion))?)?)", fm.group(1))
    assert fs, (quarter, fm.group(1)[:300])
    if fy >= 2016 or (fy == 2015 and q == 4):
        fs = re.search(r"((?:GAAP )?[Tt]otal revenues (?:between|of approximately) \$[\d.,]+(?: (?:million|billion))?(?: (?:and|to) \$[\d.,]+(?: (?:million|billion))?)?)", fm.group(1))
    gd["fy_rev_k"] = dollars(fs.group(1))
    gd["fy_quote"] = quote(p, fs.group(1))
    lines = text(p)[1]
    k0 = max(i for i, l in enumerate(lines) if re.search(r"(?i)Reconciliation of Non-GAAP Financial Guidance", l))
    gm_rows = [l for l in lines[k0:] if re.match(r"^GAAP operating margin \|", l)]
    vals = [[num(c.replace("%", "").strip()) for c in re.findall(r"\(?\d+%?\)?", l.split("|", 1)[1])] for l in gm_rows]
    gd["q_gaap_margin_pct"] = sorted(vals[0])
    CHECK.setdefault(p, []).append(gm_rows[0])
    if len(gm_rows) == 2:
        gd["fy_gaap_margin_pct"] = sorted(vals[1])
        assert max(gd["fy_gaap_margin_pct"]) < 0, (quarter, "a fiscal-year margin guide at or above zero needs its step encoded")
        CHECK[p].append(gm_rows[1])
    assert max(gd["q_gaap_margin_pct"]) < 0
    guides.append(gd)
    prints.append(pp)
    seen[(str(fy), q)] = pp

# ═══════════════════════════ the 10-Ks ═══════════════════════════
K = [("0001373715-13-000004", 2012), ("0001373715-14-000044", 2013), ("0001373715-15-000067", 2014), ("0001373715-16-000324", 2015),
     ("0001373715-17-000026", 2016)]
WORDS = {
    2012: ("ServiceNow is a leading provider of cloud-based services to automate enterprise IT operations.", "We offer our service under a SaaS business model.",
           "Our primary competitors include BMC Software, Inc., CA, Inc., Hewlett-Packard Company and International Business Machines Corporation"),
    2013: ("ServiceNow is a leading provider of cloud-based services to automate and manage IT service relationships across the global enterprise.",
           "We offer our services under a SaaS business model.",
           "Our primary competitors include BMC Software, Inc., CA, Inc., Hewlett-Packard Company and International Business Machines Corporation"),
    2014: ("ServiceNow is a leading provider of cloud-based solutions that define, structure, manage and automate services across the global enterprise.",
           "We offer our services on an annual subscription fee basis",
           "Our primary competitors include BMC Software, Inc., CA, Inc., Hewlett-Packard Company and International Business Machines Corporation"),
    2015: ("ServiceNow is a leading provider of enterprise cloud computing solutions that define, structure, manage and automate services across the global "
           "enterprise.", "We offer our services on an annual subscription fee basis",
           "Our primary competitors include BMC Software, Inc., CA, Inc., Hewlett-Packard Company, International Business Machines Corporation and Salesforce.com."),
    2016: ("ServiceNow is a leading provider of enterprise cloud computing solutions that define, structure, manage and automate services for global enterprises.",
           "We offer our services on an annual subscription fee basis",
           "Our primary competitors include BMC Software, Inc., Microsoft Corporation, Oracle Corporation, SAP and Salesforce.com."),
}
KC = {}
price_checks = 0
for acc, fy in K:
    p = path(acc, "10-K__*.rows.txt")
    sid = source(acc, f"ServiceNow FY{fy} 10-K", "the statements of operations and selected data, the business description, competition, seasonality, the "
                 "listing and the dividend policy")
    ITEM = r"(?i)^Consolidated Statements of (?:Operations|Comprehensive Loss)(?: Data)?:"
    i12 = fy == 2012
    want = {2012: 8, 2013: 8, 2014: 6, 2015: 6, 2016: 5}[fy]
    kk = {k: row(p, lab, n=want) for k, lab in
          [("sub", r"Subscription"), ("ps", r"Professional services and other"), ("rev", r"Total revenues"), ("cor", r"Total cost of revenues"),
           ("oi", r"(?:Loss|Income \(loss\)) from operations"), ("pti", r"(?:Loss|Income \(loss\)) before .*income taxes"), ("tax", r"(?:Provision for|Benefit from).*income taxes"),
           ("ni", r"Net (?:loss|income \(loss\))")]}
    if fy == 2016:
        ek, sk = row(p, r"Net loss per share.*[Bb]asic and [Dd]iluted", n=want), row(p, r"Weighted-average shares used to compute net loss per share.*[Bb]asic and [Dd]iluted", n=want)
    else:
        cand = []
        for l in text(p)[1]:
            c_ = [x.strip() for x in l.split("|")]
            if c_[0] == "Diluted" and len(c_) == want + 1 and all(NUMCELL.match(x) for x in c_[1:]):
                cand.append(([num(x) for x in c_[1:]], l))
        ek, sk = next(x for x in cand if max(map(abs, x[0])) < 10), next(x for x in cand if min(x[0]) > 1e7)
        CHECK.setdefault(p, []).extend([ek[1], sk[1]])
    # the columns: the calendar years; the transition period, its comparison and the June fiscal years follow in the first four
    col = {2012: {2012: 0, "cal2011": 1, 2011: 4}, 2013: {2013: 0, 2012: 1, "cal2011": 2, 2011: 5}, 2014: {2014: 0, 2013: 1, 2012: 2, 2011: 4},
           2015: {2015: 0, 2014: 1, 2013: 2, 2012: 3, 2011: 5}, 2016: {2016: 0, 2015: 1, 2014: 2, 2013: 3, 2012: 4}}[fy]
    for y, c in col.items():
        KC.setdefault(y, {}).update({"src": sid, **{k: v[0][c] for k, v in kk.items()}, "eps": ek[0][c], "shares": sk[0][c]})
    if 2011 in col:
        assert KC[2011]["eps"] == 0.08 and KC[2011]["rev"] == V["rev"][2011]
    pr = next(x for x in prints if x["quarter"] == f"Q4 {fy}")["fy_actual"]
    assert (pr["eps_gaap"], pr["revenue_usd_b"]) == (KC[fy]["eps"], round(KC[fy]["rev"] / 1e6, 6)), (fy, pr, KC[fy])
    assert abs(pr["diluted_shares_m"] - KC[fy]["shares"] / 1e6) < 0.002
    d1, d2, d3 = (quote(p, w) for w in WORDS[fy])
    div = quote(p, "We have never paid any cash dividends on our common stock.")
    seas = quote(p, "We have historically experienced seasonality in terms of when we enter into customer agreements for our service" + ("." if fy == 2012 else "s."))
    lq = quote(p, "Our common stock is listed on the New York Stock Exchange under the symbol “NOW.”")
    assert not re.search(r"\bcyclical\b|e-commerce|cord-cutting|\bstreaming\b|\bclimate\b|greenhouse|\boff-?shore\b", text(p)[0], re.I), fy
    op = row(p, r"Net cash provided by (?:\(used in\) )?operating activities")
    # the price table against Yahoo's series as traded
    lines = text(p)[1]
    h0 = max(i for i, l in enumerate(lines) if l.startswith("High | Low"))
    for y_ in (fy, fy - 1):
        for qn, (a_, b_) in {"First": ("01-01", "03-31"), "Second": ("04-01", "06-30"), "Third": ("07-01", "09-30"), "Fourth": ("10-01", "12-31")}.items():
            blk = lines[h0:h0 + 14]
            idx = [i for i, l in enumerate(blk) if l.strip().startswith("Year Ended December 31") or re.match(r"^(Year|Fiscal).*20\d\d", l)]
            hits = [l for l in blk if l.startswith(qn + " Quarter") and l.count("|") == 2]
            h_ = [l for l in hits]
            k_ = 0 if y_ == fy else 1
            if len(h_) <= k_:
                continue
            hi, lo = (float(x.replace("$", "")) for x in re.findall(r"\$?\s*([\d.]+)", h_[k_].split("|", 1)[1])[:2])
            days = [d for d in TDAYS if f"{y_}-{a_}" <= d <= f"{y_}-{b_}"]
            assert abs(max(PX[d][0] for d in days) - hi) < 0.006 and abs(min(PX[d][1] for d in days) - lo) < 0.006, (fy, y_, qn, hi, lo)
            price_checks += 1
    c, c0 = KC[fy], KC["cal2011"] if fy == 2012 else KC[fy - 1]
    yrs = [y for y in range(2012, fy + 1)]
    rev_h = {"2011": round(KC["cal2011"]["rev"] / 1e6, 6), **{str(y): round(KC[y]["rev"] / 1e6, 6) for y in yrs}}
    rev_s = {"2011": KC["cal2011"]["src"], **{str(y): KC[y]["src"] for y in yrs}}
    shs = {str(y): round(KC[y]["shares"] / 1e6, 3) for y in yrs if y >= 2013}
    excl = {str(y): next(x for x in prints if x["quarter"] == f"Q4 {y}")["fy_actual"]["excluded_note"].replace(
                eps_s(next(x for x in prints if x["quarter"] == f"Q4 {y}")["fy_actual"]["eps_gaap"]), eps_s(KC[y]["eps"])) for y in yrs}
    srcs = list(dict.fromkeys([sid] + [KC[y]["src"] for y in ["cal2011", 2011] + yrs]))
    VINT.append({
        **COMMON, "published": SOURCES[sid]["published"], "sources": srcs, "fy_label": f"FY{fy % 100:02d}", "doc": f"FY{fy} 10-K",
        "why": f"'{d1}' '{d2}' '{d3}' The FY{fy} 10-K names a season, not a cycle, in when customers sign: '{seas}'",
        "eps_normalized": {"2011": KC[2011]["eps"]}, "eps_sources": {"2011": KC[2011]["src"]}, "eps_excluded": excl, "eps_first_excluded": FIRST_EXCL,
        "revenue_usd_b": rev_h, "revenue_sources": rev_s,
        "revenue_note": "2011 is the calendar year (unaudited) that the FY2012 and FY2013 10-Ks set beside 2012" if fy > 2012 else
                        "2011 is the calendar year (unaudited) that the FY2012 10-K sets beside 2012",
        "diluted_shares_m": shs, "shares_note": SHARES_NOTE + "2012's 73.9M carry that average for half the year and are left out too" + (
            "" if fy > 2012 else ", so no net share change"),
        **year_block(f"FY{fy % 100:02d}", c["rev"], c0["rev"], c["cor"], c["oi"], c["pti"], c["tax"], ""),
        "cfo_b": round(op[0][0] / 1e6, 6), "cfo_label": f"FY{fy % 100:02d}",
        "dividend_note": f"no dividend: '{div}'", "cash_return_text": f"no dividend ('{div}') and no share repurchase program",
        "groups": groups(c["sub"], c0["sub"], c["ps"], c0["ps"]), "groups_basis": f"FY{fy % 100:02d} revenue lines", "listing_quote": lq,
        "rows": [v[1] for v in kk.values()] + [ek[1], sk[1], op[1]]})

for v in VINT[1:]:
    for y, why in v["eps_excluded"].items():
        assert "GAAP loss" in why

facts = {
    "_doc": ("Point-in-time fact sheet for NOW retrospectives (retro/build_now.py), generated by retro/generators/now/gen_now.py from ServiceNow, Inc.'s "
             "own filings: every raw figure is the row string it appears in (kept in 'rows'), checked against its filing; every rate, margin, gap and "
             "rule-T value is computed from them. Each source's date is EDGAR's acceptance time in ET (at or after 16:00, the next trading day)."),
    "ticker": "NOW", "sources": SOURCES, "history_vintages": VINT, "prints": prints, "guides": guides, "dividends": [], "events": [], "company_names": [],
    "splits": [], "listings": [],
    "listing": {"date": "2012-06-29", "source": SRC_S, "symbol": "NOW", "exchange": "NYSE", "quote": s_list, "quote_before": s_nomkt,
                "conversion_quote": s_conv, "note": "the first trading day; the prospectus was accepted during that session"},
    "rule_t": rule_t,
    "fiscal_calendar": {"rule": "the calendar year from 2012; fiscal years to 2011 ended on June 30", "quote": s_fy, "source": SRC_S},
}
assert all(v["published"] <= CUT for v in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "NOW.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_now.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(SOURCES)} sources, {len(prints)} prints, {len(VINT)} vintages, {len(guides)} guides; checklist {ck} "
      f"({sum(len(v) for v in CHECK.values())} strings); {price_checks} quarterly price ranges match")
for k, d in rule_t.items():
    print(k, d["values"], d["thresholds"])
print("year-ago columns that differ from the year-ago release:", restated or "none")
for g_ in guides:
    print(g_["published"], g_["quarter"], g_["rev_k"], g_["year_ago_rev_k"], g_.get("cc_growth_pct"), g_["fy_rev_k"], g_["q_gaap_margin_pct"], g_.get("fy_gaap_margin_pct"))
