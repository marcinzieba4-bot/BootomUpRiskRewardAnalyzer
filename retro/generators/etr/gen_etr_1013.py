#!/usr/bin/env python3
"""Extend retro/facts/ETR.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2009 sheet (gen_etr.py; retro/README.md, "ETR", "ETR 2010-2013"): every raw figure from its own row by label,
every growth rate, margin and margin change computed, every quoted sentence asserted present in its own filing, and a verbatim checklist
written. Run (the downloads, CIK 65984):

    python3 retro/tools/edgar.py index 65984 <dir>
    python3 retro/tools/edgar.py fetch 65984 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 8-K 8-K/A
    python3 -I retro/generators/etr/gen_etr_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/ETR.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_etr_1013.json

--facts-in is the 2008-2009 sheet (default: retro/facts/ETR.json, which must then hold no fact published in 2010 or later; the generator
refuses a sheet that already holds one). What it appends: four history vintages (the FY2009-FY2012 10-Ks, each the ten fiscal years to the
latest one; a year a new 10-K no longer reports is carried from the FY2008 vintage, as published there); the sixteen earnings releases of
Q4 2009 to Q3 2013 (each a print, the Q4 ones with their full year until the 10-K); every EPS guide of the range with its basis; the $0.83
dividend; and, for the vintages from the FY2011 10-K, the reading of the CLOUD theme on the 10-K's own words. Extending it (2014 on): a
gen_etr_1417.py that reads this sheet, asserts every fact to 2013 unchanged and appends (the same pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/etr -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2009 fact sheet to extend (default retro/facts/ETR.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/ETR.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_etr_1013.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 65984
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "ETR.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
OLD_TEXT = json.dumps(old, sort_keys=True)


def _dates(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "published":
                yield v
            else:
                yield from _dates(v)
    elif isinstance(o, list):
        for v in o:
            yield from _dates(v)


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2010 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT_ID = max(int(k[2:]) for k in SOURCES) + 1          # ET34 on


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def sent(p, start):
    """The sentence of the filing that begins with `start` (a decimal point does not end it), quoted."""
    t = norm(" ".join(lines(p)))
    if start.endswith("."):                  # a whole sentence given
        return quote(p, start)
    m = re.search(re.escape(start) + r"(?:[^.]|\.(?=\d))*\.", t)
    assert m, (p, start)
    return quote(p, m.group(0))


def absent(p, word):
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


def find(p, exact, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x == exact][nth]


def row(p, labels, start=0, cols=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels` (exact), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0] in labels and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip() and not re.fullmatch(r"\([a-z0-9]\)", c.strip())]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


def source(acc, p, title, supports):
    global NEXT_ID
    sid = f"ET{NEXT_ID}"
    NEXT_ID += 1
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return sid


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
pct2 = lambda a, b: round((b / a - 1) * 100, 2)
COMPANY = "Entergy Corporation"


# ── the 10-Ks: Item 6's five-year comparison, the three-year consolidated statements, the segment revenues ────────────────────────────
TENK = {2009: "0000065984-10-000035", 2010: "0000065984-11-000033", 2011: "0000065984-12-000067", 2012: "0000065984-13-000050"}
TK, TENK_ID = {}, {}
for fy, acc in TENK.items():
    p = path(acc, "10-K__a10-k.rows.txt")
    TENK_ID[fy] = source(acc, p, f"Entergy Corporation FY{fy} Form 10-K",
                         f"FY{fy} annual report (combined filing with the System's utility operating companies): Entergy Corporation's "
                         f"selected financial data, consolidated statements of income and cash flows, segment information and Item 1")
    TK[fy] = p
# the 10-K/A of 2010-02-26 furnishes the XBRL exhibits only: no figure the models read changes, so it is no vintage
PKA = path("0000065984-10-000041", "10-K_A__a00510.rows.txt")
KA_NOTE = sent(PKA, "Entergy Corporation is filing this Amendment No. 1")


def selected(fy):
    """Entergy Corporation's five-year comparison: {year: {rev_k, eps, gwh}}."""
    p = TK[fy]
    s = next(i for i in range(len(lines(p)) - 2) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1] == "SELECTED FINANCIAL DATA - FIVE-YEAR COMPARISON")
    yrs = [int(re.match(r"\d{4}", c.strip()).group()) for c in lines(p)[s + 2].split("|")]
    assert yrs == list(range(fy, fy - 5, -1)), (p, yrs)
    CHECK.setdefault(p, []).append(lines(p)[s + 2])
    rev = row(p, "Operating revenues", s, 5)
    dil = row(p, "Diluted", s, 5)
    end = next(i for i in range(s, len(lines(p))) if "PUBLIC ACCOUNTING FIRM" in lines(p)[i])
    rt = [i for i in range(s, end) if lines(p)[i].startswith("Total retail |")]
    assert len(rt) == 2, (fy, rt)
    gwh = row(p, "Total retail", rt[1], 5)          # the first 'Total retail' row is dollars, the second GWh
    return {y: {"rev_k": rev[k], "eps": dil[k], "gwh": gwh[k]} for k, y in enumerate(yrs)}


def statements(fy):
    """Entergy Corporation's consolidated statements of income: {year: {rev_k, opinc_k, pretax_k, tax_k, shares_dil}}."""
    p = TK[fy]
    yrs = [fy, fy - 1, fy - 2]
    s = next(i for i in range(len(lines(p)) - 3) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1] in ("CONSOLIDATED STATEMENTS OF INCOME", "CONSOLIDATED INCOME STATEMENTS"))
    hdr = next(i for i in range(s, s + 6) if lines(p)[i].replace(" ", "") == f"{fy}|{fy - 1}|{fy - 2}")
    CHECK.setdefault(p, []).append(lines(p)[hdr])
    rev = row(p, "TOTAL", hdr, 3)
    opi = row(p, "OPERATING INCOME", s, 3)
    pti = row(p, "INCOME BEFORE INCOME TAXES", s, 3)
    tax = row(p, "Income taxes", s, 3)
    sh = row(p, "Diluted average number of common shares outstanding", s, 3)
    return {y: {"rev_k": rev[k], "opinc_k": opi[k], "pretax_k": pti[k], "tax_k": tax[k], "shares_dil": sh[k]} for k, y in enumerate(yrs)}


def en_price(fy):
    """The merchant nuclear fleet's average realized price (revenue) per MWh as the 10-K's MD&A prints it, {year: $}: the FY2009 10-K's
    Non-Utility Nuclear table, the FY2010 10-K's table for Entergy Wholesale Commodities' nuclear plants, and from the FY2011 10-K the row
    under 'Entergy Wholesale Commodities Nuclear Fleet' (the row above it covers every EWC plant, non-nuclear ones included)."""
    p = TK[fy]
    L = lines(p)
    lab = ("Average realized price per MWh |", "Average realized revenue per MWh |")
    fleet = [i for i, x in enumerate(L) if x == "Entergy Wholesale Commodities Nuclear Fleet"]
    i0 = fleet[0] if fleet else 0
    i = next(k for k in range(i0, len(L)) if L[k].startswith(lab))
    hdr = next(L[k] for k in range(i - 1, i - 8, -1) if re.fullmatch(r"\d{4} \| \d{4}", L[k]))
    yrs = [int(c) for c in hdr.split(" | ")]
    vals = row(p, L[i].split(" |")[0], i, 2)
    CHECK.setdefault(p, []).append(hdr)
    return dict(zip(yrs, vals))


def segments(fy):
    """Operating revenues by segment {year: (utility, merchant, consolidated)}: Item 1's operating information for FY2009 (Utility,
    Non-Utility Nuclear), the business segment note from the FY2010 10-K (Utility, Entergy Wholesale Commodities, All Other,
    Eliminations, Consolidated)."""
    p = TK[fy]
    L = lines(p)
    out = {}
    if fy == 2009:
        i = find(p, "Utility (a) | Non-UtilityNuclear | Entergy Consolidated (a)")
        CHECK.setdefault(p, []).append(L[i])
        for y in (fy, fy - 1):
            out[y] = tuple(row(p, "Operating revenues", find(p, str(y), i), 3))
        return out, ("Utility", "Non-Utility Nuclear")
    for y in (fy, fy - 1):
        k = next(i for i, x in enumerate(L) if x == f"{y} | Utility | Entergy Wholesale Commodities* | All Other | Eliminations | Consolidated")
        CHECK.setdefault(p, []).append(L[k])
        u, e, a, el, c = row(p, "Operating revenues", k, 5)
        assert round(u + e + a + el, 0) == round(c, 0), (fy, y)
        out[y] = (u, e, c)
    return out, ("Utility", "Entergy Wholesale Commodities")


def cashflow(fy):
    p = TK[fy]
    s = next(i for i in range(len(lines(p)) - 2) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1].upper().startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS"))
    ocf = row(p, "Net cash flow provided by operating activities", s, 3)[0]
    capex = row(p, "Construction/capital expenditures", s, 3)[0]
    afudc = row(p, "Allowance for equity funds used during construction", s + 20, 3)[0]
    fuel = row(p, "Nuclear fuel purchases", s, 3)[0]
    buy = row(p, "Repurchase of common stock", s, 3)[0]
    k = next(i for i in range(s, s + 120) if lines(p)[i] == "Dividends paid:")
    div = row(p, "Common stock", k, 3)[0]
    cash = row(p, "Cash and cash equivalents at end of period", s, 3)[0]
    return {"ocf": ocf, "capex": capex, "afudc": afudc, "fuel": fuel, "buy": buy, "div": div, "cash": cash}


SEL = {fy: selected(fy) for fy in TENK}
STM = {fy: statements(fy) for fy in TENK}
PRICE = {fy: en_price(fy) for fy in TENK}
if os.environ.get("ETR_DEBUG"):
    for fy in TENK:
        print("SEL", fy, SEL[fy]); print("STM", fy, STM[fy]); print("PRICE", fy, PRICE[fy])


# ── the earnings releases ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def last(vals):
    return vals[-1]


def stmt(p, period):
    """The consolidated column of the release's 'Consolidating Income Statement' for `period`: revenue, operating income, pre-tax income,
    income taxes (thousands), diluted EPS, diluted shares."""
    L = lines(p)
    i = next(k for k in range(len(L) - 1) if L[k] == "Consolidating Income Statement" and L[k + 1] == period)
    CHECK.setdefault(p, []).append(period)
    j = next(k for k in range(i + 2, len(L)) if L[k].startswith(("Consolidating Income Statement", "Consolidating Balance Sheet",
                                                                   "Entergy Corporation", "*Totals may not foot")))
    blk = L[i:j]
    rev = last(row(p, "Total", i, stop=j))
    if any(x.startswith(("OPERATING INCOME |", "OPERATING INCOME (LOSS) |")) for x in blk):
        opi = last(row(p, ["OPERATING INCOME", "OPERATING INCOME (LOSS)"], i, stop=j))
    else:       # the conversion put the figures on the line above a bare 'OPERATING INCOME' label (asserted: revenues less expenses)
        k = i + blk.index("OPERATING INCOME")
        CHECK.setdefault(p, []).append(L[k - 1])
        opi = last([num(c) for c in L[k - 1].split("|") if c.strip()])
        tot = [x for x in blk if x.startswith("Total |")]
        assert abs(num(tot[0].split("|")[-1]) - num(tot[1].split("|")[-1]) - opi) < 1.5, (p, period)
    pti = last(row(p, ["BEFORE INCOME TAXES", "INCOME BEFORE INCOME TAXES", "INCOME (LOSS) BEFORE INCOME TAXES"], i, stop=j))
    tax = last(row(p, ["Income taxes", "Income taxes (benefit)"], i, stop=j))
    dil = [x for x in blk if x.startswith("DILUTED |")]
    eps = num(dil[0].split("|")[-1])
    sh = [num(x.split("|")[1]) for x in dil if len(x.split("|")) == 2]
    assert len(sh) == 1, (p, period, dil)
    CHECK.setdefault(p, []).extend([dil[0], [x for x in dil if len(x.split("|")) == 2][0]])
    return {"rev_k": rev, "opinc_k": opi, "pretax_k": pti, "tax_k": tax, "eps_cont": eps, "shares": sh[0]}


def special_items(p):
    """The special items appendix (per share): [(name, quarter, year-ago quarter[, year to date, year-ago year to date])]."""
    L = lines(p)
    i = [k for k, x in enumerate(L) if re.match(r"Appendix [AB]-[23]: Special Items \(shown as positive", x)][0]
    j = next(k for k in range(i + 1, len(L)) if L[k].startswith("(U.S. $ in millions)"))
    out = []
    for x in L[i:j]:
        c = [y.strip() for y in x.split("|")]
        if len(c) >= 4 and not c[0].startswith(("Total", "20", "(Per share", "Consolidated Special", "Subtotal")) and \
                c[0] not in ("Fourth Quarter", "Third Quarter", "Second Quarter", "First Quarter"):
            v = [num(y) for y in c[1:]]
            if any(v):
                out.append((re.sub(r"\s*\([a-z]{1,2}\)$", "", c[0]), v))
                CHECK.setdefault(p, []).append(x)
    return out


# items the company lists as special that are a business's own recurring results or costs (the 2008-2009 reading, kept): the spin-off
# dis-synergies, operating expenses incurred at Entergy Nuclear each quarter. From the Q1 2010 release the company lists them inside
# 'Non-utility nuclear spin-off expenses' (the release's footnote: 'Includes spin-off dis-synergies and ...'), so that item, in a release
# from Q1 2010 on, also removes a recurring cost; in the Q4 2009 release the same name is the outside-services expenses only (the
# dis-synergies are listed apart), a one-off
RECURRING = {"Non-utility nuclear spin-off dis-synergies": "the spin-off dis-synergies, operating expenses incurred at Entergy Nuclear in "
                                                          "every quarter (the 2008-2009 reading)"}
COMBINED = "Non-utility nuclear spin-off expenses"
COMBINED_FROM = "2010-04-29"              # the Q1 2010 release, the first whose spin-off expenses include the dis-synergies
COMBINED_WHY = ("in this release the spin-off expenses include the spin-off dis-synergies (the Q1 2010 release's footnote: 'Includes "
                "spin-off dis-synergies and previously contracted expenses for outside services to pursue the spin-off in both periods and "
                "the charge in connection with the business unwind in 2010.'), operating expenses incurred at Entergy Nuclear in every "
                "quarter (the 2008-2009 reading)")
ONE_OFF_WHY = {"Non-utility nuclear spin-off expenses": "outside services for the planned spin-off (a transaction's costs)",
               "Dilution effect – unsuccessful remarketing": "the 2008 dilution effect of the unsuccessful remarketing of the equity units "
                                                             "(a financing event)",
               "Transmission business spin-merge expenses": "the costs of the proposed spin-off and merger of the transmission business "
                                                            "with ITC (a pending transaction's costs)",
               "Vermont Yankee asset impairment": "the impairment of the Vermont Yankee plant",
               "VY asset impairments / related charges": "the Vermont Yankee impairments and related charges",
               "HCM implementation expenses": "the implementation of the human capital management program (a listed restructuring)"}


def recurring(name, pub):
    if name in RECURRING:
        return RECURRING[name]
    if name == COMBINED and pub >= COMBINED_FROM:
        return COMBINED_WHY
    assert name in ONE_OFF_WHY, ("a special item the generator has no reading for", name)
    return None


Q_END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
# (quarter, accession, exhibit, next print)
RELEASES = [((2009, 4), "0000065984-10-000023", "EX-99.1__a00210991.rows.txt", "Q1 2010 print (late April)"),
            ((2010, 1), "0000065984-10-000088", "EX-99.1__a02310991.rows.txt", "Q2 2010 print (late July or early August)"),
            ((2010, 2), "0000065984-10-000129", "EX-99.1__a03810991.rows.txt", "Q3 2010 print (late October)"),
            ((2010, 3), "0000065984-10-000210", "EX-99.1__a07810991.rows.txt", "Q4 2010 print (late January or early February)"),
            ((2010, 4), "0000065984-11-000025", "EX-99.1__a00311991.rows.txt", "Q1 2011 print (late April)"),
            ((2011, 1), "0000065984-11-000075", "EX-99.1__a02311991.rows.txt", "Q2 2011 print (late July or early August)"),
            ((2011, 2), "0000065984-11-000119", "EX-99.1__a03911991.rows.txt", "Q3 2011 print (late October or early November)"),
            ((2011, 3), "0000065984-11-000173", "EX-99.1__a06011991.rows.txt", "Q4 2011 print (late January or early February)"),
            ((2011, 4), "0000065984-12-000037", "EX-99__a01012991.rows.txt", "Q1 2012 print (late April)"),
            ((2012, 1), "0000065984-12-000094", "EX-99.1__a02312991.rows.txt", "Q2 2012 print (late July or early August)"),
            ((2012, 2), "0000065984-12-000150", "EX-99.1__a03912991.rows.txt", "Q3 2012 print (late October or early November)"),
            ((2012, 3), "0000065984-12-000209", "EX-99.1__a05412991.rows.txt", "Q4 2012 print (late January or early February)"),
            ((2012, 4), "0000065984-13-000043", "EX-99.1__a00313991.rows.txt", "Q1 2013 print (late April)"),
            ((2013, 1), "0000065984-13-000075", "EX-99.1__a01413991.rows.txt", "Q2 2013 print (late July or early August)"),
            ((2013, 2), "0000065984-13-000178", "EX-99.1__a05113991.rows.txt", "Q3 2013 print (late October or early November)"),
            ((2013, 3), "0000065984-13-000215", "EX-99.1__a06213991.rows.txt", "Q4 2013 print (late January or early February)")]
REL_ID, REL_P = {}, {}
for (fy, q), acc, ex, nxt in RELEASES:
    p = path(acc, ex)
    REL_P[acc] = p
    REL_ID[acc] = source(acc, p, f"Entergy Q{q} {fy} earnings release (8-K, Items 2.02 and 7.01, exhibit 99.1)",
                         f"Q{q} {fy}: the consolidating income statements, Table 2's as-reported and operational earnings by business, the "
                         f"special items appendix, the Utility's GWh billed and the merchant nuclear fleet's average realized price")


def biz_rows(p):
    """Table 2's as-reported earnings by business, as printed: [(name, quarter, year-ago quarter)]."""
    L = lines(p)
    i = next(k for k, x in enumerate(L) if x.startswith("Table 2: Consolidated Earnings"))
    a = find(p, "As-Reported", i)
    e = next(k for k in range(a, a + 10) if L[k].startswith("Consolidated As-Reported Earnings |"))
    out = []
    for x in L[a + 1:e]:
        c = [y.strip() for y in x.split("|")]
        out.append((c[0], num(c[1]), num(c[2])))
        CHECK.setdefault(p, []).append(x)
    return out


def nuclear_price(p):
    """The merchant nuclear fleet's average realized price (revenue) per MWh: the only such row of Table 5 to Q3 2010 (Entergy Nuclear);
    from Q4 2010 the row under 'EWC Nuclear Fleet' (the row above it covers every EWC plant)."""
    L = lines(p)
    fleet = [k for k, x in enumerate(L) if x == "EWC Nuclear Fleet"]
    i0 = fleet[0] if fleet else 0
    lab = ("Average realized price per MWh | $", "Average realized revenue per MWh | $")     # a table row, not a definition
    k = next(k for k in range(i0, len(L)) if L[k].startswith(lab))
    if not fleet:
        assert sum(x.startswith(lab) for x in L) == 1, p
    x = L[k]
    CHECK.setdefault(p, []).append(x)
    v = [num(c) for c in x.split("|")[1:] if c.strip()]
    label = ("Entergy Wholesale Commodities' nuclear fleet average realized " + ("revenue" if "revenue" in x else "price") + " per MWh"
             if fleet else "Entergy Nuclear average realized price per MWh")
    return v, label


PRINTS = []
for (fy, q), acc, ex, nxt in RELEASES:
    p = REL_P[acc]
    sid = REL_ID[acc]
    pub = SOURCES[sid]["published"]
    label = f"Q{q} {fy}"
    cur = stmt(p, f"Three Months Ended {Q_END[q]}, {fy}")
    ago = stmt(p, f"Three Months Ended {Q_END[q]}, {fy - 1}")
    ar = row(p, "Consolidated As-Reported Earnings", 0)
    op = row(p, "Consolidated Operational Earnings", 0)
    biz = biz_rows(p)
    gwh = row(p, "Total Retail Sales", 0)
    prc, plabel = nuclear_price(p)
    sp = special_items(p)
    rec = sorted({n for n, v in sp if recurring(n, pub) and (v[0] or v[1])})
    one = sorted({n for n, v in sp if not recurring(n, pub) and (v[0] or v[1])})
    operational = not rec
    eps_q, eps_p = (op[0], op[1]) if operational else (cur["eps_cont"], ago["eps_cont"])
    assert ar[0] == cur["eps_cont"], (label, ar, cur)
    assert round(sum(b[1] for b in biz), 2) == ar[0] and round(sum(b[2] for b in biz), 2) == ar[1], (label, biz, ar)
    rel_time = published(acc)[1]
    m, m0 = cur["opinc_k"] / cur["rev_k"] * 100, ago["opinc_k"] / ago["rev_k"] * 100
    pr = {"quarter": label, "fy": fy, "q": q, "published": pub, "filed": rel_time,
          "release_time": "before the open" if "before the open" in rel_time else rel_time.split("(")[1].rstrip(")"),
          "release": pub, "source": sid,
          "raw": {"rev_m": round(cur["rev_k"] / 1000, 3), "rev_prior_m": round(ago["rev_k"] / 1000, 3),
                  "opinc_m": round(cur["opinc_k"] / 1000, 3), "opinc_prior_m": round(ago["opinc_k"] / 1000, 3),
                  "gwh": gwh[0], "gwh_prior": gwh[1], "price": prc[0], "price_prior": prc[1],
                  "biz": [list(b) for b in biz], "price_label": plabel},
          "sales_b": round(cur["rev_k"] / 1e6, 3), "sales_pct": pct(ago["rev_k"], cur["rev_k"]),
          "kwh_pct": pct(gwh[1], gwh[0]), "seg_pct": pct(prc[1], prc[0]),
          "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eps_q, "eps_q_prior": eps_p, "eps_pct": pct(eps_p, eps_q),
          "eps_basis": "operational" if operational else "as-reported",
          "eps_gaap": cur["eps_cont"], "eps_gaap_prior": ago["eps_cont"], "eps_op": op[0], "eps_op_prior": op[1],
          "special_items": [[n, v[0], v[1]] for n, v in sp if v[0] or v[1]],
          "recurring_items": rec,
          "diluted_shares_m": round(cur["shares"] / 1e6, 1), "next_print": nxt}
    if operational:
        pr["eps_note"] = (f"operational EPS ${op[0]:.2f} vs ${op[1]:.2f}, the company's figure excluding only its special items "
                          + (f"({'; '.join(f'{n}: {ONE_OFF_WHY[n]}' for n in one)}: one-offs)" if one else "(none in either quarter)")
                          + f"; diluted EPS as reported ${cur['eps_cont']:.2f} vs ${ago['eps_cont']:.2f}")
    else:
        pr["eps_note"] = (f"diluted EPS as reported ${cur['eps_cont']:.2f} vs ${ago['eps_cont']:.2f}; the release's operational "
                          f"${op[0]:.2f} vs ${op[1]:.2f} also removes {', '.join(rec)} (" + "; ".join(recurring(n, pub) for n in rec)
                          + "), so the as-reported figure stands")
    PRINTS.append(pr)
    if os.environ.get("ETR_DEBUG"):
        print(label, pub, pr["release_time"], pr["sales_pct"], pr["kwh_pct"], pr["seg_pct"], pr["margin_bp"], pr["eps_basis"], eps_q, eps_p,
              pr["special_items"], biz)


# ── each year's operational EPS from the Q4 releases of the range, with that year's special items ────────────────────────────────────
OPER = {}          # year -> [{release_fy, value, items, recurring, source, published}]
for (fy, q), acc, ex, _ in RELEASES:
    if q != 4:
        continue
    p = REL_P[acc]
    sid = REL_ID[acc]
    pub = SOURCES[sid]["published"]
    v = row(p, "Consolidated Operational Earnings", 0)
    a = row(p, "Consolidated As-Reported Earnings", 0)
    sp = special_items(p)
    for yy, k in ((fy, 3), (fy - 1, 4)):
        its = [n for n, s in sp if s[k]]
        OPER.setdefault(yy, []).append({"release_fy": fy, "value": v[k], "as_reported": a[k], "items": its,
                                        "recurring": sorted({n for n in its if recurring(n, pub)}), "source": sid, "published": pub,
                                        "why": [recurring(n, pub) or ONE_OFF_WHY[n] for n in its]})
if os.environ.get("ETR_DEBUG"):
    for yy in sorted(OPER):
        print("OPER", yy, OPER[yy])


# ── the history vintages: the FY2009-FY2012 10-Ks ────────────────────────────────────────────────────────────────────────────────────
V08 = old["history_vintages"][-1]
assert V08["fy_label"] == "FY08", "the last 2008-2009 vintage must be the FY2008 10-K"
OLD_10K = {f"ET{i}" for i in range(1, 13)}       # the FY1997-FY2008 10-Ks of the 2008-2009 sheet


def latest(d, y, by, field=None):
    """The latest new 10-K public by `by` whose table `d` reports year y."""
    for fy in sorted(d, reverse=True):
        if SOURCES[TENK_ID[fy]]["published"] <= by and y in d[fy] and (field is None or d[fy][y][field] is not None):
            return fy
    return None


def eps_year(y, by):
    """A year's EPS on the vintage's date (the 2008-2009 rule): the company's operational EPS from the latest Q4 release public by then
    that prints it, where every special item of the year is a one-off; GAAP diluted EPS from the latest 10-K reporting it otherwise. A
    year the new filings do not print is carried from the FY2008 vintage, as published there. Returns (value, source, note)."""
    ops = [o for o in OPER.get(y, []) if o["published"] <= by]
    g_fy = latest(SEL, y, by)
    if ops:
        o = max(ops, key=lambda o: o["release_fy"])
        gaap, gsrc = (SEL[g_fy][y]["eps"], TENK_ID[g_fy]) if g_fy else (o["as_reported"], o["source"])
        if not o["recurring"]:
            its = "; ".join(f"{n} ({w})" for n, w in dict.fromkeys(zip(o["items"], o["why"])))
            return o["value"], o["source"], (f"{y} ${o['value']:.2f} operational ({o['source']}: its special items, {its}, are "
                                             f"one-offs; GAAP ${gaap:.2f}, {gsrc})")
        return gaap, gsrc, (f"{y} ${gaap:.2f} GAAP ({gsrc}): the operational ${o['value']:.2f} ({o['source']}) also removes "
                            f"{', '.join(o['recurring'])} (" + "; ".join(dict.fromkeys(recurring(n, o['published']) for n in o["recurring"])) + ")")
    src = V08["eps_sources"][str(y)]
    if src in OLD_10K and g_fy:            # a GAAP year of the 2008-2009 sheet: from the latest 10-K reporting it
        gaap = SEL[g_fy][y]["eps"]
        return gaap, TENK_ID[g_fy], f"{y} ${gaap:.2f} GAAP ({TENK_ID[g_fy]}; as in the FY2008 vintage, {src})"
    return V08["eps_normalized"][str(y)], src, f"{y} ${V08['eps_normalized'][str(y)]:.2f} as in the FY2008 vintage ({src})"


def why_sentence(p, starts):
    for s in starts:
        if s in norm(" ".join(lines(p))):
            return sent(p, s)
    raise AssertionError((p, starts))


VINTAGES = []
for V in sorted(TENK):
    sid, p = TENK_ID[V], TK[V]
    by = SOURCES[sid]["published"]
    yrs = list(range(V - 9, V + 1))
    eps, eps_src, notes = {}, {}, []
    for y in yrs:
        v, s_, n_ = eps_year(y, by)
        eps[str(y)], eps_src[str(y)] = v, s_
        notes.append(n_)
    rev, rev_src, sh, sh_src = {}, {}, {}, {}
    for y in yrs:
        r_fy = latest(SEL, y, by)
        rev[str(y)], rev_src[str(y)] = ((round(SEL[r_fy][y]["rev_k"] / 1e6, 3), TENK_ID[r_fy]) if r_fy else
                                        (V08["revenue_usd_b"][str(y)], V08["revenue_sources"][str(y)]))
        s_fy = latest(STM, y, by)
        sh[str(y)], sh_src[str(y)] = ((round(STM[s_fy][y]["shares_dil"] / 1e6, 1), TENK_ID[s_fy]) if s_fy else
                                      (V08["diluted_shares_m"][str(y)], V08["shares_sources"][str(y)]))
    st, st0 = STM[V][V], STM[V][V - 1]
    cf = cashflow(V)
    seg, (n1, n2) = segments(V)
    u, n, c = seg[V]
    u0, n0, c0 = seg[V - 1]
    sel_v = SEL[V]
    price = PRICE[V]
    div_sent = {2009: "Quarterly dividends of $0.75 per share were paid in 2009 and 2008.",
                2010: "In 2010, a dividend of $0.75 per share was paid in the first quarter and dividends of $0.83 per share were paid in the "
                      "last three quarters.",
                2011: "Quarterly dividends of $0.83 per share were paid in 2011.",
                2012: "Quarterly dividends of $0.83 per share were paid in 2012 and 2011."}[V]
    div_q = 0.75 if V == 2009 else 0.83
    absent(p, "cyclical")
    absent(p, "cloud")
    seg_sent = why_sentence(p, ["Entergy operates primarily through two business segments:"])
    weather = why_sentence(p, ["The effects of weather and economic conditions"])
    price_risk = why_sentence(p, ["The nuclear power plants owned by Entergy's Non-Utility Nuclear business will be exposed to price risk",
                                  "Entergy Wholesale Commodities’ nuclear power plants are exposed to price risk"])
    rggi = quote(p, "changes in Federal and state energy and environmental laws and regulations and other initiatives, including but not "
                    "limited to, the price impacts of proposed emission controls such as the Regional Greenhouse Gas Initiative (RGGI);")
    why = (f"{COMPANY}: '{seg_sent}'; among its risk factors, '{weather}' and '{price_risk}', and among the factors in its markets "
           f"'{rggi}' (its own FY{V} 10-K, which does not call the business cyclical)")
    if V == 2009:
        why += ("; '" + quote(p, "In November 2007, the Board approved a plan to pursue a separation of the Non-Utility Nuclear business from "
                                 "Entergy through a tax-free spin-off of the Non-Utility Nuclear business to Entergy shareholders.")
                + "' (a pending transaction: text only)")
    elif V == 2010:
        why += ("; '" + why_sentence(p, ["In April 2010, Entergy announced"]) + "' (the planned spin-off of the non-utility nuclear "
                "business, unwound: text only)")
    else:
        why += ("; '" + why_sentence(p, ["As discussed in more detail in “Plan to Spin Off the Utility’s Transmission Business,” in December "
                                         "2011, Entergy entered into an agreement"]) + "' (a pending transaction: text only)")
    fcf = (cf["ocf"] + cf["capex"] + cf["afudc"] + cf["fuel"]) / 1e6
    merchant = "Non-Utility Nuclear" if V == 2009 else "Entergy Wholesale Commodities"
    vin = {
        "published": by, "sources": sorted({sid, *eps_src.values(), *rev_src.values(), *sh_src.values()}, key=lambda x: int(x[2:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": ("the Utility (six regulated electric utilities in Arkansas, Louisiana, Mississippi and Texas, New Orleans "
                          "included) and " + ("Non-Utility Nuclear (the merchant nuclear plants of the Northeast and Michigan)" if V == 2009
                                              else "Entergy Wholesale Commodities (the merchant nuclear plants of the Northeast and "
                                                   "Michigan and interests in non-nuclear plants)")),
        "fy_label": f"FY{V % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in yrs},
        "eps_normalized": eps, "eps_sources": eps_src, "eps_excluded": {},
        "normalization": ("EPS: the company's operational EPS where every special item of the year is a one-off, GAAP diluted EPS "
                          "(from continuing operations where reported) otherwise, each year from the latest filing public by the vintage "
                          "that reports it; a year the vintage's filings no longer print is carried from the FY2008 vintage: "
                          + "; ".join(notes)),
        "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src,
        "shares_note": (f"diluted average shares, each year from the latest statement of income that reports it ({yrs[0]}: "
                        f"{sh[str(yrs[0])]:.1f}M, {sh_src[str(yrs[0])]}; {V}: {sh[str(V)]:.1f}M, {sid})"),
        "pe_window_start": None,
        "prev_fy_margin": round(st["opinc_k"] / st["rev_k"] * 100, 2),
        "prev_fy_margin_note": (f"FY{V % 100:02d} operating margin {st['opinc_k'] / st['rev_k'] * 100:.2f}%: operating income "
                                f"${st['opinc_k'] / 1000:,.0f}M on operating revenues ${st['rev_k'] / 1000:,.0f}M ({sid})"),
        "check_pretax_margin": round(st["pretax_k"] / st["rev_k"] * 100, 2),
        "check_pretax_note": (f"FY{V % 100:02d} income before income taxes ${st['pretax_k'] / 1000:,.0f}M on ${st['rev_k'] / 1000:,.0f}M "
                              f"({sid}; display only)"),
        "tax_rate": round(st["tax_k"] / st["pretax_k"], 3),
        "tax_note": f"FY{V % 100:02d} income taxes ${st['tax_k'] / 1000:,.0f}M on pre-tax ${st['pretax_k'] / 1000:,.0f}M ({sid}; display only)",
        "prev_fy_sales_growth": pct(sel_v[V - 1]["rev_k"], sel_v[V]["rev_k"]),
        "prev_fy_kwh_pct": pct(sel_v[V - 1]["gwh"], sel_v[V]["gwh"]),
        "prev_fy_seg_pct": pct(price[V - 1], price[V]),
        "prev_fy_price": price[V], "prev_fy_gwh": sel_v[V]["gwh"],
        "price_label": ("Entergy Nuclear realized price" if V == 2009 else "Entergy Wholesale Commodities' nuclear fleet realized price"),
        "dividend_annual": round(div_q * 4, 2),
        "dividend_note": f"'{quote(p, div_sent)}' ({sid}): ${div_q:.2f} a quarter",
        "cash_b": round(cf["cash"] / 1e6, 3), "fcf_b": round(fcf, 3), "fcf_label": f"FY{V % 100:02d}",
        "fcf_note": (f"net cash flow provided by operating activities ${cf['ocf'] / 1000:,.0f}M less construction/capital expenditures "
                     f"${-cf['capex'] / 1000:,.0f}M (net of the allowance for equity funds used during construction, "
                     f"${cf['afudc'] / 1000:,.0f}M) and nuclear fuel purchases ${-cf['fuel'] / 1000:,.0f}M ({sid})"),
        "cash_return_text": (f"repurchases of common stock ${abs(cf['buy']) / 1000:,.0f}M and common dividends ${-cf['div'] / 1000:,.0f}M in "
                             f"{V} ({sid} cash flows)"),
        "groups": [[n1, round(u / 1e6, 3), pct(u0, u)], [n2, round(n / 1e6, 3), pct(n0, n)],
                   ["Parent & Other", round((c - u - n) / 1e6, 3), pct(c0 - u0 - n0, c - u - n)]],
        "groups_basis": (f"FY{V % 100:02d} operating revenues by segment ({sid}, " + ("Item 1" if V == 2009 else "the business segment note")
                         + "; Parent & Other the consolidated total less the two segments)"),
        "margin_signal_name": "Operating margin change",
        "why": why,
        "theme_note": (f"the FY{V} 10-K does not contain the word 'cloud' (asserted)"),
        "raw": {"opinc_k": st["opinc_k"], "rev_k": st["rev_k"], "pretax_k": st["pretax_k"], "tax_k": st["tax_k"],
                "rev_prior_k": sel_v[V - 1]["rev_k"], "gwh": [sel_v[V - 1]["gwh"], sel_v[V]["gwh"]], "price": [price[V - 1], price[V]],
                "cashflow": cf, "segments": {str(k): list(v) for k, v in seg.items()}}}
    if V == 2009:
        vin["amendment_note"] = (f"the 10-K/A accepted 2010-02-26 (0000065984-10-000041): '{KA_NOTE}' No figure the models read "
                                 "changes, so it is no vintage")
    VINTAGES.append(vin)
    if os.environ.get("ETR_DEBUG"):
        print("VINTAGE", V, by, eps, rev, sh, vin["prev_fy_margin"], vin["groups"], vin["prev_fy_kwh_pct"], vin["prev_fy_seg_pct"], vin["fcf_b"])


# ── a Q4 print's full year (until its 10-K) ───────────────────────────────────────────────────────────────────────────────────────────
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    acc = next(a for (fy, q), a, _, _ in RELEASES if (fy, q) == (pr["fy"], 4))
    p = REL_P[acc]
    y = pr["fy"]
    ytd = lambda yy: next(x for x in (f"Year to Date December 31, {yy}", f"Twelve Months Ended December 31, {yy}")
                          if any(lines(p)[k] == "Consolidating Income Statement" and lines(p)[k + 1] == x for k in range(len(lines(p)) - 1)))
    t, t0 = stmt(p, ytd(y)), stmt(p, ytd(y - 1))
    gwh = row(p, "Total Retail Sales", 0)
    prc, plab = nuclear_price(p)
    o = [x for x in OPER[y] if x["release_fy"] == y][0]
    assert t["eps_cont"] == o["as_reported"], y
    if o["recurring"]:
        e, enote = t["eps_cont"], (f"FY{y % 100:02d} ${t['eps_cont']:.2f} as reported from the Q4 {y} release ({pr['source']}): the "
                                   f"operational ${o['value']:.2f} also removes {', '.join(o['recurring'])} ("
                                   + "; ".join(dict.fromkeys(recurring(n, o['published']) for n in o['recurring'])) + "); the 10-K replaces it")
    else:
        its = "; ".join(f"{n} ({w})" for n, w in dict.fromkeys(zip(o["items"], o["why"]))) or "none"
        e, enote = o["value"], (f"FY{y % 100:02d} ${o['value']:.2f} operational from the Q4 {y} release ({pr['source']}): its special items "
                                f"({its}) are one-offs; as reported ${t['eps_cont']:.2f}; the 10-K replaces it")
    pr["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e, "revenue_usd_b": round(t["rev_k"] / 1e6, 3),
        "diluted_shares_m": round(t["shares"] / 1e6, 1), "normalization_note": enote,
        "margin": round(t["opinc_k"] / t["rev_k"] * 100, 2),
        "margin_note": (f"FY{y % 100:02d} operating margin {t['opinc_k'] / t['rev_k'] * 100:.2f}%: operating income "
                        f"${t['opinc_k'] / 1000:,.0f}M on ${t['rev_k'] / 1000:,.0f}M ({pr['source']})"),
        "check_pretax_margin": round(t["pretax_k"] / t["rev_k"] * 100, 2),
        "check_pretax_note": (f"FY{y % 100:02d} income before income taxes ${t['pretax_k'] / 1000:,.0f}M on ${t['rev_k'] / 1000:,.0f}M "
                              f"({pr['source']}; display only)"),
        "tax_rate": round(t["tax_k"] / t["pretax_k"], 3),
        "tax_note": f"FY{y % 100:02d} income taxes ${t['tax_k'] / 1000:,.0f}M on pre-tax ${t['pretax_k'] / 1000:,.0f}M (display only)",
        "sales_growth": pct(t0["rev_k"], t["rev_k"]), "kwh_pct": pct(gwh[5], gwh[4]), "seg_pct": pct(prc[4], prc[3]),
        "price": prc[3], "gwh": gwh[4],
        "price_label": ("Entergy Wholesale Commodities' nuclear fleet realized price" if "Wholesale" in plab else
                        "Entergy Nuclear realized price"),
        "raw": {"rev_k": t["rev_k"], "rev_prior_k": t0["rev_k"], "opinc_k": t["opinc_k"], "pretax_k": t["pretax_k"], "tax_k": t["tax_k"],
                "gwh": [gwh[5], gwh[4]], "price": [prc[4], prc[3]], "eps_as_reported": t["eps_cont"]}}


# ── guides: every EPS range of the range, its basis decided ─────────────────────────────────────────────────────────────────────────
# (accession, exhibit or 8-K body, title)
EXTRA = {"0000065984-10-000004": ("EX-99.1__a00110991.rows.txt", "Entergy preliminary fourth quarter 2009 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-10-000084": ("EX-99.1__a02110991.rows.txt", "Entergy preliminary first quarter 2010 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-10-000125": ("EX-99.1__a03710991.rows.txt", "Entergy preliminary second quarter 2010 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-10-000209": ("EX-99.1__a07710991.rows.txt", "Entergy preliminary third quarter 2010 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-10-000211": ("EX-99__a07910992.rows.txt", "Entergy 2011 earnings guidance (8-K, Item 7.01, exhibit 99.2)"),
         "0000065984-10-000249": ("8-K__a09410.rows.txt", "Entergy 8-K of 2010-12-06 (Item 7.01: earnings guidance for 2010 and 2011)"),
         "0000065984-11-000001": ("EX-99.1__a00111991.rows.txt", "Entergy preliminary fourth quarter 2010 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-11-000072": ("EX-99.1__a02211991.rows.txt", "Entergy preliminary first quarter 2011 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-11-000117": ("EX-99.1__a03811991.rows.txt", "Entergy preliminary second quarter 2011 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-11-000172": ("EX-99.1__a05911991.rows.txt", "Entergy preliminary third quarter 2011 earnings (8-K/A, Item 2.02, exhibit 99.1)"),
         "0000065984-11-000177": ("EX-99.2__a06111992.rows.txt", "Entergy 2012 earnings guidance (8-K, Item 7.01, exhibit 99.2)"),
         "0000065984-12-000018": ("EX-99.1__a00912991.rows.txt", "Entergy preliminary fourth quarter 2011 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-12-000092": ("EX-99.1__a02212991.rows.txt", "Entergy preliminary first quarter 2012 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-12-000145": ("EX-99.1__a03812991.rows.txt", "Entergy preliminary second quarter 2012 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-12-000205": ("EX-99.1__a05312991.rows.txt", "Entergy preliminary third quarter 2012 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-13-000008": ("EX-99.1__a00213991.rows.txt", "Entergy preliminary fourth quarter 2012 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-13-000073": ("EX-99.1__a01313991.rows.txt", "Entergy preliminary first quarter 2013 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-13-000171": ("EX-99.1__a04813991.rows.txt", "Entergy preliminary second quarter 2013 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-13-000210": ("EX-99.1__a06113991.rows.txt", "Entergy preliminary third quarter 2013 earnings (8-K, Item 2.02, exhibit 99.1)")}
EXTRA_ID, EXTRA_P = {}, {}
for acc, (ex, title) in EXTRA.items():
    EXTRA_P[acc] = path(acc, ex)
    EXTRA_ID[acc] = source(acc, EXTRA_P[acc], title, "an EPS guidance range for the current or next fiscal year")
# the original 8-K of 2011-10-18 (0000065984-11-000171) filed an empty exhibit; its 8-K/A, accepted 44 minutes later during the same
# session, carries the announcement
assert len([x for x in lines(path("0000065984-11-000171", "EX-99.1__a05811991.rows.txt")) if x]) <= 2

B10 = ("the as-reported range includes the projected spin-off dis-synergies, which recur, and excludes only the outside-services spin-off "
       "expenses, a one-off (the ACN rule): used; the operational range ($6.40 to $7.20) also removes the dis-synergies, so it is not used "
       "(the PEP 2008 core rule; the reading of the FY2010 guide of 2009-11-02)")
B10r = ("the revised as-reported range includes the potential charge for the business unwind (a one-off) with the dis-synergies and the "
        "outside-services expenses, and no figure excluding only the one-offs is published (the operational range, $6.40 to $7.20, also "
        "removes the dis-synergies): a one-off without a company figure excluding it stays in, so the range is used as published (the July "
        "2009 reading)")
B_BOTH = "stated for both bases, with no special item expected: used"
B11r = ("stated for both bases; the revision reflects the IRS and LPSC settlements, which the company does not list as special items "
        "(they stay in both bases): used as published")
B12 = ("stated for both bases (the as-reported range leaves out the potential costs of the proposed transmission spin-merge, a pending "
       "transaction's costs: the ACN rule): used")
B12op = ("the operational range excludes only the special items, the Vermont Yankee impairment and the transmission spin-merge expenses, "
         "both one-offs (the ACN rule): used; the as-reported range, where given, includes them, so it is shown only")
B13 = ("stated for both bases (the as-reported range leaves out the potential transmission spin-merge expenses, a pending transaction's "
       "costs: the ACN rule): used")
B13op = ("the operational range excludes only the special items (the transmission spin-merge expenses, the human capital management "
         "implementation expenses and the Vermont Yankee impairments, all one-offs; the ACN rule): used; the as-reported range, where "
         "given, includes them, so it is shown only")
B14 = ("the operational range excludes only special items and leaves out any effect of the proposed transmission spin-merge, a pending "
       "transaction (the pending-deal rule): used once FY2014 is the current year")
GUIDES = []


def guide(fy, acc, starts, lo, hi, basis, words=None):
    p = REL_P.get(acc) or EXTRA_P[acc]
    sid = REL_ID.get(acc) or EXTRA_ID[acc]
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" (")[0],
         "eps_lo": lo, "eps_hi": hi, "display": " ".join(f"'{sent(p, s)}'" for s in starts), "basis": basis}
    for v in (lo, hi):
        assert f"${v:.2f}" in g["display"], (acc, v)
    if words:
        g["words"] = f"'{sent(p, words)}' (words: the last numeric range stands)"
    GUIDES.append(g)


R = {f"{fy}Q{q}": a for (fy, q), a, _, _ in RELEASES}
guide(2010, "0000065984-10-000004", ["Entergy affirmed its previously issued 2010 earnings guidance ranges"], 6.15, 6.95, B10)
guide(2010, R["2009Q4"], ["Entergy is affirming 2010 earnings guidance in the range of $6.15 to $6.95 per share on an as-reported basis",
                          "Operational earnings per share guidance ranges from $6.40 to $7.20"], 6.15, 6.95, B10)
guide(2010, "0000065984-10-000084", ["Entergy revised its 2010 as-reported earnings guidance to a range of $5.95 to $6.80"], 5.95, 6.80, B10r)
guide(2010, R["2010Q1"], ["On April 15, 2010, Entergy revised its 2010 as-reported earnings guidance"], 5.95, 6.80, B10r)
for a in ("0000065984-10-000125", "0000065984-10-000209"):
    guide(2010, a, ["Entergy affirmed its earnings guidance ranges of $5.95 to $6.80"], 5.95, 6.80, B10r)
for a in (R["2010Q2"], R["2010Q3"]):
    guide(2010, a, ["Entergy affirmed its earnings guidance ranges of $5.95 to $6.80"], 5.95, 6.80, B10r)
guide(2011, "0000065984-10-000211", ["Entergy is initiating 2011 earnings guidance in the range of $6.35 to $6.85"], 6.35, 6.85, B_BOTH)
guide(2010, "0000065984-10-000249", ["Earnings guidance for 2010 is in the range of $5.95 to $6.80"], 5.95, 6.80, B10r)
guide(2011, "0000065984-10-000249", ["Earnings guidance for 2011 is in the range of $6.35 to $6.85"], 6.35, 6.85, B_BOTH)
guide(2011, "0000065984-11-000001", ["Entergy affirmed previously issued as-reported and operational earnings guidance for 2011"], 6.35, 6.85, B_BOTH)
guide(2011, R["2010Q4"], ["Entergy affirmed its 2011 earnings guidance in the range of $6.35 to $6.85"], 6.35, 6.85, B_BOTH)
guide(2011, "0000065984-11-000072", ["Entergy affirmed previously issued as-reported and operational earnings guidance for 2011"], 6.35, 6.85, B_BOTH)
guide(2011, R["2011Q1"], ["Entergy affirmed its 2011 earnings guidance in the range of $6.35 to $6.85"], 6.35, 6.85, B_BOTH)
guide(2011, "0000065984-11-000117", ["Entergy affirmed previously issued as-reported and operational earnings guidance for 2011"], 6.35, 6.85, B_BOTH)
guide(2011, R["2011Q2"], ["Entergy affirmed its 2011 earnings guidance in the range of $6.35 to $6.85"], 6.35, 6.85, B_BOTH)
guide(2011, "0000065984-11-000172", ["As a result of the Internal Revenue Service and LPSC settlements discussed above, Entergy revised its 2011"],
      7.15, 7.65, B11r)
guide(2011, R["2011Q3"], ["As a result of the Internal Revenue Service and LPSC settlements discussed above, Entergy revised its 2011"],
      7.15, 7.65, B11r)
guide(2012, "0000065984-11-000177", ["Entergy is initiating 2012 earnings guidance in the range of $5.40 to $6.20"], 5.40, 6.20, B12)
guide(2011, "0000065984-11-000177", ["While Entergy affirms its updated 2011 earnings guidance range of $7.15 to $7.65"], 7.15, 7.65, B11r)
guide(2012, "0000065984-12-000018", ["Entergy affirmed previously issued operational earnings guidance for 2012",
                                     "Previously issued as-reported earnings guidance of $5.40 to $6.20 per share for 2012"], 5.40, 6.20, B12)
guide(2012, R["2011Q4"], ["Entergy affirmed previously issued operational earnings guidance for 2012",
                          "Previously issued as-reported earnings guidance of $5.40 to $6.20 per share for 2012"], 5.40, 6.20, B12)
guide(2012, "0000065984-12-000092", ["As a result of the non-cash write-offs discussed above and significant unfavorable weather"],
      4.85, 5.65, B12op)
guide(2012, R["2012Q1"], ["Entergy updated its 2012 earnings guidance range to be $3.55 to $4.35"], 4.85, 5.65, B12op)
guide(2012, "0000065984-12-000145", ["Entergy affirmed its previously issued 2012 operational earnings guidance",
                                     "Entergy also updated its as-reported earnings guidance for 2012"], 4.85, 5.65, B12op)
guide(2012, R["2012Q2"], ["Entergy updated its 2012 earnings guidance range to be $3.49 to $4.29"], 4.85, 5.65, B12op)
guide(2012, "0000065984-12-000205", ["Entergy affirmed its previously issued 2012 operational earnings guidance",
                                     "For the full year 2012, as-reported guidance of $3.44 to $4.24"], 4.85, 5.65, B12op,
      words="Entergy noted that indications continue to point to the upper end of the operational guidance range.")
guide(2012, R["2012Q3"], ["Entergy updated its 2012 earnings guidance range to be $3.44 to $4.24"], 4.85, 5.65, B12op,
      words="Entergy noted that indications continue to point to the upper end of the guidance ranges.")
guide(2013, R["2012Q3"], ["Entergy is initiating 2013 earnings guidance in the range of $4.60 to $5.40"], 4.60, 5.40, B13)
guide(2013, "0000065984-13-000008", ["Entergy affirmed its previously issued 2013 operational earnings guidance"], 4.60, 5.40, B13op,
      words="Entergy noted it currently expects to be in the lower half of the operational guidance range")
guide(2013, R["2012Q4"], ["Entergy affirmed its previously issued 2013 earnings guidance in the range of $4.60 to $5.40"], 4.60, 5.40, B13,
      words="Entergy noted it currently expects to be in the lower half of the operational guidance range")
guide(2013, "0000065984-13-000073", ["Entergy affirmed its previously issued 2013 operational earnings guidance",
                                     "The revised 2013 as-reported guidance of $4.56 to $5.36"], 4.60, 5.40, B13op)
guide(2013, R["2013Q1"], ["Entergy updated its 2013 earnings guidance range to be $4.56 to $5.36"], 4.60, 5.40, B13op)
guide(2013, "0000065984-13-000171", ["Entergy affirmed its previously issued 2013 operational earnings guidance"], 4.60, 5.40, B13op)
guide(2013, R["2013Q2"], ["Entergy affirmed its 2013 operational earnings guidance range of $4.60 to $5.40"], 4.60, 5.40, B13op)
guide(2013, "0000065984-13-000210", ["Entergy affirmed its previously issued 2013 operational earnings guidance"], 4.60, 5.40, B13op)
guide(2013, R["2013Q3"], ["Entergy affirmed its 2013 operational earnings guidance range of $4.60 to $5.40"], 4.60, 5.40, B13op)
guide(2014, R["2013Q3"], ["Entergy is initiating 2014 operational earnings guidance in the range of $4.60 to $5.40",
                          "Operational guidance is based on Entergy’s current business operations"], 4.60, 5.40, B14)
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))

# ── the dividend: the first filing that states the new regular quarterly rate ───────────────────────────────────────────────────────
pdiv = path("0000065984-10-000075", "EX-99.1__a01510991.rows.txt")
did = source("0000065984-10-000075", pdiv, "Entergy 8-K of 2010-04-05 (Items 7.01 and 8.01, exhibit 99.1: the dividend and the unwind of the "
             "spin-off infrastructure)", "the regular quarterly dividend raised to $0.83 a share")
DIVIDENDS = [{"published": SOURCES[did]["published"], "source": did, "quarterly": 0.83,
              "note": "'" + sent(pdiv, "Further, this past weekend, the Board declared a quarterly dividend of $0.83") + f"' ({did})"}]

# ── FY2011: the IRS settlement's tax benefit is not a special item (it is in both bases); its net effect, $0.80 a share by the
#    company's own guidance table, is far under half of the year's EPS without it, so neither one-off test is near ──────────────────
p11 = REL_P[R["2011Q3"]]
IRS_ROW = row(p11, "Year-to-date income tax expense adjustments above level assumed in original guidance (including the IRS settlement "
                   "agreement), net of amount to be shared with ELL customers", 0, 1)[0]
assert IRS_ROW == 0.80
FY2011_TEST = {"effect_per_share": IRS_ROW, "source": REL_ID[R["2011Q3"]],
               "note": (f"2011 kept at the operational $7.62: the IRS settlement of August 2011 is a tax item the company does not list "
                        f"as special (it is in both bases); the Q3 2011 release's guidance table puts the year-to-date income tax "
                        f"adjustments above the original guidance, net of the Entergy Louisiana sharing, at ${IRS_ROW:.2f} a share, under "
                        f"half of the ${7.62 - IRS_ROW:.2f} without them, so the mirror of the AAPL FY2002 test is not met either way "
                        f"({REL_ID[R['2011Q3']]})")}

# ── the listing: NYSE: ETR on every date (each 10-K's Item 5) ─────────────────────────────────────────────────────────────────────────
for fy in TENK:
    sent(TK[fy], "The shares of Entergy Corporation")
    assert "under the ticker symbol ETR" in norm(" ".join(lines(TK[fy]))), fy

# ── write: the 2008-2009 facts unchanged, the 2010-2013 facts appended ─────────────────────────────────────────────────────────────────
f["history_vintages"] = old["history_vintages"] + VINTAGES
f["prints"] = old["prints"] + PRINTS
f["guides"] = old["guides"] + GUIDES
f["dividends"] = old["dividends"] + DIVIDENDS
f["fy2011_test"] = FY2011_TEST
f["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
f["_doc"] = old["_doc"] + (" Extended to 2013 by retro/generators/etr/gen_etr_1013.py (retro/README.md, 'ETR 2010-2013'): from the Q1 "
                           "2010 release the spin-off expenses include the dis-synergies, so they too remove a recurring cost; the EPS "
                           "guides from 2012 use the operational range where it excludes only one-offs.")
for k in old:                           # every earlier fact is unchanged
    if k in ("history_vintages", "prints", "guides", "dividends"):
        assert f[k][:len(old[k])] == old[k], k
    elif k == "sources":
        assert all(f[k][s] == v for s, v in old[k].items()), k
    elif k != "_doc":
        assert f[k] == old[k], k
assert json.dumps(old, sort_keys=True) == OLD_TEXT
out = A.out or os.path.join(REPO, "retro", "facts", "ETR.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_etr_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends, "
      f"{len(SOURCES)} sources; checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
