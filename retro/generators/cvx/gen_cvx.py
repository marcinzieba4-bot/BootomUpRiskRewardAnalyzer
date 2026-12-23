#!/usr/bin/env python3
"""
Generate retro/facts/CVX.json (Chevron Corporation, NYSE: CVX, CIK 93410) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/cvx/gen_cvx.py CVX_DIR [--check]

CVX_DIR is an edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 93410 CVX_DIR
    python3 retro/tools/edgar.py fetch 93410 CVX_DIR --from 2006-10-01 --to 2010-03-05 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 93410 CVX_DIR --from 1998-01-01 --to 2006-09-30 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 93410 CVX_DIR --acc 0000950149-01-501835 0000950149-03-000197 0000950134-04-010822 0000950134-06-001295
Every figure is read from its own labelled row (a release's statement of income, balance sheet, expenditure and operating
tables; a 10-K's statements, five-year summary, selected operating data and segment note), every rate is computed, every quoted
sentence is asserted present in its own filing, and CVX_DIR/checklist_cvx.json is written for retro/tools/verbatim.py.
Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading
day. --check compares the output with the committed fact sheet. A later range appends to PRINT_SPEC, VINTAGE_SPEC, INTERIM_SPEC
and SOURCES (or to a gen_cvx_NNNN.py that imports this file's output), so keep the sheet byte-stable.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "CVX.json")
ET = ZoneInfo("America/New_York")
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("CVX")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text, before the open?) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):          # EDGAR gives the date only
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next(d for d in DAYS if d > day), f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, " + ("before the open" if hm < "09:30" else "during the session")


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:160])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    if t in ("—", "-", "–"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


def cells(line):
    """The numeric cells of a converted row, after its label cells."""
    return [num(c) for c in (x.strip() for x in line.split("|")[1:]) if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?|—|-|–", c)]


def row(p, label, n, after=None, nth=0):
    """The numeric cells of the nth row whose label matches (fullmatch, case-insensitive) after the line matching `after`;
    n is the number of cells the row must have."""
    lines = text(p).split("\n")
    lo = 0
    for a in ([after] if isinstance(after, str) else after or []):
        lo = next(i for i, l in enumerate(lines) if i >= lo and re.search(a, l)) + 1
    hits = [l for l in lines[lo:] if "|" in l and re.fullmatch(label, l.split("|")[0].strip(), re.I)]
    v = cells(hits[nth])
    assert len(v) == n, (p, label, hits[nth], v)
    quote(p, hits[nth])
    return v


def sentence(p, regex):
    """The one sentence of file p that matches regex (fullmatch of the group), quoted."""
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


pct = lambda a, b, n=1: round((b / a - 1) * 100, n)
url = lambda acc, p: f"https://www.sec.gov/Archives/edgar/data/93410/{acc.replace('-', '')}/" + os.path.basename(p).split("__")[1].replace(".rows.txt", ".htm")

# ══════════════════════════════════════════════════════════════════
# 1. Sources (each filing once, dated by its acceptance time)
# ══════════════════════════════════════════════════════════════════
TENK = {2001: ("CV2", "0000950149-02-000568", "10-K405__*.rows.txt"), 2002: ("CV3", "0000950149-03-000567", "10-K__*.rows.txt"),
        2003: ("CV5", "0000950134-04-003128", "10-K__*.rows.txt"), 2004: ("CV7", "0000950134-05-004137", "10-K__*.rows.txt"),
        2005: ("CV8", "0000950149-06-000076", "10-K__*.rows.txt"), 2006: ("CV9", "0000950149-07-000074", "10-K__*.rows.txt"),
        2007: ("CV14", "0000950134-08-003672", "10-K__*.rows.txt"), 2008: ("CV24", "0000891618-09-000054", "10-K__*.rows.txt")}
P10K = {y: path("tenk", acc, pat) for y, (_, acc, pat) in TENK.items()}
K = {y: sid for y, (sid, _, _) in TENK.items()}
COMBINED = os.path.join(D, "eightk", "0000950149-01-501835", "EX-99.1__f77003ex99-1.txt")
R2002 = path("eightk", "0000950149-03-000197", "EX-99.1__*.rows.txt")
SPLIT8K = path("eightk", "0000950134-04-010822", "8-K__*.rows.txt")
# quarter: (id, accession, months covered per table: 2 columns in a first quarter, 4 otherwise)
PRINT_SPEC = [("Q2 2007", "CV10", "0000950134-07-016058"), ("Q3 2007", "CV11", "0000950134-07-022626"),
              ("Q4 2007", "CV13", "0000950134-08-001467"), ("Q1 2008", "CV16", "0000950134-08-008271"),
              ("Q2 2008", "CV19", "0000950134-08-013852"), ("Q3 2008", "CV21", "0000950134-08-018889"),
              ("Q4 2008", "CV23", "0000950134-09-001488"), ("Q1 2009", "CV26", "0000950134-09-009034"),
              ("Q2 2009", "CV28", "0000950123-09-028075"), ("Q3 2009", "CV31", "0000950123-09-055261")]
INTERIM_SPEC = [("Q4 2007", "CV12", "0000950134-08-000423"), ("Q1 2008", "CV15", "0000950134-08-006276"),
                ("Q2 2008", "CV18", "0000950134-08-012590"), ("Q3 2008", "CV20", "0000950134-08-017783"),
                ("Q4 2008", "CV22", "0000950134-09-000279"), ("Q1 2009", "CV25", "0000950134-09-007266"),
                ("Q2 2009", "CV27", "0000950123-09-021254"), ("Q3 2009", "CV30", "0000950123-09-049288")]
DIV10Q = [("CV17", "0000950134-08-008862", "Q1 2008"), ("CV29", "0000950123-09-030860", "Q2 2009")]
SOURCES = {}


def add(sid, acc, title, u, supports):
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "title": title, "url": u, "filed": filed, "supports": supports}


add("CV1", "0000950149-01-501835", "ChevronTexaco 8-K of 2001-11-19, exhibit 99.1 (combined Chevron and Texaco statements 1998-2000)",
    "https://www.sec.gov/Archives/edgar/data/93410/000095014901501835/f77003ex99-1.txt",
    "1998 diluted shares; 1998 and 1999 volumes on the combined basis (rule T)")
for y, (sid, acc, _) in TENK.items():
    what = {2001: "1997 EPS and revenue, 1999 and 2000 EPS excluding special items and merger effects; rule T",
            2002: "1998 EPS and revenue; rule T", 2003: "1999 revenue; rule T",
            2004: "2000 revenue; diluted shares; rule T", 2005: "2001 revenue; diluted shares; rule T"}
    add(sid, acc, f"{'ChevronTexaco' if y < 2005 else 'Chevron'} FY{y} 10-K", url(acc, P10K[y]),
        what.get(y, f"FY{y} history vintage: five-year summary, statements, segment note, selected operating data, risk factors; "
                    f"the {y + 1} production outlook"))
add("CV4", "0000950149-03-000197", "ChevronTexaco Q4 2002 release (8-K of 2003-01-31, exhibit 99.1)",
    "https://www.sec.gov/Archives/edgar/data/93410/000095014903000197/f87323exv99w1.txt",
    "2001 and 2002 operating earnings per share, excluding special items and merger effects")
add("CV6", "0000950134-04-010822", "ChevronTexaco 8-K of 2004-07-29 (two-for-one stock split)", url("0000950134-04-010822", SPLIT8K),
    "the two-for-one stock split announced on July 28, 2004")
R2005 = path("eightk", "0000950134-06-001295", "EX-99.1__*.rows.txt")
add("CV32", "0000950134-06-001295", "Chevron Q4 2005 release (8-K of 2006-01-27, exhibit 99.1)", url("0000950134-06-001295", R2005),
    "2004's net special-item gains, in dollars and per share")
PREL = {q: path("eightk", acc, "EX-99.1__*.rows.txt") for q, _, acc in PRINT_SPEC}
PINT = {q: path("eightk", acc, "EX-99.1__*.rows.txt") for q, _, acc in INTERIM_SPEC}
for q, sid, acc in PRINT_SPEC:
    add(sid, acc, f"Chevron {q} release (8-K, exhibit 99.1)", url(acc, PREL[q]), f"{q} results, operating statistics, capital and exploratory expenditures")
for q, sid, acc in INTERIM_SPEC:
    add(sid, acc, f"Chevron interim update for {q} (8-K, exhibit 99.1)", url(acc, PINT[q]), f"the company's words on {q} earnings before the release")
P10Q = {sid: path("tenq", acc, "10-Q__*.rows.txt") for sid, acc, _ in DIV10Q}
for sid, acc, q in DIV10Q:
    add(sid, acc, f"Chevron {q} 10-Q", url(acc, P10Q[sid]), "the quarterly dividend rate")
pub = lambda sid: SOURCES[sid]["published"]

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each 10-K (total revenues and other income, pre-tax income, GAAP diluted EPS, by year)
# ══════════════════════════════════════════════════════════════════
FIVE = {}                 # 10-K year -> {year: {"rev", "pretax"}} from its five-year financial summary
for y, p in P10K.items():
    yrs = list(range(y, y - 5, -1))
    anchor = r"(?i)^(» \| )?Five-Year Financial Summary(Unaudited)?$"
    rev = row(p, r"TOTAL REVENUES AND OTHER INCOME", 5, anchor, nth=-1)
    pre = row(p, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES", 5, anchor, nth=-1)
    FIVE[y] = {yy: {"rev": r, "pretax": t} for yy, r, t in zip(yrs, rev, pre)}
SUM = r"(?i)^(» \| )?Five-Year Financial Summary(Unaudited)?$"
EPS = {}                  # (10-K year, year) -> GAAP diluted EPS from continuing operations, before extraordinary items
for y, blk in ((2001, r"^NET INCOME PER SHARE BEFORE EXTRAORDINARY ITEM"), (2002, r"^NET INCOME PER SHARE BEFORE EXTRAORDINARY ITEM"),
               (2004, r"^INCOME FROM CONTINUING OPERATIONS2$"), (2005, r"^INCOME FROM CONTINUING OPERATIONS2$"),
               (2006, r"^INCOME FROM CONTINUING OPERATIONS2$"), (2007, r"^Income From Continuing Operations4$"),
               (2008, r"^Income From Continuing Operations$")):
    for yy, e in zip(range(y, y - 5, -1), row(P10K[y], r"– DILUTED", 5, [SUM, blk])):
        EPS[(y, yy)] = e
# the company's earnings per share excluding special items and merger effects (before the 2004 split)
ex = row(P10K[2001], r"– Diluted", 3, r"^Earnings Excluding Special Items and Merger Effects – Basic")
EX_EPS = {1999: (ex[2], "CV2"), 2000: (ex[1], "CV2")}
s02 = sentence(R2002, r"Operating earnings were \$4\.5 billion \(\$4\.21 per share - diluted\), versus \$6\.8 billion \(\$6\.41 per share - diluted\) the prior year\.")
EX_EPS.update({2002: (4.21, "CV4"), 2001: (6.41, "CV4")})
assert "TOTAL SPECIAL ITEMS AND MERGER EFFECTS $ (161) $(3,020) $(3,334) $(3,522)" in norm(text(R2002))
# 1998: the 2001-11-19 8-K gives the earnings excluding special charges in dollars only
quote(COMBINED, "Earnings, Excluding Special Charges*                           $  8,105    $ 3,438    $ 2,788")
sentence(R2005, r"Earnings in 2004 were \$13\.3 billion \(\$6\.28 per share — diluted\), which included net special-item gains of \$1\.2 billion \(\$0\.54 per share\)")
# diluted shares (millions), each year from the latest 10-K that reports it: (value, source); before the split as published
quote(COMBINED, "DILUTED EPS COMPUTATION      $7,717    1,069.9       $7.21     $3,224    1,073.6       $3.00     $1,867     1,064.4      $1.75")
c01 = row(P10K[2001], r"DILUTED EPS COMPUTATION", 9)
c02 = row(P10K[2002], r"Diluted EPS Computation", 9)
c03 = row(P10K[2003], r"Net Income – Diluted", 9)
SH = {1998: (1064.4, "CV1"), 1999: (c01[7], "CV2"), 2000: (c02[7], "CV3"), 2001: (c03[7], "CV5")}
for y, lab in ((2004, r"Total weighted average number of common share outstanding"), (2005, r"Total weighted-average number of common shares outstanding"),
               (2006, r"Total weighted-average number of common shares outstanding"), (2007, r"Total weighted-average number of common shares outstanding"),
               (2008, r"Total weighted-average number of common shares outstanding")):
    for yy, s in zip(range(y, y - 3, -1), row(P10K[y], lab, 3, r"(?i)^DILUTED EPS CALCULATION")):
        SH[(y, yy)] = s

# ══════════════════════════════════════════════════════════════════
# 3. Prints: each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
MONTH = {1: "Jan", 2: "Feb", 5: "May", 7: "Jul", 8: "Aug", 10: "Oct", 11: "Nov"}
NEXT = {1: "late July or early August", 2: "late October or early November", 3: "late January or early February", 4: "late April or early May"}
LEADS = {   # the release's own words on worldwide production and on items it names in the quarter or the year-ago quarter
    "Q2 2007": (r"Worldwide oil-equivalent production was 2\.63 million barrels per day in the second quarter 2007, a decline of about 1 percent from the corresponding period in 2006, due mainly to the effect of the conversion of operating service agreements in Venezuela to joint-stock companies and lower production in the United States\.",
                r"Corporate items in 2007 period include \$680 million gain on sale of Dynegy stock and \$160 million loss on debt redemption",
                r"bought back \$1\.75 billion of its common shares"),
    "Q3 2007": (r"Worldwide oil-equivalent production was approximately 2\.6 million barrels per day in the third quarter 2007, a decline of about 100,000 barrels per day from the corresponding 2006 period, due mainly to the effect of the conversion of operating service agreements in Venezuela to joint-stock companies\.",
                r"Results for the 2007 quarter included approximately \$400 million \(\$0\.19 per share\) of net charges associated with nonrecurring items, about the same amount recorded for such items a year ago\.",
                r"purchased \$2 billion of Chevron common stock in the open market"),
    "Q4 2007": (r"Worldwide oil-equivalent production was 2\.61 million barrels per day in the fourth quarter 2007, down 42,000 barrels per day from the corresponding 2006 period\.",
                None, r"buy back \$7 billion of our common shares"),
    "Q1 2008": (r"Worldwide oil-equivalent production was 2\.60 million barrels per day in the first quarter 2008, down 44,000 barrels per day from the corresponding 2007 period\.",
                r"Earnings in the 2007 period included a \$700 million gain on downstream asset sales in Europe\.",
                r"Common stock buybacks in the period totaled \$2 billion"),
    "Q2 2008": (r"Worldwide oil-equivalent production was 2\.54 million barrels per day in the second quarter 2008, compared with 2\.63 million barrels per day in the corresponding period in 2007\.",
                r"Earnings in the 2007 quarter included a net gain of approximately \$500 million on the sale of an investment and redemption of debt\.",
                r"Common stock buybacks in the 2008 period totaled \$2 billion"),
    "Q3 2008": (r"Worldwide oil-equivalent production averaged 2\.44 million barrels per day in the third quarter 2008, compared with 2\.59 million barrels per day in the corresponding 2007 period\.",
                r"The 2008 quarter also included approximately \$400 million of expenses associated with damage to facilities in the Gulf of Mexico caused by the hurricanes\. Largely offsetting these expenses were gains of about \$350 million on asset sales\.",
                r"Common stock buybacks in the 2008 quarter totaled \$2 billion"),
    "Q4 2008": (r"Worldwide oil-equivalent production averaged 2\.54 million barrels per day in the fourth quarter 2008, compared with 2\.61 million barrels per day in the corresponding 2007 period\.",
                None, r"buy back \$8 billion of our common stock"),
    "Q1 2009": (r"Worldwide oil-equivalent production was 2\.66 million barrels per day in the first quarter 2009, up 64,000 barrels per day from the corresponding 2008 period\.",
                r"Earnings in the 2009 period included gains of approximately \$400 million \(\$0\.20 per share\) on downstream asset sales\.", None),
    "Q2 2009": (r"Worldwide oil-equivalent production was 2\.67 million barrels per day in the second quarter 2009, up 133,000 barrels per day, or about 5 percent, from 2\.54 million in the 2008 second quarter\.",
                r"Foreign-currency effects reduced earnings in the 2009 quarter by \$453 million, compared with a benefit to income of \$126 million a year earlier\.", None),
    "Q3 2009": (r"Worldwide net oil-equivalent production was 2\.70 million barrels per day in the third quarter 2009, up 259,000 from 2\.44 million barrels per day in the 2008 period\.",
                r"Earnings in the 2009 period included gains of approximately \$400 million \(\$0\.20 per share\) from asset sales and tax items\.", None),
}
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    inc = r"^CONSOLIDATED STATEMENT OF INCOME"
    rev = row(p, r"Total Revenues and Other Income", n, inc)
    pre = row(p, r"Income Before Income Tax Expense", n, inc)
    tax = row(p, r"Income tax expense", n, inc)
    # per share: the first '– Diluted' row after the per-share heading is EPS, the next the average shares (thousands); Q2-Q4 2007
    # print EPS under a 'Net Income | – Basic' row
    dil = [row(p, r"(Net Income )?[–—-]\s?Diluted", n, r"(?i)^PER.SHARE OF COMMON STOCK", nth=k) for k in (0, 1)]
    dps = row(p, r"Dividends", n, r"(?i)^PER.SHARE OF COMMON STOCK")
    oe = row(p, r"Worldwide", n, r"^TOTAL NET OIL-EQUIVALENT PRODUCTION")
    pps = row(p, r"Worldwide", n, r"^SALES OF REFINED PRODUCTS")
    ref = row(p, r"Worldwide", n, r"^REFINERY INPUT")
    capex = row(p, r"Worldwide", n, r"^CAPITAL AND EXPLORATORY EXPENDITURES( \(\d\))?$", nth=0)
    cash = row(p, r"Cash and Cash Equivalents", 2)
    pubd, filed = dated(acc)
    assert "before the open" in filed, (q, filed)
    d = dt.date.fromisoformat(pubd)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    prod_q, item_q, buy_q = LEADS[q]
    call = sentence(p, r"8:00 a\.m\. P[SD]T")
    rel = sentence(p, r"FOR RELEASE AT 5:30 AM P[SD]T")
    y_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq]
    ret = (f"'{sentence(p, buy_q)}' ({'the year' if nq == 4 else 'the quarter'}, {q} release)" if buy_q
           else f"no common stock buyback in the {q} release") + f"; ${dps[0]:.2f} a share of dividends in the quarter"
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"before the open on {MONTH[d.month]} {d.day}: '{rel}'; 8-K accepted {filed.split(',')[0].split(' ', 1)[1]}; call at {call}",
         "period_end": f"{fy}-{y_end}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "pps_kbd": pps[0], "pps_prior_kbd": pps[1], "ref_kbd": ref[0], "ref_prior_kbd": ref[1]},
         "sales_note": f"total revenues and other income ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income before income tax expense ${pre[0]:,.0f}M vs ${pre[1]:,.0f}M",
         "production_note": sentence(p, prod_q),
         "eps_q": dil[0][0], "eps_q_prior": dil[0][1],
         "eps_note": (f"the release names, among other items: '{sentence(p, item_q)}'" if item_q else ""),
         "diluted_shares_m": round(dil[1][0] / 1000, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M",
         "capex_note": f"${capex[0]:,.0f}M vs ${capex[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})", "cash_return_text": ret,
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "product_sales_pct": pct(pps[1], pps[0]), "refinery_pct": pct(ref[1], ref[0])}
    if nq == 4:
        P["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": dil[0][2], "revenue_usd_b": rev[2] / 1000,
            "diluted_shares_m": round(dil[1][2] / 1000, 3),
            "normalization_note": f"FY{fy % 100:02d} ${dil[0][2]:.2f} net income per share, diluted, from the {q} release (it publishes no figure excluding any item)",
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} income before income tax expense ${pre[2]:,.0f}M / total revenues and other income ${rev[2]:,.0f}M ({q} release)",
            "sales_growth": pct(rev[3], rev[2]), "production_pct": pct(oe[3], oe[2]),
            "production_note": f"{oe[2]:,.0f} thousand barrels a day vs {oe[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"FY{fy % 100:02d} effective rate: income tax expense ${tax[2]:,.0f}M / income before income tax expense ${pre[2]:,.0f}M"}
    PRINTS.append(P)

# ══════════════════════════════════════════════════════════════════
# 4. Interim updates: the company's words on a quarter's earnings before its release (text only)
# ══════════════════════════════════════════════════════════════════
WORDS = {"Q4 2007": r"fourth quarter net income is expected to be higher than the \$3\.7 billion earned in the third quarter 2007\.",
         "Q1 2008": r"upstream earnings are expected to benefit from an increase in prices for crude oil and natural gas from the fourth quarter 2007\. Downstream earnings for the first quarter are expected to remain at the low level recorded in last year’s fourth quarter\.",
         "Q2 2008": r"upstream earnings are expected to benefit from an increase in prices for crude oil and natural gas while downstream earnings are expected to be significantly lower than the first quarter\.",
         "Q3 2008": r"it expects third quarter 2008 earnings to exceed those of 2008’s second quarter\.",
         "Q4 2008": r"earnings for the fourth quarter 2008 are expected to be significantly lower than in the 2008 third quarter\.",
         "Q1 2009": r"earnings for the first quarter 2009 are expected to be sharply lower than in the fourth quarter 2008\.",
         "Q2 2009": r"upstream earnings for the second quarter 2009 compared with the first quarter are expected to benefit from an increase in prices for crude oil, largely offset by substantial unfavorable foreign currency effects\. Downstream results are projected to be significantly lower than the first quarter\.",
         "Q3 2009": r"earnings for the third quarter 2009 are expected to be higher than in the second quarter 2009\."}
INTERIMS = [{"quarter": q, "published": pub(sid), "source": sid, "quote": sentence(PINT[q], WORDS[q])} for q, sid, _ in INTERIM_SPEC]

# ══════════════════════════════════════════════════════════════════
# 5. History vintages: the ten fiscal years to the latest one, each year from the latest filing that reports it
# ══════════════════════════════════════════════════════════════════
latest10k = lambda y, v: max(k for k in FIVE if k <= v and y in FIVE[k])


def eps_of(y, v):
    if y in EX_EPS:
        return EX_EPS[y]
    k = max(k for k, yy in EPS if yy == y and k <= v)
    return EPS[(k, y)], K[k]


def shares_of(y, v):
    if y in SH:
        return SH[y]
    k = max(k for k, yy in (x for x in SH if isinstance(x, tuple)) if yy == y and k <= v)
    return SH[(k, y)], K[k]


COMMODITY = {2006: "Chevron is primarily in a commodities business with a history of price volatility. The single largest variable that affects the company’s results of operations is crude oil prices.",
             2007: "Chevron is primarily in a commodities business with a history of price volatility. The single largest variable that affects the company’s results of operations is crude-oil prices.",
             2008: "Chevron is primarily in a commodities business with a history of price volatility. The single largest variable that affects the company’s results of operations is the price of crude oil, which can be influenced by general economic conditions and geopolitical risk."}
GHG = "Regulation of greenhouse gas emissions could increase Chevron’s operational costs and reduce demand for Chevron’s products."
OUTLOOK = {2006: ("2.6", 2667), 2007: ("2.65", 2619), 2008: ("2.63", 2530)}
VINTAGES, GUIDES = [], []
for v in (2006, 2007, 2008):
    p, yrs = P10K[v], range(v - 9, v + 1)
    e = {y: eps_of(y, v) for y in yrs}
    r = {y: (FIVE[latest10k(y, v)][y]["rev"], K[latest10k(y, v)]) for y in yrs}
    s = {y: shares_of(y, v) for y in yrs if y >= 1998}      # no filing gives 1997's combined diluted shares
    inc, pre = FIVE[v][v]["rev"], FIVE[v][v]["pretax"]
    tax = row(p, r"INCOME TAX EXPENSE", 5, SUM)[0]
    ocf = row(p, r"NET CASH PROVIDED BY OPERATING ACTIVITIES", 3)[0]
    cap = -row(p, r"Capital expenditures", 3, nth=0)[0]
    paid = -row(p, r"Cash dividends – common stock", 3)[0]
    bb = -row(p, r"Net purchases of treasury shares", 3)[0]
    oe = row(p, r"Total", 3, [r"(?i)^Selected Operating Data|^2006 \| 2005 \| 2004$", r"^Net Oil-Equivalent Production( Including Other Produced Volumes)? \(MBOEPD\)\d,\d"])
    seg = {}
    for name in ("Upstream", "Downstream", "Chemicals"):
        a, b, _ = row(p, f"Total {name}", 3, r"^Segment Sales and Other Operating Revenues Operating segment sales")
        seg[name] = [name, a / 1000, pct(b, a)]
    comp = quote(p, "Strong competition exists in all sectors of the petroleum and petrochemical industries")
    biz = sentence(p, r"manages its investments in subsidiaries and affiliates and provides administrative, financial, management and technology support to U\.S\. and (foreign|international) subsidiaries that engage in fully integrated petroleum operations, chemicals operations, mining operations( of coal and other minerals)?, power generation and energy services")
    lvl, was = OUTLOOK[v]
    out = quote(p, f"The company estimates that its average worldwide oil-equivalent production in {v + 1} will be approximately {lvl} million barrels per day.")
    assert oe[0] == was, (v, oe)
    adj = "; ".join(f"{y} ${EX_EPS[y][0]:.2f} ({'FY2001 10-K' if EX_EPS[y][1] == 'CV2' else 'Q4 2002 release'})" for y in sorted(EX_EPS))
    note = ("diluted EPS from continuing operations before extraordinary items and the cumulative effect of accounting changes, each year from "
            "the latest filing that reports it, Chevron and Texaco combined before the 2001 merger (a pooling of interests); the company's earnings per share excluding special items and merger effects "
            f"(its 'operating earnings') replace it where a filing publishes them, before the 2004 split: {adj}; "
            + ("1998 stays at its GAAP $1.75 before the split (FY2002 10-K): the 8-K of 2001-11-19 gives its earnings excluding special charges in "
               "dollars only ($2,788M against $1,917M), and nothing is derived; " if v < 2008 else "")
            + "2004 stays GAAP: the Q4 2005 release gives its net special-item gains ($1.2 billion, $0.54 a share) but no EPS without them; no year is excluded "
              "(2002's special items and merger effects, $3,334M, exceed its $1,132M net income, but the company's own figure without them is published)")
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d in (e, r, s) for x in d.values()} | {"CV32"}, key=lambda t: -int(t[2:])))),
        "company": "Chevron Corporation", "exchange": "NYSE", "fy_label": f"FY{v % 100:02d}",
        "why": (f"Chevron '{biz}'; '{quote(p, 'Chevron is exposed to the effects of changing commodity prices.')}' '{quote(p, COMMODITY[v])}'; "
                f"'{comp}'; and among its risk factors '{quote(p, GHG)}' (its own FY{v} 10-K): earnings that move with the commodity cycle, by the "
                "company's own account; no disruption theme is live for an oil and gas producer, so the greenhouse-gas wording stays here"),
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "eps_published": {str(y): pub(x[1]) for y, x in e.items()},
        "revenue_usd_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "shares_published": {str(y): pub(x[1]) for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / inc * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{v % 100:02d} income before income taxes ${pre:,.0f}M / total revenues and other income ${inc:,.0f}M (FY{v} 10-K)",
        "prev_fy_sales_growth": pct(FIVE[v][v - 1]["rev"], inc), "prev_fy_production_pct": pct(oe[1], oe[0]),
        "prev_fy_production_note": f"{oe[0]:,.0f} thousand barrels a day vs {oe[1]:,.0f}, FY{v} 10-K",
        "tax_rate": round(tax / pre, 4),
        "tax_note": f"FY{v % 100:02d} effective rate: income tax expense ${tax:,.0f}M / income before income taxes ${pre:,.0f}M (FY{v} 10-K)",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": f"FY{v % 100:02d}",
        "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditures ${cap:,.0f}M",
        "cash_return_text": f"${bb:,.0f}M of net purchases of treasury shares and ${paid:,.0f}M of dividends paid in FY{v % 100:02d}",
        "business_line": "Upstream, Downstream and Chemicals", "normalization": note,
        "groups": list(seg.values()),
        "groups_basis": f"FY{v % 100:02d} segment sales and other operating revenues, intersegment sales included (FY{v} 10-K; all other not shown)"})
    GUIDES.append({"fy": v + 1, "published": pub(K[v]), "source": K[v], "doc": f"FY{v} 10-K", "production_quote": out,
                   "note": f"a level, against {v}'s {was:,} thousand barrels a day"})

# ── dividends: each rate from the first filing that states it; a vintage carries the fourth-quarter rate of its quarterly table ──
q2 = row(PREL["Q2 2007"], r"Dividends", 4, r"(?i)^PER.SHARE OF COMMON STOCK")
q407 = row(PREL["Q4 2007"], r"Dividends", 4, r"(?i)^PER.SHARE OF COMMON STOCK")
h06 = row(P10K[2006], r"CASH DIVIDENDS PER SHARE", 5, SUM)
assert (q2[0], q407[1], h06[0]) == (0.58, 0.52, 2.01)
D1 = sentence(P10Q["CV17"], r"In April 2008, the company increased its quarterly dividend by 12\.1 percent to 65 cents per share\.")
D2 = sentence(P10Q["CV29"], r"In July 2009, the company declared a quarterly dividend of 68 cents per common share payable in September 2009\.")
DIVIDENDS = [{"published": pub("CV10"), "source": "CV10", "quarterly": 0.58, "note": "$0.58 a share in the second quarter of 2007 (Q2 2007 release)"},
             {"published": pub("CV17"), "source": "CV17", "quarterly": 0.65, "note": f"'{D1}' (Q1 2008 10-Q)"},
             {"published": pub("CV29"), "source": "CV29", "quarterly": 0.68, "note": f"'{D2}' (Q2 2009 10-Q)"}]
quarterly_rate = {2006: 0.52, 2007: 0.58, 2008: 0.65}      # the fourth quarter's dividend of each 10-K's quarterly table
for v, h in zip((2006, 2007, 2008), VINTAGES):
    t = [l for l in text(P10K[v]).split("\n") if re.match(r"(?i)^dividends( per share)?\b.*\|", l) and len(cells(l)) == 8]
    assert t and cells(t[0])[0] == quarterly_rate[v], (v, t)
    quote(P10K[v], t[0])
    h["dividend_annual"] = round(quarterly_rate[v] * 4, 2)
    h["dividend_note"] = f"${quarterly_rate[v]:.2f} in the fourth quarter of {v} (FY{v} 10-K's quarterly table)"

# ══════════════════════════════════════════════════════════════════
# 6. Rule T: the annual changes the filings public on 2008-01-04 report, each from the latest filing that reports both years
# ══════════════════════════════════════════════════════════════════
VOL = {}                  # filing year -> {year: (oil-equivalent production, refined product sales, refinery input)}, thousand barrels a day


def opdata(y, p, lo):
    """(US liquids, intl liquids, US gas, intl gas, other produced) of a 10-K that states no oil-equivalent total"""
    liq = [row(p, r"Net Crude (Oil )?and Natural Gas Liquids Production \(MBPD\)", 3, lo, nth=k) for k in (0, 1)]
    gas = [row(p, r"Net Natural Gas Production \(MMCFPD\)1?", 3, lo, nth=k) for k in (0, 1)]
    oth = row(p, r"Other Produced Volumes \(MBPD\)\d", 3, lo)
    return [round(liq[0][i] + liq[1][i] + (gas[0][i] + gas[1][i]) / 6 + oth[i], 1) for i in range(3)]


SEL = r"^SELECTED OPERATING DATA"
for y in (2001, 2002, 2003):
    p = P10K[y]
    oe = opdata(y, p, SEL)
    ref = [row(p, r"Refinery Input \(MBPD\)", 3, SEL, nth=k) for k in (0, 1)]
    pps = row(p, r"Total Worldwide", 3, r"^Refined Products Sales Volumes")
    VOL[y] = {yy: (oe[i], pps[i], ref[0][i] + ref[1][i]) for i, yy in enumerate(range(y, y - 3, -1))}
for y in (2004, 2005, 2006):
    p = P10K[y]
    lo = [r"^2006 \| 2005 \| 2004$", r"^U\.S\. Upstream3"] if y == 2006 else SEL
    lo = lo if isinstance(lo, list) else [lo]
    oe = row(p, r"Total", 3, lo + [r"^Net Oil-Equivalent Production Including Other Produced Volumes"])
    ref = [row(p, r"Refinery Input \(MBPD\)\d?", 3, lo, nth=k) for k in (0, 1)]
    pps = row(p, r"Total Worldwide\d?", 3, r"^Refined Products Sales Volumes")
    VOL[y] = {yy: (oe[i], pps[i], ref[0][i] + ref[1][i]) for i, yy in enumerate(range(y, y - 3, -1))}
# 1998 and 1999 on the combined basis, from the 8-K of 2001-11-19 (columns 2000, 1999, 1998)
C = {}
for lab, k in (("Net Crude Oil and Natural Gas Liquids Production (MBPD)          667       712       758", "l1"),
               ("Net Natural Gas Production (MMCFPD)                            2,910     3,145     3,474", "g1"),
               ("Net Crude Oil and Natural Gas Liquids Production (MBPD)        1,330     1,337     1,312", "l2"),
               ("Net Natural Gas Production (MMCFPD)                            1,556     1,512     1,326", "g2"),
               ("Other Produced Volumes (MBPD)(2)                                 123        96        95", "o"),
               ("Gasoline Sales (MBPD)                                          1,320     1,266     1,090", "s1"),
               ("Other Refined Products Sales (MBPD)                            1,347     1,357     1,342", "s2"),
               ("Refined Products Sales (MBPD)                                  2,521     2,621     2,487", "s3"),
               ("Refinery Input (MBPD)                                          1,467     1,626     1,567", "r1"),
               ("Refinery Input (MBPD)                                          1,209     1,289     1,307", "r2")):
    C[k] = [num(x) for x in re.split(r"\s{2,}", quote(COMBINED, lab))[1:]]
VOL[2000] = {yy: (round(C["l1"][i] + C["l2"][i] + (C["g1"][i] + C["g2"][i]) / 6 + C["o"][i], 1), C["s1"][i] + C["s2"][i] + C["s3"][i],
                  C["r1"][i] + C["r2"][i]) for i, yy in ((1, 1999), (2, 1998))}
SID = {**K, 2000: "CV1"}
KEYS = ("production", "product_sales", "refinery")
RT = {k: {"unit": 1, "lower_is_better": False, "raw": {}, "values": {}, "sources": {}} for k in KEYS + ("revenue",)}
RT["pretax_margin"] = {"unit": 10, "lower_is_better": False, "raw": {}, "values": {}, "sources": {}}
for y in range(1998, 2007):
    kv = [k for k in VOL if y in VOL[k] and y - 1 in VOL[k]]
    if kv:                                  # no filing gives 1997's combined volumes: the volume changes start with 1999
        k = max(kv)
        for i, key in enumerate(KEYS):
            a, b = VOL[k][y - 1][i], VOL[k][y][i]
            RT[key]["raw"][str(y)], RT[key]["values"][str(y)], RT[key]["sources"][str(y)] = [a, b], pct(a, b, 2), SID[k]
    k = max(k for k in FIVE if k <= 2006 and y in FIVE[k] and y - 1 in FIVE[k])
    a, b = FIVE[k][y - 1], FIVE[k][y]
    RT["revenue"]["raw"][str(y)], RT["revenue"]["values"][str(y)] = [a["rev"], b["rev"]], pct(a["rev"], b["rev"], 2)
    RT["pretax_margin"]["raw"][str(y)] = [a["rev"], b["rev"], a["pretax"], b["pretax"]]
    RT["pretax_margin"]["values"][str(y)] = round((b["pretax"] / b["rev"] - a["pretax"] / a["rev"]) * 10000, 1)
    RT["revenue"]["sources"][str(y)] = RT["pretax_margin"]["sources"][str(y)] = K[k]
for k, t in RT.items():
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}

FACTS = {
    "_doc": ("Point-in-time fact sheet for CVX retrospectives (retro/build_cvx.py), generated by retro/generators/cvx/gen_cvx.py from Chevron's "
             "own filings (CIK 93410; retro/README.md, 'CVX'). Every value is tied to a source and becomes visible only on or after that source's "
             "'published' date ('filed' keeps the acceptance time, US Eastern; a filing accepted after the 16:00 ET close is dated the next trading "
             "day). Per-share facts published before the two-for-one split effective 2004-09-13 stay as published; the builder puts them on the "
             "AS_OF share basis ('eps_published', 'shares_published'). A print's growth rates and margin are derived from the raw figures of its "
             "own release ('raw'). 'interim_updates' holds the company's words on a quarter's earnings before its release, text only. rule_t holds "
             "the annual values behind the engine's signal thresholds. Extend the generator, never this file by hand."),
    "ticker": "CVX",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "interim_updates": INTERIMS, "dividends": DIVIDENDS,
    "events": [], "company_names": [],
    "splits": [{"published": pub("CV6"), "source": "CV6", "effective": "2004-09-13", "ratio": 2,
                "note": quote(SPLIT8K, "a two-for-one stock split of the company’s common stock") + ", in the form of a 100 percent stock dividend; "
                        "split-adjusted trading from September 13, 2004 (Yahoo's split date)"}],
    "rule_t": {"_doc": ("Rule T values behind the engine's signal thresholds (retro/README.md, 'CVX'): the decade of the FY2006 10-K, the vintage "
                        "public on 2008-01-04, is 1997-2006. Each change comes from the latest filing published by then that reports both years on "
                        "one basis: revenue and pre-tax income for 1998-2006 from the five-year summaries, volumes for 1999-2006 (no filing gives "
                        "1997's volumes for Chevron and Texaco combined; 1998 and 1999 are in the 8-K of 2001-11-19). Where a filing states no oil-equivalent total "
                        "(1998-2003) it is liquids plus gas at 6,000 cubic feet a barrel plus other produced volumes."), **RT},
}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("CVX.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(VINTAGES)} vintages, {len(SOURCES)} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_cvx.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
