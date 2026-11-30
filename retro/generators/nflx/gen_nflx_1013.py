#!/usr/bin/env python3
"""Extend retro/facts/NFLX.json with 2010-2013 (the facts public from 2010-01-01 to 2013-12-31) from Netflix, Inc.'s own filings.

The 2008-2009 sheet (gen_nflx.py) is the base: every earlier source, print, guide, vintage, split, debt fact and the rule-T block are
asserted unchanged, and this script only appends. As in gen_nflx.py, every raw figure is read from its labelled row of a named table in
its own filing (the row text is kept in the fact and written to the verbatim checklist), every column by the position its header gives
(the header asserted), every rate, margin and change computed, and every quoted sentence asserted word for word in its own filing.
Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1065280 <dir>
    python3 retro/tools/edgar.py fetch 1065280 <dir> --from 2002-01-01 --to 2014-02-05 --forms 8-K 8-K/A 10-K 10-Q 424B4

    python3 -I retro/generators/nflx/gen_nflx.py --filings <dir>        # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/nflx/gen_nflx_1013.py --filings <dir> [--base retro/facts/NFLX.json] [--out retro/facts/NFLX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_nflx_1013.json

(The 2014 filings of the fetch are listed only; nothing after 2013-12-31 is read.)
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
CUT = "2013-12-31"
CIK = 1065280
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("NFLX")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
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


def line_after(p, anchor, k=1):
    lines = text(p)[1]
    i = next(j for j in range(len(lines)) if re.search(anchor, lines[j]))
    CHECK.setdefault(p, []).append(lines[i + k])
    return lines[i + k]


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
    assert "2010-01-01" <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    assert sid not in BASE["sources"]
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q4 2009": ("0001193125-10-014259", "NF24"), "Q1 2010": ("0001193125-10-088900", "NF26"),
       "Q2 2010": ("0001193125-10-162783", "NF27"), "Q3 2010": ("0001193125-10-232617", "NF28"),
       "Q4 2010": ("0001193125-11-014840", "NF29"), "Q1 2011": ("0001193125-11-107751", "NF31"),
       "Q2 2011": ("0001193125-11-196126", "NF32"), "Q3 2011": ("0001193125-11-278716", "NF33"),
       "Q4 2011": ("0001193125-12-023436", "NF36"), "Q1 2012": ("0001445305-12-001133", "NF38"),
       "Q2 2012": ("0001065280-12-000007", "NF39"), "Q3 2012": ("0001065280-12-000015", "NF40"),
       "Q4 2012": ("0001065280-13-000005", "NF41"), "Q1 2013": ("0001065280-13-000011", "NF44"),
       "Q2 2013": ("0001065280-13-000027", "NF46"), "Q3 2013": ("0001065280-13-000033", "NF47")}
for qq, (acc, sid) in REL.items():
    kind = "earnings release (8-K, exhibit 99.1)" if qq < "Q4 2010" and qq[-4:] == "2010" or qq == "Q4 2009" else "letter to shareholders (8-K, exhibit 99.1)"
    src(sid, acc, f"Netflix {qq} {kind}" + ("; management's commentary (exhibit 99.2)" if qq in ("Q4 2009", "Q1 2010") else ""),
        f"{qq} print: statements of operations, balance sheet, cash flows, other data and segment information; business outlook")
TENK = {"F2009": ("0001193125-10-036181", "NF25"), "F2010": ("0001193125-11-040217", "NF30"),
        "F2011": ("0001193125-12-053009", "NF37"), "F2012": ("0001065280-13-000008", "NF42")}
for f, (acc, sid) in TENK.items():
    src(sid, acc, f"Netflix FY{f[1:]} 10-K", f"history vintage FY{f[1:]} (Item 6 and the statements); the 'why'")
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
C = {qq: path(REL[qq][0], "EX-99.2*.rows.txt") for qq in ("Q4 2009", "Q1 2010")}      # management's commentary, filed
D = {f: path(acc, "10-K__*.rows.txt") for f, (acc, _) in TENK.items()}

# ── the prints ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
# quarter: (fy, q, period_end, header line(s) after the statement's 'Three Months Ended', balance-sheet column, the era of its tables)
# era: 'A' 2009-2010 'Consolidated Other Data' (consolidated subscribers, churn, SAC); 'B' Q4 2010 letter 'Other Data' (the same rows,
# consolidated); 'C' Q1-Q3 2011 (domestic churn and SAC, consolidated subscribers in the segment table); 'D' Q4 2011 (domestic churn and
# SAC, consolidated unique subscribers); 'E' Q1-Q3 2012 (no churn or SAC; consolidated unique subscribers); 'F' Q4 2012 on (no churn,
# SAC or consolidated subscriber count; cost of revenues in one line, no gross profit row)
PR = {
    "Q4 2009": (2009, 4, "2009-12-31", ["December 31,2009 | September 30,2009 | December 31,2008 | December 31,2009 | December 31,2008"], 0, "A"),
    "Q1 2010": (2010, 1, "2010-03-31", ["March 31,2010 | December 31,2009 | March 31,2009"], 0, "A"),
    "Q2 2010": (2010, 2, "2010-06-30", ["June 30, | March 31, | June 30, | June 30, | June 30,", "2010 | 2010 | 2009 | 2010 | 2009"], 0, "A"),
    "Q3 2010": (2010, 3, "2010-09-30", ["September 30,2010 | June 30, 2010 | September 30,2009 | September 30,2010 | September 30,2009"], 0, "A"),
    "Q4 2010": (2010, 4, "2010-12-31", ["December 31,2010 | September 30,2010 | December 31,2009 | December 31,2010 | December 31,2009"], 0, "B"),
    "Q1 2011": (2011, 1, "2011-03-31", ["March 312011 | December 31,2010 | March 312010"], 0, "C"),
    "Q2 2011": (2011, 2, "2011-06-30", ["June 302011 | March 312011 | June 302010 | June 302011 | June 302010"], 0, "C"),
    "Q3 2011": (2011, 3, "2011-09-30", ["September 30,2011 | June 30,2011 | September 30,2010 | September 30,2011 | September 30,2010"], 0, "C"),
    "Q4 2011": (2011, 4, "2011-12-31", ["December 31,2011 | September 30,2011 | December 31,2010 | December 31,2011 | December 31,2010"], 0, "D"),
    "Q1 2012": (2012, 1, "2012-03-31", ["March 31, 2012 | December 31, 2011 | March 31, 2011"], 0, "E"),
    "Q2 2012": (2012, 2, "2012-06-30", ["June 30, 2012 | March 31, 2012 | June 30, 2011 | June 30, 2012 | June 30, 2011"], 0, "E"),
    "Q3 2012": (2012, 3, "2012-09-30", ["September 30, 2012 | June 30, 2012 | September 30, 2011 | September 30, 2012 | September 30, 2011"], 0, "E"),
    "Q4 2012": (2012, 4, "2012-12-31", ["December 31, 2012 | September 30, 2012 | December 31, 2011 | December 31, 2012 | December 31, 2011"], 0, "F"),
    "Q1 2013": (2013, 1, "2013-03-31", ["March 31, 2013 | December 31, 2012 (1) | March 31,2012 (1)"], 0, "F"),
    "Q2 2013": (2013, 2, "2013-06-30", ["June 30, 2013 | March 31, 2013 | June 30,2012 (1) | June 30, 2013 | June 30,2012 (1)"], 0, "F"),
    "Q3 2013": (2013, 3, "2013-09-30", ["September 30, 2013 | June 30, 2013 | September 30,2012 (1) | September 30, 2013 | September 30,2012 (1)"], 0, "F"),
}
QS = list(PR)
NEXT = {q: (QS[i + 1] + " print" if i + 1 < len(QS) else "Q4 2013 print (January)") for i, q in enumerate(QS)}
NEXT = {q: f"{n.split()[0]} {n.split()[1]} print ({['April', 'July', 'October', 'January'][int(n[1]) - 1]})" for q, n in NEXT.items()}
STMT = r"^Consolidated Statements of Operations$"
CONS_BLOCK = r"^Consolidated$"
CHURN_BASIS = {
    "A": "churn and subscriber acquisition cost as the release's consolidated other data print them",
    "B": "churn and subscriber acquisition cost as the letter's other data print them (consolidated)",
    "C": ("churn and subscriber acquisition cost are the letter's domestic figures (its 'Domestic churn' and 'Domestic subscriber "
          "acquisition cost' rows, against the year-ago quarter's domestic figures in the same table): from Q1 2011 the company reports "
          "them for its domestic business only ('" + "For 2011, we’ll continue to report on them for our domestic business." + "')"),
    "E": ("churn and subscriber acquisition cost: not reported from Q1 2012 (n/r: 'in 2012, we will cease providing gross subscriber "
          "additions, subscriber acquisition costs, and churn', the Q4 2010 letter)"),
}
CHURN_BASIS["D"] = CHURN_BASIS["C"]
CHURN_BASIS["F"] = CHURN_BASIS["E"]
quote(R["Q4 2010"], "Consequently, in 2012, we will cease providing gross subscriber additions, subscriber acquisition costs, and churn. "
                    "For 2011, we’ll continue to report on them for our domestic business.")
SUBS_BASIS = {
    "A": "consolidated subscribers at the quarter end (the release's other data)",
    "B": "consolidated subscribers at the quarter end (the letter's other data)",
    "C": "consolidated subscribers at the quarter end (the segment information's consolidated 'Total subscribers at end of period')",
    "D": "consolidated unique subscribers at the quarter end (the segment information's consolidated 'Total unique subscribers at end of period')",
    "F": ("no consolidated subscriber count from Q4 2012 (n/r): the segment information gives each segment's members (domestic "
          "streaming, international streaming, domestic DVD), and a domestic member of both a streaming and a DVD plan is in two of them, "
          "so no total is stated and none is derived"),
}
SUBS_BASIS["E"] = SUBS_BASIS["D"]


def nongaap(qq):
    era = PR[qq][5]
    if era == "A":
        return "the release's non-GAAP net income excludes stock-based compensation, which recurs, so GAAP is used"
    cp = QS.index(qq) >= QS.index("Q2 2011")       # the Q2 2011 letter adds contribution profit to its non-GAAP measures
    assert cp == ("contribution profit" in text(R[qq])[0]), qq
    return ("the letter prints no non-GAAP EPS (its non-GAAP measure" + ("s are free cash flow and contribution profit" if cp else
            " is free cash flow") + "); GAAP is used")


def statement(qq):
    p = R[qq]
    fy, q, pe, hdr, bs, era = PR[qq]
    i0 = next(j for j, ln in enumerate(text(p)[1]) if re.search(STMT, ln))
    for k, h in enumerate(hdr, start=1):
        lines = text(p)[1]
        j = next(j for j in range(i0, len(lines)) if lines[j].startswith("Three Months Ended"))
        got = lines[j + k]
        CHECK.setdefault(p, []).append(got)
        assert got == h, (qq, got, h)
    get = lambda lab, **kw: row(p, lab, start=i0, **kw)[:2]
    s = {"rev": get("Revenues")}
    if era == "F":
        s["cor"] = get("Cost of revenues")
    else:
        s["cor"] = get("Total cost of revenues")
        s["gp"] = get("Gross profit")
    s["oi"] = get(r"Operating income( \(loss\))?")
    s["pti"] = get(r"(Income|Income \(loss\)) before income taxes")
    s["tax"] = get(r"Provision for income taxes|Provision \(benefit\) for income taxes|\(Benefit\) provision for income taxes")
    s["eps"] = get("Diluted", after=r"^(Net income( \(loss\))?|Earnings( \(loss\))?) per share")
    s["shares"] = get("Diluted", after=r"^Weighted[- ]average (number of )?(common )?shares")
    s["cash"] = get("Cash and cash equivalents", anchor=r"Consolidated Balance Sheets")
    s["sti"] = get("Short-term investments", anchor=r"Consolidated Balance Sheets")
    if qq < "Q1 2013" or qq[-4:] != "2013":      # the 2013 cash flow statements have no repurchase row (no repurchase)
        s["repo"] = get("Repurchases of common stock", anchor=r"Consolidated Statements of Cash Flows")
    else:
        assert "Repurchases of common stock" not in text(p)[0], qq
    if era in ("A", "B"):
        oth = r"^Consolidated Other [Dd]ata$"
        s["subs"] = get(r"Subscribers: end of period", anchor=oth)
        s["churn"] = get("Churn", anchor=oth)
        s["sac"] = get("Subscriber acquisition cost", anchor=oth)
    else:
        if era in ("C", "D"):
            s["churn"] = get("Domestic churn", anchor=r"^Other Data$")
            s["sac"] = get("Domestic subscriber acquisition cost", anchor=r"^Other Data$")
        if era == "C":
            s["subs"] = get("Total subscribers at end of period", anchor=r"^Segment Information$", after=CONS_BLOCK)
        elif era in ("D", "E"):
            s["subs"] = get("Total unique subscribers at end of period", anchor=r"^Segment Information$", after=CONS_BLOCK)
    return s


PRINTS = []
for qq, (fy, q, pe, hdr, bs, era) in PR.items():
    acc, sid = REL[qq]
    pubd, when = pub(acc)
    s = statement(qq)
    c, pq, ya = 0, 1, 2
    v = lambda k, i: s[k][0][i]
    gp = (lambda i: v("rev", i) - v("cor", i)) if era == "F" else (lambda i: v("gp", i))
    raw = {"sales_k": v("rev", c), "sales_prior_k": v("rev", ya), "sales_prev_q_k": v("rev", pq),
           "gross_profit_k": gp(c), "gross_profit_prior_k": gp(ya), "op_income_k": v("oi", c), "op_income_prior_k": v("oi", ya),
           "pretax_k": v("pti", c),
           "subs_k": v("subs", c) if "subs" in s else None, "subs_prior_k": v("subs", ya) if "subs" in s else None,
           "churn_pct": v("churn", c) if "churn" in s else None, "churn_prior_pct": v("churn", ya) if "churn" in s else None,
           "sac_usd": v("sac", c) if "sac" in s else None, "sac_prior_usd": v("sac", ya) if "sac" in s else None,
           "cash_k": s["cash"][0][bs], "sti_k": s["sti"][0][bs]}
    if era == "F":
        raw["cost_of_revenues_k"], raw["cost_of_revenues_prior_k"] = v("cor", c), v("cor", ya)
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    repo = -v("repo", c) if "repo" in s else 0
    has = lambda k: raw[k] is not None
    pd_ = dt.date.fromisoformat(pubd)
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{dt.date.fromisoformat(ROWS[acc][0]):%b %d}",
          "release_time": (f"after the close on {pd_ - dt.timedelta(days=1 if pd_.weekday() else 3):%b %d}: 8-K {when.split(',')[0]}; "
                           f"public before the open of the next trading day {pubd}"),
          "period_end": pe, "raw": raw,
          "rows": {k: s[k][1] for k in s},
          "header": hdr,
          "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(raw["sales_prior_k"], raw["sales_k"]),
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]),
          "subs_m": round(raw["subs_k"] / 1000, 3) if has("subs_k") else None,
          "subs_pct": pct1(raw["subs_prior_k"], raw["subs_k"]) if has("subs_k") else None,
          "churn_pct": raw["churn_pct"],
          "churn_bp": round((raw["churn_pct"] - raw["churn_prior_pct"]) * 100 + 0.0, 1) if has("churn_pct") else None,
          "sac_usd": raw["sac_usd"], "sac_pct": pct1(raw["sac_prior_usd"], raw["sac_usd"]) if has("sac_usd") else None,
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": round((gm - gm0) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1),
          "eps_q": v("eps", c), "eps_q_prior": v("eps", ya), "diluted_shares_m": round(v("shares", c) / 1000, 3),
          "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "sales_note": (f"revenues ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before (the statement of operations)"),
          "subs_note": ((f"subscribers {raw['subs_k'] / 1000:.3f}M at the quarter end vs {raw['subs_prior_k'] / 1000:.3f}M a year earlier "
                         f"({SUBS_BASIS[era]})") if has("subs_k") else SUBS_BASIS[era])
                       + ("; " + (f"churn {raw['churn_pct']:.1f}% vs {raw['churn_prior_pct']:.1f}%; subscriber acquisition cost "
                                  f"${raw['sac_usd']:.2f} vs ${raw['sac_prior_usd']:.2f}" if has("churn_pct") else "")
                          + ("" if era in ("A", "B") else ("; " if has("churn_pct") else "") + CHURN_BASIS[era])),
          "eps_note": (f"GAAP diluted EPS ${v('eps', c):.2f} vs ${v('eps', ya):.2f}".replace("$-", "$(").replace("$(0", "$(0")
                       + "; " + nongaap(qq)),
          "shares_note": f"diluted shares {v('shares', c) / 1000:,.1f}M",
          "next_print": NEXT[qq]}
    if era == "F":
        pr["gross_margin_note"] = ("gross margin: revenues less cost of revenues (from Q4 2012 the statement prints cost of revenues in "
                                   "one line and no gross profit row; the same definition as the gross profit of the earlier statements)")
    if repo:
        pr["note"] = f"repurchases of common stock ${repo / 1000:,.1f}M in the quarter (the cash flow statement)"
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        a = lambda k: s[k][0][3]
        a0 = lambda k: s[k][0][4]
        gpa = a("rev") - a("cor")
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1e6, 6),
            "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"FY{fy % 100:02d} ${a('eps'):.2f} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"FY{fy % 100:02d} operating income ${a('oi') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${a('pti') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} release)",
            "gross_margin": round(gpa / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "sub_growth": pr["subs_pct"], "tax_rate": round(a("tax") / a("pti"), 3),
            "tax_note": f"FY{fy % 100:02d} income taxes ${a('tax') / 1000:,.1f}M / pre-tax ${a('pti') / 1000:,.1f}M",
            "rows": [s[k][1] for k in ("rev", "cor", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)
for p in PRINTS:
    if p["eps_q"] < 0 or p["eps_q_prior"] < 0:
        m = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
        p["eps_note"] = f"GAAP diluted EPS {m(p['eps_q'])} vs {m(p['eps_q_prior'])}; " + nongaap(p["quarter"])

# Q4 2011 is restated by the FY2011 10-K: the Video Privacy Protection Act settlement ($9.0 million) is expensed in the year after the
# release (the 8-K of 2012-02-10); the 10-K's quarterly data gives Q4's net income and EPS, its statement the year, and the quarter's
# operating income and pre-tax income are the year less the Q3 2011 release's nine months (the NEM and OKE 'source_10k' reading)
F11 = D["F2011"]
q4 = next(p for p in PRINTS if p["quarter"] == "Q4 2011")
i_st = next(j for j, ln in enumerate(text(F11)[1]) if ln == "CONSOLIDATED STATEMENTS OF OPERATIONS" or ln == "Consolidated Statements of Operations")
i_st = [j for j, ln in enumerate(text(F11)[1]) if re.fullmatch(r"CONSOLIDATED STATEMENTS OF OPERATIONS|Consolidated Statements of Operations", ln)][-1]
oi11, oi11r, _ = row(F11, "Operating income", start=i_st, n=3)
pt11, pt11r, _ = row(F11, "Income before income taxes", start=i_st, n=3)
qd, qdr, _ = row(F11, "Diluted", anchor=r"Selected Quarterly Financial Data", after=r"^2011$", n=4)
s9 = statement("Q3 2011")
oi9, pt9 = s9["oi"][0][3], s9["pti"][0][3]
q4r = {"op_income_k": oi11[0] - oi9, "pretax_k": pt11[0] - pt9, "eps_q": qd[0]}
assert q4r["op_income_k"] == q4["raw"]["op_income_k"] - 9000 and q4r["pretax_k"] == q4["raw"]["pretax_k"] - 9000, q4r
om = q4r["op_income_k"] / q4["raw"]["sales_k"] * 100
om0 = q4["raw"]["op_income_prior_k"] / q4["raw"]["sales_prior_k"] * 100
q4["restated"] = {
    "published": SOURCES[TENK["F2011"][1]]["published"], "source": TENK["F2011"][1],
    "raw": {"op_income_k": q4r["op_income_k"], "pretax_k": q4r["pretax_k"]},
    "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1), "eps_q": q4r["eps_q"],
    "rows": [oi11r, pt11r, qdr, s9["oi"][1], s9["pti"][1]],
    "note": ("Q4 2011 restated by the FY2011 10-K: '" + quote(path("0001193125-12-053007", "8-K__*.rows.txt"),
             "This mediation resulted in a settlement of the matter which includes payment of $9.0 million recognized as an expense in the "
             "Consolidated Statement of Operations for the year ended December 31, 2011, and which is anticipated to be paid in 2012.")
             + f"' (the 8-K of 2012-02-10); operating income ${q4r['op_income_k'] / 1000:,.1f}M and pre-tax income ${q4r['pretax_k'] / 1000:,.1f}M "
             "(the 10-K's year less the Q3 2011 release's nine months), diluted EPS $0.64 (the 10-K's quarterly data)")}
assert q4r["eps_q"] == 0.64
src("NF35", "0001193125-12-053007", "Netflix 8-K of 2012-02-10 (Item 8.01): the FY2011 10-K's update for the legal settlement",
    "Q4 2011 and FY2011 restated by the FY2011 10-K (the $9.0 million settlement)")
q4["restated"]["sources"] = [TENK["F2011"][1], "NF35"]

# ── guides ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OLD_PRINTS = {p["quarter"]: p for p in BASE["prints"]}
ALL_PRINTS = {**OLD_PRINTS, **{p["quarter"]: p for p in PRINTS}}


def prior_rev(qq):
    p = ALL_PRINTS[qq]
    return p["raw"]["sales_k"], p["rows"]["rev"], p["source"]


def money_range(s):
    m = re.search(r"\$([\d.]+) (million|billion) to \$([\d.]+) (million|billion)", s)
    k = {"million": 1, "billion": 1000}
    return [float(m.group(1)) * k[m.group(2)], float(m.group(3)) * k[m.group(4)]]


def outlook(p, heading):
    lines = text(p)[1]
    i = next(j for j in range(len(lines)) if lines[j] == heading)
    out = {}
    for ln in lines[i + 1:i + 5]:
        assert ln.startswith("• | "), (heading, ln)
        body = ln[4:]
        quote(p, body)
        key = ("subs" if body.startswith("Ending subscribers") else "rev" if body.startswith("Revenue") else
               "ni" if body.startswith("GAAP net income") else "eps" if body.startswith("GAAP EPS") else None)
        assert key, body
        out[key] = body
    return out


def eps_range(s):
    m = re.search(r"GAAP EPS of \$([\d.]+) to \$([\d.]+)", s)
    return [float(m.group(1)), float(m.group(2))]


GUIDES = []
QWORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
YA = {"Q1 2010": "Q1 2009", "Q2 2010": "Q2 2009", "Q3 2010": "Q3 2009", "Q4 2010": "Q4 2009"}
for rel, qs in (("Q4 2009", ["Q1 2010"]), ("Q1 2010", ["Q2 2010"]), ("Q2 2010", ["Q3 2010", "Q4 2010"]), ("Q3 2010", ["Q4 2010"])):
    p = R[rel]
    sid, pubd = REL[rel][1], pub(REL[rel][0])[0]
    doc = f"{rel} release"
    for gq in qs:
        b = outlook(p, f"{QWORD[int(gq[1])]}-Quarter {gq[3:]}")
        lv = money_range(b["rev"])
        prior_k, prior_row, prior_src = prior_rev(YA[gq])
        prior_m = round(prior_k / 1000, 3)
        GUIDES.append({"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": doc, "quarter": gq, "level_stated": True, "level_m": lv,
                       "prior_label": YA[gq], "prior_sales_m": prior_m, "prior_source": prior_src, "prior_row": prior_row,
                       "yoy_pct": [round((x / prior_m - 1) * 100 + 0.0, 1) for x in lv], "quote": b["rev"],
                       "display": f"{b['subs']}; {b['eps']} (the quarter's EPS, display only)"})
    b = outlook(p, "Full-Year 2010")
    rv = money_range(b["rev"])
    GUIDES.append({"fy": 2010, "published": pubd, "source": sid, "doc": doc,
                   "rev_guide_usd_b": [round(x / 1000, 4) for x in rv], "rev_quote": b["rev"],
                   "eps_guide": eps_range(b["eps"]), "eps_quote": b["eps"], "eps_guide_note": "GAAP diluted EPS",
                   "display": f"{b['subs']}; {b['ni']}"})
# the FY2010 operating margin target: management's commentary, a filed exhibit (99.2) of the Q4 2009 and Q1 2010 earnings 8-Ks
MQ = {"Q4 2009": "We plan to manage the business to an annual operating margin of approximately 11% for the calendar year 2010.",
      "Q1 2010": "First, a reminder that our goal is to manage the business to an annual operating margin of approximately 11% for the "
                 "calendar year 2010."}
for rel, qtxt in MQ.items():
    g = next(g for g in GUIDES if g["doc"] == f"{rel} release" and g.get("eps_guide"))
    g["op_margin_guide"] = 11.0
    g["op_margin_quote"] = quote(C[rel], qtxt) + f" ({rel} management's commentary, exhibit 99.2)"
# from the Q4 2010 letter: the next quarter by segment only, and no fiscal-year EPS, revenue or consolidated margin range
POLICY = [{"published": pub(REL["Q4 2010"][0])[0], "source": REL["Q4 2010"][1], "doc": "the Q4 2010 letter",
           "quote": quote(R["Q4 2010"], "Our business is so dynamic that we will be doing less calendar year guidance than in the past.")}]
quote(R["Q4 2010"], "Going forward we are providing more detail in our guidance for the current quarter by breaking out domestic versus "
                    "international and by providing operating income guidance.")


def seg_block(p, start_pat, n_lines):
    lines = text(p)[1]
    i = next(j for j in range(len(lines)) if re.fullmatch(start_pat, lines[j]))
    e = next(j for j in range(i, len(lines)) if re.match(r"(• \| )?EPS", lines[j]))     # the block ends with the consolidated EPS line
    out = []
    for ln in lines[i:e + 1]:
        CHECK.setdefault(p, []).append(ln)
        out.append(ln.replace(" | ", " ").replace("• ", "").strip())
    return out, lines[i:e + 1]


SEG = {  # release: (the guided quarter, the outlook block's first line, its length)
    "Q4 2010": ("Q1 2011", r"Our domestic guidance for Q1 2011 is:", 12),
    "Q1 2011": ("Q2 2011", r"Domestic Q2 2011:", 12),
    "Q2 2011": ("Q3 2011", r"Domestic Q3 2011:", 15),
    "Q3 2011": ("Q4 2011", r"Q4 2011 Guidance", 16),
    "Q4 2011": ("Q1 2012", r"Q1 2012 Guidance", 22),
    "Q1 2012": ("Q2 2012", r"Q2 2012 Guidance", 22),
    "Q2 2012": ("Q3 2012", r"Q3 2012 Guidance", 22),
    "Q3 2012": ("Q4 2012", r"Q4 2012 Guidance", 22),
    "Q4 2012": ("Q1 2013", r"Q1 2013 Guidance", 22),
    "Q1 2013": ("Q2 2013", r"Q2 2013 Guidance", 22),
    "Q2 2013": ("Q3 2013", r"Q3 2013 Guidance", 22),
    "Q3 2013": ("Q4 2013", r"\(in millions except per share data\) \| Q4 2013 Guidance", 22),
}
for rel, (gq, start, n) in SEG.items():
    p = R[rel]
    words, raw_lines = seg_block(p, start, n)
    body = "; ".join(words)
    revs = [w for w in words if w.startswith("Revenue")]
    eps = [w for w in words if w.startswith("EPS")]
    assert revs and len(eps) == 1, (rel, words)
    GUIDES.append({"fy": int(gq[3:]), "published": pub(REL[rel][0])[0], "source": REL[rel][1], "doc": f"{rel} letter", "quarter": gq,
                   "segments_only": True, "segment_lines": raw_lines,
                   "quote": f"{len(revs)} segment revenue ranges ({', '.join(r.replace('Revenue ', '') for r in revs)}); no consolidated revenue range",
                   "display": f"{eps[0]} (the quarter's consolidated EPS, display only)",
                   "note": ("segment ranges only: no consolidated revenue range is stated and none is derived (the MSFT segment rule), so "
                            "the latest quarter's revenue growth stands in")})
# words in the letters that state margin targets for a segment (domestic operating margin, domestic streaming contribution margin):
# a segment's margin is a component, not the company's, so no guided step (the segment rule); quoted on their guides
SEGM = {"Q4 2010": "We expect to operate domestically at approximately a 14% operating margin",
        "Q1 2011": "- Domestic operating margin of approximately 14%",
        "Q2 2013": "We'll keep targeting about 400 basis points of annual improvement into 2014 if we keep growing net additions at 2012/2013 levels.",
        "Q3 2013": ("tion of original content is small enough that we are not changing our domestic contribution margin targets (400 basis "
                    "points Q over prior year Q) or our global profitability targets (stay profitable despite international investments).")}
for rel, s in SEGM.items():
    g = next(g for g in GUIDES if g["doc"] == f"{rel} letter")
    s = quote(R[rel], s)
    if s.startswith("tion "):
        s = "...we are not changing our domestic contribution margin targets (400 basis points Q over prior year Q)..."
    g["segment_margin_words"] = s
# the 8-K of 2011-09-15 (Item 2.02, before the open): the domestic subscriber estimate lowered in a graphic, the financial guidance
# unchanged in words; no field
src("NF34", "0001193125-11-248698", "Netflix 8-K of 2011-09-15 (Item 2.02): letter to shareholders",
    "the third-quarter 2011 financial guidance unchanged in words (no field)")
GUIDES.append({"fy": 2011, "published": SOURCES["NF34"]["published"], "source": "NF34", "doc": "8-K of 2011-09-15", "quarter": "Q3 2011",
               "segments_only": True, "segment_lines": [],
               "quote": quote(path("0001193125-11-248698", "EX-99.1*.rows.txt"),
                              "Our financial guidance for the quarter is unchanged, as is our international subscriber guidance."),
               "display": "the domestic subscriber estimates lowered (a graphic, no figure in the text)",
               "note": "words: the Q2 2011 letter's segment ranges stand (no field)"})
# the Q4 2011 letter's FY2012 words: a loss for the calendar year, with no figure; words give no field (a guided loss would have no P/E
# either: the last full year's EPS stands, the LLY 2008 and CRM rule)
GUIDES.append({"fy": 2012, "published": pub(REL["Q4 2011"][0])[0], "source": REL["Q4 2011"][1], "doc": "Q4 2011 letter",
               "display": ("words, no field: '" + quote(R["Q4 2011"], "As a result, we expect modest quarterly losses, as well as losses for "
                                                                     "the calendar year.")
                           + "' (no numeric FY2012 range; a guided loss would have no P/E either, so the last full year's EPS stands)")})
GUIDES.sort(key=lambda g: (g["published"], g.get("quarter") or ""))

# ── history vintages: each 10-K's selected data and statements ────────────────────────────────────────────────────────────────
OLDV = BASE["history_vintages"][-1]          # the FY2008 10-K vintage


def vintage(f, years, subs_label, cor_label, why, business, cash_return, cloud=None):
    p = D[f]
    sid = TENK[f][1]
    pubd = SOURCES[sid]["published"]
    fy = years[0]
    lines = text(p)[1]
    i6 = [j for j in range(len(lines)) if re.fullmatch(r"Item 6\. \| Selected (Consolidated )?Financial Data", lines[j])][-1]
    hdr = line_after(p, re.escape(lines[i6]) + r"$|^Year ended December 31,$", 0)
    yh = next(lines[j] for j in range(i6, i6 + 8) if re.fullmatch(r"(\d{4}( \(\d\))? \| ){4}\d{4}( \(\d\))?", lines[j]))
    CHECK.setdefault(p, []).append(yh)
    assert [int(x[:4]) for x in yh.split(" | ")] == years, (f, yh)
    rev, rr, _ = row(p, "Revenues", start=i6, n=5)
    cor, cr, _ = row(p, cor_label, start=i6, n=5)
    oi, orow, _ = row(p, "Operating income", start=i6, n=5)
    eps, er, _ = row(p, "Diluted", start=i6, after=r"^(Net income|Earnings) per share:$", n=5)
    sh, shr, _ = row(p, "Diluted", start=i6, after=r"^Weighted[- ]average (common )?shares outstanding:$", n=5)
    subs, sr, _ = row(p, subs_label, start=i6, n=5)
    ix = {y: years.index(y) for y in years}
    st = [j for j, ln in enumerate(lines) if re.fullmatch(r"CONSOLIDATED STATEMENTS OF OPERATIONS|Consolidated Statements of Operations", ln)][-1]
    srev, s1, _ = row(p, "Revenues", start=st, n=3)
    soi, s3, _ = row(p, "Operating income", start=st, n=3)
    spt, s4, _ = row(p, "Income before income taxes", start=st, n=3)
    stx, s5, _ = row(p, "Provision for income taxes", start=st, n=3)
    assert srev[0] == rev[0] and soi[0] == oi[0]
    if f == "F2009":       # the FY2008 vintage's definition: operating and investing cash flows less short-term investment flows
        cf = [j for j, ln in enumerate(lines) if re.fullmatch(r"CONSOLIDATED STATEMENTS OF CASH FLOWS|Consolidated Statements of Cash Flows", ln)][-1]
        ocf, c1, _ = row(p, "Net cash provided by operating activities", start=cf, n=3)
        icf, c2, _ = row(p, r"Net cash used in investing activities|Net cash provided by \(used in\) investing activities", start=cf, n=3)
        pst, c3, _ = row(p, "Purchases of short-term investments", start=cf, n=3)
        sst, c4, _ = row(p, "Proceeds from sale of short-term investments", start=cf, n=3)
        fcf = ocf[0] + icf[0] - pst[0] - sst[0]
        fcf_rows = [c1, c2, c3, c4]
        fcf_note = ("net cash provided by operating activities less net cash used in investing activities excluding purchases and sales "
                    "of short-term investments (the FY2008 vintage's reading)")
    else:
        fv, fr, _ = row(p, r"Free cash flow( \(\d\))?|Non-GAAP free cash flow", n=None, start=i6 if f in ("F2011", "F2012") else 0)
        fcf, fcf_rows = fv[0], [fr]
        fcf_note = "the company's free cash flow (its reconciliation: operating cash flow less capital, content library and intangible purchases plus DVD sales)"
    bs = [j for j, ln in enumerate(lines) if re.fullmatch(r"CONSOLIDATED BALANCE SHEETS|Consolidated Balance Sheets", ln)][-1]
    cash, b1, _ = row(p, "Cash and cash equivalents", start=bs, n=2)
    sti, b2, _ = row(p, "Short-term investments", start=bs, n=2)
    keep = [y for y in years if y >= 2006]
    eps_n = {str(y): eps[ix[y]] for y in keep}
    eps_s = {str(y): sid for y in keep}
    rev_n = {str(y): round(rev[ix[y]] / 1e6, 6) for y in keep}
    sh_n = {str(y): round(sh[ix[y]] / 1000, 3) for y in keep}
    prevv = V[-1] if V else OLDV
    for y in sorted(prevv["eps_normalized"]):       # a year the table no longer reaches keeps the latest earlier vintage's figures
        if y not in eps_n:
            eps_n[y], eps_s[y] = prevv["eps_normalized"][y], prevv["eps_sources"][y]
            rev_n[y], sh_n[y] = prevv["revenue_usd_b"][y], prevv["diluted_shares_m"][y]
    for y in eps_n:                                  # no vintage changes a year an earlier vintage reports (asserted)
        if y in prevv["eps_normalized"]:
            assert prevv["eps_normalized"][y] == eps_n[y] or (f == "F2011" and y == "2011"), (f, y)
    order = sorted(eps_n)
    lbl = f"FY{fy % 100:02d}"
    pn = f"FY{fy} 10-K"
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it ("
            + ", ".join(f"{('the ' + SOURCES[s]['title'].replace('Netflix ', '')) if s in SOURCES else s} for {y}" for y, s in
                        ((y, eps_s[y]) for y in order)).replace("the ", "", 0)
            + "): " + ("the releases' non-GAAP net income excludes stock-based compensation, which recurs" if f == "F2009" else
                       "the releases' non-GAAP net income (to the Q3 2010 release) excludes stock-based compensation, which recurs, and "
                       "the letters from Q4 2010 print no non-GAAP EPS") + ", so GAAP stands "
            "(the NKE FY2007 and AVGO rule); FY2007's $7.0 million Blockbuster settlement gain stays in (the ACN rule for a one-off with "
            "no figure without it)")
    v = {"published": pubd, "sources": [sid], "fy_label": lbl, "company": "Netflix, Inc.", "exchange": "Nasdaq",
         "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": {y: eps_n[y] for y in order}, "eps_sources": {y: eps_s[y] for y in order},
         "eps_excluded": {}, "eps_first_excluded": OLDV["eps_first_excluded"],
         "eps_rows": [er], "revenue_usd_b": {y: rev_n[y] for y in order},
         "revenue_sources": {y: eps_s[y] for y in order}, "revenue_rows": [rr],
         "diluted_shares_m": {y: sh_n[y] for y in order},
         "shares_sources": {y: eps_s[y] for y in order}, "shares_rows": [shr],
         "pe_window_start": "2006-01-01",
         "normalization": norm,
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(soi[0] / srev[0] * 100 + 0.0, 2),
         "prev_fy_op_margin_note": f"{lbl} operating income ${soi[0] / 1000:,.1f}M / revenues ${srev[0] / 1000:,.1f}M ({pn})",
         "prev_fy_pretax_margin": round(spt[0] / srev[0] * 100 + 0.0, 2),
         "prev_fy_pretax_margin_note": f"{lbl} income before income taxes ${spt[0] / 1000:,.1f}M / revenues ${srev[0] / 1000:,.1f}M ({pn})",
         "prev_fy_gross_margin": round((rev[0] - cor[0]) / rev[0] * 100 + 0.0, 2),
         "prev_fy_sales_growth": pct1(rev[1], rev[0]),
         "prev_fy_sub_growth": pct1(subs[1], subs[0]),
         "tax_rate": round(stx[0] / spt[0], 3),
         "tax_note": f"{lbl} provision for income taxes ${stx[0] / 1000:,.1f}M / pre-tax ${spt[0] / 1000:,.1f}M ({pn})",
         "fcf_b": round(fcf / 1e6, 4), "fcf_label": lbl, "fcf_note": fcf_note,
         "cash_b": round((cash[0] + sti[0]) / 1e6, 4),
         "dividend_annual": 0.0,
         "dividend_note": "none: '" + quote(p, "We have not declared or paid any cash dividends, and we have no present intention of paying "
                                               "any cash dividends in the foreseeable future.") + f"' ({pn})",
         "business_line": business,
         "groups": [["Subscription revenues", round(rev[0] / 1e6, 4), pct1(rev[1], rev[0])]],
         "groups_basis": f"{lbl} revenues ({pn}: one line, subscription), growth on the year before",
         "published_note": pn,
         "cash_return_text": cash_return,
         "subs_row": sr,
         "rows": [yh, rr, cr, orow, er, shr, sr, s1, s3, s4, s5, b1, b2] + fcf_rows}
    if cloud:
        v["cloud_quote"] = cloud
    return v


def W(f, *qs):
    p = D[f]
    return " ".join("'" + quote(p, q) + "'" for q in qs) + f" (FY{f[1:]} 10-K)"


V = []
V.append(vintage("F2009", [2009, 2008, 2007, 2006, 2005], "Total subscribers at end of period", "Total cost of revenues",
                 W("F2009", "With more than 12 million subscribers, we are the world’s largest subscription service streaming movies and TV "
                            "episodes over the Internet and sending DVDs by mail.",
                   "The market for in-home entertainment video is intensely competitive and subject to rapid change.",
                   "New technologies for delivery of in-home entertainment video, such as VOD and Internet delivery of content, continue to "
                   "receive considerable media and investor attention."),
                 "subscription service streaming movies and TV episodes over the Internet and sending DVDs by mail",
                 W("F2009", "On August 6, 2009, the Company announced that its Board of Directors authorized a stock repurchase plan that enables "
                            "the Company to repurchase up to $300 million of its common stock through the end of 2010.") + "; no dividend"))
V.append(vintage("F2010", [2010, 2009, 2008, 2007, 2006], "Total subscribers at end of period", "Total cost of revenues",
                 W("F2010", "With 20 million subscribers as of December 31, 2010, Netflix Inc. (“Netflix”, “the Company”, “we”, or “us”) is "
                            "the world’s leading Internet subscription service for enjoying TV shows and movies.",
                   "The market for entertainment video is intensely competitive and subject to rapid change.",
                   "New technologies and evolving business models for delivery of entertainment video continue to develop at a fast pace."),
                 "Internet subscription service for TV shows and movies: streaming in the United States and Canada, DVDs by mail in the United States",
                 W("F2010", "On June 11, 2010, we announced that our Board of Directors authorized a stock repurchase program allowing us to "
                            "repurchase $300 million of our common stock through the end of 2012.") + "; no dividend"))
CLOUD11 = W("F2011", "We utilize the services of third-party cloud computing providers, more specifically, Amazon Web Services, as well "
                     "as content delivery networks such as Level 3 Communications, to help us efficiently stream TV shows and movies.")
V.append(vintage("F2011", [2011, 2010, 2009, 2008, 2007], "Total consolidated unique subscribers at end of period", "Total cost of revenues",
                 W("F2011", "Netflix Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading Internet subscription service for "
                            "enjoying TV shows and movies.",
                   "The market for entertainment video is intensely competitive and subject to rapid change.",
                   "New technologies and evolving business models for delivery of entertainment video continue to develop at a fast pace."),
                 "Internet subscription service for TV shows and movies: streaming in the U.S., Canada, Latin America and the U.K. and Ireland, DVDs by mail in the U.S.",
                 W("F2011", "On June 11, 2010, we announced that our Board of Directors authorized a stock repurchase program allowing us to "
                            "repurchase $300 million of our common stock through the end of 2012.",
                   "As of December 31, 2011, $41.0 million of this authorization is remaining.") + "; no dividend",
                 cloud=CLOUD11))
CLOUD12 = W("F2012", "We utilize the services of third-party cloud computing providers, more specifically, Amazon Web Services, and utilize "
                     "both our own content delivery network (\"Open Connect\") and third-party content delivery networks, such as Level 3 "
                     "Communications, to help us efficiently stream content in high volume to our subscribers over the Internet.")
V.append(vintage("F2012", [2012, 2011, 2010, 2009, 2008], "Total consolidated unique subscribers at end of period", "Cost of revenues",
                 W("F2012", "Netflix, Inc. (“Netflix”, “the Company”, “we”, or “us”) is the world’s leading Internet television network with "
                            "more than 33 million members in over 40 countries enjoying more than one billion hours of TV shows and movies per "
                            "month, including original series.",
                   "The market for entertainment video is intensely competitive and subject to rapid change.",
                   "New technologies and evolving business models for delivery of entertainment video continue to develop at a fast pace."),
                 "Internet television network: streaming in over 40 countries, DVDs by mail in the U.S.",
                 W("F2012", "Under this plan, we repurchased $259.0 million.",
                   "At December 31, 2012 this authorization expired and the remaining $41.0 million was not used.") + "; no dividend",
                 cloud=CLOUD12))
for f in TENK:
    assert "cyclical" not in text(D[f])[0].lower(), f      # no 10-K calls the business cyclical: DURABLE (the MU rule)
    assert "dividend" in text(D[f])[0].lower()

# ── debt: the 8-Ks that change the balance text (display only) ──────────────────────────────────────────────────────────────────
DEBT = []
for acc, sid, title, q, note in (
        ("0001193125-11-323206", "NF43a", "Netflix 8-K of 2011-11-28 (Items 1.01, 2.03, 3.02, 8.01): the Zero Coupon Senior Convertible Notes due 2018",
         "On November 28, 2011, the transaction was completed and the Company issued the Notes.",
         "$200 million of 8.50% Senior Notes due 2017 and $200 million of Zero Coupon Senior Convertible Notes due 2018 issued to "
         "Technology Crossover Ventures on 2011-11-28, beside 2,857,143 shares of common stock sold in a public offering (the 8-K of 2011-11-22)"),
        ("0001193125-13-034798", "NF45", "Netflix 8-K of 2013-02-01 (Items 1.01, 2.03): the 5.375% Senior Notes due 2021",
         "On February 1, 2013, the Company called the 2017 Notes for redemption on a redemption date of March 4, 2013.",
         "$500 million of 5.375% Senior Notes due 2021 issued 2013-02-01 and $200 million of Zero Coupon Senior Convertible Notes due 2018; "
         "the 8.50% Senior Notes due 2017 called for redemption on 2013-02-01, the redemption price deposited with the trustee "
         "(satisfied and discharged)"),
        ("0001193125-13-167668", "NF48", "Netflix 8-K of 2013-04-23 (Item 3.02): the convertible notes converted",
         "On April 23, 2013, the aggregate principal amount of Notes that were mandatorily converted was $200 million and such Notes "
         "converted into approximately 2.3 million shares of Netflix’s common stock.",
         "$500 million of 5.375% Senior Notes due 2021; the $200 million of Zero Coupon Senior Convertible Notes due 2018 mandatorily "
         "converted on 2013-04-23 into approximately 2.3 million shares")):
    sid = sid.rstrip("a")
    src(sid, acc, title, "the balance text (display only)")
    DEBT.append({"published": SOURCES[sid]["published"], "source": sid, "quote": quote(path(acc, "8-K__*.rows.txt"), q), "note": note})
src("NF49", "0001193125-11-319821", "Netflix 8-K of 2011-11-22 (Items 1.01, 9.01): the underwriting agreement",
    "the public offering of 2,857,143 shares (display only)")
quote(path("0001193125-11-319821", "8-K__*.rows.txt"), "to issue and sell 2,857,143 shares of common stock")
DEBT[0]["sources"] = ["NF43", "NF49"]

# ── assemble: the base sheet unchanged, the new facts appended ────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2013 by retro/generators/nflx/gen_nflx_1013.py (retro/README.md, 'NFLX 2010-2013'; a full-data "
                            "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-11-30); every earlier fact unchanged.")
F["sources"].update(SOURCES)
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["debt"] += DEBT
assert "guidance_policy" not in BASE
F["guidance_policy"] = POLICY
for k in ("listing", "fiscal_calendar", "price_basis", "splits", "fy2005_mirror_test", "rule_t", "dividends", "events", "company_names",
          "distributions"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "debt"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(x["published"] >= "2010-01-01" for k in ("history_vintages", "prints", "guides", "debt") for x in F[k][len(BASE0[k]):])
# each print's year-ago figures equal the earlier release's own quarter (revenues), as printed (the CRM cross-check)
for p in PRINTS:
    y0 = f"Q{p['q']} {p['fy'] - 1}"
    if y0 in ALL_PRINTS and y0 != "Q4 2011":
        assert ALL_PRINTS[y0]["raw"]["sales_k"] == p["raw"]["sales_prior_k"], (p["quarter"], y0)
# each Q4 release's year equals the 10-K that follows, except FY2011 (the settlement, restated)
for p in PRINTS:
    if p.get("fy_actual"):
        v = next((v for v in V if v["fy_label"] == p["fy_actual"]["fy_label"]), None)
        if v:
            y = str(p["fy"])
            same = (v["eps_normalized"][y] == p["fy_actual"]["eps_normalized"], v["revenue_usd_b"][y] == p["fy_actual"]["revenue_usd_b"])
            assert same == ((p["fy"] != 2011), True), (p["quarter"], same)
out = A.out or os.path.join(REPO, "retro", "facts", "NFLX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(F, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_nflx_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SOURCES)} sources, +{len(DEBT)} debt; "
      f"{sum(len(v) for v in CHECK.values())} checklist strings -> {ck}")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["subs_pct"], p["churn_bp"], p["sac_pct"], p["gross_margin_bp"], p["op_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["prev_fy_sub_growth"])
for g in GUIDES:
    print(g["published"], g["doc"], g.get("quarter"), g.get("yoy_pct"), g.get("eps_guide"), g.get("op_margin_guide"), g.get("segments_only"))
