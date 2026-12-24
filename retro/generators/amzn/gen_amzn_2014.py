#!/usr/bin/env python3
"""Extend retro/facts/AMZN.json with 2014-2017 (the facts public from 2014-01-01 to 2017-12-31) from Amazon.com, Inc.'s own filings.

The 2008-2013 sheet (gen_amzn.py, gen_amzn_2010.py) is the base: this script drops its own additions from the sheet on disk, requires what is
left to be the 2008-2013 sheet byte for byte (BASE_SHA), and only appends. As in the earlier generators, every raw figure is read from its
labelled row of a named table in its own filing (the row text is kept in the fact and written to the verbatim checklist), every column by the
year or quarter its header gives (the tables turn from newest-first to oldest-first in 2017), every rate, margin, gap and change computed, and
every quoted sentence asserted word for word in its own filing. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1018724 <dir>
    python3 retro/tools/edgar.py fetch 1018724 <dir> --from 2010-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/amzn/gen_amzn_2014.py --filings <dir> [--base <sheet>] [--out retro/facts/AMZN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_amzn_2014.json

--check writes nothing and exits non-zero unless the sheet on disk is byte for byte what the filings give. (gen_amzn_2010.py --check reads a
sheet without these additions: --write-base <copy> writes one.)
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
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
_ap.add_argument("--base")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
_ap.add_argument("--write-base")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1018724
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AMZN")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
FACTS_PATH = os.path.join(REPO, "retro", "facts", "AMZN.json")
BASE_SHA = "3b9382697fe6e0e1d20dcb9f1e584c722361c37410fa58aa7bff548f42060bf4"        # the 2008-2013 sheet
dump = lambda x: json.dumps(x, ensure_ascii=False, indent=1) + "\n"
with open(A.base or FACTS_PATH, encoding="utf-8") as _fh:
    BASE = json.load(_fh)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < START}
for _k in ("history_vintages", "prints", "guides"):
    BASE[_k] = [x for x in BASE[_k] if x["published"] < START]
BASE["price_check_usd"] = {k: v for k, v in BASE["price_check_usd"].items() if int(k[:4]) <= 2012}
for _k in ("_doc_2014", "fy2014_loss_test"):
    BASE.pop(_k, None)
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the facts before 2014 are not the 2008-2013 sheet"
if A.write_base:
    with open(A.write_base, "w", encoding="utf-8") as _fh:
        _fh.write(dump(BASE))
    sys.exit(0)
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
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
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
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mbp = lambda x0, s0, x1, s1: round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)

r1 = lambda x: round(x + 0.0, 1)


# ── sources ────────────────────────────────────────────────────────────────────────────────────────────────────
ACC = {"F2013": "0001018724-14-000006", "F2014": "0001018724-15-000006", "F2015": "0001018724-16-000172", "F2016": "0001018724-17-000011"}
SPAN = {k: int(k[1:]) for k in ACC}
SID = {k: src(f"AMZ{54 + i}", a, f"Amazon.com FY{SPAN[k]} 10-K", f"history vintage FY{SPAN[k]}; the 'why'") for i, (k, a) in enumerate(ACC.items())}
D = {k: path(a, "10-K__*.rows.txt") for k, a in ACC.items()}
REL = {"Q4 2013": "0001018724-14-000004", "Q1 2014": "0001018724-14-000012", "Q2 2014": "0001018724-14-000023", "Q3 2014": "0001018724-14-000053",
       "Q4 2014": "0001018724-15-000004", "Q1 2015": "0001018724-15-000036", "Q2 2015": "0001018724-15-000085", "Q3 2015": "0001018724-15-000124",
       "Q4 2015": "0001018724-16-000170", "Q1 2016": "0001018724-16-000225", "Q2 2016": "0001018724-16-000282", "Q3 2016": "0001018724-16-000322",
       "Q4 2016": "0001018724-17-000003", "Q1 2017": "0001018724-17-000049", "Q2 2017": "0001018724-17-000098", "Q3 2017": "0001018724-17-000131"}
REL = {qq: (acc, src(f"AMZ{58 + i}", acc, f"Amazon.com {qq} earnings release (8-K, exhibit 99.1" + (" and 99.3)" if qq == "Q1 2015" else ")"),
                     f"{qq} print: statements of operations, balance sheet, supplemental business metrics, financial guidance"
                     + ("; segment figures for 2014 with AWS as a segment" if qq == "Q1 2015" else "")))
       for i, (qq, acc) in enumerate(REL.items())}
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
TENQ = {"Q1 2014": "0001018724-14-000014", "Q2 2014": "0001018724-14-000025", "Q3 2014": "0001018724-14-000055", "Q1 2015": "0001018724-15-000038",
        "Q2 2015": "0001018724-15-000087", "Q3 2015": "0001018724-15-000126", "Q1 2016": "0001018724-16-000227", "Q2 2016": "0001018724-16-000286",
        "Q3 2016": "0001018724-16-000324", "Q1 2017": "0001018724-17-000051", "Q2 2017": "0001018724-17-000100", "Q3 2017": "0001018724-17-000135"}

# ── the prints: each release's three-month columns (current, year-ago) and its supplemental metrics table (five or six quarters) ──────
END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
MON = {1: "April", 2: "July", 3: "October", 4: "January"}
STMT = r"^Consolidated Statements of Operations$"
BS = r"^Consolidated Balance Sheets$"
LAB = {"rev": r"Total net sales", "cos": "Cost of sales", "oi": r"(?:Income(?: \(loss\))? from operations|Operating income(?: \(loss\))?)",
       "pti": r"Income(?: \(loss\))? before income taxes", "tax": r"(?:Benefit \(provision\)|Provision) for income taxes",
       "ni": r"Net income(?: \(loss\))?", "ful": "Fulfillment", "mkt": "Marketing", "tec": "Technology and content",
       "gna": "General and administrative", "eps": "Diluted earnings per share"}
usd_m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
eps_t = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
METRIC_HDR = r"^Q[1-4] 20\d\d( \| Q[1-4] 20\d\d){4,5} \| Y/Y %Change$"


def statement(qq):
    p, q, fy = R[qq], int(qq[1]), int(qq[3:])
    end, ls = END[q], text(p)[1]
    i = next(k for k in range(len(ls)) if re.search(STMT, ls[k], re.I))
    b = ls[i:i + 70]
    ih = next(k for k in range(len(b)) if re.match(r"^20\d\d( \| 20\d\d)+$", b[k]))
    ip = next(k for k in range(len(b)) if b[k].startswith("Three Months Ended"))
    per, hd = b[ip:ih], b[ih]           # the period line and the years under it (an "(unaudited)" line may stand between them)
    years = hd.split(" | ")
    assert end in per[0] and sorted(years[:2]) == [str(fy - 1), str(fy)], (qq, per, hd)
    CHECK.setdefault(p, []).extend([per[0], hd])
    n, c = len(years), years.index(str(fy))          # the current year's column of each pair: 0 (newest first) or 1 (oldest first)
    out = {"hdr": [per[0], hd], "n": n}
    pairs = lambda v: [v[j + k] for j in range(0, n, 2) for k in (c, 1 - c)]          # always current, year-ago, (current, prior year to date)
    for key, lab in LAB.items():
        v, ln = row(p, lab, anchor="(?i)" + STMT, n=n)
        out[key] = (pairs(v), ln)
    v, ln = row(p, "Diluted", anchor="(?i)" + STMT, after=r"^Weighted[- ]average shares", n=n)
    out["shares"] = (pairs(v), ln)
    assert not any(ln.startswith("Gross profit |") for ln in b), qq         # net sales less cost of sales, the earlier prints' definition
    k = next(k for k in range(len(ls)) if re.search(BS, ls[k], re.I))
    bh = next(ln for ln in ls[k:k + 40] if re.match(r"^(March 31|June 30|September 30|December 31), 20\d\d \| ", ln))
    cols = bh.split(" | ")
    assert len(cols) == 2 and f"{end}, {fy}" in cols and f"December 31, {fy - 1}" in cols, (qq, bh)
    CHECK[p].append(bh)
    jb = cols.index(f"{end}, {fy}")
    for key, lab in (("cash", "Cash and cash equivalents"), ("sti", "Marketable securities"), ("inv", "Inventories"), ("ltd", "Long-term debt")):
        v, ln = row(p, lab, anchor="(?i)" + BS, n=2)
        out[key] = ([v[jb]], ln)
    hs = {ln for ln in ls if re.match(METRIC_HDR, ln)}
    assert len(hs) == 1, (qq, hs)
    mh = hs.pop()
    qs = mh.split(" | ")[:-1]
    ns = [int(x[1]) + 4 * int(x[3:]) for x in qs]
    assert qs[-1] == qq and ns == list(range(ns[0], ns[0] + len(ns))), (qq, qs)
    CHECK[p].append(mh)
    for key, lab in (("rev5", r"Worldwide \(WW\) net sales"), ("inv5", "Inventory, net -- ending"),
                     ("lc5", "WW net sales -- Y/Y growth, excluding F/X")):
        ln = next((ln for ln in ls if re.match(rf"^{lab} \|", ln)), None)
        if key == "inv5" and ln is None:        # no inventory line in the metrics table (from the Q4 2016 release)
            continue
        cells = [x for x in [x.strip() for x in ln.split("|")][1:] if not re.fullmatch(r"\)%?|%", x)]
        CHECK[p].append(ln)
        out[key] = ([num(x) for x in cells[len(qs) - 5:len(qs)]], ln)       # the last five quarters: year-ago first, the quarter itself last
    return out


FY12_NOTE = (
    "excluded, a loss with no published figure without its one-offs (method r2): GAAP diluted EPS of $(0.09), a $39M net loss (the FY2012 10-K). "
    "It holds Amazon.com's share of LivingSocial's impairment charges ($170M, beside gains of $75M and $37M in the same line); no "
    "filing to date publishes a full-year figure without them, and none is derived. Only the year itself leaves the EPS history and the P/E window")
FY14_LOSS = (
    "excluded, a loss (method r2): GAAP diluted EPS of $(0.52), a $241M net loss (the FY2014 10-K). The one listed one-off is a pre-tax charge on the "
    "Fire phone ('substantially all of which, $170 million, was recorded during the third quarter of 2014'); no filing to date publishes a figure "
    "without it, and the whole of it added back still leaves a loss ($71M). ")
FY14_LATEST = FY14_LOSS + "FY2014 being the latest year, only the year itself leaves the EPS history and the P/E window, and FY2013 stays the last full year"
FY14_NOTE = FY14_LOSS + "Only the year itself leaves the EPS history and the P/E window"
FIRE = ("We recorded charges related to Fire phone inventory valuation and supplier commitment costs, substantially all of which, $170 million, was recorded "
        "during the third quarter of 2014.")
quote(D["F2014"], FIRE)
assert "substantially all of which, $170 million, was recorded during the third quarter of 2014" in FIRE

PRINTS, BYQ = [], {p["quarter"]: p for p in BASE["prints"]}
NO_EX_FX = {"Q3 2014", "Q2 2016", "Q3 2016"}      # headlines that give the currency effect in dollars only
WFM = "Net sales includes $1.3 billion from Whole Foods Market, which Amazon acquired on August 28, 2017."
for qq, (acc, sid) in REL.items():
    q, fy = int(qq[1]), int(qq[3:])
    pubd, when = pub(acc)
    s = statement(qq)
    v = lambda k, i=0: s[k][0][i]
    assert s["rev5"][0][4] == v("rev") and s["rev5"][0][0] == v("rev", 1), qq
    inv0, inv_src = BYQ[f"Q{q} {fy - 1}"]["raw"]["inventories_m"], None       # the year-ago release's own balance sheet
    assert ("inv5" not in s) == ((fy, q) >= (2016, 4)), qq
    if "inv5" in s:
        assert s["inv5"][0][4] == v("inv") and s["inv5"][0][0] == inv0, qq
    else:
        inv_src = BYQ[f"Q{q} {fy - 1}"]["source"]
    ox = lambda i: v("ful", i) + v("mkt", i) + v("tec", i) + v("gna", i)
    raw = {"sales_m": v("rev"), "sales_prior_m": v("rev", 1), "sales_prev_q_m": s["rev5"][0][3], "gross_profit_m": v("rev") - v("cos"),
           "gross_profit_prior_m": v("rev", 1) - v("cos", 1), "op_income_m": v("oi"), "op_income_prior_m": v("oi", 1), "opex_m": ox(0),
           "opex_prior_m": ox(1), "inventories_m": v("inv"), "inventories_prior_m": inv0, "cash_m": v("cash"),
           "securities_m": v("sti"), "debt_m": v("ltd"), "pretax_m": v("pti")}
    if qq in TENQ:      # the 10-Q of the same quarter prints the release's figures, in the release's column order
        pq = path(TENQ[qq], "10-Q__*.rows.txt")
        for key in ("rev", "oi", "eps"):
            got = next([num(c) for c in ln.split("|")[1:3]] for ln in text(pq)[1] if re.match(rf"^{LAB[key]} \| \(?[\d.,]+\)? \| \(?[\d.,]+", ln))
            assert got == [num(c) for c in s[key][1].split("|")[1:3]], (qq, key, got, s[key][1])
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    g = raw["sales_m"] / raw["sales_prior_m"]
    head = next(ln for ln in text(R[qq])[1] if re.match(rf"^Net sales increased {math.floor((g - 1) * 100 + 0.5)}% to \$", ln))
    quote(R[qq], head)
    fx = re.search(r"Excluding the \$[\d.]+ (?:million|billion) (?:un)?favorable impact from year-over-year changes in foreign exchange "
                   r"rates throughout the quarter, net sales (?:grew|increased) (\d+)%", head)
    if qq in NO_EX_FX or qq == "Q3 2017":       # Q3 2017's headline figure leaves out Whole Foods Market as well: the metrics table's stands
        assert fx is None, (qq, head)
    else:
        assert fx and float(fx.group(1)) == s["lc5"][0][4], (qq, head)
    prev_day = max(d for d in TDAYS if d < pubd)
    accepted = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert accepted.date().isoformat() == prev_day and accepted.hour >= 16, qq
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{accepted:%b %d}",
          "release_time": (f"after the close on {accepted:%b %d}: 8-K {when.split(',')[0]}; public before the open "
                           f"of the next trading day {pubd}"),
          "period_end": f"{fy}-{PE[q]}", "raw": raw,
          "rows": {k: s[k][1] for k in ("rev", "cos", "ful", "mkt", "tec", "gna", "oi", "pti", "eps", "shares", "cash", "sti", "inv", "ltd",
                                        "rev5", "inv5", "lc5") if k in s}, "header": s["hdr"],
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1((g - 1) * 100), "sales_lc_pct": s["lc5"][0][4],
          "seq_pct": r1((raw["sales_m"] / raw["sales_prev_q_m"] - 1) * 100),
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100),
          "opex_pct": r1((ox(0) / ox(1) - 1) * 100), "opex_gap_pp": r1((ox(0) / ox(1) - g) * 100),
          "inventory_pct": r1((raw["inventories_m"] / raw["inventories_prior_m"] - 1) * 100),
          "inventory_gap_pp": r1((raw["inventories_m"] / raw["inventories_prior_m"] - g) * 100),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100), "eps_q": v("eps"), "eps_q_prior": v("eps", 1),
          "diluted_shares_m": v("shares"), "cash_b": round((raw["cash_m"] + raw["securities_m"]) / 1000, 4),
          "debt_b": round(raw["debt_m"] / 1000, 4),
          "sales_note": (f"net sales {usd_m(raw['sales_m'])} vs {usd_m(raw['sales_prior_m'])} a year earlier ({s['lc5'][0][4]:+.0f}% excluding "
                         f"changes in foreign exchange rates, the release), {usd_m(raw['sales_prev_q_m'])} the quarter before"),
          "opex_note": (f"fulfillment, marketing, technology and content, and general and administrative expenses {usd_m(ox(0))} vs "
                        f"{usd_m(ox(1))}; inventories {usd_m(raw['inventories_m'])} vs {usd_m(raw['inventories_prior_m'])} a year earlier; "
                        f"operating income {usd_m(raw['op_income_m'])} vs {usd_m(raw['op_income_prior_m'])}"),
          "eps_note": f"GAAP diluted EPS {eps_t(v('eps'))} vs {eps_t(v('eps', 1))}",
          "shares_note": f"diluted shares {v('shares'):,.0f}M", "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} print ({MON[q % 4 + 1]})"}
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        assert s["n"] == 4 and "Twelve Months Ended" in s["hdr"][0] and s["hdr"][1].split(" | ")[2:] == s["hdr"][1].split(" | ")[:2]
        a, a0, fl = (lambda k: s[k][0][2]), (lambda k: s[k][0][3]), f"FY{fy % 100:02d}"
        gpy = a("rev") - a("cos")
        loss = a("pti") < 0         # a loss before tax has no tax rate of its own: the prior year's stands (the FY09 rule)
        assert loss == (fy == 2014), qq
        tx, pt = (abs(a0("tax")), a0("pti")) if loss else (abs(a("tax")), a("pti"))
        pr["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1000, 6),
            "diluted_shares_m": a("shares"),
            "normalization_note": f"{fl} {eps_t(a('eps'))} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"{fl} operating income {usd_m(a('oi'))} / net sales {usd_m(a('rev'))} ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"{fl} income before income taxes {usd_m(a('pti'))} / net sales {usd_m(a('rev'))} ({qq} release)",
            "gross_margin": round(gpy / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "tax_rate": round(tx / pt, 3),
            "tax_note": f"FY{(fy - loss) % 100:02d} income taxes {usd_m(tx)} / pre-tax {usd_m(pt)}" + (f" ({fl} has a pre-tax loss, so no rate of its own)" if loss else ""),
            "rows": s["hdr"] + [s[k][1] for k in ("rev", "cos", "oi", "pti", "tax", "eps", "shares")]}
        assert (a("eps") < 0) == (fy == 2014), (qq, a("eps"))
        if a("eps") < 0:
            pr["fy_actual"].update(eps_normalized=None, eps_gaap=a("eps"), excluded_note=FY14_LATEST)
    if inv_src:
        pr["inventories_prior_source"] = inv_src
    PRINTS.append(pr)
    BYQ[qq] = pr
BYQ["Q3 2017"]["note"] = "'" + quote(R["Q3 2017"], re.search(re.escape(WFM) + r" Excluding Whole Foods Market .*?compared with third quarter 2016\.", text(R["Q3 2017"])[0]).group(0)) + "'"

# ── guides: each release's Financial Guidance for the next quarter (no release of the range gives a full-year range) ──────────────
QW = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
MONEY = r"\$(\(?)([\d.]+)\)?(?: (million|billion))?"


def usd_range(s):
    m = re.search(rf"between {MONEY} and {MONEY}", s)
    k = {"million": 1, "billion": 1000}
    assert (m.group(3) or m.group(2) == "0") and m.group(6), s          # only a zero may stand without its unit
    val = lambda neg, x, u: round((-1 if neg else 1) * float(x) * k.get(u, 0), 3)
    r = [val(*m.groups()[:3]), val(*m.groups()[3:])]
    if s.startswith("Operating loss is expected"):       # a range of losses, both ends given as positive amounts
        assert min(r) > 0
        r = [-x for x in r]
    assert r[0] <= r[1], (s, r)
    return r


FXS = re.compile(r"This guidance (?:also )?anticipates (?:approximately ([\d,]+) basis points of (un)?favorable impact|an? (un)?favorable impact of approximately "
                 r"\$([\d.]+) (million|billion) or ([\d,]+) basis points) from foreign exchange rates\.")
GUIDES, FX_FROM = [], "Q3 2016"         # the first release whose guide states its currency effect
for rel, (acc, sid) in REL.items():
    p, q, y = R[rel], int(rel[1]), int(rel[3:])
    nq, ny = q % 4 + 1, y + (q == 4)
    ls, heading = text(p)[1], f"{QW[nq]} Quarter {ny} Guidance"
    i = next(j for j in range(len(ls)) if ls[j] == heading)
    CHECK.setdefault(p, []).append(heading)
    bl = [ln[4:] for ln in ls[i + 1:i + 7] if ln.startswith("• | ")]
    first = lambda x: quote(p, re.match(r".*?\w\.(?= |$)", x).group(0))
    full = next(x for x in bl if x.startswith("Net sales are expected to be between"))
    a = first(full)
    b = first(next(x for x in bl if re.match(r"Operating (income|income \(loss\)|loss) is expected to be between", x)))
    ya = BYQ[f"Q{nq} {ny - 1}"]
    lv, prior = usd_range(a), ya["raw"]["sales_m"]
    yoy = [round((x / prior - 1) * 100 + 0.0, 1) for x in lv]
    said = [int(x) for x in re.search(r"grow between (\d+)% and (\d+)%", a).groups()]
    assert all(abs(x - z) <= 0.5 + 1e-9 for x, z in zip([(x / prior - 1) * 100 for x in lv], said)), (rel, yoy, said)
    gd = {"fy": ny, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{rel} release", "quarter": f"Q{nq} {ny}",
          "level_stated": True, "level_m": lv, "prior_label": f"Q{nq} {ny - 1}", "prior_sales_m": prior, "prior_source": ya["source"],
          "prior_row": ya["rows"]["rev"], "yoy_pct": yoy, "quote": a, "op_income_m": usd_range(b), "op_income_quote": b}
    m = FXS.search(full)
    assert bool(m) == (list(REL).index(rel) >= list(REL).index(FX_FROM)) and ("exchange" in full) == bool(m), (rel, full)
    if m:       # the guided quarter's own currency effect, in the same filing: growth without it (the WMT 2021-2023 rule)
        bp = float((m.group(1) or m.group(6)).replace(",", "")) * (-1 if m.group(2) or m.group(3) else 1)
        if m.group(4):          # the dollar effect gives the same points on the year-ago quarter
            usd = float(m.group(4)) * {"million": 1, "billion": 1000}[m.group(5)]
            assert abs(usd / prior * 1e4 - abs(bp)) < 6, (rel, usd, bp)
        gd.update(fx_bp=bp, fx_quote=quote(p, m.group(0)), yoy_lc_pct=[round((x / prior - 1) * 100 - bp / 100 + 0.0, 1) for x in lv])
    w = re.search(r"This guidance includes approximately 1,000 basis points of impact to our year-over-year growth rate from Whole Foods Market\.", full)
    assert bool(w) == (rel == "Q3 2017"), rel
    if w:       # a guide given with an item keeps the published range; the item goes in the note (the ACN rule)
        gd["note"] = "the range includes Whole Foods Market ('" + quote(p, w.group(0)) + "')"
    GUIDES.append(gd)
    assert not re.search(r"^Full Year \d{4} (Expectations|Guidance)", "\n".join(ls), re.M), rel

# ── history vintages: each 10-K's selected data and statements; ten fiscal years, a year its five-year table no longer reaches keeping the
#    latest earlier 10-K ──
F14 = D["F2014"]
S14 = r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"
L14 = [row(F14, lab, anchor=S14, n=3) for lab in (LAB["pti"], LAB["tax"], LAB["ni"], LAB["eps"])]
assert [x[0][0] for x in L14] == [-111.0, -167.0, -241.0, -0.52] and -241 + 170 == -71
FY14 = {"net_income_m": -241.0, "eps_gaap": -0.52, "rows": [x[1] for x in L14] + [FIRE],
        "reading": ("a loss on any reading: the one listed one-off, $170M of charges on the Fire phone before tax, added back in full leaves a $71M loss, and no filing "
                    "publishes a figure without it, so the year is excluded (as the latest year, in the way of FY2012) and nothing is derived")}
one = lambda p, s: "'" + quote(p, s) + "'"
V = [BASE["history_vintages"][-1]]
YKEYS = (("eps_normalized", "eps_sources"), ("revenue_usd_b", "revenue_sources"), ("diluted_shares_m", "shares_sources"))


def norm(span, years):
    """The normalization text, with a clause only for the years in the vintage's own history."""
    t = "GAAP diluted EPS" + (" before the cumulative effect of a change in accounting principle" if "2005" in years else "") + f", each year from the latest 10-K that reports it ({span})"
    if "2004" in years:
        t += ("; FY04's $1.39 holds a net income tax benefit of $233M, mostly a change in the valuation of deferred tax assets, where the FY2004 10-K gives an expense of $12M "
              "without it: $245M of benefit against $343M of income without it, so the mirror test is not met and, with no GAAP figure without it published, it stays in")
    if "2005" in years:
        t += "; FY05 is $0.78 before a $0.06 cumulative effect"
    if "2008" in years:
        t += ("; FY08 holds a $53M gain on the sale of the European DVD rental assets and FY09 a $51M legal settlement, each a fraction of the year's pre-tax income, and "
              "both stay in")
    return t


def segments(p, names, anchor, cols, c, c0):
    """Each segment's net sales row under its own name, in the table that starts at `anchor`; the current (c) and prior (c0) columns."""
    ls, segs, tot = text(p)[1], [], 0
    k = [j for j in range(len(ls)) if ls[j] == names[0] and ls[j + 1].startswith("Net sales |")][-1]
    for name in names:
        j = next(j for j in range(k, len(ls)) if ls[j] == name)
        vals = [num(x) for x in ls[j + 1].split("|")[1:]]
        assert ls[j + 1].startswith("Net sales |") and len(vals) == cols, (p, name, ls[j + 1])
        CHECK.setdefault(p, []).append(ls[j + 1])
        segs.append([name, round(vals[c] / 1000, 4), pct1(vals[c0], vals[c])])
        tot += vals[c]
    return segs, tot


def vintage(f, why, business, cash_return, **extra):
    p, last, sid, doc, prev = D[f], SPAN[f], SID[f], f"FY{SPAN[f]} 10-K", V[-1]
    asc = last == 2016          # from the FY2016 10-K the tables run oldest first
    years5 = [last - 4 + i for i in range(5)] if asc else [last - i for i in range(5)]
    c, c0 = (-1, -2) if asc else (0, 1)
    hdr, an = " | ".join(map(str, years5)), r"^Item 6\.( \|)? Selected Consolidated Financial Data$"
    ls = text(p)[1]
    i = next(k for k in range(len(ls)) if re.search(an, ls[k]))
    assert hdr in ls[i:i + 40], (f, hdr)
    CHECK.setdefault(p, []).append(hdr)
    rev, rr = row(p, "Net sales", anchor=an, n=5)
    eps, er = row(p, r"Diluted earnings per share \(1\)", anchor=an, n=5)
    sh, shr = row(p, "Diluted", anchor=an, after=r"^Weighted[- ]average shares", n=5)
    if last <= 2014:
        fcf, fr = row(p, r"Free cash flow \(2\)", anchor=an, n=5)
    else:
        fcf, fr = row(p, "Free cash flow", anchor=r"^Free cash flow is cash flow from operations reduced by", n=3)
    get = lambda k: row(p, LAB[k], anchor=S14, n=3)
    (srev, s1), (sco, s2), (soi, s3), (spt, s4), (stx, s5) = (get(k) for k in ("rev", "cos", "oi", "pti", "tax"))
    h3 = " | ".join(map(str, [last - 2, last - 1, last] if asc else [last, last - 1, last - 2]))
    assert h3 in ls, (f, h3)
    CHECK[p].append(h3)
    assert srev[c] == rev[c] and stx[c] < 0
    new = {str(y): (eps[j], round(rev[j] / 1000, 6), sh[j]) for j, y in enumerate(years5)}
    out, kept = {}, {}
    for j, (k, ks) in enumerate(YKEYS):        # the ten fiscal years to the latest one; those the table no longer reaches keep the earlier vintage's figure
        old = {y: x for y, x in prev[k].items() if y not in new and int(y) > last - 10}
        for y in set(prev[k]) & set(new):
            assert prev[k][y] == new[y][j], (f, k, y, "a restated year: decide its encoding")
        out[k] = dict(sorted({**old, **{y: x[j] for y, x in new.items()}}.items()))
        out[ks] = {y: sid if y in new else prev[ks][y] for y in out[k]}
        kept.update({y: prev[ks][y] for y in old})
    assert len(out["revenue_usd_b"]) == 10, f
    excl = {y: {"2012": FY12_NOTE, "2014": FY14_LATEST if last == 2014 else FY14_NOTE}[y] for y in [y for y, x in out["eps_normalized"].items() if x <= 0]}
    assert set(excl) == ({"2012"} if last == 2013 else {"2012", "2014"}), (f, excl)
    for y in excl:
        out["eps_normalized"].pop(y)
        out["eps_sources"].pop(y)
    SRCALL = {**BASE["sources"], **SOURCES}
    by = {}
    for y, x in sorted(kept.items()):
        by.setdefault(x, []).append(y)
    span = f"{doc} for {last - 4}-{last}" + "".join(
        f", {SRCALL[x]['title'].replace('Amazon.com ', '')} for {ys[0]}" + (f"-{ys[-1]}" if len(ys) > 1 else "") for x, ys in reversed(by.items()))
    segs, tot = segments(p, ["North America", "International"] + (["AWS"] if last >= 2015 else []), None, 3, c, c0)
    assert tot == rev[c], (f, tot)
    fl = f"FY{last % 100:02d}"
    assert "cyclical" not in text(p)[0].lower(), f       # the 10-K does not call the business cyclical: DURABLE (the MU rule)
    loss = spt[c] < 0
    assert loss == (last == 2014)
    ct = c0 if loss else c
    v = {"published": SOURCES[sid]["published"], "sources": [sid, *reversed(by), *(["AMZ7", "AMZ8"] if "2004" in out["eps_normalized"] else [])], "fy_label": fl,
         "company": "Amazon.com, Inc.",
         "exchange": "Nasdaq", "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": out["eps_normalized"], "eps_sources": out["eps_sources"], "eps_excluded": excl,
         "eps_first_excluded": {y: x for y, x in prev["eps_first_excluded"].items() if str(int(y) + 1) in out["eps_normalized"]}, "eps_rows": [er],
         "revenue_usd_b": out["revenue_usd_b"], "revenue_sources": out["revenue_sources"],
         "diluted_shares_m": out["diluted_shares_m"], "shares_sources": out["shares_sources"], "pe_window_start": "2004-01-01",
         "normalization": norm(span, out["eps_normalized"]), "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(soi[c] / srev[c] * 100 + 0.0, 2),
         "prev_fy_op_margin_note": f"{fl} operating income {usd_m(soi[c])} / net sales {usd_m(srev[c])} ({doc})",
         "prev_fy_pretax_margin": round(spt[c] / srev[c] * 100 + 0.0, 2),
         "prev_fy_pretax_margin_note": f"{fl} income before income taxes {usd_m(spt[c])} / net sales {usd_m(srev[c])} ({doc})",
         "prev_fy_gross_margin": round((srev[c] - sco[c]) / srev[c] * 100 + 0.0, 2), "prev_fy_sales_growth": pct1(rev[c0], rev[c]),
         "tax_rate": round(abs(stx[ct]) / spt[ct], 3),
         "tax_note": f"FY{(last - loss) % 100:02d} provision for income taxes {usd_m(abs(stx[ct]))} / pre-tax {usd_m(spt[ct])} ({doc}"
                     + (f"; {fl} has a pre-tax loss, so no rate of its own)" if loss else ")"),
         "fcf_b": round(fcf[c] / 1000, 4), "fcf_label": fl,
         "fcf_note": "operating cash flow less purchases of property and equipment, the company's definition",
         "dividend_annual": 0.0, "dividend_note": "none: " + one(p, "We have never declared or paid cash dividends on our common stock.") + f" ({doc})",
         "business_line": business, "groups": segs, "groups_basis": f"{fl} net sales by segment ({doc}), growth on the year before",
         "cash_return_text": cash_return + f" ({doc}); no dividend", "published_note": doc, "rows": [hdr, rr, er, shr, fr, s1, s2, s3, s4, s5], **extra}
    V.append(v)


OPEN = "Amazon.com opened its virtual doors on the World Wide Web in July 1995. We seek to be Earth’s most customer-centric company."
SETS2 = "In each of our two geographic segments, we serve our primary customer sets, consisting of consumers, sellers, enterprises, and content creators."
SETS3 = "In each of our segments, we serve our primary customer sets, consisting of consumers, sellers, developers, enterprises, and content creators."
SETS = {"F2013": SETS2, "F2014": SETS2, "F2015": SETS3, "F2016": SETS3}
AWS2 = "We serve developers and enterprises of all sizes through AWS, which provides access to technology infrastructure that enables virtually any type of business."
AWS3 = AWS2.replace("through AWS,", "through our AWS segment,")
AWS = {"F2013": AWS2, "F2014": AWS2, "F2015": AWS3, "F2016": AWS3}
RIVALS = ("Our businesses are rapidly evolving and intensely competitive, and we have many competitors in different industries, including retail, e-commerce services, "
          "digital content and electronic devices, and web and infrastructure computing services.")
AUTH = "In January 2010, our Board of Directors authorized the Company to repurchase up to $2.0 billion of our common stock with no fixed expiration."
LEFT = "We have $763 million remaining under the $2.0 billion repurchase program."
CASH = {"F2013": ["We repurchased 5.3 million shares of common stock for $960 million in 2012 and 1.5 million shares of common stock for $277 million in 2011 under the "
                  "$2.0 billion repurchase program authorized by our Board of Directors in January 2010.", LEFT],
        "F2014": ["We repurchased 5.3 million shares of common stock for $960 million in 2012 under the $2.0 billion repurchase program authorized by our Board of "
                  "Directors in January 2010.", LEFT],
        "F2015": [AUTH, LEFT],
        "F2016": ["In February 2016, the Board of Directors authorized a program to repurchase up to $5.0 billion of our common stock, with no fixed expiration.",
                  "There were no repurchases of common stock in 2014, 2015, or 2016."]}
PRIME = "we offer Amazon Prime, an annual membership program that includes unlimited free shipping on {}millions of items, access to unlimited instant streaming of thousands of movies and TV episodes"
FUEL = "increases in the prices of fuel and gasoline, as well as increases in the prices of other energy products and commodities like paper and packing supplies"
LINE = "online retail: media, electronics and other general merchandise, own sales and other sellers'; web services for developers and enterprises"
for f in ACC:
    doc = f"FY{SPAN[f]} 10-K"
    why = " ".join(one(D[f], s) for s in (OPEN, SETS[f], RIVALS, "The Internet facilitates competitive entry and comparison shopping, and increased competition may reduce our "
                                         "sales and profits.")) + f" ({doc})"
    for w in ("coal", "crude", "natural gas", "climate change"):         # the ENERGY_TRANSITION reading: no reserves, no refining
        assert not re.search(rf"\b{w}\b", text(D[f])[0], re.I), (f, w)
    # the live themes in the 10-K's own words: the company sells the service, or runs the shop, that each theme says displaces others
    vintage(f, why, LINE, " ".join(one(D[f], s) for s in CASH[f]),
            cloud_quote=quote(D[f], AWS[f]), cloud_doc=doc,
            ecommerce_quote=quote(D[f], "We serve consumers through our retail websites and focus on selection, price, and convenience."),
            streaming_quote=quote(D[f], PRIME.format("tens of " if f == "F2016" else "")), energy_quote=quote(D[f], FUEL))
    if f == "F2014":        # AWS becomes a segment: the 8-K of the Q1 2015 release moves the segment lines, no consolidated figure
        acc, sid = REL["Q1 2015"]
        p8, p3 = path(acc, "8-K__*.rows.txt"), path(acc, "EX-99.3*.rows.txt")
        eff = one(p8, "Effective Q1 2015, Amazon.com, Inc. has three segments: North America, International, and AWS.")
        h2 = "December 31, 2014 | December 31, 2014 | September 30, 2014 | June 30, 2014 | March 31, 2014 | December 31, 2013"
        assert h2 in text(p3)[1]
        CHECK.setdefault(p3, []).append(h2)
        segs, tot = segments(p3, ["North America", "International", "AWS"], None, 6, 0, 5)
        assert tot == 88988.0
        V.append({**copy.deepcopy(V[-1]), "published": SOURCES[sid]["published"], "sources": [V[-1]["sources"][0], sid, *V[-1]["sources"][1:]],
                  "groups": segs, "groups_basis": f"FY14 net sales by segment with AWS as a segment (8-K of 2015-04-23, exhibit 99.3: {eff}), growth on the year before",
                  "published_note": "FY2014 10-K, segment lines from the 8-K of 2015-04-23"})
assert [v["published"] for v in V[1:]] == ["2014-01-31", "2015-01-30", "2015-04-24", "2016-01-29", "2017-02-10"]

# ── price check: the 10-Ks' quarterly high and low sale prices against the price data's daily highs and lows ──
PRICE = {}
qd = chart["indicators"]["quote"][0]
hl = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l)
      for t, h, l in zip(chart["timestamp"], qd["high"], qd["low"]) if h is not None}
PRICE_MISS = {}
for f in ("F2014", "F2016"):
    ls = text(D[f])[1]
    i, yr = ls.index("High | Low"), None
    assert "high and low per share sale prices" in text(D[f])[0]
    for ln in ls[i + 1:i + 11]:
        m = re.match(r"Year ended December 31, (\d{4})", ln)
        if m:
            yr = int(m.group(1))
            continue
        w, hi, lo = [c.strip() for c in ln.split("|")]
        q = ["First Quarter", "Second Quarter", "Third Quarter", "Fourth Quarter"].index(w)
        CHECK[D[f]].append(ln)
        days = [d for d in hl if d[:4] == str(yr) and (int(d[5:7]) - 1) // 3 == q]
        fx = retro_tool.split_factor(chart, max(days))
        got = [max(hl[d][0] for d in days) * fx, min(hl[d][1] for d in days) * fx]
        if max(abs(got[0] - float(hi)), abs(got[1] - float(lo))) >= 0.0051:
            PRICE_MISS[f"{yr} Q{q + 1}"] = (hi, lo, [round(x, 3) for x in got])
        PRICE[f"{yr} Q{q + 1}"] = {"high": float(hi), "low": float(lo), "source": SID[f], "basis": "sale prices, not closes"}
print("quarterly price extremes that differ from the price data:", PRICE_MISS)
assert len(PRICE) == 16

FACTS = {}
for k, x in BASE.items():
    FACTS[k] = {**x, **SOURCES} if k == "sources" else {**x, **PRICE} if k == "price_check_usd" else x + V[1:] if k == "history_vintages" else \
        x + PRINTS if k == "prints" else x + GUIDES if k == "guides" else x
FACTS["fy2014_loss_test"] = FY14
FACTS["_doc_2014"] = ("The facts published from 2014-01-01 to 2017-12-31 are appended by retro/generators/amzn/gen_amzn_2014.py; every fact before them is "
                      "asserted unchanged.")
for k in ("sources", "price_check_usd"):
    assert {y: FACTS[k][y] for y in BASE0[k]} == BASE0[k]
for k in ("history_vintages", "prints", "guides"):
    assert FACTS[k][:len(BASE0[k])] == BASE0[k]
out = A.out or FACTS_PATH
new = dump(FACTS)
if A.check:
    same = open(out, encoding="utf-8").read() == new
    print("the sheet on disk", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(out, "w", encoding="utf-8") as fh:
    fh.write(new)
ck = A.checklist or os.path.join(SP, "checklist_amzn_2014.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V) - 1} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SOURCES)} sources; "
      f"{sum(len(set(v)) for v in CHECK.values())} checklist strings -> {ck}")
